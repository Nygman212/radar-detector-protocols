# Changelog

All notable changes to this repository. Dates are UTC.

## 0.2.0 (2026-12-13)

- Scope: photo radar and photo enforcement alerts are in scope for every detector. Dash cam control over BLE on the MAXcam 360c is in scope. Camera database contents stay out.
- Added `COVERAGE.md`: every model and feature with Verified, Inferred, Unknown, or Not applicable, and a bench test to close each gap.
- `escort/`: live REDLINE `A9` alert records for Ka, K, and laser, with one to three records per frame. The band table decode is now verified for `0x32` Ka, `0x29` K, and `0x38` laser. Band byte bit 5 is Unknown. The last record byte is likely strength (Inferred).
- `escort/`: photo radar second band table (bit 6) documented as in scope.
- `escort/`: REDLINE mute treated as a button press with no separate unmute (Inferred, app behavior).
- `escort/`: Cobra RAD 700i model reply, family byte `03`, firmware string `@M1.2.4.0`, `82` alerts, and polling by the official app.
- `escort/`: clients must handle models with no arrows by treating direction as absent.
- `escort/`: MAXcam 360c dash cam service section.
- `uniden/`: photo radar and photo enforcement section.
- README: scope and status updated. Bench capture now covers any of our own clients.

## 0.1.0 (2026-12-13)

First private draft.

- Added README with scope, per-detector status, and the confidence legend.
- Added CONTRIBUTING with capture and privacy rules.
- Added MIT (code) and CC BY 4.0 (docs) licenses.
- Added `uniden/`: R4, R4W, R8, R8W, R9W text protocol, GATT, alerts, telemetry, mute, jammer modes, lockout.
- Added `valentine-one/`: V1 Gen2 BLE layout and the ESP packets we verified, with links to Valentine's spec.
- Added `escort/`: shared `F5` framing, REDLINE 360c, MAXcam 360c, and Cobra RAD 700i as an Escort-family device.
- Added `radenso-ds1/`: differences from Uniden, verified laser alerts and mute.
- Added an `opcodes.yaml` per family.
