# SOP-103: Standard Operating Procedure — Account Suspension & Reinstatement

## Scope
Applicable when a customer's account has been suspended due to: payment failure (dunning cycle exhausted), terms of service violation flag, security lockout, or administrative hold. Also covers handling disputes where customer claims suspension was an error.

## Classification & Routing
- Category: Account / Billing
- Primary Department: Account Security & Access
- Urgency: High (customer locked out) / Low (self-reported compliance query)
- SLA: First Response < 1 hour | Reinstatement Action < 2 hours (payment hold) or < 24 hours (ToS review)

## Mandatory Procedure

### Phase 1: Suspension Reason Identification
1. **Admin Portal → Account Management → Search by email or account ID.**
2. Identify suspension trigger from status tag:
   - `DUNNING_FAILED` — Payment failed across all retry attempts (Day 1, Day 3, Day 7).
   - `TOS_VIOLATION_FLAG` — Automated or manual flag for content/usage policy breach.
   - `ADMIN_HOLD` — Manual hold placed by compliance or security team.
   - `FRAUD_SUSPECTED` — Triggered by fraud detection engine (unusual login location, payment anomaly).
3. **Do NOT reinstate** `TOS_VIOLATION_FLAG` or `FRAUD_SUSPECTED` accounts without supervisor approval.

### Phase 2: Payment Failure Resolution
1. Notify customer via email with link to update payment method: `portal.supportcorp.com/billing/payment-method`.
2. Once customer updates payment method, trigger manual retry via Billing Console → Retry Charge.
3. On successful charge: Set account status to `ACTIVE`. Access restored within 5 minutes.
4. Send confirmation email: include charge amount, invoice link, and next billing date.
5. Apply tag `DUNNING_REINSTATED` and log resolution note.

### Phase 3: ToS / Fraud Hold Review
1. Retrieve automated flag evidence from Security Console.
2. If flag is confirmed as false-positive: Clear flag, reinstate account, apply `FALSE_POSITIVE_CLEARED` tag.
3. If flag is legitimate violation: Escalate to Compliance Team (compliance@supportcorp.com) with case evidence. Do not reinstate without written approval.
4. Customer communication: Acknowledge receipt, state review in progress (< 24 hours), do not reveal internal fraud scores.

## Post-Resolution Actions
- Apply resolution tag to ticket: `ACCT-REINSTATED` or `ACCT-SUSPENDED-CONFIRMED`.
- If reinstated due to payment: Check if any scheduled jobs/automations were paused — trigger re-queue.
- Offer customer a 7-day grace extension on annual plan if suspension was due to payment processing error on our side.
