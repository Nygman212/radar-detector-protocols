# Valentine One Gen2

Works in connection with Valentine's ESP Serial Protocol. Valentine One, V1 Gen2, and ESP are trademarks of Valentine Research, Inc. Not affiliated with or endorsed by Valentine Research.

Valentine Research publishes the protocol. **Read the official documents first.** This page doesn't replace them. It explains how the pieces fit and what has been confirmed on a real V1 Gen2. It doesn't reproduce the spec's tables or diagrams. The byte tables here describe only what we saw on a real V1 Gen2, in our own words.

- ESP Specification, revision 3.016: https://github.com/ValentineResearch/AndroidESPLibrary2/tree/master/Specification
- ESP Bluetooth Addendum, revision 4: same folder.
- Valentine's ESP libraries (MIT): https://github.com/ValentineResearch/AndroidESPLibrary2 and https://github.com/ValentineResearch/iOSESPLibrary

The ESP documents carry Valentine's own license. You accept it when you use them.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from the published spec, not yet confirmed on a V1 Gen2). A fact tied to a specific page of the spec, with a link to that page, is tagged **Documented by the manufacturer**. A heading tagged Verified covers everything under it. Things I don't know yet are in `../OPEN-QUESTIONS.md`.

Every hex example on this page was captured from a real V1 Gen2. The spec's own examples aren't used.

Reference code: [`../clients/valentine-one/`](../clients/valentine-one/client.py). Test vectors: [`../test-vectors/valentine-one.yaml`](../test-vectors/valentine-one.yaml).

## At a glance (Verified)

- Firmware tested: V4.1039.
- Bluetooth LE, built in. No pairing. One connection at a time.
- ESP binary frames with a checksum.
- About 15 display packets a second when idle.
- No GPS, no Wi-Fi, no stored lockouts. Apps do GPS lockouts with the phone's GPS.

## Main flow

Connect, subscribe, start alert data, receive an alert, and mute. Frames from a third-party display's logs: the connect from `display-v1d.txt` lines 9 to 30, the alert and mute from `display-v1c.txt` lines 176 to 259. The mute request's bytes weren't logged.

```mermaid
sequenceDiagram
    participant P as Phone or display (ID 4)
    participant V as V1 Gen2 (ID 0A)
    P->>V: Connect, discover 92a0aff4. No pairing
    P->>V: Write 01 00 to the V1out short CCCD, with response
    V-->>P: AA D8 EA 31 09 98 98 00 00 00 2C C8 33 FD AB, display, idle
    P->>V: AA DA E4 01 01 6A AB, reqVersion
    V-->>P: AA DA E4 01 01 6A AB, your request echoed
    V-->>P: AA D4 EA 02 08 V4.1039 F7 AB, respVersion
    P->>V: AA DA E4 41 01 AA AB, reqStartAlertData
    V-->>P: AA DA E4 41 01 AA AB, echoed
    loop About 15 a second
        V-->>P: AA D8 EA 31 09 ..., display data
    end
    V-->>P: AA D8 EA 43 08 11 87 75 A5 B1 42 80 DC AB, Ka 34.677, row 1 of 1
    P->>V: reqMuteOn (34), bytes not logged
    V-->>P: AA D8 EA 31 09 06 06 3F 92 92 AD E8 33 DD AB, MUTE LED and soft mute on
```

## Finding the detector

- Name starts `V1G2` followed by per-unit characters. Verified.
- Advertises service `92a0aff4-9e05-11e2-aa59-f23c91aec05e`. Filter on it. Verified.
- Fixed public address. Verified.
- Doesn't advertise while an app is connected. Close phone apps before testing. Verified.
- A first-generation V1 needs a plug-in module. Ours, a V1connection LE, advertised as `V1C-LE-` and four hex digits. Verified. See [the Gen1 page](GEN1.md) for how a Gen1 differs.

## Pairing and connecting (Verified)

1. Scan for the service UUID.
2. Connect. No bonding.
3. Discover the four characteristics below.
4. Subscribe to V1out short, **then also write `01 00` to its CCCD (`0x2902`) with a write response.** Without the explicit write, an ESP32 client got no notifications.
5. Send `reqVersion`, then `reqStartAlertData`.

