# KDI-004: Account Login, Password Reset & Access Recovery

## Problem Description
Customer cannot log in to their account: password reset link not received, account locked after failed attempts, 2FA device lost, or SSO/OAuth token expired.

## Root Cause Analysis
- **Email delivery failure**: Transactional reset email filtered by corporate DMARC/SPF policy or landing in spam.
- **Account lockout**: Brute-force protection locks account after 5 consecutive failed login attempts (cooldown: 30 minutes auto-unlock).
- **Expired 2FA device**: Lost authenticator app or replacement phone without backup codes.
- **SSO integration fault**: SAML assertion expired or Identity Provider (IdP) metadata out-of-sync.
- **Stale session token**: Cached OAuth token from prior session rejected after server-side forced revocation.

## Verified Step-by-Step Resolution

### Scenario A: Reset Email Not Arriving
1. **Check email logs**: Query SendGrid/Mailgun bounce log for the customer's email address. Look for DMARC reject or SPF fail.
2. **Trigger SMS fallback**: If corporate domain is blocking, use admin portal to send one-time PIN via SMS to registered phone number.
3. **Allowlist advisory**: Advise customer's IT admin to allowlist the sending domain `@identity.supportcorp.com` and IP range `198.51.100.0/24`.
4. **Manual link generation**: Via admin panel → User Management → Generate Secure Login Link (valid 15 minutes, single use).

### Scenario B: Account Locked
1. **Admin unlock**: Admin Portal → Account Security → Search user → Click "Force Unlock & Reset Attempts".
2. **Confirm identity**: Ask customer to confirm last 4 digits of registered phone or last login date before unlocking.
3. **Issue temporary password**: Generate one-time temporary password (expires in 60 minutes) and deliver via verified SMS.

### Scenario C: Lost 2FA Device
1. **Backup codes check**: Ask customer if they saved backup codes during 2FA setup.
2. **Identity verification**: Request government-issued ID or verify via registered payment method (last 4 digits).
3. **2FA device reset**: Admin Portal → User → Security → Remove 2FA Device → Customer re-enroll on next login.

### Scenario D: SSO/SAML Fault
1. **Re-sync IdP metadata**: Admin → SSO Configuration → Refresh IdP Metadata XML from customer's Identity Provider.
2. **Certificate expiry check**: Validate SAML signing certificate expiry date — renew if within 30 days.
3. **Fallback login**: Temporarily enable direct password login bypass for the user while SSO is remediated.

## Authoritative Customer Response Template
"Your account has been securely unlocked and a temporary access link has been generated. Please use the link provided within 15 minutes to set your new password. If your corporate email system is filtering our messages, please ask your IT administrator to allowlist our sending domain @identity.supportcorp.com. If you need any further assistance, please do not hesitate to contact us."
