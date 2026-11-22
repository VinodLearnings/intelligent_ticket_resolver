"""
PyTorch LSTM Baseline Model for TicketSense Sentiment Classification.
Includes text preprocessing, vocab building, Embedding + 2-layer LSTM + Linear,
training loop with validation, and comprehensive metrics evaluation (Accuracy, Precision, Recall, F1, Confusion Matrix).
"""

import os
import re
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

LABEL_MAP = {"negative": 0, "neutral": 1, "positive": 2}
REV_LABEL_MAP = {0: "negative", 1: "neutral", 2: "positive"}

def simple_tokenize(text: str):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    return text.split()

class Vocab:
    def __init__(self, min_freq=1, max_vocab_size=5000):
        self.pad_token = "<PAD>"
        self.unk_token = "<UNK>"
        self.pad_idx = 0
        self.unk_idx = 1
        self.w2i = {self.pad_token: 0, self.unk_token: 1}
        self.i2w = {0: self.pad_token, 1: self.unk_token}
        self.min_freq = min_freq
        self.max_vocab_size = max_vocab_size

    def build_vocab(self, texts):
        counts = {}
        for text in texts:
            for token in simple_tokenize(text):
                counts[token] = counts.get(token, 0) + 1
        sorted_tokens = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        idx = 2
        for token, count in sorted_tokens:
            if count >= self.min_freq and idx < self.max_vocab_size:
                self.w2i[token] = idx
                self.i2w[idx] = token
                idx += 1

    def encode(self, text, max_len=64):
        tokens = simple_tokenize(text)
        seq = [self.w2i.get(t, self.unk_idx) for t in tokens][:max_len]
        if len(seq) < max_len:
            seq += [self.pad_idx] * (max_len - len(seq))
        return seq

    def __len__(self):
        return len(self.w2i)

class TicketDataset(Dataset):
    def __init__(self, texts, labels, vocab, max_len=64):
        self.encoded = [vocab.encode(t, max_len) for t in texts]
        self.labels = [LABEL_MAP[l] for l in labels]

    def __len__(self):
        return len(self.encoded)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.encoded[idx], dtype=torch.long),
            torch.tensor(self.labels[idx], dtype=torch.long)
        )

class LSTMClassifier(nn.Module):
    def __init__(self, vocab_size, embedding_dim=64, hidden_dim=64, num_layers=1, num_classes=3, pad_idx=0, dropout=0.2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=pad_idx)
        self.lstm = nn.LSTM(
            embedding_dim,
            hidden_dim,
            num_layers=num_layers,
            batch_first=True,
            bidirectional=True
        )
        self.dropout = nn.Dropout(dropout)
        self.fc = nn.Linear(hidden_dim * 2, num_classes)

    def forward(self, x):
        embedded = self.dropout(self.embedding(x))
        out, (hn, cn) = self.lstm(embedded)
        # Global max pooling across time steps
        pooled, _ = torch.max(out, dim=1)
        logits = self.fc(self.dropout(pooled))
        return logits

def train_lstm(train_texts, train_labels, val_texts, val_labels, epochs=30, batch_size=8, lr=0.002):
    vocab = Vocab()
    vocab.build_vocab(train_texts)

    train_ds = TicketDataset(train_texts, train_labels, vocab)
    val_ds = TicketDataset(val_texts, val_labels, vocab)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = LSTMClassifier(len(vocab)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)

    best_val_acc = 0.0
    best_weights = None

    for epoch in range(1, epochs + 1):
        model.train()
        total_loss = 0.0
        for batch_x, batch_y in train_loader:
            batch_x, batch_y = batch_x.to(device), batch_y.to(device)
            optimizer.zero_grad()
            logits = model(batch_x)
            loss = criterion(logits, batch_y)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), max_norm=2.0)
            optimizer.step()
            total_loss += loss.item()

        model.eval()
        val_loss = 0.0
        val_preds, val_targets = [], []
        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x, batch_y = batch_x.to(device), batch_y.to(device)
                logits = model(batch_x)
                loss = criterion(logits, batch_y)
                val_loss += loss.item()
                preds = torch.argmax(logits, dim=1).cpu().numpy()
                val_preds.extend(preds)
                val_targets.extend(batch_y.cpu().numpy())

        val_acc = accuracy_score(val_targets, val_preds)
        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            best_weights = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_weights:
        model.load_state_dict(best_weights)

    return model, vocab, device

def evaluate_lstm(model, vocab, test_texts, test_labels, device=None):
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.eval()
    test_ds = TicketDataset(test_texts, test_labels, vocab)
    loader = DataLoader(test_ds, batch_size=16, shuffle=False)

    all_preds = []
    with torch.no_grad():
        for batch_x, _ in loader:
            batch_x = batch_x.to(device)
            logits = model(batch_x)
            preds = torch.argmax(logits, dim=1).cpu().numpy()
            all_preds.extend(preds)

    pred_labels = [REV_LABEL_MAP[p] for p in all_preds]
    labels_order = ["negative", "neutral", "positive"]

    acc = accuracy_score(test_labels, pred_labels)
    prec, rec, f1, _ = precision_recall_fscore_support(
        test_labels, pred_labels, average="macro", labels=labels_order, zero_division=0
    )
    cm = confusion_matrix(test_labels, pred_labels, labels=labels_order)

    return {
        "accuracy": float(acc),
        "precision": float(prec),
        "recall": float(rec),
        "f1_score": float(f1),
        "confusion_matrix": cm.tolist(),
        "predictions": pred_labels
    }
