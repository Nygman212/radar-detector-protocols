# Uniden R4, R4W, R8, R8W, R9W

Uniden's Bluetooth detectors send short UTF-8 text messages over Bluetooth LE. Alerts look like `1,00,KA,3,33,33.7850,R,1&0&0&0`. Commands look like `BTreqMUTE:1`. Uniden doesn't publish the protocol.

The Radenso DS1 uses the same GATT layout and text format, with a different settings table. See `../radenso-ds1/`.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns or published notes, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things I don't know yet are in `../OPEN-QUESTIONS.md`.

Every example string on this page was captured from a real detector unless it's marked synthetic. Wi-Fi network names are never shown.

Reference code: [`../clients/uniden/`](../clients/uniden/client.py). Test vectors: [`../test-vectors/uniden.yaml`](../test-vectors/uniden.yaml).

## At a glance (Verified)

- Models: R4, R4W, R8, R8W, R9W. The original R9 (non-W) hasn't been tested.
- Bluetooth LE, one connection at a time.
- Pairing only while the detector's BT Pairing menu item is active. No app-level login.
- UTF-8 text. `&` separates fields or slots, `,` separates values.
- GPS data: heading, speed, altitude, GPS status, and camera warnings. No coordinates in live data.

## Model differences (Verified unless marked)

| Model | Name | Arrows | Slots | Telemetry |
|---|---|---|---|---|
| R4 | `R4@xx` | none, one front-facing antenna like the R4W. Direction always `0` in our captures | 4 | notifies about once a second |
| R4W | `R4W@xx` | none, direction always `0` | 4 | notifies about once a second |
| R8 | `R8@xx` | front, side, rear | 4 | notifies about once a second on UI firmware 145. Poll if nothing arrives, see below |
| R8W | `R8W@xx` | front, side, rear | 4 | notifies about once a second |
| R9W | `R9W@xx` | front, side, rear | 8, two groups of four | notifies |

- The R4 can take up to about 90 seconds to accept a connection after the other side restarts.
- R8 telemetry: an earlier R8 session saw no telemetry notifications. Our R8 on UI firmware 145 notified telemetry about once a second with the official app subscribed in both sessions we have: 378 in 6.5 minutes, and 7,352 in 2 h 4 min (0.99 a second, longest gap 2.0 s). What made the earlier session different I don't know yet (question 131). If nothing arrives, poll it.
- R4 telemetry: notified about once a second for 2 h 39 min with the official app subscribed (9,392 notifications). Verified.
- The R9W often reports one signal more than once, because it treats its front and rear antennas as separate detectors. See R9W front and rear duplicates.
- Alerts notify on every model.

## Main flow

Connect, subscribe, receive an alert, and mute it. No login. Strings from an R4W session with a third-party display (`jammer-capture-r4w.log` lines 127 to 147).

```mermaid
sequenceDiagram
    participant P as Phone or display
    participant D as R4W
    P->>D: Connect. Bond once, in BT Pairing mode
    P->>D: Notify on Response 5987b4ef
    P->>D: Notify on Alerts 6eb675ab and Telemetry 6c290d2e
    D-->>P: Alerts: 0&0&0&0, all clear
    D-->>P: Telemetry: 12.6&0&0,0,0,D&0&0&C&D
    D-->>P: Alerts: 1,00,K,5,119,24.2010,0,1&0&0&0
    P->>D: Command: BTreqMUTE:1
    D-->>P: Response: RDrespACK
    D-->>P: Response: BTdnGDEND:1=1
    D-->>P: Alerts: 1,00,K,5,119,24.2010,0,2&0&0&0, muted
    D-->>P: Alerts: 0&0&0&0, all clear
```

On an R8, telemetry may not notify. Read it about once a second if nothing arrives.

## Finding the detector (Verified)

- Advertises only in BT Pairing mode, or when already bonded and nothing is connected. An idle unpaired detector is silent.
- Stops advertising as soon as anything connects, including a phone app in the background.
- Name `<model>@xx`. The two hex digits are the last byte of the detector's Bluetooth address.
- Random static address starting `E0:00:00:00`. Doesn't change across power cycles. The DS1 uses `E0:00:01`.
- No service UUIDs in the advert. Filter on name or address.
- Pairing-mode marker: a one-byte manufacturer data field. `00` normally, `01` in BT Pairing mode. Seen on an R8.
- After bonding, an R8 can show up in scans with an all-zero address. Match it to the bond by name suffix.

Example advertisement (synthetic):

```text
02 01 06              flags
02 ff 00              manufacturer data: 00 normal, 01 pairing mode
07 09 52 38 57 40 ?? ??   complete name "R8W@xx"
```

## Pairing and connecting (Verified)

1. On the detector: MENU, then BT Pairing, then MENU.
2. Connect and bond. Standard "Just Works" bonding. No PIN.
3. Discover services and subscribe. After bonding, the detector reconnects without pairing mode.

What goes wrong:

- Not in pairing mode: the pairing request is refused with SMP error `0x09`. Retrying doesn't help.
- Connected but not bonded: Device Information reads work, custom characteristics answer "Insufficient Encryption," and the link drops during discovery.
- The other side kept an old bond: pairing fails even in pairing mode. Remove the old bond and pair again.
- macOS holds a pairing the detector forgot: connects fail with "Peer removed pairing information." Remove it in System Settings first.

## GATT

Data service `18424398-7cbc-11e9-8f9e-2a86e4085a59` (Verified):

- **Telemetry** `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Read, notify. About once a second.
- **Alerts** `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. Read, notify. Full snapshot on every change.
- **POI** `15005991-b131-3396-014c-664c9867b917`. Read, notify. Binary camera and user-mark records. An R9W declared it with properties `0x16` and notified it while driving, sending the records near the car as they changed (Verified, Dukes DevTrace). Records seen are 13 bytes starting `01 0B` and 12 bytes starting `02 0A`, each with two big-endian float32 coordinates. The other fields are open. Holds real locations, never publish its contents. A parked R4 and R8 notified `00 00` about once a second with the official app subscribed.
- **Settings 1** `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`. Read, notify. 240-byte settings table. An R8W, an R4, and an R8 notified the whole table after every `BTreqSETC` that changed a value.
- **Settings 2** `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Read. All `ff` on the R8W and R4W.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59` (Verified):

- **Command** `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response. `BTreq...` strings.
- **Response** `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify (properties `0x12`). `RDresp...`, `RDrpt...`, and `BTdn...` replies.

> **Turn on notify for Response `5987b4ef` before you send any command.** Every reply (`RDrespACK`, `RDrespNAK`, `RDrptMUTE`, `RDrptMMEM`, `RDrptSETC`, and the `BTdn...` lines) arrives only as a notification on it. If you don't subscribe, commands still work, but you never see a reply, and you also miss the R4's unprompted `RDrptMUTE:4=1` and `:3=1` jammer reports. Verified on the R4 with an iPhone app: on one connection it subscribed to Alerts, Settings 1, and POI but not Response, sent `BTreqMUTE:1` and `:0`, and got no reply at all. On a later connection it subscribed to Response too and got `RDrespACK` 35 ms and `RDrptMUTE:1=1` 66 ms after `BTreqMUTE:1`. The official Android app writes `01 00` to the Response descriptor on every connect and never reads the characteristic. All seven R4 connections in the iPhone logs declared Response with properties `0x12` (read, notify) and Command with `0x04` (write without response).

Device Information `0x180A`:

- Model Number `0x2A24`: a Bluetooth module ID starting `WBM0`, not the detector model. Verified.
- Firmware Revision `0x2A26`: slash-separated, model first, such as `R8W/NA/NA/NA/NA/<date>/NA/NA`. Verified for the first field. On an R4 and an R8 it read `NA/NA/NA/NA/NA/NA/NA/NA`, with no model (Verified, service discovery).
- Software Revision `0x2A28`: model first, then versions and a date. Verified on the R4 and R8, where it holds the module versions string, such as `R4/143/128/123/108/20261110/999/124/113`. See Firmware and module versions. On the DS1, `0x2A28` holds the running versions and `0x2A26` the staged ones, so read `0x2A28` for the running firmware. Inferred.
- Readable before bonding. Verified.
- On an R8W the official app reads two Device Information strings on connect and again on its Firmware Updates screen. One starts with the model and carries every module version, including the laser jammer interface. The other starts `REV/`. See Firmware and module versions. Verified. Which of `0x2A26` and `0x2A28` holds which string on the R8W I don't know yet, because that capture has no service discovery (question 106). On the R4 and R8 the app read `0x2A26` (`NA/...`) and `0x2A28` (model and versions), in that order, on connect. Verified.

Other GATT notes:

- Each custom characteristic has a `0x2901` description, but it only says `Data_1` to `Data_5`. Verified.
- Commands only work on `2c86686a`. Writing a command to Settings 1 gets `RDrespNAK`. Inferred.
- Alert packets with several alerts, and every R9W packet, exceed 20 bytes. Negotiate a larger MTU. Verified.

## Framing (Verified)

- Text, no line endings. Trim stray trailing NULs and spaces.
- Commands: `BTreq` + four-letter code + `:` + arguments. No `\r\n`. Hex arguments uppercase.
- Every command gets `RDrespACK` or `RDrespNAK` first, then often a `BTdn...` or `RDrpt...` report, all as notifications on Response.
- Old line-based commands such as `MUTE\r\n` get `RDrespNAK`. Inferred.

## Startup sequence

1. Connect and bond.
2. Read `0x2A26`. The first field is the model.
3. Read Settings 1 if you want to match the detector's colors and modes. Subscribe to it to see changes you make with `BTreqSETC`.
4. Subscribe to Response `5987b4ef` before sending commands. Replies only arrive as notifications there. See GATT.
5. Subscribe to alerts and telemetry. On an R8, poll telemetry about once a second if no notification arrives.

## Message reference

Every message is UTF-8 text with no length, checksum, or line ending, so the tables give a character offset for fixed parts and a field number for `,` or `&` separated parts. Full list with risk classes in `opcodes.yaml`.

Every example below was captured from a real detector, either by a third-party display that logs each string it reads and writes, or from Android HCI snoop logs of the official app talking to our own R8W with laser jammers (R8W UI firmware 144), R4 (UI firmware 143), and R8 (UI firmware 145), and to the R4 and R8 again, plus two iPhone app logs of the R4 that record each raw detector string. Sources are in [`../test-vectors/uniden.yaml`](../test-vectors/uniden.yaml). Reference code: [`../clients/uniden/`](../clients/uniden/client.py).

| Message | Name | Direction | Captured example |
|---|---|---|---|
| `BTreqMUTE:1`, `:0` | Mute, unmute | phone to detector | `BTreqMUTE:1` |
| `BTreqMUTE:4`, `:3` | Jammers to receive only, and back | phone to detector | `BTreqMUTE:4` |
| `BTreqMMEM:1,<f>`, `:0,<f>` | Lock out, unlock | phone to detector | `BTreqMMEM:1,24200` |
| `BTreqSETC:<n>=<v>` | Change a setting | phone to detector | `BTreqSETC:21=2` |
| `BTreqGURL:`, `BTreqGWURL:` | Firmware update URL | phone to detector | `BTreqGURL:` |
| `BTreqGWAP:` | Saved Wi-Fi network name | phone to detector | `BTreqGWAP:` |
| `BTreqUMRK:1`, `:0` | Add or delete a user mark | phone to detector | No captured example yet |
| Alerts value | Alert snapshot | detector to phone | `1,00,KA,8,160,34.6760,R,1&0&0&0` |
| Telemetry value | Telemetry | detector to phone | `13.6&0&N,0,482,C&0&56&C&D` |
| Settings 1 value | Settings table, read or notified | detector to phone | 240 bytes, see below |
| Firmware string | Module versions, including laser jammer interface | detector to phone | `R8W/144/113/127/107/20261110/116/124/126/999/999/999` |
| `RDrespACK`, `RDrespNAK` | Command accepted, refused | detector to phone | `RDrespACK` |
| `BTdnGDEND:<cmd>=<r>` | Mute command done | detector to phone | `BTdnGDEND:1=1` |
| `BTdnSDEND:<op>=<r>,<f>` | Lockout done | detector to phone | `BTdnSDEND:1=1,24200` |
| `RDrptSETC:1` | Setting changed, R4 and R8 | detector to phone | `RDrptSETC:1` |
| `RDrptDURL:<url>` | Firmware update URL | detector to phone | `RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin` |
| `RDrptWIAP:<name>` | Saved Wi-Fi network name | detector to phone | withheld, user data |
| `BTdnSDSTR:1` | Setting change done | detector to phone | `BTdnSDSTR:1` |
| `RDrptMUTE:<arg>=<r>` | Mute command done, R4 and R8 | detector to phone | `RDrptMUTE:1=1` |
| `RDrptMMEM:<op>=<r>,<f>` | Lockout done or refused, R4 | detector to phone | `RDrptMMEM:1=0,24151` |

### Phone to detector

All commands go to the Command characteristic `2c86686a`, write without response. Subscribe to Response first.

#### `BTreqMUTE` Mute and jammer control (Verified)

Phone to detector. Replies: `RDrespACK` or `RDrespNAK`, then `BTdnGDEND:<arg>=<1|0>`. The R4 (UI firmware 143) and R8 (UI firmware 145) send `RDrptMUTE:<arg>=<1|0>` in place of `BTdnGDEND` for `1` and `0`. For `4` and `3` the R4 sends no report at all, just a Settings 1 notification. The R8 hasn't been sent `4` or `3`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `MUTE` |
| 9 | 1 | separator | `:` |
| 10 | 1 | arg | `1` mute, `0` unmute, `4` jammers to receive only, `3` jammers back to their previous mode |

```text
BTreqMUTE:1
          1   mute. R4W during K 24.201, then RDrespACK and BTdnGDEND:1=1. Next alert shows mute 2
```

Our R4 (UI firmware 143), a Ka alert muted and unmuted from the official app, Laser TP Off. The left column is seconds from the first line:

```text
+0.000        alert  1,00,KA,5,126,34.6760,0,1&0&0&0     Ka, field 7 = 1, not muted
+1.210        tx     BTreqMUTE:1                          mute
+1.273        rx     RDrespACK
+1.274        rx     RDrptMUTE:1=1                        mute done. No BTdnGDEND
                     (no alert or telemetry notifications for about 2 s)
+3.280        alert  0&0&0&0                              all clear
+13.677       alert  1,00,KA,5,125,34.6760,0,1&0&0&0     next Ka, field 7 = 1
+13.856       alert  1,00,KA,5,126,34.6760,0,2&0&0&0     field 7 = 2 with no command. The R4 kept the mute
+15.933       tx     BTreqMUTE:0                          unmute
+15.977       rx     RDrespACK
+15.996       rx     RDrptMUTE:0=1                        unmute done
```

- `1` and `0`: Verified on R4W, R8W, R9W, the R4, and the R8.
- `4` and `3`: Verified on an R4W with laser jammers, and on the R4 with Uniden laser jammers. On the R4, `4` sets Settings 1 byte 21 (Laser TP Mode) to `02` Receive and `3` puts back the mode it had before, Pulse each time we sent it. Both got `RDrespACK` and a Settings 1 notification, and no `RDrptMUTE`. Verified on the R4. See Jammer receive mode on the R4.
- After each `BTreqMUTE:1` and `:0` on a K or Ka alert, the R4 sent no alert or telemetry notifications for about 2 s. Verified, 4 of 4. Don't take the gap for a dropped link.
- R4 reply timing, measured from the write. On an iPhone: `BTreqMUTE:1` got `RDrespACK` at +35 ms and `RDrptMUTE:1=1` at +66 ms, and `BTreqMUTE:0` got `RDrespACK` at +63 ms and `RDrptMUTE:0=1` at +64 ms. In the Android snoop logs, nine app mutes and unmutes got `RDrespACK` at +27 to +63 ms and `RDrptMUTE` at +52 to +76 ms, and six `BTreqMUTE:4` and `:3` got `RDrespACK` at +30 to +65 ms. Verified on the R4. Every R4 reply came within 80 ms of the write.
- R8 replies, Verified (UI firmware 145, no jammers connected). Every `BTreqMUTE:1` and `:0` got `RDrespACK`, then `RDrptMUTE:1=1` or `RDrptMUTE:0=1`, both as notifications on Response, 11 of 11: 8 in the official Android app's snoop log (2 mutes and 2 unmutes on K, 1 and 1 on Ka, 1 and 1 on laser) and 3 in an iPhone app log (a mute and an unmute on K, a mute on laser). Never `BTdnGDEND`. Timing from the write: `RDrespACK` at +30 to +54 ms, `RDrptMUTE` at +37 to +69 ms. The gap between the two was 1 to 24 ms. Every R8 reply came within 70 ms. See R8 mute and unmute below.
- After each of those 11, the R8 sent no alert notification for 2.03 to 2.10 s after `RDrptMUTE`, the same pause as the R4. In the snoop log telemetry paused too, 8 of 8, apart from one telemetry notification within 20 ms of the write, before the reply, twice. The iPhone app didn't subscribe to telemetry.
- Muting an already muted alert gets `RDrespNAK`. Verified.

#### `BTreqMMEM` Lock out and unlock (Verified, R9W)

Phone to detector. Replies: `RDrespACK`, then `BTdnSDEND:<op>=<1|0>,<f>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `MMEM` |
| 9 | 1 | separator | `:` |
| 10 | 1 | op | `1` lock out, `0` remove the lockout |
| 11 | 1 | separator | `,` |
| 12 | 5 | f | frequency in MHz. Alert field 5 with the dot removed and the last digit dropped |

```text
BTreqMMEM:1,24200
          1         lock out
            24200   from alert field 5 "24.2000". R9W, during Quiet Ride. Reply BTdnSDEND:1=1,24200
```

- The R4 (UI firmware 143) answers with `RDrptMMEM:<op>=<1|0>,<f>` instead of `BTdnSDEND`. It got `BTreqMMEM:1,24151` three times and answered `RDrespACK` and `RDrptMMEM:1=0,24151` each time, so it refused the lockout. Verified. The R4 had no GPS fix. From my own use of the R4, lockouts don't work without one, so I read that as the reason. The reply doesn't say why. A lockout on the R4 with a fix is still open (question 80).
- Verified on the R4W and R8 too, see Lockouts on the R8 and R4W. Inferred on the R8W.

#### `BTreqSETC` Change a setting (Verified, R8W, R4, R8)

Phone to detector. Replies on an R8W with UI firmware 144: `RDrespACK`, then a Settings 1 notification with the whole new table, then `BTdnSDSTR:1`. On an R4 (UI firmware 143) and an R8 (UI firmware 145) the last reply is `RDrptSETC:1` instead.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `SETC` |
| 9 | 1 | separator | `:` |
| 10 | 1 to 3 | n | setting index, decimal. Equals the Settings 1 byte offset up to 140. See Settings for the indices above 140 |
| | 1 | separator | `=` |
| | 1 to 3 | v | new value, decimal. Same number the Settings 1 byte holds |

```text
BTreqSETC:21=2
          21      index 21, Laser TP Mode
             2    Receive Mode. R8W with jammers
then:
  +0.08 s  RDrespACK
  +0.20 s  Settings 1 notify, byte 21 now 02
  +0.26 s  BTdnSDSTR:1
```

- The official app sent 389 `BTreqSETC` writes in one sweep of the R8W menu. Every one got `RDrespACK`, then `BTdnSDSTR:1` 0.22 to 0.29 s after the write. Verified.
- When the value changed, a Settings 1 notification came between the two, 0.15 to 0.20 s after the write (387 times). Writing the value the byte already held (`BTreqSETC:90=100`, twice) got `RDrespACK` and `BTdnSDSTR:1` with no notification. Verified.
- `RDrptSETC` never came from the R8W. Verified.
- A second R8W session (UI firmware 144) gave the same pattern for 92 of 92 writes: `RDrespACK` (+35 to +101 ms), Settings 1 (+143 to +212 ms), then `BTdnSDSTR:1` (+221 to +342 ms). No `RDrptSETC`, and no Settings 1 notification without a write. Verified. See R8W re-sweep.
- The R4 got 401 `BTreqSETC` writes from the official app in one sweep. Every one got `RDrespACK` (0.02 to 0.11 s), a Settings 1 notification (0.14 to 0.33 s), then `RDrptSETC:1` (0.20 to 0.36 s). No `BTdnSDSTR`. Verified.
- The R8 (UI firmware 145) got 329 `BTreqSETC` writes from the official app in one sweep. Every one got `RDrespACK` (0.02 to 0.09 s), a Settings 1 notification (0.15 to 0.23 s), then `RDrptSETC:1` (0.23 to 0.30 s), in that order. No `BTdnSDSTR`. Verified. The R4 and R8 both read `113` in the last field of the module versions string, the BT/Wi-Fi field on the R8W, and they answer the same way.
- The R8's one write, `BTreqSETC:0=0`, got `RDrespACK` and the Settings 1 notification, then no `RDrptSETC` in the 56 s before the link dropped. A later write, `BTreqSETC:0=1`, got all three replies. Why the first one had no `RDrptSETC` I don't know.

```text
BTreqSETC:68=1
          68      index 68, Speed Unit
             1    km/h. R4
then:
  +0.08 s  RDrespACK
  +0.18 s  Settings 1 notify: byte 68 00 -> 01, and the detector converted three speeds:
             byte 5   32 -> 50   Auto City Mode Speed 50 -> 80
             byte 11  3C -> 64   Red Light Camera Quiet Ride 60 -> 100
             byte 87  28 -> 3C   Quiet Ride 40 -> 60
  +0.22 s  RDrptSETC:1
```
- The official app didn't read Settings 1 after a write. It read Settings 1 and the two firmware strings on connect, and the firmware strings again on its Firmware Updates screen. Verified.
- **Never send these numbers to a Radenso DS1.** See Settings.

#### `BTreqGURL` and `BTreqGWAP` Update URL and Wi-Fi name (Verified, R4W and R8W)

Phone to detector. Listed so a client can recognize them. The update and Wi-Fi flows are out of scope.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `GURL` update URL, `GWAP` saved Wi-Fi network name. `GWURL` is Inferred to be the same as `GURL` |
| 9 | 1 | separator | `:`, no arguments |

```text
BTreqGURL:      R4W. Reply RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin
BTreqGWAP:      R4W. Reply RDrptWIAP with the network name, withheld here
BTreqGWAP:      R4. Reply RDrespNAK
```

- The official app sent both on every connect to the R4 and R8 too. Neither model answered `BTreqGURL:` at all, and both answered `BTreqGWAP:` with `RDrespNAK`. Neither has Wi-Fi. Verified.

#### `BTreqUMRK` User mark (Inferred)

`BTreqUMRK:1` adds a user mark here, `:0` deletes it. Not tried. No captured example yet.

### Detector to phone

#### Alert snapshot (Verified)

Detector to phone, on the Alerts characteristic `6eb675ab`, on every change. Each value is the full set of slots, separated by `&`. An empty slot is `0`. Four slots, or eight on the R9W.

Fields in an active slot, separated by `,`:

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | 1 | active | `1` |
| field 1 | 2 | alert ID | hex. `00` radar, `01` laser with the jammers not jamming, `02` laser with the jammers jamming right now. Verified on the R4, see Laser on the R4. It's not a gun ID |
| field 2 | text | band | `K`, `KA`, `LASER`, and `MRCD` seen. Compare case-insensitively and accept unknown text |
| field 3 | 1 | bars | strength, 1 to 8. Fixed on laser: always `5` on the R4, always `8` on the R8 (105 records) and the R8W (seen once). Don't draw a meter for laser |
| field 4 | text | raw | finer signal, up to 202 seen on a strong K. Units open |
| field 5 | text | frequency | GHz with four decimals. Laser: a gun number from 0 to 19, not a name. See Laser gun numbers |
| field 6 | 1 | direction | `F`, `S`, `R`, or `0` for none |
| field 7 | 1 | mute | `1` not muted. See Mute state |
| field 8 | text | jammer | laser slots with jammers only: `0` armed, `-1` receive only. Can be empty. On the R4, laser records with Laser TP On carry it, and its K and Ka records had eight fields |

```text
1,00,KA,8,160,34.6760,R,1&0&0&0
1                                 active
  00                              radar
     KA                           band
        8                         8 bars
          160                     raw signal
              34.6760             34676 MHz
                      R           rear
                        1         not muted
                          0&0&0   slots 1 to 3 empty. R8W, strong Ka from behind
```

An R9W with one Ka in both slot groups:

```text
1,00,KA,1,22,34.6740,R,1,&1,00,KA,1,22,34.6740,R,1&0&0&1,00,KA,1,49,34.6750,R,1,&0&0&0
slot 0                   slot 1                   2 3 slot 4                   5 6 7
```

More captured slots:

```text
1,00,MRCD,4,43,24.0820,R,1&0&0&0          R8W, MRCD photo radar 24.082 GHz
1,00,K,5,153,24.2000,F,6,&0&0&0&0&0&0&0   R9W, K 24.200, Quiet Ride (6). Empty ninth field
0&0&0&0&1,00,K,2,81,24.1240,R,3,&0&0&0    R9W, returning lockout in slot 4, mute memory (3)
1,01,LASER,5,127,16,F,1,0&0&0&0&0&0&0&0   R9W, laser gun 16 from the front
1,00,KA,5,122,34.6760,0,1&0&0&0           R4W, Ka with no direction
1,02,LASER,5,0,16,0,1,0&0&0&0             R4W, jammers jamming gun 16, armed
1,01,LASER,5,0,1,0,1,-1&0&0&0             R4W, laser gun 1, jammers in receive only
1,02,LASER,5,0,1,0,1,0&0&0&0              R4, gun number 1, armed and jamming
1,01,LASER,5,0,1,0,1,0&0&0&0              R4, armed but not jamming, Pulse mode's off phase
1,01,LASER,5,0,1,0,1,-1&0&0&0             R4, jammers in receive only, not jamming
1,01,LASER,8,0,2,0,1&0&0&0                R8, no jammers, gun number 2, a Stalker
0&0&0&0                                   all clear, four slots
0&0&0&0&0&0&0&0                           all clear, eight slots (R9W)
```

Several signals in different bands, R9W (drive log):

```text
1,00,KA,3,91,34.6750,F,3,&1,00,K,2,91,24.1410,F,1&0&0&1,00,KA,2,57,34.6750,F,1,&1,00,KA,2,57,34.6750,F,1&0&0
slot 0 Ka 34.675 (3)      slot 1 K 24.141 (1)      2 3 slot 4 Ka 34.675           slot 5 Ka 34.675           6 7

