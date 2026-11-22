# KDI-015: CloudSync — Subscription Payment Failure, Dunning & Reactivation

## Problem Description
Customer's CloudSync subscription was cancelled or suspended without their request. Account shows "Suspended" or "Payment Failed" status. Customer is still being charged for a cancelled subscription, or cannot access their data due to subscription lapse.

## Root Cause Analysis
- **Expired payment method**: Credit/debit card on file expired. Our billing system (Stripe) attempts 3 retries over 7 days (dunning cycle) before suspending the account.
- **Bank declined**: Issuing bank blocked the transaction as "suspicious activity" (common with international charges or new subscription amounts).
- **Billing email not delivered**: Dunning failure warnings sent to billing email which may be different from login email or may be filtering to spam.
- **PayPal billing agreement lapse**: PayPal pre-approved billing agreements require periodic re-authorization; agreement expired silently.
- **Customer-initiated but unintended**: Cancellation triggered accidentally via self-service portal, or by another team member with account access.

## Verified Step-by-Step Resolution

### Account Reactivation
1. **Verify Cancellation Reason**:
   - Admin Portal → Billing Console → Account ID → Subscription History → Identify cancellation trigger (dunning_failed, customer_cancel, payment_declined).
2. **Update Payment Method**:
   - Customer Portal: portal.cloudsync.com/billing/payment-method
   - Add new card or update expiry date.
   - Card must pass Luhn check and 3D Secure authorization.
3. **Manual Charge Retry**:
   - After customer updates payment: Admin Portal → Billing Console → Subscription → "Retry Payment" button.
   - Alternatively, customer can initiate from portal.cloudsync.com/billing/retry-payment.
4. **Reactivate Subscription**:
   - If subscription was fully cancelled (not just suspended): Admin → Billing → "Reactivate Subscription" → Confirm plan type (Professional/Team/Enterprise).
   - Reactivation preserves all existing data and sync history.

### Goodwill Resolution
5. **Apply Missed-Month Credit**:
   - For dunning failures where customer was not notified: Apply one-month credit (plan value) to account as goodwill.
   - Admin Portal → Billing → Credits → Add Credit → Amount: [plan monthly cost] → Reason: "Dunning notification failure — goodwill credit".
6. **Enable 30-Day Expiry Warning**:
   - Admin → Account Settings → Billing Notifications → Enable: "Card expiring in 30 days" email.
   - This prevents future dunning failures.

### "Still Being Charged After Cancellation" Case
7. **Verify Actual Cancellation Date**:
   - Billing Console → Subscription → "Effective Cancellation Date".
   - Charges before this date are valid; charges after are eligible for full refund.
8. **Issue Refund for Post-Cancellation Charges**:
   - Identify erroneous charge transaction IDs.
   - Admin → Billing → Transactions → [Transaction ID] → "Refund" → Full Amount.
   - Refund timeline: 3-5 business days depending on bank.

## Authoritative Customer Response Template
"Dear Customer,

Thank you for contacting us about your CloudSync subscription issue. I've looked into your account and can see exactly what happened.

**What Occurred:** Your subscription was suspended due to a payment failure (your card ending in XXXX expired). Our system sent dunning notifications to your billing email, but it appears these may not have reached you.

**What We're Doing:**
1. Your account has been fully reactivated — all your data is intact and sync is restored.
2. We've applied a one-month credit of $XX to your account for the inconvenience.
3. We've enabled proactive expiry warnings so you'll be notified 30 days before your card expires in future.

Please update your payment method at: portal.cloudsync.com/billing/payment-method to ensure uninterrupted service going forward.

We apologize for the disruption this caused to your workflow.

Warm regards,
TicketSense Billing Support"