A healthy idle V1 sends display packets many times a second. Silence means a setup problem.

## GATT

Service `92a0aff4-9e05-11e2-aa59-f23c91aec05e`:

- **V1out short** `92a0b2ce-9e05-11e2-aa59-f23c91aec05e`. Notify. Packets up to 20 bytes. Verified.
- **V1out long** `92a0b4e0-9e05-11e2-aa59-f23c91aec05e`. Notify. Longer packets in chunks. Inferred.
- **ClientOut short** `92a0b6d4-9e05-11e2-aa59-f23c91aec05e`. Write without response. Verified.
- **ClientOut long** `92a0b8d2-9e05-11e2-aa59-f23c91aec05e`. Write, in chunks. Inferred.

Some older notes give the short notify UUID as `92a0b2d4...`. That's a typo. Use `92a0b2ce`.

Long packets go in chunks of up to 20 bytes with a chunk number and count in the first byte. See the Bluetooth Addendum. Everything a display needs fits in short packets. Inferred.

## Framing (Verified)

```text
AA  dest  origin  id  len  payload...  checksum  AB
```

- `AA` starts, `AB` ends.
- `dest` is `0xD0` plus a device ID, `origin` is `0xE0` plus a device ID.
- `len` counts the payload plus the checksum byte.
- Checksum: low 8 bits of the sum of every byte from `AA` through the last payload byte.
- Payload bytes can be `AA`. Accept a frame only when length, checksum, and `AB` all agree, otherwise drop one byte and resync.
- Device IDs: the V1 is `0x0A`, `0x08` is broadcast, 3, 4, and 5 are for third-party devices. Inferred. A client sending as ID 4 starts its frames `AA DA E4`. Verified.
- Ignore frames whose origin is your own ID. The V1 echoed `reqVersion` and `reqStartAlertData` back on V1out short. Verified.

## Message reference

See the spec for the full packet set. Full list with risk classes in `opcodes.yaml`. The entries below cover what has been seen on a real V1 Gen2, described in our own words. Offsets count from the `AA`. Every packet is `AA`, `dest`, `origin`, `id`, `len`, payload, checksum, `AB`. See Framing.

Every hex example below comes from a third-party display's logs of a real V1 Gen2 on firmware V4.1039, with checksums checked. Source lines are in [`../test-vectors/valentine-one.yaml`](../test-vectors/valentine-one.yaml). Reference code: [`../clients/valentine-one/`](../clients/valentine-one/client.py).

| Id | Name | Direction | Captured example |
|---|---|---|---|
| `01` | reqVersion | phone to V1 | `AA DA E4 01 01 6A AB` |
| `41` | reqStartAlertData | phone to V1 | `AA DA E4 41 01 AA AB` |
| `42` | reqStopAlertData | phone to V1 | No captured example yet |
| `34`, `35` | reqMuteOn, reqMuteOff | phone to V1 | No captured example yet |
| `36` | reqChangeMode | phone to V1 | No captured example yet |
| `11`, `13` | reqUserBytes, reqWriteUserBytes | phone to V1 | No captured example yet |
| `62` | reqBatteryVoltage | phone to V1 | No captured example yet |
| `02` | respVersion | V1 to phone | `AA D4 EA 02 08 56 34 2E 31 30 33 39 F7 AB` |
| `31` | infDisplayData | V1 to phone | `AA D8 EA 31 09 98 98 00 00 00 2C C8 33 FD AB` |
| `43` | respAlertData | V1 to phone | `AA D8 EA 43 08 11 87 75 A5 B1 42 80 DC AB` |
| `12` | respUserBytes | V1 to phone | No captured example yet |
| `63` | respBatteryVoltage | V1 to phone | No captured example yet |
| `04` | respSerialNumber | V1 to phone | never published |

### Phone to V1

All requests go to ClientOut short `92a0b6d4`, write without response. From ID 4 they start `AA DA E4`.

#### `01` reqVersion (Verified)

