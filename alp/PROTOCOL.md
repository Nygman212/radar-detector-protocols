# AntiLaser Priority (ALP)

The ALP is a laser jammer system with front and rear heads and a Bluetooth LE control unit. It sends short binary frames on one custom service. Every frame on the data characteristic ends with a 7-bit checksum.

Each fact is tagged **Verified** (seen working on a real ALP), **Inferred** (from patterns, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things I don't know yet are in [`../OPEN-QUESTIONS.md`](../OPEN-QUESTIONS.md#antilaser-priority-alp).

The ALP asks for a PIN before it sends anything. **This repo doesn't publish PINs, how a PIN is encoded on the wire, or the bytes of the PIN reply.** It names the characteristic and the timing so a parser can recognize the step. PIN bytes are shown as `XX` everywhere.

Every hex example on this page is from our own ALP, captured with a third-party iPhone client. The official ALP app's traffic hasn't been captured yet. The ALP's advertised number is written `<serial>`.

Reference code: [`../clients/alp/`](../clients/alp/client.py). Test vectors: [`../test-vectors/alp.yaml`](../test-vectors/alp.yaml).

## Main flow

Connect, send the PIN, step the profile, and receive laser. PIN bytes are withheld.

```mermaid
sequenceDiagram
    participant P as Phone
    participant A as ALP
    P->>A: Connect, discover service 7fa87280
    P->>A: Notify on 7fa87482, 7fa87381, 7fa88583
    Note over A: Silent. No frame until a correct PIN
    P->>A: PIN write on 7fa87482 (withheld)
    A-->>P: 2-byte reply on 7fa87482 (withheld), rejected in about 80 ms
    Note over P,A: Link stays up
    P->>A: PIN write on 7fa87482 (withheld)
    A-->>P: 10 01 06 on 7fa88583
    A-->>P: 2-byte reply on 7fa87482 (withheld), accepted
    A-->>P: 91 01 00 00 12
    P->>A: 04 05 09 12
    loop Every 2 s from the client
        P->>A: E0 01 00 61
    end
    A-->>P: 90 11 02 23, profile C
    loop Idle
        A-->>P: 90 03 00 13, about every 0.8 s
    end
    P->>A: E0 0D 00 6D, next profile
    A-->>P: 90 11 00 21, profile A
    A-->>P: 90 06 0E 24, laser at the front, about 5 per second
    A-->>P: 90 03 00 13, laser over
```

## Framing on the data characteristic (Verified)

```text
hdr  type  data...  ck
```

- `hdr` has bit 7 set on every ALP frame: `90`, `91`, `92`, `97`, `9B`, `9E`. Phone frames start with `E0`, except the start request, which starts with `04`.
- Every byte after `hdr` is below `80`.
- `ck` is the sum of every earlier byte in the frame, AND `7F`. Example: `90 06 0E` sums to `A4`, so `ck` is `24`. It held on every frame in both directions on this characteristic.
- There is no length byte. The length follows from `hdr`:

| `hdr` | Length | Seen |
|---|---|---|
| `90` | 4 | status, laser, profile |
| `91` | 5 | once, right after the PIN is accepted |
| `92` | 6 | at start up and after each profile change |
| `97` | 11 | three copies at start up |
| `9B` | 15 | three copies at start up |
| `9E` | 18 | about once a second |
| `E0` (phone) | 4 | periodic frame and profile step |
| `04` (phone) | 4 | start request, once, after `91 01` |

- Each notification held exactly one frame, never split or joined. A buffer that cuts frames by `hdr` length costs nothing, so the reference decoder has one.
- No multi-byte number has been decoded yet, so byte order is open.
- The PIN characteristic and the `7fa88583` characteristic don't use this checksum. `10 01 06` fails it.

## Finding the ALP (Verified)

- Name `ALPriority <serial>`, where `<serial>` is six digits. Treat it like a serial number and don't publish yours.
- Advertises the 16-bit service `6570`.
- The connected GATT service is different. See GATT.

## GATT (Verified)

Service `7fa87280-a560-45a1-ab47-d74b6517b8ee`. It was the only service discovered. No Device Information service.

| Characteristic | Properties | Used for |
|---|---|---|
| `7fa87381-a560-45a1-ab47-d74b6517b8ee` | Write, Write Without Response, Notify (`1C`) | data: every checksummed frame, both ways |
| `7fa87482-a560-45a1-ab47-d74b6517b8ee` | Write, Write Without Response, Notify (`1C`) | PIN write and PIN reply |
| `7fa88583-a560-45a1-ab47-d74b6517b8ee` | Write, Write Without Response, Notify (`1C`) | one 3-byte frame at PIN accept |

- Turn on notify for all three, in the order `7482`, `7381`, `8583`. Each CCCD write succeeded. Whether the ALP needs all three, or this order, is open.
- Phone writes use Write with response, and the ALP acknowledged each with no ATT error.

## Pairing and connecting

- Connect takes about 0.15 to 0.17 s. Verified.
- No ATT security error was seen. Whether the ALP asks for a Bluetooth bond is open. A system pairing prompt is possible. Inferred.
- **The ALP is silent until it gets a correct PIN.** With notify on and no PIN it sends no frame on any characteristic, however long you wait. Verified.
- The ALP did not drop the link on its own. Verified.

## Message reference

Offsets count from `hdr`. Every data characteristic frame ends with `ck`. See Framing.

| Frame | Name | Direction | Captured example |
|---|---|---|---|
| PIN | PIN write | phone to ALP | withheld |
| `04 05` | Start request | phone to ALP | `04 05 09 12` |
| `E0 01` | Periodic frame | phone to ALP | `E0 01 00 61` |
| `E0 0D` | Next profile | phone to ALP | `E0 0D 00 6D` |
| PIN reply | PIN result | ALP to phone | withheld |
| `10 01` | Accept frame on `7fa88583` | ALP to phone | `10 01 06` |
| `91 01` | Ready | ALP to phone | `91 01 00 00 12` |
| `9B 06` | Identity, meaning open | ALP to phone | withheld |
| `97 05` | Start up block, meaning open | ALP to phone | withheld |
| `90 03` | Idle status | ALP to phone | `90 03 00 13` |
| `90 02` | Short status, meaning open | ALP to phone | `90 02 00 12` |
| `90 11` | Profile | ALP to phone | `90 11 00 21` |
| `90 0D` | Profile value, meaning open | ALP to phone | `90 0D 02 1F` |
| `92 0A`, `92 32` | Profile blocks, meaning open | ALP to phone | `92 0A 05 0A 00 2B` |
| `90 06`, `90 07` | Laser | ALP to phone | `90 06 0E 24` |
| `9E 08` | Once a second, meaning open | ALP to phone | withheld |

### Phone to ALP

#### PIN write (Verified)

Phone to ALP, on `7fa87482`. Reply: a 2-byte notification on the same characteristic.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 2 | PIN | 2 bytes for the PIN we used. Encoding not documented here |

```text
XX XX      PIN write, withheld
```

- **A wrong PIN is rejected fast.** The reply comes about 80 to 100 ms after the write, wrong or right. The two replies differ.
- **After a wrong PIN the link stays up** and the ALP sends nothing else. A right PIN sent afterward is accepted at once. One wrong try causes no lockout and no delay. What several wrong tries do is open.
- With the accepting reply the ALP also sends `10 01 06` on `7fa88583`, 2 ms earlier.

#### `04 05` Start request (Verified as sent)

Phone to ALP, once, right after `91 01` (the official flow sends it about 5 ms later). The ALP answers with `9B 06` about 58 ms after.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `04` |
| 1 | 1 | type | `05` |
| 2 | 1 | data | `09` |
| 3 | 1 | ck | `12` |

```text
04 05 09 12
04 05 09      meaning open
         12   ck: 04 + 05 + 09 = 12
```

- Whether the ALP needs it before it streams is open.

#### `E0 01` Periodic frame (Verified as sent)

Phone to ALP, every 2.0 s while connected. No direct reply.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `E0` |
| 1 | 1 | type | `01` |
| 2 | 1 | data | `00` |
| 3 | 1 | ck | `61` |

```text
E0 01 00 61
E0 01 00      meaning open
         61   ck: E0 + 01 + 00 = E1, AND 7F = 61
```

- The ALP kept streaming with this sent every 2 s. Whether it needs it, and how long it can stop, is open.

#### `E0 0D` Next profile (Verified)

Phone to ALP. Steps to the next profile. It carries no profile number. Reply: `90 11 <p>` twice, 0.47 to 0.53 s later.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `E0` |
| 1 | 1 | type | `0D` |
| 2 | 1 | data | `00` |
| 3 | 1 | ck | `6D` |

```text
E0 0D 00 6D
E0 0D 00      next profile
         6D   ck. C to A. Reply 90 11 00 21 about 0.5 s later
```

- Three writes in a row move the ALP from C to A, to B, and back to C.

### ALP to phone

#### PIN result (Verified)

ALP to phone, on `7fa87482`, 80 to 100 ms after a PIN write.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 2 | result | differs for a wrong and a right PIN. Not documented here |

Example withheld.

#### `10 01` Accept frame (Verified as sent)

ALP to phone, on `7fa88583`, once, 2 ms before the accepting PIN reply. Not sent after the wrong PIN.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 3 | value | `10 01 06`. No checksum. Meaning open |

```text
10 01 06      A version number is one guess, open
```

#### `91 01` Ready (Verified)

ALP to phone, once, about 0.25 s after the PIN is accepted. The first frame on the data characteristic.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `91` |
| 1 | 1 | type | `01` |
| 2 | 2 | data | `00 00` |
| 4 | 1 | ck | `12` |

```text
91 01 00 00 12
91 01            ready after the PIN
      00 00      meaning open
            12   ck
```

#### `9B 06` Identity (Verified as sent)

ALP to phone, three copies within 0.1 s, about 58 ms after `04 05 09 12`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `9B` |
| 1 | 1 | type | `06` |
| 2 | 7 | digits | seven ASCII digits. A serial or a version. Withheld until we know which |
| 9 | 5 | data | meaning open |
| 14 | 1 | ck | |

Example withheld.

#### `97 05` Start up block (Verified as sent)

ALP to phone, three copies within 0.1 s, about 2 s after the PIN.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `97` |
| 1 | 1 | type | `05` |
| 2 | 8 | data | meaning open. Withheld until we know it isn't per-unit |
| 10 | 1 | ck | |

Example withheld.

#### `90 03` Idle status (Verified)

ALP to phone, about every 0.81 s while no laser is seen.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `90` |
| 1 | 1 | type | `03` |
| 2 | 1 | data | `00` is the only value seen. Meaning of other values open |
| 3 | 1 | ck | `13` |

```text
90 03 00 13
90 03         idle status
      00      the only value seen
         13   ck
```

- It stops during laser and comes back 1 to 180 ms after the last laser frame. That is the only sign a laser event ended.
- It is the same in profiles A, B, and C.

#### `90 02` Short status (Verified as sent)

ALP to phone, three times in 2.2 s at start up, then once after each profile change. `90 03` resumes about 0.8 s later.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `90` |
| 1 | 1 | type | `02` |
| 2 | 1 | data | `00` |
| 3 | 1 | ck | `12` |

```text
90 02 00 12      Sent after a profile step. Meaning open
```

- Don't treat it as a lasting state change until its meaning is known.

#### `90 11` Profile (Verified)

ALP to phone, twice within 30 ms, about 0.5 s after each `E0 0D 00 6D`. Also sent once on its own at start up, so a client learns the current profile without asking.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `90` |
| 1 | 1 | type | `11` |
| 2 | 1 | profile | `00` A, `01` B, `02` C |
| 3 | 1 | ck | |

```text
90 11 00 21
90 11         profile
      00      A
         21   ck, after the step from C
```

| Event | Sent | Reply |
|---|---|---|
| start up | none | `90 11 02 23`, C |
| next profile from C | `E0 0D 00 6D` | `90 11 00 21`, A |
| next profile from A | `E0 0D 00 6D` | `90 11 01 22`, B |
| next profile from B | `E0 0D 00 6D` | `90 11 02 23`, C |

- The letters A, B, C are the client's labels, not the ALP's own indicator. The values `00`, `01`, `02` and their order are Verified. A look at the ALP's own indicator would close the labels.

#### `90 0D` Profile value (Verified as sent)

ALP to phone, right after each `90 11`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `90` |
| 1 | 1 | type | `0D` |
| 2 | 1 | value | `7F` in A and C, `02` in B. Meaning open |
| 3 | 1 | ck | |

```text
90 0D 02 1F
90 0D         profile value
      02      profile B
         1F   ck
```

#### `92 0A` and `92 32` Profile blocks (Verified as sent)

ALP to phone, at start up and after each profile change. Six bytes each.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `92` |
| 1 | 1 | type | `0A` or `32` |
| 2 | 3 | data | see the table below. Meaning open |
| 5 | 1 | ck | |

```text
92 0A 05 0A 00 2B
92 0A               profile block
      05            sub-field, changes with the profile
         0A 00      0A in C. 04 in A and B
               2B   ck, after the step to C
```

| Frame | A | B | C |
|---|---|---|---|
| `90 0D` | `7F` | `02` | `7F` |
| `92 0A 16` | `01 00` | `01 00` | `01 00` |
| `92 0A 05` | `04 00` | `04 00` | `0A 00` |

- `92 32 2D 50 01 42` came four times at start up only.
- These are probably per-profile settings. Inferred.

#### `90 06`, `90 07` Laser (Verified)

ALP to phone, about every 0.21 s (about 5 per second) for as long as the ALP sees laser.

```text
90  dir  gun  ck
```

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `90` |
| 1 | 1 | dir | `06` front heads, `07` rear heads |
| 2 | 1 | gun | gun ID. See Gun IDs |
| 3 | 1 | ck | sum AND `7F`. One higher for rear than front |

```text
90 06 0E 24
90            hdr
   06         front
      0E      LTI TruSpeed S, real gun
         24   ck: 90 + 06 + 0E = A4, AND 7F = 24
```

- `dir` is `06` when a front head sees the laser and `07` when a rear head does.
- `gun` is the same front and rear. Front and rear frames for one gun differ only in `dir`, so `ck` differs by one.
- Frames repeat with identical bytes for as long as the laser lasts. The largest gap between two frames of one event was 0.42 s, so a client can end an alert after about 0.5 s with no laser frame, or when `90 03` returns.
- **There is no end frame.** `90 03 00 13` coming back is the end.
- No head number, zone, strength, or duration field. A client has to time the event itself.
- `9E 08` keeps arriving about once a second during laser.
- Only `06` and `07` have been seen, with the ALP in its normal state. Whether another `dir` value marks laser seen without jamming is open.

#### `9E 08` Once a second (Verified as sent)

ALP to phone, about every 1.02 s, with no request. The same bytes idle and during laser while parked.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | hdr | `9E` |
| 1 | 1 | type | `08` |
| 2 | 15 | data | meaning open. Withheld until location is ruled out |
| 17 | 1 | ck | |

Example withheld.

## Gun IDs

`gun` indexes one fixed list of laser guns. The ALP sends the ID, never a name. The names below are the ones the official ALP Connect app shows for each ID. The names are Verified. Six IDs are also Verified from the ALP, and every one matched the app's name, so the rest of the table can be trusted the same way.

| `gun` | Gun | From the ALP |
|---|---|---|
| `01` | Marksman Compact | Verified, tester LRB/100/200/Compact/Marksman button |
| `02` | Atlanta Stealth |  |
| `03` | ProLaser |  |
| `04` | ProLaser 3 or 4 | Verified, tester PL3/PL4/ProLite+ button |
| `05` | Red Speed |  |
| `06` | FG21P |  |
| `07` | RI235B |  |
| `08` | RI235P |  |
| `09` | Stalker LZ1 |  |
| `0A` | TruSpeed | Verified, tester TruSpeed/TruCam button |
| `0B` | UltraLyte |  |
| `0C` | Unipar |  |
| `0D` | TruSpeed AJ |  |
| `0E` | TruSpeed S | Verified, real LTI TruSpeed S |
| `0F` | TraffiCapture TC-108 |  |
| `10` | Laveg |  |
| `11` | Atlanta Stealth 2 |  |
| `12` | Stalker LR | Verified, tester Stalker/StalkerLR button |
| `13` | Leivtec XV2 |  |
| `14` | Leivtec XV3 |  |
| `15` | Cam S1 |  |
| `16` | Velolaser |  |
| `1E` | Traffipatrol XR |  |
| `1F` | ProLaser 2 | Verified, tester PL2/Laser Atlanta button |
| `20` | LaserPatrol |  |
| `21` | Laser Ally |  |
| `22` | Laser Ally |  |
| `23` | Laser Ally |  |
| `24` | DragonEye |  |
| `25` | Laser Ally |  |
| `26` | Laser Ally |  |
| `27` | Stalker XLR |  |
| `28` | DragonEye |  |
| `29` | DragonEye |  |
| `2A` | DragonEye |  |
| `32` | PoliScan |  |
| `33` | Traffic Observer |  |
| `34` | ARH TrafficSpot |  |
| `46` | Camea |  |

- The app shows "New LIDAR - Update App!" for `17` to `1D` and has no name for `2B` to `31`, `35` to `45`, and `47` to `4F`. Show the raw ID for any value not in the table, and don't treat it as an error.
- Several IDs share a name (Laser Ally, DragonEye). Show the name, and keep the raw ID if a client needs to tell them apart.
- A tester button imitates a gun family. **The real LTI TruSpeed S sent `0E` and the tester's TruSpeed/TruCam button sent `0A`.** Verified. A tester button isn't proof of what a real gun sends.
- An ID stays the same for every frame of an event and between front and rear. Verified.

### Captured frames (Verified)

| `gun` | Source | Front frame | Rear frame |
|---|---|---|---|
| `0E` | LTI TruSpeed S | `90 06 0E 24` | `90 07 0E 25` |
| `0A` | tester TruSpeed/TruCam | `90 06 0A 20` | `90 07 0A 21` |
| `04` | tester PL3/PL4/ProLite+ | `90 06 04 1A` | `90 07 04 1B` |
| `1F` | tester PL2/Laser Atlanta | `90 06 1F 35` | `90 07 1F 36` |
| `12` | tester Stalker/StalkerLR | `90 06 12 28` | `90 07 12 29` |
| `01` | tester LRB/100/200/Compact/Marksman | `90 06 01 17` | `90 07 01 18` |

## Quirks

- Several start up and profile frames arrive in two to four identical copies within 0.1 s. Dedupe by content. Verified.
- Laser frames repeat with identical bytes. Treat a run of them as one event, and end it when `90 03` comes back. Verified.

## Not seen yet

We haven't seen any of these. They are open, not absent.

- A disarm or jam-to-kill command, and any reply to one.
- Laser seen while not jamming, or any other jam state.
- Park mode.
- A way to read or write profile settings by name.
- Battery or voltage.
- Firmware version in plain text. `10 01 06`, `97 05`, and `9B 06` are the candidates.

AntiLaser Priority and ALP are trademarks of their owners. TruSpeed is a trademark of Laser Technology, Inc. Not affiliated with or endorsed by either.