1,00,K,2,65,24.1410,R,3,&1,00,K,2,65,24.1410,R,1&0&0&1,00,KA,2,57,34.6750,R,1,&0&0&0
slot 0 K 24.141 (3)       slot 1 K 24.141 (1)      2 3 slot 4 Ka 34.675           5 6 7
```

- **Every slot carries its own band in field 2.** Read the band, frequency, direction, strength, and mute from that slot only. Never copy them from slot 0 or from the strongest alert. Verified: R9W, the packets above.
- **Slot order isn't band priority on the R9W.** In the second packet a K sits in slots 0 and 1 and the Ka in slot 4. Verified: R9W.
- **The R8W puts laser first, then Ka, then K.** When Ka joined a K alert, the Ka took slot 0 and the K moved to slot 1. When laser joined, it took slot 0 and pushed Ka and K down. Verified: R8W, three runs. Still sort by band yourself, so one client handles both models.
- **Each packet is the full list.** Replace your alert list with every packet. A signal missing from the next packet has ended. Verified.
- **R8W, several signals (Verified, snoop):**

```text
1,00,K,8,136,24.1150,R,1&1,00,K,8,136,24.1500,R,1&0&0                      two K signals, one slot each
1,00,KA,8,182,34.6760,S,1&1,00,K,8,182,24.1500,S,1&0&0                     Ka joins a K alert and takes slot 0
1,01,LASER,8,165,1,0,1&1,00,KA,8,165,34.6750,S,1&1,00,K,8,164,24.1500,S,1&0  laser, Ka, K, no jammers
1,02,LASER,8,128,1,0,1,0&1,00,KA,7,128,34.6760,S,1&1,00,K,8,182,24.1520,S,1&0  same with jammers jamming
```

  - Field 4 of a LASER record is `0` when laser is alone, but copies the other records' field 4 when it shares a packet (`165` above). Don't read it as a laser value. Verified: R8W.
  - The laser record looks the same with Laser Gun ID on and off (`1,01,LASER,8,0,1,0,1`, gun 1, both times). Verified once: R8W.

- The R4W sends direction `0` even for radar. R8W laser sends `0`. R9W laser carries a direction. Verified.
- `X` is Verified on an R9W: `1,00,X,1,...,10.5230,F,1,` (Dukes DevTrace). `MRCD` is Verified on an R8W and an R9W. Likely other band strings: `POP`, `MRCT`, `GT3`, `GT4` (Gatso). Inferred, from the DS1.
- `S` (side) is Verified on an R9W during a passing Ka signal, between `F` and `R` (Dukes DevTrace).
- All clear arrives about two seconds after the last alert frame. Inferred.

#### Laser gun numbers (Verified)

Field 5 of a LASER record is a whole number from 0 to 19. It indexes one fixed list of laser guns. The same list applies to every model, the R4, R4W, R8, R8W, and R9W. The detector sends the number, never a name. The names below are the ones the official Uniden app shows for each number. The names are Verified. The numbers `1` (LTI 20/20), `2` (Stalker), and `16` (DragonEye Full-Size) are also Verified from a detector.

| Field 5 | Gun |
|---|---|
| `0` | Generic Laser |
| `1` | LTI 20/20 |
| `2` | Stalker |
| `3` | RIEGL |
| `4` | Laser Ally |
| `5` | Kustom |
| `6` | Atlanta |
| `7` | Laveg |
| `8` | SL700 |
| `9` | SCS-102 |
| `10` | TraffiPat |
| `11` | Truspeed S |
| `12` | Stealth |
| `13` | TruCam |
| `14` | XLR |
| `15` | DragonEye Compact |
| `16` | DragonEye Full-Size |
| `17` | PoliScan |
| `18` | Traffistar s350 |
| `19` | Vitronic Poliscan |

- The R4 sent `1` in every laser record. The R8 sent `1` and `2`. The R4W and R9W sent `16`.
- The app shows nothing for any other value (20 and up, empty, or text). It matches the exact text, so `01` or ` 1` don't match.
- The app only uses the table to label the alert. Any gun name the detector speaks aloud with Laser Gun ID Voice on comes from the detector, not the phone.
- **Client guidance.** Match the number against this table and show the name. For anything not in the table, show the raw number. Don't treat an unknown number as an error.

#### Laser on the R4 (Verified, R4)

Our R4 (UI firmware 143) with Uniden laser jammers, from the official Android app (HCI snoop log) and the iPhone app (every raw detector string). A third-party display's log agrees.

**Field 1 says whether the jammers are jamming at that moment.** `02` means jamming. `01` means the R4 sees laser and the jammers aren't jamming, for any reason. It isn't a gun ID, and `01` doesn't mean receive only. Read field 8 for armed (`0`) or receive only (`-1`). Verified across all three sessions.

| Field 1 | Field 8 | Notifications (snoop, iPhone 1, iPhone 2) | When |
|---|---|---|---|
| `02` | `0` | 250, 24, 65 | jammers armed and jamming |
| `01` | `-1` | 243, 36, 73 | jammers in receive only |
| `01` | `0` | 175, 0, 18 | armed but not jamming: Pulse mode's off phase, or the first second after the jammers were put back |
| `02` | `-1` | 8, 2, 6 | for 0.17 to 0.66 s right after a switch to receive only, before field 1 catches up. 4 times, the only exception |
| `02` or `01` | none | 9 and 26, 0, 0 | Laser TP Off, eight fields. See below |

- Pulse mode, on time 5 s (byte 139 `02`), off time 30 s (byte 140 `00`). Field 1 went `02` to `01` 5.04, 5.06, and 5.07 s after each jam started, in two sessions, with field 8 staying `0` and nothing on Response or Settings 1. A new shot inside the next 30 s started at `01`, four times out of four, and the next `02` came only after the 30 s were up, twice out of twice. So field 1 is how the R4 reports Pulse mode's automatic disarm (question 139). Verified.
- Constant mode: field 1 stayed `02` for a whole 6.6 s shot, longer than the 5 s Pulse on time. Seen once.
- Switch to receive only, from the app (`BTreqMUTE:4`) or the R4's mute button: Settings 1 byte 21 went to `02`, then field 8 went to `-1`, then field 1 went to `01`. With field 1 already `01` it just stayed. Verified.
- Jammers put back (`BTreqMUTE:3`) during a shot: field 8 went to `0` in the next record and field 1 went back to `02` 0.8 to 1.0 s after that. Seen twice.
- With Laser TP Off, one shot came in as `1,02,LASER,5,0,1,0,1` for 3 s and the next, about 17 s after the first started, as `1,01,LASER,5,0,1,0,1`, with no field 8. That matches the Pulse timing above, but whether the jammers really jam with Laser TP Off I don't know yet (question 142). Seen once.
- **Strength is fixed on laser.** Field 3 was `5` and field 4 was `0` in all 942 R4 laser records. The one R8W laser test we have sent `8` (`1,01,LASER,8,0,1,0,1&0&0&0`), seen once, and the R8 sent `8` in all 105 of its laser records (see Laser on the R8). A client shouldn't draw a strength meter for a Uniden laser alert. Show the band, the jammer state, and the mute state instead.
- **Where the gun comes from.** Field 5 was `1` in all 942 records. No string the R4 sent over Bluetooth carried a gun name. If the R4 shows or speaks a name such as LTI 20/20 with Laser Gun ID On, it doesn't send that name to the phone in anything we've captured. Field 5 is the only gun information, and it is a gun number. See Laser gun numbers.

```text
+0.000        alert  1,02,LASER,5,0,1,0,1,0&0&0&0      Pulse mode, armed (field 8 0), jamming (field 1 02)
+5.069        alert  1,01,LASER,5,0,1,0,1,0&0&0&0      5.07 s later: on time over, still armed, not jamming
+8.999        alert  0&0&0&0                            all clear
+45.750       rx     Settings 1, byte 21 -> 00          Constant, no app write
+48.958       alert  1,02,LASER,5,0,1,0,1,0&0&0&0      Constant, jamming
+51.236       rx     RDrptMUTE:4=1                      unprompted, mute pressed on the R4
+51.271       rx     Settings 1, byte 21 -> 02          Receive
+51.359       alert  1,02,LASER,5,0,1,0,1,-1&0&0&0     field 8 first
+52.017       alert  1,01,LASER,5,0,1,0,1,-1&0&0&0     then field 1
```

##### Which jammer head saw the laser (Verified, R4)

Our R4 (UI firmware 143), iPhone app log that records every raw detector string. Laser TP On, Pulse mode, TP1 set to Front Rx (Settings 1 byte 22 `00`) and TP2 set to Rear Rx (byte 23 `02`), TP3 to TP6 Off (`04`). One jammer head was connected at a time, and we fired at one head at a time.

| Head fired at | Record |
|---|---|
| TP1, front | `1,02,LASER,5,0,1,0,1,0&0&0&0` |
| TP2, rear | `1,01,LASER,5,0,1,0,1,0&0&0&0` |
| TP2, rear | `1,02,LASER,5,0,1,0,1,0&0&0&0` |

- **No field says which head saw the laser.** Fields 6 (direction) and 8 (jammer state) were `0` whether the front head or the rear head was hit. Fields 1 and 2 differ only because of Pulse timing (see above): an event that starts inside the 30 s off time of the one before starts at `01`. A client can read the head setup from Settings 1 bytes 22 to 27 but not which head fired. Seen in one test. It matches an earlier test, where a single head set up as rear still gave field 6 `0` and field 8 `0`.
- **Response `15005991`** sent `00 00` about once a second during all of this, and never anything else, including during laser shots and the front, rear, and mode changes. It carries no jammer link or head information that we can see.
- **R-Tach shows a plain laser alert with no direction** with the same setup, per the tester's report of the app screen. Seen once.
- Settings 1 byte 21 went to `02` (Receive) with `RDrptMUTE:4=1` and back to `01` with `RDrptMUTE:3=1` 14 s later, both unprompted. The R4 reported the switch to Receive 5 s after one laser event began, and that event's field 8 was `0`, not `-1`. So we don't know whether the laser arrived before the mode switch took effect or whether receive mode only shows up in field 8 under other conditions (question 145).

#### Laser on the R8 (Verified, R8)

Our R8 (UI firmware 145), Laser TP Off and the laser jammers unplugged, after a power cycle. Two sources: the official Android app with an HCI snoop log (64 laser records) and an iPhone app log that records each raw detector string (41 records). 105 R8 laser records in all.

```text
1,01,LASER,8,0,1,0,1&0&0&0
1                              active
  01                           laser, jammers not jamming. None connected
     LASER                     band
           8                   strength, 8 every time
             0                 raw, 0 every time
               1               gun number 1, an LTI 20/20
                 0             no direction
                   1           not muted
                     0&0&0     slots 1 to 3 empty
```

- Field 1 was `01` in 105 of 105. With no jammers that's what the R4 table predicts. Verified.
- Field 3 was `8` and field 4 `0` in 105 of 105. The R4 sends `5`. Laser strength is a fixed number per model, not a reading. Verified.
- Field 6 was `0` in 105 of 105. The R8 sends `F`, `S`, and `R` for radar but no direction for laser. Verified.
- Eight fields, no field 8, in 105 of 105, the same as the R4 with Laser TP Off. Verified.
- Field 7 was `1` or `2`. It went to `2` on an app mute and on the R8's own mute button. See Mute on the R8.
- **Field 5 is a gun number.** The R8 sends `1` for an LTI 20/20 and `2` for a Stalker. Verified. The full table is in Laser gun numbers.

Mute state, field 7:

| Value | Meaning | Tag |
|---|---|---|
| `1` | Not muted | Verified |
| `2` | Muted by a person (button, app, or display) | Verified |
| `3` | Mute memory (saved lockout) | Verified on R9W, on K and MRCD |
| `4` | Auto mute memory (learned lockout). An R9W with Auto Mute Memory on sent `1`, then `4` about 0.25 s later on a K signal, the same pattern as a returning manual lockout (`3`) | Inferred, the detector's screen wasn't recorded |
| `5` | Likely K Block. On one R9W drive, three K signals at 24.139, 24.158, and 24.177 GHz each went from `1` to `5` about 2 s after they appeared, with no button pressed, while the driver saw K Block on the detector. Seen once before on a returning K signal while the screen said Mute Memory | Inferred |
| `6` | Quiet Ride (low-speed mute) | Verified on R9W. Also seen on an R8W during MRCD |

#### Telemetry (Verified)

Detector to phone, on the Telemetry characteristic `6c290d2e`, about once a second. One early R8 session saw no notifications, so poll the R8 if nothing arrives (question 131). Seven fields separated by `&`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | text | voltage | volts, one decimal |
| field 1 | text | camera warning | `0`, or `SPEEDCAM,<distance>,<limit>`. Distance in feet is Inferred |
| field 2 | text | GPS | `heading,speed,altitude,status`. See below |
| field 3 | text | warning | always `0` so far. `OVERSPEED` or `LOWBATT`, as on the DS1, is Inferred |
| field 4 | text | scan | 0 to 108, rises and falls. A scan count is Inferred |
| field 5 | 1 | open | `C` on the R9W, R8W, and R4W. `N` on the R8 and R4 |
| field 6 | 1 | open | `D` on the R9W, R4W, and R4. `N` on the R8W and R8. `B` also reported. On the R8, `D` only while Dim was Auto, see below |

```text
13.4&0&S,38,104,C&0&0&C&D
13.4                         13.4 V
     0                       no camera warning
       S,38,104,C            heading S, 38 (mph Inferred), altitude 104 (feet Inferred), C = fix
                  0          warning
                    0        scan
                      C&D    fields 5 and 6. R9W, moving
```

Without a fix:

```text
12.0&0&0,0,0,D&0&5&C&N     R8W. D = no fix, so 0,0,0 are placeholders
```

- heading: `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`.
- Without a fix the first three GPS values are `0,0,0` placeholders. Show "no data," not 0 mph.
- `SPEEDCAM`: no captured example yet.
- On the R8, field 6 was `D` in all 13 notifications while Dim was Auto (`BTreqSETC:102=5` to `102=4`, 14 s) and `N` in the other 7,339, including with Dim set to Off, Dark, Dimmer, Dim, and Bright. Seen once. That field 6 follows Dim Auto is a lead for question 67, Inferred.
- On the R8, field 4 read `0` in the first telemetry after 196 of 329 `BTreqSETC` writes, and only once at any other time in 2 hours. Verified. That the scan count restarts when a setting changes is Inferred.
- Speed and altitude can spike right after status goes from `D` to `C`. Skip the first readings. Inferred.
- On the R9W's own screen, altitude follows the speed unit: feet with mph, meters with km/h, per the [R9W manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=46). Documented by the manufacturer. Whether telemetry field 2 switches with it is open, question 68.

#### Settings 1 (Verified)

Detector to phone, a read of `2d86686a`, or a notification after a `BTreqSETC` that changed a value. 240 bytes, one byte per setting except the filter frequencies, which take two. `ff` where the model lacks the setting or hides it right now. The full map is under Settings.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 to 140 | 1 each | settings | one byte per `BTreqSETC` index, same number |
| 141 to 188 | 6 each | K filter records | K Block1 to 3, User K Block1 to 5. Mode, direction, minimum MHz (2 bytes, big-endian), maximum MHz (2 bytes) |
| 189 to 197 | 1 each | settings | `BTreqSETC` index plus 16. Laser jammer buttons, Laser Rx Mode Tone, Auto Mute Alert Level, Alert Temporary Volume |
| 198 to 227 | | | all `ff` on the R8W |
| 228 to 239 | 6 each | Ka filter records | Ka Block1 and 2, same layout |

A notification on an R8W right after `BTreqSETC:174=0` (Power Button Rx Mode Toggle):

```text
000 01 02 04 04 07 32 FF 01 01 00 01 3C 00 00 01 00
       02                                           byte 1: City Mode Auto
                         01 01 00 01 3C             bytes 7 to 11: GPS On, camera alarm On, 1000 ft, red light On, red light Quiet Ride 3C = 60 mph
