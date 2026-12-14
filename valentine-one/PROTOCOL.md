# Valentine One Gen2

Works in connection with Valentine's ESP Serial Protocol. Valentine One, V1 Gen2, and ESP are trademarks of Valentine Research, Inc. Not affiliated with or endorsed by Valentine Research.

Valentine Research publishes the protocol. **Read the official documents first.** This page doesn't replace them. It explains how the pieces fit and what we verified on our own V1 Gen2. It doesn't reproduce the spec's tables or diagrams.

- ESP Specification, revision 3.016: https://github.com/ValentineResearch/AndroidESPLibrary2/tree/master/Specification
- ESP Bluetooth Addendum, revision 4: same folder.
- Valentine's ESP libraries (MIT): https://github.com/ValentineResearch/AndroidESPLibrary2 and https://github.com/ValentineResearch/iOSESPLibrary

The ESP documents carry Valentine's own license. You accept it when you use them.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

## At a glance

- Firmware on our unit: V4.1039. Verified, bench capture.
- Link: Bluetooth LE, built in. Verified, bench capture.
- Pairing: none. Connect and go. Verified, bench capture.
- Connections at once: one. Verified, bench capture.
- Protocol: ESP binary frames with a checksum. Verified, bench capture.
- Idle data rate: about 15 display packets a second. Verified, bench capture.
- GPS, Wi-Fi, stored lockouts: none. Apps do GPS lockouts with the phone's GPS. Verified by absence, bench capture.

## Finding the detector

- Name starts `V1G2` followed by per-unit characters. Verified, bench capture.
- Advertises service `92a0aff4-9e05-11e2-aa59-f23c91aec05e`. Filter on it. Verified, bench capture.
- Fixed public address. Verified, bench capture.
- Older dongles for first-generation V1s advertise as `V1connection` or `V1C`. Inferred, published spec.
- Doesn't advertise while an app is connected. Close phone apps before testing. Verified, bench capture.

## Pairing and connecting

1. Scan for the service UUID.
2. Connect. No bonding.
3. Discover the four characteristics below.
4. Subscribe to V1out short, **then also write `01 00` to its CCCD (`0x2902`) with a write response.** Verified, bench capture. Without the explicit write, our ESP32 got no notifications.
5. Send `reqVersion`, then `reqStartAlertData`.

A healthy idle V1 sends display packets many times a second. Verified, bench capture. Silence means a setup problem.

## GATT

Service `92a0aff4-9e05-11e2-aa59-f23c91aec05e`:

- **V1out short** `92a0b2ce-9e05-11e2-aa59-f23c91aec05e`. Notify. Packets up to 20 bytes. Verified, bench capture.
- **V1out long** `92a0b4e0-9e05-11e2-aa59-f23c91aec05e`. Notify. Longer packets in chunks. Inferred, published spec.
- **ClientOut short** `92a0b6d4-9e05-11e2-aa59-f23c91aec05e`. Write without response. Verified, bench capture.
- **ClientOut long** `92a0b8d2-9e05-11e2-aa59-f23c91aec05e`. Write, in chunks. Inferred, published spec.

Some older notes give the short notify UUID as `92a0b2d4...`. That's a typo. Use `92a0b2ce`.

Long packets go in chunks of up to 20 bytes with a chunk number and count in the first byte. See the Bluetooth Addendum. Everything we've needed fits in short packets. Inferred, published spec.

## Framing

```text
AA  dest  origin  id  len  payload...  checksum  AB
```

- `AA` starts, `AB` ends. Verified, bench capture.
- `dest` is `0xD0` plus a device ID, `origin` is `0xE0` plus a device ID. Verified, bench capture.
- `len` counts the payload plus the checksum byte. Verified, bench capture.
- Checksum: low 8 bits of the sum of every byte from `AA` through the last payload byte. Verified, bench capture.
- Device IDs: the V1 is `0x0A`. `0x08` is broadcast. IDs 3, 4, and 5 are for third-party devices. Inferred, published spec. Our display sends as ID 4, so its frames start `AA DA E4`. Verified, bench capture.
- Payload bytes can be `AA`. Accept a frame only when length, checksum, and `AB` all agree, otherwise drop one byte and resync. Verified, bench capture.
- Ignore frames whose origin is your own ID. Echoes are expected per the addendum. Inferred, published spec.

## Opcodes

Packet IDs our display uses. See the spec for the full set. Full list with risk classes in `opcodes.yaml`.

- `0x01` reqVersion. Example from ID 4: `AA DA E4 01 01 6A AB`. Verified, bench capture.
- `0x02` respVersion. ASCII, such as `V4.1039`. First letter says which device answered. Verified, bench capture.
- `0x31` infDisplayData. Streams continuously. Verified, bench capture.
- `0x34` reqMuteOn. `AA DA E4 34 01 9D AB`. Verified, bench capture.
- `0x35` reqMuteOff. `AA DA E4 35 01 9E AB`. Verified, bench capture.
- `0x36` reqChangeMode, payload 1, 2, or 3 (All Bogeys, Logic, Advanced Logic). Logic: `AA DA E4 36 02 02 A2 AB`. Verified, bench capture.
- `0x41` reqStartAlertData. `AA DA E4 41 01 AA AB`. Verified, bench capture.
- `0x42` reqStopAlertData. Inferred, published spec.
- `0x43` respAlertData. One alert table row per packet. Verified, bench capture.
- `0x11` reqUserBytes, `0x12` reply, `0x13` reqWriteUserBytes. Inferred, published spec. User byte writes passed through our relay from a phone app worked (Verified, app behavior). Writes from our own code are untested.
- `0x62` reqBatteryVoltage, `0x63` reply. Inferred, published spec. Untested.
- `0x03` and `0x04`, serial number request and reply. Inferred, published spec. Untested. Never publish yours.
- `0x32` and `0x33`, main display off and on. Inferred, published spec.
- `0x37` to `0x3D`, volume. Inferred, published spec.

