# Device classification skill

Use this guide to classify a wireless device for FCC and ISED scoping.

## Equipment classes (FCC, most common)

- **Part 15 Low Power Communication Device Transmitter** — Bluetooth, BLE, Wi-Fi,
  Zigbee at consumer power levels.
- **Part 15 Spread Spectrum Transmitter** — DSSS/FHSS in 2.4 GHz / 5.8 GHz ISM.
- **Part 15 U-NII Transmitter** — Wi-Fi devices in 5.15–5.85 GHz unlicensed bands.
- **Part 15 UWB Communications Transmitter** — ultra-wideband (e.g., U1 chips in
  modern Apple / Samsung devices).
- **Part 22 / 24 / 27 / 90 Licensed Transmitter** — cellular (LTE, 5G NR), public
  safety, etc.

Pick the closest single class, even if the device has multiple radios. Multi-radio
products typically file under their highest-power-mode class.

## Portability rule

A device is **portable** when normally used within 20 cm of a person's body
(phones, tablets, watches, earbuds, fitness bands, hotspots). Portable devices
trigger RF exposure / SAR evaluation under 47 CFR §2.1093.

A device is **body-worn** if intended to be worn on the body (smartwatch, earbuds,
fitness tracker). Body-worn-only devices skip head SAR but require body / extremity
positions.

Devices used at >20 cm fall under MPE (maximum permissible exposure) instead of SAR.

## Output fields

- `device_name` — the marketing or model name as stated in the spec or report
- `fcc_id` — if shown in the document
- `equipment_class` — the closest match from the list above
- `radios` — list (e.g., "BLE 5.3", "Wi-Fi 6 (2.4 GHz)", "Wi-Fi 6 (5 GHz)",
  "LTE B2", "5G NR n77", "UWB", "NFC")
- `frequency_bands_mhz` — band ranges as written in the document
- `modulations` — e.g., "GFSK", "OFDM", "QPSK", "16QAM"
- `max_tx_power_dbm` — peak conducted output power if stated
- `is_portable` / `is_body_worn` / `has_battery` — booleans

Be conservative. If you cannot determine a field from the document, leave it null
or empty. Do not invent power levels or frequency ranges.
