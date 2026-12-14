# Radenso DS1

The Radenso DS1 talks almost exactly like a Uniden R-series detector: same services and characteristics, same text formats, same `BTreq...` vocabulary. Read `../uniden/PROTOCOL.md` first. This page covers the differences. The big one is the settings layout, which is the DS1's own.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns or published code, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

Every example on this page was captured from a real DS1. Where no DS1 capture exists yet, the entry says so.

Reference code: [`../clients/radenso-ds1/`](../clients/radenso-ds1/client.py). Test vectors: [`../test-vectors/radenso-ds1.yaml`](../test-vectors/radenso-ds1.yaml).

Most Inferred items here come from Radenso's own Android app, Radenso Nexus, which Radenso publishes under GPL-3.0 (https://github.com/nolimits-enterprises/RadensoNexus). The wire protocol sits in its compiled library `DS1Library-debug/DS1Library-debug.aar`.

## Safety first

**Never send Uniden setting numbers to a DS1.** The same index means a different thing, and some DS1 indexes are one-shot actions that can't be undone. Inferred.

- `BTreqSETC:53=1` sets display color Amber on a Uniden R8W. On a DS1, index 53 is "delete all user marks", and writing 1 triggers it.
- On a DS1, index 54 deletes all GPS lockouts, and index 47 sets the home location.
- Uniden index 1 is sensitivity. On a DS1 it is voice.

**Never test 47, 53, or 54 on a unit you care about.**

During a firmware update, raw image data is written to Settings 1. Never write raw bytes to Settings 1, and never send any `BTdn...` string to a DS1. Those belong to the update flow, which is out of scope. Inferred.

## At a glance

- Bluetooth LE, one connection at a time, "Just Works" bonding in the DS1's pairing mode, no app-level login. Verified.
- GATT layout identical to Uniden. Verified.
- **Telemetry must be polled.** It never notifies. Verified.
- **Alerts often aren't notified, so poll them too.** Verified. Radenso's app subscribes to Response first, which may fix this. Inferred.
- Laser alerts, mute, and unmute work. Verified. Radar alert text hasn't been logged yet.
- Settings 1 is 81 bytes, not 240. Verified. Its layout is the DS1's own. Inferred.

## Finding the detector

- Name `DS1@xx`. The two hex digits are the last byte of the address. Verified.
- Random static address starting `E0:00:01`. Uniden uses `E0:00:00:00`. Verified.
- No service UUIDs and no manufacturer data in the advert outside pairing mode. Verified. Uniden sends a manufacturer byte even outside pairing mode, so the DS1 differs here.
- Radenso's app lists a device only if the name starts `DS1` and the address starts `E0:00:01`. Inferred. An Android app ignored a DS1 relay until the relay used a DS1-style address. Verified.

## Pairing and connecting

- Turn on Bluetooth pairing in the DS1 menu. It shows "Pairing DS1@XX". The window lasts 30 seconds. Inferred, from Radenso's instructions.
- Without a bond, Device Information reads work. The first data read (Settings 1) fails with ATT `0x0F` (Insufficient Encryption) and the DS1 drops the link. Verified.
- After that, the same central's connects can time out for a while even though the DS1 keeps advertising. Verified.
- Soon after link-up the DS1 asks for a 10 to 20 ms connection interval, latency 0, and a 1.25 s supervision timeout. Verified. A client that accepts the 1.25 s timeout while it also scans or advertises lost the link a few seconds later in 2 of 5 link-ups. Verified. That the short timeout causes it is Inferred. Give the link more margin if your stack lets you.
- Bound every read with a timeout. A telemetry poll that never got a reply was seen. Verified.

The order Radenso's app uses (Inferred):

1. Connect and discover services.
2. Request an MTU of 256.
3. After the MTU exchange, enable notify on Response `5987b4ef` first.
4. Enable notify on Settings 1 and read it.
5. Enable notify on Alerts only when its alert screen opens.
6. Never subscribe to or read telemetry.

It runs one GATT operation at a time and waits for each to finish. Inferred.

## GATT (Verified)