016 01 01 FF 01 01 01 00 01 00 01 04 04 00 01 01 00
                01 01 00 01 00 01 04 04             bytes 20 to 27: Laser TP On, Pulse, TP1 to TP6
048 01 00 01 00 01 05 00 04 00 00 01 00 00 00 00 00
                   05                               byte 53: background color Red
128 FF FF FF FF FF FF FF FF FF FF 01 01 00 0A 02 5E
                                     01 00          bytes 139, 140: pulse on 4 s, off 30 s
                                           0A 02 5E K Block1 at 141: Level 3.5, Side, min 5E7E ...
144 7E 5E 9B 08 02 5E 65 5E 6D 03 02 5E 3B 5E 3C 07
    7E 5E 9B                                        ... = 24190 MHz, max 5E9B = 24219 MHz
176 62 0B 02 5E A6 5E AB 00 02 5D 5C 5D 5C FF 00 01
                         00 02 5D 5C 5D 5C          User K Block5: Off, Side, 23900 to 23900 MHz
                                              00 01 bytes 190, 191: Power Button Rx Mode Toggle (was 05), Any Button Rx Mode On
192 04 04 07 04 04 01 FF FF FF FF FF FF FF FF FF FF
    04                                              byte 192: Laser Rx Mode Tone 5
                04 01                               bytes 196, 197: Auto Mute Alert Level 4, Alert Temporary Volume On
```

Rows 32, 64 to 112, 160, and 208 to 224 are left out. Full value in `../test-vectors/uniden.yaml`.

- The same R8W read back `01` at byte 53 after Amber was set on the detector, and `00` after Blue,. Verified. `02` is Green (`BTreqSETC:53=2`, byte 53 went `01` to `02`), so the earlier Green read of `01` was likely Amber. Verified.

#### `RDrespACK`, `RDrespNAK` (Verified)

Detector to phone, on Response `5987b4ef`, first after every command.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 6 | prefix | `RDresp` |
| 6 | 3 | result | `ACK` accepted, `NAK` refused |

```text
RDrespACK      R9W, 100 ms after BTreqMMEM:1,24200
RDrespNAK      R8W, followed by BTdnGDEND:0=0
```

#### `BTdnGDEND` Mute command done (Verified)

Detector to phone, on Response, after `RDrespACK`. Also sent unprompted when jammer mode changes on the detector's buttons. The R4 sends `RDrptMUTE` instead (see below).

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 9 | prefix | `BTdnGDEND` |
| 9 | 1 | separator | `:` |
| 10 | 1 | arg | the `BTreqMUTE` argument it answers |
| 11 | 1 | separator | `=` |
| 12 | 1 | result | `1` done, `0` refused |

```text
BTdnGDEND:1=0
          1     mute
            0   refused. R9W, the alert was held by Quiet Ride (mute 6)
```

#### `BTdnSDEND` Lockout done (Verified, R9W)

Detector to phone, on Response, after `RDrespACK`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 9 | prefix | `BTdnSDEND` |
| 9 | 1 | separator | `:` |
| 10 | 1 | op | `1` lock out, `0` unlock |
| 11 | 1 | separator | `=` |
| 12 | 1 | result | `1` done, `0` refused |
| 13 | 1 | separator | `,` |
| 14 | 5 | f | the frequency you sent |

```text
BTdnSDEND:1=1,24200
          1           lock out
            1         done
              24200   R9W, 1 s after the request
```

- Some R8W firmware reportedly answers with `RDrptMMEM:1=0,<f>` and mutes with `RDrptMUTE` instead. Inferred. The R4 does, see below. Accept both.

#### Lockouts on the R8 and R4W (Verified, outdoors)

Official-style `BTreqMMEM` from a phone, with and without a GPS fix, plus lockouts made with the detector's own mute button.

- **R8 (UI firmware 145), `BTreqMMEM:1,24201`:** refused four times in a row before the detector had a GPS fix (`RDrptMMEM:1=0,24201`, each with `RDrespACK`). After the fix it was accepted (`RDrptMMEM:1=1,24201`), and so were an unlock (`BTreqMMEM:0,24201`, `RDrptMMEM:0=1,24201`) and a second lock and unlock pair. A refused lockout is a missing GPS fix here, not an error. Verified, 1 session.
- **R4W, `BTreqMMEM:1,24201`:** answered `RDrespACK` then `BTdnSDEND:1=1,24201` (like the R9W, not like the R4 and R8). Unlock `BTreqMMEM:0,24201` answered `BTdnSDEND:0=1,24201`. Two lock and unlock pairs, 4 of 4 accepted. Verified.
- **Alert field 7 (mute) follows it.** On the R4W, the K alert read `1` before the lock out, `3` (mute memory) while locked, and `1` or `6` after the unlock. `6` is Quiet Ride, which was on for the second test. A copy of the signal 1 kHz away (24.202) carried the same value. Verified.
- **Lockouts with the detector's own mute button (R4W, Quiet Ride on):** no `BTreq` was sent, and field 7 changed `6` to `3` to `6`, so the lock and the unlock show up only in the alert records. Verified, 3 of 3.
- **`BTreqSETC:87=0` and `87=40`** were written by the R4W's own app between lockout rounds. Both got `RDrespACK` and `BTdnSDSTR:1`. I don't know what setting 87 is.
- **Not yet captured:** the R8's own-button lockout and unlock. The log ended before it. Open question 149.

#### `RDrptMUTE` and `RDrptMMEM` Mute and lockout done (Verified, R4, and `RDrptMUTE` on the R8)

Detector to phone, on Response. The R4 on UI firmware 143 sends these, and the R8 on UI firmware 145 sends `RDrptMUTE`, where the R4W, R8W, and R9W send `BTdnGDEND`, and where the R9W sends `BTdnSDEND`. Both carry a `=<result>` after the argument, like the `BTdn` replies.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 9 | prefix | `RDrptMUTE` or `RDrptMMEM` |
| 9 | 1 | separator | `:` |
| 10 | 1 | arg | the `BTreqMUTE` argument, or the `BTreqMMEM` op |
| 11 | 1 | separator | `=` |
| 12 | 1 | result | `1` done, `0` refused |
| 13 | 1 | separator | `,`, `RDrptMMEM` only |
| 14 | 5 | f | `RDrptMMEM` only, the frequency you sent |

```text
RDrptMUTE:1=1
          1     mute
            1   done. R4, after RDrespACK, 0.06 s after BTreqMUTE:1
RDrptMUTE:0=1   unmute done. R4, and the R8 0.05 s after BTreqMUTE:0
RDrptMMEM:1=0,24151
          1             lock out
            0           refused. R4 with no GPS fix
              24151     the frequency sent
RDrptMUTE:4=1   unprompted. R4, its mute button pressed during a laser alert with the jammers armed
RDrptMUTE:3=1   unprompted. R4, jammer mode put back on the R4 itself
```

- `RDrptMUTE:1=1` and `:0=1` came after every app mute and unmute, 11 of 11 across an Android and an iPhone session: two on Ka, six on K, and three on laser. Verified on the R4. Timing is under `BTreqMUTE`.
- `RDrptMMEM:1=0,24151` came after each of three `BTreqMMEM:1,24151`. Verified on the R4.
- The R4 sent no `RDrptMUTE` after an app `BTreqMUTE:4` or `:3`, only `RDrespACK` and a Settings 1 notification. Verified, 6 of 6.
- The R4 sends `RDrptMUTE:4=1` unprompted when its own mute button puts armed jammers into receive only during a laser alert, followed 21 to 35 ms later by a Settings 1 notification with byte 21 `02`. Verified, 2 of 2, once with the Android app and once with an iPhone app. A third press, on a connection that hadn't subscribed to Response, showed the same Settings 1 change and alert records with no reply to see.
- The R4 sends `RDrptMUTE:3=1` unprompted when the jammers are put back on the R4 itself. Verified, 3 of 3 in two sessions. A Settings 1 notification with a new byte 21 came about 2 s later once, about 10 s later once, and not at all once, so read Settings 1 again if you need the mode.
- Only a client subscribed to Response sees any of these. See GATT.
- The R8 sent `RDrptMUTE:1=1` and `:0=1` after every app mute and unmute, 11 of 11 in an Android snoop log and an iPhone app log: six on K, two on Ka, and three on laser. Never `BTdnGDEND`. Verified on the R8. Its own mute button sent nothing on Response, 6 of 6. See Mute on the R8.
- `RDrptMMEM` and `BTreqMUTE:4` and `:3` haven't been tried on the R8 (question 80).

#### `RDrptDURL` Firmware update URL (Verified)

Detector to phone, after `BTreqGURL:`.

```text
RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin
          the model's public update URL. R4W
```

#### `RDrptWIAP` Wi-Fi network name (Verified)

Detector to phone, after `BTreqGWAP:`. `RDrptWIAP:<name>`. Example withheld: the name is user data.

#### `RDrptSETC` Setting changed (Verified, R4 and R8)

Detector to phone, on Response, last of the three replies to `BTreqSETC` on the R4 and R8. The R8W sends `BTdnSDSTR:1` in this place. Accept both, and don't wait for either.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 9 | prefix | `RDrptSETC` |
| 9 | 1 | separator | `:` |
| 10 | 1 | result | `1`. No other value seen |

```text
RDrptSETC:1
          1     done. R4, 0.22 s after BTreqSETC:1=0 (City Mode Highway), after RDrespACK and the Settings 1 notification
```

- It followed all 401 `BTreqSETC` writes on the R4 (UI firmware 143). Verified.
- It followed all 329 `BTreqSETC` writes on the R8 (UI firmware 145). Verified. The R8's one earlier write got none.
- An R8W on UI firmware 144 never sent it in 389 writes. Verified.

#### `BTdnSDSTR` Setting change done (Verified, R8W and R9W)

Detector to phone, on Response, last of the three replies to `BTreqSETC`. Never send any `BTdn...` string.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 9 | prefix | `BTdnSDSTR` |
| 9 | 1 | separator | `:` |
| 10 | 1 | result | `1`. No other value seen |

```text
BTdnSDSTR:1
          1     done. R8W, 0.26 s after BTreqSETC:21=2, after RDrespACK and the Settings 1 notification
```

- It followed all 389 `BTreqSETC` writes on the R8W, including two that changed nothing. Verified.
- It also came after a speed unit change from a display on an R9W. Verified.
- That it means the setting was stored is Inferred from the name and timing. Whether `0` means a refused write I don't know yet (question 107).

#### Firmware and module versions (Verified, R8W)

Detector to phone, a read of the Device Information string that starts with the model. Slash-separated. The official app's Firmware Updates screen showed the same numbers at the same minute, one module per field.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | text | model | `R8W` |
| field 1 | text | UI | `144` |
| field 2 | text | DSP | `113` |
| field 3 | text | GPS | `127` |
| field 4 | text | Sound DB | `107` |
| field 5 | text | GPS DB | date, `20261110` |
| field 6 | text | Keypad | `116` |
| field 7 | text | Laser I/F | `124`. The laser jammer interface version |
| field 8 | text | BT/Wi-Fi | `126` |
| fields 9 to 11 | text | open | `999` |

```text
R8W/144/113/127/107/20261110/116/124/126/999/999/999
R8W                                                    model
    144                                                UI
        113                                            DSP
            127                                        GPS
                107                                    Sound DB
                    20261110                           GPS DB
                             116                       Keypad
                                 124                   Laser I/F, the jammer interface. R8W with laser jammers
                                     126               BT/Wi-Fi
                                         999/999/999   open
```

- The order is Verified by value, because all eight numbers on the screen differ.
- The app's "Latest Ver" column doesn't come over Bluetooth. Where it comes from I don't know yet.
- The other Device Information string read `REV/0/0/999/999/0/0/0/0/0/999/999/0/999/999/999`, and the same screen said "H/W Rev: 0. 0. 0". Which fields make that I don't know yet (question 106).
- No jammer model name or jammer serial was sent. The Laser I/F number is the only jammer version. Verified. Whether it changes to `999` or `0` with no jammers connected I don't know yet (question 108).

The R4 and R8 send the same string from `0x2A28`, with nine fields and no trailing `999` fields. Verified:

```text
R4/143/128/123/108/20261110/999/124/113
R4                                          model
   143                                      UI
                                  124       field 7, Laser I/F on the R8W
                              999           field 6, Keypad on the R8W
