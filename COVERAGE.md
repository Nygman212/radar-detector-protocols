# Coverage

What works on each detector model, feature by feature. Details live in each family's `PROTOCOL.md`. Gaps, with the test that would close each one, are in `OPEN-QUESTIONS.md`.

- **Verified**: seen working on a real detector.
- **Inferred**: from patterns, published code, or published notes, not yet confirmed.
- **Open**: I don't know yet. See `OPEN-QUESTIONS.md`.
- **n/a**: the model doesn't have the feature.

## Reference pages, code, and test vectors

Every page uses the reference format: direction, byte table, and a captured example for each message. "No example yet" counts messages in the page's summary table with no capture on disk. Withheld means login bytes, user data, the M2 format command, or ALP PIN bytes and frames whose content isn't known yet, left out on purpose.

| Page | Messages | Captured example | No example yet | Withheld | Client | Test vectors |
|---|---|---|---|---|---|---|
| Escort | 45 | 37 | 4 | 4 | MaxCam 360c, Max 4 | 198 frames, 7 streams, 51 client frames |
| Escort M2 | 18 | 14 | 0 | 4 | none (no alerts) | 9 frames, 2 streams, 8 client frames |
| Cobra | 38 | 34 | 0 | 4 | RAD 700i, RAD 490i, RAD 480i | 65 frames, 2 streams, 16 client frames |
| Uniden | 19 | 16 | 2 | 1 | all five models | 88 values, 27 commands, 64 setting offsets |
| Radenso DS1 | 7 | 6 | 1 | 0 | DS1 | 17 values, 7 commands |
| Valentine One | 13 | 5 | 7 | 1 | V1 Gen2 | 13 frames, 1 stream, 2 client frames |
| Valentine One Gen1 | 12 | 11 | 1 | 0 | none tested | 10 frames |
| ALP | 16 | 11 | 0 | 5 | ALP control unit, PIN module supplied by you | 27 frames, 2 streams, 3 client frames |
| TMG | 8 | 8 | 0 | 0 | none (partial, no command acted on) | none yet |

The gaps are listed under "Messages with no captured example yet" in `OPEN-QUESTIONS.md`.

## Uniden

| Feature | R4 | R4W | R8 | R8W | R9W |
|---|---|---|---|---|---|
| Connect | Verified | Verified | Verified | Verified | Verified |
| Alerts | Verified | Verified | Verified | Verified | Verified |
| Direction | n/a (Inferred) | n/a | Verified | Verified | Verified |
| Telemetry | Verified, notifies | Verified | Verified, notifies on UI 145 (two sessions), poll if nothing arrives | Verified | Verified |
| Photo radar | Open | Open | Open | Verified (`MRCD` band text) | Open |
| Mute | Verified | Verified | Verified | Verified | Verified |
| Unmute | Verified | Inferred | Verified | Inferred | Inferred |
| Lockout | Refused with no GPS fix (Verified), open with a fix | Verified (`BTdnSDEND`) | Verified (`RDrptMMEM`, refused until a GPS fix) | Inferred | Verified |
| Settings | Verified (401 writes, Expert tab, laser jammer settings included) | Inferred | Verified (329 writes, Expert tab, then 57 more with the jammers reseated, laser jammer settings included) | Verified (85 settings, then 20 more in a re-sweep, laser jammer settings included) | Inferred |

