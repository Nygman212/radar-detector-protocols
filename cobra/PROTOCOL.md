# Cobra: RAD 700i, RAD 490i, RAD 480i, DualPro 360

The Cobra RAD 700i, RAD 490i, RAD 480i, and DualPro 360 use the Escort `F5` framing and the Escort login, and work with the same official app. The RAD models send the short `82` alert list. The DualPro 360 is an Escort Max 360 Mk II class detector under the Cobra name and sends the long `A9` list with arrows. [`../CONCEPTS.md`](../CONCEPTS.md) explains the framing and the login once. [`../escort/PROTOCOL.md`](../escort/PROTOCOL.md) has the shared details: pairing, the startup sequence, the frequency rule, and the band table. This page covers what is Cobra-specific, then gives every message the Cobra sends or accepts as a reference entry.

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns or published notes, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things I don't know yet are in `../OPEN-QUESTIONS.md`.

Every hex example on this page was captured from a real detector, from the official app's traffic or a third-party client's log. Login challenge and answer bytes are never shown.

Reference code: [`../clients/cobra/`](../clients/cobra/client.py). Test vectors: [`../test-vectors/cobra.yaml`](../test-vectors/cobra.yaml).

## Models

| Model | Status |
|---|---|
| RAD 700i | Documented on this page |
| RAD 490i | Documented on this page. Lockout not tested |
| RAD 480i | Documented on this page, see RAD 480i below |
| DualPro 360 | Documented on this page, see DualPro 360 below |

Other Cobra models will go here as captures come in.

## Differences from the Redline 360c and MaxCam 360c

| | Redline 360c | MaxCam 360c | Cobra RAD 700i | Cobra RAD 490i | Cobra RAD 480i | Cobra DualPro 360 |
|---|---|---|---|---|---|---|
| Alert frame | `A9`, 5-byte records | `82`, 4-byte records | `82`, 4-byte records | `82`, 4-byte records | `82`, 4-byte records | `A9`, 5-byte records |
| Direction in alerts | location in record open | none in `82` | none (no arrows) | none | none | r3 bits 5 and 6. Laser has none |
| Mute `9E 01` | works | works | works | echoed, status `07` | not tested | works |
| Unmute `9E 00` | **no unmute** (echoed, ignored) | not confirmed | works | echoed, effect open | not tested | **no unmute** (echoed, ignored) |
| Lockout `80` / unlock `81` | Inferred | Inferred | works, needs GPS fix | no GPS, open | no GPS, open | not tested |
| GPS `97` reply | `81 01` | `81 01` | `81 01` | `81 00` | `81 00` | `81 01` |
| Settings map | full map | Redline 360c map assumed | full map below | map below | map below | map below, Escort numbers |
| Display color setting | yes | yes | yes | no | no | yes |
| Laser frequency field | `00 00` | `00 00` | gun pulse rate | fixed `00 01`, not a pulse rate (Inferred) | fixed `00 01`, not a pulse rate | `00 00`, no gun ID |
| Family byte in `95` | `00` | `00` | `03` | `00` | `00` | `02` |
| Band block | 6 bytes | 5 bytes seen | 5 bytes, one MultaRadar setting | 5 bytes | 5 bytes | 5 bytes |
| Pairing | LE Secure Connections | open | bonded, encrypted | not needed by the official app | required, LE Legacy, Just Works | required, LE Legacy, Just Works |
| Advertised service | Escort `b5e22de9` | Escort | Cobra `2a668fa4` | Cobra | Cobra | Cobra |

## Main flow

Connect, log in, subscribe, receive an alert, and mute it. Frames from a RAD 490i session with the official app. Login bytes are left out.

```mermaid
sequenceDiagram
    participant P as Phone
    participant D as RAD 490i
    P->>D: Connect, discover the Cobra service
    P->>D: Notify on b5e22deb (CCCD 01 00)
    P->>D: F5 0B A3 + 10 bytes, your challenge
    D-->>P: F5 0B A2 + 10 bytes, its answer
    P->>D: F5 02 A5 00
    D-->>P: F5 0B A1 + 10 bytes, its challenge
    P->>D: F5 0B A4 + 10 bytes, your answer
    D-->>P: F5 02 A3 00, login accepted
    D-->>P: F5 02 A6 03
    P->>D: F5 01 91, model
    D-->>P: F5 0B 95 00 RAD 490i 00
    loop About once a second
        P->>D: F5 01 94, status
        D-->>P: F5 02 99 03
    end
    D-->>P: F5 05 82 59 3C 29 1E, K 24.153 GHz
    P->>D: F5 02 9E 01, mute
    D-->>P: F5 02 9E 01, echo
    D-->>P: F5 01 82, all clear
```

The RAD 700i and RAD 480i need a bonded, encrypted link first. The DualPro 360 does too. Whether the RAD 490i does is open.

## Finding the detector

- RAD 700i: name `RAD 700i`. Advertises the Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`. Public address. Verified. Stops advertising while a phone holds its connection. Inferred.
- RAD 490i: name `RAD 490i`. Advertises the Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`. Public address. Verified.
- RAD 480i: name `RAD 480i`, in the scan response. Same Cobra service, public address. Verified.
- DualPro 360: name `DualPro 360`. Same Cobra service, public address. Verified. It is an Escort 360 class detector, so don't treat it as a RAD model. See DualPro 360 below.
- **Filter on the name or the Cobra service, not the family byte.** The Escort M2 dash cam also advertises the Cobra service id but is not a detector. Skip it. See "Not a detector: Escort M2 dash cam" on the Escort page.

## Services and characteristics (Verified)

The RAD 700i and RAD 490i use the same ids. The RAD 480i and DualPro 360 use them too, with their own handles, see their sections below:

- Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`.
- Inside it, the Escort characteristic ids:
  - `b5e22dea-31ee-42ab-be6a-9be0837aa344`. Write. Client to detector `F5` frames.
  - `b5e22deb-31ee-42ab-be6a-9be0837aa344`. Notify. Detector to client `F5` frames.
- On the RAD 490i each has a user description descriptor `2901`.
- RAD 490i: the official app connected and logged in with no pairing. Whether the link needs bonding is open.
- RAD 490i: a third-party client logs in the same way and stays linked.

Device Information on the RAD 490i (Verified):

- Manufacturer Name `Cobra Electronics`, Model Number `ESCD5`, Software Revision `M0.1.1.10`.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x800E`, version `0x0100`.
- Regulatory Certification `0x2A2A` and Serial Number present.

## Login order (Verified)

