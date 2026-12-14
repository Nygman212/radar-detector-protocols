# Escort family: Redline 360c, MaxCam 360c, Cobra RAD 700i

Escort's Bluetooth detectors use short binary frames that start with `F5`. The Cobra RAD 700i uses the same frames and the same official app, so it's documented here as an Escort-family device.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from patterns or published notes, not yet confirmed). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

Before settings writes work, the detector and client run a two-way challenge and response login. **This repo doesn't document how the answers are computed and doesn't publish keys.** It only names the opcodes so a parser can recognize them.

Spelling: prose uses Redline and MaxCam. Strings the detector itself sends are quoted exactly, for example `REDLINE 360c` and `MAXcam360`.

## Model differences at a glance

| | Redline 360c | MaxCam 360c | Cobra RAD 700i |
|---|---|---|---|
| Alert frame | `A9`, 5-byte records | `82`, 4-byte records | `82`, 4-byte records |
| Direction in alerts | location in record open | none in `82` | none (no arrows) |
| Mute `9E 01` | works | works | works |
| Unmute `9E 00` | **no unmute** (echoed, ignored) | not confirmed | works |
| Lockout `80` / unlock `81` | Inferred | Inferred | works, needs GPS fix |
| Settings map | full map below | Redline map assumed | partial map below |
| Laser frequency field | `00 00` | `00 00` | gun pulse rate |
| Family byte in `95` | `00` | `00` | `03` |

Other Escort models (Max 4, Max 360, Max 360c, Max 360 MKII, Redline Ci 360c) haven't been tested. Whether they use this protocol is an open question.

## Framing (Verified)

```text
F5  len  cmd  data...
```

- `F5` starts every frame.
- `len` counts `cmd` plus data. It doesn't count `F5` or itself.
- `cmd` always has bit 7 set. Data bytes can have bit 7 set too, so don't reject them.
- No checksum and no end byte.
- Notifications can split a frame (20-byte chunks) or carry several. Buffer until you have `len + 2` bytes.
- Strings are ASCII, ending in `00` inside the length.

## Finding the detector

- **Redline 360c.** Name `REDLINE 360c`. Advertises service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. No manufacturer data. Verified.
- **MaxCam 360c.** One address, two adverts: `ESCORT MAXcam 360c` with the detector service, and `MAXcam360` with the detector service plus `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Public address. Keeps advertising while its bonded phone is away. Verified.
- **Cobra RAD 700i.** Name `RAD 700i`. Verified. Stops advertising while a phone holds its connection. Inferred.
- For Escort, filter on the service UUID, not the name. Verified.
- No pairing-mode marker seen in any advert.

## Pairing and connecting

- Every characteristic in the detector service needs an encrypted, bonded link. Device Information reads don't. Verified.
- "Just Works" bonding with Secure Connections works on both Escorts with no button press, in 1 to 3 seconds. Verified.
- **MaxCam: delete your bond before each connect.** Reconnecting with saved keys hangs. A fresh pairing works every time. It also often fails 1 to 3 connection attempts before one succeeds. Verified.
- **Always finish the login.** After a session that paired and sent a status request with no login, a Redline refused the same client for over ten minutes while other centrals could still connect. Verified. That only a power cycle clears it is Inferred.
- **Redline pre-login step.** The official app performs an extra step before the login on the Redline 360c. Details are withheld for now while we follow up with the manufacturer.
- The Redline drops an idle link after 30 to 60 seconds. Verified.

## GATT

Detector service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. Characteristic UUIDs count up from the service and share the suffix `-31ee-42ab-be6a-9be0837aa344`.

- `b5e22dea`. Write. Client to detector `F5` frames. Verified.
- `b5e22deb`. Notify. Detector to client `F5` frames. On the MaxCam a read returns the last frame sent. Verified.
- `b5e22dec` to `b5e22df2`. Seven more characteristics, Redline only (write, notify and read, write and read, in turn). Verified present. Purpose open.
- The MaxCam has only `...dea` and `...deb`. Verified.
- Cobra: writes go to one characteristic and frames come back on another, the same pattern as the Escort pair. Verified. Its service and characteristic UUIDs are an open question.
- MaxCam second service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`: advertised, but not found after connecting. Dash cam control is Inferred. See Dash cam.

