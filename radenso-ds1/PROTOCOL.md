# Radenso DS1

The Radenso DS1 talks almost exactly like a Uniden R-series detector: same services and characteristics, same text formats, same `BTreq...` vocabulary. Read `../uniden/PROTOCOL.md` first. This page covers the differences. The big one is the settings layout, which is the DS1's own.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns or published code, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things I don't know yet are in `../OPEN-QUESTIONS.md`.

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
- **Alerts may not notify for your client, so poll them too.** Radenso's app got alert notifications about five a second. A third-party display that subscribed in the same order got none and had to poll. A third-party iPhone client got 193 alert notifications in 2 minutes, up to 14 in one second. Verified, 2026-12-16. Why they differ is question 83.
- K, Ka, and laser alerts, mute, unmute, lockout, and unlock work. Verified. The DS1 has no arrows, so radar alerts carry direction `0`.
- **Lockout needs a GPS fix.** Without one the DS1 ignores `BTreqMMEM` and its own double press, with no error. Verified.
- **Mute replies depend on the client.** A third-party iPhone client got `RDrespACK` and then `RDrptMUTE:<arg>=1` on Response for 3 of 3 mute and unmute writes. A third-party display with Response subscribed got no reply text to `BTreqMUTE`, `BTreqMMEM`, or `BTreqSETC`. Verified, both 2026-12-16. Accept the replies, never wait for them, and take the state from field 7. See `BTreqMUTE`.
- **Pair before you subscribe.** Without a bond the DS1 refuses the first notify write or data read with ATT error `0x0F` and drops the link at once. Verified. See Pairing and connecting.
- Settings 1 is 81 bytes, not 240. Verified. Its layout is the DS1's own. Bytes 0 and 69 Verified, the rest Inferred.

## Finding the detector

- Name `DS1@xx`. The two hex digits are the last byte of the address. Verified.
- Random static address starting `E0:00:01`. Uniden uses `E0:00:00:00`. Verified.
- No service UUIDs and no manufacturer data in the advert outside pairing mode. Verified. Uniden sends a manufacturer byte even outside pairing mode, so the DS1 differs here.
- Radenso's app lists a device only if the name starts `DS1` and the address starts `E0:00:01`. Inferred. An Android app ignored a DS1 relay until the relay used a DS1-style address. Verified.

## Pairing and connecting

- Turn on Bluetooth pairing in the DS1 menu. It shows "Pairing DS1@XX". The window lasts 30 seconds. Inferred, from Radenso's instructions.
- Without a bond, Device Information reads work. The first data read (Settings 1) fails with ATT `0x0F` (Insufficient Encryption) and the DS1 drops the link. Verified.
- **The first notify write fails the same way.** A third-party iPhone client with no bond connected, and about 1 s later its notify write on Settings 1 failed with ATT error 15 ("Encryption is insufficient"). The DS1 dropped the link 4 ms later. That repeated 4 times in 9 s, until the DS1 was put in pairing mode. Then the notify writes on Settings 1, POI, Alerts, and Response all worked. Verified, 2026-12-16 12:10.
- **So "connected" isn't "ready".** Show the DS1 as connected only after the Alerts notify write or the first Alerts read succeeds. Treat ATT error 15 (`0x0F`) followed by a drop as "needs pairing", and tell the user to turn on the DS1's pairing mode. Don't retry in a loop. Inferred, from the drops above.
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
- Alerts `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. Notified about five times a second to Radenso's app on 2026-12-16. A third-party display got no notifications in the same week. Poll once a second unless notifications arrive. Verified.
- Telemetry `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Lists notify but never notifies. Poll once a second.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59`:

- Command `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response.
- Response `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify.

Device Information:

- Manufacturer Name `ATTOWAVE`. Model Number `BTM10`, a module ID, not the detector model. Verified.
- Two revision strings, both starting `DS1/`, readable before bonding. Verified.
- `0x2A28` holds the running versions and `0x2A26` the versions staged by the last update. Format `model/UI/DSP/GPS/sound database/GPS database date/interface 1/interface 2`, plus an optional Bluetooth version. Put a dot before the last two digits, so `121` is 1.21. Inferred.

## Main flow

Connect, subscribe, poll for alerts, lock out, and unlock. No login. Every string is from a third-party display's log of our DS1 on 2026-12-16, 09:02 to 09:05 Pacific, parked with a GPS fix and a K source on the bench.

```mermaid
sequenceDiagram
    participant P as Phone or display
    participant D as DS1
    P->>D: Connect, pair (Just Works) in DS1 pairing mode
    P->>D: Read the revision string, it starts DS1/
    P->>D: Notify on Response, Settings 1, then Alerts
    P->>D: Read Telemetry
    D-->>P: 00.0&0&S,2,377,C&0&16, GPS fix
    Note over P,D: No alert notifications came, so poll
    loop About once a second, one read at a time
        P->>D: Read Alerts
        D-->>P: 1,00,K,5,97,24.1530,0,1&0&0&0
    end
    P->>D: Command: BTreqMMEM:1,24153
    Note over P,D: No reply text
    D-->>P: Alerts: 1,00,K,5,112,24.1530,0,3&0&0&0, 3 s later
    P->>D: Command: BTreqMMEM:0,24153
    D-->>P: Alerts: 1,00,K,5,111,24.1530,0,1&0&0&0, 3 s later
