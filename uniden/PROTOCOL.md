# Uniden R4, R4W, R8, R8W, R9W

Uniden's Bluetooth detectors send short UTF-8 text messages over Bluetooth LE. Alerts look like `1,00,KA,3,33,33.7850,R,1&0&0&0`. Commands look like `BTreqMUTE:1`. Uniden doesn't publish the protocol, so everything here comes from our own units and credited public notes.

The Radenso DS1 uses the same GATT layout and text format. See `../radenso-ds1/`.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

## At a glance

- Models tested: R4, R4W, R8, R8W, R9W. Verified, bench capture.
- Original R9 (non-W): not tested. Unknown.
- Link: Bluetooth LE. Verified, bench capture.
- Pairing: required, only while the detector's BT Pairing menu item is active. Verified, bench capture.
- Connections at once: one. Verified, bench capture.
- Format: UTF-8 text. `&` separates fields or slots, `,` separates values. Verified, bench capture.
- GPS data: heading, speed, altitude, GPS status, and camera warnings. No coordinates in live data. Verified, bench capture.

## Model differences

- **R4.** Name `R4@xx`. No arrows (Inferred from the R4W). Four alert slots. Slow to accept a connection after the other side restarts, up to about 90 seconds (Verified, bench capture). Whether telemetry notifies is Unknown: our notes conflict.
- **R4W.** Name `R4W@xx`. No arrows, direction field is `0` (Verified). Telemetry notifies about once a second. Four slots. Verified, bench capture.
- **R8.** Name `R8@xx`. Front, side, and rear arrows. **Telemetry never notifies, so poll it.** Alerts still notify. Four slots. Verified, bench capture.
- **R8W.** Name `R8W@xx`. Arrows. Telemetry notifies about once a second. Four slots. Verified, bench capture.
- **R9W.** Name `R9W@xx`. Arrows. Telemetry notifies. Eight slots in two groups of four. Verified, bench capture. One signal often shows up in both groups (Inferred), see Quirks.

All tested models share one GATT layout and one message format. Verified, bench capture.

## Finding the detector

- Advertises only in BT Pairing mode, or when already bonded and nothing is connected. An idle unpaired detector is silent. Verified, bench capture. Matches public notes.
- Stops advertising as soon as anything connects, including a phone app in the background. Verified, bench capture.
- Name: `<model>@xx`. The two hex digits are the last byte of the detector's Bluetooth address. Verified on R4, R4W, R8, R8W, R9W, bench capture.
- Address: random static, starting `E0:00:00:00`. Doesn't change across power cycles. Verified, bench capture. The DS1 uses `E0:00:01`.
- No service UUIDs in the advertisement. Filter on name or address. Verified, bench capture.
- Pairing-mode marker: a one-byte manufacturer data field. `00` normally, `01` in BT Pairing mode. Verified on an R8, bench capture.

Example advertisement (synthetic):

```text
02 01 06              flags
02 ff 00              manufacturer data: 00 normal, 01 pairing mode
07 09 52 38 57 40 ?? ??   complete name "R8W@xx"
```

- Bonded R8 quirk: after bonding, an R8 can show up in scans with an all-zero address. Match it to the bond by name suffix. Verified, bench capture.

## Pairing and connecting

1. On the detector: MENU, then BT Pairing, then MENU.
2. Connect and bond. Standard "Just Works" bonding. No PIN, no app-level login. Verified, bench capture.
3. Discover services and subscribe. After bonding, the detector reconnects without pairing mode. Verified, bench capture.

What goes wrong:

- Not in pairing mode: the pairing request is refused with SMP error `0x09` (repeated attempts). Retrying doesn't help. Verified, bench capture.
- Connected but not bonded: Device Information reads work, custom characteristics answer "Insufficient Encryption," and the link drops during discovery. Verified, Mac GATT dump.
- The other side kept an old bond: pairing fails even in pairing mode. Remove the old bond and pair again. Verified, bench capture.
- macOS holds a pairing the detector forgot: connects fail with "Peer removed pairing information." Remove it in System Settings first. Verified, Mac GATT dump.

