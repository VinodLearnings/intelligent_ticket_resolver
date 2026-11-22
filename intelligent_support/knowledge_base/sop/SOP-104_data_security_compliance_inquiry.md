# SOP-104: Standard Operating Procedure - Data Security & Encryption Inquiries

## Scope
Handling customer inquiries concerning data encryption at rest, encryption in transit, SOC 2 compliance, and security certifications.

## Classification & Routing
- Category: General / Technical
- Primary Department: Security & Compliance
- Urgency: Low / Informational
- Target First Response Time: < 2 hours

## Standard Verification & Response Procedure
1. **Scope the Inquiry**:
   - Verify if customer asks about:
     - At-rest encryption (AES-256)
     - In-transit encryption (TLS 1.3)
     - Regulatory compliance (SOC 2, ISO 27001, GDPR, HIPAA)
     - Enterprise Key Management (BYOK / KMS)
2. **Retrieve Approved Technical Specs**:
   - Reference KDI-005 for exact cipher suites, HSM certifications, and cryptographic architecture.
   - Do NOT share confidential internal network topology or penetration testing vulnerability logs.
3. **Customer Resolution Delivery**:
   - Provide direct affirmative answer confirming AES-256 at rest and TLS 1.3 in transit.
   - Provide link to public Security Portal and Compliance Portal (https://cloudsync.internal/security).
   - Offer NDA-gated SOC 2 Type II report access for verified enterprise accounts upon request.
4. **Ticket Resolution Tag**:
   - Apply tag `SEC-COMPLIANCE-ANSWERED` and resolve ticket.
