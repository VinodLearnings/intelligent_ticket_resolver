# KDI-007: Subscription Plan Management — Upgrade, Downgrade & Cancellation

## Problem Description
Customer wants to upgrade to a higher tier, downgrade to a lower plan, pause billing, or fully cancel their subscription. Customer may also be confused about prorated billing, feature access after downgrade, or refund eligibility on annual plans.

## Plan Tiers Reference

| Plan         | Price        | Storage | Users | Key Features                                 |
|-------------|-------------|---------|-------|----------------------------------------------|
| Starter      | Free         | 5 GB    | 1     | Basic sync, 7-day version history            |
| Professional | $12/mo       | 100 GB  | 1     | Full sync, 90-day history, priority support  |
| Team         | $25/mo/seat  | 1 TB    | ≤50   | Shared workspaces, admin panel, SSO          |
| Enterprise   | Custom       | Custom  | 50+   | BYOK, HIPAA BAA, SLA guarantee, dedicated CSM|

## Proration Policy
- **Upgrade (mid-cycle)**: Customer is charged the prorated difference immediately. Access to new tier granted instantly.
- **Downgrade (mid-cycle)**: New lower rate applies from next billing cycle. No refund for unused days at higher tier.
- **Annual plan cancellation**: Refunds available within 30 days of purchase. After 30 days: service continues to end of term, no cash refund (account credit may be issued at discretion).
- **Monthly plan cancellation**: Cancel anytime. Access continues to end of paid period. No partial refund.

## Verified Step-by-Step Resolution

### Upgrade
1. Customer Portal → Billing → Change Plan → Select target plan → Confirm.
2. Proration amount is displayed before confirmation. Charge appears on card within 2 hours.
3. All new features available immediately post-confirmation.

### Downgrade
1. Customer Portal → Billing → Change Plan → Select lower plan → Confirm.
2. If customer storage usage exceeds new plan limit: advise to delete or archive files first (feature lockout occurs if over quota at next cycle).
3. Downgrade effective from next billing renewal date.

### Cancellation
1. Customer Portal → Billing → Cancel Subscription → Select reason (required for survey).
2. Send retention offer if customer is cancelling due to price: offer 20% discount for 3 months (Team plan) or 1 month free (Professional).
3. If customer confirms cancel: Set status to `CANCELLED - END_OF_TERM`. Do not delete account data for 90 days per data retention policy.
4. Send cancellation confirmation email with data export link (account data download valid for 30 days).

## Authoritative Customer Response Template
"Your plan change has been processed successfully. [For upgrades:] Your new features are now active and your card has been charged the prorated amount of $X for the remainder of this billing cycle. [For downgrades:] Your plan will change to [Plan Name] at the start of your next billing cycle on [Date]. No action is needed. If you have any questions about your invoice, please do not hesitate to contact our Billing team."
