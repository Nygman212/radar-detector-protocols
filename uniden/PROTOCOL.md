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
| R4 | `R4@xx` | none (Inferred) | 4 | notify open, poll to be safe |
| R4W | `R4W@xx` | none, direction always `0` | 4 | notifies about once a second |
| R8 | `R8@xx` | front, side, rear | 4 | **never notifies, poll it** |
| R8W | `R8W@xx` | front, side, rear | 4 | notifies about once a second |
| R9W | `R9W@xx` | front, side, rear | 8, two groups of four | notifies |

- The R4 can take up to about 90 seconds to accept a connection after the other side restarts.
- The R9W often reports one signal more than once, because it treats its front and rear antennas as separate detectors. See R9W front and rear duplicates.
- Alerts notify on every model.

## Main flow

Connect, subscribe, receive an alert, and mute it. No login. Strings from an R4W session with a third-party display on 2026-12-10 (`jammer-capture-r4w.log` lines 127 to 147).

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

On an R8, telemetry never notifies. Read it about once a second instead.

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
- **POI** `15005991-b131-3396-014c-664c9867b917`. Read, notify. Binary camera and user-mark records. An R9W declared it with properties `0x16` and notified it while driving, sending the records near the car as they changed (Verified, Dukes DevTrace 2026-12-14). Records seen are 13 bytes starting `01 0B` and 12 bytes starting `02 0A`, each with two big-endian float32 coordinates. The other fields are open. Holds real locations, never publish its contents.
- **Settings 1** `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`. Read. 240-byte settings table.
- **Settings 2** `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Read. All `ff` on the R8W and R4W.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59` (Verified):

- **Command** `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response. `BTreq...` strings.
- **Response** `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify. `RDresp...`, `RDrpt...`, and `BTdn...` replies.

Device Information `0x180A`:

- Model Number `0x2A24`: a Bluetooth module ID starting `WBM0`, not the detector model. Verified.
- Firmware Revision `0x2A26`: slash-separated, model first, such as `R8W/NA/NA/NA/NA/<date>/NA/NA`. Verified for the first field.
- Software Revision `0x2A28`: model first, then versions and a date. Inferred. On the DS1, `0x2A28` holds the running versions and `0x2A26` the staged ones, so read `0x2A28` for the running firmware. Inferred.
- Readable before bonding. Verified.

Other GATT notes:

- Each custom characteristic has a `0x2901` description, but it only says `Data_1` to `Data_5`. Verified.
- Commands only work on `2c86686a`. Writing a command to Settings 1 gets `RDrespNAK`. Inferred.
- Alert packets with several alerts, and every R9W packet, exceed 20 bytes. Negotiate a larger MTU. Verified.

## Framing (Verified)

- Text, no line endings. Trim stray trailing NULs and spaces.
- Commands: `BTreq` + four-letter code + `:` + arguments. No `\r\n`. Hex arguments uppercase.
- Every command gets `RDrespACK` or `RDrespNAK` first, then often a `BTdn...` or `RDrpt...` report.
- Old line-based commands such as `MUTE\r\n` get `RDrespNAK`. Inferred.

## Startup sequence

1. Connect and bond.
2. Read `0x2A26`. The first field is the model.
3. Read Settings 1 if you want to match the detector's colors and modes.
4. Subscribe to Response before sending commands.
5. Subscribe to alerts and telemetry. On an R8, poll telemetry about once a second.

## Message reference

Every message is UTF-8 text with no length, checksum, or line ending, so the tables give a character offset for fixed parts and a field number for `,` or `&` separated parts. Full list with risk classes in `opcodes.yaml`.

Every example below was captured from a real detector by a third-party display that logs each string it reads and writes. Source lines are in [`../test-vectors/uniden.yaml`](../test-vectors/uniden.yaml). Reference code: [`../clients/uniden/`](../clients/uniden/client.py).

| Message | Name | Direction | Captured example |
|---|---|---|---|
| `BTreqMUTE:1`, `:0` | Mute, unmute | phone to detector | `BTreqMUTE:1` |
| `BTreqMUTE:4`, `:3` | Jammers to receive only, and back | phone to detector | `BTreqMUTE:4` |
| `BTreqMMEM:1,<f>`, `:0,<f>` | Lock out, unlock | phone to detector | `BTreqMMEM:1,24200` |
| `BTreqSETC:<n>=<v>` | Change a setting | phone to detector | No captured example yet |
| `BTreqGURL:`, `BTreqGWURL:` | Firmware update URL | phone to detector | `BTreqGURL:` |
| `BTreqGWAP:` | Saved Wi-Fi network name | phone to detector | `BTreqGWAP:` |
| `BTreqUMRK:1`, `:0` | Add or delete a user mark | phone to detector | No captured example yet |
| Alerts value | Alert snapshot | detector to phone | `1,00,KA,8,160,34.6760,R,1&0&0&0` |
| Telemetry value | Telemetry | detector to phone | `13.6&0&N,0,482,C&0&56&C&D` |
| Settings 1 value | Settings table | detector to phone | 240 bytes, see below |
| `RDrespACK`, `RDrespNAK` | Command accepted, refused | detector to phone | `RDrespACK` |
| `BTdnGDEND:<cmd>=<r>` | Mute command done | detector to phone | `BTdnGDEND:1=1` |
| `BTdnSDEND:<op>=<r>,<f>` | Lockout done | detector to phone | `BTdnSDEND:1=1,24200` |
| `RDrptSETC` | Setting changed | detector to phone | No captured example yet |
| `RDrptDURL:<url>` | Firmware update URL | detector to phone | `RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin` |
| `RDrptWIAP:<name>` | Saved Wi-Fi network name | detector to phone | withheld, user data |
| `BTdnSDSTR:1` | Meaning open | detector to phone | `BTdnSDSTR:1` |
| `RDrptMMEM`, `RDrptMUTE` | Older lockout and mute replies | detector to phone | No captured example yet |

