# Radenso DS1

The Radenso DS1 talks almost exactly like a Uniden R-series detector: same services and characteristics, same text formats, same `BTreq...` vocabulary. Read `../uniden/PROTOCOL.md` first. This page covers the differences and what we haven't checked. The big difference is the settings layout, which is the DS1's own.

Radenso publishes the source of its Android app, Radenso Nexus, under GPL-3.0 (https://github.com/nolimits-enterprises/RadensoNexus). The wire protocol sits in a compiled library in that repo, `DS1Library-debug/DS1Library-debug.aar`. We read that library and the app source under `app/src`. Everything taken from them is labeled **Inferred, published GPL code** until we see it on our own DS1. Wire facts marked Verified come from our own DS1.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

## Safety first

**Never send Uniden setting numbers to a DS1.** The same index means a different thing, and some DS1 indexes are one-shot actions that can't be undone:

- `BTreqSETC:53=1` sets display color Amber on a Uniden R8W. On a DS1, index 53 is "delete all user marks", and writing 1 triggers it.
- On a DS1, index 54 deletes all GPS lockouts, and index 47 sets the home location.
- Uniden index 1 is sensitivity. On a DS1 it is voice.

DS1 indexes from Radenso's published code. Inferred, published GPL code. None of these has been sent to our DS1. **Never test 47, 53, or 54 on a unit you care about.**

Also from that code: during a firmware update, raw image data is written to Settings 1. Never write raw bytes to Settings 1, and never send any `BTdn...` string to a DS1. Those names belong to the update flow. Inferred, published GPL code. The update protocol itself is out of scope.

## At a glance

- Link: Bluetooth LE. Verified, bench capture.
- Pairing: required, in the DS1's Bluetooth pairing mode. Verified, bench capture.
- Connections at once: one. Verified, bench capture.
- GATT layout: identical to Uniden. Verified, Mac GATT dump.
- Telemetry: must be polled. Never notified on ours. Verified, bench capture.
- Alerts: often not notified, so poll them too. Verified, bench capture. Our display never subscribed to the Response characteristic, and Radenso's app does that first. That is the best candidate cause. Inferred, published GPL code. Untested.
- Our display links to the DS1 without trouble. Verified, bench capture.
- Alerts seen so far: laser and Ka on our display. Only the laser slot text was logged, so the radar format is Unknown. Verified, bench capture.
- Settings 1 is 81 bytes. Verified, HCI snoop. Its layout differs from Uniden's. Inferred, published GPL code.

## Finding the detector

- Name `DS1@xx`. The two hex digits are the last byte of the address. Verified, bench capture.
- Random static address starting `E0:00:01`. Uniden uses `E0:00:00:00`. Verified, bench capture.
- No service UUIDs and no manufacturer data in the advert, out of pairing mode. Verified, Mac scan. Uniden sends a manufacturer byte even outside pairing mode, so the DS1 differs here.
- Pairing-mode marker: Unknown. Needs a scan while the DS1 is in pairing mode.
- Radenso's app lists a device only if the name starts `DS1` and the address starts `E0:00:01`. Inferred, published GPL code. Matches what we saw: an Android phone running it ignored our display until the display used a DS1-style address (Verified, app behavior).

## Pairing and connecting

- Turn on Bluetooth pairing in the DS1 menu. It shows "Pairing DS1@XX". The window lasts 30 seconds. Inferred, manual (Radenso's published instructions).
- Plain "Just Works" bonding. No PIN, no app-level login. Verified, bench capture.
- Without a bond, Device Information reads work. The first data read (Settings 1) fails with ATT `0x0F` (Insufficient Encryption) and the DS1 drops the link. Verified, Mac GATT dump.
- Later connects from the same Mac timed out after 25 to 30 seconds while the DS1 kept advertising. Verified. That it refuses an unbonded client for a while is Inferred.
- In a snoop of Radenso's app, the session showed CCCD writes on three handles, one of them an indication enable, then two Settings 1 notifications. No alert traffic crossed in that session. Verified, HCI snoop.

The order Radenso's app uses. Inferred, published GPL code:

1. Connect over LE and discover services.
2. Request an MTU of 256.
3. After the MTU exchange, enable notify on Response `5987b4ef` first.
4. Enable notify on Settings 1 and read it.
5. Enable notify on Alerts only when its alert screen opens.
6. Never subscribe to or read telemetry.

It runs one GATT operation at a time and waits for each to finish. Inferred, published GPL code. Whether this order makes alert notifications reliable is Unknown, and it is the top bench test.

## GATT

Same UUIDs as Uniden. Properties from a Mac dump. Verified, Mac GATT dump.

Data service `18424398-7cbc-11e9-8f9e-2a86e4085a59`, every characteristic read, write without response, notify:

- Settings 1 `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`. 81 bytes. See Settings.
- Settings 2 `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Not read. Radenso's app reads it and discards it (Inferred, published GPL code).
- POI `15005991-b131-3396-014c-664c9867b917`. Not read. Radenso's app also discards it (Inferred, published GPL code).
- Alerts `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. The DS1 often sent no notification on it during live alerts, so our display polls it once a second. Verified, bench capture. Whether it ever notifies reliably is Unknown.
- Telemetry `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Lists notify but never notified on ours.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59`:

- Command `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response.
- Response `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify.

Device Information (Verified, Mac GATT dump):

- Manufacturer Name: `ATTOWAVE`.
- Model Number: `BTM10`, a module ID, not the detector model.
- Two revision strings, both starting `DS1/`, slash-separated with version numbers and a build date. Readable before bonding.
- `0x2A28` holds the running versions and `0x2A26` the versions staged by the last update. Format `model/UI/DSP/GPS/sound database/GPS database date/interface 1/interface 2`, plus an optional Bluetooth version. Put a dot before the last two digits, so `121` is 1.21. Inferred, published GPL code. For the running firmware, read `0x2A28`.

## Framing

Same as Uniden. Text, `&` between fields or slots, `,` between values. Verified, bench capture.

## Opcodes

- `BTreqMUTE:1`. Mutes. Verified, bench capture.
- `BTreqMUTE:0`. Unmutes. Verified, bench capture.
- `BTreqSETC:<n>=<v>`. Change a setting. `<n>` is the Settings 1 byte offset, decimal. `<v>` is decimal, no terminator. Inferred, published GPL code. Not yet sent to our DS1. Risky: see Safety first.
- Radenso's app sends only `BTreqSETC`. It never sends `BTreqMUTE` or `BTreqMMEM`. Inferred, published GPL code. `BTreqMUTE:1` and `:0` work on our DS1 anyway (Verified, bench capture).
- `BTreqMMEM:1,<f>` and `:0,<f>`. Lockout, Uniden style. Unknown on the DS1. Not tested.
- The library also defines `BTreqUMRK`, `BTreqRLCD`, `BTreqSPDD`, and `BTreqRNSD`, with matching `BTrpt...` reports, but never sends them. Formats Unknown. Don't send them. Inferred, published GPL code.

## Telemetry

Ours sends five `&` fields. Verified, bench capture:

```text
00.0&0&0,0,0,D&0&14
```

- 0: voltage. `00.0` on our bench. Whether it shows real voltage in a car is Unknown.
- 1: camera warning. `0` seen. Unknown with a camera.
- 2: GPS group, `0,0,0,D` without a fix. Unknown with a fix.
- 3: `0` seen.
- 4: 0, or 12 to 14.

Radenso's published code splits telemetry on `&` and `,` into ten tokens: voltage, POI type (`0`, `USERMARK`, `SPEEDCAM`, `REDLIGHT`), POI distance, POI limit, heading, speed, altitude, GPS status (`C` is a fix), warning (`OVERSPEED` or `LOWBATT`), and a scan count. Inferred, published GPL code. Our idle DS1 sent eight tokens, with no POI distance or limit, and a decimal voltage the code doesn't expect. So field 3 is most likely the warning and field 4 a scan count. Inferred.

Accept fewer fields than Uniden. Treat anything unreadable as unknown, not zero.

## Alert record format

Same slot format as Uniden. A laser alert from our DS1. Verified, bench capture:

```text
1,00,LASER,5,0,00.0000,0,1&0&0&0
```

Differences from Uniden. Verified, bench capture:

- Alert ID is `00` for laser. Uniden sends `01`.
- Field 5 is `00.0000` for laser instead of a gun number.
- Direction is `0`.
- A mute pressed on the DS1 shows as mute state `2`, like Uniden.

From Radenso's published code. Inferred, published GPL code:

- Field 7 is `1` when audible. Every other value means muted. A client should do the same and not test for `2` only.
- Field 1 is parsed as a decimal number.
- Direction is `F`, `S`, or `R`. Show no arrow for `0`.
- Type names the app knows: `X`, `K`, `KA`, `Laser`, `POP`, `MRCD`, `MRCT`, `GT3`, `GT4`. Ours sends `LASER` in capitals (Verified, bench capture), so compare case-insensitively.

Not seen yet: radar slot text, POP, photo radar (MRCD, Gatso, both in the DS1's band menu), camera warnings in telemetry, lockout states, direction on radar. Photo radar and photo enforcement alerts are in scope. Show an unparsed alert as a generic alert rather than dropping it.

## Mute and lockout

- Mute and unmute verified, as above.
- **The DS1 seems to change its own mute state.** On the bench, the DS1 reported an alert as unmuted after a manual mute. Part of what we first reported was our own display re-sending `BTreqMUTE:1`. With that fixed, the DS1 still appears to change mute state by itself. Inferred, bench capture.
- A likely cause is the DS1's own speed and auto muting. Low speed mute is byte 3 (general), byte 72 (MRCD), and byte 79 (Ka), `0` is off, otherwise a speed in the unit's own units. Auto mute is byte 61, with start at 62, volume at 63, and all bands at 80. K notch value `3` at byte 67 is Mute all. Inferred, published GPL code. Decoded with that layout, our unit had low speed mute and auto mute on. With no GPS speed on the bench, every alert would sit under a low speed threshold. Inferred. Test: write `0` to byte 3, hold a steady alert, and log field 7.
- A client must show the mute state the DS1 reports and must not keep re-sending `BTreqMUTE:1` to hold a mute.
- Lockout settings sit at bytes 45, 46, 69, 75, and 78. Inferred, published GPL code. Per-alert lockout (`BTreqMMEM`) is Unknown on the DS1.

## Settings

- Settings 1 is 81 bytes. Our snoop of Radenso's app showed two 81-byte notifications that differed in one byte, at offset 65. Verified, HCI snoop. That 65 is volume is Inferred from the layout below. What was changed in the app wasn't recorded.
- **Retracted:** an earlier version said the frame color byte lines up with Uniden byte 53 and read Blue. In the DS1 layout byte 53 is a write-only action that always reads `0`, and `0` is Blue in Uniden's color map, so it would read Blue on any DS1. Display color is byte 30 (Inferred, published GPL code). Our snoop has byte 30 at `0`, Red in the DS1 color map, while our unit looked Blue to us. That conflict is Unknown until checked against the DS1's screen.
- Uniden's sensitivity byte (1) doesn't line up. A DS1 set to Custom read as Highway with the Uniden layout. Verified, bench capture. Explained by the DS1 layout: byte 0 is mode (`1` Custom) and byte 1 is voice. Inferred, published GPL code.
- `BTreqSETC:<n>=<v>` uses the byte offset below as `<n>`. Inferred, published GPL code.

Settings 1 layout. Every row Inferred, published GPL code. None tested by write on our DS1. Rows marked **action** are one-shot writes, not stored values. They read back `0`, can't be undone, and are risky.

| Byte | Setting | Values |
|---|---|---|
| 0 | Mode | 0 Auto/City, 1 Custom |
| 1 | Voice | 0/1 |
| 2 | Frequency display | 0/1 |
| 3 | Low speed mute | 0 off, else speed in the unit's units |
| 4 | Overspeed warning | 0 off, else speed |
| 5 to 11 | Laser, Ka, MRCD, K, X, POP Ka, POP K | 0/1 each |
| 12, 13, 14 | Ka, K, X sensitivity | integer |
| 15, 16 | Ka width, K width | 0 Wide, 1 Narrow, 2 Segment |
| 17 to 25 | Ka segments 1 to 9 | 0/1 each |
| 26, 27, 28 | Ka filter, K filter, TSR filter | 0/1 |
| 29 | Brightness | 0 Auto, 1 Bright, 2 Dim, 3 Dimmer |
| 30 to 35 | Color: display, laser, Ka, MRCD, K, X | 0 Red, 1 Blue, 2 White, 3 Gray, 4 Pink, 5 Purple, 6 Green, 7 Amber |
| 36 | Idle display | 0 Scan, 1 Time, 2 Smart, 3 Dark, 4 Speed |
| 37 | Sub display | 0 Off, 1 Speed, 2 Compass, 3 Speed and Compass, 4 Altitude |
| 38 to 42 | Tone: laser, Ka, MRCD, K, X | tone number minus 1 (tones 1 to 10) |
| 43 | GPS | 0/1 |
| 44 | GPS signal announce | 0/1 |
| 45 | Auto lockout | 0/1 |
| 46 | Lockout limit | value times 50, 0 is no limit |
| 47 | **Action: set home** | write 1. Risky |
| 48, 49, 50 | Red light camera, speed camera, red light and speed camera | 0/1 |
| 51 | Alert distance | 0 Auto, 1 Short, 2 Medium, 3 Long |
| 52 | Red light camera auto mute | 0 to 200 |
| 53 | **Action: delete all user marks** | write 1. Risky. Uniden's 53 is display color |
| 54 | **Action: delete all GPS lockouts** | write 1. Risky |
| 55 | Region | 0 US, 1 Canada, 2 Australia |
| 56 | GMT offset | 0 to 24 |
| 57, 58 | DST, 24-hour clock | 0/1 |
| 59 | Units | 0 mph, 1 km/h |
| 60 | Auto power off | value times 15 minutes |
| 61 | Auto mute | 0/1 |
| 62 | Auto mute start | value plus 1 (1 to 3) |
| 63 | Auto mute volume | value times 10 (0 to 50) |
| 64 | Unknown | |
| 65 | Volume | 0 to 9 |
| 66 | Unknown | |
| 67 | K notch | 0 Off, 1 Block weak, 2 Block all, 3 Mute all |
| 68 | K notch display | 0/1 |
| 69 | Lockout bands | 0 K and X, 1 All |
| 70 | Ka frequency voice | 0/1 |
| 71 | Alert priority by signal | 0/1 |
| 72 | MRCD low speed mute | 0 off, else speed |
| 73 | Bogey tone | 0 to 3, or 255 |
| 74 | Gatso | 0/1 |
| 75 | Lockout window | 0 is 10 MHz, 1 is 15 MHz, 2 is 20 MHz |
| 76 | Auto speed | speed |
| 77 | Red speed chime | 0/1 |
| 78 | Auto learn or unlearn lockout | 0/1 |
| 79 | Ka low speed mute | 0 off, else speed |
| 80 | Auto mute all bands | 0/1 |

## Quirks

- Reading the `0x2901` descriptors and then settings right after connecting got no answer, and the link hung until our watchdog dropped it. Read only what you need. Verified, bench capture.
- Polled reads sometimes stopped answering after several minutes, more often with a phone relayed at the same time. Bound every read and reconnect. Verified, bench capture. Radenso's app never overlaps GATT operations (Inferred, published GPL code), so overlapping reads are one candidate cause.
- An Android app listed DS1s only at `E0:00:01` addresses. Verified, app behavior.
- An Android phone keeps the name it saw at bonding. After a relay switches between a DS1 and a Uniden, an app may skip it until re-paired. Verified, app behavior.
- Firmware updates go over Bluetooth through the official Android app, or over USB with Radenso's desktop tools. Inferred, manual (Radenso's published instructions). The update protocol is out of scope. See Safety first.

## Unknowns

Ranked by value:

1. Whether subscribing to Response first, as Radenso's app does, makes alert notifications reliable.
2. Radar slot text, band names, IDs, and direction.
3. Whether low speed mute explains the self-muting, tested by writing byte 3 to `0`.
4. Display color: byte 30 against the DS1's screen.
5. Lockout support (`BTreqMMEM`) and mute states 3 to 6.
6. Bytes 64 and 66, and the units of lockout limit and red light camera auto mute.
7. Pairing-mode advertising marker.
8. GPS telemetry with a fix, and real voltage.
9. Why polled reads stall.

Radenso and DS1 are trademarks of their owners. Not affiliated with or endorsed by Radenso.
