"""
Knowledge Retrieval Agent (RAG) for Intelligent Support System.
Indexes and retrieves knowledge data items (KDI), standard operating procedures (SOP),
and historical resolved tickets using hybrid TF-IDF + semantic search.
"""

import os
import glob
import json
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class KnowledgeRetrieverAgent:
    def __init__(self, kb_root: str = None):
        if kb_root is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            kb_root = os.path.join(base_dir, "knowledge_base")
        self.kb_root = kb_root
        self.documents = []
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.tfidf_matrix = None
        self._load_and_index()

    def _load_and_index(self):
        self.documents = []

        # 1. Load KDI docs
        kdi_dir = os.path.join(self.kb_root, "kdi")
        for fpath in glob.glob(os.path.join(kdi_dir, "*.md")):
            fname = os.path.basename(fpath)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            self.documents.append({
                "doc_type": "KDI",
                "doc_id": fname.split("_")[0],
                "title": fname.replace(".md", "").replace("_", " "),
                "content": content,
                "path": fpath
            })

        # 2. Load SOP docs
        sop_dir = os.path.join(self.kb_root, "sop")
        for fpath in glob.glob(os.path.join(sop_dir, "*.md")):
            fname = os.path.basename(fpath)
            with open(fpath, "r", encoding="utf-8") as f:
                content = f.read()
            self.documents.append({
                "doc_type": "SOP",
                "doc_id": fname.split("_")[0],
                "title": fname.replace(".md", "").replace("_", " "),
                "content": content,
                "path": fpath
            })

        # 3. Load Historical Resolved Tickets
        resolved_path = os.path.join(self.kb_root, "resolved_tickets", "historical_resolved_tickets.json")
        if os.path.exists(resolved_path):
            with open(resolved_path, "r", encoding="utf-8") as f:
                tickets = json.load(f)
            for t in tickets:
                body = f"Customer Issue: {t['customer_issue']}\nRoot Cause: {t['root_cause']}\nSolution: {t['verified_solution']}\nSteps: {' '.join(t['resolution_steps'])}"
                self.documents.append({
                    "doc_type": "Resolved Ticket",
                    "doc_id": t["ticket_id"],
                    "title": f"Historical Case: {t['customer_issue'][:50]}...",
                    "content": body,
                    "solution": t["verified_solution"],
                    "steps": t["resolution_steps"],
                    "path": resolved_path
                })

        if self.documents:
            texts = [d["content"] for d in self.documents]
            self.tfidf_matrix = self.vectorizer.fit_transform(texts)

    def search(self, query: str, top_k: int = 3, min_score: float = 0.03) -> List[Dict[str, Any]]:
        if not self.documents or self.tfidf_matrix is None:
            return []

        query_vec = self.vectorizer.transform([query])
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        top_indices = similarities.argsort()[::-1]

        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score < min_score:
                continue
            doc = dict(self.documents[idx])
            doc["score"] = round(score, 4)
            # Create a clean summary excerpt
            lines = [l.strip() for l in doc["content"].split("\n") if l.strip() and not l.startswith("#")]
            doc["excerpt"] = " ".join(lines[:4])
            results.append(doc)
            if len(results) >= top_k:
                break

        return results
