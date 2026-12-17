# Radar detector protocols

How Bluetooth LE radar detectors, and two laser jammers, talk to apps and displays. One jammer, the TMG, uses classic Bluetooth instead of LE. Written for developers who want to build their own app, display, or integration for a detector they own. For each detector it covers:

- **Connecting:** how to find it, which services to use, pairing, and any login it needs.
- **Reading alerts:** band, frequency, signal strength, direction, laser details, and mute or lockout state.
- **Controlling it:** mute, unmute, lockout and unlock, sensitivity modes, and quiet modes.
- **Settings:** every setting number we know, its allowed values, and how to read and change it.
- **Status:** model, firmware version, GPS, and other info replies.
- **Model differences:** what works on one model and not another, and the quirks to watch for.
- **Safety:** every command in `opcodes.yaml` is marked by risk, so you know which ones change stored data.

New here? Read **[CONCEPTS.md](CONCEPTS.md)** first. It explains connection, pairing, framing, checksums, and the login once, with each brand's differences called out.

Building an app or a display? Read **[CLIENT-GUIDE.md](CLIENT-GUIDE.md)** next. It covers the behavior the byte tables don't tell you: lost bonds, link drops, where mute and lockout state really come from, and how to leave settings as you found them.

This is a first version with known gaps. Everything I know so far is in the detector pages. Everything I don't know yet is in **[OPEN-QUESTIONS.md](OPEN-QUESTIONS.md)**, with the capture or test that would answer each one. If you own one of these detectors, that's the best place to help.

## Detectors

