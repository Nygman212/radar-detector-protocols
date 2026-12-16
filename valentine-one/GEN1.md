# Valentine One Gen1 through a V1connection LE

Works in connection with Valentine's ESP Serial Protocol. Valentine One, V1connection, and ESP are trademarks of Valentine Research, Inc. Not affiliated with or endorsed by Valentine Research.

The first-generation Valentine One has no Bluetooth of its own. A V1connection LE module (V1C LE) plugs into it and carries the same ESP packets over Bluetooth LE. Read [the Valentine One Gen2 page](PROTOCOL.md) first. It covers framing, checksums, GATT, and every packet this page shares. This page covers only what is different on a Gen1.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from the published spec or a pattern, not yet confirmed). A heading tagged Verified covers everything under it. Things I don't know yet are in [`../OPEN-QUESTIONS.md`](../OPEN-QUESTIONS.md#valentine-one-gen1-through-a-v1connection-le).

Every hex example on this page was captured from our own Gen1 on 2026-12-16, 10:40 to 11:33 Pacific, parked, with an Android HCI snoop log of Valentine's V1connection app. Every checksum was checked. The V1's serial number is never shown.

## At a glance (Verified)

- Firmware tested: V3.8945.
- Same ESP framing and checksum as the Gen2.
- **Laser never shows in the alert table.** It shows only in the display data. A client that reads alerts only from the table misses every laser alert.
- **The mode shows in the idle bogey digit, not in aux1.** aux1 and aux2 read `00` in every display packet.
- **aux0 bits 4 and 5 say Euro and custom sweeps.** Bit 0 is soft mute, as on the Gen2. Bit 3 was clear while the main display was off.
- **V1connection's unmute button sends `reqMuteOn`.** It never sent `reqMuteOff`, so that app can't unmute. `reqMuteOff` from another client does unmute.
- **A profile write from V1connection sends `reqFactoryDefault` first.**
- **The Gen1 drops requests while busy.** `reqStartAlertData` sent during the start-up burst got only `infV1Busy` and no alert rows. Resend it until the first `43` frame arrives. See Starting alert data.
- **Tell a Gen1 from a Gen2 by `respVersion`, not by the advert name.** The same `V1C-LE-` module sat on both. `V3` was the Gen1 and `V4` the Gen2.
- **An empty `43` table comes often at idle.** Count 0 is the all clear, never an alert.
- **The band bits in display data are shared by every alert.** With K and Ka rows showing, the display lit K and Ka together. Take each radar alert's band from its `43` row.

## Main flow

Connect, ask for the version, start alert data, receive a Ka alert, and mute. Frames from the 2026-12-16 capture. The app sends as device ID 6, so its frames start `AA DA E6`.

```mermaid
sequenceDiagram
    participant P as V1connection (ID 6)
    participant V as V1 Gen1 through V1C LE (ID 0A)
    P->>V: Connect to the V1C LE
    P->>V: AA DA E6 01 01 6C AB, reqVersion
    P->>V: AA DA E6 41 01 AC AB, reqStartAlertData
    V-->>P: AA D6 EA 02 08 V3.8945 05 AB, respVersion
    loop About 15 a second
        V-->>P: AA D8 EA 31 09 ..., display data
    end
    V-->>P: AA D6 EA 43 08 12 87 6D AC BA 82 81 24 AB, Ka 34.669, row 1 of 2
    V-->>P: AA D6 EA 43 08 22 87 6F A4 B4 82 01 A8 AB, Ka 34.671, row 2 of 2
    P->>V: AA DA E6 34 01 9F AB, reqMuteOn
    V-->>P: AA D8 EA 31 09 06 06 FF 82 82 3D 00 00 F2 AB, soft mute on
```

## Finding the module (Verified)

- The module advertised as `V1C-LE-` followed by four hex digits, the last two bytes of its address. Treat them like an address and don't publish yours.
- **Match the name prefix `V1C-LE-` as well as `V1G2`.** A client that only looks for `V1G2`, or only the service UUID, may miss it. Whether the module advertises the ESP service UUID isn't in our capture, question 165. A third-party display found it by the name. Verified.
- **The name doesn't say which V1 is behind it.** The same module ran a Gen2 (`V4.1039`) and the Gen1 (`V3.8945`) the same morning. Send `reqVersion` and label the detector from the reply: `V3` Gen1, `V4` Gen2. Until the reply comes, call it just "V1". Verified for these two units. That every Gen1 starts `V3` is Inferred.
- **Pick the detector, not the first module seen.** If a client supports both a `V1G2` and a `V1C-LE-`, connect the one the user chose. A setting that turns the module on or off with no hint leaves a Gen1 owner with nothing connected. Inferred.
- The same module worked on a V1 Gen2 earlier the same morning.
- Before 10:36 the module never advertised while plugged into the Gen1, with no scan hits for 10 minutes. After it was moved to a Gen2 and back, it advertised and worked on the Gen1. The cause is question 156.