Device Information on the Redline (Verified):

- Manufacturer Name `ESCORT, Inc.`, Model Number `RL360CV2`, Hardware Revision `1.0`.
- Firmware Revision `0x2A26` `2.1` and Software Revision `0x2A28` `8.43`. Which one is the detector firmware is open. Likely `2.1`. Inferred.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x005C`, version `0x0100`.
- Serial Number: present. Never publish yours.

## Startup sequence

What works from a third-party client on the MaxCam and the Cobra. Verified.

1. MaxCam: delete any old bond. Connect, pair, turn on notifications on `...deb`.
2. Send status `F5 01 94`. Reply `F5 02 99 <s>`.
3. Run the login both ways: your challenge `A3`, the detector's answer `A2`, then `F5 01 A5`, the detector's challenge `A1`, your answer `A4`, and `F5 02 A3 00` on success. The MaxCam didn't send its challenge until it got `A5`.
4. Read model `91`, version `89`, GPS `97`, and all settings `F5 02 84 00`.
5. Poll status about once a second. Handle alerts as they arrive.

The official app, after the login, reads status, model, all settings, setting info `82` for each setting, GPS, version, capabilities `AC`, band enables `86`, and on the Redline the K filter group `D1` and `D3`. It then sends speed updates about once a second. Verified.

## Commands, client to detector

Full list with risk classes in `opcodes.yaml`.

Verified:

- `F5 01 94` status. Reply `99`.
- `F5 01 91` model. Reply `95`.
- `F5 01 89` version. Reply `92`.
- `F5 01 97` GPS fitted. Reply `F5 02 81 01` (GPS present).
- `F5 01 A6` connection delay. Reply `F5 03 A4 05 00`.
- `F5 01 AC` display capabilities. Reply `F5 02 A8 07`.
- `F5 02 84 00` all settings. Reply `8A`.
- `F5 02 82 <n>` setting info. Reply `8B <n> <allowed values>`.
- `F5 03 83 <n> <v>` change setting. Reply `F5 03 8A <n> <v>`. Ignored until the login finishes.
- `F5 01 86` read band block. Reply `8C`.
- `F5 <len> 85 <block>` write band block. Reply `8C` with the same bytes. See Band block.
- `F5 03 93 <m1> <m2>` write marker bits (Redline). Reply `F5 03 97 <m1> <m2>`.
- `F5 03 D0 <id> <v>` write one K filter setting (Redline). Reply `F5 03 AC <id> <v>`.
- `F5 02 D1 00` read all K filter settings (Redline). Reply `AC` with id and value pairs.
- `F5 02 D3 <id>` read one K filter setting's range (Redline). Reply `F5 05 AE <id> 00 00 01`, meaning 0 or 1.
- `F5 02 9E 01` mute. `F5 02 9E 00` unmute on the Cobra only. See Mute.
- `F5 01 80` lock out the current alert, `F5 01 81` unlock. Cobra. See Lockout.
- `A3` and `A4` login frames, 10 data bytes each. `F5 01 A5` login state.
- `F5 03 A9 00 00` speed limit, `F5 03 AA 00 00` actual speed, `F5 02 AB 00` over-speed data. The official app sends `A9` and `AA` about once a second and `AB` every 4 to 5 seconds. The detector answers each `A9` with an empty `F5 01 A9`.

Inferred, from public notes, not tried: `9A` display message, `9B` play tone, `A0` model number, `A8` serial number, `C0` comm init.

Sent by the official app, meaning open, don't send:

- `F5 01 AE` about 7 seconds after each alert ends, and after a lockout tap, to every connected detector. Not a mute.
- `F5 06 AD 03 01 00 <b> <x>` near the end of an alert, to every connected detector. Seen with `38 48`, `18 46`, `00 4B`.
- `AF`.

## Replies, detector to client

- `99` status. `F5 02 99 <s>`. See Status byte. Verified. A longer `99` frame (len 8) also arrives during alerts. Verified. Public notes say the extra bytes are alert records. Inferred.
- `95` model. Family byte, then name: `F5 15 95 00 "ESCORT MAXcam 360c" 00`, `F5 0F 95 00 "REDLINE 360c" 00`, `F5 0B 95 03 "RAD 700i"`. Verified. Family `00` Escort and `03` Cobra. Inferred.
- `92` version. MaxCam `F5 18 92 40 "ESCORT MAXcam 360cR23" 00`. Cobra `@M1.2.4.0`. Verified.
- `8A` settings, pairs of number and value. The full dump after `84 00` and after any menu change on the detector. One frame, 43 bytes on the Redline. Verified.
- `8B` allowed values for one setting. For speed settings it's min, max, step instead (`14 A0 05` is 20 to 160 in steps of 5). The list comes in the order the menu shows it, not numeric order. Verified.
- `8C` band block. Verified.
- `97` marker bits, `F5 03 97 <m1> <m2>`. Sent after writes and after setting changes. Verified on the Redline. The Cobra's `F5 03 97 1B 00` after each button press is the same report. Inferred.
- `9B` supported marker mask, `F5 03 9B 1B 21` at connect on the Redline. Verified as sent. Meaning Inferred.
- `9E` echo of the mute frame. Cobra in 60 to 150 ms, Redline in about 0.2 s, MaxCam in 0.3 to 0.7 s. Verified.
- `82` alert list, 4-byte records. `A9` alert list, 5-byte records. Verified.
- `80` front panel button press, `F5 02 80 01`. Every press, with or without an alert. Cobra. Verified.
- `84` lockout acknowledged, `F5 02 84 6F`. `86` unlock acknowledged, `F5 02 86 6F`. Cobra. Verified. `6F` is open.
- `A1` detector's login challenge, `A2` its answer, `F5 02 A3 00` login accepted. Verified.
- `F5 02 A6 01` and `F5 01 A7`: after the login the MaxCam asks for speed limit and over-speed data every 5 and 2 seconds. Verified. Meaning Inferred.
- `AC` K filter values, `AE` K filter range. Redline. Verified.
- `8F`. Seen in app sessions. Meaning open.
- `F0`, `F3`, `F4` unsupported or unknown setting. Inferred.

## Status byte

`F5 02 99 <s>`. Arrives about every 5 seconds in app sessions, or when polled.

- Bit 2 (`0x04`) is mute. Redline and Cobra: `03` normal, `07` muted, back to `03` on unmute. Verified.
- Bit 3 (`0x08`) is set in some sessions (`0B` and `0F` instead of `03` and `07`). Meaning open.
- On a MaxCam the mute bit stayed set from one alert into the next, so treat it as detector state, not per alert. Verified.
- Once, a mute from a third-party client was echoed and worked, but the Cobra's status bit 2 stayed clear. Verified. Use the `9E` echo as well as the status byte.

## Alert records

Accept both forms. Which form a model uses is fixed per model.

### Short form `82`, four bytes per alert (MaxCam, Cobra) (Verified)

- r0, r1: frequency for radar. On the Cobra, laser pulse rate for laser. The MaxCam sends `00 00` for laser.
- r2: band. See Band byte.
- r3: strength. Only `06`, `0C`, `12`, `18`, `1E` seen, steps of 6. A five-step meter scaled to 0 to 31 is Inferred.
- No direction byte.
- `F5 01 82` is the all clear.
- Only one record per frame seen so far. Several per frame is Inferred from the length.

```text
F5 05 82  5A 0E  32  06      MaxCam, Ka, strength 6
F5 05 82  73 0E  32  xx      Cobra, Ka
F5 05 82  58 3C  29  xx      Cobra, K
F5 05 82  7D 00  38  xx      Cobra, laser, 125 pps gun
F5 05 82  00 00  38  xx      MaxCam, laser
F5 01 82                     all clear
```

### Long form `A9`, five bytes per alert (Redline)

- Length gives the count: `F5 01 A9` none, `F5 06 A9` one, `F5 0B A9` two, `F5 10 A9` three. Sent about once a second while alerting. Verified.
- r0, r1: frequency. Verified.
- r2: band, same table as the short form. Verified.
- r3: values `5B`, `36`, `5F` seen. Public notes put strength in bits 0 to 4 and direction in bits 5 and 6 (0 none, 1 front, 2 rear, 3 side). Inferred.
- r4: falls from `1F` to `00` as a signal fades, so likely strength 0 to 31. Inferred. Laser sent `20`.

```text
73 0E 32 5B 1F      Ka
57 3C 29 36 1F      K
00 00 38 5F 20      laser
```

**Several records for one source.** One close Ka source gave the Redline up to three Ka records in one frame, at about 34.676, 34.635, and 34.716 GHz. A Cobra beside it sent one record. Verified. That the extras are receiver images about 40 MHz either side is Inferred. A client can drop a Ka record about 40 MHz from a stronger Ka record in the same frame. Inferred.

### Band byte r2

`(r2 & 0x1F) >> 2` picks: 0 X, 1 Ku, 2 K, 4 Ka, 5 POP, 6 laser, 7 Strelka. The table is Inferred. `0x32` Ka, `0x29` K, and `0x38` laser are Verified on all three models.

- **Bit 5 (`0x20`), Cobra:** clear means the detector is suppressing the alert. A locked-out K went from `0x29` to `0x09` and back on unlock. Verified. Laser under Quiet Drive also showed `0x18`, so it covers more than lockouts. Inferred. A user mute doesn't clear it. Verified. On the Redline and MaxCam it has only been seen set.
- **Bit 6 (`0x40`), photo radar:** the same index picks from a second table: 0 MultaRadar CD, 1 MultaRadar CT, 2 Gatso, 3 VG-2, 4 Robot. Inferred. Not seen on a real signal.
- **Bits 0 and 1** are the top two bits of the frequency. Inferred.

### Frequency

One 16-bit number in MHz, packed as 2 + 7 + 7 bits. Inferred.

```text
MHz = ((r2 & 0x03) << 14) | ((r1 & 0x7F) << 7) | (r0 & 0x7F)
```

- Same as adding 16384 for K or 32768 for Ka.
- Every sample lands in its band: Ka `73 0E` 34.675 GHz, K `57 3C` 24.151 GHz.
- One Ka source matched a reference detector to within 1 MHz. Verified. K hasn't been checked against a reference, so only show a frequency that lands inside its band.

### Laser

- Redline and MaxCam send `00 00` in the frequency field. Verified.
- **Cobra sends the laser gun's pulse rate**, read with the seven-bit rule: `((r1 & 0x7F) << 7) | (r0 & 0x7F)`. Verified. `7D 00` is 125, `64 00` is 100, `00 01` is 128 (not 256), `39 01` is 185. Rates drift a few pps around the gun's setting.

### Direction

- The short form has no direction. Verified.
- Where the Redline's `A9` record carries direction is open.
- The Cobra RAD 700i has no arrows. Inferred.
- Treat direction as absent, not front, when the record has none or the model has no arrows. Draw no arrow rather than a guessed one.

## Mute

- **`F5 02 9E 01` mutes** the Redline, MaxCam, and Cobra during a live alert. The detector echoes the frame. Verified.
- **Redline: no unmute.** `9E 00` is echoed, but status stays `07` and the alert stays muted. Verified.
- **MaxCam:** `9E 00` is echoed. Whether it unmutes is open. Expect the Redline's behavior. Inferred.
- **Cobra: `F5 02 9E 00` unmutes**, on radar and laser. Echoed in about 100 ms, status back to `03`. Verified. A second `9E 01` does not unmute. Verified.
- **Cobra mute button toggles.** Each press sends `F5 02 80 01`, then a settings dump (`8A`, `8C`, `97`). One press mutes, the next unmutes. Flip your mute state on each `80 01`. Verified.
- The detector's own buttons override the client. Wait for the echo or status before showing a change. Verified.
- No per-alert mute flag in the alert records has been found.

## Lockout

- **Cobra: `F5 01 80` locks out the current alert, `F5 01 81` unlocks.** The Cobra acknowledges with `F5 02 84 6F` and `F5 02 86 6F`. Verified.
- The lockout is stored by GPS position and applies on the next encounter. The active alert keeps alerting. Next time, it alerts for a few seconds, then the band byte clears bit 5. After unlock, bit 5 is set again within seconds. Verified.
- **The acknowledgment is not proof.** Without a GPS fix, `84 6F` came back but nothing was locked out. Use band byte bit 5. Lockout needs a GPS fix. Inferred.
- **Cobra buttons during K:** press 1 mutes, press 2 opens the lockout prompt, press 3 locks out. The Cobra sends `84 6F` on lockout and `86 6F` on unlock from its buttons too. Pressing mute on a locked-out alert removes the lockout. Verified.
- Redline and MaxCam: the same `80` and `81` are Inferred. Not tried.

## Settings

- Read all: `F5 02 84 00`, reply `8A` with number and value pairs. Verified.
- Allowed values: `F5 02 82 <n>`, reply `8B <n> <values>`. Verified.
- Write: `F5 03 83 <n> <v>`, confirmed with `F5 03 8A <n> <v>` within about 0.2 s. Ignored before the login. Verified.
- Numbers below are hex. **Setting numbers and values differ by model.** Read `8B` before writing.

### Redline 360c (Verified unless marked)

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK |
| `02` | Brightness | `00` Dark, `01` Min, `02` Med, `03` Max, `04` Auto |
| `04` | Pilot | `0A` full word and scanning bar, `00` scanning bar off. Mapping Inferred |
| `06` | Meter mode | `00` Standard, `04` Standard FR1, `05` Standard FR2, `02` Spec, `06` Spec FR1, `07` Spec FR2, `08` Expert, `03` Simple. No `01` |
| `07` | Auto mute | `00` Off, `02` Low, `03` Med, `04` High |
| `08` | Tones (Inferred) | Allowed `00 02 03`. Value names open |
| `09` | Laser shifter | `00` Off, `01` Receive only, `02` Unlimited, `04` 6 s, `05` 8 s, `06` 10 s. `03` as 4 s is Inferred |
| `0A` | Voice | `00` Off, `01` On |
| `0D` | Auto power off | `00` Off, `02` 1 h, `03` 2 h, `04` 4 h, `05` 8 h |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0F` | GPS filter | `00` Off, `01` On |
| `10` | AutoLearn (Inferred) | Allowed `00 01` |
| `13` | Cruise alert | mph value, `00` Off. Range 20 to 160, step 5 |
| `14` | Over speed | mph value, `00` Off. Range 20 to 160, step 5 |
| `15` | Language | `00` English, `01` Spanish |
| `16` | Display color | `00` Amber, `01` Red, `02` Green, `03` Blue |
| `17` | Speed display (Inferred) | Allowed `00 01` |
| `1A` | User mode | `00` Novice, `01` Advanced |
| `1B` | Arrow mode | `01` Single, `02` Multiple, `04` Band |
| `1C` | Over speed limit | `00` Off, `01` At limit, `02` +5, `03` +7, `04` +10, `05` +15, `06` +20, `07` +25 |
| `23` | Interface mode | `01` Mode 1, `02` Mode 2 |

