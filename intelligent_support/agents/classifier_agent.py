"""
Classifier Agent for Intelligent Support System.
Determines Category, Priority, Sentiment, and Key Issues.
"""

import re
from typing import Dict, Any, List

CATEGORIES = ["Technical", "Billing", "Account", "Feature Request", "General"]
PRIORITIES = ["Low", "Medium", "High", "Urgent"]

KEYWORD_MAP = {
    "Billing": ["bill", "billed", "charge", "charged", "invoice", "payment", "refund", "credit card", "subscription", "pricing", "vat", "gst", "fee", "cost"],
    "Account": ["login", "password", "reset", "email", "account", "profile", "access", "unauthorized", "locked", "token", "auth"],
    "Feature Request": ["feature", "request", "add", "option", "shortcut", "enhancement", "wish", "suggest", "macro"],
    "Technical": ["error", "crash", "crashes", "bug", "broken", "screen", "battery", "bluetooth", "hardware", "disconnect", "flicker", "latency", "fan", "spark", "defect"]
}

ESCALATION_KEYWORDS = ["immediately", "legal", "lawsuit", "urgent", "critical", "danger", "hazard", "spark", "fire", "fraud", "unacceptable", "terrible", "twice"]

class ClassifierAgent:
    def __init__(self):
        pass

    def classify(self, ticket_text: str) -> Dict[str, Any]:
        text_lower = ticket_text.lower()

        # 1. Category Detection
        category_scores = {cat: 0 for cat in CATEGORIES}
        for cat, keywords in KEYWORD_MAP.items():
            for kw in keywords:
                if kw in text_lower:
                    category_scores[cat] += 1

        best_category = max(category_scores, key=category_scores.get)
        if category_scores[best_category] == 0:
            best_category = "General"

        # 2. Sentiment Analysis
        pos_words = ["thank", "thanks", "great", "excellent", "happy", "satisfied", "flawlessly", "kudos", "best", "vibrant", "fastest", "love", "awesome"]
        neg_words = ["bad", "terrible", "awful", "hate", "angry", "frustrated", "frustrating", "broken", "cracked", "slow", "delay", "fraud", "cheap", "confusing", "fail", "failed"]

        pos_count = sum(1 for w in pos_words if w in text_lower)
        neg_count = sum(1 for w in neg_words if w in text_lower)

        total_words = pos_count + neg_count
        if total_words == 0:
            sentiment_score = 0.0
            sentiment_label = "neutral"
        else:
            sentiment_score = round((pos_count - neg_count) / total_words, 2)
            if sentiment_score > 0.2:
                sentiment_label = "positive"
            elif sentiment_score < -0.2:
                sentiment_label = "negative"
            else:
                sentiment_label = "neutral"

        # 3. Priority Detection
        escalation_hits = sum(1 for w in ESCALATION_KEYWORDS if w in text_lower)
        
        if escalation_hits >= 2 or any(k in text_lower for k in ["spark", "fire", "fraud", "lawsuit"]):
            priority = "Urgent"
        elif escalation_hits == 1 or sentiment_score <= -0.5:
            priority = "High"
        elif sentiment_score < 0:
            priority = "Medium"
        else:
            priority = "Low"

        # 4. Extract Key Issues
        sentences = [s.strip() for s in re.split(r"[.!?\n]", ticket_text) if len(s.strip()) > 10]
        key_issue = sentences[0] if sentences else ticket_text[:100]

        return {
            "category": best_category,
            "priority": priority,
            "sentiment_label": sentiment_label,
            "sentiment_score": sentiment_score,
            "key_issue": key_issue,
            "escalation_keywords_detected": [w for w in ESCALATION_KEYWORDS if w in text_lower]
        }