## Starting alert data (Verified)

The Gen1 doesn't queue requests while it's busy. During the start-up burst it answered `infV1Busy` and dropped the request.

```text
10:40:12.527  TX  reqStartAlertData
10:40:12.529  TX  reqVersion
10:40:12.530  TX  reqStartAlertData
10:40:12.531  TX  reqStartAlertData
10:40:12.640  RX  infV1Busy 41
10:40:12.734  RX  infV1Busy 41 01
10:40:12.796  RX  infV1Busy 41 01 41
10:40:12.880  RX  infV1Busy 41 01 41 41
10:40:12.940  RX  respVersion V3.8945. No alert rows
10:40:13.823  TX  reqStartAlertData, the fourth
10:40:13.963  RX  respAlertData, count 0. The stream has started
10:40:14.713  RX  respAlertData, count 0
```

- The `infV1Busy` payload grew by one ID for each request it held: `41`, then `41 01`, then `41 01 41`. That it lists the requests the V1 is still working on is Inferred.
- **Only the fourth `reqStartAlertData` started the rows**, 0.9 s after the busy frames stopped. V1connection happened to send it again. Verified, V3.8945, 2026-12-16 10:40.
- The Gen2 through the same module, 10:38:30, sent its first empty table 0.56 s after the first request, with no busy reply for `41`. Verified.
- **A client must resend `reqStartAlertData` every 1 to 2 s until the first `43` frame arrives.** An empty table counts. The V1 echoes your own request back with your origin, and the echo doesn't count. Inferred, from the drop above. A third-party display that sent it once showed no K or Ka on the Gen1, while laser, which comes from display data, still showed. Verified on the bench. That the dropped request was the cause is Inferred.
- The same applies to other requests in the burst. That display needed 3 tries for `respVersion`. Inferred for the rest: resend any request whose reply you need until it comes.
- **Don't hold up start-up for an optional reply.** V1connection sent no volume request (`37`) to the Gen1, and whether the Gen1 answers one isn't known, question 167. A third-party display held its start-up until a volume reply came, asking every 2 s. On a Gen1 that never answers, it would wait for good. Inferred. Wait only for display data and `respVersion`.

## Who the frames are addressed to

- Display data goes to broadcast (`D8`), as on the Gen2. Verified.
- **Alert table rows went to the requesting app, not to broadcast.** `43` rows were addressed `D6` (ID 6, V1connection) in the first two sessions, and `D4` (ID 4) in the third, though the app still sent as ID 6. The Gen2 sent them to `D8`. Verified as sent. Why the third session used `D4` is question 157. **Accept `43` rows whatever the destination.** Inferred.
- `respVersion` and `respUserBytes` went to `D6`. Verified.
- The V1 echoed the app's own requests back with origin `E6`, as on the Gen2: `reqVersion`, `reqStartAlertData`, `reqChangeMode`, `reqWriteUserBytes`, `reqFactoryDefault`, and the main display requests. Verified. **`reqMuteOn` was never echoed**, 0 of 6. Verified as not seen.

## Message reference

Same layouts as the Gen2 unless a row says otherwise. Offsets count from the `AA`.

| Id | Name | Direction | Captured example |
|---|---|---|---|
| `01` | reqVersion | phone to V1 | `AA DA E6 01 01 6C AB` |
| `41` | reqStartAlertData | phone to V1 | `AA DA E6 41 01 AC AB` |
| `34` | reqMuteOn | phone to V1 | `AA DA E6 34 01 9F AB` |
| `35` | reqMuteOff | phone to V1 | No captured example yet. Sent by a third-party display whose bytes weren't logged |
| `36` | reqChangeMode | phone to V1 | `AA DA E6 36 02 02 A4 AB` |
| `13` | reqWriteUserBytes | phone to V1 | `AA DA E6 13 07 BF FF F7 FF FF FF 36 AB` |
| `14` | reqFactoryDefault | phone to V1 | `AA DA E6 14 01 7F AB` |
| `32`, `33` | reqTurnOffMainDisplay, reqTurnOnMainDisplay | phone to V1 | `AA DA E6 32 01 9D AB` |
| `02` | respVersion | V1 to phone | `AA D6 EA 02 08 56 33 2E 38 39 34 35 05 AB` |
| `12` | respUserBytes | V1 to phone | `AA D6 EA 12 07 BF FF F7 FF FF FF 35 AB` |
| `31` | infDisplayData | V1 to phone | `AA D8 EA 31 09 49 49 FF 21 21 3C 00 00 B5 AB` |
| `43` | respAlertData | V1 to phone | `AA D6 EA 43 08 13 5E 5D AC BD 84 01 71 AB` |