- Unmute (`BTreqMUTE:0`) works on the R-series. Verified on the R4 and R8. Which other models exactly is Inferred.
- The R4 answers mute and lockout with `RDrptMUTE` and `RDrptMMEM`, not `BTdnGDEND` and `BTdnSDEND`. Verified. The R8 answers mute and unmute with `RDrptMUTE` too, 11 of 11, and its own mute button sends nothing on Response, 6 of 6. Verified. The R8 answers lockout and unlock with `RDrptMMEM` too, and refused 4 of 4 before it had a GPS fix. Verified. The R4W answers them with `BTdnSDEND`. Verified.
- The R4 and R8 end each setting change with `RDrptSETC:1`, the R8W with `BTdnSDSTR:1`. Verified.
- X, K, and Ka Band Sensitivity, Rear K, Ka, and X Band Balance, and K Block1 to 3 Filter Direction: Verified on the R8 only.
- Laser jammer modes (`BTreqMUTE:3` and `:4`): Verified on the R4W and the R4 with jammers. On the R4 they change Settings 1 byte 21.
- Replies come only as notifications on Response `5987b4ef`. A client that doesn't subscribe to it sees no replies. Verified on the R4. On the R8 every reply arrived there too, within 70 ms of the write. Verified.
- R4 laser alert field 1: `02` jamming right now, `01` not jamming. It isn't a gun ID. Field 1 is the only report of Pulse mode's automatic disarm. Verified on the R4 across three sessions. Laser strength is fixed (`5` on the R4, `8` on the R8 in 105 of 105), so a laser meter means nothing.
- R8 laser alerts with no jammers: field 1 `01`, field 6 `0` (no direction), and field 5 a gun number, `1` and `2` for two different guns. Verified. The gun names are Seen once.
- The R8 kept a laser mute across a `0&0&0&0` right after an app mute, 2 of 2. Seen twice. Read field 7 on every record.
- R4 front-panel mute during an armed laser alert sends `RDrptMUTE:4=1`, and putting the jammers back sends `RDrptMUTE:3=1`, both unprompted. Verified.
- Laser jammer settings (Laser TP, mode, pulse times, TP1 to TP6, button Rx modes) and the jammer interface version: Verified on the R8W with jammers. The same settings plus Laser Gun ID Voice: Verified on the R4, including TP5. On the R8 with the jammers reseated: Laser TP Mode, TP1 to TP6, Laser Gun ID Voice, and both button Rx modes Verified, same indices and codes. Its Laser TP switch, pulse times, and Laser Rx Mode Tone weren't written.
- R9W front and rear duplicates: the cause is Verified from my hands-on use. The R9W treats its front and rear antennas as separate detectors, so a close signal appears more than once and a distant one may appear once. Which slot group belongs to which antenna is Inferred. See the Uniden page.
- The original R9 (non-W) hasn't been tested.

## Valentine One

| Feature | Gen2 (V4.1039) | Gen1 (V3.8945) through a V1connection LE |
|---|---|---|
| Connect | Verified | Verified with V1connection. Pairing open |
| Alerts | Verified | Verified for K and Ka in the alert table. Laser only in display data |
| Direction | Verified | Verified |
| Photo radar | Inferred | Open |
| Mute | Verified | Verified (button and `reqMuteOn`) |
| Unmute | Verified | Verified with `reqMuteOff` from a third-party display. V1connection can't |
| Lockout | n/a, apps do it | n/a, apps do it (Inferred) |
| Mode | Verified (aux1) | Verified (idle letter, USA and Euro) |
| Settings | Inferred | Region bit Verified (user byte 2 bit 1). Writes round trip. Other bits Inferred |

## Escort

