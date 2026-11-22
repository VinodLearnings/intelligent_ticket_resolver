# KDI-003: CloudSync Application Crashes and Synchronization Conflicts

## Problem Description
CloudSync mobile application crashes when opening Account Settings or reports recurring sync conflict error code ERR_SYNC_409.

## Root Cause Analysis
- Corrupted local SQLite state database following app update v3.1.2.
- Conflict between simultaneous multi-device offline file edits.
- Stale OAuth token failure in identity service.

## Verified Step-by-Step Resolution
1. **Force Session Refresh**:
   - Navigate to https://cloudsync.internal/session-reset -> Click "Revoke Mobile Tokens".
2. **Clear Application Cache**:
   - iOS: Settings -> CloudSync -> Toggle "Clear Cache on Next Launch" -> Force kill and reopen app.
   - Android: Settings -> Apps -> CloudSync -> Storage -> Clear Cache (Do NOT clear user data).
3. **Database Re-indexing**:
   - In desktop CloudSync: Hold Ctrl+Shift and right-click sync icon -> Select "Repair Local Index".
4. **Permanent Fix**:
   - Update to CloudSync v3.1.4 which contains the database schema migration hotfix.
