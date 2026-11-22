# KDI-001: Bluetooth & Wireless Peripherals Connectivity Guide

## Problem Description
Peripheral devices (Wireless Mouse, EchoPods, Smart Watch) repeatedly disconnecting or failing to pair with Windows/macOS.

## Root Cause Analysis
- Outdated Bluetooth radio firmware or OS power management putting Bluetooth controller to sleep.
- Interference on 2.4 GHz spectrum from Wi-Fi routers or USB 3.0 ports.
- Corrupted device pairing cache.

## Verified Step-by-Step Resolution
1. **Reset Device Pairing**:
   - Turn off the peripheral device. Hold power/pairing button for 10 seconds until LED rapidly flashes blue/red.
   - On host OS, go to Settings -> Bluetooth -> Remove Device.
2. **Clear Bluetooth Cache**:
   - On Windows: Open Device Manager -> Bluetooth -> Uninstall Intel/Realtek Bluetooth Adapter (do NOT delete driver software) -> Restart PC.
   - On macOS: Shift+Option click Bluetooth icon -> Reset Bluetooth Module.
3. **Power Management Tweak**:
   - Device Manager -> Bluetooth Adapter -> Properties -> Power Management -> Uncheck "Allow computer to turn off this device to save power".
4. **Port Re-allocation**:
   - Move 2.4 GHz USB dongles away from USB 3.0 ports using an extension cable to eliminate radio interference.
