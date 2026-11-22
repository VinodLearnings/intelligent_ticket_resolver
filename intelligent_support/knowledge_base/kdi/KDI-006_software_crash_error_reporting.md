# KDI-006: Application Crash, Error Codes & Software Failure Diagnosis

## Problem Description
Customer reports application crashing on launch or mid-session, receiving specific error codes (ERR_*, HTTP 5xx, exception stack traces), or software becoming unresponsive (UI freeze/hang).

## Common Error Codes Reference

| Error Code       | Description                                 | Primary Cause                              |
|-----------------|---------------------------------------------|--------------------------------------------|
| ERR_SYNC_409    | Sync conflict - concurrent edit collision    | Multi-device offline edit without merge    |
| ERR_AUTH_401    | Authentication token invalid/expired         | OAuth token revoked or stale session       |
| ERR_NET_TIMEOUT | Network request timed out                   | Intermittent ISP issue or firewall block   |
| ERR_DISK_507    | Insufficient storage on device              | Local cache or backup partition full       |
| ERR_DB_CORRUPT  | Local database integrity check failed        | Incomplete update or abrupt power loss     |
| HTTP 502/503    | Service temporarily unavailable             | Server maintenance or upstream outage      |

## Root Cause Analysis
- Incomplete update installation leaving mixed binary versions on disk.
- Corrupted local SQLite database or Electron app cache.
- Memory leak in background service after extended session (>12 hours).
- Antivirus false-positive quarantining application DLL or executable.
- Incompatible GPU driver version causing render pipeline crash.

## Verified Step-by-Step Resolution

### Step 1: Collect Diagnostic Info
- Request customer to share: OS version, app version, error code (if any), and crash timestamp.
- Ask customer to send crash log: `%AppData%\TicketSense\logs\crash_latest.log` (Windows) or `~/Library/Logs/TicketSense/` (macOS).

### Step 2: Clear Application State
- Close the application completely (check system tray / Task Manager for background process).
- Navigate to: `%AppData%\TicketSense\cache\` and delete all files in the `temp` subfolder (do NOT delete `user_data`).
- Relaunch application and attempt to reproduce the error.

### Step 3: Repair / Reinstall
- **Windows**: Control Panel → Programs → TicketSense → Change → Repair.
- **macOS**: Re-download latest `.dmg` from portal, drag to Applications to overwrite.
- **Linux**: Run `sudo apt install --reinstall ticketsense` or `flatpak update com.supportcorp.TicketSense`.

### Step 4: Check Antivirus Exclusions
- Add the following to antivirus exclusion list:
  - `C:\Program Files\TicketSense\`
  - `%AppData%\TicketSense\`
- Temporarily disable real-time protection and re-test launch.

### Step 5: GPU Driver Fallback
- If crash occurs specifically on UI load, right-click app shortcut → Properties → Compatibility → Disable hardware acceleration.
- Update GPU drivers from manufacturer site (NVIDIA: GeForce Experience, AMD: Radeon Software, Intel: Intel Driver & Support Assistant).

## Authoritative Customer Response Template
"We have identified the cause of the application crash. Please follow these steps to restore normal functionality: [insert steps]. Our latest stable release v3.2.1 contains patches for the most common crash scenarios. If the issue persists after reinstallation, please send your crash log file from %AppData%\TicketSense\logs\ and our Tier 2 engineering team will perform a detailed analysis within 4 business hours."