```

## Message reference

Same text formats as Uniden. The byte tables are on [`../uniden/PROTOCOL.md`](../uniden/PROTOCOL.md#message-reference). This section lists what's different on the DS1, with DS1 captures where they exist. Source lines are in [`../test-vectors/radenso-ds1.yaml`](../test-vectors/radenso-ds1.yaml). Reference code: [`../clients/radenso-ds1/`](../clients/radenso-ds1/client.py).

| Message | Name | Direction | Captured example |
|---|---|---|---|
| `BTreqMUTE:1`, `:0` | Mute, unmute | phone to detector | `BTreqMUTE:1` |
| `BTreqSETC:<n>=<v>` | Change a setting | phone to detector | `BTreqSETC:69=1` |
| `BTreqMMEM:1,<f>`, `:0,<f>` | Lock out, unlock | phone to detector | `BTreqMMEM:1,24152` |
| Alerts value | Alert snapshot | detector to phone | `1,00,K,5,102,24.1510,0,1&0&0&0` |
| Telemetry value | Telemetry | detector to phone | `00.0&0&NE,2,314,C&0&16` |
| Settings 1 value | Settings table, 81 bytes | detector to phone | `00 00 01 00 00 01 01 00 ...` |
| `RDrespACK` | Command received | detector to phone | `RDrespACK`, after `BTreqMUTE`, to one of two clients. See `BTreqMUTE` |
| `RDrptMUTE:<arg>=1` | Mute done | detector to phone | `RDrptMUTE:1=1`, after `RDrespACK`, same client |
| `RDrespNAK` | Command refused | detector to phone | None seen |

### Phone to detector

#### `BTreqMUTE` Mute and unmute (Verified)

Phone to detector, on Command `2c86686a`. Same layout as Uniden.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `MUTE` |
| 9 | 1 | separator | `:` |
| 10 | 1 | arg | `1` mute, `0` unmute |

```text
BTreqMUTE:1     sent 08:19:10 on a live K at 24.153. The next alert read with the slot, 08:19:13, had field 7 = 2
BTreqMUTE:0     sent 08:19:15. Field 7 read 1 at 08:19:17. DS1, 2026-12-16, no GPS fix
```

- Radenso's app never sends it. It works anyway. Verified.
- **Replies came to one client and not another.** A third-party display with Response subscribed got no reply text. Verified, 08:19. A third-party iPhone client got two notifications on Response `5987b4ef` after each of 3 writes. Verified, 12:11 to 12:12. Same DS1, same day, firmware `DS1/121/120/106/110/20260406/000/000/107`. Why is question 166.

```text
BTreqMUTE:1        12:11:43.033, on a live Ka at 34.676
RDrespACK          12:11:43.087, +54 ms
RDrptMUTE:1=1      12:11:44.916, +1883 ms. Field 7 still read 1 until 12:11:47
BTreqMUTE:1        12:12:09.885, on a laser alert
RDrespACK          +48 ms
RDrptMUTE:1=1      +108 ms
BTreqMUTE:0        12:12:18.255, laser
RDrespACK          +48 ms
RDrptMUTE:0=1      +78 ms. DS1, third-party iPhone client, 2026-12-16
```

- `RDrptMUTE:<arg>=1` uses the R4 and R8 form, see the Uniden page. `RDrespACK` only says the text arrived.
- Read field 7 of the alert slot for the result. On Ka it lagged the reply: field 7 read `1` for 4 s after the write, and `2` only after one all clear. Verified, 1 of 1. A client may show "muted" from `RDrptMUTE:1=1` while field 7 catches up, but must go back to field 7 once it changes. Inferred.
- The change showed on the next one or two polled reads, within 3 s of the write. Verified, 1 s polling. How fast the DS1 itself acts isn't known.
- Mute works without a GPS fix. Verified.
- A mute outlives a short dropout. A muted K that read `0&0&0&0` once came back still muted (`2`). Verified.
- **Don't mute a locked-out signal.** `BTreqMUTE:1` on a slot reading `3` changed nothing you can see, but the DS1 kept the mute. After the unlock the slot read `2`, not `1`, until `BTreqMUTE:0`. Verified, 2026-12-16. Treat `4` the same way. Inferred: it's the same kind of lockout, learned instead of set.
- **This covers every sender of a mute,** not only the user's tap: auto mute, low speed mute, app lockouts, and mute rules in your own client. Check field 7 of the target slot right before each `BTreqMUTE:1`, and send nothing while it reads `3` or `4`. `BTreqMUTE:0` is always safe to send. Inferred, from the Verified result above.

#### `BTreqMMEM` Lock out and unlock (Verified)

Phone to detector. **Persistent**: the lockout is stored in the detector and survives a power cycle. Same layout as Uniden.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `MMEM` |
| 9 | 1 | separator | `:` |
| 10 | 1 | action | `1` lock out, `0` unlock |
| 11 | 1 | separator | `,` |
| 12 | 5 | frequency | MHz, decimal, five digits. Alert field 5 with the dot removed and the last digit dropped: `24.1520` gives `24152`, `34.6760` gives `34676` |

```text
BTreqMMEM:1,24153   K at 24.153. The DS1 said "Lockout stored"
BTreqMMEM:0,24153   unlock. The DS1 said "Delete completed"
BTreqMMEM:1,34676   Ka at 34.676, with lockout bands set to all (byte 69 = 1)
BTreqMMEM:0,34676   unlock. DS1, 2026-12-16, GPS fix
```

- **It needs a GPS fix.** With telemetry GPS status `D`, `BTreqMMEM:1,24152` on a live K changed nothing and got no reply. Verified, 2026-12-16 08:20. With a fix it worked every time we tried: K, 4 clean lock and unlock cycles on 24.153 plus single rounds on 24.151 and 24.152, and Ka, 2 cycles. Verified.
- **No reply text.** Field 7 of the alert slot shows the result: `1` to `3` for a lockout and `3` to `1` for an unlock. The same `3` as a lockout made with the DS1's own button. Verified.
- On a 1 s poll the lockout showed 2 to 4 s after the write and the unlock 3 to 6 s after. Verified. Don't treat a slot that still reads the old value 1 s later as a failure.
- **A 1 MHz mismatch is accepted.** A Ka reading 34.676 was locked with `34677` and unlocked with `34677`. Verified. How wide the match is, and whether it follows the lockout window setting (byte 75), is question 154.
- **The frequency moves during one alert.** One K read `24.1500`, `24.1510`, and `24.1520` within 4 s, from 12:11:12 to 12:11:16, all at field 7 `3`. Verified, 2026-12-16, a third-party iPhone client's log. So a code saved earlier, in your app or in a lockout record, can be 1 or 2 MHz off the live slot.
- **Build the code from the live slot, not from a saved record.** Find the target as the one live slot of the same band within about 1 MHz of the frequency you want, build `<f>` from that slot's field 5 when you send, and refuse when two slots of that band fall inside the window. Inferred, built on the drift above and the Verified 1 MHz acceptance.
- **Don't add a mute to a lockout.** A lockout lands 2 to 4 s after `BTreqMMEM:1`, so a `BTreqMUTE:1` sent with it reaches a slot that still reads `1`. The DS1 keeps that mute under the lockout and the slot reads `2` after an unlock. Silence your own audio while you wait for `3`. Inferred, from the Verified mute-under-lockout result in `BTreqMUTE`.
- **Lock only what field 7 allows.** Lock a slot at `1` or `2`. Unlock a slot at `3`. A slot already at `3` needs no lockout. Whether `BTreqMMEM:0` clears a `4` isn't known. Inferred.
- **Check the DS1's own GPS fix first.** The phone's fix doesn't count. Read telemetry and send `BTreqMMEM` only while its status reads `C`. Otherwise tell the user the lockout needs the DS1's fix. Inferred, from the Verified `D` refusal above.
- Lock, unlock, and lock again within 20 s all worked. Verified.
- **Stored lockouts survive a power cycle but wait for a GPS fix.** A K locked at 24.151 read `1` on the first pass after power up with no fix, and `3` on the next pass once the fix was back. Verified.
- **Ka locked only after byte 69 was set to `1`** (lockout bands all). Verified that it works with `1`. That a Ka lockout fails with `0` (K and X only) is Inferred from the name in Radenso's app. Not tried.
- Radenso's app never sends `BTreqMMEM`. Verified, see Lockouts made on the DS1.

#### `BTreqSETC` Change a setting (Verified for byte 69)

Phone to detector. **Risky**, see Safety first.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 5 | prefix | `BTreq` |
| 5 | 4 | code | `SETC` |
| 9 | 1 | separator | `:` |
| 10 | n | n | Settings 1 byte offset, decimal. The DS1 table below, not Uniden's |
| | 1 | separator | `=` |
| | n | v | new value, decimal, no terminator |

```text
BTreqSETC:69=1    lockout bands to all. Settings 1 byte 69 read 00 before and 01 within 1 s. DS1, 2026-12-16
```

- The format and the byte offset as `<n>` are Verified with this one write. Every other offset is still Inferred.
- No reply text came, and no Settings 1 notification was logged, with both subscribed. The change was seen on a Settings 1 read. Verified, 1 of 1.

#### Commands Radenso's app doesn't send (Inferred)

- Radenso's app sends only `BTreqSETC`. It never sends `BTreqMUTE` or `BTreqMMEM`.
- The library also defines `BTreqUMRK`, `BTreqRLCD`, `BTreqSPDD`, and `BTreqRNSD`, but never sends them. Don't send them.

### Detector to phone

#### Alert snapshot (Verified)

Detector to phone, on Alerts `6eb675ab`. Read it about once a second unless you see notifications arrive. Same slots as Uniden, four slots. Fields count from 0, so the mute field is field 7, the eighth.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | 1 | active | `1` |
| field 1 | 2 | alert ID | `00` on K, Ka, and laser. Uniden sends `01`. Parsed as decimal by Radenso's code, Inferred |
| field 2 | text | band | `K`, `KA` (capitals), and `LASER` seen. `X`, `POP`, `MRCD`, `MRCT`, `GT3`, `GT4` Inferred. Compare case-insensitively |
| field 3 | 1 | bars | `5` on almost every record, `4` on a few K and Ka records |
| field 4 | text | raw | finer signal, 59 to 126 seen on a close bench source |
| field 5 | text | frequency | GHz with four decimals, last digit `0`: `24.1520`, `34.6760`. `00.0000` for laser |
| field 6 | 1 | direction | always `0`. The DS1 has no arrows. Verified on K and Ka |
| field 7 | 1 | mute and lockout | `1` audible, `2` muted, `3` locked out (by GPS, from the button or `BTreqMMEM`), `4` auto lockout (learned by the DS1). See Mute and lockout |

```text
1,00,K,5,102,24.1510,0,1&0&0&0
1                                  slot 0 active
  00                               alert ID
     K                             band
       5                           bars
         102                       raw
             24.1510               24.151 GHz
                     0             no direction
                       1           audible
                         0 0 0     slots 1 to 3 empty. DS1, Radenso's app, 2026-12-16 07:40:21
