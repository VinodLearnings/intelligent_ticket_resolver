# KDI-010: UltraBook 15 — Fan Grinding Noise, Overheating & Thermal Throttling

## Problem Description
UltraBook 15 fan is making a grinding, rattling, or high-pitched noise. Laptop overheats during video calls, gaming, or compilation tasks. CPU throttles to 400MHz causing extreme slowdowns. Fan runs at maximum speed at startup.

## Root Cause Analysis
- **Dried thermal paste** — after 12-18 months, TIM (thermal interface material) degrades, increasing CPU-to-heatsink thermal resistance by 15-25°C.
- **Fan bearing wear** — dust accumulation in fan bearings causes grinding noise; fans in early UltraBook 15 batch (serial SN20xx) had a known bearing quality issue.
- **Dust blockage** — exhaust vents clogged with dust restricts airflow, causing backpressure and fan overspin.
- **Thermal throttle loop** — when CPU exceeds 95°C, firmware reduces clock speed to protect chip; cycle repeats every few seconds causing perceived "lag spikes".
- **Incorrect power plan** — Windows "Best Performance" mode may prevent throttle from engaging cooling curve correctly.

## Verified Step-by-Step Resolution

### Immediate Software Fixes (Try First)
1. **Windows Power Plan**:
   - Control Panel → Power Options → Select "Balanced" (NOT High Performance).
   - This allows Intel SpeedShift to manage thermals more intelligently.
2. **Check CPU Temperature**:
   - Install HWMonitor or Core Temp (free) to view real-time temps.
   - If idle CPU temp > 60°C: thermal paste replacement required.
   - If under load CPU temp > 95°C sustained: immediate hardware service needed.
3. **Update BIOS/EC Firmware**:
   - Visit support.ticketsense.com/ultrabook15/drivers → Download latest BIOS update.
   - BIOS v1.7.3 includes improved fan curve: fan ramps earlier at 55°C instead of 75°C.
4. **Clean Vents (User-serviceable)**:
   - Use compressed air can at 45° angle to blow through the bottom vent slots.
   - Do NOT insert objects into vents.

### Hardware Service (If Above Fails)
5. **Thermal Paste Replacement (In-Warranty Service)**:
   - Submit RMA ticket quoting this KDI-010 reference.
   - Authorized service center replaces thermal paste with Shin-Etsu X-23 compound.
   - Typical turnaround: 5-7 business days.
6. **Fan Replacement (Serial SN20xx Batch)**:
   - Devices with serial numbers beginning SN20 are eligible for free fan replacement under our Quality Improvement Program.
   - Contact support with proof of purchase — no charge even if out of warranty.

## SLA & Escalation
- If customer reports sparks, burning smell, or smoke: **Escalate to Level 3 immediately** — Safety incident protocol.
- Grinding fan + overheating: Dispatch to service center within 48 hours (High Priority).

## Authoritative Customer Response Template
"Dear Customer,

Thank you for reporting the fan noise and overheating issue with your UltraBook 15.

**Immediate Action (Please try now):**
1. Change your Windows Power Plan to 'Balanced' (not High Performance).
2. Update your BIOS to version 1.7.3 from support.ticketsense.com/ultrabook15/drivers.
3. Use compressed air to clean the bottom vents.

If temperatures remain above 90°C at light load, your device needs thermal paste replacement — this is covered under warranty. We will arrange a free in-home pickup or drop-off at your nearest service center.

Please reply with your device serial number so we can check your warranty status and schedule service immediately.

Warm regards,
TicketSense Technical Support"