### `02` respVersion (Verified)

```text
AA D6 EA 02 08 56 33 2E 38 39 34 35 05 AB
   D6                                       to ID 6, the app
      EA                                    from the V1
               56 33 2E 38 39 34 35         "V3.8945"
                                    05      checksum
```

The first letter is `V` for the V1, as on the Gen2. A version starting `V3` is a Gen1, `V4` a Gen2. Inferred from our two units.

### `31` infDisplayData (Verified)

Same 8 payload bytes as the Gen2. What differs:

| Offset | Size | Field | On the Gen1 |
|---|---|---|---|
| 5 | 1 | bogey image 1 | at idle, the mode letter. See Mode digits. On laser, `49`, three bars |
| 10 | 1 | aux0 | bit 0 soft mute, bit 3 clear while the main display was off, bit 4 Euro, bit 5 custom sweeps |
| 11 | 1 | aux1 | `00` always. The Gen2's mode bits aren't here |
| 12 | 1 | aux2 | `00` always |

```text
AA D8 EA 31 09 49 49 FF 21 21 3C 00 00 B5 AB
               49 49                           bogey: three bars, laser
                     FF                        full bar graph
                        21 21                  laser 01, front 20
                              3C               aux0: not muted, Euro, custom sweeps
                                 00 00         aux1, aux2
```

More captured display packets:

```text
AA D8 EA 31 09 49 49 FF A1 A1 3D 00 00 B6 AB      laser, front and rear, soft muted
AA D8 EA 31 09 06 06 07 82 82 3D 00 00 FA AB      bogey "1", Ka 02, rear 80, soft muted
AA D8 EA 31 09 5B 5B FF 82 82 3C 00 00 9B AB      bogey "2", Ka from behind, not muted
```

#### Mode digits (Verified)

At idle the bogey digit shows the mode. Read it from bogey image 1 with no band lit.

| Byte | Letter | Mode | Region |
|---|---|---|---|
| `77` | `A` | All Bogeys | USA |
| `18` | `l` | Logic | USA |
| `38` | `L` | Advanced Logic | USA |
| `3E` | `U` | K on | Euro |
| `1C` | `u` | K off | Euro |
| `39` | `C` | K on | Euro with custom sweeps |
| `58` | `c` | K off | Euro with custom sweeps |

```text
AA D8 EA 31 09 77 77 00 00 00 0C 00 00 A0 AB      A, aux0 0C: USA
AA D8 EA 31 09 18 18 00 00 00 0C 00 00 E2 AB      l
AA D8 EA 31 09 38 38 00 00 00 0C 00 00 22 AB      L
AA D8 EA 31 09 3E 3E 00 00 00 1C 00 00 3E AB      U, aux0 1C: Euro
AA D8 EA 31 09 1C 1C 00 00 00 1C 00 00 FA AB      u
AA D8 EA 31 09 39 39 00 00 00 3C 00 00 54 AB      C, aux0 3C: Euro with custom sweeps
AA D8 EA 31 09 58 58 00 00 00 3C 00 00 92 AB      c
```

- The same letters showed whether the mode was changed with a long press on the V1 or from the app.
- The mode letter can flash up during an alert. Seen several times, each within a second of a mute. Don't read it as a bogey count when a band is lit.

#### aux0 (Verified)

| aux0 at idle | Meaning |
|---|---|
| `0C` | USA |
| `1C` | Euro |
| `3C` | Euro with custom sweeps |

Add 1 for soft mute: `3D` is Euro with custom sweeps, soft muted. Bit 4 is Euro and bit 5 is custom sweeps.