Sensitivity is the only setting confirmed with two identical `8A` frames. Verified.

When the user steps cruise alert or over speed down, the official app sent `00`, which turned the alert off. Verified. Write the mph value you want directly.

**K filter group, Redline.** Written with `F5 03 D0 <id> <v>`, confirmed with `AC <id> <v>`. Each is `00` off or `01` on. Verified.

- `02` K filter.
- `03` K notch.
- `05` K notch 2.
- `06` a second K notch control, off by default. Name Inferred.

**Marker bits, Redline.** Written with `F5 03 93 <m1> <m2>`, confirmed with `97`. A set bit shows that marker type. Verified.

- m1 bit 0 (`0x01`) red light camera, bit 1 (`0x02`) speed camera, bit 3 (`0x08`) speed trap, bit 4 (`0x10`) other.
- m2 bit 0 (`0x01`) red light and speed camera, bit 5 (`0x20`) air patrol.
- Other bits never used. The `9B 1B 21` mask at connect matches the used bits. Inferred.

### MaxCam 360c

- Same setting numbers as the Redline, from the same menu. Inferred.
- Allowed values read from the unit: `01` `00 01 06 05`, `16` `03 02 01 00`, `1B` `01 02 04`. Verified.
- Sensitivity write `F5 03 83 01 05` read back `8A 01 05`, restored with `01 00`. Verified.

