# SOP-106: Standard Operating Procedure — Data Loss, Corrupted File & Backup Recovery

## Scope
Customer reports accidental file deletion, data loss after app crash or sync error, corrupted files after upload, or inability to restore from backup snapshot. Covers both individual file recovery and full account backup restoration.

## Classification & Routing
- Category: Technical
- Primary Department: Technical Support → Tier 2 Engineering (for data recovery escalations)
- Urgency: High (business data loss) / Urgent (complete data loss, no accessible backup)
- SLA: First Response < 30 minutes | Recovery Action Initiated < 2 hours

## Mandatory Procedure

### Phase 1: Scope Assessment
1. Determine what was lost:
   - Single file/folder → Version history recovery (self-serve available).
   - Multiple files after crash → Backup snapshot restoration.
   - Full account data → Disaster recovery escalation (Tier 2 + Data Engineering).
2. Identify last known good state (ask customer: when did they last see the data intact?).
3. Check if data is covered by customer's plan version history window:
   - Starter: 7-day history.
   - Professional: 90-day history.
   - Team/Enterprise: 365-day history.

### Phase 2: Self-Serve Recovery Instructions
1. **Individual File Restoration (Version History)**:
   - Navigate to: CloudSync Web → Right-click file/folder → Version History.
   - Select version from timeline → Click "Restore to This Version".
   - File appears in original location within 60 seconds.
2. **Deleted File Recovery (Trash)**:
   - CloudSync Web → Left sidebar → Trash → Locate file → Right-click → Restore.
   - Files remain in Trash for 30 days (Starter), 180 days (Professional+).

### Phase 3: Agent-Assisted Backup Restoration
1. If self-serve fails or data is outside version history window:
   - Admin Portal → Data Recovery Console → Enter customer account ID.
   - Request snapshot list (Tier 2 access required).
   - Identify nearest clean snapshot pre-dating the data loss event.
   - Initiate restore: Creates a restore folder `[AccountName]_Restored_[Timestamp]` without overwriting current files.
2. Notify customer that restoration typically takes 15–60 minutes depending on data volume.
3. Send email notification with restore progress link.

### Phase 4: If No Recovery Possible
1. If data predates version history window and no snapshot exists:
   - Formally confirm data loss in writing to customer.
   - Offer 2 months of service credit as goodwill gesture (Team/Enterprise: escalate to CSM for custom SLA credit).
   - Log incident with tag `DATA_LOSS_CONFIRMED` for internal root cause analysis.
2. For Enterprise customers: Trigger mandatory SLA breach incident report within 24 hours.

## Post-Resolution
- Apply tag `DATA_RECOVERED` or `DATA_LOSS_CONFIRMED`.
- Internal: File incident report if data loss was caused by platform-side bug (not user action). CC Engineering.
- Document recovery method used for knowledge base improvement.
