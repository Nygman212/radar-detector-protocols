# Cobra: RAD 700i, RAD 490i

The Cobra RAD 700i and RAD 490i use the Escort `F5` framing and the Escort login, and work with the same official app. Read [`../escort/PROTOCOL.md`](../escort/PROTOCOL.md) first for the shared parts: framing, pairing, the login, the startup sequence, the status byte, and the alert record layout. This page covers what is Cobra-specific.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from patterns or published notes, not yet confirmed). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

## Models

| Model | Status |
|---|---|
| RAD 700i | Documented on this page |
| RAD 490i | Documented on this page. Lockout not tested |

Other Cobra models will go here as captures come in.

## Differences from the Redline and MaxCam

| | Redline 360c | MaxCam 360c | Cobra RAD 700i | Cobra RAD 490i |
|---|---|---|---|---|
| Alert frame | `A9`, 5-byte records | `82`, 4-byte records | `82`, 4-byte records | `82`, 4-byte records |
| Direction in alerts | location in record open | none in `82` | none (no arrows) | none |
| Mute `9E 01` | works | works | works | echoed, status `07` |
| Unmute `9E 00` | **no unmute** (echoed, ignored) | not confirmed | works | echoed, effect open |
| Lockout `80` / unlock `81` | Inferred | Inferred | works, needs GPS fix | no GPS, open |
| GPS `97` reply | `81 01` | `81 01` | GPS fitted | `81 00` |
| Settings map | full map | Redline map assumed | partial map below | map below |
| Display color setting | yes | yes | yes | no |
| Laser frequency field | `00 00` | `00 00` | gun pulse rate | gun pulse rate |
| Family byte in `95` | `00` | `00` | `03` | `00` |
| Band block | 6 bytes | 5 bytes seen | 5 bytes, one MultaRadar setting | 5 bytes |

## Finding the detector

- RAD 700i: name `RAD 700i`. Verified. Stops advertising while a phone holds its connection. Inferred.
- RAD 490i: name `RAD 490i`. Advertises the Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`. Public address. Verified.
- **Filter on the name or the Cobra service, not the family byte.** The Escort M2 dash cam also advertises the Cobra service id but is not a detector. Skip it. See "Not a detector: Escort M2 dash cam" on the Escort page.

## Services and characteristics

### RAD 490i (Verified)

- Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`.
- Inside it, the Escort characteristic ids:
  - `b5e22dea-31ee-42ab-be6a-9be0837aa344`. Write. Client to detector `F5` frames.
  - `b5e22deb-31ee-42ab-be6a-9be0837aa344`. Notify. Detector to client `F5` frames.
- Each has a user description descriptor `2901`.
- The official app connected and logged in with no pairing. Whether the link needs bonding is open.
- A third-party client logs in the same way and stays linked. Verified.

Device Information on the RAD 490i (Verified):

