# KDI-012: ERP Lite — Invoice Export Workflow & UI Navigation Guide

## Problem Description
Customers report it takes "10 clicks" to export an invoice from ERP Lite. The batch export feature is not discoverable. Users are manually downloading invoices one by one. Confusion about the invoice export, PDF generation, and CSV bulk download workflows.

## Root Cause Analysis
- **UI discoverability issue** — The Quick Batch Export button (top-right corner of Billing Overview) was added in v2.8 but was not prominently labeled. Users continue using the legacy row-by-row download workflow.
- **Role permission gap** — Users with "Viewer" role cannot see the export dropdown; they need "Billing Operator" role minimum.
- **Filter state memory bug** — After applying date filters, the export scope doesn't update until page refresh (fixed in v3.0.2).

## Verified Step-by-Step Resolution

### Batch Export (v2.8+)
1. **Navigate to Batch Export**:
   - Main Menu → Billing → Overview.
   - Look for the **cloud-with-down-arrow icon** (↓☁) in the top-right corner of the invoice table.
   - Click it → Select "Export All" or "Export Filtered".
2. **Keyboard Shortcut**: Press **Alt + E** anywhere on the Billing page to trigger Quick Export dialog.
3. **Export Format Selection**:
   - **CSV**: For spreadsheet analysis (Excel, Google Sheets).
   - **PDF Bundle**: Individual PDFs zipped together.
   - **JSON**: For API integration or accounting software import.
4. **Date Range Filter**:
   - Apply date range FIRST → Refresh page → Then Export (workaround for filter-state bug in v3.0.1 and earlier).

### Single Invoice Export (Legacy Workflow)
5. **Quick Single Export**:
   - Billing → Invoices → Find invoice → Click ⋮ (three dots) → "Download PDF" or "Send to Email".
6. **Invoice Email Delivery**:
   - Customer Portal → Account → Billing Email → Confirm email address is correct.
   - Re-send invoice: Admin Panel → Billing → Invoice ID → "Resend" button.

### Scheduled Export (v3.0+)
7. **Automated Monthly Export**:
   - Billing → Export Settings → Schedule → Set to "1st of each month" → Email to: accounting@yourcompany.com.
   - Supported formats: CSV, PDF, XLSX.

### Role Permissions
8. **If Export Button Not Visible**:
   - Admin must grant "Billing Operator" or higher role: Admin Panel → Users → [Username] → Role → "Billing Operator".

## Authoritative Customer Response Template
"Dear Customer,

Thank you for letting us know about the invoice export confusion in ERP Lite. We hear you — the old workflow was indeed too many clicks!

**The Quick Fix — Batch Export:**
1. Go to Billing → Overview in ERP Lite.
2. Look for the download icon (↓☁) in the top-right corner of the invoice table.
3. OR press **Alt + E** as a keyboard shortcut for instant export.

This exports all invoices (or filtered by date) in one click as CSV, PDF, or Excel.

We've also logged your feedback with our UX team to make this button more prominent in the next UI update (v3.1).

Warm regards,
TicketSense Support Team"
