# KDI-009: Smart Watch V2 — Fitness Data Sync & Step Count Issues

## Problem Description
Smart Watch V2 is not syncing fitness data (steps, heart rate, sleep) to the companion mobile app. Step count is incorrect or shows zero. Data not updating in real-time on iOS or Android.

## Affected Products
- Smart Watch V2 (all firmware versions prior to v4.1.2)
- Companion App: TicketSense Health (iOS 15+, Android 11+)

## Root Cause Analysis
- **Background App Refresh** disabled for the companion app on iOS/Android — prevents sync daemon from running.
- **Bluetooth LE disconnect** after phone screen lock — OS aggressive power management kills BLE socket.
- **Corrupted local fitness cache** — sync manifest checksum mismatch after partial sync causes rollback loop.
- **Stale OAuth token** between watch firmware and cloud health gateway (expires after 30 days without re-auth).
- **Step counter calibration drift** — occurs after factory reset or firmware update without stride recalibration.

## Verified Step-by-Step Resolution

### Phase 1: Force Sync & App Reset
1. **Force Manual Sync**:
   - Open TicketSense Health app → Tap your watch name → Pull down to refresh.
   - If sync spinner runs > 60 seconds and stalls → Force-quit app completely.
2. **Clear App Cache**:
   - **Android**: Settings → Apps → TicketSense Health → Storage → Clear Cache (NOT Clear Data).
   - **iOS**: Delete and reinstall the app (health data is preserved in Apple Health / Google Fit).
3. **Re-pair Watch**:
   - On watch: Settings → About → Factory Reset Bluetooth Pairing.
   - On phone: Forget the watch from Bluetooth settings → Re-pair via Health app.

### Phase 2: OS Permission Fixes
4. **Enable Background App Refresh (iOS)**:
   - Settings → General → Background App Refresh → Toggle ON for TicketSense Health.
5. **Disable Battery Optimization (Android)**:
   - Settings → Battery → Battery Optimization → Find TicketSense Health → Select "Don't Optimize".
6. **Grant Location Permission**: Health app requires "Always Allow" location for GPS step tracking accuracy.

### Phase 3: Step Calibration
7. **Recalibrate Step Stride**:
   - In Health app → Watch Settings → Fitness → Stride Length → Enter your height manually.
   - Walk 50 steps in a straight line → Tap "Calibrate" to record actual stride.
8. **Firmware Update**:
   - Ensure watch is on firmware v4.1.2 or later (fixes step algorithm drift bug introduced in v4.0.8).
   - Settings → System → Software Update (watch must be on charger with >30% battery).

## Authoritative Customer Response Template
"Dear Customer,

Thank you for contacting us about your Smart Watch V2 fitness sync issue. This is a known configuration issue, not a hardware defect.

**Immediate Fix:** Please follow these steps:
1. Force-quit the TicketSense Health app on your phone, then reopen it and pull down to refresh.
2. On Android: Disable battery optimization for the app. On iOS: Enable Background App Refresh.
3. If data still doesn't appear, please recalibrate your step stride in the app settings.
4. Update your watch firmware to v4.1.2 or later via Settings → System → Software Update.

Your fitness data for missed days will backfill automatically once sync is restored (up to 7 days of history).

Warm regards,
TicketSense Technical Support"