### Cobra RAD 700i (Verified unless marked)

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `07` Low, `08` Medium, `09` High, `0A` Extreme |
| `07` | Auto mute | `00` Off, `01` On |
| `13` | Cruise alert | mph value, 20 to 45 seen. `00` Off is Inferred |
| `16` | Display color | `01` Red, `02` Green, `03` Blue, `06` Yellow, `07` White |
| `25` | Screen saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `29` | Quiet Drive | `00` Off, `01` On |

- The official app also reads `02`, `0A`, `0E`, `10`, `14`, `15`, `24`, `26`, `28`, `2B`, `2C` at link-up. Their meaning is open.
- The sensitivity button cycles Extreme, High, Medium, Low, Auto. Verified.
- With Quiet Drive on, laser goes quiet by itself after a few seconds, with no mute frame and no status change. Verified.
- Volume is a physical dial. No volume control over BLE. Verified.
- The Cobra has GPS, but no speed appears in any frame. Verified.

### Band block

Read with `F5 01 86`. Written whole with `85`, echoed back in `8C`. Always write back every byte you read.

**Redline, six bytes**, `F5 07 85 b0 b1 b2 b3 b4 b5`. Default `20 02 3A 79 00 00`. Verified:

- b0 bit 0 Expand, bit 2 Ka Super Wide, bit 3 POP, bit 5 laser. Bit 1 is a band toggle, off by default. Which band is open.
- b1 bit 1 TSR.
- b2 bits 0 to 6: Ka segments 1 to 7. b3 bits 0 to 2: Ka segments 8 to 10.
- b3 bits 3 to 6: K segments 1 to 4.
- b4 bit 1 MRCD, bit 2 MRCT.
- b5 bit 1 another MultaRadar toggle. Mesta Fusion is Inferred.

