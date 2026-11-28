# KDI-033: Identity Portal — Login Troubleshooting

## Problem Description
Customers report issues with Identity Portal related to login, delivery. Analysis of 3 tickets shows this is a recurring pattern.

## Root Cause Analysis
### Login
- Corporate email DMARC/SPF filtering transactional emails
- Expired password reset tokens
- Browser cache/cookie issues

### Delivery
- Carrier transit damage
- Incorrect delivery address
- Signature requirement issues

## Verified Step-by-Step Resolution
1. **Check Email Filters**: Verify transactional emails not in spam/quarantine
2. **Whitelist Domain**: IT admin to allowlist identity.supportcorp.com
3. **SMS Fallback**: Trigger out-of-band SMS verification code
4. **Admin Portal Link**: Generate one-time activation link via admin portal
5. **Carrier Claim**: File damage claim with carrier tracking number
6. **Expedited Replacement**: Dispatch missing items via priority courier
7. **Courtesy Credit**: Apply $20 credit for inconvenience

## Authoritative Customer Response Template
"Dear Customer,

Thank you for contacting TicketSense Support regarding your Identity Portal issue. We have identified this as a known pattern affecting 3 customers and have a verified resolution.

**Resolution Summary:**
1. Check Email Filters
2. Whitelist Domain
3. SMS Fallback

Please follow the steps above. If the issue persists, please reply to this ticket and we will escalate to our Tier 2 specialists.

Warm regards,
TicketSense Support Intelligence"
