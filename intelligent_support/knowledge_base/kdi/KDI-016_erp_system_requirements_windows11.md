# KDI-016: ERP Lite — System Requirements, Windows 11 & macOS Compatibility

## Problem Description
Customer asking about ERP Lite system requirements for Windows 11. ERP Lite crashes on startup on Windows 11 or M1/M2 Mac. Performance is slow. Customer asking about browser-based access vs. native client.

## System Requirements

### Minimum Requirements
| Component | Minimum | Recommended |
|-----------|---------|-------------|
| OS | Windows 10 (22H2) or macOS 12 Monterey | Windows 11 23H2 or macOS 14 Sonoma |
| CPU | Intel Core i3 (8th gen) / AMD Ryzen 3 | Intel Core i5 (12th gen) / M2 |
| RAM | 4 GB | 8 GB or more |
| Storage | 2 GB free (app) + 10 GB (data) | SSD with 50 GB free |
| Browser | Chrome 120+ / Edge 120+ / Firefox 121+ | Latest Chrome or Edge |
| Internet | 5 Mbps | 25 Mbps for multi-user |

### Windows 11 Compatibility
- **ERP Lite v3.0+**: Fully compatible with Windows 11 (all editions including 11 Pro 23H2).
- **ERP Lite v2.x**: Requires compatibility mode — Right-click ERP Lite shortcut → Properties → Compatibility → Run as Windows 10.
- **Known Issue (Fixed in v3.0.4)**: ERP Lite v3.0.0–3.0.3 crashes on Windows 11 with NVIDIA GPU due to DirectX 12 Ultimate renderer conflict. Update to v3.0.4+.
- **Windows Defender**: Add ERP Lite install directory to exclusions to prevent false-positive quarantine of the local SQLite database file.

### macOS Compatibility
- **Apple Silicon (M1/M2/M3)**: ERP Lite v3.0+ is a Universal binary — runs natively on Apple Silicon, no Rosetta 2 needed.
- **ERP Lite v2.x on Apple Silicon**: Requires Rosetta 2 — install via Terminal: `softwareupdate --install-rosetta`
- **macOS Permissions**: First launch requires granting access to: Documents folder, Calendar (for deadline tracking), Notifications, Local Network (for multi-user LAN mode).
- **macOS Gatekeeper**: If blocked — System Settings → Privacy & Security → "Open Anyway" after first blocked launch attempt.

## Installation & Update Instructions

### Fresh Installation
1. Download from: erplite.ticketsense.com/download (always latest stable build)
2. Windows: Run installer as Administrator (right-click → "Run as administrator")
3. macOS: Move to /Applications folder. First launch may take 30-45 seconds while indexing initial database.

### Upgrading from v2.x to v3.0
4. **Backup First**: ERP Lite → File → Backup Database → Save to external location.
5. **In-place upgrade**: The v3.0 installer detects existing v2.x and migrates data automatically.
6. **Verify after upgrade**: Check Billing → Overview and confirm invoice history is intact.

### Browser-Based Access (No Installation)
7. ERP Lite offers a **web-based client** at: app.erplite.ticketsense.com
   - Supports Chrome 120+, Edge 120+, Firefox 121+, Safari 17+.
   - Full feature parity with desktop client for Billing, HR, and Inventory modules.
   - Requires internet connection (no offline mode in web version).
   - Login with same credentials as desktop client.

## Authoritative Customer Response Template
"Dear Customer,

Thank you for your inquiry about ERP Lite compatibility.

**Windows 11**: ERP Lite v3.0.4 or later is fully compatible with Windows 11. If you're running an older version, please update to v3.0.4 from erplite.ticketsense.com/download — it resolves the Windows 11 startup crash.

**Mac (M1/M2)**: ERP Lite v3.0+ runs natively on Apple Silicon without Rosetta. Download the latest version and move it to your /Applications folder.

**Browser Access**: You can also use ERP Lite directly in your browser at app.erplite.ticketsense.com — no installation needed, same features.

Please let us know your current version and OS version if you're still experiencing issues and we'll assist further.

Warm regards,
TicketSense Technical Support"