**Cobra, five bytes**, `F5 06 85 <b0> 00 00 00 <b4>`. Default `26 .. .. .. 06`. Verified unless marked:

- b0 bit 1 Ka, bit 2 Ka Super Wide, bit 5 laser. Bit 0 Expand is Inferred.
- b4 `06` Multi Radar on, `00` off. The Cobra's own menu has one Multi Radar switch. The official app shows separate MRCD and MRCT switches that send `02` and `04`. Whether the Cobra honors one without the other is open.

**MaxCam**, five bytes seen: `8C 22 02 3A 39 00`. Same layout as the Redline's first five bytes. Inferred.

## Dash cam (MaxCam 360c)

Dash cam control over BLE is in scope. Video transfer over Wi-Fi is not.

- The `MAXcam360` advert carries a second service, `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Verified.
- It wasn't found after connecting to the detector. How to reach it is open.
- Camera controls such as emergency clip and microphone are Inferred from the manual.

## Quirks

- **MaxCam speed requests.** After the login the MaxCam asks for speed data (`A6 01`, `A7`). A client that doesn't answer gets dropped about every 3 minutes. Verified. The official app pushes `A9`, `AA`, and `AB` instead. Sending those may keep the link up. Inferred.
- The MaxCam drops the link after about 2 minutes with no login. Verified.
- **The Cobra can stop advertising after a client loses power mid-session.** It happened about 1 time in 16. Only a power cycle of the Cobra brings it back. Verified.
- A Cobra button press with no alert sent `F5 02 80 01`, then `F5 03 8A F7 F4`. `F7 F4` is open. Verified.
- On the detector: hold MRK and MUTE at power-on to show serial and version. Hold MRK and BRT to restore defaults. Inferred, from the manual.

Escort, Redline, MaxCam, Drive Smarter, Cobra, and RAD 700i are trademarks of their owners. Not affiliated with or endorsed by Escort, Cobra, or Cedar Electronics.
