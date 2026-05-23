# FCC Part 15 — radio frequency devices (skill summary)

Working summary for scoping consumer wireless products. Cite the rule paragraph
in every test requirement you generate.

## Most relevant subparts

- **§15.247** — operation in 902–928 MHz, 2400–2483.5 MHz, 5725–5850 MHz ISM bands.
  Covers classic Bluetooth, BLE, Wi-Fi 2.4 GHz, Zigbee.
- **§15.249** — lower-power operation in similar bands. Some BLE devices.
- **§15.205** — restricted bands; always check spurious emissions.
- **§15.209** — general radiated emissions limits for unintentional radiators.
- **§15.407** — U-NII bands (5.15–5.85 GHz) for Wi-Fi 5/6/6E/7.
- **§15.519** — ultra-wideband communications devices.

## Typical test set per transmit radio

1. Conducted output power (per channel, per mode).
2. Conducted band-edge emissions.
3. Radiated spurious emissions (30 MHz – 25 GHz, sometimes higher).
4. Radiated peak / band-edge / restricted-band emissions.
5. RF exposure / SAR if portable, per 47 CFR §2.1093 (see fcc-kdb-447498-sar.md).
6. Antenna requirements check (gain limits, antenna count).

## Additional tests for specific radio types

For U-NII / 5 GHz Wi-Fi:
7. DFS detection and channel-availability check (§15.407(h)).
8. Transmit power control (TPC) verification.

For UWB:
9. Indoor vs. outdoor operation tests (§15.517–.519).

For licensed cellular (LTE, 5G NR — Part 22/24/27):
- Different test set, governed by the cellular rule part. Out of scope for this
  skill file; flag as "requires Part 22/24/27 specialist."

## Lab-hour rule of thumb

Per radio per band, typical FCC bench-test scope is 8–20 lab hours. SAR is
separately tracked in robot-hours via the SAR skill file. Engineer overhead
(setup + report drafting) adds ~10–20 lab hours per radio.
