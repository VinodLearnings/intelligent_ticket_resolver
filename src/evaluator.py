"""
Comprehensive evaluation harness for TicketSense assessment.
Runs Step 4 (LSTM Evaluation), Step 6, 7, 8, 9 (LLM prompt comparisons),
Step 10 (selection), and Step 11/12 (structured integration).
"""

import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix
from src.prompts import (
    build_zero_shot_messages,
    build_few_shot_messages,
    build_reasoning_messages
)
from src.llm_client import call_gpt4o, extract_sentiment_label, call_gpt4o_structured

LABELS = ["negative", "neutral", "positive"]

def evaluate_predictions(y_true, y_pred):
    acc = accuracy_score(y_true, y_pred)
    prec, rec, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", labels=LABELS, zero_division=0
    )
    cm = confusion_matrix(y_true, y_pred, labels=LABELS)
    return {
        "accuracy": round(float(acc), 4),
        "precision": round(float(prec), 4),
        "recall": round(float(rec), 4),
        "f1_score": round(float(f1), 4),
        "confusion_matrix": cm.tolist()
    }

def run_prompt_evaluation(test_df: pd.DataFrame, technique: str):
    preds = []
    print(f"Running LLM evaluation: {technique.upper()} on {len(test_df)} test tickets...")
    for idx, row in test_df.iterrows():
        text = row["ticket_text"]
        if technique == "zero_shot":
            msgs = build_zero_shot_messages(text)
        elif technique == "few_shot":
            msgs = build_few_shot_messages(text)
        elif technique == "reasoning":
            msgs = build_reasoning_messages(text)
        else:
            raise ValueError(f"Unknown technique: {technique}")

        raw_resp = call_gpt4o(msgs)
        pred_label = extract_sentiment_label(raw_resp)
        preds.append(pred_label)

    metrics = evaluate_predictions(test_df["sentiment"].tolist(), preds)
    metrics["predictions"] = preds
    return metrics
