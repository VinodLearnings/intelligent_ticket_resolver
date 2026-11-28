# SOP-108: Duplicate Billing & Refund Resolution

## Scope
Customer reports being charged multiple times for same subscription/invoice period.

## SLA & Priority
- Initial response < 30 minutes. Refund execution < 2 business hours.

## Mandatory Procedure
1. **Verification**:
   - Query payment gateway (Stripe/PayPal) with customer email/order reference
   - Identify transaction IDs: Confirm duplicate timestamp (charges within 10 min, identical amount)

2. **Immediate Mitigation**:
   - Issue instantaneous reversal on duplicate transaction via Billing Console
   - Do NOT cancel the legitimate active subscription

3. **Customer Communication**:
   - Send confirmation email with:
     - Reversal Transaction Reference Number
     - Refund timeline (3-5 business days depending on issuing bank)
     - Apology and confirmation that recurring profile is active

4. **Post-Incident**:
   - Add tag `FIN-DUP-RESOLVED` and close ticket

## Post-Resolution Actions
- Apply resolution tag to ticket
- Update knowledge base if new pattern identified
- Notify product team for recurring hardware issues
