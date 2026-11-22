"""
Response Agent for Intelligent Support System.
Generates resolution grounded in KDI files, SOP documents, and old resolved tickets
using Hugging Face LLM (Llama 3.1, Qwen 2.5, Mistral) or knowledge synthesizer.
"""

from typing import Dict, Any, List

try:
    from intelligent_support.hf_client import HuggingFaceSupportClient
except ImportError:
    from hf_client import HuggingFaceSupportClient

class ResponseAgent:
    def __init__(self, hf_client: HuggingFaceSupportClient):
        self.hf_client = hf_client

    def generate_resolution(
        self,
        ticket_text: str,
        classification: Dict[str, Any],
        routing: Dict[str, Any],
        escalation: Dict[str, Any],
        retrieved_docs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        category = classification.get("category", "General")
        priority = classification.get("priority", "Low")
        department = routing.get("primary_department", "Support")
        escalation_level = escalation.get("escalation_level", 1)

        # Build context from retrieved KDIs, SOPs, and Old Tickets
        context_parts = []
        citations = []
        for doc in retrieved_docs:
            doc_type = doc.get("doc_type", "DOC")
            doc_id = doc.get("doc_id", "REF")
            title = doc.get("title", "")
            citations.append(f"{doc_type} [{doc_id}]: {title} (Relevance: {doc.get('score', 0):.2f})")
            context_parts.append(f"--- DOCUMENT: {doc_type} ({doc_id}: {title}) ---\n{doc.get('content', '')}\n")

        kb_context = "\n".join(context_parts) if context_parts else "No specific SOP/KDI article found. Apply standard enterprise policy."

        prompt_messages = [
            {
                "role": "system",
                "content": (
                    "You are an expert customer support resolution agent for TicketSense Support Intelligence.\n"
                    "Your objective is to provide a definitive, empathetic, and actionable solution to the customer's ticket.\n\n"
                    "Guidelines:\n"
                    "1. Strictly base your technical steps and operational remedies on the provided KDI (Knowledge Base), "
                    "SOP (Standard Operating Procedures), and Historical Resolved Tickets.\n"
                    "2. Cite the referenced KDI/SOP ID when providing policy or procedural instructions.\n"
                    "3. If urgent or high priority, provide reassurance and confirm the expedited SLA.\n"
                    "4. Structure your response clearly: Acknowledgment -> Verified Resolution Steps -> Next Actions / SLA."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Customer Ticket: \"{ticket_text}\"\n"
                    f"Ticket Classification: Category={category}, Priority={priority}, Assigned Dept={department}, Escalation Level={escalation_level}\n\n"
                    f"Retrieved Organizational Knowledge:\n{kb_context}\n\n"
                    "Please generate the complete, authoritative resolution message for the customer:"
                )
            }
        ]

        # Call Hugging Face LLM if active token present
        raw_response = None
        if self.hf_client.client:
            try:
                raw_response = self.hf_client.generate_chat_response(prompt_messages, temperature=0.2, max_tokens=700)
            except Exception as e:
                print(f"HF Generation failed: {e}. Switching to knowledge synthesizer.")

        if not raw_response or "If this is a hardware or billing issue" in raw_response:
            raw_response = self._synthesize_grounded_response(
                ticket_text=ticket_text,
                category=category,
                priority=priority,
                department=department,
                escalation_level=escalation_level,
                retrieved_docs=retrieved_docs
            )

        # Format and return structured resolution package
        return {
            "customer_response": raw_response,
            "grounded_citations": citations,
            "escalation_level": escalation_level,
            "handled_department": department,
            "response_type": "automated_resolution" if escalation_level < 3 else "escalated_incident_response"
        }

    def _synthesize_grounded_response(
        self,
        ticket_text: str,
        category: str,
        priority: str,
        department: str,
        escalation_level: int,
        retrieved_docs: List[Dict[str, Any]]
    ) -> str:
        """Intelligently synthesizes a precise customer resolution directly from retrieved documents."""
        if not retrieved_docs:
            return (
                "Dear Customer,\n\n"
                f"Thank you for contacting TicketSense Support. Your inquiry has been logged and categorized as "
                f"**{category}** with **{priority} Priority**.\n\n"
                f"Your ticket has been assigned to our **{department}** team. A specialized representative is reviewing "
                "the details of your request and will follow up with you shortly.\n\n"
                "If you have additional context or urgent updates, please reply directly to this message.\n\n"
                "Best regards,\n"
                "TicketSense Support Team"
            )

        top_doc = retrieved_docs[0]
        doc_type = top_doc.get("doc_type", "Document")
        doc_id = top_doc.get("doc_id", "REF")
        doc_title = top_doc.get("title", "")
        content = top_doc.get("content", "")

        response_lines = [
            "Dear Customer,\n",
            "Thank you for contacting TicketSense Support regarding your inquiry.\n"
        ]

        # Specific extraction based on document type
        if doc_type == "KDI":
            # Extract Authoritative Customer Response Template or Resolution section if present
            if "Authoritative Customer Response Template" in content:
                template_section = content.split("Authoritative Customer Response Template")[-1].strip()
                # Clean up markdown quotes or headers
                clean_template = template_section.replace('"', '').strip()
                response_lines.append(f"**Verified Technical Guidance (Ref: {doc_id} - {doc_title}):**\n")
                response_lines.append(clean_template + "\n")
            elif "Verified Step-by-Step Resolution" in content:
                steps_section = content.split("Verified Step-by-Step Resolution")[-1].split("##")[0].strip()
                response_lines.append(f"**Recommended Resolution Steps (Ref: {doc_id} - {doc_title}):**\n")
                response_lines.append(steps_section + "\n")
            else:
                response_lines.append(f"**Knowledge Reference ({doc_id}):**\n{top_doc.get('excerpt', '')}\n")

        elif doc_type == "SOP":
            response_lines.append(f"**Standard Operating Procedure Applied (Ref: {doc_id} - {doc_title}):**\n")
            if "Mandatory Procedure" in content:
                sop_steps = content.split("Mandatory Procedure")[-1].split("##")[0].strip()
                response_lines.append(sop_steps + "\n")
            elif "Standard Verification & Response Procedure" in content:
                sop_steps = content.split("Standard Verification & Response Procedure")[-1].split("##")[0].strip()
                response_lines.append(sop_steps + "\n")
            else:
                response_lines.append(top_doc.get('excerpt', '') + "\n")

        elif doc_type == "Resolved Ticket":
            solution = top_doc.get("solution", "")
            steps = top_doc.get("steps", [])
            response_lines.append(f"**Verified Solution from Prior Case (Ref: {doc_id}):**\n")
            response_lines.append(f"{solution}\n")
            if steps:
                response_lines.append("\n**Action Steps:**")
                for s in steps:
                    response_lines.append(f"- {s}")
                response_lines.append("\n")

        # Routing and SLA notice
        response_lines.append(
            f"\nThis case is managed by our **{department}** under TicketSense SLA. "
            "Please feel free to reach out if you need any additional clarification."
        )
        response_lines.append("\n\nWarm regards,\nTicketSense Support Intelligence")

        return "\n".join(response_lines)
