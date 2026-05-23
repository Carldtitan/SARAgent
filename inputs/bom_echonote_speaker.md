# PRODUCT SPECIFICATION

**Project codename:** EchoNote Mini Speaker (Model EN-MS-1)
**Revision:** B.0

## 1. Product overview

EchoNote is a tabletop voice-controlled smart speaker for home use. Always-on
Wi-Fi for cloud services. BLE for setup-only pairing with the companion mobile
app.

## 2. Form factor

- Tabletop, fabric-wrapped plastic shell
- Dimensions: 95 x 95 x 145 mm
- Weight: 410 g
- AC powered (12 V wall adapter)
- Stationary use case; not intended to be carried or worn

## 3. Wireless radios

### 3.1 Wi-Fi 6 (2.4 GHz)

- Chipset: Espressif ESP32-S3 (combo Wi-Fi/BT)
- Frequency: 2400 - 2483.5 MHz
- Modulations: BPSK, QPSK, 16QAM, 64QAM, OFDMA
- Max conducted output power: +18 dBm
- Channels: 1 - 11 (US/Canada)
- Antenna: 1 x integrated PCB-trace antenna, 2 dBi gain

### 3.2 Wi-Fi 6 (5 GHz)

- Chipset: Realtek RTL8852BE
- Frequency: 5150 - 5250 MHz (UNII-1), 5250 - 5350 MHz (UNII-2A),
  5470 - 5725 MHz (UNII-2C), 5725 - 5825 MHz (UNII-3)
- Modulations: BPSK, QPSK, 16QAM, 64QAM, 256QAM
- Max conducted output power: +14 dBm
- DFS supported on UNII-2A and UNII-2C
- Antenna: 1 x integrated, 2.5 dBi gain

### 3.3 Bluetooth 5.2 (setup only)

- Chipset: shared with ESP32-S3
- Frequency: 2400 - 2483.5 MHz
- Modulations: GFSK, pi/4-DQPSK, 8DPSK
- Max conducted output power: +4 dBm
- Antenna: shared with Wi-Fi 2.4 GHz

## 4. Power

- 12 V / 1.5 A wall adapter (UL listed)
- No battery (always wall-powered)

## 5. Intended placement

- Device is intended to be placed on a table or shelf, more than 30 cm from
  people during normal use. Not portable. Not body-worn.

## 6. Intended markets

- United States (FCC)
- Canada (ISED)

## 7. Notes

- Far-field MPE evaluation per 47 CFR section 1.1310 expected (no SAR).
- DFS testing required per FCC section 15.407(h) and ISED RSS-247 section 6.3.