```

The four field 7 states as the DS1 sent them:

```text
1,00,K,5,102,24.1510,0,1&0&0&0     1 audible, 07:40:21.071
1,00,K,5,106,24.1510,0,4&0&0&0     4 auto lockout, 0.6 s later, 07:40:21.670
1,00,K,5,124,24.1520,0,2&0&0&0     2 muted with the DS1's mute button, 07:41:14.689
1,00,K,5,123,24.1530,0,3&0&0&0     3 locked out with a double press, next pass, 07:41:53.212
1,00,KA,5,116,34.6760,0,3&0&0&0    Ka, 3 locked out with BTreqMMEM:1,34676, 09:24:54
0&0&0&0                            all clear
```

- Show an alert you can't parse as a generic alert rather than dropping it.
- **Laser:** `1,00,LASER,5,0,00.0000,0,1&0&0&0`. Verified, a third-party iPhone client's log, 2026-12-16 12:12:08, now in the test vectors. **There's no gun number.** On a Uniden, laser field 5 is a gun number. On the DS1 it is `00.0000`, the empty frequency. Show plain "Laser", never "gun 00" or a gun name. Field 3 is `5` and field 4 is `0`, so don't draw a meter either.
- `MRCD` hasn't been seen from a DS1. It's in Radenso's code and in the band enables (byte 7). Inferred. Question 92.

#### Telemetry (Verified)

Detector to phone, a read of Telemetry `6c290d2e`. Never notifies. Five `&` fields, not seven.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| field 0 | text | voltage | `00.0` seen |
| field 1 | text | camera warning | `0` seen. Radenso's code splits it on `,` into POI type, distance, and limit, Inferred |
| field 2 | text | GPS | `heading,speed,altitude,status`. Status `C` is a fix, `D` no fix. `0,0,0,D` without a fix |
| field 3 | text | warning | `0` seen. `OVERSPEED` or `LOWBATT` Inferred |
| field 4 | text | scan | 0 to 16 seen. A scan count is Inferred |

```text
00.0&0&0,0,0,D&0&12
00.0                   voltage, always 00.0 so far
     0                 no camera warning
       0,0,0,D         no GPS fix, placeholders
               0       warning
                 12    scan. DS1, read at connect