### Phone to detector

All commands go to the Command characteristic `2c86686a`, write without response. Subscribe to Response first.

#### `BTreqMUTE` Mute and jammer control (Verified)

Phone to detector. Replies: `RDrespACK` or `RDrespNAK`, then `BTdnGDEND:<arg>=<1|0>`.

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

- `1` and `0`: Verified on R4W, R8W, and R9W. Inferred on the R4 and R8.
- `4` and `3`: Verified on an R4W with laser jammers.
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

- Inferred on the other models.

#### `BTreqSETC` Change a setting (Verified, R8W)

Phone to detector. Replies: `RDrespACK`, then `RDrptSETC`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `SETC` |
| 9 | 1 | separator | `:` |
| 10 | n | n | Settings 1 byte offset, decimal |
| | 1 | separator | `=` |
| | n | v | new value, decimal |

No captured example yet. Verified for offsets 1 and 53 on the R8W in an earlier session whose log isn't on disk.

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
```

#### `BTreqUMRK` User mark (Inferred)

`BTreqUMRK:1` adds a user mark here, `:0` deletes it. Not tried. No captured example yet.

### Detector to phone

#### Alert snapshot (Verified)

Detector to phone, on the Alerts characteristic `6eb675ab`, on every change. Each value is the full set of slots, separated by `&`. An empty slot is `0`. Four slots, or eight on the R9W.

Fields in an active slot, separated by `,`:

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | 1 | active | `1` |
| field 1 | 2 | alert ID | hex. `00` radar, `01` laser, `02` laser while jammers are jamming |
| field 2 | text | band | `K`, `KA`, `LASER`, and `MRCD` seen. Compare case-insensitively and accept unknown text |
| field 3 | 1 | bars | strength, 1 to 8 |
| field 4 | text | raw | finer signal, up to 202 seen on a strong K. Units open |
| field 5 | text | frequency | GHz with four decimals. Laser: a gun number |
| field 6 | 1 | direction | `F`, `S`, `R`, or `0` for none |
| field 7 | 1 | mute | `1` not muted. See Mute state |
| field 8 | text | jammer | laser slots with jammers only: `0` armed, `-1` receive only. Can be empty |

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
0&0&0&0                                   all clear, four slots
0&0&0&0&0&0&0&0                           all clear, eight slots (R9W)
```

- The R4W sends direction `0` even for radar. R8W laser sends `0`. R9W laser carries a direction. Verified.
- `X` is Verified on an R9W: `1,00,X,1,...,10.5230,F,1,` (Dukes DevTrace 2026-12-14). `MRCD` is Verified on an R8W and an R9W. Likely other band strings: `POP`, `MRCT`, `GT3`, `GT4` (Gatso). Inferred, from the DS1.
- `S` (side) is Verified on an R9W during a passing Ka signal, between `F` and `R` (Dukes DevTrace 2026-12-14).
- All clear arrives about two seconds after the last alert frame. Inferred.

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

Detector to phone, on the Telemetry characteristic `6c290d2e`, about once a second. The R8 never notifies, so poll it. Seven fields separated by `&`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | text | voltage | volts, one decimal |
| field 1 | text | camera warning | `0`, or `SPEEDCAM,<distance>,<limit>`. Distance in feet is Inferred |
| field 2 | text | GPS | `heading,speed,altitude,status`. See below |
| field 3 | text | warning | always `0` so far. `OVERSPEED` or `LOWBATT`, as on the DS1, is Inferred |
| field 4 | text | scan | 0 to 108, rises and falls. A scan count is Inferred |
| field 5 | 1 | open | `C` on the R9W, R8W, and R4W. `N` on the R8 and R4 |
| field 6 | 1 | open | `D` on the R9W, R4W, and R4. `N` on the R8W and R8. `B` also reported |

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
- Speed and altitude can spike right after status goes from `D` to `C`. Skip the first readings. Inferred.
- On the R9W's own screen, altitude follows the speed unit: feet with mph, meters with km/h, per the [R9W manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=46). Documented by the manufacturer. Whether telemetry field 2 switches with it is open, question 68.

