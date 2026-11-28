"""
Resolved Tickets Knowledge Base Module.
Handles saving accepted resolutions to the knowledge base for future RAG retrieval.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List

# Import SQLite database functions
import sys
import os
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.sqlite_db import save_knowledge_doc


def save_resolved_ticket(ticket: Dict[str, Any]) -> bool:
    """
    Save accepted resolution to SQLite knowledge_docs for RAG retrieval.

    Args:
        ticket: The ticket dictionary with resolution data

    Returns:
        True if saved successfully
    """
    # Extract root cause from retrieved knowledge
    retrieved = ticket.get("retrieved_knowledge", [])
    root_cause = "Unknown"
    resolution_steps = []

    for doc in retrieved:
        if doc.get("doc_type") == "KDI" and "Root Cause" in doc.get("content", ""):
            content = doc.get("content", "")
            if "## Root Cause Analysis" in content:
                root_cause = content.split("## Root Cause Analysis")[-1].split("##")[0].strip()
            break
        elif doc.get("doc_type") == "Resolved Ticket" and doc.get("root_cause"):
            root_cause = doc.get("root_cause", "Unknown")
            resolution_steps = doc.get("steps", [])
            break

    if not resolution_steps:
        # Extract steps from solution
        solution = ticket.get("solution", "")
        resolution_steps = [s.strip() for s in solution.split("\n") if s.strip() and (s.strip().startswith("-") or s.strip().startswith("1.") or s.strip().startswith("2."))]
        if not resolution_steps:
            resolution_steps = [solution[:200] + "..."] if len(solution) > 200 else [solution]

    resolved_entry = {
        "ticket_id": ticket.get("ticket_id", f"RES-{uuid.uuid4().hex[:6].upper()}"),
        "customer_issue": ticket.get("description", ""),
        "category": ticket.get("classification", {}).get("category", "General"),
        "root_cause": root_cause,
        "verified_solution": ticket.get("solution", ""),
        "resolution_steps": resolution_steps
    }

    # Save to SQLite knowledge_docs
    doc_id = resolved_entry["ticket_id"]
    content = f"Customer Issue: {resolved_entry['customer_issue']}\nRoot Cause: {resolved_entry['root_cause']}\nSolution: {resolved_entry['verified_solution']}\nSteps: {' '.join(resolved_entry['resolution_steps'])}"

    return save_knowledge_doc({
        "doc_id": doc_id,
        "doc_type": "resolved_ticket",
        "title": f"Historical Case: {resolved_entry['customer_issue'][:50]}...",
        "content": content,
        "embedding": None  # Will be rebuilt by build_embeddings.py
    })


def load_resolved_tickets() -> List[Dict[str, Any]]:
    """Load all resolved tickets from JSON file (legacy)."""
    import json
    resolved_path = os.path.join(BASE_DIR, "intelligent_support", "knowledge_base", "resolved_tickets", "historical_resolved_tickets.json")
    if os.path.exists(resolved_path):
        with open(resolved_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


if __name__ == "__main__":
    # Test
    print("Resolved tickets module loaded")
    tickets = load_resolved_tickets()
    print(f"Loaded {len(tickets)} historical resolved tickets")