- **Bit 3 was clear while the main display was off.** aux0 read `35` in all 51 packets between `reqTurnOffMainDisplay` (10:41:41.26) and `reqTurnOnMainDisplay` (10:41:45.03), and `3D` before and after. Verified as bytes. That bit 3 means main display on is Inferred.
- Bit 2 was set in every packet except 42 right after the V1 powered up, which read `3B`. What bits 1 and 2 mean is open, question 158.

### `43` respAlertData (Verified)

Same 8-byte row as the Gen2, addressed to the requesting app (see Who the frames are addressed to).

```text
AA D6 EA 43 08 13 5E 5D AC BD 84 01 71 AB
   D6                                       to ID 6
               13                           row 1 of 3
                  5E 5D                     0x5E5D = 24157 MHz
                        AC                  front 172
                           BD               rear 189
                              84            K 04, rear 80
                                 01         not priority. Bit 0 set
```

The other two rows of the same table:

```text
AA D6 EA 43 08 23 87 6D 9F C9 82 81 37 AB      row 2 of 3, Ka 34669, rear, priority 80, bit 0 set
AA D6 EA 43 08 33 87 72 9F C6 82 01 C9 AB      row 3 of 3, Ka 34674, rear
```

All clear:

```text
AA D6 EA 43 08 00 00 00 00 00 00 00 B5 AB      count 0
```

- **Count 0 is not an alert.** Empty tables came at idle from about one a second to several a second, during mode changes, and during laser. Verified. Clear your radar list on one. Never show it as an alert with a bogey count of 0.

- **The last byte was `81` on the priority row and `01` on every other row.** Bit 0 was set on every row we saw, with no photo radar source. On the Gen2 bits 0 to 3 are the photo radar type (4.1037 and newer). Ignore them on V3 firmware. Inferred. The reference decoder reads bit 0 here as photo type 1, so don't trust its `photo` field on a Gen1.
- Up to three rows seen: K 24.157 with Ka 34.669 and 34.674.
- Band and arrow bits matched the display data: K front `24`, side `44`, rear `84`, Ka rear `82`.
- **The display data band bits are the union of every alert.** With a K row and two Ka rows, all rear, the display read band images `86 84`: K and Ka lit together, Ka blinking. With laser front and rear on top, it read `A7 06`. Verified, 10:44:31. So a client that takes the band or the arrows from display data can show a K as Ka, or give a radar alert the laser's arrows. Take band, frequency, and arrows for each radar alert from its `43` row, and only laser from display data.
- **No laser row ever came.** During a laser alert from 10:43:15 to 10:44:00 every `43` frame was the all clear above, while the display data showed laser with front and rear arrows. Take laser from the display data on a Gen1.

### `36` reqChangeMode (Verified)

Same layout as the Gen2. What the payload means depends on the region.

| Payload | USA | Euro |
|---|---|---|
| `01` | All Bogeys (`A`) | K on (`U` or `C`) |
| `02` | Logic (`l`) | K off (`u` or `c`) |
| `03` | Advanced Logic (`L`) | not tried |

```text
AA DA E6 36 02 01 A3 AB      All Bogeys, or K on in Euro
AA DA E6 36 02 02 A4 AB      Logic, or K off in Euro
AA DA E6 36 02 03 A5 AB      Advanced Logic
```

- The idle digit changed within the same second each time. The V1 echoed each request.
- **Nothing else shows in between.** After `reqChangeMode 02` at 11:33:05.822, the Gen1 sent `infV1Busy 36` four times and empty tables, and the digit went straight from `39` (`C`) to `58` (`c`) at 11:33:06.425. Verified, 2 of 2 in Euro. Keep showing the last mode letter until a new one comes. Only the seven letters in Mode digits are modes. Ignore any other digit, and every digit while a band is lit.
- **In Euro, `02` turns K off.** A client with USA mode buttons (All Bogeys, Logic, Advanced Logic) must read the region first, from aux0 bit 4, and offer K on and K off instead. Verified, see the table.
- Check the result in the next idle digit. Don't show the new mode before the V1 does. Inferred.

### `13` reqWriteUserBytes and `12` respUserBytes (Verified)

Six user bytes, written whole, as on the Gen2. The V1 echoed the write, and the next `respUserBytes` matched it.

```text
AA D6 EA 12 07 B6 BF F5 FF FF FF EA AB      read at connect
AA DA E6 13 07 BE BF F5 FF FF FF F3 AB      write: byte 0 bit 3 set
AA D6 EA 12 07 BE BF F5 FF FF FF F2 AB      read back, matches
```