## GATT

Data service `18424398-7cbc-11e9-8f9e-2a86e4085a59`:

- **Telemetry** `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Read, notify. About once a second. Verified, bench capture.
- **Alerts** `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. Read, notify. Full snapshot on every change. Verified, bench capture.
- **POI** `15005991-b131-3396-014c-664c9867b917`. Read. Binary camera and user-mark records. Verified present, format Unknown on our data.
- **Settings 1** `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`. Read. 240-byte settings table. Verified, bench capture.
- **Settings 2** `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Read. All `ff` on our R8W and R4W. Verified, bench capture.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59`:

- **Command** `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response. `BTreq...` strings. Verified, bench capture.
- **Response** `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify. `RDresp...`, `RDrpt...`, and `BTdn...` replies. Verified, bench capture.

Device Information `0x180A`:

- Model Number `0x2A24`: a Bluetooth module ID starting `WBM0`, not the detector model. Verified, bench capture.
- Firmware Revision `0x2A26`: slash-separated, model first, such as `R8W/NA/NA/NA/NA/<date>/NA/NA`. Verified (first field), bench capture.
- Software Revision `0x2A28`: model first, then versions and a date. Inferred, public notes.
- On the DS1, which shares this layout, `0x2A28` is the running versions and `0x2A26` the versions staged by the last update. Uniden's `0x2A26` has the same mostly-`NA` shape, so it is probably the staged slot too. Inferred, published GPL code. For the running firmware, read `0x2A28`.
- Readable before bonding. Verified, Mac GATT dump.

Other GATT notes:

- Each custom characteristic has a `0x2901` description, but it only says `Data_1` to `Data_5`. Verified, Mac GATT dump.
- The data characteristics also list write without response. Commands only work on `2c86686a`. Writing a command to Settings 1 gets `RDrespNAK`. Inferred, public notes.
- Alert packets with several alerts, and every R9W packet, exceed 20 bytes. Negotiate a larger MTU. Verified, bench capture.

## Framing

- Text, no line endings. Trim stray trailing NULs and spaces. Verified, bench capture.
- Commands: `BTreq` + four-letter code + `:` + arguments. No `\r\n`. Hex arguments uppercase. Verified, bench capture.
- Old line-based commands such as `MUTE\r\n` get `RDrespNAK`. Inferred, public notes.
- Every command gets `RDrespACK` or `RDrespNAK` first, then often a `BTdn...` or `RDrpt...` report. Verified, bench capture.

## Startup sequence

1. Connect and bond.
2. Read `0x2A26`. The first field is the model.
3. Read Settings 1 if you want to match the detector's colors and modes.
4. Subscribe to alerts and telemetry. On an R8, poll telemetry about once a second.
5. Subscribe to Response before sending commands.

## Opcodes

Full list with risk classes in `opcodes.yaml`.

