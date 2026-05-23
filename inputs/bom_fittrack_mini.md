# PRODUCT SPECIFICATION — INTERNAL ENGINEERING REFERENCE

**Project codename:** FitTrack Mini (Model FT-M1)
**Revision:** A.2
**Date:** 2026-04-15

## 1. Product overview

FitTrack Mini is a low-cost wrist-worn fitness band with continuous heart-rate
monitoring and step counting. Companion smartphone app pairs over BLE.

## 2. Form factor

- Wrist-worn, plastic enclosure, silicone strap
- Dimensions: 38 x 18 x 11 mm
- Weight: 22 g
- Worn 24/7 against skin

## 3. Wireless radios

### 3.1 Bluetooth Low Energy 5.3

- Chipset: Nordic Semiconductor nRF52840 (rev1)
- Frequency range: 2400 - 2483.5 MHz
- Modulations: GFSK (1 Mbps, 2 Mbps), Long-Range Coded (125 kbps, 500 kbps)
- Max conducted output power: +8 dBm
- Number of channels: 40 (37 data + 3 advertising)
- Antenna: 1 x integrated PCB-trace inverted-F antenna, peak gain 1.2 dBi

## 4. Power

- Battery: Li-Po, 80 mAh
- Charging: 5 V proprietary 2-pin pogo pin contact

## 5. Intended markets

- United States (FCC)
- Canada (ISED)

## 6. Notes

- No cellular radio.
- No Wi-Fi.
- No NFC.
- Device contains an accelerometer and PPG sensor (no RF emissions).
