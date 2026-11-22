# SOP-105: Standard Operating Procedure — Feature Request Intake & Product Engineering Escalation

## Scope
Customer submits a request for a new feature, improvement to existing functionality, or integration with a third-party tool. This SOP governs intake, acknowledgement, prioritization signaling, and communication back to customer.

## Classification & Routing
- Category: Feature Request
- Primary Department: Product Engineering → Customer Experience
- Urgency: Low (standard queue) / Medium (critical workflow blocker)
- SLA: First Response < 4 hours | Product Team Acknowledgement < 3 business days

## Mandatory Procedure

### Step 1: Intake & Duplicate Check
1. Search Jira Product Backlog for existing ticket matching the requested feature.
   - Use search terms from customer's description.
   - If duplicate exists: Link current ticket to existing backlog item. Skip to Step 4.
2. If new feature request: Create backlog item in Jira project `PROD` with issue type `Feature Request`.
   - Title format: `[FR] <Short Feature Description>`
   - Add customer email as a Watcher.
   - Apply label `customer-requested`.

### Step 2: Impact & Feasibility Pre-screening
1. Assess impact scope (use checklist):
   - [ ] Does this affect core product flow or is it supplementary?
   - [ ] Is there a workaround customers can use today? If yes, document and share immediately.
   - [ ] How many customers have requested this? (Check CRM for similar tickets.)
   - [ ] Does this require a third-party API integration? (Flag as `integration-required`)
2. Assign preliminary priority label: `P1-Critical` / `P2-High` / `P3-Normal` / `P4-Low`.

### Step 3: Workaround Delivery (Immediate)
- If a workaround exists, provide it immediately in the ticket response. Example:
  - "While we work on native export, you can currently use the Batch CSV export at Billing → Overview → Export icon (top right) or press Alt+E."
- Document the workaround in the response and in the Jira feature request item.

### Step 4: Customer Communication
1. Confirm receipt: "Thank you for your feature suggestion. We have logged this with our Product Engineering team as request #[PROD-XXXX]."
2. Set realistic expectation: Do not promise delivery dates unless confirmed by Product Manager.
3. Standard language: "We regularly review feature requests in our planning cycles. You will be notified when this feature is on our active roadmap or released."

### Step 5: Ticket Resolution
- Apply tag `FR-LOGGED` and set status to `CLOSED - PENDING PRODUCT REVIEW`.
- Link back to Jira PROD issue in ticket resolution notes.

## Escalation Triggers
- Customer reports feature absence is causing critical business disruption (revenue impact, compliance gap): Escalate to Product Manager directly with tag `FR-CRITICAL-BUSINESS-IMPACT`.
- Enterprise customer on SLA: Route to dedicated Customer Success Manager (CSM) for direct product roadmap discussion.