```

With a GPS fix:

```text
00.0&0&NE,2,314,C&0&16
       NE              heading, compass point
          2            speed. Parked, so GPS drift (0 to 7 seen)
            314        altitude
                C      GPS fix. DS1, 2026-12-16 09:18:07
```

- Status `C` and `D` are Verified: `D` at power up, `C` once the fix came, and lockouts followed it (see `BTreqMMEM`). Heading, speed, and altitude are Inferred from the Uniden layout. The speed and altitude units aren't checked.
- Voltage read `00.0` in every sample so far. Verified as sent.

- Radenso's code splits telemetry on `&` and `,` into ten tokens: voltage, POI type (`0`, `USERMARK`, `SPEEDCAM`, `REDLIGHT`), POI distance, POI limit, heading, speed, altitude, GPS status (`C` is a fix), warning, and scan count. Inferred.
- Accept fewer fields than Uniden. Treat anything unreadable as unknown, not zero.

#### Settings 1 (Verified length, bytes 0 and 69 Verified, the rest Inferred)

Detector to phone, a read or notification of Settings 1 `2d86686a`. 81 bytes, one byte per setting. See Settings for every offset.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | mode | `0` Auto, `1` Custom. Verified |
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

The same DS1 in Auto mode, read by a third-party display on 2026-12-16 08:14:18, right after the mode was changed from Custom to Auto on the DS1's own menu:

```text
00 00 01 00 00 01 01 00 01 00 00 00 05 01 01 02 01 00 01 00 01 01 01 00 01 00 00 01 01 01 00 01 00 05 07 06 04 03 04 02 04
03 01 01 00 01 00 00 01 01 01 00 37 00 00 00 04 01 00 00 00 01 02 04 00 01 00 03 00 00 01 00 28 01 00 00 0F 00 00 00 00
00                 byte 0: mode Auto. It read 01 (Custom) before the menu change
         00        byte 3: low speed mute off
               01 01 00 01 00 00 00    bytes 5 to 11: Laser, Ka, K on. MRCD, X, POP Ka, POP K off. Names Inferred
