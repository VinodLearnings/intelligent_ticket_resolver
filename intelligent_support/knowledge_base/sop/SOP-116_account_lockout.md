# SOP-116: Account Lockout & Access Recovery

## Scope
Customer cannot access account due to failed login, password reset failures, or security locks.

## SLA & Priority
- First response < 1 hour. Access restoration < 2 hours.

## Mandatory Procedure
1. **Identify Lockout Cause**:
   - Admin Portal → Account Management → Search by email
   - Check status: `FAILED_LOGIN_LIMIT`, `PASSWORD_RESET_EXPIRED`, `SECURITY_HOLD`

2. **Resolution by Cause**:
   - **Failed Login**: Clear lockout, send password reset link
   - **Expired Reset**: Generate new reset link, send via SMS if email blocked
   - **Security Hold**: Require supervisor approval for `FRAUD_SUSPECTED` or `TOS_VIOLATION`

3. **Corporate Email Issues**:
   - Check SendGrid bounce logs for customer email
   - Confirm DNS SPF/DMARC pass status
   - Trigger out-of-band SMS verification
   - Advise IT admin to allowlist identity.supportcorp.com

4. **Confirmation**:
   - Verify customer can login successfully
   - Apply tag `ACCT-ACCESS-RESTORED`

## Post-Resolution Actions
- Apply resolution tag to ticket
- Update knowledge base if new pattern identified
- Notify product team for recurring hardware issues