- `BTreqMUTE:1`. Mute current alerts. Reply `RDrespACK`, then `BTdnGDEND:1=1`. Verified on R8W, R4W, R9W, bench capture.
- `BTreqMUTE:0`. Unmute. Reply `RDrespACK`, then `BTdnGDEND:0=1`. Verified, bench capture.
- `BTreqMUTE:4`. Laser jammers to receive only. Reply `RDrespACK`, then `BTdnGDEND:4=1`. Verified on an R4W with jammers, bench capture.
- `BTreqMUTE:3`. Jammers back to their previous mode. Reply `RDrespACK`, then `BTdnGDEND:3=1`. Verified on an R4W, bench capture.
- `BTreqMMEM:1,<f>`. Lock out frequency `<f>`. Reply `RDrespACK`, then `BTdnSDEND:1=1,<f>`. Verified on an R9W, bench capture.
- `BTreqMMEM:0,<f>`. Remove that lockout. Reply `RDrespACK`, then `BTdnSDEND:0=1,<f>`. Verified on an R9W, bench capture.
- `BTreqSETC:<n>=<v>`. Change a setting. Reply `RDrespACK`, then `RDrptSETC`. Verified for settings 1 and 53, bench capture.
- `BTreqGURL` or `BTreqGWURL:`. Firmware update URL. Reply `RDrptDURL:<url>`. Verified on an R8W, bench capture. Listed only as read-only queries a client may meet. The update and Wi-Fi setup flows are out of scope.
- `BTreqGWAP:`. Saved Wi-Fi network name. Reply `RDrptWIAP:<name>`. Verified on an R8W, bench capture. Personal data. Don't log it.
- `BTreqUMRK:1` and `BTreqUMRK:0`. Add or delete a user mark here. Inferred, public notes. Not tested.
- `BTdnGDEND:<cmd>=<1|0>`. Detector reply: command done (`1`) or refused (`0`). Also sent unprompted when jammer mode changes on the detector's buttons. Verified, bench capture.
- `BTdnSDSTR:1`. Seen, meaning Unknown. On the DS1 the same name is a firmware update marker (Inferred, published GPL code). Never send any `BTdn...` string.

## Telemetry

Seven fields separated by `&`:

```text
11.9&0&0,0,0,D&0&4&C&N
```