byte 43: 01        GPS on
byte 45: 01        auto lockout on
byte 69: 00        lockout bands K and X only. Set to 01 later with BTreqSETC:69=1
```

## Mute and lockout

- `BTreqMUTE:1` and `BTreqMUTE:0` work, with or without a GPS fix. Verified.
- `BTreqMMEM:1,<f>` and `:0,<f>` work with a GPS fix, on K and Ka. Verified. See `BTreqMMEM` above.
- **Field 7 is the only report of a lockout.** No reply text came for `BTreqMMEM` or a button lockout, and nothing on Bluetooth shows a stored lockout while no signal is present. Verified. Mute writes can get `RDrptMUTE`, see `BTreqMUTE`, but field 7 is still the state to show.

### Field 7 states (Verified)

| Value | Meaning | How it got there |
|---|---|---|
| `1` | audible | |
| `2` | muted | a single press of the DS1's mute button, or `BTreqMUTE:1` |
| `3` | locked out | a double press with a GPS fix, or `BTreqMMEM:1,<f>` |
| `4` | auto lockout | learned by the DS1. Showed 0.2 to 0.6 s after the alert started |

- Treat every value but `1` as not audible. Radenso's app does the same. Inferred.
- A double press on an auto-locked signal unlocked it: `4` to `1` during the alert. Verified, Radenso's app session 2026-12-16 07:40 to 07:42, with the DS1's own buttons.
- **A lockout made with the button takes effect on the next pass, not the current one.** The alert after "Lockout stored" stayed `1`. The next time the source came on it went `1` to `3` within 0.2 s. Verified. A remote `BTreqMMEM:1` changed the current alert in 2 to 4 s.
- **Without a GPS fix a double press is two single presses**: mute on, then mute off. No lockout and no error. Verified by ear, and the 1 s poll read `1` throughout.
- Once the DS1 announced an auto lockout on a K at 24.113 GHz but kept alerting, and every read stayed `1`, never `4`. Verified, seen once. Why is question 155.

### Lockouts made on the DS1

- Radenso's app sent no writes while the DS1's own buttons muted, locked, and unlocked. The results came only as field 7 changes in alert notifications. Verified, 2026-12-16.

### Self-muting

- **The DS1 can change its own mute state.** It reported an alert unmuted after a manual mute, with no input. Verified. The likely cause is its own speed and auto muting, which with no GPS speed can apply to every alert. Inferred.
  - Low speed mute: byte 3 (general), byte 72 (MRCD), byte 79 (Ka). `0` is off, otherwise a speed.
  - Auto mute: byte 61, with start at 62, volume at 63, all bands at 80.
  - K notch value `3` at byte 67 is Mute all.
- Show the mute state the DS1 reports. Don't keep re-sending `BTreqMUTE:1` to hold a mute.
- Lockout settings sit at bytes 45, 46, 69, 75, and 78. Byte 69 Verified, the rest Inferred.

## Settings

- `BTreqSETC:<n>=<v>` uses the byte offset below as `<n>`. Verified with `BTreqSETC:69=1`, which changed byte 69 and nothing else.
- Uniden's sensitivity byte (1) doesn't line up. A DS1 set to Custom read as Highway with the Uniden layout. Verified. In the DS1 layout byte 0 is mode (Verified) and byte 1 is voice (Inferred).
- Display color is byte 30, not 53. Inferred. One unit read `0` (Red in this map) while its screen looked Blue, so check before relying on it.

Settings 1 layout. The Status column says how each row is known. **Verified** rows were changed on a real DS1 and seen in Settings 1. **Read** rows are Inferred names whose values in our Auto read above fit the name, without a one-change test. Everything else is Inferred from Radenso's app. **Action** rows are one-shot writes, not stored values. They read back `0` and can't be undone.

| Byte | Setting | Values | Status |
|---|---|---|---|
| 0 | Mode | 0 Auto, 1 Custom. Radenso's app says "Auto City" | Verified, menu Custom to Auto changed it `01` to `00` |
| 1 | Voice | 0/1 | Inferred |
| 2 | Frequency display | 0/1 | Inferred |
| 3 | Low speed mute | 0 off, else speed in the unit's units | Inferred |
| 4 | Overspeed warning | 0 off, else speed | Inferred |
| 5 to 11 | Laser, Ka, MRCD, K, X, POP Ka, POP K | 0/1 each | Read |
| 12, 13, 14 | Ka, K, X sensitivity | integer | Inferred |
| 15, 16 | Ka width, K width | 0 Wide, 1 Narrow, 2 Segment | Inferred |
| 17 to 25 | Ka segments 1 to 9 | 0/1 each | Inferred |
| 26, 27, 28 | Ka filter, K filter, TSR filter | 0/1 | Inferred |
| 29 | Brightness | 0 Auto, 1 Bright, 2 Dim, 3 Dimmer | Inferred |
| 30 to 35 | Color: display, laser, Ka, MRCD, K, X | 0 Red, 1 Blue, 2 White, 3 Gray, 4 Pink, 5 Purple, 6 Green, 7 Amber | Inferred |
| 36 | Idle display | 0 Scan, 1 Time, 2 Smart, 3 Dark, 4 Speed | Inferred |
| 37 | Sub display | 0 Off, 1 Speed, 2 Compass, 3 Speed and Compass, 4 Altitude | Inferred |
| 38 to 42 | Tone: laser, Ka, MRCD, K, X | tone number minus 1 (tones 1 to 10) | Inferred |
| 43 | GPS | 0/1 | Read |
| 44 | GPS signal announce | 0/1 | Inferred |
| 45 | Auto lockout | 0/1 | Read |
| 46 | Lockout limit | value times 50, 0 is no limit. See below the table | Inferred |
| 47 | **Action: set home** | write 1. Risky | Inferred |
| 48, 49, 50 | Red light camera, speed camera, red light and speed camera | 0/1 | Inferred |
| 51 | Alert distance | 0 Auto, 1 Short, 2 Medium, 3 Long | Inferred |
| 52 | Red light camera auto mute | 0 to 200. See below the table | Inferred |
| 53 | **Action: delete all user marks** | write 1. Risky. Uniden's 53 is display color | Inferred |
| 54 | **Action: delete all GPS lockouts** | write 1. Risky | Inferred |
| 55 | Region | 0 US, 1 Canada, 2 Australia | Inferred |
| 56 | GMT offset | 0 to 24 | Inferred |
| 57, 58 | DST, 24-hour clock | 0/1 | Inferred |
| 59 | Units | 0 mph, 1 km/h | Inferred |
| 60 | Auto power off | value times 15 minutes | Inferred |
| 61 | Auto mute | 0/1 | Inferred |
| 62 | Auto mute start | value plus 1 (1 to 3) | Inferred |
| 63 | Auto mute volume | value times 10 (0 to 50) | Inferred |
| 64 | Open | | Inferred |
| 65 | Volume | 0 to 9 | Inferred. Changed `02` to `01` once, cause not logged |
| 66 | Open | | Inferred |
| 67 | K notch | 0 Off, 1 Block weak, 2 Block all, 3 Mute all | Inferred |
| 68 | K notch display | 0/1 | Inferred |
| 69 | Lockout bands | 0 K and X, 1 All | Verified, written `1`. Ka lockouts worked after |
| 70 | Ka frequency voice | 0/1 | Inferred |
| 71 | Alert priority by signal | 0/1 | Inferred |
| 72 | MRCD low speed mute | 0 off, else speed | Inferred |
| 73 | Bogey tone | 0 to 3, or 255 | Inferred |
| 74 | Gatso | 0/1 | Inferred |
| 75 | Lockout window | 0 is 10 MHz, 1 is 15 MHz, 2 is 20 MHz | Inferred |
| 76 | Auto speed | speed | Inferred |
| 77 | Red speed chime | 0/1 | Inferred |
| 78 | Auto learn or unlearn lockout | 0/1 | Inferred |
| 79 | Ka low speed mute | 0 off, else speed | Inferred |
| 80 | Auto mute all bands | 0/1 | Inferred |

- **Lockout limit (46).** The [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=8) offers a home auto lockout radius of No Limit, 50, 100, 150, or 200 miles. Documented by the manufacturer. That fits value times 50 with 0 as no limit. Whether the unit changes in km/h mode is open, question 89.
- **Red light camera auto mute (52).** The [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=9) offers Off, 55 to 70 mph in steps of 5, or 90 to 110 km/h in steps of 10. Documented by the manufacturer. The display units follow the Units setting. Radenso Nexus (`app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java` in the [public source](https://github.com/nolimits-enterprises/RadensoNexus/blob/e04a49cbef5914ad6d0e56f7930687170752b9f6/app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java)) writes the speed itself for both, but labels both mph. Inferred. The stored scale on a real DS1 is open, question 89.

## Common client mistakes

Each of these was found in a real third-party client in 2026-12. The fix is on this page.

- **Scanning by service UUID or by Uniden names.** The DS1 advertises no service UUIDs, and its name is `DS1@xx`, not `R4`, `R8`, or `R9`. Match the name prefix `DS1`. See Finding the detector.
- **Showing "connected" before the bond.** The notify write fails with ATT error 15 and the link drops in milliseconds. Wait for the Alerts subscription or a first Alerts read. See Pairing and connecting.
- **Sending Uniden settings.** `BTreqSETC` indexes mean other things on a DS1, and some erase data. Gate every Uniden settings path on the model. See Safety first.
- **Drawing a front arrow.** Field 6 is always `0`. The DS1 has no arrows, so draw none.
- **Waiting for alert notifications that never come.** Poll Alerts and telemetry about once a second, one read at a time, each with a timeout.
- **Muting a locked-out signal**, including a mute sent right after your own `BTreqMMEM:1`. Never send `BTreqMUTE:1` to a slot at `3` or `4`. See `BTreqMUTE` and `BTreqMMEM`.
- **Sending a lockout with the phone's GPS fix.** The DS1 needs its own fix, telemetry status `C`.
- **Building the lockout code from a stale frequency**, or matching exactly. The live slot drifts by 1 to 2 MHz. Build the code from the live slot.
- **Showing "locked out" when the command was sent.** No reply comes. Only field 7 reading `3` proves it, 2 to 6 s later.
- **Showing a gun ID on laser.** The DS1 sends `00.0000`. Show plain "Laser".

## Quirks

- Reading the `0x2901` descriptors and then settings right after connecting got no answer, and the link hung. Read only what you need. Verified.
- Polled reads sometimes stop answering after several minutes, more often with a phone relayed at the same time. Bound every read and reconnect. Verified. Overlapping GATT operations are one likely cause. Inferred.
- An Android phone keeps the name it saw at bonding. After a relay switches between a DS1 and a Uniden, an app may skip it until re-paired. Verified.
- Firmware updates go over Bluetooth through the official Android app, or over USB with Radenso's desktop tools. Inferred. Out of scope.

Radenso and DS1 are trademarks of their owners. Not affiliated with or endorsed by Radenso.