| Detector | Folder | Where it stands |
|---|---|---|
| Uniden R4, R4W, R8, R8W, R9W | [`uniden/`](uniden/PROTOCOL.md) | Most complete. Text protocol. Alerts (including MRCD on the R8W), telemetry, mute, unmute, laser jammer modes, and lockout work. Settings mapped from official app sweeps of the R8W and R4. |
| Valentine One Gen2 | [`valentine-one/`](valentine-one/PROTOCOL.md) | Valentine publishes the ESP protocol. We cover how it fits together and what we confirmed, and link to the official spec. |
| Valentine One Gen1 | [`valentine-one/GEN1.md`](valentine-one/GEN1.md) | Through a V1connection LE module, firmware V3.8945. Same ESP packets. Laser shows only in display data, never in the alert table. Mode letters, region bits, and mute confirmed. |
| Escort Redline 360c | [`escort/`](escort/PROTOCOL.md) | Binary `F5` frames behind a login, plus a pre-login step whose details are withheld. Alerts, mute, the physical mute button, and the full settings, band, marker, and K filter maps are confirmed, with band labels from the official app. No unmute. Lockout and unlock (`80`, `81`) confirmed. Direction is Inferred. Laser `r0` is open. |
| Escort Max 360c | [`escort/`](escort/PROTOCOL.md) | The original Wi-Fi model. Same `F5` protocol and pre-login step as the Redline 360c, with the Redline 360c's setting numbers plus K Notch Filter `2A`. Ka, K, and laser alerts, mute, and every setting, band, and marker write confirmed with the official app, at owner settings. Its GATT handles differ from the other 360c models, so find characteristics by UUID. Unmute is ignored. Laser field is `00 00`, no gun ID, and no laser direction. Lockout is open. |
| Escort Max 360c Mk II | [`escort/`](escort/PROTOCOL.md) | Same layout and pre-login step as the Redline 360c. Services, identity, Ka and K alerts, and every setting, band, marker, and K filter write confirmed with the official app. Direction is Inferred. Mute is open. |
| Escort Max 360 Mk II | [`escort/`](escort/PROTOCOL.md) | Same `F5` protocol and setting numbers as the Max 360c Mk II, with a smaller GATT, no account step, and LE Legacy pairing. Ka, K, and laser alerts, mute, and every setting, band, marker, and K filter write confirmed with the official app, from factory defaults. Laser has no gun ID. Unmute is ignored. A lockout with no GPS fix is refused with `84 01`. Direction is Inferred. |
| Escort Max 3 | [`escort/`](escort/PROTOCOL.md) | Same `F5` protocol as the Max 4, with the Max 360 Mk II's small GATT, no account step, and LE Legacy pairing. No arrows. Ka, K, and laser alerts, mute, and every setting, band, and marker write confirmed with the official app, at owner settings. New RDR band switch, no Standard Plus, no K filters. Unmute is ignored. Laser field is `00 00`, no gun ID. Lockout is open. |
| Escort Redline Ci 360c | [`escort/`](escort/PROTOCOL.md) | Same `F5` protocol as the Redline 360c, tested through a third-party client. Laser gun ID in r1, the laser shifter setting, locked-out alerts, band bits, keypad setting pushes, and the speed limit in mph are confirmed. Mute and lockout with its own button confirmed. Every session so far ended in a link drop, cause open. App mute is open. |
| Escort MaxCam 360c | [`escort/`](escort/PROTOCOL.md) | Works end to end from a third-party client: login, alerts, mute, settings. Unmute and direction are open. The dash cam service carries the M2's `AA 55` channel, setting names open. |
| Escort Max 4 | [`escort/`](escort/PROTOCOL.md) | Login from a third-party client, Ka, K, and laser alerts, and the full settings, band, and marker maps with writes are confirmed. Mute and lockout are open. |
| Cobra RAD 700i | [`cobra/`](cobra/PROTOCOL.md) | Uses the Escort framing and login, with its own page. Alerts with laser pulse rate, mute, unmute, lockout and unlock, all 17 settings, markers, and the band block are confirmed. |
| Cobra RAD 490i | [`cobra/`](cobra/PROTOCOL.md) | Login from a third-party client, Ka, K, and laser alerts, mute, the settings map with writes, and the band bits are confirmed. No GPS. Sends family byte `00`, so identify it by name or service. Laser has a fixed rate field and strength, so show it as present or absent. Unmute and lockout are open. |
| Cobra RAD 480i | [`cobra/`](cobra/PROTOCOL.md) | RAD series Cobra with the RAD 490i's `82` alerts and model string `ESCD5`, but it needs pairing and sends its own `A1`. Ka, K, and laser alerts, 15 settings with writes, four markers, and the band bits are confirmed with the official app. Laser is one fixed record with no pulse rate. No GPS. |
| Cobra DualPro 360 | [`cobra/`](cobra/PROTOCOL.md) | An Escort Max 360 Mk II class detector under the Cobra name. It advertises the Cobra service, sends family byte `02`, and uses the long `A9` alerts with arrows, LE Legacy pairing, and Escort setting numbers. Ka, K, and laser alerts, mute, 18 settings, markers, and the five byte band block are confirmed with the official app. Unmute is ignored. Laser has no direction and a fixed strength. Lockout is open. |
| Radenso DS1 | [`radenso-ds1/`](radenso-ds1/PROTOCOL.md) | Same GATT and text format as Uniden, with its own settings layout. K, Ka, and laser alerts, mute, unmute, lockout, and unlock confirmed. Lockout needs a GPS fix. Field 7 is the only lockout report. Poll alerts and telemetry. |
| AntiLaser Priority (ALP) | [`alp/`](alp/PROTOCOL.md) | A laser jammer, not a detector. Short binary frames with a 7-bit checksum behind a PIN. Laser front and rear with a gun ID, and profile A, B, C confirmed. PIN bytes withheld. Disarm, jam states, park mode, and settings are open. |
| TMG | [`tmg/`](tmg/PROTOCOL.md) | A laser jammer. Early and partial. Classic Bluetooth serial, not LE. Pairing, the firmware banner, the heartbeat, and the app's frames are confirmed. The unit ignored every command on our bench, so what the commands do is open. |
| Escort M2 dash cam | [`escort/M2.md`](escort/M2.md) | Not a detector. Its own `AA 55` frames over BLE. Framing, 19 settings, the Wi-Fi access point switch, driver ID, and SD card commands confirmed. |

The Escort M2 dash cam advertises the Cobra service id but isn't a detector and doesn't use the `F5` protocol. Detector clients should skip it. Its own control channel is on [`escort/M2.md`](escort/M2.md).

Feature by feature status for every model is in [COVERAGE.md](COVERAGE.md).

## Repository structure

```text
CONCEPTS.md                shared ideas: connection, pairing, framing, checksums, login
CLIENT-GUIDE.md            client behavior: connecting, mute, lockout, alerts, settings, testing
<brand>/PROTOCOL.md        the detector page, for people
valentine-one/GEN1.md      the Valentine One Gen1 through a V1connection LE
<brand>/opcodes.yaml       the same facts, for code
clients/<brand>/           reference client.py and decoder.py for each brand
clients/escort/m2.py       decoder for the Escort M2 dash cam
test-vectors/<brand>.yaml  real captured frames and their expected decodes
test-vectors/escort-m2.yaml  the same for the M2
tests/                     pytest runner for the test vectors
mkdocs.yml                 docs site over these files
COVERAGE.md                feature status per model
OPEN-QUESTIONS.md          what I don't know yet, and how to find out
```

