"""
Multi-Agent Orchestrator for Intelligent Support System.
Coordinates Classifier, Router, Knowledge Retriever, Response, and Escalation agents.
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from typing import Dict, Any, Optional

try:
    from intelligent_support.agents.classifier_agent import ClassifierAgent
    from intelligent_support.agents.router_agent import RouterAgent
    from intelligent_support.agents.retriever_agent import KnowledgeRetrieverAgent
    from intelligent_support.agents.response_agent import ResponseAgent
    from intelligent_support.agents.escalation_agent import EscalationAgent
    from intelligent_support.hf_client import HuggingFaceSupportClient
except ImportError:
    from agents.classifier_agent import ClassifierAgent
    from agents.router_agent import RouterAgent
    from agents.retriever_agent import KnowledgeRetrieverAgent
    from agents.response_agent import ResponseAgent
    from agents.escalation_agent import EscalationAgent
    from hf_client import HuggingFaceSupportClient

class IntelligentSupportOrchestrator:
    def __init__(self, hf_token: Optional[str] = None, model_name: str = "meta-llama/Llama-3.1-8B-Instruct"):
        self.hf_client = HuggingFaceSupportClient(token=hf_token, model_name=model_name)
        self.classifier = ClassifierAgent()
        self.router = RouterAgent()
        self.retriever = KnowledgeRetrieverAgent()
        self.escalation = EscalationAgent()
        self.response_agent = ResponseAgent(self.hf_client)

    def process_ticket(self, ticket_text: str, ticket_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Executes end-to-end multi-agent resolution workflow:
        1. Classifier Agent -> category, priority, sentiment, key issue
        2. Router Agent -> primary department, backup department, routing confidence
        3. Knowledge Retriever Agent -> retrieves relevant KDIs, SOPs, and historical tickets
        4. Escalation Agent -> determines human intervention criteria & escalation level (1-3)
        5. Response Agent -> generates definitive solution grounded in organizational knowledge
        """
        # Step 1: Classification
        classification = self.classifier.classify(ticket_text)

        # Step 2: Routing
        routing = self.router.route(classification)

        # Step 3: Knowledge Retrieval (RAG over KDI, SOP, and Resolved Tickets)
        retrieved_docs = self.retriever.search(ticket_text, top_k=3)

        # Step 4: Escalation Evaluation
        escalation_eval = self.escalation.evaluate(classification, routing)

        # Step 5: Grounded Resolution Generation
        resolution_package = self.response_agent.generate_resolution(
            ticket_text=ticket_text,
            classification=classification,
            routing=routing,
            escalation=escalation_eval,
            retrieved_docs=retrieved_docs
        )

        return {
            "ticket_id": ticket_id or "TCK-LIVE",
            "ticket_text": ticket_text,
            "classification": classification,
            "routing": routing,
            "retrieved_knowledge": retrieved_docs,
            "escalation": escalation_eval,
            "resolution": resolution_package
        }
