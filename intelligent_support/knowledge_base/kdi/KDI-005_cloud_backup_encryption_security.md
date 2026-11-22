# KDI-005: Cloud Backup Encryption, Data Privacy & Security Architecture

## Topic Overview
Clarification on encryption standards, cryptographic security at rest and in transit, and compliance frameworks for CloudSync and enterprise cloud backups.

## Encryption at Rest Specification
- **Algorithm**: Advanced Encryption Standard with 256-bit keys (AES-256-GCM).
- **Key Management**: Hardware Security Modules (HSMs) certified to FIPS 140-2 Level 3.
- **Envelope Encryption**: Each backup payload is encrypted using a unique individual Data Encryption Key (DEK). The DEK is encrypted under a customer-specific Key Encryption Key (KEK) managed in cloud KMS.
- **Zero-Knowledge Architecture**: Customer data files, metadata, and backup snapshots are encrypted prior to being persisted onto NVMe block and object storage.
- **BYOK (Bring Your Own Key)**: Enterprise customers on annual plans can integrate their own AWS KMS or Azure Key Vault keys.

## Encryption in Transit Specification
- **Transport Security**: Enforced TLS 1.3 (with fallback to TLS 1.2 minimum).
- **Ciphers**: ECDHE-RSA-AES128-GCM-SHA256 and ECDHE-ECDSA-AES256-GCM-SHA384 with Perfect Forward Secrecy (PFS).
- HTTP Strict Transport Security (HSTS) with preloading enabled across all cloud subdomains.

## Certifications & Regulatory Compliance
- **SOC 2 Type II**: Audited annually across Security, Confidentiality, and Availability trust principles.
- **ISO/IEC 27001:2022**: Information Security Management System certification.
- **GDPR & CCPA**: Fully compliant with Right to Erasure, Data Portability, and zero unauthorized third-party tracking.
- **HIPAA**: Business Associate Agreements (BAA) available for healthcare enterprise accounts.

## Authoritative Customer Response Template
"Yes, all CloudSync backups are completely encrypted at rest using industry-standard AES-256 encryption with FIPS 140-2 Level 3 Hardware Security Module key management. Furthermore, all data in transit between your devices and our cloud servers is secured using TLS 1.3 with Perfect Forward Secrecy. Our cloud infrastructure maintains annual SOC 2 Type II and ISO 27001 certifications. You can review and download our full Security Whitepaper and SOC 2 compliance summary at https://cloudsync.internal/security."
