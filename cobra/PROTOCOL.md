# Cobra: RAD 700i

The Cobra RAD 700i uses the Escort `F5` framing and the Escort login, and works with the same official app. Read [`../escort/PROTOCOL.md`](../escort/PROTOCOL.md) first for the shared parts: framing, pairing, the login, the startup sequence, the status byte, and the alert record layout. This page covers what is Cobra-specific.

Each fact is tagged **Verified** (seen working on a real detector) or **Inferred** (from patterns or published notes, not yet confirmed). A heading tagged Verified covers everything under it. Things nobody knows yet are in `../OPEN-QUESTIONS.md`.

## Models

| Model | Status |
|---|---|
| RAD 700i | Documented on this page |
| RAD 490i | Not yet captured |

Other Cobra models will go here as captures come in.

## Differences from the Redline and MaxCam

| | Redline 360c | MaxCam 360c | Cobra RAD 700i |
|---|---|---|---|
| Alert frame | `A9`, 5-byte records | `82`, 4-byte records | `82`, 4-byte records |
| Direction in alerts | location in record open | none in `82` | none (no arrows) |
| Mute `9E 01` | works | works | works |
| Unmute `9E 00` | **no unmute** (echoed, ignored) | not confirmed | works |
| Lockout `80` / unlock `81` | Inferred | Inferred | works, needs GPS fix |
| Settings map | full map | Redline map assumed | partial map below |
| Laser frequency field | `00 00` | `00 00` | gun pulse rate |
| Family byte in `95` | `00` | `00` | `03` |
| Band block | 6 bytes | 5 bytes seen | 5 bytes, one MultaRadar setting |

## Finding the detector

- Name `RAD 700i`. Verified.
- Stops advertising while a phone holds its connection. Inferred.

## Services and characteristics

- Writes go to one characteristic and frames come back on another, the same pattern as the Escort pair. Verified.
- The service and characteristic UUIDs are an open question.

## Identity

- `95` model reply: `F5 0B 95 03 "RAD 700i"`. Family byte `03` is Cobra. Verified. That `03` means Cobra in general is Inferred.
- `92` version reply: `@M1.2.4.0`. Verified.

## Keepalive

- Follow the Escort startup sequence, then poll status `F5 01 94` about once a second. Verified.
- The Cobra has GPS, but no speed appears in any frame. Verified.

## Replies seen only on the Cobra (Verified)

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

## Alerts

Short form `82`, four bytes per alert. Layout, frequency rule, and band table are on the Escort page.

```text
F5 05 82  73 0E  32  xx      Ka
F5 05 82  58 3C  29  xx      K
F5 05 82  7D 00  38  xx      laser, 125 pps gun
F5 01 82                     all clear
```

### Band byte bit 5 (`0x20`)

- Clear means the detector is suppressing the alert. A locked-out K went from `0x29` to `0x09` and back on unlock. Verified.
- Laser under Quiet Drive also showed `0x18`, so it covers more than lockouts. Inferred.
- A user mute doesn't clear it. Verified.

### Laser pulse rate

- The Cobra sends the laser gun's pulse rate in the frequency field, read with the seven-bit rule: `((r1 & 0x7F) << 7) | (r0 & 0x7F)`. Verified.
- `7D 00` is 125, `64 00` is 100, `00 01` is 128 (not 256), `39 01` is 185. Rates drift a few pps around the gun's setting.

### Direction

- The RAD 700i has no arrows. Inferred.
- Treat direction as absent, not front. Draw no arrow.

## Mute (Verified)

- `F5 02 9E 01` mutes during a live alert. The detector echoes the frame.
- **`F5 02 9E 00` unmutes**, on radar and laser. Echoed in about 100 ms, status back to `03`.
- A second `9E 01` does not unmute.
- **The mute button toggles.** Each press sends `F5 02 80 01`, then a settings dump (`8A`, `8C`, `97`). One press mutes, the next unmutes. Flip your mute state on each `80 01`.
- The detector's own buttons override the client. Wait for the echo or status before showing a change.

## Lockout and unlock with GPS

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
| `13` | Cruise alert | mph value, 20 to 45 seen. `00` Off is Inferred |
| `16` | Display color | `01` Red, `02` Green, `03` Blue, `06` Yellow, `07` White |
| `25` | Screen saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `29` | Quiet Drive | `00` Off, `01` On |

- The official app also reads `02`, `0A`, `0E`, `10`, `14`, `15`, `24`, `26`, `28`, `2B`, `2C` at link-up. Their meaning is open.
- The sensitivity button cycles Extreme, High, Medium, Low, Auto. Verified.
- With Quiet Drive on, laser goes quiet by itself after a few seconds, with no mute frame and no status change. Verified.
- Volume is a physical dial. No volume control over BLE. Verified.

### Band block

Read with `F5 01 86`. Written whole with `85`, echoed back in `8C`. Always write back every byte you read.

**Five bytes**, `F5 06 85 <b0> 00 00 00 <b4>`. Default `26 .. .. .. 06`. Verified unless marked:

- b0 bit 1 Ka, bit 2 Ka Super Wide, bit 5 laser. Bit 0 Expand is Inferred.
- b4 `06` MultaRadar on, `00` off.

### MultaRadar as one setting

The Cobra's own menu has one MultaRadar switch, b4 `06` or `00`. Verified. The official app shows separate MRCD and MRCT switches that send `02` and `04`. Whether the Cobra honors one without the other is open.

## Quirks

- **The Cobra can stop advertising after a client loses power mid-session.** It happened about 1 time in 16. Only a power cycle of the Cobra brings it back. Verified.

Cobra and RAD 700i are trademarks of their owners. Not affiliated with or endorsed by Cobra or Cedar Electronics.
