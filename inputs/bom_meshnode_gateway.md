# PRODUCT SPECIFICATION

**Project codename:** MeshNode Industrial Gateway (Model MN-IG-2)
**Revision:** A.0

## 1. Product overview

MeshNode is a fixed-location industrial IoT gateway for warehouses and factory
floors. Sub-GHz LoRa for long-range sensor uplink + BLE for local commissioning.

## 2. Form factor

- Wall-mounted, IP65 polycarbonate enclosure
- Dimensions: 180 x 120 x 55 mm
- Weight: 540 g
- 24 V DC powered, hard-wired install
- Permanent fixed installation; not portable; not body-worn
- Typical mounting height: 3 - 6 m above the floor

## 3. Wireless radios

### 3.1 Sub-GHz LoRa

- Chipset: Semtech SX1276
- Frequency: 902 - 928 MHz (US ISM band)
- Modulations: LoRa CSS (SF7 - SF12), GFSK
- Max conducted output power: +21 dBm
- Channels: 64 uplink + 8 downlink (US915 plan)
- Antenna: 1 x external SMA omnidirectional, 3 dBi gain

### 3.2 Bluetooth Low Energy 5.0 (commissioning)

- Chipset: Nordic nRF52810
- Frequency: 2400 - 2483.5 MHz
- Modulations: GFSK
- Max conducted output power: +4 dBm
- Antenna: 1 x integrated PCB chip antenna

## 4. Power

- 24 V DC industrial supply (no battery)
- Power-over-Ethernet variant available

## 5. Intended placement

- Permanently installed on a wall or pole in a warehouse environment
- Not body-worn. Not portable. Not used within 20 cm of people in normal
  operation.
- MPE evaluation only, no SAR.

## 6. Intended markets

- United States (FCC, FCC Part 15.247 sub-GHz operation)
- Canada (ISED, RSS-247)