| Feature | Redline 360c | Redline Ci 360c | Max 360c Mk II | Max 360 Mk II | MaxCam 360c | Max 4 | Max 3 | Max 360c |
|---|---|---|---|---|---|---|---|---|
| Connect and login | Verified with the official app (`A5` is `F5 02 A5 00`). Third-party client open (pre-login step) | Verified with a third-party client. Official app not captured. Every session ended in a CBError 6 drop, cause open | Verified with the official app. Third-party client open (pre-login step) | Verified with the official app. No pre-login step. LE Legacy pairing. Third-party client not tried | Verified | Verified | Verified with the official app. No pre-login step. LE Legacy pairing. Third-party client not tried | Verified with the official app. Pre-login step. LE Legacy pairing seen when the phone didn't ask for Secure Connections. Third-party client not tried |
| Alerts | Verified (`A9`), Ka, K, laser | Verified (`A9`), K, laser | Verified (`A9`), Ka, K | Verified (`A9`), Ka, K, laser | Verified (`82`) | Verified (`82`), Ka, K, laser. X open | Verified (`82`), Ka, K, laser. X open | Verified (`A9`), Ka, K, laser. X open |
| Direction | Inferred (r3 and r4) | Inferred (r3 and r4) | Inferred (r3 and r4) | Inferred (r3 and r4). Laser direction not in the bytes (Verified) | Open | n/a (Inferred) | n/a (Verified). No arrows, r3 bits 5 to 7 always 0 | Inferred (r3). Rear arrow seen, every shot was from the rear. Laser arrow is fixed, no direction (Verified) |
| Photo radar | Open | Band bit 6 seen (Verified as bytes) | Open | Open | Open | Open | Open | Open |
| Mute | Verified. Button state in `99` | Own button Verified (state in `99`). App mute Open | Open | Verified. Button press mutes (`80 01`, state in `99`) | Verified | Open | Verified. App mute and button press (`80 01`, state in `99`) | Verified. App mute and button press (`80 01`, state in `99`) |
| Unmute | Verified none | Open | Open | Verified none | Open | Open | Verified none | Verified none |
| Lockout | Verified (`80` and `81` from the official app, band bit 5) | Verified (band bit 5 clear, own-button unlock, lockouts it makes itself). `80` and `81` Inferred | Inferred | `80` refused with `84 01` without GPS (Verified). Successful lockout open | Inferred | Inferred | Inferred | Open |
| Settings | Verified (full map). Names of `04`, `08`, `10` Inferred | Verified (read, keypad pushes, shifter `09` writes). Names Inferred from the Redline 360c map | Verified (full map, writes) | Verified (full map, writes, factory defaults) | Verified (all 21 numbers and `8B` lists read from the official app, sensitivity write). Names Inferred, not swept | Verified (full map, writes, swept twice) | Verified (full map for the nine app settings, writes, owner state). Factory defaults and hidden settings open | Verified (full map, writes, owner state). Factory defaults open |
| Band block | Verified, labels from the official app. X-Band by elimination, Inferred | Verified for X, Mesta Fusion, and the MultaRadar pair. Which MultaRadar bit is which open | Verified (full map, writes) | Verified (full map, writes, Ka Narrow 1 to 10) | Verified as read (5 bytes and mask). Bit labels Inferred | Verified (full map, writes) | Verified (full map, writes, adds RDR, Ka Narrow 1 to 9). RDR meaning open | Verified (full map, writes, Ka Narrow 1 to 10, no POP or Mesta Fusion) |
| Speed limit `A9` | Verified as sent (`00 00` only) | Verified in mph | Verified as sent (`00 00` only) | Verified as sent (`00 00` only) | Open | Verified as sent (`00 00` only) | Verified as sent (`00 00` only) | Open |
| Laser gun ID | n/a. r0 type field open | Verified (r1). Names by shot order, Inferred | Open | None sent (Verified) | n/a | n/a | None sent (Verified). `00 00` or `7F 01`, both laser | None sent (Verified) |
| Jam state over BLE | n/a | Open (not seen in two Shift-mode frames) | n/a | n/a | n/a | n/a | n/a | n/a |
| Dash cam | n/a | n/a | n/a | n/a | `AA 55` channel Verified (M2 framing, reads only). Setting names open | n/a | n/a | n/a |

Not tested: Max 360. Whether it uses the Escort protocol is open. The Max 3 and Max 360c were swept at their owner settings, not factory.

## Escort M2 dash cam

Not a detector. Clients that look for detectors must filter it out. Camera control is on `escort/M2.md`.

| Feature | Status |
|---|---|
| Connect | Verified with the official app. Bonding open |
| `AA 55` framing and checksum | Verified |
| Settings read, allowed values, write | Verified (19 of 21 settings decoded, 3 of them Inferred) |
| Wi-Fi access point switch | Verified |
| Driver ID text | Verified |
| SD card info, format, status | Verified. Some reply fields open |
| Camera events over BLE | Verified none for the emergency button |

## Cobra

Uses the Escort framing and login. Details in `cobra/PROTOCOL.md`. The DualPro 360 follows the Escort 360 models.