R8/145/113/126/107/20261110/116/124/113     R8, same handle
R8/145/113/126/107/20261110/999/000/113     same R8
R8/145/113/126/107/20261110/999/999/113     same R8, after a power cycle with the jammers unplugged
R8/145/113/126/107/20261110/999/124/113     same R8, jammers reseated, Laser TP On
```

- Field names on the R4 and R8 are Inferred from the R8W order. No Firmware Updates screen was checked for them.
- Both read `124` in field 7 with no jammers known to be fitted, and the R4 reads `999` in field 6. What field 7 means on a model with no jammers I don't know yet (question 108).
- Our R8 read `116/124` in fields 6 and 7 in one session and `999/000` in a later one, twice each. Its Settings 1 table was the same in both except byte 0, so it's the same unit. Verified. Why the two fields changed I don't know yet (question 140).
- After a power cycle with the laser jammers unplugged, field 7 read `999`, three reads on the Android connection and one on the iPhone connection. So `999` may mean no jammer interface. Seen once (questions 108 and 140).
- With the jammers reseated, field 7 read `124` again, twice on the Android connection, and the official app showed the Laser rows. See Laser jammer settings on the R8. Seen once.

## R9W front and rear duplicates

Why it happens: per my hands-on use of the R9W, it treats its front and rear antennas as separate detectors. A close signal is picked up by both antennas, so it shows up as more than one alert record. At a distance only the antenna aimed at the source may pick it up, so it shows up once. Verified.

The R9W has eight slots in two groups of four. One group per antenna (front and rear) is Inferred. Which group is which is still open (question 81).

What the captures show, and how it fits:

- The same signal often appears in both groups, sometimes twice in one group, up to about 1 MHz apart. One Ka signal filled slots 0, 1, 4, and 5 at once, all at the same frequency. Verified on an R9W. These copies are the separate front and rear records described above. Why one source can fill as many as four slots, and how the copies spread across them, is still open.
- The copies can carry different mute values at the same moment, for example `6` (Quiet Ride) in slot 0 and `1` in slot 1 for one MRCD signal, or `5` in slot 0 and `1` in slots 1 and 4 for one K signal. A client that alerts on any unmuted copy will sound an alert the detector itself has muted. Verified on an R9W.
- Copies of one signal can carry different mute states at the same moment (`1` and `5`). That fits each antenna keeping its own record, with its own mute value. Inferred.
- Duplication isn't constant. A weak Ka appeared once as a single slot. That matches a distant source reaching only the antenna aimed at it. Inferred.
- The R8W doesn't do this. Inferred.

Our recommended merge rule (a recommendation, not a protocol fact):

- Merge copies in different groups within 1 MHz in the same packet, or the exact same frequency inside one group. Use the same gun number for laser. Keep the strongest.
- Don't merge wider. Real separate K sources close in frequency, such as door openers side by side, must stay separate.
- Show the merged alert as muted only if every copy is muted.

## Mute and lockout

- Pressing mute on the detector sends no command reply. Field 7 changes in the alert packets. Verified, on the R4 too (K, mute and unmute on its front panel while the gun kept firing), and on the R8.
- The exception is a laser alert with the jammers armed. On the R4, pressing its mute button then switched the jammers to receive only, and the R4 sent `RDrptMUTE:4=1` unprompted, then a Settings 1 notification with byte 21 going to `02` Receive. Verified, 2 of 2. See Jammer receive mode on the R4.
- Unmuting doesn't end an alert. On the R4 a K alert went from `2` back to `1` after `BTreqMUTE:0` and stayed up until the gun stopped. Seen once.
- A mute can carry over to the next alert on the same frequency. On the R4 a Ka at 34.6760 cleared after an app mute, and the next Ka at 34.6760, about 10 s later, came in at `1` and went to `2` within 0.2 s with no command. Seen once.
- The R8 keeps a laser mute across an all clear. See Mute on the R8. A client must take the mute state from field 7 of every record. Don't clear a mute flag of its own on `0&0&0&0`, and don't assume the next alert starts unmuted.
- Muting an already-muted alert gets `RDrespNAK`. Verified.
- Muting a Quiet Ride alert (state 6) is refused with `BTdnGDEND:1=0`. Verified on R9W.
- Quiet Ride can unmute a hand-muted alert when speed rises. Verified on R9W.
- A returning locked-out signal reports `1`, then `3` about 0.3 seconds later. Verified on R9W.
- Lockout frequency `<f>`: take field 5, remove the dot, drop the last digit. `24.1500` becomes `24150`. Verified on R9W.
- Lockouts live in the detector. The detector and every client agree after a lockout with nothing stored on the phone. Verified.
- K lockout is Verified. MRCD lockout is Verified on an R9W: a rear MRCD alert at 24.0790 went from Quiet Ride (`6`) to mute memory (`3`) when locked out by hand, `0&0&0&0&1,00,MRCD,4,28,24.0790,R,3,&0&0&0` (Dukes DevTrace). X always lockable, Ka and MRCD lockable only with Mute Memory set to X, K, and Ka and GPS on, and no lockout for laser and Gatso are Inferred from the manual and menu.
- The R4 on UI firmware 143 answers mutes with `RDrptMUTE:<arg>=<r>` and lockouts with `RDrptMMEM:<op>=<r>,<f>` instead of `BTdnGDEND` and `BTdnSDEND`. Verified. The R8 on UI firmware 145 answers mutes with `RDrptMUTE` and lockouts with `RDrptMMEM` too. Verified. The R4W answers lockouts with `BTdnSDEND`. Verified. Some R8W firmware reportedly does the same. Inferred. Accept both.
- The R4 refused a lockout with no GPS fix: `RDrptMMEM:1=0,24151`, three times out of three. Verified. That the missing fix is the reason is my reading from using the R4.

### Mute on the R8 (Verified, R8)

Our R8 (UI firmware 145), no jammers, from the official Android app's snoop log, seconds from the first line:

```text
+0.000        alert  1,01,LASER,8,0,1,0,1&0&0&0      laser, gun 1, not muted
+1.167        tx     BTreqMUTE:1
+1.197        rx     RDrespACK                       +30 ms
+1.220        rx     RDrptMUTE:1=1                   +53 ms
                     (no alert notifications for 2.04 s)
