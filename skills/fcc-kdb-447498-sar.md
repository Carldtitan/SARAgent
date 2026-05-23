# FCC KDB 447498 — SAR test procedure (skill summary)

Working summary for scoping SAR under 47 CFR §2.1093 and KDB 447498 D01. Cite
the KDB number in every SAR-related test requirement.

## When SAR applies

Portable devices used within 20 cm of the human body during normal operation:
- Phones (handheld voice / data)
- Tablets, hotspots
- Smartwatches and fitness wearables
- True-wireless earbuds and headsets

Devices >20 cm from the body are evaluated under MPE, not SAR.

## Standard body positions

Handheld phones (full set):
- Head — left (cheek and tilt)
- Head — right (cheek and tilt)
- Body-worn — at the manufacturer's stated separation (typically 0–15 mm)
- Hotspot mode — when device acts as portable router
- Limb / extremity — for wearable form factors

Body-worn-only devices (watches, earbuds): only body / extremity positions apply,
typically 0 mm separation.

## Test reduction (KDB 616217)

Some configurations can be skipped:
- If conducted output power for a band/mode is below the SAR exclusion threshold
  for that separation distance, no measurement is required for that configuration.
- Otherwise, every transmit mode × every body position must be measured.

## Robot-hour rule of thumb

Per body position per radio per band: 6–12 robot-hours.

A multi-radio smartphone in five body positions easily reaches 80–150 robot-hours
total. A single-radio wearable (BLE only) at one body position is closer to
8–15 robot-hours.

Engineer overhead per SAR campaign (test plan, data review, report drafting):
30–60 lab hours regardless of robot time.
