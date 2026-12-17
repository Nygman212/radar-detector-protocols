# TMG laser jammer (early, partial)

**This page is early and partial.** It comes from early captures of one TMG CPU with the TMG Defender Lite Android app, with no jammer heads connected, and the control unit ignored every command the app sent. Verified so far: the classic Bluetooth pairing and serial channel, the firmware banner, the `C` heartbeat, the status frames, and the bytes the app sent. Not verified: what any command does, and anything involving heads. Read it as a description of the link and the bytes on it, not as a working control protocol. What's missing is in [`../OPEN-QUESTIONS.md`](../OPEN-QUESTIONS.md#tmg-laser-jammer).

The TMG is a laser jammer with a control unit (CPU) and separate heads. Unlike every other device in this repo it uses **classic Bluetooth (BR/EDR) with the Serial Port Profile**, not Bluetooth LE. The link is a plain serial stream of short ASCII lines and a few binary frames.

Each fact is tagged **Verified** (seen on our own unit) or **Inferred** (from a pattern, not yet confirmed). A heading tagged Verified covers everything under it.

Every example on this page was captured from our own TMG CPU, firmware `JMGB240304`, with an Android HCI snoop log of the TMG Defender Lite app. No heads were connected. The CPU's update light was blinking red, including after a power cycle. Its Bluetooth address is not shown.

No reference client, decoder, or test vectors yet. They wait until the CPU is seen acting on a command.

## Main flow

Pair, open the serial channel, read the banner, and receive the heartbeat. The app's commands got no answer.

```mermaid
sequenceDiagram
    participant P as Phone (TMG Defender Lite)
    participant T as TMG CPU, name LD
    P->>T: Classic Bluetooth pairing, PIN 1234
    P->>T: Open RFCOMM, server channel 1
    T-->>P: 13 0D 0A
    T-->>P: F/W Version: JMGB240304, CR LF
    T-->>P: 11 0D 0A
    loop About every 400 ms
        P->>T: JMTR#
    end
    loop About once a second
        T-->>P: C
    end
    P->>T: AA A1 5E 0D 0A, an app button
    Note over P,T: No reply, no change on the CPU
```

## Finding and pairing (Verified)

- Classic Bluetooth, not LE. It won't show up in a Bluetooth LE scan.
- Name `LD`.
- Legacy PIN pairing. Our unit accepted `1234`. `0000` failed with an authentication failure (HCI status `05`).
- After the first pairing the phone reused the stored link key, with no PIN, on a reconnect.

## Serial channel (Verified)

- Serial Port Profile over RFCOMM, server channel 1 (DLCI 2).
- Text lines end in CR LF (`0D 0A`). The phone's own text commands had no terminator.
- One RFCOMM frame can carry part of a line. Buffer until CR LF. The banner came in seven frames, with the version line split across three.

## Message reference

| Message | Name | Direction | Captured example |
|---|---|---|---|
| `13 0D 0A` | start of banner | TMG to phone | `13 0D 0A` |
| `F/W Version: ...` | firmware banner | TMG to phone | `F/W Version: JMGB240304` |
| `11 0D 0A` | end of banner | TMG to phone | `11 0D 0A` |
| `C` | heartbeat | TMG to phone | `43` |
| `JMTR#` | periodic request | phone to TMG | `4A 4D 54 52 23` |
| `JMTW#<n>` | slider write | phone to TMG | `JMTW#6` |
| `SLTW#<nn>` | slider write | phone to TMG | `SLTW#60` |
| `AA <code> <~code> 0D 0A` | button | phone to TMG | `AA A1 5E 0D 0A` |

### TMG to phone

#### Banner (Verified)

TMG to phone, as soon as the RFCOMM channel opens. Sent again on every reconnect and after a power cycle.

```text
13 0D 0A                                                      byte 13, CR LF
46 2F 57 20 56 65 72 73 69 6F 6E 3A 20 4A 4D 47 42 32 34 30 33 30 34 0D 0A
F  /  W     V  e  r  s  i  o  n  :     J  M  G  B  2  4  0  3  0  4  CR LF
11 0D 0A                                                      byte 11, CR LF
```

- `13` and `11` are the ASCII XOFF and XON characters. That they bracket the banner on purpose is Inferred.
- `JMGB240304` is the firmware version string. That `240304` is a date is Inferred.

#### `C` heartbeat (Verified)

TMG to phone, about once a second for the whole session, with or without the app sending anything.

```text
43              "C", alone in its frame
43 0D 0A        "C" CR LF, sometimes
0D 0A           a bare CR LF, about every 40 s
```

- Nothing else came from the TMG in any session: no reply to any command, and no frame when buttons on the CPU itself were pressed (volume up and down, RCV on and off, test mode on and off).
- What `C` means is question 162.

### Phone to TMG

None of these got a reply, and none changed anything on the CPU. See Status.

#### `JMTR#` (Verified as sent)

Phone to TMG, about every 400 ms for the whole session. Five ASCII bytes, no terminator.

```text
4A 4D 54 52 23      "JMTR#"
```

Never answered. That it asks for a value the app shows is Inferred from the `W` in the two writes below and the `R` here.

#### `JMTW#<n>` and `SLTW#<nn>` (Verified as sent)

Phone to TMG, when one of two sliders in the app moved. ASCII, the value in decimal, no terminator.