+3.258        alert  0&0&0&0                         all clear
+3.260        alert  1,01,LASER,8,0,1,0,2&0&0&0      2 ms later, same gun, still muted
+4.545        tx     BTreqMUTE:0
+4.577        rx     RDrespACK                       +32 ms
+4.597        rx     RDrptMUTE:0=1                   +52 ms
+6.661        alert  1,01,LASER,8,0,1,0,1&0&0&0      not muted
+19.229       alert  1,01,LASER,8,0,1,0,1&0&0&0      after a 2.39 s pause
+19.340       alert  1,01,LASER,8,0,1,0,2&0&0&0      muted on the R8's button. Nothing on Response
+22.325       alert  1,01,LASER,8,0,1,0,2&0&0&0      after a 2.42 s pause
+22.439       alert  1,01,LASER,8,0,1,0,1&0&0&0      unmuted on the R8's button. Nothing on Response
```

- App mute and unmute: `RDrespACK`, then `RDrptMUTE:1=1` or `:0=1`, 11 of 11 across the snoop log and an iPhone app log, on K, Ka, and laser. Field 7 went to `2` and back to `1`. Verified. Timing is under `BTreqMUTE`.
- **A laser mute survives an all clear.** After both laser app mutes, the first alert notification after the 2 s pause was `0&0&0&0`, and the next, 2 ms later in the snoop log and 57 ms later in the iPhone log, was the same gun with field 7 `2`. Seen twice, 2 of 2 laser app mutes. Both gaps are far shorter than the 0.11 to 0.16 s between laser records, so it looks like the same shot coming back after the pause, not a new one. None of the 8 K and Ka app mutes and unmutes, and not the one laser unmute, sent an all clear after the pause.
- The R4 showed a different carry-over: a Ka at the same frequency, about 10 s after an app mute had cleared, came in at `1` and went to `2` within 0.2 s. Seen once. Either way, read field 7.
- **Front-panel mute sends nothing on Response.** The R8's own button muted and unmuted K, Ka, and laser, 6 of 6 presses, with no `RDrptMUTE` or anything else on Response. Field 7 changed in the alert records. Verified. The R4 behaves the same on K. The R4's unprompted `RDrptMUTE:4=1` comes only when its button disarms armed jammers, which this R8 didn't have, so laser isn't a like-for-like comparison yet.
- Each of those 6 presses came with a 2.39 to 2.68 s pause in alert notifications, and field 7 changed in the second record after the pause, 6 of 6. No press times were noted, so that the press starts the pause is Inferred.

## Settings

- Settings 1 is a 240-byte table. `ff` means the model lacks that setting, or the detector hides it right now (see Laser jammer settings). Verified.
- `BTreqSETC:<n>=<v>` writes one setting. The detector answers `RDrespACK`, notifies the new Settings 1 table if the value changed, then sends `BTdnSDSTR:1` (R8W) or `RDrptSETC:1` (R4 and R8). Verified on the R8W, R4, and R8.
- The R4 and R8 use the same indices, bytes, and value codes as the R8W wherever we have both. Verified by writes on both. See Settings on the R4 and R8, and Settings on the R8.
- The detector doesn't notify menu changes made on its buttons. Re-read Settings 1. Verified. One exception seen on the R4: Laser TP Mode changed on its own menu or buttons sent a Settings 1 notification three times, and once it didn't. See Jammer receive mode on the R4.
- The R8 did notify menu changes made on its own buttons, 4 of 4 with no app write: Volume (byte 101) `01` to `00` and back to `01` 0.68 s later, and Laser TP On and Off (see Laser TP on the R8 with no jammers). Seen in one session. Re-read Settings 1 anyway if you need a value.
- The official app reads Settings 1 once on connect and keeps its own copy after that. Verified.

**Never send these numbers to a Radenso DS1.** On a DS1, index 53 deletes all user marks and index 1 is voice. See `../radenso-ds1/PROTOCOL.md`.

### How the index maps to Settings 1 (Verified, R8W and R4)

How this was mapped: the official app walked our R8W (UI firmware 144, laser jammers connected) through every menu item it could change, one value at a time, and put each back. An Android HCI snoop log caught every `BTreqSETC` write. Each write was matched to a timed note of the menu change, and to the one byte that changed in the Settings 1 notification that followed. Every value below was written and seen in Settings 1 unless the row says otherwise.

- Index 0 to 140: the index is the Settings 1 byte offset. Verified for every index in the table.
- Index 141 to 172: eight K filter blocks, four indices each (mode, direction, minimum, maximum). In Settings 1 each block takes six bytes, because the two frequencies are 16-bit. So block `k` (0 for K Block1, 7 for User K Block5) has mode at index `141 + 4k` and byte `141 + 6k`. Verified for the mode and direction of User K Block1 to 5 on the R8W, for the mode of K Block1 to 3 (indices 141, 145, 149, bytes 141, 147, 153) and User K Block1 to 5 on the R4, and for the direction of K Block1 to 3 (indices 142, 146, 150, bytes 142, 148, 154) on the R8. On the R8W, K Block1 and 3 mode and K Block1 to 3 direction were written in the re-sweep. K Block2 mode (index 145) wasn't. The frequency indices are Inferred, and their value format I don't know yet (question 105).
- Index 173 to 181: byte = index + 16. Verified for 174, 175, 176, 180, and 181, and for 177, 178, and 179 on the R8 and the R8W.
- Index 208 to 215: Ka Block1 and 2, four indices each, bytes 228 and 234. Verified for mode and direction.
- Index 182 to 207 and bytes 198 to 227: nothing seen. I don't know yet what they hold.

### Settings map (R8W)

Names are the official app's menu labels. Values are the numbers sent and stored. Verified unless marked.

| Index | Byte | Setting | Values |
|---|---|---|---|
| 0 | 0 | I don't know yet. Written `0` then `1` twice with no menu change noted. Reads `01`. Also seen on the R4 and R8, see Settings on the R4 and R8 and Settings on the R8. Lead from the R8W re-sweep below (question 133) | |
| 1 | 1 | City Mode (sensitivity) | `0` Highway, `1` City, `2` Auto, `3` Advanced. Verified in the session, and every value written again in the re-sweep. Reads `02` with Auto on screen. City also lowers six K filter modes, see R8W re-sweep |
| 5 | 5 | Auto City Mode Speed | the number in the current speed unit. 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60 mph written |
| 7 | 7 | GPS | `0` Off, `1` On. Off also moved Left Display (byte 66) from Speed + Compass to Voltage, and On moved it back |
| 8 | 8 | Speed Camera Alarm | `0` Off, `1` On |
| 9 | 9 | Speed Camera Alarm Range | `0` 1000 ft/300 m, `1` 2000 ft/600 m, `2` 2500 ft/760 m, `3` 3000 ft/900 m, `4` Auto |
| 10 | 10 | Red Light Camera | `0` Off, `1` On |
| 11 | 11 | Red Light Camera Quiet Ride | mph as a number. `0` Off. 50, 55, 60, 65, 70, 75, 80, 85 seen |
| 12 | 12 | POI Passchime | `0` Off, `1` On |
| 13 | 13 | Voice | `0` Off, `1` On |
| 14 | 14 | Ka Frequency Voice | `0` Off, `1` On |
| 15, 16, 17 | 15, 16, 17 | X Band, K Band, Ka Band | `0` Off, `1` On |
| 20 to 27 | 20 to 27 | Laser TP, Laser TP Mode, Laser TP1 to TP6 Setting | See Laser jammer settings |
| 28, 29, 30, 31 | 28 to 31 | K POP, MRCD, Gatso, Ka POP | `0` Off, `1` On |
| 32, 33, 34 | 32, 33, 34 | K Band Filter, Ka Band Filter, TSF | `0` Off, `1` On |
| 37 | 37 | K Scan Range | `0` Wide, `1` Narrow, `2` Extended |
| 38 | 38 | Ka Scan Range | `0` Wide, `1` Narrow, `2` Segmentation |
| 39 to 47 | 39 to 47 | Ka Seg1 to Ka Seg9 | `0` Off, `1` On. Seg1 33.399 to 33.705 GHz at 39, up to Seg9 35.613 to 35.701 GHz at 47 |
| 48 | 48 | Priority | `0` Signal Priority, `1` Ka/MRCD Priority, `2` MRCD/Ka Priority |
| 49 | 49 | Mute Memory Option | `0` X & K, `1` X & K & Ka |
| 51 | 51 | Auto Mute Memory Option | `0` X & K, `1` X & K & Ka |
| 52 | 52 | All Threat Display | `0` Off, `1` On |
| 53 | 53 | Background Color | `0` Blue, `1` Amber, `2` Green, `3` Pink, `4` Gray, `5` Red, `6` White, `7` Violet |
| 54 to 58 | 54 to 58 | X, K, MRCD, Gatso, Ka Arrow Color | `0` Red, `1` Blue, `2` Green, `3` Orange, `4` Yellow, `5` White, `6` Violet |
| 59 to 63 | 59 to 63 | X, K, MRCD, Gatso, Ka Band Color | `0` Signal, `1` Red, `2` Blue, `3` Green, `4` Orange, `5` Yellow, `6` White, `7` Violet, `8` Arrow |
| 64 | 64 | Display Mode | `0` Scan Display, `1` Mode Display, `2` Time Display |
| 65 | 65 | Scan Icon | `0` Off, `1` On |
| 66 | 66 | Left Display | `0` Speed, `1` Speed + Compass, `2` Compass, `3` Voltage, `4` Altitude |
| 67 | 67 | Alert Display Mode | `0` Alert Display #1, `1` #2, `2` #3 |
| 68 | 68 | Speed Unit | `0` mph, `1` km/h. The detector converts the stored speeds, see R8W re-sweep |
| 69 | 69 | X Band Tone | tone number minus 1. Tone 1 and 2 seen |
| 70 | 70 | K Band Tone | tone number minus 1. Tone 2 and 3 seen |
| 71 | 71 | K Bogey Tone | `0` to `4` Tone 1 to 5, `5` Off |
| 72 | 72 | MRCD Band Tone | `0` to `11` Tone 1 to 12 |
| 73 | 73 | Gatso Band Tone | `0` to `11` Tone 1 to 12 |
| 74 | 74 | Ka Band Tone | `0` to `11` Tone 1 to 12 |
| 75 | 75 | Ka Bogey Tone | `0` to `4` Tone 1 to 5, `5` Off |
| 76 | 76 | Laser Tone | `0` to `11` Tone 1 to 12 |
| 78 | 78 | Auto Mute Volume | level, `0` to `7` |
| 79 | 79 | Rear K Mute Mode | `0` Mute Off, `1` Mute On |
| 80 | 80 | Dark Mode | `0` Dimmer, `1` Dim, `2` Bright |
| 87 | 87 | Quiet Ride | mph as a number. 35 and 40 seen |
| 88 | 88 | Quiet Ride MRCD | `0` Off, `1` On |
| 89 | 89 | Quiet Ride Beep Volume | level, `0` to `8` |
| 90 | 90 | Limit Speed | `100` written twice at 100 mph, no change. Index Verified. mph as a number is Inferred, one value only |
| 101 | 101 | Volume | level, `0` to `8` |
| 102 | 102 | Dim | `0` Off, `1` Dark, `2` Dimmer, `3` Dim, `4` Bright, `5` Auto |
| 139, 140 | 139, 140 | Laser Pulse Mode On and Off Time Set | See Laser jammer settings |
| 141, 142 | 141, 142 | K Block1 Filter Operate Mode, Direction | mode and direction codes below. Mode Level 3.5 and 4.0 written. Every direction written |
| 145, 146 | 147, 148 | K Block2 Filter Operate Mode, Direction | Every direction written. Mode not written on the R8W (question 105) |
| 149, 150 | 153, 154 | K Block3 Filter Operate Mode, Direction | Mode Mute and Level 0.5 written. Every direction written |
| 153, 154 | 159, 160 | User K Block1 Filter Operate Mode, Direction | mode and direction codes below |
| 157, 158 | 165, 166 | User K Block2 Filter Operate Mode, Direction | same |
| 161, 162 | 171, 172 | User K Block3 Filter Operate Mode, Direction | same |
| 165, 166 | 177, 178 | User K Block4 Filter Operate Mode, Direction | same |
| 169, 170 | 183, 184 | User K Block5 Filter Operate Mode, Direction | same |
| 174, 175 | 190, 191 | Power Button Rx Mode, Any Button Rx Mode | See Laser jammer settings |
| 176 | 192 | Laser Rx Mode Tone | `0` to `11` Tone 1 to 12 |
| 177 | 193 | Rear K Band Balance | `0` 30%, `1` 40%, `2` 50%, `3` 60%, `4` 70%, `5` 80%, `6` 90%, `7` 100%. Every value written |
| 178 | 194 | Rear Ka Band Balance | same codes, every value written |
| 179 | 195 | Rear X Band Balance | same codes, every value written |
| 180 | 196 | Auto Mute Alert Level | `0` Off, `1` to `8` Level 1 to 8 |
| 181 | 197 | Alert Temporary Volume | `0` Off, `1` On |
| 208, 209 | 228, 229 | Ka Block1 Filter Operate Mode, Direction | mode and direction codes below |
| 212, 213 | 234, 235 | Ka Block2 Filter Operate Mode, Direction | same |

Filter records in Settings 1 (bytes 141 to 188 and 228 to 239), six bytes each:

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | operate mode | K blocks: `0` Off, `1` Weak, `2` Max, `3` Mute, then Level 0.5 to 8.0 as `3 + 2 × level` (Level 2.0 is `7`, Level 4.5 is `12`). Ka blocks: `0` Off, `1` Weak, `2` Mute, then Level 0.5 to 3.5 as `2 + 2 × level`. Verified on the R4 for every K code from `0` to `13` (Level 5.0) and every Ka code from `0` to `9` (Level 3.5), and on the R8W for Off, Weak, Mute, and Levels 0.5, 2.0, 2.5, 3.5, 4.0, 4.5 on K |
| 1 | 1 | direction | `0` Front, `1` Rear, `2` Side |
| 2 | 2 | minimum | MHz, big-endian. `5E 7E` is 24190, K Block1 Minimum Frequency 24.190 GHz on screen |
| 4 | 2 | maximum | MHz, big-endian |

- All ten records in the capture match the minimum and maximum frequencies the official app showed. Verified.
- The R8W's Ka blocks' menu lists Off, Weak, Mute, -P, then levels. Only `0` Off and `1` Weak were written there. The R4's Ka menu had no -P item, and its codes are in the table. The R8W's -P code I don't know yet (question 105).
- On the R4 the K and Ka filter direction bytes read `ff`. The R4 app shows no direction rows. Verified.

Still not written to the R8W with a snoop log running (question 105): K Block2 Filter Operate Mode, Auto Mute Memory, Limit Speed (only `100` over `100`), Backlight, GMT, DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test, Laser Gun ID, Laser Gun ID Voice, every filter frequency, and Memory Quota. The R4 and R8 give the index for most of them (next sections). On the R8W those indices stay Inferred until written there.

### R8W re-sweep (Verified, R8W)

How this was mapped: the official app walked our R8W (UI firmware 144) through the rows the first sweep missed, one value at a time, and put each back. Same method as the first sweep. Every write got `RDrespACK`, a Settings 1 notification, then `BTdnSDSTR:1`. The four writes with no note were index 0 (see below). Each write changed the expected byte and, except for City Mode and Speed Unit, nothing else.

| Setting | Command | Index | Byte | Values written |
|---|---|---|---|---|
| City Mode | `BTreqSETC:1=0` | 1 | 1 | `0` Highway, `1` City, `3` Advanced, `2` Auto |
| Auto City Mode Speed | `BTreqSETC:5=10` | 5 | 5 | mph as a number: 10, 15, 20, 25, 30, 35, 40, 45, 55, 60, then 50 |
| Speed Unit | `BTreqSETC:68=1` | 68 | 68 | `1` km/h, `0` mph |
| X Band, K Band, Ka Band | `BTreqSETC:15=1` | 15, 16, 17 | 15, 16, 17 | `0` Off, `1` On, each written from both app tabs |
| K POP, MRCD, Gatso, Ka POP | `BTreqSETC:28=1` | 28, 29, 30, 31 | 28 to 31 | `0` Off, `1` On |
| K Band Filter, Ka Band Filter, TSF | `BTreqSETC:32=0` | 32, 33, 34 | 32, 33, 34 | `0` Off, `1` On |
| Ka Frequency Voice | `BTreqSETC:14=0` | 14 | 14 | `0` Off, `1` On, from both app tabs |
| Rear K Band Balance | `BTreqSETC:177=0` | 177 | 193 | `0` 30% to `7` 100%, every value |
| Rear Ka Band Balance | `BTreqSETC:178=0` | 178 | 194 | `0` 30% to `7` 100%, every value |
| Rear X Band Balance | `BTreqSETC:179=0` | 179 | 195 | `0` 30% to `7` 100%, every value |
| K Block1 Filter Operate Mode | `BTreqSETC:141=11` | 141 | 141 | `10` Level 3.5, `11` Level 4.0 |
| K Block1 Filter Direction | `BTreqSETC:142=0` | 142 | 142 | `0` Front, `1` Rear, `2` Side |
| K Block2 Filter Direction | `BTreqSETC:146=0` | 146 | 148 | `0` Front, `1` Rear, `2` Side |
| K Block3 Filter Operate Mode | `BTreqSETC:149=4` | 149 | 153 | `3` Mute, `4` Level 0.5 |
| K Block3 Filter Direction | `BTreqSETC:150=0` | 150 | 154 | `0` Front, `1` Rear, `2` Side |

- Every index, byte, and code matches the R4 and the R8. No differences.
- The Rear Band Balance order is K, Ka, X on the R8W too.

```text
BTreqSETC:178=0
          178     Rear Ka Band Balance, Settings 1 byte 194
              0   30%. R8W
then:
  +0.06 s  RDrespACK
  +0.16 s  Settings 1 notify, byte 194 07 -> 00
  +0.29 s  BTdnSDSTR:1