Phone to V1. Reply: `02` respVersion. The V1 also echoes the request on V1out short.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `AA` |
| 1 | 1 | dest | `DA`, the V1 (`D0` + `0A`) |
| 2 | 1 | origin | `E4`, you as ID 4 (`E0` + `04`) |
| 3 | 1 | id | `01` |
| 4 | 1 | len | `01`, the checksum only |
| 5 | 1 | checksum | low 8 bits of the sum of bytes 0 to 4 |
| 6 | 1 | end | `AB` |

```text
AA DA E4 01 01 6A AB
   DA              to the V1
      E4           from ID 4
         01        reqVersion
            01     len: no payload, one checksum byte
               6A  AA + DA + E4 + 01 + 01 = 0x26A, low byte 6A. Echoed by the V1
```

#### `41` reqStartAlertData (Verified)

Phone to V1. Starts the `43` alert rows. Same layout as `01`.

- **Resend it until the first `43` frame arrives.** An empty table counts, your own echo doesn't. A Gen1 dropped it while busy and sent no rows at all until a later request. Verified on the Gen1, see [Starting alert data](GEN1.md#starting-alert-data-verified). The Gen2 started on the first request in our logs.

```text
AA DA E4 41 01 AA AB
         41        reqStartAlertData
               AA  checksum. A payload or checksum byte can be AA, so don't resync on it
```

#### `34` reqMuteOn, `35` reqMuteOff (Verified)

Phone to V1. No payload. Same layout as `01`, with id `34` or `35`. The result shows in display data, see Mute.

No captured example yet. The display that made these logs sent both many times but didn't log the bytes, and the V1 didn't echo them in the logs.

#### `36` reqChangeMode (Verified)

Phone to V1. Payload one byte: `1` All Bogeys, `2` Logic, `3` Advanced Logic, **in USA mode only.**