```text
4A 4D 54 57 23 36           "JMTW#6"     then JMTW#9, JMTW#3
53 4C 54 57 23 36 30        "SLTW#60"    then SLTW#80, SLTW#90, SLTW#45, SLTW#30
```

What each slider sets is question 161.

#### Button frames (Verified as sent)

Phone to TMG, one frame per tap of an app button. Three bytes and CR LF. The third byte is the second byte inverted, so the two always add up to `FF`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `AA` |
| 1 | 1 | code | `A1`, `A2`, `A4`, `A5` seen |
| 2 | 1 | check | `FF` minus the code |
| 3 | 2 | end | `0D 0A` |

```text
AA A1 5E 0D 0A      A1 + 5E = FF. Tapped as RCV
AA A2 5D 0D 0A      tapped as SLP
AA A4 5B 0D 0A      tapped as VOL+
AA A5 5A 0D 0A      tapped as VOL-
```

- The button names come from the order the tester tapped them. Inferred. `A3` wasn't seen.

#### Firmware update (Verified)

The app's two update buttons (ALGO Update and CTRL Update) sent nothing over the serial link. The app only tried its download server, and both updates failed. Out of scope beyond that.

## Laser alerts (Inferred)

TMG to phone. Not captured yet: these are the frames and names TMG apps on Android expect. Treat them as Inferred until a capture with heads connected shows them.

```text
AA  gg  ~gg  0D 0A
```

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `AA` |
| 1 | 1 | gg | bit 7: `0` front, `1` rear. Bits 0 to 6: gun ID, `50` to `71` |
| 2 | 1 | check | bitwise NOT of `gg` |

- **Clear:** `AA 40 BF` (front) or `AA C0 3F` (rear). Either one ends the alert in both directions.
- No head number, jam flag, or pulse rate in the frame.
- Show the raw ID for any value not in the table.

| Gun ID | Front | Rear | Gun |
|---|---|---|---|
| `50` | `AA 50 AF` | `AA D0 2F` | LTI UltraLyte 20/20 |
| `51` | `AA 51 AE` | `AA D1 2E` | Laser Atlanta |
| `52` | `AA 52 AD` | `AA D2 2D` | LTI Marksman or UltraLyte 20/20 |
| `53` | `AA 53 AC` | `AA D3 2C` | Stalker LZ-1 |
| `54` | `AA 54 AB` | `AA D4 2B` | Kustom PL3 or Pro-Lite |
| `55` | `AA 55 AA` | `AA D5 2A` | Laser Atlanta or Kustom PL2 |
| `56` | `AA 56 A9` | `AA D6 29` | LAVEG |
| `57` | `AA 57 A8` | `AA D7 28` | Riegl LR90-235/P |
| `58` | `AA 58 A7` | `AA D8 27` | TraffiPatrol XR |
| `5A` | `AA 5A A5` | `AA DA 25` | LTI TruCAM |
| `5B` | `AA 5B A4` | `AA DB 24` | Kustom PL1 |
| `5C` | `AA 5C A3` | `AA DC 23` | Traffipax Traffisection |
| `5D` | `AA 5D A2` | `AA DD 22` | Traffic Observer LMS291/221 |
| `5E` | `AA 5E A1` | `AA DE 21` | LTI TruSpeed |
| `5F` | `AA 5F A0` | `AA DF 20` | TSS Laser 500 |
| `60` | `AA 60 9F` | `AA E0 1F` | Vitronic PoliScan Speed |
| `61` | `AA 61 9E` | `AA E1 1E` | NJL SCS-102 |
| `62` | `AA 62 9D` | `AA E2 1D` | TraffiPatrol XR |
| `63` | `AA 63 9C` | `AA E3 1C` | Riegl FG21-P |
| `64` | `AA 64 9B` | `AA E4 1B` | Unipar SL700 |
| `65` | `AA 65 9A` | `AA E5 1A` | LTI TruSpeed S |
| `66` | `AA 66 99` | `AA E6 19` | LTI TruSpeed S |
| `67` | `AA 67 98` | `AA E7 18` | Laser Ally |
| `68` | `AA 68 97` | `AA E8 17` | Elite 1500 |
| `69` | `AA 69 96` | `AA E9 16` | Laser Ally |
| `6A` | `AA 6A 95` | `AA EA 15` | Laser Ally |
| `6B` | `AA 6B 94` | `AA EB 14` | DragonEye |
| `6C` | `AA 6C 93` | `AA EC 13` | Kustom PL4 |
| `6D` | `AA 6D 92` | `AA ED 12` | LaserCam 4 |
| `6E` | `AA 6E 91` | `AA EE 11` | LaserCam 5 |
| `6F` | `AA 6F 90` | `AA EF 10` | Photo Camera |
| `70` | `AA 70 8F` | `AA F0 0F` | Stalker LR |
| `71` | `AA 71 8E` | `AA F1 0E` | Stalker XLR or RLR |

No captured example yet.

## Status (Verified)

- **The CPU ignored every command.** Every button frame, both sliders, and `JMTR#` got no reply and changed nothing the tester could see on the CPU. Each button frame was sent once or twice, in two sessions and again after a power cycle.
- No heads were connected, and the update light blinked red throughout. Either could be why. So could this firmware. Question 159.
- Until a CPU with heads is seen acting on a command, treat every phone-to-TMG frame on this page as **risky**: the bytes are real, what they do isn't known.

TMG is a trademark of its owner. Not affiliated with or endorsed by its maker.
