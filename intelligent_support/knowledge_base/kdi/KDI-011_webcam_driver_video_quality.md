# KDI-011: Webcam HD Pro — Blurry Video, Driver Issues & OBS Compatibility

## Problem Description
Webcam HD Pro produces blurry, pixelated, or washed-out video despite being a 1080p/60fps device. Video appears standard definition in Zoom/Teams/Meet. OBS Studio shows black screen or cannot detect the camera.

## Affected Products
- Webcam HD Pro (USB-A and USB-C models)
- Supported OS: Windows 10/11, macOS 12+, Ubuntu 20.04+

## Root Cause Analysis
- **Generic HID driver installed** — Windows Update replaces the TicketSense custom UVC driver with a basic HID camera driver that caps resolution at 640×480.
- **USB bandwidth saturation** — Webcam connected to USB hub shared with other high-bandwidth devices (external drives, docking stations) causes frame drops and compression artifacts.
- **Privacy shutter partially closed** — Physical lens shutter on the device is not fully open, causing vignetting that appears as blurriness.
- **Wrong resolution selected** — Application is set to 480p or "auto" but falling back to low resolution due to CPU load.
- **OBS virtual camera conflict** — OBS's DirectShow filter conflicts with Teams/Zoom's exclusive camera lock on Windows.

## Verified Step-by-Step Resolution

### Driver Fix (Primary Solution)
1. **Remove Generic Driver**:
   - Device Manager → Cameras → Right-click "Webcam HD Pro" or "USB Camera" → Uninstall Device.
   - Check box "Delete driver software" → Confirm.
2. **Install Official Driver**:
   - Download from: support.ticketsense.com/webcam-hd-pro/drivers
   - Run installer as Administrator → Restart when prompted.
   - Verify: Device Manager should now show "Webcam HD Pro (TicketSense UVC v3.2)" not "USB Video Device".
3. **Prevent Windows Update from Replacing Driver**:
   - Run: `pnputil /enum-drivers` to find the driver package ID.
   - Run: `gpedit.msc` → Computer Configuration → Administrative Templates → Windows Components → Windows Update → "Do not include drivers with Windows Update" → Enable.

### Application Configuration
4. **Force 1080p in Zoom**:
   - Zoom Settings → Video → Camera → Select "Webcam HD Pro" → HD checkbox ON.
   - Click "Advanced" → Suppress background noise: OFF (this sometimes throttles video processing).
5. **Force 1080p in Microsoft Teams**:
   - Settings → Devices → Camera → Select "Webcam HD Pro".
   - Note: Teams automatically negotiates resolution; 1080p requires both sender and receiver to support it.
6. **OBS Studio Setup**:
   - Add Source → Video Capture Device → Select "Webcam HD Pro (TicketSense UVC)".
   - Resolution: 1920×1080 — FPS: 60 — Video Format: MJPEG (not YUY2, which is too high bandwidth for USB 2.0).
   - If black screen: Tools → Virtual Camera → Stop/Start to reset DirectShow pipeline.

### Hardware Checks
7. **Check Privacy Shutter**: Slide the physical lens cover fully to the right until it clicks open.
8. **USB Port**: Connect directly to a rear USB 3.0 port on your PC (blue port). Avoid hubs or front-panel ports.
9. **Cable Check**: Replace USB cable if longer than 2 meters (signal degradation affects UVC timing).

## Authoritative Customer Response Template
"Dear Customer,

Thank you for reaching out about your Webcam HD Pro video quality issue. The most common cause is a Windows driver conflict — the official TicketSense UVC driver gets replaced by a generic driver that limits resolution.

**Please try this fix:**
1. Go to Device Manager → Cameras → Uninstall your webcam device (check 'Delete driver software').
2. Download and install the official driver from: support.ticketsense.com/webcam-hd-pro/drivers
3. Restart your computer and test in Zoom with HD enabled in settings.

If you're using OBS, please set the Video Format to MJPEG (not YUY2) in the source properties.

Please let us know the result and we'll escalate to our driver engineering team if needed.

Warm regards,
TicketSense Technical Support"