| Feature | RAD 700i | RAD 490i | RAD 480i | DualPro 360 |
|---|---|---|---|---|
| Connect and login | Verified | Verified, official app and third-party client | Verified with the official app. Pairing required | Verified with the official app. LE Legacy pairing, no account step |
| Services and characteristics | Verified (same as the RAD 490i) | Verified | Verified, own handles | Verified, Escort UUIDs under the Cobra service |
| Alerts | Verified (`82`) | Verified (`82`), Ka, K, laser. X open | Verified (`82`), Ka, K, laser. X open | Verified (`A9`), Ka, K, laser |
| Direction | n/a (Inferred) | n/a (Inferred) | n/a (Inferred) | Verified for radar (r3). Laser has none |
| Photo radar | Open | Open | Open | Open |
| Mute | Verified | Verified (echo and status) | Open | Verified (app mute and button) |
| Unmute | Verified (`9E 00`) | Echoed. Effect open (auto mute) | Open | Verified none (echoed, ignored) |
| Lockout | Verified (needs GPS fix, Inferred) | Open (no GPS, Inferred) | Open (no GPS, Inferred) | Open (the app sent no `80` without GPS) |
| Settings | Verified (all 17, writes) | Verified (all 13 named, writes. Cruise and over speed stepping open) | Verified (all 15, writes) | Verified (all 18, writes) |
| Band block | Verified (X, K, Ka Super Wide, laser, MultaRadar) | Verified (X, K, Ka Super Wide, laser bits) | Verified (X, K, Ka Super Wide, laser bits) | Verified (5 bytes, Ka Narrow 1 to 10, TSR, MultaRadar CD) |
| Markers (`93`, `97`, `9B`) | Verified (red light camera, speed camera, speed trap) | Verified (red light camera, speed camera, speed trap) | Verified (adds Other) | Verified (adds Other, red light and speed camera, air patrol) |
| Laser pulse rate | Verified | Fixed `00 01`, not a pulse rate (Inferred) | Fixed `00 01`, not a pulse rate (Verified) | n/a (`00 00`) |
| Laser strength | Seen `1E` | Fixed (Verified), show present or absent | Fixed (Verified), show present or absent | Fixed (Verified), show present or absent |
| Dash cam | n/a | n/a | n/a | n/a |

## Radenso DS1

| Feature | Status |
|---|---|
| Connect | Verified |
| Alerts | Verified for K, Ka (`KA`), and laser. X open |
| Direction | n/a. Always `0`, the DS1 has no arrows (Verified) |
| Telemetry | Verified, poll only. GPS status `C` and `D` Verified |
| Photo radar | Open |
| Mute | Verified, field 7 `2`. `RDrespACK` and `RDrptMUTE` to one client, no reply to another |
| Unmute | Verified |
| Lockout | Verified (`BTreqMMEM` with a GPS fix, K and Ka, field 7 `3`, kept across a power cycle). Ignored without a fix |
| Settings | Read Verified (81 bytes). One write Verified (byte 69). Bytes 0 and 69 Verified, the rest Inferred, from Radenso's published code |

## AntiLaser Priority (ALP)

A laser jammer, not a radar detector. One control unit, parked, through a third-party client. Details in `alp/PROTOCOL.md`.

| Feature | Status |
|---|---|
| Connect | Verified. Bonding open |
| PIN | Verified: silent until a correct PIN, wrong PIN rejected in under 0.1 s, link stays up. Lockout after several wrong PINs open |
| Framing and checksum | Verified (730 ALP frames, 84 phone frames) |
| Laser, front and rear | Verified (`90 06`, `90 07`) |
| Gun ID | Verified for a real LTI TruSpeed S and five tester buttons. Real guns for the tester IDs Inferred |
| Profile A, B, C | Verified (step and report) |
| Jam state, disarm, jam-to-kill | Open |
| Park mode | Open |
| Settings | Open. Per-profile frames seen, meaning open |
| Firmware version | Open |

## TMG laser jammer

Early and partial. A laser jammer on classic Bluetooth, not LE. One control unit with no heads connected. Details in `tmg/PROTOCOL.md`.

| Feature | Status |
|---|---|
| Connect | Verified (Serial Port Profile, name `LD`, PIN `1234`) |
| Firmware version | Verified (banner at connect) |
| Heartbeat | Verified (`C` about once a second). Meaning open |
| App commands | Bytes Verified. Effect open: the unit ignored all of them |
| Laser, jam state, gun ID | Open |
| Settings | Open |
