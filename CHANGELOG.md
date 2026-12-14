# Changelog

All notable changes to this repository. Dates are UTC.

## 0.3.4 (2026-12-13)

- Escort family: band byte bit 5 clear means locked out (verified on the Cobra). Cobra lockout reports `84` and `86` verified. A second `9E 01` doesn't unmute.

## 0.3.3 (2026-12-13)

- Cobra settings: sensitivity `01` and its button cycle, Quiet Drive `1D`, and the lockout and unlock reports (inferred).

## 0.3.2 (2026-12-13)

- Cobra laser pulse rate uses the seven-bit rule (185 and 200 pps, not 313 and 328). Cobra mute button toggles, each press sends `80 01`.

## 0.3.1 (2026-12-13)

- Escort family: Cobra mute `9E 01` verified by ear, mute state in status `99` bit 2 verified, front panel mute button event `80 01` verified.

## 0.3.0 (2026-12-13)

- Ready for public contributors: README status and "How to report a capture" section, `CAPTURING.md` (Android HCI snoop, nRF Connect, iOS PacketLogger, privacy stripping), a capture report issue template, and a pull request template.
- Spelling: prose now uses Redline, MaxCam, Max 4, Max 360, and Max 360c. Over-the-air strings keep the detector's own spelling, such as `REDLINE 360c` and `MAXcam360`.
- `escort/`: Cobra RAD 700i laser records carry the gun's pulse rate in the frequency field, read as little-endian 16-bit (125, 100, 313 pps, Verified). Corrected in 0.3.2: the seven-bit rule applies, so `39 01` is 185, not 313. Redline and MaxCam send `00 00` there.
- `escort/`: Cobra mute. The official app sent `F5 02 9E 00` on one press and `F5 02 9E 01` on another. The Cobra echoes the same frame in 70 to 150 ms. Which value mutes is Unknown. The app sent no mute to a Redline connected at the same time.
- `escort/`: MaxCam 360c alerts use `82` 4-byte records (Ka and laser). `F5 02 9E 01` mutes it, echoed in about 0.7 s (Verified). No unmute seen.
- `escort/`: `82` strength only seen in steps of 6 (`06` to `1E`). `F5 01 AE` from the official app about 7 s after an alert ends (Inferred end of alert). Redline can report one close Ka source as several records (Inferred overload).
- `radenso-ds1/`: alerts often aren't notified, so poll. The DS1 seems to change its own mute state (Inferred, possibly GPS low-speed muting).

## 0.2.0 (2026-12-13)

- Scope: photo radar and photo enforcement alerts are in scope for every detector. Dash cam control over BLE on the MaxCam 360c is in scope. Camera database contents stay out.
- Added `COVERAGE.md`: every model and feature with Verified, Inferred, Unknown, or Not applicable, and a bench test to close each gap.
- `escort/`: live Redline `A9` alert records for Ka, K, and laser, with one to three records per frame. The band table decode is now verified for `0x32` Ka, `0x29` K, and `0x38` laser. Band byte bit 5 is Unknown. The last record byte is likely strength (Inferred).
- `escort/`: photo radar second band table (bit 6) documented as in scope.
- `escort/`: Redline mute treated as a button press with no separate unmute (Inferred, app behavior).
- `escort/`: Cobra RAD 700i model reply, family byte `03`, firmware string `@M1.2.4.0`, `82` alerts, and polling by the official app.
- `escort/`: clients must handle models with no arrows by treating direction as absent.
- `escort/`: MaxCam 360c dash cam service section.
- `uniden/`: photo radar and photo enforcement section.
- README: scope and status updated. Bench capture now covers any of our own clients.

## 0.1.0 (2026-12-13)

First private draft.

- Added README with scope, per-detector status, and the confidence legend.
- Added CONTRIBUTING with capture and privacy rules.
- Added MIT (code) and CC BY 4.0 (docs) licenses.
- Added `uniden/`: R4, R4W, R8, R8W, R9W text protocol, GATT, alerts, telemetry, mute, jammer modes, lockout.
- Added `valentine-one/`: V1 Gen2 BLE layout and the ESP packets we verified, with links to Valentine's spec.
- Added `escort/`: shared `F5` framing, Redline 360c, MaxCam 360c, and Cobra RAD 700i as an Escort-family device.
- Added `radenso-ds1/`: differences from Uniden, verified laser alerts and mute.
- Added an `opcodes.yaml` per family.