Same UUIDs as Uniden. Every data characteristic lists read, write without response, and notify.

Data service `18424398-7cbc-11e9-8f9e-2a86e4085a59`:

- Settings 1 `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`. 81 bytes. See Settings.
- Settings 2 `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Radenso's app reads it and discards it. Inferred.
- POI `15005991-b131-3396-014c-664c9867b917`. Radenso's app also discards it. Inferred.
- Alerts `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. Often no notification during live alerts. Poll once a second.
- Telemetry `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Lists notify but never notifies. Poll once a second.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59`:

- Command `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response.
- Response `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify.

Device Information:

- Manufacturer Name `ATTOWAVE`. Model Number `BTM10`, a module ID, not the detector model. Verified.
- Two revision strings, both starting `DS1/`, readable before bonding. Verified.
- `0x2A28` holds the running versions and `0x2A26` the versions staged by the last update. Format `model/UI/DSP/GPS/sound database/GPS database date/interface 1/interface 2`, plus an optional Bluetooth version. Put a dot before the last two digits, so `121` is 1.21. Inferred.

## Main flow

Connect, subscribe, poll for alerts, and mute. No login. The first half comes from a third-party display's log on 2026-12-10 (`overnight/drivelog.txt` lines 28 to 46). No DS1 alert or mute is on disk yet, so the last three steps show the formats, not captured strings.

```mermaid
sequenceDiagram
    participant P as Phone or display
    participant D as DS1
    P->>D: Connect, pair (Just Works) in DS1 pairing mode
    P->>D: Read the revision string, it starts DS1/
    P->>D: Notify on Telemetry and Alerts
    P->>D: Read Telemetry
    D-->>P: 00.0&0&0,0,0,D&0&12
    P->>D: Read Alerts
    D-->>P: 0&0&0&0, all clear
    Note over P,D: No notifications in 4 s, so poll
    loop About once a second, one read at a time
        P->>D: Read Telemetry
        D-->>P: 00.0&0&0,0,0,D&0&13
    end
    Note over P,D: Not captured on a DS1 yet
    D-->>P: Alerts: an active slot, field 7 = 1
    P->>D: Command: BTreqMUTE:1
    D-->>P: Alerts: the same slot, field 7 not 1
```

## Message reference

