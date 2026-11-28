# KDI-030: CloudSync Monthly — Battery Troubleshooting

## Problem Description
Customers report issues with CloudSync Monthly related to battery, billing. Analysis of 3 tickets shows this is a recurring pattern.

## Root Cause Analysis
### Battery
- Background sensor polling (heart-rate, GPS) draining battery
- Active Noise Cancellation calibration loops
- Uncalibrated battery gauge reporting erroneous levels

### Billing
- Expired payment method causing dunning failures
- Bank declining transactions as suspicious
- PayPal billing agreement lapses

## Verified Step-by-Step Resolution
1. **Battery Gauge Recalibration**: Charge to 100% with OEM charger, leave 60 min more, discharge to shutdown, recharge to 100%
2. **Firmware Update**: Check companion app for latest firmware (v2.4.1+ fixes GPS polling leak)
3. **Optimized Settings**: Disable Always-On Display during sleep (10PM-7AM), change GPS to Adaptive (5s)
4. **Verify Cancellation**: Billing Console → Subscription History → Identify trigger (dunning_failed, customer_cancel)
5. **Update Payment**: Customer Portal → billing/payment-method → Add new card
6. **Manual Retry**: Billing Console → Retry Payment button
7. **Reactivate**: If cancelled, Admin → Billing → Reactivate Subscription
8. **Goodwill Credit**: Apply one-month credit for dunning notification failures

## Authoritative Customer Response Template
"Dear Customer,

Thank you for contacting TicketSense Support regarding your CloudSync Monthly issue. We have identified this as a known pattern affecting 3 customers and have a verified resolution.

**Resolution Summary:**
1. Battery Gauge Recalibration
2. Firmware Update
3. Optimized Settings

Please follow the steps above. If the issue persists, please reply to this ticket and we will escalate to our Tier 2 specialists.

Warm regards,
TicketSense Support Intelligence"