The same order as the MaxCam 360c: your `A3`, the detector's `A2`, your `A5`, the detector's challenge `A1`, your `A4`, then `F5 02 A3 00`. The RAD 490i waits for `A5` before it sends `A1`. On the RAD 700i, `A1` also came after `A5`, about 7 seconds later. See [`../CONCEPTS.md`](../CONCEPTS.md#login-and-authentication).

## Keepalive

- Follow the Escort startup sequence, then poll status `F5 01 94` about once a second. Verified.
- The RAD 700i has GPS, but no speed appears in any frame. Verified.

## Message reference

Offsets count from the `F5`. Every frame is `F5`, `len`, `cmd`, then data, with no checksum. See [Framing](../CONCEPTS.md#framing).

| Cmd | Name | Direction | Captured example |
|---|---|---|---|
| `94` | Status request | phone to detector | `F5 01 94` |
| `91` | Model request | phone to detector | `F5 01 91` |
| `89` | Version request | phone to detector | `F5 01 89` |
| `97` | GPS request | phone to detector | `F5 01 97` |
| `AC` | Display capabilities request | phone to detector | `F5 01 AC` |
| `A3` | Login challenge | phone to detector | withheld |
| `A5` | Login state | phone to detector | `F5 02 A5 00` |
| `A4` | Login answer | phone to detector | withheld |
| `84` | Read all settings | phone to detector | `F5 02 84 00` |
| `82` | Setting info request | phone to detector | `F5 02 82 01` |
| `83` | Change setting | phone to detector | `F5 03 83 29 01` |
| `86` | Read band block | phone to detector | `F5 01 86` |
| `85` | Write band block | phone to detector | `F5 06 85 27 00 00 00 00` |
| `93` | Write marker bits | phone to detector | `F5 03 93 1A 00` |
| `9E` | Mute and unmute | phone to detector | `F5 02 9E 01` |
| `80` | Lock out | phone to detector | `F5 01 80` |
| `81` | Unlock | phone to detector | `F5 01 81` |
| `A9`, `AA`, `AB` | Speed data | phone to detector | `F5 03 A9 00 00` |
| `A2` | Login answer | detector to phone | withheld |
| `A1` | Login challenge | detector to phone | withheld |
| `A3` | Login accepted | detector to phone | `F5 02 A3 00` |
| `A6`, `A7` | After the login | detector to phone | `F5 02 A6 03` |
| `99` | Status | detector to phone | `F5 02 99 03` |
| `95` | Model | detector to phone | `F5 0B 95 00 52 41 44 20 34 39 30 69 00` |
| `92` | Version | detector to phone | `F5 0C 92 40 4D 30 2E 31 2E 31 2E 31 30 00` |
| `81` | GPS fitted | detector to phone | `F5 02 81 00` |
| `A8` | Display capabilities | detector to phone | `F5 02 A8 05` |
| `8A` | Settings | detector to phone | `F5 03 8A 29 01` |
| `8B` | Setting info | detector to phone | `F5 07 8B 01 00 07 08 09 0A` |
| `8C` | Band block | detector to phone | `F5 06 8C 26 00 00 00 06` |
| `8F` | Supported band mask | detector to phone | `F5 06 8F 27 00 00 00 00` |
| `97` | Marker bits | detector to phone | `F5 03 97 1B 00` |
| `9B` | Supported marker mask | detector to phone | `F5 03 9B 0B 00` |
| `82` | Alert list | detector to phone | `F5 05 82 76 0E 32 18` |
| `9E` | Mute echo | detector to phone | `F5 02 9E 01` |
| `80` | Button pressed | detector to phone | `F5 02 80 01` |
| `84` | Lockout acknowledged | detector to phone | `F5 02 84 6F` |
| `86` | Unlock acknowledged | detector to phone | `F5 02 86 6F` |

Login bytes are withheld on purpose, not missing. The repo doesn't publish them.

### Phone to detector

#### `94` Status request (Verified)

Phone to detector. Reply: `99`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `94` |

```text
F5 01 94      status request. RAD 700i, official app
```

- Send it about once a second as a keepalive.

#### `91` Model request (Verified)

Phone to detector. Reply: `95`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `91` |

```text
F5 01 91      model request. RAD 700i, official app
```

#### `89` Version request (Verified)

Phone to detector. Reply: `92`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `89` |

```text
F5 01 89      version request. RAD 490i, official app
```

#### `97` GPS request (Verified)

Phone to detector. Reply: `81`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `97` |

```text
F5 01 97      GPS request. RAD 490i, official app
```

- The request is `97`, and so is the marker bits reply. Tell them apart by direction.

#### `AC` Display capabilities request (Verified)

Phone to detector. Reply: `A8`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `AC` |

```text
F5 01 AC      display capabilities request. RAD 490i, official app
```

#### `A3` Login challenge (Verified)

Phone to detector. Reply: `A2`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A3` |
| 3 | 10 | challenge | not documented |

Example withheld. This repo doesn't publish login bytes or how they're computed.

#### `A5` Login state (Verified)

Phone to detector, after the detector's `A2`. The detector then sends its challenge `A1`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A5` |
| 3 | 1 | value | `00`, the only value seen |

```text
F5 02 A5 00
         00   the only value seen. RAD 700i and RAD 490i, official app
```

- The RAD 490i waits for `A5` before it sends `A1`.

#### `A4` Login answer (Verified)

Phone to detector, answering the detector's `A1`. Reply: `F5 02 A3 00` on success.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A4` |
| 3 | 10 | answer | not documented |

Example withheld. This repo doesn't publish login bytes or how they're computed.

#### `84` Read all settings (Verified)

Phone to detector. Reply: one `8A` frame with every setting.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `84` |
| 3 | 1 | selector | `00`, all settings |

```text
F5 02 84 00
         00   all settings. RAD 490i, official app
```

- The same command byte comes back from the detector as the lockout acknowledgment. Tell them apart by direction.

#### `82` Setting info request (Verified)

Phone to detector. Reply: `8B` with the allowed values. The RAD 490i also sends `8A` with the current value.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `82` |
| 3 | 1 | n | setting number. See Settings |

```text
F5 02 82 01
         01   setting 01, sensitivity. RAD 700i, official app
```

- **On the RAD 490i `82 <n>` returns two frames:** `8B <n> <allowed values>` and then `8A <n> <v>` with the current value. Expect both. The Escort models send only `8B`.
- The official app reads each setting this way at link-up.

#### `83` Change setting (Verified)

Phone to detector. Reply: `F5 03 8A <n> <v>`. Risk: risky. Ignored until the login finishes.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `83` |
| 3 | 1 | n | setting number |
| 4 | 1 | v | new value |

```text
F5 03 83 29 01
         29      setting 29, Quiet Drive
            01   On. RAD 490i, official app. Reply F5 03 8A 29 01
```

- **Numbers and values are not the Redline 360c's.** Read `8B` before writing. See Settings.

#### `86` Read band block (Verified)

Phone to detector. Reply: `8C`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `86` |

```text
F5 01 86      read band block. RAD 490i, official app
```

- The same command byte comes back from the detector as the unlock acknowledgment. Tell them apart by direction.

#### `85` Write band block (Verified)

Phone to detector. Reply: `8C` with the same bytes. Risk: persistent.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `06` |
| 2 | 1 | cmd | `85` |
| 3 | 1 | b0 | band enable bits. See Band block |
| 4 | 3 | b1 to b3 | only seen as `00` |
| 7 | 1 | b4 | MultaRadar, RAD 700i. `06` on, `00` off. See MultaRadar as one setting |

```text
F5 06 85 27 00 00 00 00
         27               b0: X, K, Ka Super Wide, and laser on
            00 00 00      b1 to b3
                     00   b4. RAD 490i, official app. Reply F5 06 8C 27 00 00 00 00
```

- Always write back every byte you read.

#### `93` Write marker bits (Verified, RAD 490i and RAD 700i)

Phone to detector. Reply: `F5 03 97 <m1> <m2>`. Risk: persistent.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `93` |
| 3 | 1 | m1 | bit 0 Red Light Camera, bit 1 Speed Camera, bit 3 Speed Trap, bit 4 keep as read |
| 4 | 1 | m2 | `00` |

```text
F5 03 93 1A 00
         1A      m1: 0001 1010. Red Light Camera off, Speed Camera and Speed Trap on, bit 4 kept
            00   m2. RAD 490i, official app. Reply F5 03 97 1A 00
```

See Markers for the rest.

#### `9E` Mute and unmute (Verified)

Phone to detector. Reply: the same frame, echoed. Risk: reversible.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `9E` |
| 3 | 1 | value | `01` mute, `00` unmute |

```text
F5 02 9E 01
         01   mute. RAD 490i, official app, on K. Echoed 80 ms later
```

See Mute for how each model behaves.

#### `80` Lock out (Verified, RAD 700i)

Phone to detector. Reply: `F5 02 84 6F`. Risk: persistent.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `80` |

```text
F5 01 80      lock out the current alert. RAD 700i, official app, on K. Reply F5 02 84 6F
```

- The same command byte comes back from the detector as a button press. Tell them apart by direction.
- The acknowledgment is not proof. See Lockout and unlock with GPS.

#### `81` Unlock (Verified, RAD 700i)

Phone to detector. Reply: `F5 02 86 6F`. Risk: persistent.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `81` |

```text
F5 01 81      unlock. RAD 700i, official app. Reply F5 02 86 6F
```

#### `A9`, `AA`, `AB` Speed data (Verified as sent)

Phone to detector. The official app sends `A9` and `AA` about once a second, and `AB` every few seconds to the RAD 700i. Meaning as on the Escort page: speed limit, actual speed, and over-speed data. Inferred.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` for `A9` and `AA`, `02` for `AB` |
| 2 | 1 | cmd | `A9`, `AA`, or `AB` |
| 3 | 1 or 2 | value | only `00` bytes seen |

```text
F5 03 A9 00 00      speed limit. RAD 700i and RAD 490i, official app
F5 03 AA 00 00      actual speed
F5 02 AB 00         over-speed data. RAD 700i
```

#### Sent by the official app, meaning open (Verified as sent)

Don't send these from your own client.

| Frame | When | Example |
|---|---|---|
| `AE` | 3 to 7 seconds after an alert ends | `F5 01 AE` |
| `AD` | near the end of some alerts | `F5 06 AD 03 01 00 38 48` (RAD 700i) |
| `AF` | after the login | `F5 01 AF` |
| `D1` | after the login. The RAD 490i didn't answer | `F5 02 D1 00` |
| `95`, `92`, `99`, `8C` | after the login, as requests | `F5 01 95` |

### Detector to phone

#### `A2` Login answer (Verified)

Detector to phone, answering your `A3`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A2` |
| 3 | 10 | answer | not documented |

Example withheld.

#### `A1` Login challenge (Verified)

Detector to phone, after your `A5`. Answer it with `A4`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A1` |
| 3 | 10 | challenge | not documented |

Example withheld.

#### `A3` Login accepted (Verified)

Detector to phone, after your `A4`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A3` |
| 3 | 1 | result | `00` accepted |

```text
F5 02 A3 00
         00   accepted. RAD 490i, official app
```

#### `A6` and `A7` After the login (Verified)

Detector to phone, right after `A3 00`. Meaning open.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` for `A6`, `01` for `A7` |
| 2 | 1 | cmd | `A6` or `A7` |
| 3 | 1 | value | `A6` only. `03` on both Cobra models. Escort models send `01` |

```text
F5 02 A6 03
         03   RAD 490i and RAD 700i, official app
F5 01 A7      RAD 700i only
```

- RAD 490i: `F5 02 A6 03` three times in the first 3 seconds, and no `A7`.
- RAD 700i: `F5 02 A6 03`, then `F5 01 A7` about a second later.
- On Escort models, `A6 01` and `A7` ask for speed data. Inferred. What `03` asks for is open.

#### `99` Status (Verified)

Detector to phone, after `94` and on its own.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `99` |
| 3 | 1 | status | bit 2 (`0x04`) muted. Bit 3 (`0x08`) open. Bits 0 and 1 always set so far |

```text
F5 02 99 07
         07   0000 0111. Bit 2 set: muted. RAD 490i, during a Ka alert
```

- `03` normal, `07` muted, back to `03` on unmute. Verified.
- The RAD 700i also sends `0B` and `0F` (bit 3 set). Verified. Meaning open, the same as on Escort.
- Once, a mute from a third-party client was echoed and worked, but status bit 2 stayed clear. Verified. So a clear bit 2 right after a `9E 01` doesn't prove the mute failed. The `9E` echo doesn't prove it worked either: the echo only shows the frame arrived. See Mute.
- RAD 490i with auto mute on: status went from `03` to `07` about 1 second into each Ka alert, with no mute from the client, and back to `03` after. Verified. That bit 2 here shows the detector's own auto mute is Inferred. On this model, bit 2 alone doesn't mean the user muted.

#### `95` Model (Verified)

Detector to phone, after `91`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `95` |
| 3 | 1 | family | RAD 700i `03`, RAD 490i `00` |
| 4 | len minus 2 | name | ASCII, ending in `00` |

```text
F5 0B 95 00 52 41 44 20 34 39 30 69 00
         00                                family byte
            52 41 44 20 34 39 30 69        "RAD 490i"
                                    00     end of string. RAD 490i
```

- RAD 700i: `F5 0B 95 03 52 41 44 20 37 30 30 69 00`, family `03`, `RAD 700i`.
- **The family byte doesn't mean Cobra.** The RAD 700i sends `03`, the RAD 490i sends `00`, the same as the Escort models. Identify by name or service. Verified.

#### `92` Version (Verified)

Detector to phone, after `89`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` or `0C` |
| 2 | 1 | cmd | `92` |
| 3 | 1 | prefix | `40`, ASCII `@` |
| 4 | len minus 2 | version | ASCII, ending in `00` |

```text
F5 0C 92 40 4D 30 2E 31 2E 31 2E 31 30 00
         40                                   "@"
            4D 30 2E 31 2E 31 2E 31 30        "M0.1.1.10"
                                       00     end of string. RAD 490i
```

- RAD 700i: `F5 0B 92 40 4D 31 2E 32 2E 34 2E 30 00`, `@M1.2.4.0`.
- The RAD 490i string matches its Device Information Software Revision.

#### `81` GPS fitted (Verified)

Detector to phone, after `97`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `81` |
| 3 | 1 | gps | `01` GPS fitted, `00` none |

```text
F5 02 81 00
         00   no GPS (Inferred). RAD 490i
```

- RAD 700i: `F5 02 81 01`. It has GPS.

#### `A8` Display capabilities (Verified)

Detector to phone, after `AC`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A8` |
| 3 | 1 | value | RAD 490i `05`, RAD 700i `07`. Meaning of the bits open |

```text
F5 02 A8 05
         05   RAD 490i. The RAD 700i and Escort models send 07
```

#### `8A` Settings (Verified)

Detector to phone, after `84 00`, `82`, `83`, and each button press.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | 1 plus 2 per pair |
| 2 | 1 | cmd | `8A` |
| 3 | 1 | n | setting number |
| 4 | 1 | v | value |
| 5 | ... | | more pairs |

```text
F5 03 8A 29 01
         29      setting 29, Quiet Drive
            01   On. RAD 490i, confirming a write
```

Full dump from a RAD 490i after `84 00`, 13 pairs:

```text
F5 1B 8A  01 08  02 03  07 01  0A 01  0E 00  13 19  14 00  15 00  24 01  25 00  29 00  2B 00  2C 00
          |      |      |      |      |      |
          |      |      |      |      |      13 19  Cruise alert 25 mph
          |      |      |      |      0E 00  Units Imperial
          |      |      |      0A 01  Voice On
          |      |      07 01  Auto mute On
          |      02 03  Brightness Maximum
          01 08  Sensitivity Medium
```

- RAD 700i full dump, 16 pairs: `F5 23 8A 01 0A 02 03 07 00 0A 00 0E 00 10 01 13 00 14 00 15 00 16 07 24 01 25 00 26 00 28 00 29 00 2B 00 2C 00`.
- Each button press sends `F5 02 80 01`, then a settings dump: `8A`, `8C`, and `97`. Verified.
- A RAD 700i button press with no alert sent `F5 02 80 01`, then `F5 03 8A F7 F4`. `F7 F4` is open.

#### `8B` Setting info (Verified)

Detector to phone, after `82 <n>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | 2 plus the count of values |
| 2 | 1 | cmd | `8B` |
| 3 | 1 | n | setting number |
| 4 | len minus 2 | allowed | allowed values, in menu order. For speeds: min, max, step |

```text
F5 07 8B 01 00 07 08 09 0A
         01                   setting 01, sensitivity
            00 07 08 09 0A    Auto, Low, Medium, High, Extreme. RAD 490i
```

```text
F5 05 8B 13 14 A0 05
         13                   setting 13, cruise alert
            14 A0 05          min 20, max 160, step 5. RAD 490i
```

- The list is in the order the menu shows it, not numeric order. RAD 700i display color: `F5 07 8B 16 07 02 03 01 06`.

#### `8C` Band block (Verified)

Detector to phone, after `86`, after an `85` write, and after each button press.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `06` |
| 2 | 1 | cmd | `8C` |
| 3 | 1 | b0 | band enable bits. See Band block |
| 4 | 3 | b1 to b3 | only seen as `00` |
| 7 | 1 | b4 | MultaRadar, RAD 700i. `06` on, `00` off. See MultaRadar as one setting |

```text
F5 06 8C 26 00 00 00 06
         26                  b0: 0010 0110. K, Ka Super Wide, and laser on. X off
            00 00 00         b1 to b3
                     06      b4: MultaRadar on. RAD 700i default
```

#### `8F` Supported band mask (Verified as sent, meaning Inferred)

Detector to phone, at login.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `06` |
| 2 | 1 | cmd | `8F` |
| 3 | 5 | mask | same layout as the band block. Set bits are switches the detector offers |

```text
F5 06 8F 27 00 00 00 00
         27                  X, K, Ka Super Wide, laser. The four switches in the app
            00 00 00 00      RAD 490i
```

- RAD 700i: `F5 06 8F 27 00 00 00 06`. b4 `06` matches its MultaRadar setting. Inferred.

#### `97` Marker bits (Verified)

Detector to phone, at login, after a `93` write, and after each button press.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `97` |
| 3 | 1 | m1 | bit 0 Red Light Camera, bit 1 Speed Camera, bit 3 Speed Trap, bit 4 open |
| 4 | 1 | m2 | `00` |

```text
F5 03 97 1B 00
         1B      m1: 0001 1011. Red Light Camera, Speed Camera, Speed Trap, and bit 4 set
            00   m2. RAD 490i start state
```

- The RAD 700i sends the same `F5 03 97 1B 00`. That it is the same marker bits report as on the Redline 360c is Inferred.

#### `9B` Supported marker mask (Verified as sent, meaning Inferred)

Detector to phone, at login.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `9B` |
| 3 | 1 | m1 mask | bits the app shows switches for |
| 4 | 1 | m2 mask | `00` |

```text
F5 03 9B 0B 00
         0B      0000 1011. Bits 0, 1, and 3: the three marker switches
            00   RAD 490i and RAD 700i
```

#### `82` Alert list (Verified)

Detector to phone, about once a second while alerting, and `F5 01 82` when clear. Short form, four bytes per alert. The frequency rule and band table are on the Escort page.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` all clear, `05` one record, `09` two, `0D` three. Verified |
| 2 | 1 | cmd | `82` |
| 3 | 1 | r0 | frequency low 7 bits. Laser: pulse rate low 7 bits on the RAD 700i, fixed `00` on the RAD 490i and RAD 480i |
| 4 | 1 | r1 | frequency middle 7 bits. Laser: pulse rate high 7 bits on the RAD 700i, fixed `01` on the RAD 490i and RAD 480i |
| 5 | 1 | r2 | band byte. `(r2 & 0x1F) >> 2` is the band. Bit 5 clear: suppressed. Bits 0 and 1: frequency top bits |
| 6 | 1 | r3 | strength. `06`, `0C`, `12`, `18`, `1E` seen, steps of 6 |

```text
F5 05 82 76 0E 32 18
         76 0E          frequency: ((0x32 & 3) << 14) | (0x0E << 7) | 0x76 = 34678 MHz
               32       band: (0x32 & 0x1F) >> 2 = 4, Ka. Bit 5 set: not suppressed
                  18    strength 24. RAD 490i
```

Laser on the RAD 700i, with the gun's pulse rate:

```text
F5 05 82 02 01 38 1E
         02 01          pulse rate: ((0x01 & 0x7F) << 7) | (0x02 & 0x7F) = 130 pps
               38       band: (0x38 & 0x1F) >> 2 = 6, laser
                  1E    strength 30. RAD 700i
```

Laser on the RAD 490i and RAD 480i, a fixed record:

```text
F5 05 82 00 01 38 06
         00 01          rate field, 128 by the seven bit rule. A fixed value, not the gun's rate
               38       band: (0x38 & 0x1F) >> 2 = 6, laser
                  06    strength 6, a fixed value, not a reading
```

More captured records:

```text
F5 05 82  73 0E  32  1E      RAD 700i, Ka 34.675 GHz, strength 30
F5 05 82  59 3C  29  18      RAD 700i, K 24.153 GHz, strength 24
F5 05 82  57 3C  09  18      RAD 700i, K 24.151 GHz, locked out (bit 5 clear)
F5 05 82  02 01  38  1E      RAD 700i, laser, 130 pps
F5 05 82  7D 00  18  1E      RAD 700i, laser, 125 pps, under Quiet Drive (bit 5 clear)
F5 05 82  70 0E  32  1E      RAD 490i, Ka 34.672 GHz, strength 30
F5 05 82  79 0E  32  1E      RAD 490i, Ka 34.681 GHz, strength 30
F5 05 82  59 3C  29  1E      RAD 490i, K 24.153 GHz, strength 30
F5 01 82                     all clear
```

- Strength in steps of 6 (`06` to `1E`) on radar records. On laser the RAD 490i and RAD 480i send a fixed `06`. It is a fixed value, not a reading. Show laser as present or absent on those models. Verified.
- The frequency reading moves a few MHz between frames for the same source.
- During a long laser alert the RAD 490i sent short runs of `F5 01 82` (all clear) of up to 4 seconds. Verified. Hold a laser alert for a few seconds before you clear it.
- Several signals share one frame, in band order laser, Ka, K: `F5 0D 82 7D 00 38 1F 74 0E 32 1F 56 3C 29 1F` is laser, Ka 34676 MHz, and K 24150 MHz together. Verified: Road Scout. Frame layout and rules on the Escort page under `82`.
- No captured example yet: an X record or a photo radar record. See `../OPEN-QUESTIONS.md`.

##### Band byte bit 5 (`0x20`)

- Clear means the detector is suppressing the alert. A locked-out K went from `0x29` to `0x09` and back on unlock. Verified.
- Laser under Quiet Drive also showed `0x18`, so it covers more than lockouts. Inferred.
- A user mute doesn't clear it. Verified.

##### Laser pulse rate

- The RAD 700i sends the laser gun's pulse rate in the frequency field, read with the seven-bit rule: `((r1 & 0x7F) << 7) | (r0 & 0x7F)`. Verified.
- `7D 00` is 125, `64 00` is 100, `02 01` is 130, `39 01` is 185. Rates drift a few pps around the gun's setting.
- The RAD 480i sends `00 01` for every laser, whatever the gun's rate. It reads 128 for a 125 pps gun and for a 200 pps gun. Verified. Don't show a pulse rate or gun type for it.
- The RAD 490i has only shown `00 01`, the same fixed 128. A client must not read it as the gun's pulse rate. Inferred: it is the same constant as on the RAD 480i. The RAD 490i itself has not been tested against a second gun rate.
- The DualPro 360 uses the long form `A9` and sends `00 00` for laser, no pulse rate.

##### Direction

- The RAD 700i, RAD 490i, and RAD 480i have no arrows. Inferred.
- Treat direction as absent, not front. Draw no arrow.

#### `9E` Mute echo (Verified)

Detector to phone, after your `9E`. Same bytes as the request.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `9E` |
| 3 | 1 | value | `01` mute, `00` unmute, as sent |

```text
F5 02 9E 00
         00   unmute echoed. RAD 490i, 130 ms after the request
```

- Echoed in 60 to 150 ms on the RAD 700i, about 0.1 s on the RAD 490i.

#### `80` Button pressed (Verified, RAD 700i)

Detector to phone, on every front panel button press, with or without an alert.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `80` |
| 3 | 1 | value | `01`, the only value seen |

```text
F5 02 80 01
         01   button press. RAD 700i, during Ka. Followed within 6 ms by 8A, 8C, and 97
```

- Treat `80 01` as a button event, not a mute state. What a press does depends on the alert: during K the second press opens the lockout prompt, not an unmute. Read the mute state from `99` bit 2. See Mute and Lockout and unlock with GPS.

#### `84` Lockout acknowledged (Verified, RAD 700i)

Detector to phone, after your `80` or a lockout from the detector's buttons.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `84` |
| 3 | 1 | value | `6F`, the only value seen. Meaning open |

```text
F5 02 84 6F
         6F   RAD 700i, 80 ms after F5 01 80
```

- Not proof of a lockout. Check band byte bit 5.

#### `86` Unlock acknowledged (Verified, RAD 700i)

Detector to phone, after your `81` or an unlock from the detector's buttons.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `86` |
| 3 | 1 | value | `6F`, the only value seen. Meaning open |

```text
F5 02 86 6F
         6F   RAD 700i, 180 ms after F5 01 81
```

#### Other replies, meaning open (Verified as sent)

| Frame | Model | When |
|---|---|---|
| `F5 02 85 08` | RAD 490i | after the login, among the replies to the app's requests |
| `F5 02 85 0A` | RAD 700i | same |
| `F5 02 AB 00` | both | same |

Which request each answers is open question 9. Not to be confused with your own `85` band block write or `AB` over-speed data.

## Mute

### RAD 490i

- `F5 02 9E 01` is the official app's mute, on K and laser. The detector echoes the frame in about 0.1 s. Verified. Status went to `07` within 1 s on K, and only about 9 s later on laser. Verified. The echo only shows the frame arrived. It doesn't show the detector changed state: the Redline 360c echoes `9E 00` without unmuting (see the Escort page). Use status bit 2 for the state, and mind the auto mute caveat below.
- `F5 02 9E 00` is echoed in about 0.1 s. Verified. Status bit 2 stayed set until the alert ended. Verified.
- **Auto mute caveat.** With auto mute on (`07` = `01`), the RAD 490i sets status bit 2 by itself during alerts. So bit 2 can't show whether the unmute worked. Whether `9E 00` unmutes is open. Inferred: expect the RAD 700i behavior.
- Band byte bit 5 stays set while muted, so mute isn't flagged per record. Verified.

### RAD 700i (Verified)

- `F5 02 9E 01` mutes during a live alert. The detector echoes the frame.
- **`F5 02 9E 00` unmutes**, on radar and laser. Echoed in about 100 ms, status back to `03`.
- A second `9E 01` does not unmute.
- **The mute button.** Each press sends `F5 02 80 01`, then a settings dump (`8A`, `8C`, `97`). Verified. In the captures where it toggled (the `80 01` capture was during Ka), one press muted and the next unmuted. Verified. **During K it doesn't toggle:** press 1 mutes, press 2 opens the lockout prompt, press 3 locks out. Verified. See Lockout and unlock with GPS. So don't flip a mute state on each `80 01`. Log it as an event and read the state from `99` bit 2.
- The detector's own buttons override the client. Wait for the status before showing a change. An echo alone only shows your frame arrived.

## Lockout and unlock with GPS (RAD 700i)

The RAD 490i reports no GPS. Cobra's [RAD 490i support page](https://support.cobra.com/support/solutions/articles/47001286583-cobra-rad490i) says its Auto sensitivity mode uses the phone's GPS, through the official app with location permission. Documented by the manufacturer. That fits the `81 00` reply. The page doesn't mention lockouts, so whether the RAD 490i stores one is open, question 51.

- **`F5 01 80` locks out the current alert, `F5 01 81` unlocks.** The Cobra acknowledges with `F5 02 84 6F` and `F5 02 86 6F`. Verified.
- The lockout is stored by GPS position and applies on the next encounter. The active alert keeps alerting. Next time, it alerts for a few seconds, then the band byte clears bit 5. After unlock, bit 5 is set again within seconds. Verified.
- **The acknowledgment is not proof.** Without a GPS fix, `84 6F` came back but nothing was locked out. Use band byte bit 5. Lockout needs a GPS fix. Inferred.
- **Buttons during K:** press 1 mutes, press 2 opens the lockout prompt, press 3 locks out. The Cobra sends `84 6F` on lockout and `86 6F` on unlock from its buttons too. Pressing mute on a locked-out alert removes the lockout. Verified.
- **The "Unlock?" prompt.** The [RAD 700i manual](https://cdn.shopify.com/s/files/1/2203/2035/files/RAD700i_WEB_MANUAL_REV_091323_837ece78-05cb-442a-ad13-db309a159ef4.pdf?v=1694634365#page=10) says the first mute press on a stored, locked-out signal shows "Unlock?" and a second press removes it from memory. The Escort [Redline Ci 360c](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=30) and [MaxCam 360c](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=13) manuals say the same. Documented by the manufacturer. This fits the finding above. Never retry mute automatically on a locked-out alert: a repeat can delete the saved point. Whether a client's `9E 01` follows the same path as the button is open.

## Settings

Read, info, and write work as on the Escort page: `F5 02 84 00`, `F5 02 82 <n>`, `F5 03 83 <n> <v>`. **Numbers and values are not the Redline 360c's.** Read `8B` before writing. Numbers below are hex.

### RAD 700i (Verified unless marked)

- `84 00` returns one `8A` frame with 17 pairs. `82 <n>` returns `8B` and then `8A <n> <v>`, as on the RAD 490i.
- Every setting below was written from the official app and confirmed with the `8A` echo, unless marked. Names are the official app's labels. Detector firmware `M1.2.4.0`.

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `07` Low, `08` Medium, `09` High, `0A` Extreme |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum |
| `07` | Auto mute | `00` Off, `01` On |
| `0A` | Voice | `00` Off, `01` On |
| `0E` | Units | `00` Imperial, `01` Metric |
| `10` | AutoLearn | `00` Off, `01` On |
| `13` | Cruise alert | mph value, 20 to 45 seen. `00` Off, Verified on the RAD 490i |
| `14` | Over Speed Alert | mph value `14` to `A0` (20 to 160), step 5, `00` Off. Every step from 20 to 160 was written and echoed |
| `15` | Language | `00` English, `01` Spanish |
| `16` | Display color | `01` Red, `02` Green, `03` Blue, `06` Yellow, `07` White |
| `24` | Detail | `00` Less, `01` More |
| `25` | Screen saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `26` | Smart Power | `00` Off, `01` On |
| `28` | Low Voltage Alert | `00` Off, `01` On |
| `29` | Quiet Drive | `00` Off, `01` On |
| `2B` | K Low Band Enable | `00` Off, `01` On |
| `2C` | Caution Area | `00` Off, `01` On |

- Every number the official app reads at link-up now has a name.
- The sensitivity button cycles Extreme, High, Medium, Low, Auto. Verified.
- With Quiet Drive on, laser goes quiet by itself after a few seconds, with no mute frame and no status change. Verified.
- Volume is a physical dial. No volume control over BLE. Verified.
- **Over Speed Alert step down.** Stepping the speed down in the official app writes `14 00`, which turns the alert off, not the lower mph value. All 29 step-down taps from 160 to 20 wrote `00`, and the detector echoed `00` each time. Every step up wrote the right value. Verified. Same as Cruise alert on the RAD 490i and the Escort models. Write the mph value you want directly.
- **Taps that send nothing.** Three K Low Band Enable taps, made while the app's settings list showed a spinner, sent no write at all. The link stayed up and polling went on. A later tap wrote `2B 00`. Verified. Don't assume the official app's screen matches the detector. Read `8A` when it matters.

### RAD 490i (Verified unless marked)

- `84 00` returns one `8A` frame with 13 pairs.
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
- Voice Off writes `0A 00`, and the `8A` echo confirms it. Verified. In one other session a Voice Off tap sent no write at all. Why is open, question 57.
- Over Speed Alert and Cruise Alert were only tried On (`14` mph) and Off (`00`) on the RAD 490i. On the RAD 700i Over Speed Alert was stepped through every value from 20 to 160. Verified there.
- Cruise alert step down: the official app sends `00`, which turns the alert off. See the Escort page. Verified.

### Markers (RAD 490i and RAD 700i) (Verified)

- `F5 03 93 <m1> <m2>` writes the marker bits. The detector echoes `F5 03 97 <m1> <m2>` with the new state. Same command as the Redline 360c and Max 4.
- m1 bit 0 is Red Light Camera, bit 1 is Speed Camera, bit 3 is Speed Trap. m2 stayed `00`. On the RAD 700i each switch was toggled twice from the official app, with the same writes and echoes as the RAD 490i.
- Start state `1B 00`. Turning one switch off clears only its bit, for example Red Light Camera off writes `1A 00`.
- At login both models send `F5 03 9B 0B 00` and the current bits `F5 03 97 1B 00`. `9B` is the supported mask: bits 0, 1, and 3 are the three switches the app shows. `97` is the current state. Inferred.
- m1 bit 4 is set in the current state but is not in the mask. The app keeps it set in every write. Send back every bit you read. Verified.
- The app doesn't read markers when its marker page opens. It relies on the login reply and the echo.

### Band block

Read with `F5 01 86`. Written whole with `85`, echoed back in `8C`. Always write back every byte you read.

**Five bytes**, `F5 06 85 <b0> <b1> <b2> <b3> <b4>`. b1 to b3 have only been seen as `00`.

| Byte | Bit | Mask | Band | RAD 490i | RAD 700i |
|---|---|---|---|---|---|
| b0 | 0 | `01` | X band | Verified | Verified |
| b0 | 1 | `02` | K band | Verified | Verified |
| b0 | 2 | `04` | Ka Super Wide | Verified | Verified |
| b0 | 5 | `20` | Laser | Verified | Verified |
| b4 | 1, 2 | `06` | MultaRadar | not tested | Verified |

- At login the RAD 490i sends `F5 06 8F 27 00 00 00 00`. That is the supported band mask: X, K, Ka Super Wide, and laser, matching the four switches in the app. Inferred.
- The 700i's earlier `Ka` label for b0 bit 1 was wrong. K-Band off on the RAD 700i writes `24`. Verified.
- RAD 700i default `26 00 00 00 06`. RAD 490i default `26 00 00 00 00`. Verified. Our RAD 700i read `26 00 00 00 00` after MultaRadar was turned off in its menu.
- **Correction:** b0 bit 1 is K band, not Ka. The official app labels it K band on the RAD 490i and on the Escort Max 4. Verified.
- Both models accept the X band bit (`27`) and echo it. Verified.
- The official app writes the band block with `F5 06 85` and gets `F5 06 8C` with the same bytes. Verified.

### MultaRadar as one setting

The Cobra's own menu has one MultaRadar switch, b4 `06` or `00`. Verified. The official app shows separate MultaRadar CD and MultaRadar CT switches. On the RAD 700i the detector rewrites b4 from bit 1 (`02`). Verified from these writes and echoes:

```text
F5 06 85 26 00 00 00 02      MultaRadar CD on
F5 06 8C 26 00 00 00 06      echo: both bits set, MultaRadar on
F5 06 85 26 00 00 00 04      MultaRadar CD off, CT bit left set
F5 06 8C 26 00 00 00 00      echo: MultaRadar off
F5 06 85 26 00 00 00 04      MultaRadar CT on
F5 06 8C 26 00 00 00 00      echo: still off. RAD 700i, official app
```

- `02` turns MultaRadar on and the detector stores `06`. `04` alone is stored as `00`. Verified on the RAD 700i.
- So the app's MultaRadar CT switch can't turn MultaRadar on by itself. Write `06` or `00`.

## RAD 480i (Verified unless marked)

The RAD 480i is a RAD series Cobra. It speaks the same `F5` protocol as the RAD 490i, with the same short form `82` alert list, RAD setting numbers, and a 5 byte band block. It reports the same Device Information model (`ESCD5`) as the RAD 490i but differs in pairing, login timing, settings, and markers.

### Finding the detector

- Advert: flags, TX power, and the Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`. The scan response carries the complete local name `RAD 480i`. No manufacturer data. Public address.
- It stops advertising while a client holds the link. Inferred.
- Device Information: Model Number `ESCD5` (same as the RAD 490i), Manufacturer Name `Cobra` (the RAD 490i says `Cobra Electronics`), Software Revision `R01`, Serial Number, Regulatory Certification. The official app shows the firmware as "V R01", which is the Software Revision.
- PnP ID vendor 0xDEAD, product 0xDADE, version 0x0001. Inferred: placeholder values. Don't use the PnP ID to identify the model. Use the advert name or the `95` reply.
- `95` reply `F5 0B 95 00 "RAD 480i" 00`. Family byte `00`, like the RAD 490i.
- `92` reply `F5 06 92 40 "r10" 00`. This is not the version the official app shows.

### Services and characteristics

| Handle | UUID | Properties | Use |
|---|---|---|---|
| h001f | `2a668fa4-2902-4468-8568-3ebe69a930a0` | service | detector service |
| h0021 | `b5e22dea-31ee-42ab-be6a-9be0837aa344` | write | `F5` requests |
| h0023 | `b5e22deb-31ee-42ab-be6a-9be0837aa344` | read, notify, CCCD h0024 | `F5` replies |

- No `2901` user description descriptors, so the handles sit lower than on the RAD 490i. Find the characteristics by UUID. Don't hard code handles.
- ATT MTU 247.

### Pairing

- Enable notifications first. The CCCD write works without encryption.
- **Writes to the `dea` characteristic need encryption.** The first `F5` write on a new link gets ATT error 0x0F (Insufficient Encryption). Start pairing then. The RAD 490i needs no pairing.
- LE Legacy pairing, Just Works. The detector answers IO capability NoInputNoOutput, auth `01` (bonding only, no MITM, no Secure Connections), max key size 16.
- If the user declines the phone's pairing prompt, the phone drops the link. Retry the connection. Inferred.

### Login

- **The detector sends `A1` on its own**, about 50 ms after notifications are enabled, before the client sends `A3` or `A5`. It sends a fresh `A1` every 1.3 to 2 seconds until it gets a good answer. The RAD 490i waits for `A5` before its `A1`.
- Answer the newest `A1` with `A4`, and only after encryption is up. Answers sent before encryption are refused. Inferred: the detector checks the answer against its latest `A1`.
- `A3` gets `A2` as on the other models. Both use the same key sets as every other Escort and Cobra model.
- After the login the detector replies `F5 02 A3 00` and sends `A6 03` three times, as on the RAD 490i. No `A7`.

### Start replies

| Request | Reply | Note |
|---|---|---|
| `97` | `81 00` | no GPS, as on the RAD 490i |
| `AC` | `A8 05` | RAD value |
| `89` | `85 08` | |
| `84 00` | one `8A` frame, 15 pairs | see Settings |
| `82 <n>` | `8B <n> ...` then `8A <n> <v>` | as on the RAD 490i |
| `86` | `8C b0 b1 b2 b3 b4` | 5 byte band block |
| band mask | `8F 27 00 00 00 00` | X, K, Ka Super Wide, laser. Same as the RAD 490i |
| marker mask | `9B 1B 00` | four markers, see Markers |
| `97` marker state | `97 1B 00` | |
| `D1 00` | no reply | |

- Polling: send `A9 00 00` and `AA 00 00` about once a second. The detector pushes `82` about every 1.0 to 1.1 seconds (`F5 01 82` when clear) and `F5 02 99 03` about every 6.5 seconds without a request.

### Settings

Write `F5 03 83 n v`. The detector echoes `F5 03 8A n v`, usually in 35 to 190 ms. Sensitivity is echoed once. 15 settings, all with RAD numbers:

| No. | Name in the official app | Values |
|---|---|---|
| `15` | Language | `00` English, `01` Spanish |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0A` | Voice | `00` Off, `01` On |
| `28` | Low Voltage Alert | `00` Off, `01` On |
| `26` | Smart Power | `00` Off, `01` On |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum |
| `24` | Detail | `00` Less, `01` More |
| `25` | Screen Saver | `00` Off, `01` 1 minute, `03` 3 minutes |
| `27` | Vehicle Voltage Display | `00` Off, `01` On |
| `14` | Over Speed Alert | mph value, `00` Off. Allowed `14 A0 05`. The app's switch writes `14` (20 mph) for On |
| `13` | Cruise Alert | mph value `14` (20) to `A0` (160), step 5, `00` Off |
| `2B` | K Low Band Enable | `00` Off, `01` On |
| `29` | Quiet Drive | `00` Off, `01` On |
| `07` | Auto mute | `00` Off, `01` On |
| `01` | Sensitivity | `00` Auto, `07` Low, `08` Medium, `09` High |

Differences from the RAD 490i:

- Added: `26` Smart Power and `28` Low Voltage Alert (same numbers and values as the RAD 700i), and `27` Vehicle Voltage Display, a number not seen on any other Cobra.
- Removed: `2C` Caution Area.
- Sensitivity has no `0A` Extreme. The `8B` list is `00 07 08 09`.
- Every other number and option byte is the same as the RAD 490i.

Notes for clients:

- Build menus from the `8B` allowed lists. The lists on this unit match the table above.
- The official app sends `00` (Off) for every step down on the Cruise Alert stepper, and the detector stores `00`. Same app quirk as the other models. A client should write the mph value.
- A write can be accepted at the ATT level with no `8A` echo, rarely. Read the setting back with `82 <n>` if no echo arrives within about 1 second, and write again if needed.

### Markers

`F5 03 93 m1 m2`, echo `F5 03 97 m1 m2`. m1 `01` Red Light Camera, `02` Speed Camera, `08` Speed Trap, `10` Other. m2 stays `00`.

- The RAD 480i's mask `9B 1B 00` includes `10`, and the official app shows an Other switch for it. The RAD 490i and RAD 700i send `9B 0B 00` and show no Other switch. Use the `9B` mask to decide which switches to show. Inferred.
- Clearing one switch clears only its bit, for example Other off writes `0B 00`. Send back every other bit as read.

### Band block

`F5 06 85 b0 b1 b2 b3 b4`, echo `F5 06 8C` with the same bytes. Same layout and mask as the RAD 490i: b0 `01` X, `02` K, `04` Ka Super Wide, `20` laser. b1 to b4 stay `00`, so there is no MultaRadar switch (the RAD 700i has b4 `06`). Default `26 00 00 00 00` (X off).

### Alerts and laser

Short form `82`, 4 byte records, as on the RAD 490i. The detector pushes the first record at once, off the normal 1 second cycle, then follows the cycle. There is no end message. The next regular frame is simply `F5 01 82`.

**Laser is always one fixed 7 byte frame:**

```text
F5 05 82 00 01 38 06
         00 01          rate field, 128 by the seven bit rule. A constant, not the gun's rate
               38       band: (0x38 & 0x1F) >> 2 = 6, laser. Bit 5 set
                  06    strength, always the lowest step
```

- The rate field reads 128 for guns at 125 pps and at 200 pps. Every laser record is byte for byte the same frame. Verified. Don't show a pulse rate or gun type for this model.
- Strength is `06` for the whole alert. It is a fixed value, not a reading. Show laser as present or absent, with no strength meter.
- No direction. The record has no direction field, as on every RAD model.
- No gun ID. No other field could tell two guns apart.
- Bit 5 of the band byte stays set with Quiet Drive on. The RAD 700i clears it on laser under Quiet Drive.
- No mute frame, button frame, or lockout frame accompanies a laser alert.

### Status

- `99 03` normal. Status stayed `03` through short laser alerts with Auto mute on. Track the client's own mute from the `9E` echo. Inferred.

### Writes the client can skip

- `AE`, which the official app sends a few seconds after some alerts end. No reply, not needed.

## DualPro 360 (Verified unless marked)

The DualPro 360 is an Escort Max 360 class detector sold under the Cobra name. On the wire it is an Escort 360 model, not a RAD series Cobra. It uses the long form `A9` alert list with arrows, Escort setting numbers, and the Escort pairing and login. Only the names, the advertised service, and a smaller set of options are Cobra.

### Finding the detector

- Advert name `DualPro 360`, public address, no manufacturer data.
- It advertises the Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0`, not the Escort `b5e22de9-31ee-42ab-be6a-9be0837aa344`. A client that filters on the Escort service will miss it.
- Device Information: Model Number `DP360`, Manufacturer Name `Cobra Electronics`, Firmware Revision `1.0`, PnP ID vendor 0x000D (source Bluetooth SIG), product 0x0000, version 0x0110. The PnP ID and Firmware Revision match the Escort Max 360 Mk II exactly. Inferred: same BLE module.
- `95` reply `F5 0E 95 02 "DualPro 360" 00`. The family byte is `02`, a value not seen on any other model. Don't use the family byte to pick a protocol. Use the alert frame and the setting list.
- `92` reply `F5 13 92 40 "6.007K3.000N3.000"`. The official app shows the firmware as "V 3.000". Inferred: that is the `N` field.

### Services and characteristics

| Handle | UUID | Properties | Use |
|---|---|---|---|
| h001c | `2a668fa4-2902-4468-8568-3ebe69a930a0` | service | detector service |
| h001e | `b5e22dea-31ee-42ab-be6a-9be0837aa344` | write | `F5` requests |
| h0020 | `b5e22deb-31ee-42ab-be6a-9be0837aa344` | notify, CCCD h0021 | `F5` replies |
| h0023 | `b5e22dec-31ee-42ab-be6a-9be0837aa344` | write | not used by the app |

- Same characteristic UUIDs and handles as the Max 360 Mk II, under a different service UUID. Find the characteristics by UUID.
- No account characteristics (`...df1`, `...df2`) and no Wi-Fi characteristics. The client sends no account data.
- ATT MTU 23. The detector refuses a larger MTU, so frames over 20 bytes arrive split across notifications (the settings dump is 37 bytes). Reassemble by the `F5` length byte.

### Pairing and login

- Enable notifications first. The CCCD write works without encryption.
- The first `F5` write gets ATT error 0x05 (Insufficient Authentication). Start pairing then.
- LE Legacy pairing, Just Works. The detector answers IO capability NoInputNoOutput, auth `05` (bonding, MITM flag, no Secure Connections). It does not offer Secure Connections.
- Login after encryption is the Max 360 Mk II order: send `A3`, the detector sends `A1` and `A2`, send `A3` again, send `A4` (the answer to `A1`), the detector replies `A3 00` (accepted), then send `A5 00`. `A2` and `A4` use the same key sets as every other Escort and Cobra model.
- After the login the detector sends `A6 01` and `A7` until the client starts its once a second `A9 00 00`. Send `AB 00` about every 4 seconds too.

### Start replies

| Request | Reply | Note |
|---|---|---|
| `97` | `81 01` | GPS fitted. The RAD 480i and RAD 490i say `81 00` |
| `AC` | `A8 07` | Escort value. The RAD series sends `05` |
| `89` | `85 0A` | |
| `86` | `8C b0 b1 b2 b3 b4` | 5 byte band block |
| `8F` request | `8F 27 02 7F 7F 02` | 5 byte supported band mask |
| marker mask | `9B 1B 21` | same as the Escort 360 models |
| `D1 00` | `F0 D1` | no K filter group. Don't send `D0` |

### Settings

Write `F5 03 83 n v`. The detector echoes `F5 03 8A n v` in about 70 to 230 ms. Sensitivity (`01`) is echoed twice. 18 settings, all with Escort numbers:

| No. | Name in the official app | Values |
|---|---|---|
| `15` | Language | `00` English, `01` Spanish |
| `1A` | User Mode | `00` Novice, `01` Advanced |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0A` | Voice | `00` Off, `01` On |
| `0D` | Auto Power | `00` Off, `02` 1 Hour, `03` 2 Hours, `04` 4 Hours, `05` 8 Hours |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum, `04` Auto |
| `16` | Display Color | `01` Red, `02` Green, `03` Blue, `04` Copper |
| `06` | Meter Mode | `00` Standard Signal Meter, `02` SpecDisplay or Tech Display, `03` Simple |
| `04` | Pilot Mode | `00` Full Word, `0A` Full Word Scanning Bar |
| `17` | Display Actual Speed | `00` Off, `01` On |
| `14` | Over Speed Alert | mph, `14` (20) to `A0` (160) in steps of 5, `00` Off. The app shows an on/off switch only and writes `14` for On |
| `13` | Cruise Alert | mph, `14` (20) to `A0` (160) in steps of 5, `00` Off |
| `0F` | GPS Filter | `00` Off, `01` On |
| `10` | AutoLearn | `00` Off, `01` On |
| `07` | AutoMute | `00` Off, `02` Low, `03` Medium, `04` High |
| `08` | Audio Tones | `00` Standard, `02` Mild |
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK |
| `09` | Shifts | `00` Off, `01` Receive Only, `02` Shift |

Differences from the Escort 360 models:

- Not present: `1B` Arrow Mode, `1C` Over Speed Limit Alert, `23` Interface Mode, `2A` K Notch Filter, and the `D0` K filter group.
- `16` Display Color has `04` Copper and no `00` Amber.
- `06` Meter Mode offers only `00`, `02`, `03`.
- `08` Audio Tones has no `03` Standard Plus.
- `09` Shifts has no `03` to `06` timed options.
- Build menus from the `8B` allowed lists, not from a fixed Escort table. The `8B` lists on this unit match the table above exactly.
- The official app sends `00` (Off) for every step down on the Cruise Alert stepper, the same app quirk seen on the Escorts. A client should write the mph value.

### Markers

`F5 03 93 m1 m2`, echo `F5 03 97 m1 m2`. m1 `01` Red Light Camera, `02` Speed Camera, `08` Speed Trap, `10` Other. m2 `01` Red Light & Speed Camera, `20` Air Patrol. Same bits as the Escort 360 models.

### Band block

`F5 06 85 b0 b1 b2 b3 b4`, echo `F5 06 8C` with the same bytes. Five bytes, one fewer than the Escort 360 models. The bit layout of b0 to b4 is the Escort one:

| Byte | Bit mask | Band |
|---|---|---|
| b0 | `01` | X |
| b0 | `02` | K |
| b0 | `04` | Ka SuperWide |
| b0 | `20` | Laser |
| b1 | `02` | TSR |
| b2 | `01` to `40` | Ka Narrow 1 to 7 |
| b3 | `01` `02` `04` | Ka Narrow 8 to 10 |
| b4 | `02` | MultaRadar CD |

- No POP, MultaRadar CT, or Mesta Fusion. The mask `27 02 7F 7F 02` agrees.
- b3 bits 3 to 6 (`78`) are set but have no switch in the app. Write them back as read. Inferred: the K Narrow bits of the Redline 360c.

### Alerts

Long form `A9`, 5 byte records, the Escort 360 format. One record per signal, up to three per frame, about once a second. `F5 01 A9` when clear.

```text
F5 06 A9 32 3C 29 5F 1F
         32 3C 29          K 24114 MHz, band byte 29 (K, bit 5 set)
                  5F       arrow 2 (rear), front strength 31
                     1F    rear strength 31
```

- Frequency = `((r2 & 3) << 14) | (r1 << 7) | r0`. Band byte `29` K, `32` Ka, `38` laser. Bit 5 is set on live records.
- r3 bits 5 and 6 are the arrow. r3 bits 0 to 4 are front strength, r4 bits 0 to 4 rear strength.
- Arrow codes: `1` front, `2` rear, `3` side. A record with arrow `0` and r4 bit 5 set is also side. A record with arrow `0` and r4 bit 5 clear comes first in every radar alert. Inferred: no direction yet. Show no arrow for it.
- As an alert fades the arrow can swing to whichever meter is still above zero. Inferred. Smooth the arrow over the last few records rather than drawing each one.
- Laser records are `00 00 38 xx 20`. No gun ID (r0 and r1 stay `00`). The strength and arrow bytes are fixed values, not readings, and the detector lights no arrow. Show laser as present or absent, with no strength and no direction.
- With several signals the records come in band order laser, Ka, K. A new signal pushes an extra frame ahead of the 1 second cycle.

```text
F5 10 A9 00 00 38 5F 20 74 0E 32 5B 1F 57 3C 29 4B 0B
         laser            Ka 34676 MHz rear  K 24151 MHz rear
```

### Status, mute, and lockout

- `99` every 5 seconds: `03` normal, `07` muted. A status change is pushed at once, sometimes together with records (`F5 08 99 07 A9 ...`).
- Mute: send `F5 02 9E 01`. Echo in about 100 to 180 ms, `99 07` right after.
- Unmute: `F5 02 9E 00` is echoed but ignored. Status stays `07` until the mute ends. Same as the Escort 360 models.
- The detector's own mute button sends `F5 02 80 01` to the phone, then `99 07`. Extra presses during a muted alert change nothing.
- A mute covers new alerts of the same or a lower band that start while it lasts. A higher band ends it. Inferred. Status returns to `03` about 9 to 10 seconds after the last record.
- Lockout: the official app sent no `80` lockout request on this model and reported "No GPS" instead. A lockout reply is not known. Expect the Max 360 Mk II behavior (`84 01` when refused). Inferred.

### Writes the client can skip

- `AE` (the app sends it a few seconds after an alert ends) and `AD` (sent during some alerts, no reply). Neither is needed.

## Quirks

- **The Cobra can stop advertising after a client loses power mid-session.** It happened about 1 time in 16. Only a power cycle of the Cobra brings it back. Verified.
- **The RAD 490i can refuse a client after the client drops the link.** After a client-side disconnect, the RAD 490i kept advertising but didn't answer that client's connect requests for over 35 minutes, from both addresses it had used. Another central could still connect. Verified. That the detector blocks the address of a link that just ended is Inferred. Avoid dropping the link on purpose. If you must, reconnect from a fresh random address. A power cycle of the detector likely clears it. Inferred.
- **Several detectors at once.** The official app follows one detector at a time for pop-ups and mute. See the Escort page. Inferred.

Cobra, RAD 700i, RAD 490i, RAD 480i, and DualPro 360 are trademarks of their owners. Not affiliated with or endorsed by Cobra or Cedar Electronics.
