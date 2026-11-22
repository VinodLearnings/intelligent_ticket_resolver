"""
Escalation Agent for Intelligent Support System.
Evaluates escalation criteria, assigns escalation levels (1-3), and dictates human handover rules.
"""

from typing import Dict, Any, List

class EscalationAgent:
    def __init__(self):
        pass

    def evaluate(self, classification: Dict[str, Any], routing: Dict[str, Any]) -> Dict[str, Any]:
        priority = classification.get("priority", "Low")
        sentiment_score = classification.get("sentiment_score", 0.0)
        detected_keywords = classification.get("escalation_keywords_detected", [])

        reasons: List[str] = []
        escalation_needed = False
        escalation_level = 1
        recommended_action = "Standard automated ticket resolution with frontline queue visibility."

        # Check critical triggers
        critical_keywords = ["lawsuit", "legal", "spark", "fire", "danger", "fraud"]
        has_critical_keyword = any(k in detected_keywords for k in critical_keywords)

        if has_critical_keyword or priority == "Urgent":
            escalation_needed = True
            escalation_level = 3
            reasons.append("Critical severity keyword or urgent priority detected (Safety/Legal/Severe financial risk).")
            recommended_action = "Immediate halt of automated replies. Dispatch incident alert to Duty Manager within 15 minutes."
        elif priority == "High" or sentiment_score <= -0.5:
            escalation_needed = True
            escalation_level = 2
            reasons.append(f"High customer distress indicated (Sentiment score: {sentiment_score}).")
            recommended_action = "Assign to Tier 2 specialist for prioritized response within 1 hour."
        elif len(detected_keywords) > 0:
            reasons.append(f"Escalation keywords present: {', '.join(detected_keywords)}.")
            escalation_level = 1
            recommended_action = "Provide automated resolution with priority flag for supervisor audit."
        else:
            reasons.append("Routine customer inquiry within normal operating thresholds.")

        return {
            "escalation_needed": escalation_needed,
            "escalation_level": escalation_level,
            "reasons": reasons,
            "recommended_action": recommended_action
        }
