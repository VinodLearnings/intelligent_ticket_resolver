"""
Router Agent for Intelligent Support System.
Assigns tickets to primary and backup departments with confidence scores.
"""

from typing import Dict, Any

ROUTING_MAP = {
    "Technical": {
        "primary": "Technical Support",
        "backup": "Tier 2 Engineering"
    },
    "Billing": {
        "primary": "Billing & Finance",
        "backup": "Customer Accounts"
    },
    "Account": {
        "primary": "Account Security & Access",
        "backup": "Customer Support"
    },
    "Feature Request": {
        "primary": "Product Engineering",
        "backup": "Customer Experience"
    },
    "General": {
        "primary": "General Support",
        "backup": "Help Desk"
    }
}

class RouterAgent:
    def __init__(self):
        pass

    def route(self, classification: Dict[str, Any]) -> Dict[str, Any]:
        category = classification.get("category", "General")
        priority = classification.get("priority", "Low")
        
        route_info = ROUTING_MAP.get(category, ROUTING_MAP["General"])
        primary_dept = route_info["primary"]
        backup_dept = route_info["backup"]

        # Urgent tickets always route directly or add Escalation Team
        needs_escalation = False
        if priority == "Urgent":
            primary_dept = "Escalation & Crisis Team"
            backup_dept = route_info["primary"]
            needs_escalation = True
            confidence = 0.98
        elif priority == "High":
            needs_escalation = True
            confidence = 0.92
        else:
            confidence = 0.88

        return {
            "primary_department": primary_dept,
            "backup_department": backup_dept,
            "needs_escalation": needs_escalation,
            "routing_confidence": confidence,
            "routing_reason": f"Routed based on '{category}' category with '{priority}' priority classification."
        }
