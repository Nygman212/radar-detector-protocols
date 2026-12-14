# Radar detector protocols

How Bluetooth LE radar detectors talk to apps and displays. Written for developers who want to build their own app, display, or integration for a detector they own. For each detector it covers:

- **Connecting:** how to find it, which services to use, pairing, and any login it needs.
- **Reading alerts:** band, frequency, signal strength, direction, laser details, and mute or lockout state.
- **Controlling it:** mute, unmute, lockout and unlock, sensitivity modes, and quiet modes.
- **Settings:** every setting number we know, its allowed values, and how to read and change it.
- **Status:** model, firmware version, GPS, and other info replies.
- **Model differences:** what works on one model and not another, and the quirks to watch for.
- **Safety:** every command in `opcodes.yaml` is marked by risk, so you know which ones change stored data.

New here? Read **[CONCEPTS.md](CONCEPTS.md)** first. It explains connection, pairing, framing, checksums, and the login once, with each brand's differences called out.

This is a first version with known gaps. Everything we know is in the detector pages. Everything we don't know yet is in **[OPEN-QUESTIONS.md](OPEN-QUESTIONS.md)**, with the capture or test that would answer each one. If you own one of these detectors, that's the best place to help.

## Detectors

| Detector | Folder | Where it stands |
|---|---|---|
| Uniden R4, R4W, R8, R8W, R9W | [`uniden/`](uniden/PROTOCOL.md) | Most complete. Text protocol. Alerts, telemetry, mute, unmute, laser jammer modes, and lockout work. Most of the settings table is still unmapped. |
| Valentine One Gen2 | [`valentine-one/`](valentine-one/PROTOCOL.md) | Valentine publishes the ESP protocol. We cover how it fits together and what we confirmed, and link to the official spec. |
| Escort Redline 360c | [`escort/`](escort/PROTOCOL.md) | Binary `F5` frames behind a login, plus a pre-login step whose details are withheld. Alerts, mute, the physical mute button, and the full settings, band, and marker maps are confirmed. No unmute. Direction is Inferred. Laser `r0` and lockout are open. |
| Escort MAX 360c MKII | [`escort/`](escort/PROTOCOL.md) | Same layout and pre-login step as the Redline. Services, identity, settings read, and Ka and K alerts confirmed with the official app. Direction is Inferred. Mute and writes are open. |
| Escort MaxCam 360c | [`escort/`](escort/PROTOCOL.md) | Works end to end from a third-party client: login, alerts, mute, settings. Unmute, direction, and the dash cam service are open. |
| Escort Max 4 | [`escort/`](escort/PROTOCOL.md) | Login from a third-party client, Ka, K, and laser alerts, and the full settings, band, and marker maps with writes are confirmed. Mute and lockout are open. |
| Cobra RAD 700i | [`cobra/`](cobra/PROTOCOL.md) | Uses the Escort framing and login, with its own page. Alerts with laser pulse rate, mute, unmute, lockout and unlock, and six settings are confirmed. |
| Cobra RAD 490i | [`cobra/`](cobra/PROTOCOL.md) | Login from a third-party client, Ka, K, and laser alerts with pulse rate, mute, the settings map with writes, and the band bits are confirmed. No GPS. Sends family byte `00`, so identify it by name or service. Unmute and lockout are open. |
| Radenso DS1 | [`radenso-ds1/`](radenso-ds1/PROTOCOL.md) | Same GATT and text format as Uniden, with its own settings layout. Laser alerts, mute, and unmute confirmed. Poll alerts and telemetry. Radar alert text is open. |
| Escort M2 dash cam | [`escort/M2.md`](escort/M2.md) | Not a detector. Its own `AA 55` frames over BLE. Framing, 19 settings, the Wi-Fi access point switch, driver ID, and SD card commands confirmed. |

The Escort M2 dash cam advertises the Cobra service id but isn't a detector and doesn't use the `F5` protocol. Detector clients should skip it. Its own control channel is on [`escort/M2.md`](escort/M2.md).