- 0: supply voltage, volts, one decimal. Verified, bench capture.
- 1: camera warning. `0`, or `SPEEDCAM,<distance>,<limit>`. Format Verified, bench capture. Distance in feet is Inferred, public notes.
- 2: GPS group `heading,speed,altitude,status`. Verified, bench capture.
  - heading: `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, `NW`.
  - speed: whole number. mph with mph selected (Inferred). km/h Unknown.
  - altitude: whole number. Feet is Inferred, public notes.
  - status: `C` with a fix, `D` without. Without a fix the first three are `0,0,0` placeholders. Show "no data," not 0 mph.
- 3: always `0` so far. Unknown. Radenso's published code for the DS1 reads this field as a warning, `OVERSPEED` or `LOWBATT` (Inferred, published GPL code, not seen on a Uniden).
- 4: 0 to 108, rises and falls. Meaning Unknown. On the DS1, which uses the same format, Radenso's published code names this field a scan count (Inferred, published GPL code). Whether Uniden's field 4 is the same is Unknown.
- 5: `C` on R8W, `D` on R4W, `N` on R8, varies. Unknown.
- 6: `N`, `D`, or `B`. Unknown.

Speed and altitude can spike right after status goes from `D` to `C`. Skip the first readings. Inferred, public notes.

No latitude or longitude in telemetry. Verified, bench capture.

## Alert record format

Each alert packet is a full snapshot. Slots are separated by `&`. Empty slot is `0`. Four slots on R4, R4W, R8, R8W, eight on R9W. Verified, bench capture.

```text
1,00,KA,3,33,33.7850,R,1&0&0&0
```

Active slot fields:

- 0: `1` (active). Verified.
- 1: alert ID, two hex digits. `00` radar. `01` laser, or `02` while jammers are jamming. Verified, bench capture.
- 2: band text. `K`, `KA`, `LASER` seen. Verified, bench capture. Compare case-insensitively. Other bands (X, POP, MultaRadar, Gatso) exist per Uniden's product material, but their exact strings are Unknown on our units. Radenso's published code for the DS1, which shares this format, knows `X`, `K`, `KA`, `Laser`, `POP`, `MRCD`, `MRCT`, `GT3`, and `GT4` (Gatso). These are the best candidates (Inferred, published GPL code). Accept unknown text.
- 3: strength bars, 1 to 8. Verified.
- 4: raw signal, finer scale. Up to 159 seen on a strong Ka. Range Verified, units Unknown.
- 5: radar frequency in GHz with four decimals (`34.6760`), or a laser gun number. Verified, bench capture. Gun numbers seen: `1` on an R8W, `16` on an R4W. The full number-to-name table is Unknown from our own evidence.
- 6: direction `F`, `S`, `R`, or `0` for none. Verified. R4 and R4W send `0` even for radar. R8W laser sent `0`. R9W laser carries a direction.
- 7: mute state, see below.
- 8: jammer state. Present on laser slots only when jammers are connected. Verified on an R4W, bench capture.

Mute state (field 7):

- `1`: not muted. Verified.
- `2`: muted by a person (button, app, or display). Verified.
- `3`: mute memory (saved lockout). Verified on an R9W.
- `4`: auto mute memory (learned lockout). Inferred, public notes.
- `5`: seen on an R9W on a returning K signal while the R9W's screen said Mute Memory, with no button pressed. Inferred, decoded drive log from a test app, raw bytes not checked. A manual lockout on the same unit showed `3`. The difference between `3` and `5` is Unknown. Public notes call `5` blocked, which doesn't match what the screen showed.
- `6`: Quiet Ride (low-speed mute). Verified on an R9W.

Jammer state (field 8):

- `0`: armed. Verified on an R4W.
- `-1`: receive only until re-armed. Verified on an R4W.
- Other values: Unknown.

Jammer examples (bench capture on an R4W):

```text
1,02,LASER,5,0,16,0,1,0&0&0&0     jamming, armed
1,01,LASER,5,0,1,0,2,-1&0&0&0     muted, receive only
```

All clear: `0&0&0&0`, or eight zeros on the R9W. Verified. It arrives about two seconds after the last alert frame (Inferred, public notes).

## Mute and lockout

- Pressing mute on the detector sends no command reply. Field 7 changes in the next alert packet. Verified, bench capture.
- Muting an already-muted alert gets `RDrespNAK`. Verified, bench capture.
- Muting a Quiet Ride alert (state 6) is refused with `BTdnGDEND:1=0`. Verified on an R9W.
- Quiet Ride can unmute a hand-muted alert when speed rises. Verified on an R9W.
- A returning locked-out signal reports `1`, then `3` about 0.3 seconds later. Verified on an R9W.
- Lockout frequency `<f>`: take field 5, remove the dot, drop the last digit. `24.1500` becomes `24150`. Verified on an R9W.
- Lockable bands: K lockout Verified, bench capture. X always, Ka and MRCD only with Mute Memory set to X, K, and Ka, GPS on, and no lockout for laser and Gatso are Inferred, manual and detector menu. Only K, Ka, and laser have been seen on our units.
- MRCD lockout encoding: Unknown.
- Lockouts live in the detector. The detector, our display, and the official app agree after a lockout with nothing stored on the phone. Verified, app behavior.
- The public notes report `RDrptMMEM:1=0,<f>` on an R8W where our R9W sent `BTdnSDEND`. Likely firmware or model. Unknown.
- The public notes also report mute replies as `RDrptMUTE` on an R8W, where our units send `BTdnGDEND`. Inferred, public notes.

## Settings

- Settings 1 is a 240-byte table. `ff` means the model lacks that setting. Verified, bench capture.
- `BTreqSETC:<n>=<v>` uses the byte offset as `<n>` for the two settings we tested. Verified.
- The detector doesn't notify menu changes made on its buttons. Re-read Settings 1. Verified, bench capture.

Mapped by one-change diffs:

- Byte 1, sensitivity: `0` Highway, `1` City, `2` Auto, `3` Advanced. Verified on an R8W, all four written and read back.
- Byte 53, display color: `0` Blue, `1` Amber, `5` Red. Verified on an R8W. Other values Unknown.

**Never send these numbers to a Radenso DS1.** On a DS1, index 53 deletes all user marks and index 1 is voice. See `../radenso-ds1/PROTOCOL.md`.

Not mapped yet (menu items exist, offsets Unknown): GPS, Laser Gun ID, Mute Memory option, per-band arrow and band text colors, display mode, scan icon, left display, speed unit, time zone and DST, Dim, R9W direction bars.

A block of Settings 1 holds 16-bit big-endian frequencies in the K band with flag bytes. We think these are the K Block filter ranges. Inferred, bench capture.

## Quirks

- The R4 and R8 sometimes stop answering a read. Bound every read with a timeout and reconnect. Verified, bench capture.
- The raw signal changes constantly, so a steady weak alert can send several packets a second. Verified, bench capture.
- R9W slots: the same signal often appears in both groups, sometimes twice in one group, up to about 1 MHz apart. Inferred, decoded drive logs from a test app, raw packets not yet checked. One group per antenna is Inferred. The R8W doesn't do this (Inferred).
  - Merge narrowly: copies in different groups within 1 MHz in the same packet, or the exact same frequency inside one group. Use the same gun number for laser. Keep the strongest. Real separate K sources close in frequency, such as door openers side by side, must stay separate, so don't merge wider. This rule is our recommendation, not a protocol fact.
  - Copies of one signal can carry different mute states at the same moment (`1` and `5` seen). Inferred, decoded drive log. Which one the detector means is Unknown. Our recommendation: show the merged alert as muted only if every copy is muted.
  - Duplication isn't constant. A weak Ka (strength 1) appeared once as a single slot. Inferred, decoded drive log.
- R9W slots 0 and 4 can carry an empty ninth field (`...,1,`). On the R9W that doesn't mean jammers. Verified, bench capture.
- Slots reorder as strength changes. Match alerts by band and frequency, not slot. Inferred, public notes.
- No clock is sent. A display needs its own clock for Time mode. Verified, bench capture.
- Relays: the official app only lists names whose part before `@` is a known model. It reads settings once on connect and crashed when a relay sent a short settings value. It subscribes faster than Android can queue, so some subscriptions drop. Verified, app behavior.
- Some Android apps pick detectors by address prefix. One app listed only `E0:00:00:00` addresses for Uniden. Verified, app behavior.

## Photo radar and photo enforcement

In scope. Camera database contents are not.

- Camera warning: telemetry field 1 is `SPEEDCAM,<distance>,<limit>` near a known camera. Format Verified, bench capture. Which models send it is not recorded. Distance in feet is Inferred, public notes.
- Photo radar bands in alert slots: MRCD, MRCT, and Gatso exist per Uniden's product material. Their band strings are Unknown on our units. Accept any band text and show it.
- Gatso can't be locked out. Inferred, manual. MRCD lockout encoding is Unknown.
- Red-light camera warnings: the POI records include a red-light type per public notes (Inferred). How a live red-light warning appears in telemetry is Unknown.

## POI characteristic

The only place the detector gives out coordinates. We never publish its contents.

- Reads `00 00` with nothing to report. Inferred, public notes.
- Public notes describe type and length records: `01` speed camera (length `0B`: latitude float32 BE, longitude float32 BE, heading uint16, limit uint8), `02` red-light camera (length `0A`: latitude, longitude, heading), `03` user mark (length `08`: latitude, longitude). Inferred, public notes. Not confirmed on our data.

## Unknowns

- Telemetry fields 3 to 6.
- The raw signal scale.
- km/h speed and altitude units.
- Mute state 4 on our hardware, and what separates state `5` from `3`.
- Band strings for X, POP, MRCD, MRCT, Gatso, and a live red-light camera warning.
- The laser gun number table.
- MRCD lockout encoding.
- `BTdnGDEND` versus `RDrptMUTE` across firmware.
- Most of Settings 1, all of Settings 2.
- POI format on our own data.
- `BTdnSDSTR:1`.
- The original R9.
- Whether the R4 notifies telemetry.

Uniden, R4, R4W, R8, R8W, R9, R9W, and R/TACH are trademarks of Uniden. Not affiliated with or endorsed by Uniden.