## Display data (0x31)

Eight payload bytes. Verified, bench capture:

- Bytes 0 and 1: bogey counter, two 7-segment images. Bit 0 to 6 are segments a to g, bit 7 the decimal point. Segment order Inferred, published spec, matches our unit. When the images differ, that part blinks. Draw segments as sent. The V1 uses this digit for letters too.
- Byte 2: signal bar graph, one bit per LED.
- Bytes 3 and 4: band and arrow images. Laser `01`, Ka `02`, K `04`, X `08`, front `20`, side `40`, rear `80`. **Bit 4 (`10`) is the MUTE LED in this byte.**
- Byte 5 (aux0): bit 0 is soft mute (button or ESP request).
- Byte 6 (aux1): bits 2 and 3 give sweep mode: 1 All Bogeys, 2 Logic, 3 Advanced Logic. Inferred, published spec, matches our unit.
- Byte 7 (aux2): volumes on newer firmware. Inferred, published spec.

Example, idle in Logic, our unit sent bogey image `0x98` (segments d, e, and the decimal point). Verified, bench capture.

## Alert record format (0x43)

Seven payload bytes per row. Verified, bench capture:

- Byte 0: high nibble is this row's number, low nibble is the total. Count 0 means no alerts.
- Bytes 1 and 2: frequency in MHz, big-endian.
- Byte 3: front signal, 0 to 255.
- Byte 4: rear signal, 0 to 255.
- Byte 5: band and direction bits, same values as the display image above (Ku is `10` here).
- Byte 6: bit 7 priority, bit 6 junk (firmware 4.1032 and newer). Bits 0 to 3 are a photo radar type on 4.1037 and newer, 0 when not photo.

Photo radar is in scope. Photo radar types per the spec: MRCT, DriveSafe 3D, DriveSafe 3DHD, Redflex Halo, Redflex NK7, Ekin, and Gatso RT4 (4.1039). They show as K band in the band bits. Each must be turned on in the user bytes. Inferred, published spec. Not seen on a real signal.

Synthetic example, one Ka alert at 34.700 GHz, front, priority:

```text
AA D8 EA 43 08  11  87 8C  B0  20  22  80  4D AB
```

All clear:

```text
AA D8 EA 43 08  00 00 00 00 00 00 00  B7 AB
```

Rules we follow. Verified, bench capture:

- Replace the table only when the last row arrives. Never show half a table.
- Show the priority row first.
- On laser, the row's frequency field is nonzero (3012 seen). Don't show it as a frequency.
- Laser can light in the display image before a laser row appears. Show laser from either source.

## Mute and lockout

- `reqMuteOn` mutes like the V1's button until the V1 stops tracking the current alerts. Verified, bench capture.
- `reqMuteOff` unmutes. Verified, bench capture. On 4.1031 and newer it also overrides Logic muting, and on 4.1039 it pauses Auto Mute for current alerts. Inferred, published spec.
- The V1's own button mutes but never unmutes. Verified, bench capture.
- **Mute needs two bits.** Soft mute is aux0 bit 0. Automatic mutes (rear mute, K muting) only light the MUTE LED, bit 4 of the band image. Read both, or an auto-muted alert looks unmuted. Verified, bench capture.
- Mute source bits in aux1 changed meaning in 4.1039. Check the spec against the firmware version. Inferred, published spec.
- No lockouts in the detector. Apps do them. Verified by absence.

## Settings

- Six user bytes. Read all six, change only the bits you mean, write all six back. Inferred, published spec.
- The Gen2 layout differs from the first-generation V1. Use the spec's appendix for your firmware. Inferred, published spec.
- Custom frequency ranges exist. Writing a range doesn't enable the feature, the user setting does. Inferred, published spec.

## Quirks

- The V1 may answer busy, not processed, unsupported, or data error. Wait for the next display packet and retry once. Inferred, published spec.
- A phone app with its own low-speed muting can re-mute an alert you just unmuted through a relay. That's the app. Verified, app behavior.
- A relay that forwards raw bytes both ways works with a common V1 app, including settings changes. Verified, app behavior.
- On an ESP32, turning Wi-Fi on and off at boot made the V1 link go silent minutes later. That's an ESP32 coexistence issue, not the V1. Verified, bench capture.

## Unknowns

- Long characteristics on the built-in radio in practice.
- Whether the built-in radio answers its own version request.
- Battery voltage reply: the spec's example suggests tenths in the second byte. Our parser assumed hundredths. Untested.
- A real photo radar alert.
- A logged `reqMuteOff` test against Logic and Auto Mute on 4.1039.
- User byte writes from our own code.
- How firmware updates are delivered. Not part of ESP.
