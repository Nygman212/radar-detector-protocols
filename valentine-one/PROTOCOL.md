# Valentine One Gen2

Works in connection with Valentine's ESP Serial Protocol. Valentine One, V1 Gen2, and ESP are trademarks of Valentine Research, Inc. Not affiliated with or endorsed by Valentine Research.

Valentine Research publishes the protocol. **Read the official documents first.** This page doesn't replace them. It explains how the pieces fit and what has been confirmed on a real V1 Gen2. It doesn't reproduce the spec's tables or diagrams.

- ESP Specification, revision 3.016: https://github.com/ValentineResearch/AndroidESPLibrary2/tree/master/Specification
- ESP Bluetooth Addendum, revision 4: same folder.
- Valentine's ESP libraries (MIT): https://github.com/ValentineResearch/AndroidESPLibrary2 and https://github.com/ValentineResearch/iOSESPLibrary

The ESP documents carry Valentine's own license. You accept it when you use them.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from the published spec, not yet confirmed on a V1 Gen2). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

## At a glance (Verified)

- Firmware tested: V4.1039.
- Bluetooth LE, built in. No pairing. One connection at a time.
- ESP binary frames with a checksum.
- About 15 display packets a second when idle.
- No GPS, no Wi-Fi, no stored lockouts. Apps do GPS lockouts with the phone's GPS.

## Finding the detector

- Name starts `V1G2` followed by per-unit characters. Verified.
- Advertises service `92a0aff4-9e05-11e2-aa59-f23c91aec05e`. Filter on it. Verified.
- Fixed public address. Verified.
- Doesn't advertise while an app is connected. Close phone apps before testing. Verified.
- Older dongles for first-generation V1s advertise as `V1connection` or `V1C`. Inferred.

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
- Ignore frames whose origin is your own ID. Echoes are expected. Inferred.

## Packets

See the spec for the full set. Full list with risk classes in `opcodes.yaml`.

Verified:

- `0x01` reqVersion. From ID 4: `AA DA E4 01 01 6A AB`.
- `0x02` respVersion. ASCII, such as `V4.1039`. The first letter says which device answered.
- `0x31` infDisplayData. Streams continuously.
- `0x34` reqMuteOn. `AA DA E4 34 01 9D AB`.
- `0x35` reqMuteOff. `AA DA E4 35 01 9E AB`.
- `0x36` reqChangeMode, payload 1, 2, or 3 (All Bogeys, Logic, Advanced Logic). Logic: `AA DA E4 36 02 02 A2 AB`.
- `0x41` reqStartAlertData. `AA DA E4 41 01 AA AB`.
- `0x43` respAlertData. One alert table row per packet.

Inferred, from the spec:

- `0x42` reqStopAlertData.
- `0x11` reqUserBytes, `0x12` reply, `0x13` reqWriteUserBytes. User byte writes passed through from a phone app worked. Verified.
- `0x62` reqBatteryVoltage, `0x63` reply.
- `0x03` and `0x04`, serial number request and reply. Never publish yours.
- `0x32` and `0x33`, main display off and on.
- `0x37` to `0x3D`, volume.

## Display data, 0x31 (Verified)

Eight payload bytes:

- Bytes 0 and 1: bogey counter, two 7-segment images. Bits 0 to 6 are segments a to g, bit 7 the decimal point. When the images differ, that part blinks. Draw segments as sent. The V1 uses this digit for letters too.
- Byte 2: signal bar graph, one bit per LED.
- Bytes 3 and 4: band and arrow images. Laser `01`, Ka `02`, K `04`, X `08`, front `20`, side `40`, rear `80`. **Bit 4 (`10`) is the MUTE LED in this byte.**
- Byte 5 (aux0): bit 0 is soft mute (button or ESP request).
- Byte 6 (aux1): bits 2 and 3 give sweep mode: 1 All Bogeys, 2 Logic, 3 Advanced Logic.
- Byte 7 (aux2): volumes on newer firmware. Inferred.

Example: idle in Logic, the bogey image is `0x98` (segments d, e, and the decimal point).

## Alert records, 0x43 (Verified)

Seven payload bytes per row:

- Byte 0: high nibble is this row's number, low nibble is the total. Count 0 means no alerts.
- Bytes 1 and 2: frequency in MHz, big-endian.
- Byte 3: front signal, 0 to 255.
- Byte 4: rear signal, 0 to 255.
- Byte 5: band and direction bits, same values as the display image above (Ku is `10` here).
- Byte 6: bit 7 priority, bit 6 junk (firmware 4.1032 and newer). Bits 0 to 3 are a photo radar type on 4.1037 and newer, 0 when not photo. Inferred for bits 0 to 3.

Photo radar types per the spec: MRCT, DriveSafe 3D, DriveSafe 3DHD, Redflex Halo, Redflex NK7, Ekin, and Gatso RT4 (4.1039). They show as K band in the band bits. Each must be turned on in the user bytes. Inferred.

Synthetic example, one Ka alert at 34.700 GHz, front, priority:

```text
AA D8 EA 43 08  11  87 8C  B0  20  22  80  4D AB
```

All clear:

```text
AA D8 EA 43 08  00 00 00 00 00 00 00  B7 AB
```

Rules for a display (Verified):

- Replace the table only when the last row arrives. Never show half a table.
- Show the priority row first.
- On laser, the row's frequency field is nonzero (3012 seen). Don't show it as a frequency.
- Laser can light in the display image before a laser row appears. Show laser from either source.

## Mute

- `reqMuteOn` mutes like the V1's button until the V1 stops tracking the current alerts. Verified.
- `reqMuteOff` unmutes. Verified. On 4.1031 and newer it also overrides Logic muting, and on 4.1039 it pauses Auto Mute for current alerts. Inferred.
- The V1's own button mutes but never unmutes. Verified.
- **Mute needs two bits.** Soft mute is aux0 bit 0. Automatic mutes (rear mute, K muting) only light the MUTE LED, bit 4 of the band image. Read both, or an auto-muted alert looks unmuted. Verified.
- Mute source bits in aux1 changed meaning in 4.1039. Check the spec against the firmware version. Inferred.
- No lockouts in the detector. Apps do them. Verified.

## Settings (Inferred)

- Six user bytes. Read all six, change only the bits you mean, write all six back.
- The Gen2 layout differs from the first-generation V1. Use the spec's appendix for your firmware.
- Custom frequency ranges exist. Writing a range doesn't enable the feature, the user setting does.

## Quirks

- The V1 may answer busy, not processed, unsupported, or data error. Wait for the next display packet and retry once. Inferred.
- A phone app with its own low-speed muting can re-mute an alert you just unmuted through a relay. That's the app. Verified.
- A relay that forwards raw bytes both ways works with a common V1 app, including settings changes. Verified.
- On an ESP32, turning Wi-Fi on and off at boot made the V1 link go silent minutes later. That's an ESP32 coexistence issue, not the V1. Verified.