#### Settings 1 (Verified)

Detector to phone, a read of `2d86686a`. 240 bytes, one byte per setting, `ff` where the model lacks it. See Settings.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 1 | 1 | sensitivity | `0` Highway, `1` City, `2` Auto, `3` Advanced (R8W) |
| 53 | 1 | display color | `0` Blue, `1` Amber, `5` Red (R8W) |
| others | 238 | settings | not mapped yet |

```text
01 02 04 04 07 32 FF 01 01 00 01 3C 00 00 01 00 ...
   02                                                byte 1: sensitivity Auto
... byte 48: 01 00 01 00 01 05 ...
                            05                       byte 53: Red. R8W, 2026-12-10
```

- The same R8W read back `01` at byte 53 after Amber was set on the detector, and `00` after Blue. Verified.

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

Detector to phone, on Response, after `RDrespACK`. Also sent unprompted when jammer mode changes on the detector's buttons.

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

- Some R8W firmware reportedly answers with `RDrptMMEM:1=0,<f>` and mutes with `RDrptMUTE` instead. Inferred. Accept both. No captured example yet.

#### `RDrptDURL` Firmware update URL (Verified)

Detector to phone, after `BTreqGURL:`.

```text
RDrptDURL:https://www.unidenup.com/R4W/R4W_latest.bin
          the model's public update URL. R4W
```

#### `RDrptWIAP` Wi-Fi network name (Verified)

Detector to phone, after `BTreqGWAP:`. `RDrptWIAP:<name>`. Example withheld: the name is user data.

#### `RDrptSETC` Setting changed (Verified, R8W)

Detector to phone, after `BTreqSETC`. No captured example yet.

#### `BTdnSDSTR` (Verified as sent)

Detector to phone. `BTdnSDSTR:1` came after a setting change on the R9W and R8W. Meaning open. Never send any `BTdn...` string.

```text
BTdnSDSTR:1      R9W, after a speed unit change from a display
```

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

- Pressing mute on the detector sends no command reply. Field 7 changes in the next alert packet. Verified.
- Muting an already-muted alert gets `RDrespNAK`. Verified.
- Muting a Quiet Ride alert (state 6) is refused with `BTdnGDEND:1=0`. Verified on R9W.
- Quiet Ride can unmute a hand-muted alert when speed rises. Verified on R9W.
- A returning locked-out signal reports `1`, then `3` about 0.3 seconds later. Verified on R9W.
- Lockout frequency `<f>`: take field 5, remove the dot, drop the last digit. `24.1500` becomes `24150`. Verified on R9W.
- Lockouts live in the detector. The detector and every client agree after a lockout with nothing stored on the phone. Verified.
- K lockout is Verified. MRCD lockout is Verified on an R9W: a rear MRCD alert at 24.0790 went from Quiet Ride (`6`) to mute memory (`3`) when locked out by hand, `0&0&0&0&1,00,MRCD,4,28,24.0790,R,3,&0&0&0` (Dukes DevTrace 2026-12-14). X always lockable, Ka and MRCD lockable only with Mute Memory set to X, K, and Ka and GPS on, and no lockout for laser and Gatso are Inferred from the manual and menu.
- Some R8W firmware reportedly answers lockouts with `RDrptMMEM:1=0,<f>` and mutes with `RDrptMUTE` instead of `BTdnSDEND` and `BTdnGDEND`. Inferred. Accept both.

## Settings

- Settings 1 is a 240-byte table. `ff` means the model lacks that setting. Verified.
- `BTreqSETC:<n>=<v>` uses the byte offset as `<n>`. Verified for the two settings below.
- The detector doesn't notify menu changes made on its buttons. Re-read Settings 1. Verified.

Mapped on the R8W (Verified):

- Byte 1, sensitivity: `0` Highway, `1` City, `2` Auto, `3` Advanced.
- Byte 53, display color: `0` Blue, `1` Amber, `5` Red.

Other R-series models are expected to use the same offsets. Inferred.

**Never send these numbers to a Radenso DS1.** On a DS1, index 53 deletes all user marks and index 1 is voice. See `../radenso-ds1/PROTOCOL.md`.

A block of Settings 1 holds 16-bit big-endian frequencies in the K band with flag bytes. These are likely the K Block filter ranges. Inferred.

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
- The raw signal changes constantly, so a steady weak alert can send several packets a second. Verified.
- Slots reorder as strength changes. Match alerts by band and frequency, not slot. Inferred.
- No clock is sent. A display needs its own clock for a Time mode. Verified.
- The official app only lists names whose part before `@` is a known model. It reads settings once on connect, and it crashed when a relay sent a short settings value. Verified.
- Some Android apps pick detectors by address prefix. One listed only `E0:00:00:00` addresses for Uniden. Verified.

Uniden, R4, R4W, R8, R8W, R9, R9W, and R/TACH are trademarks of Uniden. Not affiliated with or endorsed by Uniden.