```

Side effects the detector made on its own, seen in the same notification as the write. Verified:

- **City Mode City** (`BTreqSETC:1=1`) lowered six K filter modes: K Block1 Level 3.5 to 0.5 (byte 141 `0A` to `04`), K Block2 Level 2.5 to 0.5 (147), User K Block1 to 3 Level 2.0 to 0.5 (159, 165, 171), and User K Block4 Level 4.0 to 1.0 (177, `0B` to `05`). K Block3 (Mute) and User K Block5 (Off) didn't move. **Advanced** (`1=3`), the next write, put all six back. Highway and Auto changed nothing else. Same as the R8.
- **Speed Unit km/h** (`68=1`) rewrote four bytes: byte 5 Auto City Mode Speed 50 to 80, byte 11 Red Light Camera Quiet Ride 60 to 100, byte 87 Quiet Ride 35 to 60, and byte 90 Limit Speed 100 to 160. **mph** (`68=0`) put back 50, 60, 35, and 100. Byte 90 hadn't been seen converting before. The R4 and R8 notes list only bytes 5, 11, and 87, and I didn't check whether Limit Speed was Off (`0`) during those switches. Quiet Ride started at 35 here, so the 40 to 35 drift seen on the R4 and R8 didn't come up.

**Index 0 on the R8W.** The app wrote `BTreqSETC:0=0` and `0=1` 61 s apart while our helper read the Basic and Expert tabs. Then it wrote `0=0` 10 s before the helper's first Basic row, and `0=1` 10 s before its first Expert row. All 29 Basic changes came between those two writes and all 59 Expert changes after the second, with no other index 0 write. Each write changed byte 0 only. This fits "0 Basic, 1 Expert", but no tab tap was timed, so it stays Inferred (question 133).

**Restore check.** The last Settings 1 notification matched the read at connect in all 240 bytes, byte 0 included (`01`). The byte of every row walked also matched the app's screen before the sweep.

### Settings on the R4 and R8 (Verified, R4)

How this was mapped: the official app walked our R4 (UI firmware 143) through every row of its Expert tab, one value at a time, and put each back. 397 timed notes, 401 `BTreqSETC` writes, every note matched to one write within 1 s, and every write answered `RDrespACK`, a Settings 1 notification, and `RDrptSETC:1`. The four writes with no note were index 0 (see below). Same method as the R8W.

Every R8W row in the table above that the R4 app shows was written on the R4 with the same index, byte, and value codes. Only Red Light Camera (index 10) wasn't swept. The R4 also gave these, all Verified:

| Index | Byte | Setting | Values |
|---|---|---|---|
| 1 | 1 | City Mode | `0` Highway, `1` City, `2` Auto, `3` Advanced, each written. City also moved the K filter modes, see below |
| 5 | 5 | Auto City Mode Speed | the number in the current speed unit. 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60 mph written |
| 15, 16, 17 | 15, 16, 17 | X Band, K Band, Ka Band | `0` Off, `1` On |
| 28, 29, 30, 31 | 28 to 31 | K POP, MRCD, Gatso, Ka POP | `0` Off, `1` On |
| 32, 33, 34 | 32, 33, 34 | K Band Filter, Ka Band Filter, TSF | `0` Off, `1` On |
| 48 | 48 | Priority | `0` Signal Priority, `1` Ka Priority (the R4's labels) |
| 50 | 50 | Auto Mute Memory | `0` Off, `1` On |
| 68 | 68 | Speed Unit | `0` mph, `1` km/h. The detector converts the stored speeds, see below |
| 81 | 81 | Auto Dim Mode | `0` Sensor, `1` Time |
| 83 | 83 | Bright Brightness Set | `0` Dimmer, `1` Dim, `2` Bright |
| 85 | 85 | Dim Brightness Set | `0` Off, `1` Dark, `2` Dimmer, `3` Dim, `4` Bright |
| 86 | 86 | Backlight | `0` Off, `1` On |
| 90 | 90 | Limit Speed | the number, `0` Off. 50 written |
| 91 | 91 | GMT | `4` for -8 and `5` for -7. "Value minus 12" fits both and is Inferred |
| 92 to 95 | 92 to 95 | DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test | `0` Off, `1` On |
| 138 | 138 | Laser Gun ID Voice | `0` Off, `1` On. See Laser jammer settings |
| 141, 145, 149 | 141, 147, 153 | K Block1 to 3 Filter Operate Mode | K mode codes. K Block2 was walked through all 14 |
| 208, 212 | 228, 234 | Ka Block1 and 2 Filter Operate Mode | Ka mode codes, `0` to `9` |

Side effects the detector made on its own, seen in the same notification as the write. Verified:

- **City Mode City** (`BTreqSETC:1=1`) also changed the K filter modes: K Block1 Level 3.5 to 2.0, K Block2 Level 2.5 to 0.5, User K Block1 to 3 Level 2.0 to 0.5, User K Block4 Level 4.0 to 2.5. **Advanced** (`1=3`) put all six back. Highway and Auto changed nothing else.
- **Speed Unit km/h** (`68=1`) rewrote byte 5 (50 to 80), byte 11 (60 to 100), and byte 87 (40 to 60). **mph** (`68=0`) rewrote them to 50, 60, and **35**. So a mph, km/h, mph round trip turned a 40 mph Quiet Ride into 35 mph. A client that toggles units should read Settings 1 back and restore Quiet Ride.
- **GPS Off** (`7=0`) also set Display Mode (byte 64) from Time Display to Scan Display and Left Display (byte 66) from Speed + Compass to Voltage. GPS On put both back. The R8W did the same to byte 66.

What the R4 lacks, by Settings 1 bytes that read `ff` and rows the app doesn't show: arrow colors (54 to 58), Rear K Mute Mode (79), the filter direction bytes, and bytes 193 to 195 (Rear X, K, and Ka Band Balance by the index plus 16 rule, Inferred). Bytes 61, 62, 72, 73 (MRCD and Gatso color and tone) hold values but the R4 app shows no rows for them. Verified for the bytes. That the R4 lacks the features is Inferred from the app.

**Index 0.** The R4 got `BTreqSETC:0=0` and `0=1` 60 s apart, then `0=0` and `0=1` 62 s apart later, each changing byte 0 and nothing else. The R8 got `0=0` once. None matched a menu change. Each pair came while our helper read the Basic tab and then the Expert tab, so "0 Basic, 1 Expert" is the lead. Inferred only, because the helper logged no tab times (question 133).

**R8 read check (UI firmware 145).** The R8 connected for 6.5 minutes. The official app read Settings 1 twice and wrote only index 0. Every value on the app's Basic tab matched its Settings 1 byte under the map above: City Mode Advanced (`03`), X Band Off, K and Ka Band On, MRCD and Gatso Off, Speed Camera Alarm On at 1000 ft, Red Light Camera On, Red Light Camera Quiet Ride 60 mph, POI Passchime Off, Quiet Ride 40 mph, Limit Speed Off, Volume 3, Voice Off, Ka Frequency Voice On, Auto Mute Alert Level 4, Auto Mute Volume 2, Quiet Ride Beep Volume 0, Display Mode Mode Display, Scan Icon Off, Left Display Speed, Alert Display Mode #1, and Dim Bright. Verified as a read. The sweep then wrote them, see Settings on the R8.

- The R8's Basic tab also shows X, K, and Ka Band Sensitivity (70%, 70%, 100%). Bytes 2, 3, 4 read `04`, `04`, `07` on the R8, and the same on the R4 and R8W. Ka Band Sensitivity is now Verified as index 4 on the R8, and X and K as indices 2 and 3 (see Settings on the R8).
- The R8 holds values where the R4 reads `ff`: arrow colors, Rear K Mute Mode, filter directions, and bytes 193 to 195. That fits its front and rear antennas. Verified for the bytes.

How the three compare:

| | R4 | R8 | R8W |
|---|---|---|---|
| UI firmware | 143 | 145 | 144 |
| Last reply to `BTreqSETC` | `RDrptSETC:1` | `RDrptSETC:1` (329 of 329, then 57 of 57,) | `BTdnSDSTR:1` |
| `BTreqGURL:` | no reply | no reply | `RDrptDURL:...R8W_latest.bin` |
| `BTreqGWAP:` | `RDrespNAK` | `RDrespNAK` | `RDrptWIAP:<name>` |
| `0x2A26` | `NA/NA/NA/NA/NA/NA/NA/NA` | `NA/NA/NA/NA/NA/NA/NA/NA` | I don't know yet |
| Telemetry notify | about once a second | about once a second, both sessions | about once a second |
| Laser TP (byte 20) at connect | `00` Off | `00` Off, `01` On with the jammers reseated | `01` On |
| Laser rows in the app | Laser TP switch, the rest with it On | none with no working jammer link. With the jammers reseated, see Laser jammer settings on the R8 | all, with jammers connected |
| City Mode City, K Block1 and User K Block4 | Level 2.0 and 2.5 | Level 0.5 and 1.0 | Level 0.5 and 1.0 |
| Filter direction, arrows, Rear K Mute | `ff` | values | values |

### Settings on the R8 (Verified, R8)

How this was mapped: the official app walked our R8 (UI firmware 145) through its Expert tab, one value at a time, and put each back. 328 timed notes, 329 `BTreqSETC` writes, every note matched to one write within 1 s, and every write answered `RDrespACK`, a Settings 1 notification, and `RDrptSETC:1`. The one write with no note was index 0 (see below). Same method as the R4 and R8W.

Every setting written on the R8 that the R4 or R8W already had used the same index, byte, and value codes. No differences. That covers City Mode, Auto Mute Memory, Speed Unit, Backlight, GMT, DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test, X, K, and Ka Band, K POP, MRCD, Gatso, Ka POP, K and Ka Band Filter, TSF, Ka Scan Range, Ka Seg1 to 9, Priority (the R4's two labels), Mute Memory and Auto Mute Memory Option, Rear K Mute Mode, GPS, Speed Camera Alarm and Range, Red Light Camera, Red Light Camera Quiet Ride (Off and 50 to 85), POI Passchime, Quiet Ride, Limit Speed, Volume, Voice, Ka Frequency Voice, every tone row, Auto Mute Alert Level, Auto Mute Volume, Alert Temporary Volume, Quiet Ride Beep Volume, All Threat Display, Background Color, X, K, and Ka Arrow and Band Color, Display Mode, Scan Icon, Left Display, Alert Display Mode, Dark Mode, Dim, User K Block1 to 5 direction, User K Block5 mode, and Ka Block1 and 2 mode and direction. Most of them were walked through every value.

New on the R8, not written on any Uniden before. All Verified:

| Index | Byte | Setting | Values |
|---|---|---|---|
| 4 | 4 | Ka Band Sensitivity | `0` 30%, `1` 40%, `2` 50%, `3` 60%, `4` 70%, `5` 80%, `6` 90%, `7` 100%. Every value written |
| 142, 146, 150 | 142, 148, 154 | K Block1 to 3 Filter Direction | `0` Front, `1` Rear, `2` Side, each written. The R8W and R4 hadn't written these |
| 177 | 193 | Rear K Band Balance | same codes as Ka Band Sensitivity, `0` 30% to `7` 100%, every value written |
| 178 | 194 | Rear Ka Band Balance | same, every value written |
| 179 | 195 | Rear X Band Balance | same, every value written |

- The Rear Band Balance order is K, Ka, X, not X, K, Ka. Verified.
- **X Band Sensitivity** is index 2, byte 2, and **K Band Sensitivity** index 3, byte 3, with the Ka codes: `0` 30% to `7` 100%. Verified in a later session. X was walked through all eight values and back to 70% (`04`). K got 30% to 90% (`00` to `03`, `05`, `06`), each changing byte 3 only. Its last two writes, 100% and back to 70%, came after the snoop log ended, so `07` on byte 3 is Inferred from X and Ka.
- K Block1 and 2 Filter Operate Mode were written with two values each (Level 3.5 and 4.0, Level 2.5 and 3.0), the codes the R4 gave. Ka Block1 and 2 mode got Off and Weak only.
- Not written: K Scan Range, K Block3 and User K Block1 to 4 mode, every filter frequency, and the Reset rows.

Side effects the detector made on its own, seen in the same notification as the write. Verified:

- **City Mode City** (`BTreqSETC:1=1`) lowered six K filter modes: K Block1 Level 3.5 to 0.5, K Block2 Level 2.5 to 0.5, User K Block1 to 3 Level 2.0 to 0.5, and User K Block4 Level 4.0 to 1.0. K Block3 (Weak) and User K Block5 (Off) didn't move. **Auto** (`1=2`), the next write, put all six back. On the R4, K Block1 and User K Block4 only went to 2.0 and 2.5, and Advanced put them back. So on both, leaving City restores the filters.
- **Speed Unit** did what it did on the R4: km/h (`68=1`) rewrote byte 5 (50 to 80), byte 11 (60 to 100), and byte 87 (40 to 60), and mph (`68=0`) rewrote them to 50, 60, and **35**. The sweep later set Quiet Ride to 40 and back to 35, so the R8 ended with Quiet Ride 35 where it started at 40.
- **GPS Off** (`7=0`) also set Left Display (byte 66) from Speed to Voltage. GPS On put it back. Display Mode (byte 64, Mode Display) didn't move.

What the R8 app doesn't show, though the R4 or R8W app does: Auto City Mode Speed, Auto Dim Mode, Bright and Dim Brightness Set, MRCD and Gatso color and tone rows, Quiet Ride MRCD, Memory Quota, and the whole Laser section (Laser TP, Laser Gun ID, Laser Gun ID Voice, and the jammer rows). Bytes 5, 56, 57, 61, 62, 72, 73, 81, 83, 85, and 88 hold values all the same. Verified for the bytes. The Laser rows did show later the same day, once the jammers were reseated. See Laser jammer settings on the R8.

**Index 0 on the R8.** Byte 0 read `00` at connect, the value the app wrote at the end of the session, so it's stored on the detector. The app wrote `BTreqSETC:0=1` after our helper read both tabs and before the first Expert change. It changed byte 0 only. No tab tap was timed, so "0 Basic, 1 Expert" stays Inferred (question 133).

```text
BTreqSETC:177=5
          177     Rear K Band Balance, Settings 1 byte 193
              5   80%. R8
then:
  +0.03 s  RDrespACK
  +0.20 s  Settings 1 notify, byte 193 now 05
  +0.26 s  RDrptSETC:1
```

Alerts seen during the sweep, parked. A K signal at 24.151 to 24.153 GHz came in twice while Rear K Mute Mode was On:

```text
1,00,K,7,131,24.1510,R,1&0&0&0    first frame, rear, not muted
1,00,K,7,131,24.1510,R,2&0&0&0    same second, field 7 = 2 with no command sent
1,00,K,8,164,24.1520,S,1&0&0&0    direction side, field 7 back to 1
```

- The R8 sends `R` and `S` in field 6. Verified.
- With no app command, rear frames went to `2` within a second and stayed there almost every time, and side frames were mostly `1`. That fits Rear K Mute Mode muting rear K. Inferred, nobody watched the detector's screen (question 141).
- A rear K frame went from `1` to `2` in 0.53 s with no command while Rear K Mute Mode was On. After `BTreqSETC:79=0` (Off), every rear K frame that no app had muted stayed `1`, 12 of 12 (9 in the snoop log, 3 in an iPhone app log). Still Inferred, the screen wasn't recorded.

## Laser jammer settings (Verified, R8W)

An R8W with Uniden laser jammers connected. The official app shows the jammer controls only in its Expert settings, Laser section. It shows no jammer model name. All of them are plain `BTreqSETC` settings, with the same three replies as any other setting.

| Index | Settings 1 byte | Setting | Values |
|---|---|---|---|
| 19 | 19 | Laser Gun ID | `0` Off, `1` On. R4, not hidden by Laser TP Off |
| 20 | 20 | Laser TP | `0` Off, `1` On |
| 21 | 21 | Laser TP Mode | `0` Constant Mode, `1` Pulse Mode, `2` Receive Mode |
| 22 to 27 | 22 to 27 | Laser TP1 to TP6 Setting | `0` Front Rx, `1` Front Tx, `2` Rear Rx, `3` Rear Tx, `4` Off |
| 139 | 139 | Laser Pulse Mode On Time Set | seconds minus 3. `0` 3 sec to `7` 10 sec |
| 140 | 140 | Laser Pulse Mode Off Time Set | `0` 30 sec, `1` 40 sec, `2` 50 sec, `3` 60 sec |
| 174 | 190 | Power Button Rx Mode | `0` Toggle, `1` 10sec, `2` 15sec, `3` 20sec, `4` 25sec, `5` 30sec |
| 175 | 191 | Any Button Rx Mode | `0` Off, `1` On |
| 176 | 192 | Laser Rx Mode Tone | `0` to `11` Tone 1 to 12 |

- Every value in the table was written and seen in Settings 1. All six ports took all five values. Verified.
- TP1 to TP6 as six jammer head positions, and Rx and Tx as receive and transmit, is Inferred from the labels.
- Turning Laser TP Off set bytes 21 to 27, 139, 140, and 190 to 192 to `ff` in the next notification. Turning it On brought the old values back. A client should treat `ff` in these bytes as "hidden", not as a value. Verified.
- In a read of the same R8W, bytes 21 to 27, 139, 140, and 190 to 192 were already `ff` while byte 20 read `01`. Whether that is how the R8W reports no jammers connected I don't know yet (question 108).
- Laser TP Mode Receive is the stored mode. `BTreqMUTE:4` and `:3` switch the jammers to receive only and back without a settings write (see `BTreqMUTE`). On the R4 they do change byte 21: `4` sets it to `02` and `3` puts back the mode before. Verified on the R4 (see Jammer receive mode on the R4). The R8W I don't know yet.
- The jammer firmware version is field 7 of the firmware string, `124` here. See Firmware and module versions.

```text
BTreqSETC:20=0
          20      Laser TP
             0    Off. R8W with jammers
then:
  +0.08 s  RDrespACK
  +0.18 s  Settings 1 notify:
             byte 20       01 -> 00   Laser TP Off
             bytes 21-27   01 00 01 00 01 04 04 -> FF FF FF FF FF FF FF
             bytes 139-140 01 00 -> FF FF
             bytes 190-192 05 01 04 -> FF FF FF
  +0.27 s  BTdnSDSTR:1
```

```text
BTreqSETC:174=0
          174     Power Button Rx Mode, Settings 1 byte 190
              0   Toggle. Byte 190 went 05 (30sec) to 00. R8W
