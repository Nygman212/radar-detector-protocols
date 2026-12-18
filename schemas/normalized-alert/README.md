# Standardized Cross-Detector Alert Schema (Draft v1.1.0)

A vendor-agnostic abstraction layer designed to sit above individual radar detector and laser countermeasure protocols tracked in this repository (`valentine-one`, `uniden`, `escort`, `cobra`, `radenso-ds1`, `alp`, and `tmg`), while explicitly filtering out non-detectors such as `escort/M2.md`.

## What Changed in v1.1.0 (Repo Protocol Reconciliation)

- **Non-detector guard:** Added `device.is_detector` (defaults to `true`) so adapters for `escort/M2.md` can exclude the dash cam even when it advertises Cobra's service UUID.
- **Transports & reply routing:** Added `BT_CLASSIC_SPP` support (for `tmg`) and `capabilities.requires_response_notify` (for Uniden/DS1 `5987b4ef` command replies).
- **Alert framing & guards:** Added `alert_frame_form` (`82`, `A9`, snapshot text, etc.), `is_snapshot`, `slot_index`, `merge_group`, and `is_duplicate_slot` (for Uniden R9W duplicate rows and `A9` bit-7 `AE` guards).
- **Laser caveats:** Added `capabilities.laser_in_alert_table` (set `false` for Valentine One Gen1 display-only laser) and `laser.is_fixed_rate` (for Cobra RAD 480i/490i fixed `00 01` rate fields).
- **Suppression fidelity:** Added `suppression.vendor_mute_code` (Uniden field 7 codes `1`–`6`, including Quiet Ride `6`, K Block `5`, learned lockout `4`) and `suppression.is_auto_lockout` (DS1 code `4`).

## Core Default Rules (Blank Fields)

1. **Never fabricate measurements:** Unreported numeric telemetry (`frequency_mhz`, `bars`, `vehicle_speed_kph`, `speed_limit_kph`, `lat`/`lon`) defaults to `null`, never `0`. Unreported enums default to `"UNKNOWN"`.
2. **Fail-loud on threat flags:** All suppression, mute, lockout, and low-priority booleans default to `false`, and `suppression.reason` defaults to `"NONE"`.
3. **Conservative capability defaults:** Optional hardware features default to `false` (and `max_concurrent_alerts` defaults to `1`).

See [`defaults.json`](./defaults.json) for the baseline JSON objects adapters can deep-merge live telemetry onto.