- Manufacturer Name `Cobra Electronics`, Model Number `ESCD5`, Software Revision `M0.1.1.10`.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x800E`, version `0x0100`.
- Regulatory Certification `0x2A2A` and Serial Number present.

### RAD 700i

- Writes go to one characteristic and frames come back on another, the same pattern as the Escort pair. Verified.
- That it uses the same service and characteristic ids as the RAD 490i is Inferred.

## Identity

- RAD 700i `95` model reply: `F5 0B 95 03 "RAD 700i"`. Verified.
- RAD 490i `95` model reply: `F5 0B 95 00 "RAD 490i" 00`. Verified.
- **The family byte doesn't mean Cobra.** The RAD 700i sends `03`, the RAD 490i sends `00`, the same as the Escort models. Identify by name or service. Verified.
- RAD 700i `92` version reply: `@M1.2.4.0`. Verified.
- RAD 490i `92` version reply: `F5 0C 92 40 "M0.1.1.10" 00`, the same as its Device Information Software Revision. Verified.

## Login order (RAD 490i) (Verified)

The same order as the MaxCam: your `A3`, the detector's `A2`, your `A5`, the detector's challenge `A1`, your `A4`, then `F5 02 A3 00`. The RAD 490i waits for `A5` before it sends `A1`.

## Other replies (RAD 490i) (Verified)

- `97` GPS: `F5 02 81 00`. No GPS fitted is Inferred.
- `AC` display capabilities: `F5 02 A8 05`. The Escort models send `07`.
- `D1 00`: no reply.
- After the login: `F5 02 A6 03` three times in the first 3 seconds, and no `A7`. The Escort models send `A6 01`. Meaning open.

## Keepalive

- Follow the Escort startup sequence, then poll status `F5 01 94` about once a second. Verified.
- The RAD 700i has GPS, but no speed appears in any frame. Verified.

## Replies seen only on the RAD 700i (Verified)

- `80` front panel button press, `F5 02 80 01`. Every press, with or without an alert.
- `84` lockout acknowledged, `F5 02 84 6F`. `86` unlock acknowledged, `F5 02 86 6F`. `6F` is open.
- `97` `F5 03 97 1B 00` after each button press. That it is the same marker bits report as on the Redline is Inferred.
- `9E` mute echo in 60 to 150 ms.

## Settings dump `8A` and band block `8C` (Verified)

- Each button press sends `F5 02 80 01`, then a settings dump: `8A` (number and value pairs), `8C` (band block), and `97`.
- Read all settings with `F5 02 84 00`, reply `8A`. Read the band block with `F5 01 86`, reply `8C`. Same formats as the Escort page.
- A button press with no alert sent `F5 02 80 01`, then `F5 03 8A F7 F4`. `F7 F4` is open.

## Status byte

- Bit 2 (`0x04`) is mute: `03` normal, `07` muted, back to `03` on unmute. Verified.
- Once, a mute from a third-party client was echoed and worked, but status bit 2 stayed clear. Verified. Use the `9E` echo as well as the status byte.
- RAD 490i with auto mute on: status went from `03` to `07` about 1 second into each Ka alert, with no mute from the client, and back to `03` after. Verified. That bit 2 here shows the detector's own auto mute is Inferred. On this model, bit 2 alone doesn't mean the user muted.

## Alerts

Short form `82`, four bytes per alert. Layout, frequency rule, and band table are on the Escort page.

```text
F5 05 82  73 0E  32  xx      Ka
F5 05 82  58 3C  29  xx      K
F5 05 82  7D 00  38  xx      laser, 125 pps gun
F5 01 82                     all clear
```

RAD 490i, Ka (Verified):

```text
F5 05 82  76 0E  32  18      Ka 34.678 GHz, strength 24
F5 05 82  70 0E  32  1E      Ka 34.672 GHz, strength 30
F5 05 82  79 0E  32  1E      Ka 34.681 GHz, strength 30
```

RAD 490i, K and laser (Verified):

```text
F5 05 82  59 3C  29  1E      K 24.153 GHz, strength 30
F5 05 82  00 01  38  06      laser, 128 pps
```

- Strength in steps of 6 (`06` to `1E`), like the RAD 700i. On laser it stayed `06` for the whole alert. Verified.
- The frequency reading moves a few MHz between frames for the same source.
- During a long laser alert the RAD 490i sent short runs of `F5 01 82` (all clear) of up to 4 seconds. Verified. Hold a laser alert for a few seconds before you clear it.
- X records haven't been captured.

### Band byte bit 5 (`0x20`)

- Clear means the detector is suppressing the alert. A locked-out K went from `0x29` to `0x09` and back on unlock. Verified.
- Laser under Quiet Drive also showed `0x18`, so it covers more than lockouts. Inferred.
- A user mute doesn't clear it. Verified.

### Laser pulse rate

- The Cobra sends the laser gun's pulse rate in the frequency field, read with the seven-bit rule: `((r1 & 0x7F) << 7) | (r0 & 0x7F)`. Verified.
- `7D 00` is 125, `64 00` is 100, `00 01` is 128 (not 256), `39 01` is 185. Rates drift a few pps around the gun's setting.
- Verified on the RAD 700i and RAD 490i.

### Direction

- The RAD 700i and RAD 490i have no arrows. Inferred.
- Treat direction as absent, not front. Draw no arrow.

## Mute

### RAD 490i

- `F5 02 9E 01` is the official app's mute, on K and laser. The detector echoes the frame in about 0.1 s. Verified. Status went to `07` within 1 s on K, and only about 9 s later on laser. Verified. Use the echo, not the status byte, to confirm.
- `F5 02 9E 00` is echoed in about 0.1 s. Verified. Status bit 2 stayed set until the alert ended. Verified.
- **Auto mute caveat.** With auto mute on (`07` = `01`), the RAD 490i sets status bit 2 by itself during alerts. So bit 2 can't show whether the unmute worked. Whether `9E 00` unmutes is open. Inferred: expect the RAD 700i behavior.
- Band byte bit 5 stays set while muted, so mute isn't flagged per record. Verified.

### RAD 700i (Verified)

- `F5 02 9E 01` mutes during a live alert. The detector echoes the frame.
- **`F5 02 9E 00` unmutes**, on radar and laser. Echoed in about 100 ms, status back to `03`.
- A second `9E 01` does not unmute.
- **The mute button toggles.** Each press sends `F5 02 80 01`, then a settings dump (`8A`, `8C`, `97`). One press mutes, the next unmutes. Flip your mute state on each `80 01`.
- The detector's own buttons override the client. Wait for the echo or status before showing a change.

## Lockout and unlock with GPS (RAD 700i)

The RAD 490i reports no GPS. Whether it accepts a lockout is open.

- **`F5 01 80` locks out the current alert, `F5 01 81` unlocks.** The Cobra acknowledges with `F5 02 84 6F` and `F5 02 86 6F`. Verified.
- The lockout is stored by GPS position and applies on the next encounter. The active alert keeps alerting. Next time, it alerts for a few seconds, then the band byte clears bit 5. After unlock, bit 5 is set again within seconds. Verified.
- **The acknowledgment is not proof.** Without a GPS fix, `84 6F` came back but nothing was locked out. Use band byte bit 5. Lockout needs a GPS fix. Inferred.
- **Buttons during K:** press 1 mutes, press 2 opens the lockout prompt, press 3 locks out. The Cobra sends `84 6F` on lockout and `86 6F` on unlock from its buttons too. Pressing mute on a locked-out alert removes the lockout. Verified.

## Settings

Read, info, and write work as on the Escort page: `F5 02 84 00`, `F5 02 82 <n>`, `F5 03 83 <n> <v>`. **Numbers and values are not the Redline's.** Read `8B` before writing. Numbers below are hex.

### RAD 700i (Verified unless marked)

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `07` Low, `08` Medium, `09` High, `0A` Extreme |
| `07` | Auto mute | `00` Off, `01` On |
| `13` | Cruise alert | mph value, 20 to 45 seen. `00` Off, Verified on the RAD 490i |
| `16` | Display color | `01` Red, `02` Green, `03` Blue, `06` Yellow, `07` White |
| `25` | Screen saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `29` | Quiet Drive | `00` Off, `01` On |

- The official app also reads `02`, `0A`, `0E`, `10`, `14`, `15`, `24`, `26`, `28`, `2B`, `2C` at link-up. On the RAD 490i `02` is brightness, `0A` voice, `0E` units, and `15` language. Inferred for the RAD 700i. The rest are open.
- The sensitivity button cycles Extreme, High, Medium, Low, Auto. Verified.
- With Quiet Drive on, laser goes quiet by itself after a few seconds, with no mute frame and no status change. Verified.
- Volume is a physical dial. No volume control over BLE. Verified.

### RAD 490i (Verified unless marked)

- `84 00` returns one `8A` frame with 13 pairs.
- **`82 <n>` returns two frames:** `8B <n> <allowed values>` and then `8A <n> <v>` with the current value. Expect both. The Escort models send only `8B`.
- Every named setting below was written from the official app and confirmed with the `8A` echo. Names are the official app's labels.
- Compared with the RAD 700i, there is no `10`, `16` (display color), `26`, or `28`. A single color display is Inferred.

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `07` Low, `08` Medium, `09` High, `0A` Extreme |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum. No auto |
| `07` | Auto mute | `00` Off, `01` On |
| `0A` | Voice | `00` Off, `01` On |
| `0E` | Units | `00` Imperial, `01` Metric |
| `13` | Cruise alert | mph value `14` to `A0` (20 to 160), step 5, `00` Off |
| `14` | Over Speed Alert | mph value, `00` Off. Allowed `14 A0 05`. Turning it on writes `14` (20 mph). Min 20, max 160, step 5 like the Escort models is Inferred |
| `15` | Language | `00` English, `01` Spanish |
| `24` | Detail | `00` Less, `01` More |
| `25` | Screen saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `29` | Quiet Drive | `00` Off, `01` On |
| `2B` | K Low Band Enable | `00` Off, `01` On |
| `2C` | Caution Area | `00` Off, `01` On |

- The official app writes each change and relies on the `8A` echo. It doesn't read the settings again. Verified.
- The official app re-sends a value even when it is already selected. Tapping English while English is set writes `15 00` again. Don't expect it to skip no-op writes. Verified.
- Voice Off writes `0A 00`. Verified.
- Over Speed Alert and Cruise Alert were only tried On (`14` mph) and Off (`00`). Stepping the mph value is open.
- Cruise alert step down: the official app sends `00`, which turns the alert off. See the Escort page. Verified.

Example `84 00` reply from a RAD 490i:

```text
F5 1B 8A  01 08  02 03  07 01  0A 01  0E 00  13 19  14 00  15 00  24 01  25 00  29 00  2B 00  2C 00
```

### Markers (RAD 490i) (Verified)

- `F5 03 93 <m1> <m2>` writes the marker bits. The detector echoes `F5 03 97 <m1> <m2>` with the new state. Same command as the Redline and Max 4.
- m1 bit 0 is Red Light Camera, bit 1 is Speed Camera, bit 3 is Speed Trap. m2 stayed `00`.
- Start state `1B 00`. Turning one switch off clears only its bit, for example Red Light Camera off writes `1A 00`.
- At login the detector sends `F5 03 9B 0B 00` and the current bits `F5 03 97 1B 00`. `9B` is the supported mask: bits 0, 1, and 3 are the three switches the app shows. `97` is the current state. Inferred.
- m1 bit 4 is set in the current state but is not in the mask. The app keeps it set in every write. Send back every bit you read. Verified.
- The app doesn't read markers when its marker page opens. It relies on the login reply and the echo.

### Band block

Read with `F5 01 86`. Written whole with `85`, echoed back in `8C`. Always write back every byte you read.

**Five bytes**, `F5 06 85 <b0> <b1> <b2> <b3> <b4>`. b1 to b3 have only been seen as `00`.

| Byte | Bit | Mask | Band | RAD 490i | RAD 700i |
|---|---|---|---|---|---|
| b0 | 0 | `01` | X band | Verified | Inferred |
| b0 | 1 | `02` | K band | Verified | Inferred |
| b0 | 2 | `04` | Ka Super Wide | Verified | Verified |
| b0 | 5 | `20` | Laser | Verified | Verified |
| b4 | 1, 2 | `06` | MultaRadar | not tested | Verified |

- At login the RAD 490i sends `F5 06 8F 27 00 00 00 00`. That is the supported band mask: X, K, Ka Super Wide, and laser, matching the four switches in the app. Inferred.
- The 700i's `Ka` label for b0 bit 1 was wrong. The 700i offers the same four band switches. Inferred.
- RAD 700i default `26 00 00 00 06`. RAD 490i default `26 00 00 00 00`. Verified.
- **Correction:** b0 bit 1 is K band, not Ka. The official app labels it K band on the RAD 490i and on the Escort Max 4. Verified.
- The RAD 490i accepts the X band bit (`27`) and echoes it. Verified. A RAD 700i write of `27` is also X band. Inferred.
- The official app writes the band block with `F5 06 85` and gets `F5 06 8C` with the same bytes. Verified.

### MultaRadar as one setting

The Cobra's own menu has one MultaRadar switch, b4 `06` or `00`. Verified. The official app shows separate MRCD and MRCT switches that send `02` and `04`. Whether the Cobra honors one without the other is open.

## Quirks

- **The Cobra can stop advertising after a client loses power mid-session.** It happened about 1 time in 16. Only a power cycle of the Cobra brings it back. Verified.
- **The RAD 490i can refuse a client after the client drops the link.** After a client-side disconnect, the RAD 490i kept advertising but didn't answer that client's connect requests for over 35 minutes, from both addresses it had used. Another central could still connect. Verified. That the detector blocks the address of a link that just ended is Inferred. Avoid dropping the link on purpose. If you must, reconnect from a fresh random address. A power cycle of the detector likely clears it. Inferred.
- **Several detectors at once.** The official app follows one detector at a time for pop-ups and mute. See the Escort page. Inferred.

Cobra, RAD 700i, and RAD 490i are trademarks of their owners. Not affiliated with or endorsed by Cobra or Cedar Electronics.
