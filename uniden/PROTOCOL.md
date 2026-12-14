# Uniden R4, R4W, R8, R8W, R9W

Uniden's Bluetooth detectors send short UTF-8 text messages over Bluetooth LE. Alerts look like `1,00,KA,3,33,33.7850,R,1&0&0&0`. Commands look like `BTreqMUTE:1`. Uniden doesn't publish the protocol.

The Radenso DS1 uses the same GATT layout and text format, with a different settings table. See `../radenso-ds1/`.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from patterns or published notes, not yet confirmed). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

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
- The R9W often reports one signal in both slot groups. See R9W front and rear duplicates.
- Alerts notify on every model.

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
- **POI** `15005991-b131-3396-014c-664c9867b917`. Read. Binary camera and user-mark records. Holds real locations, never publish its contents.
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

## Commands

Full list with risk classes in `opcodes.yaml`.

| Send | Does | Reply | Tag |
|---|---|---|---|
| `BTreqMUTE:1` | Mute current alerts | `RDrespACK`, `BTdnGDEND:1=1` | Verified on R4W, R8W, R9W. Inferred on R4, R8 |
| `BTreqMUTE:0` | Unmute | `RDrespACK`, `BTdnGDEND:0=1` | Verified |
| `BTreqMUTE:4` | Laser jammers to receive only | `RDrespACK`, `BTdnGDEND:4=1` | Verified on R4W with jammers |
| `BTreqMUTE:3` | Jammers back to their previous mode | `RDrespACK`, `BTdnGDEND:3=1` | Verified on R4W |
| `BTreqMMEM:1,<f>` | Lock out frequency `<f>` | `RDrespACK`, `BTdnSDEND:1=1,<f>` | Verified on R9W. Inferred on others |
| `BTreqMMEM:0,<f>` | Remove that lockout | `RDrespACK`, `BTdnSDEND:0=1,<f>` | Verified on R9W. Inferred on others |
| `BTreqSETC:<n>=<v>` | Change a setting | `RDrespACK`, `RDrptSETC` | Verified for settings 1 and 53 on R8W |
| `BTreqGURL` or `BTreqGWURL:` | Firmware update URL | `RDrptDURL:<url>` | Verified on R8W |
| `BTreqGWAP:` | Saved Wi-Fi network name | `RDrptWIAP:<name>` | Verified on R8W |
| `BTreqUMRK:1` / `:0` | Add or delete a user mark here | | Inferred, not tried |

- The update URL and Wi-Fi queries are listed only so a client can recognize them. The update and Wi-Fi setup flows are out of scope.
- `BTdnGDEND:<cmd>=<1|0>` means command done (`1`) or refused (`0`). Also sent unprompted when jammer mode changes on the detector's buttons. Verified.
- `BTdnSDSTR:1` is seen sometimes. Meaning open. Never send any `BTdn...` string.

## Telemetry

Seven fields separated by `&`:

```text
11.9&0&0,0,0,D&0&4&C&N
```

- 0: supply voltage, volts, one decimal. Verified.
- 1: camera warning. `0`, or `SPEEDCAM,<distance>,<limit>`. Verified. Distance in feet is Inferred.
- 2: GPS group `heading,speed,altitude,status`. Verified.
  - heading: `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`.
  - speed: whole number, mph with mph selected. Inferred.
  - altitude: whole number, feet. Inferred.
  - status: `C` with a fix, `D` without. Without a fix the first three are `0,0,0` placeholders. Show "no data," not 0 mph.
- 3: always `0` so far. A warning such as `OVERSPEED` or `LOWBATT`, as on the DS1, is Inferred.
- 4: 0 to 108, rises and falls. A scan count, as on the DS1, is Inferred.
- 5: `C` on the R8W, `D` on the R4W, `N` on the R8. Meaning open.
- 6: `N`, `D`, or `B`. Meaning open.

Speed and altitude can spike right after status goes from `D` to `C`. Skip the first readings. Inferred.

## Alert records

Each alert packet is a full snapshot. Slots are separated by `&`. An empty slot is `0`. Verified.

```text
1,00,KA,3,33,33.7850,R,1&0&0&0
```

Fields in an active slot:

- 0: `1` (active). Verified.
- 1: alert ID, two hex digits. `00` radar, `01` laser, `02` laser while jammers are jamming. Verified.
- 2: band text. `K`, `KA`, `LASER` seen. Verified. Compare case-insensitively and accept unknown text. Likely other strings: `X`, `POP`, `MRCD`, `MRCT`, `GT3`, `GT4` (Gatso). Inferred, from the DS1.
- 3: strength bars, 1 to 8. Verified.
- 4: raw signal, finer scale. Up to 159 seen on a strong Ka. Verified. Units open.
- 5: radar frequency in GHz with four decimals (`34.6760`), or a laser gun number. Verified. Gun numbers seen: `1` on an R8W, `16` on an R4W.
- 6: direction `F`, `S`, `R`, or `0` for none. Verified. The R4W sends `0` even for radar. R8W laser sends `0`. R9W laser carries a direction.
- 7: mute state, see below.
- 8: jammer state. Present on laser slots only when jammers are connected. Verified on an R4W. On the R9W, slots 0 and 4 can carry an empty ninth field (`...,1,`) with no jammers. Verified.

Mute state, field 7:

| Value | Meaning | Tag |
|---|---|---|
| `1` | Not muted | Verified |
| `2` | Muted by a person (button, app, or display) | Verified |
| `3` | Mute memory (saved lockout) | Verified on R9W |
| `4` | Auto mute memory (learned lockout) | Inferred |
| `5` | Seen on an R9W on a returning K signal while the screen said Mute Memory, no button pressed | Inferred |
| `6` | Quiet Ride (low-speed mute) | Verified on R9W |

Jammer state, field 8 (Verified on R4W): `0` armed, `-1` receive only until re-armed.

```text
1,02,LASER,5,0,16,0,1,0&0&0&0     jamming, armed
1,01,LASER,5,0,1,0,2,-1&0&0&0     muted, receive only
```

All clear: `0&0&0&0`, or eight zeros on the R9W. Verified. It arrives about two seconds after the last alert frame. Inferred.

## R9W front and rear duplicates

The R9W has eight slots in two groups of four. One group per antenna (front and rear) is Inferred.

- The same signal often appears in both groups, sometimes twice in one group, up to about 1 MHz apart. Inferred.
- The R8W doesn't do this. Inferred.
- Duplication isn't constant. A weak Ka appeared once as a single slot. Inferred.
- Copies of one signal can carry different mute states at the same moment (`1` and `5`). Inferred.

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
- K lockout is Verified. X always lockable, Ka and MRCD lockable only with Mute Memory set to X, K, and Ka and GPS on, and no lockout for laser and Gatso are Inferred from the manual and menu.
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
- Photo radar bands (MRCD, MRCT, Gatso) exist per Uniden's product material. Their band strings in alert slots are open. Accept any band text and show it.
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