Feature by feature status for every model is in [COVERAGE.md](COVERAGE.md).

## Repository structure

```text
CONCEPTS.md                shared ideas: connection, pairing, framing, checksums, login
<brand>/PROTOCOL.md        the detector page, for people
<brand>/opcodes.yaml       the same facts, for code
clients/<brand>/           reference client and decoder (Cobra so far)
test-vectors/<brand>.yaml  real captured frames and their expected decodes (Cobra so far)
tests/                     pytest runner for the test vectors
mkdocs.yml                 docs site over these files
COVERAGE.md                feature status per model
OPEN-QUESTIONS.md          what nobody knows yet, and how to find out
```

The Cobra page is the first in the reference format: each message has its direction, a byte table, and a real captured hex example with a decode. The other brands follow.

## Quick start

Run the decoder against the test vectors. No detector needed.

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install pytest pyyaml
pytest
```

Talk to a Cobra RAD 700i or RAD 490i you own, parked:

```sh
pip install bleak
python clients/cobra/client.py --auth my_auth.py
```

The client connects, logs in, subscribes, and prints each alert. The login needs a module you write yourself, because this repo doesn't publish how the answers are computed. See the top of [`clients/cobra/client.py`](clients/cobra/client.py).

Build the docs site:

```sh
pip install mkdocs-material mkdocs-same-dir
mkdocs build --strict
```

## Files per detector

Each folder has a `PROTOCOL.md` for people and an `opcodes.yaml` for code. The YAML gives every command a risk class: `read-only`, `reversible` (such as mute), `persistent` (stored in the detector, such as a lockout), or `risky` (can do harm with the wrong model or value).

Out of scope: firmware images and update flows, Wi-Fi setup, camera database contents, and video transfer.

## How facts are labeled

- **Verified**: seen working on a real detector.
- **Inferred**: from patterns, published code, or published notes, not yet confirmed on a detector.
- Anything nobody knows yet is not guessed on the pages. It goes in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).

A section heading tagged Verified covers everything under it.

## Evidence policy

- We use our own detectors, Bluetooth logs between official apps and our own detectors, owner's manuals, manufacturers' published specs, and credited public notes.
- Code a manufacturer publishes under an open source license counts too. So far that is Radenso's Nexus app (GPL-3.0). Facts from it stay Inferred until confirmed on a detector.
- We never use decompiled closed-source app code or firmware dumps.
- We don't publish login keys or how login answers are computed.

## How to contribute a capture

1. Pick a question in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md), or anything your detector does differently from what's written here.
2. Capture it on your own detector, parked. [CAPTURING.md](CAPTURING.md) has step-by-step guides for Android, nRF Connect, and iOS.
3. **Strip personal data before sharing.** Replace every Bluetooth address (MAC) with `xx:xx:xx:xx:xx:xx` and every name suffix after `@` with `@xx`. Remove GPS coordinates, serial numbers, Wi-Fi names, account details, and login bytes. Share a short excerpt, never a full log or bug report.
4. Open an issue with the **Capture report** template, or send a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

Corrections are just as welcome as new captures. If your detector disagrees with a page, tell us your model and firmware.

## Safety and law

- Radar detectors and laser jammers are illegal or restricted in some places. Check your local law.
- A secondary screen must never distract the driver.
- Writing settings changes how your detector warns you. Test parked, on your own detector. Some Radenso DS1 setting numbers delete data. Read the safety section on that page first.

## Not affiliated

Not made, endorsed, or supported by Valentine Research, Uniden, Radenso, Escort, Cobra, or Cedar Electronics. Product names are trademarks of their owners. The Valentine One folder works in connection with Valentine's ESP Serial Protocol, which belongs to Valentine Research, Inc.

## License

- Documentation: CC BY 4.0. See `LICENSE-docs`.
- Code, including the YAML files, clients, tests, and test vectors: MIT. See `LICENSE`.
- Third-party specs keep their own terms. Valentine's ESP specification isn't covered by our licenses.

History is in [CHANGELOG.md](CHANGELOG.md).
