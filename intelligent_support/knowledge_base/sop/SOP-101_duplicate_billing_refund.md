# SOP-101: Standard Operating Procedure - Duplicate Billing & Immediate Refund

## Scope
Applicable whenever a customer reports being charged multiple times for the same subscription or invoice period.

## SLA & Priority
- Urgency: High / Urgent
- Initial Agent Response: < 30 minutes
- Refund Execution: < 2 business hours

## Mandatory Procedure
1. **Verification**:
   - Query payment gateway (Stripe/PayPal) with customer email or order reference (e.g. ORD-xxxxx).
   - Identify transaction IDs: Confirm duplicate timestamp (charges within 10 minutes of each other with identical amount).
2. **Immediate Mitigation**:
   - Issue instantaneous reversal on the duplicate transaction charge via Billing Console.
   - Do NOT cancel the legitimate active subscription.
3. **Customer Communication**:
   - Send confirmation email containing:
     - Reversal Transaction Reference Number
     - Refund timeline (typically 3-5 business days depending on customer's issuing bank)
     - Sincere apology and confirmation that recurring profile is active without interruption.
4. **Post-Incident Log**:
   - Add tag `FIN-DUP-RESOLVED` and close ticket.