- The tester changed the laser setting in the app for that write, and byte 0 bit 3 was the only change. Which value means on is Inferred.
- **Byte 2 bit 1 selects the region**: clear (`F5`) is Euro, set (`F7`) is USA. Verified both ways: `F5` to `F7` switched the idle aux0 from `3C` to `0C`, and `F7` to `F5` brought the Euro letters back.
- Custom sweeps (`C`, `c`) showed only after V1connection wrote its sweep definitions. A profile write without them left the V1 on `U`. Verified.
- The Gen1 bit layout is in Valentine's spec. Inferred. We only checked the bits above.

### `14` reqFactoryDefault (Verified)

V1connection's profile write, in the order it was sent on 2026-12-16 10:57:

```text
AA DA E6 14 01 7F AB                           reqFactoryDefault, 10:57:19.192
AA DA E6 36 02 01 A3 AB                        reqChangeMode 01, 10:57:20.200
AA DA E6 13 07 BF FF F7 FF FF FF 36 AB         reqWriteUserBytes, 10:57:20.363
AA D6 EA 12 07 BF FF F7 FF FF FF 35 AB         respUserBytes, 10:57:20.929
```

- **Risky.** It resets every user setting before the new bytes go in. A client that wants to change one setting should read the six bytes, change the bits, and write them back, with no factory reset. Inferred.
- The bytes went from `BE BF F5` to `BF FF F7`. The tester turned off K rear mute and Euro. That byte 1 bit 6 is K rear mute is Inferred from that narration. Byte 0 bit 0 also changed.

### `32` and `33` main display off and on

The V1 echoed both, 4 s apart, and aux0 bit 3 was clear in between. Verified. What the V1's own display did wasn't recorded.

## Mute (Verified)

- **The V1's button** set soft mute (aux0 bit 0) about 1 s after a Ka alert started, when pressed.
- **`reqMuteOn`** set soft mute within 0.25 s: sent 10:44:39.639, `3D` at 10:44:39.884.
- **Soft mute clears by itself** 10 to 15 s after the last alert ends. Seen: alerts ended 10:44:41.0, aux0 `3D` to `3C` at 10:44:51.7.
- A mute held across K to Ka changes until every alert cleared. The next alert, a laser, came in unmuted.
- With K showing and a new Ka bogey arriving, soft mute went off and on again within a second (10:44:21).
- **V1connection's unmute sends `reqMuteOn`.** Six mute frames from the app, every one `34`, none `35`. So V1connection can't unmute a Gen1. A third-party display's `reqMuteOff` did unmute a Ka: soft mute 1 at 10:51:33, `reqMuteOff` at 10:51:35, soft mute 0 at 10:51:36. That display's log has the result, not the bytes.
- The V1's button didn't unmute during these alerts either, as on the Gen2.
- No lockouts in the detector, as on the Gen2. Inferred.

## What the app sends at start up (Verified)

`reqVersion`, `reqSerialNumber`, `reqUserBytes`, the sweep section and sweep definition requests, a status request, and `reqStartAlertData`. The V1 answered the serial number request. Never publish a serial number.

## Common client mistakes

Each of these was found in a real third-party client in 2026-12. The fix is on this page.

- **Sending `reqStartAlertData` once.** The Gen1 drops it while busy, and no radar alert ever shows. Resend until the first `43`. See Starting alert data.
- **Building alerts only from `43` rows.** No laser row ever comes. Take laser from display data.
- **Taking radar band or arrows from display data.** The bits are the union of every alert. Use the `43` row.
- **Reading the mode from aux1.** aux1 is `00`. Read the idle digit.
- **Reading photo radar type from the `43` flags.** Bit 0 is set on every Gen1 row. Ignore bits 0 to 3 below version 4.1037.
- **Treating an empty table as an alert.** Count 0 is the all clear.
- **USA mode buttons in Euro.** `02` turns K off. See `36` reqChangeMode.
- **Waiting for a reply the Gen1 may not send**, such as the volume. See Starting alert data.
- **Labelling every V1 behind a V1C LE as a Gen2.** Use `respVersion`.
- **Reading mute only from the MUTE LED bit.** Read aux0 bit 0 too. The Gen1 set aux0 bit 0 for every mute we logged.

## Quirks

- `infV1Busy` frames came often right after a burst of requests. A request sent during them can be dropped, not queued. Verified for `reqStartAlertData`, see Starting alert data.
- The reference decoder handles every frame on this page. Its `photo` field is wrong for Gen1 alert rows, see `43` respAlertData.