Every detector page and the M2 page use the reference format: each message has its direction, a byte table, and a real captured example with a decode, or says "No captured example yet." Each page opens with a Mermaid diagram of the main flow. [CONCEPTS.md](CONCEPTS.md#reading-a-reference-entry) explains how to read an entry.

## Quick start

Run the decoder against the test vectors. No detector needed.

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install pytest pyyaml
pytest
```

Talk to a detector you own, parked. Install bleak, then run the client for your brand:

```sh
pip install bleak
python clients/uniden/client.py             # R4, R4W, R8, R8W, R9W. Bond in BT Pairing first
python clients/radenso-ds1/client.py        # DS1. Bond in pairing mode first. Polls, never writes settings
python clients/valentine-one/client.py      # V1 Gen2. No pairing
python clients/escort/client.py --auth my_auth.py   # MaxCam 360c, Max 4. Bond first
python clients/cobra/client.py --auth my_auth.py    # RAD 700i, RAD 490i, RAD 480i (bond first). Not the DualPro 360
python clients/alp/client.py --pin my_pin.py        # ALP laser jammer. PIN module supplied by you
```

Each client connects, does any login its detector needs, subscribes, and prints each alert. The Uniden, DS1, and Valentine One clients take `--mute` to mute the first alert once.

- **Uniden: subscribe to Response `5987b4ef` before you send a command.** Every reply (`RDrespACK`, `RDrptMUTE`, `RDrptSETC`, `BTdn...`) arrives only as a notification there. Skip it and the detector still obeys, but you never see a reply. The Uniden client does this already. See the [Uniden GATT section](uniden/PROTOCOL.md#gatt).

- **Escort and Cobra need a login module you write yourself**, because this repo doesn't publish how the answers are computed. See the top of [`clients/cobra/client.py`](clients/cobra/client.py). The ALP needs a PIN module you write yourself, for the same reason. See the top of [`clients/alp/client.py`](clients/alp/client.py).
- The Escort client skips the Redline 360c, Max 360c, and Max 360c Mk II, which need a pre-login step whose details are withheld. The Max 360 Mk II and Max 3 have no such step, but the client hasn't been tried on them.
- Each `clients/<brand>/decoder.py` has no Bluetooth code. Use it on your own logs, or in another app.

| Brand | Client | Decoder | Test vectors |
|---|---|---|---|
| Escort | [`clients/escort/client.py`](clients/escort/client.py) | [`decoder.py`](clients/escort/decoder.py), [`m2.py`](clients/escort/m2.py) | [`escort.yaml`](test-vectors/escort.yaml), [`escort-m2.yaml`](test-vectors/escort-m2.yaml) |
| Cobra | [`clients/cobra/client.py`](clients/cobra/client.py) | [`decoder.py`](clients/cobra/decoder.py) | [`cobra.yaml`](test-vectors/cobra.yaml) |
| Uniden | [`clients/uniden/client.py`](clients/uniden/client.py) | [`decoder.py`](clients/uniden/decoder.py) | [`uniden.yaml`](test-vectors/uniden.yaml) |
| Radenso DS1 | [`clients/radenso-ds1/client.py`](clients/radenso-ds1/client.py) | [`decoder.py`](clients/radenso-ds1/decoder.py), reuses Uniden's | [`radenso-ds1.yaml`](test-vectors/radenso-ds1.yaml) |
| Valentine One | [`clients/valentine-one/client.py`](clients/valentine-one/client.py) | [`decoder.py`](clients/valentine-one/decoder.py) | [`valentine-one.yaml`](test-vectors/valentine-one.yaml) |
| ALP | [`clients/alp/client.py`](clients/alp/client.py) | [`decoder.py`](clients/alp/decoder.py) | [`alp.yaml`](test-vectors/alp.yaml) |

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
- **Documented by the manufacturer**: stated in the maker's own manual, support page, or published spec, with a link. Not yet seen in our captures.
- Anything I don't know yet isn't guessed on the pages. It goes in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md).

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

Not made, endorsed, or supported by Valentine Research, Uniden, Radenso, Escort, Cobra, Cedar Electronics, AntiLaser Priority, or the makers of TMG. Product names are trademarks of their owners. The Valentine One folder works in connection with Valentine's ESP Serial Protocol, which belongs to Valentine Research, Inc.

## License

- Documentation: CC BY 4.0. See `LICENSE-docs`.
- Code, including the YAML files, clients, tests, and test vectors: MIT. See `LICENSE`.
- Third-party specs keep their own terms. Valentine's ESP specification isn't covered by our licenses.

History is in [CHANGELOG.md](CHANGELOG.md).
