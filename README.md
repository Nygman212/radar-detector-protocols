# Radar detector protocols

How Bluetooth LE radar detectors talk to apps and displays, written for developers who want to build tools for detectors they own.

**Status: work in progress, contributions welcome.** Many facts are still Unknown, and every claim carries a confidence label. If you own one of these detectors, a short capture can close a gap. See `COVERAGE.md` for open gaps, `CAPTURING.md` for how to capture, and `CONTRIBUTING.md` for how to send it.

## How to report a capture

1. Pick a gap in `COVERAGE.md`, or anything your detector does differently from what's written here.
2. Capture it on your own detector and your own phone. See `CAPTURING.md`.
3. Strip personal data from the excerpt. See the privacy steps in `CAPTURING.md`.
4. Open an issue with the **Capture report** template, or send a pull request that edits the family's `PROTOCOL.md` and `opcodes.yaml` together.

## Scope

- Bluetooth LE links between a detector and a phone app or secondary display.
- GATT services and characteristics, message framing, opcodes, alert records, mute and lockout commands, and quirks.
- Photo radar and photo enforcement alerts on every detector, such as Uniden `SPEEDCAM`, MRCD, and Gatso, V1 photo radar types, the Escort second band table, and the DS1.
- Dash cam control over Bluetooth LE on the Escort MaxCam 360c.
- Product names use the maker's prose spelling, such as Redline and MaxCam. Strings a detector sends over the air are quoted exactly in the detector's own spelling, such as `REDLINE 360c` and `MAXcam360`.
- One folder per protocol family. Each has a `PROTOCOL.md` for people and an `opcodes.yaml` for code.
- `COVERAGE.md` shows every model and feature with its status and the bench test that would close each gap.
- Out of scope: firmware images, firmware update protocols, Wi-Fi setup, camera database contents, video transfer, and standalone dash cams. Where a detector answers a read-only query about updates or Wi-Fi, we list the query and its reply shape so a client can recognize it, not the flow behind it.

## Status by detector

- **Uniden R4, R4W, R8, R8W, R9W** (`uniden/`). Most complete. Text protocol. Alerts, telemetry, mute, jammer modes, lockout, and two settings verified on our own units. Most of the settings table is still unmapped.
- **Valentine One Gen2** (`valentine-one/`). Well understood because Valentine Research publishes the ESP protocol. We document what we verified and link to the official spec for the rest.
- **Escort Redline 360c and MaxCam 360c** (`escort/`). Binary `F5` frames behind a challenge and response login. The MaxCam works end to end, including Ka and laser alerts and mute. The Redline is verified from captures of the official app and live Ka, K, and laser alerts. Direction, lockout, unmute, and the MaxCam dash cam service are still open. Other Escort models, such as the Max 4, Max 360c, and Redline Ci 360c, are untested.
- **Cobra RAD 700i** (`escort/`). Speaks the Escort `F5` protocol, verified from captures of the official app. Documented as an Escort-family device. Our own display connects to it. Its laser alerts carry the gun's pulse rate. `9E 01` mutes it. Unmute over BLE and the service UUID are still unknown.
- **Radenso DS1** (`radenso-ds1/`). Same GATT and text format as Uniden, with differences. Laser alerts, telemetry, and mute verified. Alerts often aren't notified, so poll. The settings layout is Inferred from Radenso's published GPL code and differs from Uniden's. Some DS1 setting numbers delete data, so never send Uniden numbers to it. Radar alert text is still unknown.

## Confidence legend

Every fact carries one label and an evidence type.

- **Verified.** We saw it on our own detector.
- **Inferred.** Our reasoning from what we saw, or a published document we haven't confirmed on our hardware.
- **Unknown.** Not seen, or the evidence conflicts.

Evidence types:

- **bench capture.** Traffic logged on the bench between our own detector and a client we control: our ESP32 display, a test app on a phone, or a Mac. Pages sometimes name the form: Mac scan, Mac GATT dump, bench capture with a test app, or our own phone's Bluetooth log.
- **HCI snoop.** A bench capture between the official app and our own detector, logged on our own phone. We record what crossed the air, not how the app works inside. "HCI snoop plus listening" means we also heard the detector's audio change.
- **app behavior.** What an app visibly does with our detector or with our display.
- **published spec.** A manufacturer's own protocol document.
- **published GPL code.** Code a maker publishes under an open source license. So far that is one repo, Radenso's Nexus app (GPL-3.0, https://github.com/nolimits-enterprises/RadensoNexus), including its compiled library `DS1Library-debug/DS1Library-debug.aar`. Facts from it are always **Inferred** until seen on our own detector. We cite it by public repo and file path only.
- **public notes.** Community research we credit but haven't confirmed.
- **manual.** The owner's manual, or the maker's own published instructions and product material.

"Verified by absence" means we looked for something in our captures and it wasn't there.

We never use decompiled closed-source app code, closed app internals, or firmware dumps as evidence. Published GPL code is the one exception, and only for code the maker chose to publish under that license.

## How to read a folder

- `PROTOCOL.md` follows the same order in every folder: at a glance, finding the detector, pairing, GATT, framing, opcodes, alerts, mute and lockout, settings, quirks, and unknowns.
- `opcodes.yaml` lists every command and reply with direction, status, evidence, and a risk class.
  - `read-only`: asks for data, changes nothing.
  - `reversible`: changes state you can change back, such as mute.
  - `persistent`: stored in the detector, such as a lockout or a setting.
  - `risky`: can do harm if sent to the wrong model or with the wrong value.

## Safety and law

- Radar detectors and laser jammers are illegal or restricted in some places. Check your local law.
- A secondary screen must never distract the driver.
- Writing settings changes how your detector warns you. Test parked, on your own detector.

## Not affiliated

Not made, endorsed, or supported by Valentine Research, Uniden, Radenso, Escort, Cobra, or Cedar Electronics. Product names are trademarks of their owners. The Valentine One folder works in connection with Valentine's ESP Serial Protocol, which belongs to Valentine Research, Inc.

## License

- Documentation: CC BY 4.0. See `LICENSE-docs`.
- Code, including the YAML files: MIT. See `LICENSE`.
- Third-party specs keep their own terms. Valentine's ESP specification isn't covered by our licenses.

See `CONTRIBUTING.md` to add a detector or correct a fact, `CAPTURING.md` for how to capture, and `CHANGELOG.md` for history.