```

### Laser jammer settings on the R4 (Verified, R4)

Our R4 (UI firmware 143). Laser TP was Off at the start, so the app's Laser section showed only the Laser TP switch. Turning it On showed the rest. Every jammer row the app showed was walked through every value and back, except Laser Gun ID.

- Same indices, bytes, and value codes as the R8W for Laser TP (20), Laser TP Mode (21, all three modes), Laser TP1 to TP4 and TP6 Setting (22 to 25 and 27, all five values each), Laser Pulse Mode On Time Set (139, 3 to 10 sec), Off Time Set (140, 30 to 60 sec), Power Button Rx Mode (174, byte 190, all six), Any Button Rx Mode (175, byte 191), and Laser Rx Mode Tone (176, byte 192, all twelve). Verified.
- **Laser Gun ID Voice** is index 138, byte 138, `0` Off and `1` On. New. It read `01` while Laser TP was Off, so it isn't one of the bytes that Laser TP hides. Verified.
- **Laser TP5 Setting** is index 26, byte 26, with the same five values as the R8W: `0` Front Rx, `1` Front Tx, `2` Rear Rx, `3` Rear Tx, `4` Off. Verified: the R4 app showed a Laser TP5 row with Laser TP On, and each value was written once and read back in the next Settings 1 notification, changing byte 26 only. The sweep didn't reach this row, so the earlier note that the app has no TP5 row was wrong.
- **Laser Gun ID** (the on and off switch) is index 19, byte 19, `0` Off and `1` On. Verified: `BTreqSETC:19=0` changed byte 19 from `01` to `00` and nothing else, and `19=1` put it back. The app shows this row with Laser TP Off too, and Laser TP Off doesn't hide byte 19.

TP5 walk on our R4, one write per value, then Laser TP Off:

```
BTreqSETC:26=0     byte 26  03 -> 00   Front Rx
BTreqSETC:26=1     byte 26  00 -> 01   Front Tx
BTreqSETC:26=2     byte 26  01 -> 02   Rear Rx
BTreqSETC:26=4     byte 26  02 -> 04   Off
BTreqSETC:26=3     byte 26  04 -> 03   Rear Tx
BTreqSETC:20=0     byte 20  01 -> 00, bytes 21 to 27, 139, 140, 190 to 192 -> ff
BTreqSETC:19=0     byte 19  01 -> 00   Laser Gun ID Off
BTreqSETC:19=1     byte 19  00 -> 01   Laser Gun ID On
```

Each write got `RDrespACK`, then Settings 1, then `RDrptSETC:1`.
- Laser TP On and Off moved the same bytes as on the R8W: 21 to 27, 139, 140, and 190 to 192 between `ff` and their values. Verified.

```text
BTreqSETC:20=1
          20      Laser TP
             1    On. R4
then:
  +0.04 s  RDrespACK
  +0.19 s  Settings 1 notify:
    byte 20       00 -> 01
    bytes 21-27   FF x 7 -> 01 00 01 00 02 03 02   Pulse, TP1 Front Rx, TP2 Front Tx, TP3 Front Rx, TP4 Rear Rx, byte 26 03, TP6 Rear Rx
    bytes 139-140 FF FF -> 02 00                   pulse on 5 sec, off 30 sec
    bytes 190-192 FF FF FF -> 00 01 04             Toggle, Any Button On, Laser Rx Mode Tone 5
  +0.22 s  RDrptSETC:1
```

### Jammer receive mode on the R4 (Verified, R4)

Our R4 (UI firmware 143) with Uniden laser jammers, the official app on Android with the snoop log on. Laser TP was turned On (`BTreqSETC:20=1`) and Laser TP Mode set to Constant (`BTreqSETC:21=0`) first.

- `BTreqMUTE:4` sets Settings 1 byte 21 to `02` Receive, and the next laser record has field 8 `-1`. `BTreqMUTE:3` puts byte 21 back to the mode before, Pulse each time we sent it, and field 8 goes back to `0`. Each got `RDrespACK` and a Settings 1 notification, and no `RDrptMUTE`. Six app writes, four `4` and two `3`, the same every time. Verified.
- App mute and unmute during a laser alert work as on radar: `RDrespACK`, `RDrptMUTE:1=1` or `:0=1`, and field 7 goes to `2` or back to `1`. Field 8 stayed `0`, so a mute doesn't disarm the jammers. Verified once each.
- The R4's own mute button during a laser alert with the jammers armed did disarm them. The R4 sent `RDrptMUTE:4=1` unprompted, then a Settings 1 notification with byte 21 to `02`. Verified, 2 of 2 (from Constant both times), plus a third press seen without the reply.
- Putting the mode back on the R4 itself sent `RDrptMUTE:3=1` unprompted. Verified, 3 of 3. A Settings 1 notification with byte 21 back to the old mode didn't always follow.
- Setting Pulse on the R4's menu with no app write sent a Settings 1 notification, byte 21 `02` to `01`. Seen once.
- In Pulse mode (5 s on time) the gun fired long enough that the jammers stopped jamming by ear. Field 8 stayed `0`, byte 21 stayed `01`, and nothing came on Response, but field 1 went from `02` to `01` at the 5 s mark. That's the R4's only report of Pulse mode's automatic disarm. Verified, see Laser on the R4.

```text
+0.000        alert  1,02,LASER,5,0,1,0,1,0&0&0&0      laser gun 1, Constant, field 8 = 0 armed
+1.837        rx     RDrptMUTE:4=1                        unprompted, mute pressed on the R4
+1.858        rx     Settings 1, byte 21  00 -> 02        Receive
+13.854       alert  1,01,LASER,5,0,1,0,1,-1&0&0&0     field 8 = -1 receive only
+66.494       rx     RDrptMUTE:3=1                        unprompted, mode put back on the R4. No Settings 1 this time
+76.017       tx     BTreqMUTE:1                          app mute during laser
                     RDrespACK, RDrptMUTE:1=1             field 7 -> 2, field 8 stays 0
+83.300       tx     BTreqMUTE:0                          app unmute
                     RDrespACK, RDrptMUTE:0=1             field 7 -> 1
+109.463      rx     Settings 1, byte 21  02 -> 01        Pulse set on the R4's menu, no app write
+143.789      tx     BTreqMUTE:4                          jammers to receive only
                     RDrespACK                            no RDrptMUTE
                     Settings 1, byte 21  01 -> 02        next laser record field 8 = -1
+187.581      tx     BTreqMUTE:3                          jammers back
                     RDrespACK                            no RDrptMUTE
                     Settings 1, byte 21  02 -> 01        Pulse again, field 8 -> 0
+192          tx     BTreqMUTE:4                          byte 21 -> 02
+196          tx     BTreqMUTE:3                          byte 21 -> 01
+199          tx     BTreqMUTE:4                          byte 21 -> 02
```

On the R8 the Laser TP byte read `00` and the jammer bytes `ff`, the same as the R4 with Laser TP Off. Byte 19 (Laser Gun ID) read `01` and byte 138 (Laser Gun ID Voice) `00`. The official app's Expert tab showed a Laser heading with no rows under it, not even the Laser TP switch, so the app couldn't turn the jammer settings on for this R8. Later that day, with the jammers reseated, it showed the Laser rows and the R8's jammer indices were Verified. See Laser jammer settings on the R8.

### Laser TP on the R8 with no jammers (Seen once, R8)

Laser TP was turned On and later Off on the R8's own menu, since the app showed no Laser rows then. With Laser TP On, a laser shot put "laser interface disconnected" on the R8's screen and gave no laser alert, by my notes. Then the R8 was power cycled with the jammers unplugged, and laser alerts came through as normal. From the official Android app's snoop log, seconds from the first line:

```text
+0.000        Settings 1 notify   byte 20 00 -> 01, Laser TP On. Bytes 21 to 27, 139, 140, 190 to 192 from ff to values. No app write
+142.063      alert  0&0&0&0      all clear with no alert before it
+208.779      alert  0&0&0&0      the same again
+214.780      Settings 1 notify   byte 20 01 -> 00, Laser TP Off. The same bytes back to ff. No app write
              (power cycle, jammers unplugged, new connection)
+236.216      0x2A28 read         R8/145/113/126/107/20261110/999/999/113
+236.784      Settings 1 read     byte 18 ff -> 01, byte 20 00 -> ff
+240.309      alert  1,01,LASER,8,0,1,0,1&0&0&0    first laser alert
```

- This notification is the first Settings 1 value since the earlier session, compared against the table from then. No app write came in between.
- While Laser TP was On, the R8 sent no laser record, nothing on Response, and no change in telemetry. The only alert traffic was two `0&0&0&0` notifications with no alert before them. That they mark the shots is Inferred: the times fit, but no shot times were noted.
- So nothing we've captured carries the jammer link state, and the screen's "laser interface disconnected" has no Bluetooth message of its own. Open, question 143.
- After the power cycle, byte 20 (Laser TP) read `ff` where it had read `00`, and byte 18 read `01` where it had read `ff`. Byte 18 isn't in the map and is `ff` on the R8W. Seen once (question 144).
- The module versions string read `999` in field 7 (Laser I/F on the R8W) after the power cycle. See Firmware and module versions.

### Laser jammer settings on the R8 (Verified, R8)

Our R8 (UI firmware 145), after the laser jammers were reseated. The official app on Android with the snoop log on. At connect Settings 1 read Laser TP On (byte 20 `01`) and Constant Mode, and the app's Expert tab showed Laser rows. The sweep helper listed Laser Gun ID, Laser Gun ID Voice, Laser TP, Laser TP Mode, Laser TP1 to TP6 Setting, Power Button Rx Mode, and Any Button Rx Mode. Every one of them except Laser Gun ID and the Laser TP switch was walked through every value and put back.

43 `BTreqSETC` writes for the Laser rows and 43 timed notes, each note matched to one write within 1 s. Every write got `RDrespACK`, then a Settings 1 notification that changed only the byte below, then `RDrptSETC:1`. Verified.

| Index | Byte | Setting | Values written |
|---|---|---|---|
| 21 | 21 | Laser TP Mode | `0` Constant Mode, `1` Pulse Mode, `2` Receive Mode |
| 22 to 27 | 22 to 27 | Laser TP1 to TP6 Setting | `0` Front Rx, `1` Front Tx, `2` Rear Rx, `3` Rear Tx, `4` Off. All five on all six ports |
| 138 | 138 | Laser Gun ID Voice | `0` Off, `1` On |
| 174 | 190 | Power Button Rx Mode | `0` Toggle, `1` 10sec, `2` 15sec, `3` 20sec, `4` 25sec, `5` 30sec |
| 175 | 191 | Any Button Rx Mode | `0` Off, `1` On |

- Same indices, bytes, and value codes as the R4 and R8W. No differences. Verified.
- No side effects. Each write moved its own byte and nothing else, Laser TP Mode Receive included, and no `RDrptMUTE` came with it. Verified.
- Starting values: TP1 Front Rx, TP2 Front Tx, TP3 Off, TP4 Rear Rx, TP5 Off, TP6 Off, Power Button Rx Mode Toggle, Any Button Rx Mode On, and Laser Gun ID Voice Off. The last Settings 1 notification held the same value in every jammer byte, so every Laser row went back. Verified.
- Not written on the R8: Laser Gun ID (19, read `01`), Laser TP (20), Laser Pulse Mode On and Off Time Set (139 and 140, read `01` 4 sec and `00` 30 sec), and Laser Rx Mode Tone (176, byte 192, read `04` Tone 5). The helper listed no pulse time or Laser Rx Mode Tone rows with Constant Mode set. Whether the R8 app shows them in Pulse mode I don't know yet (question 147).
- With the jammers reseated, byte 18 read `ff` and byte 20 `01`, where after the power cycle with them unplugged byte 18 read `01` and byte 20 `ff`. Module versions field 7 read `124`, where it read `999` unplugged. Seen once (questions 108, 143, and 144).

```text
BTreqSETC:21=2
          21      Laser TP Mode, Settings 1 byte 21
             2    Receive Mode. R8
then:
  +0.03 s  RDrespACK
  +0.18 s  Settings 1 notify, byte 21 01 -> 02
  +0.23 s  RDrptSETC:1
```

## Photo radar and photo enforcement

- Camera warning: telemetry field 1 is `SPEEDCAM,<distance>,<limit>` near a known camera. Verified.
- Photo radar bands (MRCD, MRCT, Gatso) exist per Uniden's product material. An R8W sent `MRCD` in the band field. Verified. The strings for MRCT and Gatso are open. Accept any band text and show it.
- Gatso can't be locked out. Inferred.
- The POI records include a red-light camera type. Inferred.

## POI characteristic

The only place the detector gives out coordinates. Never publish its contents.

- Reads `00 00` with nothing to report. Inferred.
- Type and length records: `01` speed camera (length `0B`: latitude float32 BE, longitude float32 BE, heading uint16, limit uint8), `02` red-light camera (length `0A`: latitude, longitude, heading), `03` user mark (length `08`: latitude, longitude). Inferred.

## Quirks

- The R4 and R8 sometimes stop answering a read. Bound every read with a timeout and reconnect. Verified.
- On the R4 and R8, switching Speed Unit to km/h and back turned a 40 mph Quiet Ride into 35 mph. The detector did it, in the Settings 1 notification after `BTreqSETC:68=0`. Verified on the R4 and on the R8. See Settings on the R4 and R8, and Settings on the R8.
- The raw signal changes constantly, so a steady weak alert can send several packets a second. Verified.
- Slots reorder as strength changes. Match alerts by band and frequency, not slot. Inferred.
- No clock is sent. A display needs its own clock for a Time mode. Verified.
- The official app only lists names whose part before `@` is a known model. It reads settings once on connect, and it crashed when a relay sent a short settings value. Verified.
- Some Android apps pick detectors by address prefix. One listed only `E0:00:00:00` addresses for Uniden. Verified.

Uniden, R4, R4W, R8, R8W, R9, R9W, and R/TACH are trademarks of Uniden. Not affiliated with or endorsed by Uniden.
