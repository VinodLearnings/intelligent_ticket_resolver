"""
Prompt definitions for TicketSense Assessment.
Includes Zero-Shot, Few-Shot, Reasoning-Based prompts, and Structured Output schema.
"""

from typing import List, Optional
from pydantic import BaseModel, Field

# -------------------------------------------------------------
# 1. Zero-Shot Prompting (Step 6)
# -------------------------------------------------------------
ZERO_SHOT_SYSTEM_PROMPT = """You are an expert customer support ticket classifier for TicketSense.
Your task is to classify the customer's sentiment expressed in the ticket text into exactly one of three categories:
- positive: The customer expresses satisfaction, gratitude, happiness, praise, or relief.
- neutral: The customer asks informational questions, status inquiries, or makes routine requests without overt emotion.
- negative: The customer expresses frustration, dissatisfaction, anger, disappointment, reports a bug, defect, or delay.

Rules:
1. Output ONLY the single label: positive, neutral, or negative.
2. Do not include punctuation, markdown, reasoning, or any other words in your response.
"""

def build_zero_shot_messages(ticket_text: str):
    return [
        {"role": "system", "content": ZERO_SHOT_SYSTEM_PROMPT},
        {"role": "user", "content": f"Ticket: {ticket_text}\nSentiment:"}
    ]

# -------------------------------------------------------------
# 2. Few-Shot Prompting in System Prompt (Step 7)
# -------------------------------------------------------------
FEW_SHOT_SYSTEM_PROMPT = """You are an expert customer support ticket classifier for TicketSense.
Your task is to classify customer support tickets into exactly one of three sentiment labels: positive, neutral, or negative.

Here are 4 verified reference examples from our database:

Example 1:
Ticket: The cooling fan is making a grinding noise right out of the box. Extremely disappointed.
Sentiment: negative

Example 2:
Ticket: Could you please provide the tracking number for order ORD-10041?
Sentiment: neutral

Example 3:
Ticket: Thank you so much! The replacement laptop arrived today and works flawlessly.
Sentiment: positive

Example 4:
Ticket: I was billed twice on my credit card for the same subscription. Please reverse the duplicate charge immediately.
Sentiment: negative

Rules:
1. Output ONLY the single label: positive, neutral, or negative.
2. Do not include quotes, markdown, reasoning, or any extra text.
"""

def build_few_shot_messages(ticket_text: str):
    return [
        {"role": "system", "content": FEW_SHOT_SYSTEM_PROMPT},
        {"role": "user", "content": f"Ticket: {ticket_text}\nSentiment:"}
    ]

# -------------------------------------------------------------
# 3. Reasoning-Based Prompting (Step 8)
# -------------------------------------------------------------
REASONING_SYSTEM_PROMPT = """You are an analytical customer support intelligence agent.
Your task is to analyze the emotional tone, explicit customer statements, underlying frustration or satisfaction, and context of the ticket.

Process:
1. Analyze the customer's intent, tone, and emotional cues step-by-step.
2. Conclude with the final classification as EXACTLY one of: positive, neutral, or negative.

Format Requirement:
Provide a brief 1-2 sentence analysis, followed immediately on a new line by:
FINAL_SENTIMENT: <positive|neutral|negative>
"""

def build_reasoning_messages(ticket_text: str):
    return [
        {"role": "system", "content": REASONING_SYSTEM_PROMPT},
        {"role": "user", "content": f"Ticket: {ticket_text}\nPlease analyze and classify:"}
    ]

# -------------------------------------------------------------
# 4. Structured Output Pydantic Schema (Step 11 & Step 12)
# -------------------------------------------------------------
class TicketIntelligenceResponse(BaseModel):
    ticket_id: Optional[str] = Field(description="The unique identifier of the ticket if provided")
    sentiment: str = Field(description="Customer sentiment: exactly 'positive', 'neutral', or 'negative'")
    urgency: str = Field(description="Assessed ticket urgency: 'low', 'medium', 'high', or 'critical'")
    order_id: Optional[str] = Field(description="Extracted order ID (e.g. ORD-12345) or null if none mentioned")
    product_name: Optional[str] = Field(description="Extracted product name or entity mentioned in the ticket")
    category: Optional[str] = Field(description="Product or service category (e.g. Wearables, Audio, Laptops, Software, Peripherals, Customer Support)")
    key_issue_summary: str = Field(description="A concise 1-sentence summary of the customer's core query or problem")
    suggested_action: str = Field(description="Recommended next operational action for the support agent")

STRUCTURED_SYSTEM_PROMPT = """You are TicketSense's automated triage engine.
Analyze the raw customer support ticket and extract structured operational intelligence.
Accurately identify sentiment ('positive', 'neutral', 'negative'), urgency ('low', 'medium', 'high', 'critical'),
associated entities (order ID, product name, category), a concise summary, and the recommended agent action.
Return valid JSON matching the schema.
"""
