# KDI-013: Aura Display 27 — Dead Pixels, Color Calibration & VESA Mount

## Problem Description
Aura Display 27 shows dead pixels (stuck on black, white, or a single color). Colors appear oversaturated, washed out, or inconsistent across the panel. Customer inquiring about VESA 100×100 wall mount compatibility.

## Affected Products
- Aura Display 27 (27-inch 4K IPS, HDR600, 165Hz)
- Panel: LG NANO IPS, 10-bit color depth
- VESA: 100×100mm standard

## Root Cause Analysis
- **Dead pixel (truly dead)**: Transistor failure — subpixel permanently off (black). Not fixable by software. Covered under warranty if count exceeds panel manufacturer's threshold.
- **Stuck pixel**: Transistor permanently on (bright color). Can sometimes be "unstuck" using pixel-cycling software.
- **Color inconsistency**: Factory ICC profile not loaded, monitor connected via HDMI (8-bit) instead of DisplayPort (10-bit), or Windows HDR setting conflicting with SDR content.
- **Backlight bleed**: Normal for IPS panels; visible at edges in dark content. Acceptable within ISO 13406-2 standards.

## Verified Step-by-Step Resolution

### Stuck Pixel Fix (Attempt Before RMA)
1. **JScreenFix (Free Online Tool)**:
   - Visit: jscreenfix.com → Launch in browser → Drag the flashing pixel-fix window over the stuck pixel.
   - Run for 20-30 minutes. Works ~65% of the time for color-stuck pixels.
2. **UDPixel (Windows)**:
   - Download UDPixel → Set flash interval to 1ms → Position over stuck pixel → Run for 30 minutes.
3. **Gentle Pressure Method (Last Resort)**:
   - Power off monitor. Place a soft cloth over the stuck pixel area.
   - Apply gentle pressure with one fingertip while powering on. Release immediately after power-on.
   - **Caution**: Do NOT press on a powered-on LCD panel. Do NOT use sharp objects.

### Dead Pixel Policy
4. **Warranty Threshold**:
   - Aura Display 27 qualifies for no-questions-asked replacement if:
     - ≥ 1 dead pixel within 5cm of display center
     - ≥ 3 dead pixels anywhere on panel
     - ≥ 5 bright stuck pixels anywhere on panel
   - Contact support with photos/video of the pixels for warranty replacement (SOP-102 applies).

### Color Calibration
5. **Use DisplayPort (Not HDMI)** for 10-bit color:
   - HDMI 2.0 supports 10-bit only at 60Hz. For 165Hz at 10-bit, use DisplayPort 1.4.
6. **Load ICC Profile**:
   - Download Aura Display 27 ICC Profile from: support.ticketsense.com/aura27/downloads
   - Install: Right-click .icm file → Install Profile → Set as default in Color Management (colorcpl).
7. **HDR Settings**:
   - For PC use: Windows Settings → System → Display → Windows HD Color → Enable only when watching HDR content.
   - For office/design use: Keep HDR OFF for accurate SDR color reproduction.
8. **Factory Reset OSD**:
   - Press monitor joystick → Settings → Reset → Factory Reset. This restores calibrated factory gamma.

### VESA Mount Compatibility
9. **Confirmed Compatible**: Aura Display 27 uses standard VESA 100×100mm pattern.
   - Recommended arm load capacity: ≥ 7.5 kg (monitor weighs 7.1 kg without stand).
   - Remove stand before mounting: Unscrew 4× M4 screws on the rear VESA plate.
   - Compatible mounts: Ergotron LX, Amazon Basics Premium Single Monitor Arm, FLEXIMOUNTS E1.

## Authoritative Customer Response Template
"Dear Customer,

Thank you for contacting us about your Aura Display 27.

**Stuck Pixel:** Please try the free JScreenFix tool (jscreenfix.com) for 20-30 minutes — it resolves most stuck pixel cases.

**Dead Pixel Warranty:** If you have 1+ dead pixel near the center or 3+ anywhere, you qualify for a free no-questions-asked panel replacement. Please send us a photo so we can verify and process immediately.

**VESA Mount:** Yes, the Aura Display 27 is fully VESA 100×100mm compatible. Remove the stand (4 M4 rear screws) and mount any 100×100 VESA arm rated for 8+ kg.

**Color:** For best color accuracy, use DisplayPort 1.4 cable and download our ICC profile from support.ticketsense.com/aura27/downloads.

Please reply with photos if you need pixel replacement arranged.

Warm regards,
TicketSense Technical Support"