- **In Euro the same payloads mean something else.** On the Gen1, `01` is K on and `02` is K off. Verified, see [the Gen1 page](GEN1.md#36-reqchangemode-verified). The Gen2 has the same Euro mode in the spec, Inferred. A client that sends `02` for "Logic" in Euro turns K off. Read the region first and don't offer USA modes in Euro.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 3 | 1 | id | `36` |
| 4 | 1 | len | `02` |
| 5 | 1 | mode | `01`, `02`, or `03` |

No captured example yet.

#### Other requests (Inferred, from the spec)

`42` reqStopAlertData, `11` reqUserBytes, `13` reqWriteUserBytes, `62` reqBatteryVoltage, `03` serial number request, `32` and `33` main display off and on, `37` to `3D` volume. No captured example yet. User byte writes passed through from a phone app worked. Verified.

### V1 to phone

All on V1out short `92a0b2ce`, notify.

#### Request echo (Verified)

The V1 sends your own request back on V1out short, with your origin. Seen for `01` and `41`. Ignore frames whose origin is your own ID.

```text
AA DA E4 01 01 6A AB      your reqVersion, 0 ms before the respVersion
```

#### `02` respVersion (Verified)

V1 to phone, after `01`, addressed to you.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 1 | 1 | dest | `D4`, ID 4 |
| 2 | 1 | origin | `EA`, the V1 |
| 3 | 1 | id | `02` |
| 4 | 1 | len | `08` |
| 5 | 7 | version | ASCII. The first letter says which device answered, `V` for the V1 |
| 12 | 1 | checksum | |

```text
AA D4 EA 02 08 56 34 2E 31 30 33 39 F7 AB
   D4                                       to ID 4
      EA                                    from the V1
         02                                 respVersion
            08                              7 payload bytes + checksum
               56 34 2E 31 30 33 39         "V4.1039"
                                    F7      checksum
```

#### `31` infDisplayData (Verified)

V1 to phone, about 15 a second whether or not anyone asked, to broadcast (`D8`). Silence means a setup problem.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 1 | 1 | dest | `D8`, broadcast |
| 3 | 1 | id | `31` |
| 4 | 1 | len | `09` |
| 5 | 1 | bogey image 1 | 7-segment image. Bits 0 to 6 are segments a to g, bit 7 the decimal point |
| 6 | 1 | bogey image 2 | when it differs from image 1, that part blinks |
| 7 | 1 | bar graph | one bit per LED |
| 8 | 1 | band image 1 | laser `01`, Ka `02`, K `04`, X `08`, **MUTE LED `10`**, front `20`, side `40`, rear `80` |
| 9 | 1 | band image 2 | blinking parts differ from image 1 |
| 10 | 1 | aux0 | bit 0 soft mute (button or ESP request) |
| 11 | 1 | aux1 | bits 2 and 3: `1` All Bogeys, `2` Logic, `3` Advanced Logic. `00` on a Gen1, which shows the mode in the idle bogey digit, see [the Gen1 page](GEN1.md#mode-digits-verified) |
| 12 | 1 | aux2 | volumes on newer firmware. Inferred |
| 13 | 1 | checksum | |

```text
AA D8 EA 31 09 98 98 00 00 00 2C C8 33 FD AB
               98 98                           bogey: segments d, e, and the decimal point, steady
                     00                        no bars
                        00 00                  no band, no arrow, MUTE LED off
                              2C               aux0 bit 0 clear: not soft muted
                                 C8            aux1 bits 2 and 3 = 2: Logic
                                    33         aux2
                                       FD      checksum. Idle
```

Alerting and muted:

```text
AA D8 EA 31 09 06 06 3F 92 92 AD E8 33 DD AB
               06 06                           bogey: segments b and c, "1"
                     3F                        six bars
                        92 92                  Ka 02, MUTE LED 10, rear 80
                              AD               aux0 bit 0 set: soft muted
```

More captured display packets:

```text
AA D8 EA 31 09 49 49 3F 21 21 AC C8 33 60 AB      laser 01, front 20, not muted
AA D8 EA 31 09 06 06 3F 94 94 AD CA 33 C3 AB      K 04, MUTE LED, rear, soft muted
AA D8 EA 31 09 66 66 1F 62 42 AC C8 33 DC AB      bogey "4". Front arrow blinking (62 then 42)
```

#### `43` respAlertData (Verified)

V1 to phone, after `41`, one alert table row per packet.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 1 | 1 | dest | `D8`, broadcast |
| 3 | 1 | id | `43` |
| 4 | 1 | len | `08` |
| 5 | 1 | index and count | high nibble this row's number, low nibble the total. Count 0: no alerts |
| 6 | 2 | frequency | MHz, big-endian. Nonzero on laser too |
| 8 | 1 | front | front signal, 0 to 255 |
| 9 | 1 | rear | rear signal, 0 to 255 |
| 10 | 1 | band and direction | as the display image, but `10` is Ku here |
| 11 | 1 | flags | bit 7 priority, bit 6 junk (4.1032 and newer). Bits 0 to 3 photo radar type (4.1037 and newer), Inferred. **Ignore bits 0 to 3 on older firmware:** a Gen1 sets bit 0 on every row, Verified |
| 12 | 1 | checksum | |

```text
AA D8 EA 43 08 11 87 75 A5 B1 42 80 DC AB
               11                           row 1 of 1
                  87 75                     0x8775 = 34677 MHz
                        A5                  front 165
                           B1               rear 177
                              42            Ka 02, side 40
                                 80         priority
                                    DC      checksum
```

All clear:

```text
AA D8 EA 43 08 00 00 00 00 00 00 00 B7 AB
               00                           count 0: no alerts
```

More captured rows:

```text
AA D8 EA 43 08 11 5E 57 B6 B6 84 80 ED AB      K 24151 MHz, rear, priority
AA D8 EA 43 08 11 0B C4 B1 01 21 80 EA AB      laser, front. Frequency field 0x0BC4 = 3012
AA D8 EA 43 08 14 87 74 A1 95 42 00 3E AB      row 1 of 4, Ka 34676 MHz, side
AA D8 EA 43 08 12 5E 57 01 01 44 00 C4 AB      row 1 of 2, weak K 24151 MHz, side
```

A four-row table as the display logged the payloads (`display-v1c.txt` lines 118 to 121). Only the payloads were logged, not whole packets:

```text
14 87 74 A7 9A 42 00      row 1 of 4, Ka 34676
24 87 63 01 01 22 00      row 2 of 4, Ka 34659, weak, front
34 87 72 A7 A3 42 00      row 3 of 4, Ka 34674
44 87 75 AA 93 22 80      row 4 of 4, Ka 34677, front, priority
```

Rules for a display (Verified):

- Replace the table only when the last row arrives. Never show half a table.
- Show the priority row first.
- On laser, the row's frequency field is nonzero (3012 seen). Don't show it as a frequency.
- Laser can light in the display image before a laser row appears. Show laser from either source. A Gen1 never sends a laser row at all, see [the Gen1 page](GEN1.md).
- Count 0 is the all clear, not an alert.
- Take each radar alert's band and arrows from its row. The display's band bits are the union of every alert. Verified on the Gen1.

Photo radar types per the spec: MRCT, DriveSafe 3D, DriveSafe 3DHD, Redflex Halo, Redflex NK7, Ekin, and Gatso RT4 (4.1039). They show as K band in the band bits. Each must be turned on in the user bytes. Inferred.

#### Other replies (Inferred, from the spec)

`12` respUserBytes, `63` respBatteryVoltage, `04` serial number reply. No captured example yet. The display sent `62` thousands of times and logged no `63`. Never publish a serial number.

**`63` respBatteryVoltage scale.** Two payload bytes: whole volts, then tenths. Volts = first byte + second byte / 10. The worked example on [page 39 of ESP 3.016](https://github.com/ValentineResearch/AndroidESPLibrary2/blob/50fe7ba105b10adc69f29ac74053a17e3066c6e4/Specification/ESP%20Specification%203_016.pdf#page=39) only fits tenths. Documented by the manufacturer. Whether a V1 Gen2 reading matches a meter is still open, question 97.

## Mute

- `reqMuteOn` mutes like the V1's button until the V1 stops tracking the current alerts. Verified.
- `reqMuteOff` unmutes. Verified.
- **Logic and Auto Mute end differently** after `reqMuteOff` on 4.1039 and newer. A Logic mute stays overridden until the V1 stops tracking every alert. Auto Mute stays off only until a new alert is found or tracking ends, so it can resume sooner. For 4.1031 to 4.1038 the spec describes only the Logic override. [Page 30 of ESP 3.016](https://github.com/ValentineResearch/AndroidESPLibrary2/blob/50fe7ba105b10adc69f29ac74053a17e3066c6e4/Specification/ESP%20Specification%203_016.pdf#page=30) gives both end conditions. Documented by the manufacturer. Our test unit runs 4.1039. How it behaves with an overlapping alert hasn't been captured, question 95.
- The V1's own button mutes but never unmutes. Verified.
- **Mute needs two bits.** Soft mute is aux0 bit 0. Automatic mutes (rear mute, K muting) only light the MUTE LED, bit 4 of the band image. Read both, or an auto-muted alert looks unmuted. Verified.
- Mute source bits in aux1 changed meaning in 4.1039. Check the spec against the firmware version. Inferred.
- No lockouts in the detector. Apps do them. Verified.

## Settings (Inferred)

- Six user bytes. Read all six, change only the bits you mean, write all six back.
- The Gen2 layout differs from the first-generation V1. Use the spec's appendix for your firmware.
- Custom frequency ranges exist. Writing a range doesn't enable the feature, the user setting does.

## Quirks

- The V1 may answer busy, not processed, unsupported, or data error. Inferred. A busy Gen1 dropped `reqStartAlertData`, and it needed several tries. Verified. Resend a request until its reply comes, not just once, and space the tries 1 to 2 s apart.
- A phone app with its own low-speed muting can re-mute an alert you just unmuted through a relay. That's the app. Verified.
- A relay that forwards raw bytes both ways works with a common V1 app, including settings changes. Verified.
- On an ESP32, turning Wi-Fi on and off at boot made the V1 link go silent minutes later. That's an ESP32 coexistence issue, not the V1. Verified.