Same text formats as Uniden. The byte tables are on [`../uniden/PROTOCOL.md`](../uniden/PROTOCOL.md#message-reference). This section lists what's different on the DS1, with DS1 captures where they exist. Source lines are in [`../test-vectors/radenso-ds1.yaml`](../test-vectors/radenso-ds1.yaml). Reference code: [`../clients/radenso-ds1/`](../clients/radenso-ds1/client.py).

| Message | Name | Direction | Captured example |
|---|---|---|---|
| `BTreqMUTE:1`, `:0` | Mute, unmute | phone to detector | No captured example yet on a DS1 |
| `BTreqSETC:<n>=<v>` | Change a setting | phone to detector | No captured example yet |
| `BTreqMMEM:1,<f>`, `:0,<f>` | Lock out, unlock | phone to detector | No captured example yet. Not tried |
| Alerts value | Alert snapshot | detector to phone | `0&0&0&0` |
| Telemetry value | Telemetry | detector to phone | `00.0&0&0,0,0,D&0&12` |
| Settings 1 value | Settings table, 81 bytes | detector to phone | `01 00 01 28 00 01 01 00 ...` |
| `RDrespACK`, `RDrespNAK` | Command accepted, refused | detector to phone | No captured example yet on a DS1 |

### Phone to detector

#### `BTreqMUTE` Mute and unmute (Verified)

Phone to detector, on Command `2c86686a`. Same layout as Uniden.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `MUTE` |
| 9 | 1 | separator | `:` |
| 10 | 1 | arg | `1` mute, `0` unmute |

No captured example yet on a DS1. The Uniden page has R-series examples.

- Radenso's app never sends it. It works anyway. Verified.

#### `BTreqSETC` Change a setting (Inferred)

Phone to detector. **Risky**, see Safety first.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `SETC` |
| 9 | 1 | separator | `:` |
| 10 | n | n | Settings 1 byte offset, decimal. The DS1 table below, not Uniden's |
| | 1 | separator | `=` |
| | n | v | new value, decimal, no terminator |

No captured example yet.

#### Commands Radenso's app doesn't send (Inferred)

- Radenso's app sends only `BTreqSETC`. It never sends `BTreqMUTE` or `BTreqMMEM`.
- The library also defines `BTreqUMRK`, `BTreqRLCD`, `BTreqSPDD`, and `BTreqRNSD`, but never sends them. Don't send them.

### Detector to phone

#### Alert snapshot (Verified)

Detector to phone, on Alerts `6eb675ab`. Read it about once a second, because notifications often don't come. Same slots as Uniden, four slots.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | 1 | active | `1` |
| field 1 | 2 | alert ID | `00` for laser too. Uniden sends `01`. Parsed as decimal by Radenso's code, Inferred |
| field 2 | text | band | `LASER` seen. `X`, `K`, `KA`, `POP`, `MRCD`, `MRCT`, `GT3`, `GT4` Inferred. Compare case-insensitively |
| field 3 | 1 | bars | strength |
| field 4 | text | raw | finer signal |
| field 5 | text | frequency | GHz. `00.0000` for laser, not a gun number |
| field 6 | 1 | direction | `0` on laser. `F`, `S`, `R` Inferred |
| field 7 | 1 | mute | `1` audible. **Every other value means muted** |

```text
0&0&0&0
0         slot 0 empty
  0 0 0   slots 1 to 3 empty. DS1, all clear, read at connect
```

- Show an alert you can't parse as a generic alert rather than dropping it.
- A laser alert was seen as `1,00,LASER,5,0,00.0000,0,1&0&0&0`. Verified, but the log isn't on disk, so it isn't in the test vectors.

#### Telemetry (Verified)

Detector to phone, a read of Telemetry `6c290d2e`. Never notifies. Five `&` fields, not seven.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | text | voltage | `00.0` seen |
| field 1 | text | camera warning | `0` seen. Radenso's code splits it on `,` into POI type, distance, and limit, Inferred |
| field 2 | text | GPS | `heading,speed,altitude,status`. `0,0,0,D` without a fix |
| field 3 | text | warning | `0` seen. `OVERSPEED` or `LOWBATT` Inferred |
| field 4 | text | scan | 0, or 12 to 14. A scan count is Inferred |

```text
00.0&0&0,0,0,D&0&12
00.0                   voltage, always 00.0 so far
     0                 no camera warning
       0,0,0,D         no GPS fix, placeholders
               0       warning
                 12    scan. DS1, read at connect
```

- Radenso's code splits telemetry on `&` and `,` into ten tokens: voltage, POI type (`0`, `USERMARK`, `SPEEDCAM`, `REDLIGHT`), POI distance, POI limit, heading, speed, altitude, GPS status (`C` is a fix), warning, and scan count. Inferred.
- Accept fewer fields than Uniden. Treat anything unreadable as unknown, not zero.

#### Settings 1 (Verified length, layout Inferred)

Detector to phone, a read or notification of Settings 1 `2d86686a`. 81 bytes, one byte per setting. See Settings for every offset.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | mode | `0` Auto/City, `1` Custom |
| 1 | 1 | voice | `0`, `1` |
| 3 | 1 | low speed mute | `0` off, else a speed |
| 30 | 1 | display color | `0` Red ... `7` Amber |
| 65 | 1 | volume | 0 to 9 |
| 67 | 1 | K notch | `3` Mute all |
| 4 to 80 | | others | see Settings |

```text
01 00 01 28 00 01 01 00 01 00 00 00 05 01 01 02 01 00 01 00 01 01 01 00 01 00 00 01 01 01 00 01 00 05 07 06 04 03 04 02 04
03 01 01 00 01 00 00 01 01 01 00 37 00 00 00 04 01 00 00 00 01 02 04 00 02 00 03 00 00 01 00 28 01 00 00 0F 00 00 00 00
01                 byte 0: mode Custom
   00              byte 1: voice off
      01           byte 2: frequency display on
         28        byte 3: low speed mute at 40
byte 30: 00        display color Red in this map
byte 61: 01        auto mute on
byte 65: 02        volume 2
byte 67: 03        K notch Mute all
byte 72: 28        MRCD low speed mute at 40. DS1, Android HCI log
```

- A second Settings 1 value 0.4 s later differed only at byte 65: volume `02` to `01`. Verified. How the volume was changed isn't in the log. That the change came as a Settings 1 notification is Inferred from the 81-byte length on that handle.
- This unit had low speed mute at 40, auto mute on, and K notch set to Mute all. That fits the DS1 changing its own mute state with no input, see Mute and lockout. Inferred.

## Mute and lockout

- `BTreqMUTE:1` and `BTreqMUTE:0` work. Verified.
- **The DS1 can change its own mute state.** It reported an alert unmuted after a manual mute, with no input. Verified. The likely cause is its own speed and auto muting, which with no GPS speed can apply to every alert. Inferred.
  - Low speed mute: byte 3 (general), byte 72 (MRCD), byte 79 (Ka). `0` is off, otherwise a speed.
  - Auto mute: byte 61, with start at 62, volume at 63, all bands at 80.
  - K notch value `3` at byte 67 is Mute all.
- Show the mute state the DS1 reports. Don't keep re-sending `BTreqMUTE:1` to hold a mute.
- Lockout settings sit at bytes 45, 46, 69, 75, and 78. Inferred. Per-alert lockout with `BTreqMMEM` hasn't been tried.

## Settings

- `BTreqSETC:<n>=<v>` uses the byte offset below as `<n>`. Inferred.
- Uniden's sensitivity byte (1) doesn't line up. A DS1 set to Custom read as Highway with the Uniden layout. Verified. In the DS1 layout byte 0 is mode and byte 1 is voice. Inferred.
- Display color is byte 30, not 53. Inferred. One unit read `0` (Red in this map) while its screen looked Blue, so check before relying on it.

Settings 1 layout. Every row Inferred. **Action** rows are one-shot writes, not stored values. They read back `0` and can't be undone.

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
| 46 | Lockout limit | value times 50, 0 is no limit. See below the table |
| 47 | **Action: set home** | write 1. Risky |
| 48, 49, 50 | Red light camera, speed camera, red light and speed camera | 0/1 |
| 51 | Alert distance | 0 Auto, 1 Short, 2 Medium, 3 Long |
| 52 | Red light camera auto mute | 0 to 200. See below the table |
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
| 64 | Open | |
| 65 | Volume | 0 to 9 |
| 66 | Open | |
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

- **Lockout limit (46).** The [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=8) offers a home auto lockout radius of No Limit, 50, 100, 150, or 200 miles. Documented by the manufacturer. That fits value times 50 with 0 as no limit. Whether the unit changes in km/h mode is open, question 89.
- **Red light camera auto mute (52).** The [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=9) offers Off, 55 to 70 mph in steps of 5, or 90 to 110 km/h in steps of 10. Documented by the manufacturer. The display units follow the Units setting. Radenso Nexus (`app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java` in the [public source](https://github.com/nolimits-enterprises/RadensoNexus/blob/e04a49cbef5914ad6d0e56f7930687170752b9f6/app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java)) writes the speed itself for both, but labels both mph. Inferred. The stored scale on a real DS1 is open, question 89.

## Quirks

- Reading the `0x2901` descriptors and then settings right after connecting got no answer, and the link hung. Read only what you need. Verified.
- Polled reads sometimes stop answering after several minutes, more often with a phone relayed at the same time. Bound every read and reconnect. Verified. Overlapping GATT operations are one likely cause. Inferred.
- An Android phone keeps the name it saw at bonding. After a relay switches between a DS1 and a Uniden, an app may skip it until re-paired. Verified.
- Firmware updates go over Bluetooth through the official Android app, or over USB with Radenso's desktop tools. Inferred. Out of scope.

Radenso and DS1 are trademarks of their owners. Not affiliated with or endorsed by Radenso.
