# Escort family: Redline 360c, MaxCam 360c, Cobra RAD 700i

Escort's Bluetooth detectors use short binary frames that start with `F5`. The Cobra RAD 700i uses the same frames and the same official app, so it's documented here as an Escort-family device. Escort and Cobra don't publish the protocol. Everything here comes from our own detectors, captures of the official app talking to our own detectors, owner's manuals, and credited public notes.

Before settings writes work, the detector and client run a two-way challenge and response login. **This repo doesn't document how the answers are computed and doesn't publish keys.** It only names the opcodes so a parser can recognize them.

The official app's license forbids reverse compiling it. We didn't decompile any app or firmware.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

Spelling: prose uses Redline and MaxCam. Strings the detector itself sends, such as advertised names and model replies, are quoted exactly in the detector's own spelling, for example `REDLINE 360c` and `MAXcam360`.

## At a glance

- **MaxCam 360c.** Works end to end from our display: pairing, login, model, version, settings read and write, Ka and laser alerts on `82`, and mute. Verified, bench capture.
- **Redline 360c.** Paired from our display. Full sessions verified from an HCI snoop of the official app. Live Ka, K, and laser alert records verified from a bench capture. One strong source can show up as several Ka records. Verified, HCI snoop and bench capture.
- **Cobra RAD 700i.** Speaks the same `F5` framing and login. Model reply `RAD 700i` with family byte `03`, firmware string `@M1.2.4.0`, alerts on `82`, laser pulse rate in the alert record, and `9E` mute frames echoed. Verified, HCI snoop. Our own display has since connected, logged in, read settings, received alerts, and muted it. Verified, bench capture.
- **Other Escort models** (Max 4, Max 360, Max 360c, Max 360 MKII, Redline Ci 360c). Not tested. Whether they use this protocol is Unknown. See `../COVERAGE.md`.
- Link: Bluetooth LE, encrypted and bonded. Verified, bench capture (Escort and Cobra) and HCI snoop (Cobra).
- Connections at once: Unknown. The MaxCam doesn't seem to keep more than one bond. Inferred, bench capture.

## Shared framing

```text
F5  len  cmd  data...
```

- `F5` starts every frame. Verified, bench capture and HCI snoop.
- `len` counts `cmd` plus data. It doesn't count `F5` or itself. Verified.
- `cmd` always has bit 7 set. Verified.
- No checksum and no end byte. Every frame we captured is fully explained by its length. Verified.
- Data bytes can have bit 7 set (status replies do), so don't reject them. Verified, bench capture.
- Notifications can split a frame (20-byte chunks seen) or carry several. Buffer until you have `len + 2` bytes. Verified, bench capture.
- Strings are ASCII, ending in `00` inside the length. Verified, bench capture.

## Finding the detector

- **Redline 360c.** Name `REDLINE 360c`, in the detector's own spelling. Advertises service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. No manufacturer data. TX power 0. Verified, Mac scan.
- **MaxCam 360c.** One address, two adverts: `ESCORT MAXcam 360c` with the detector service, and `MAXcam360` with the detector service plus `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Both names are in the detector's own spelling. Public address. Verified, Mac scan.
- **Cobra RAD 700i.** Advertises the name `RAD 700i`. Verified, bench capture (our own phone's Bluetooth log). Its model reply says the same (Verified, HCI snoop). Advertised services Unknown from our own evidence. It never appeared in our Mac scans while a phone held its connection. That a held link stops its adverts is Inferred.
- Filter on the detector service UUID for Escort, not the name. Verified, Mac scan.
- Pairing-mode marker: none seen. Unknown whether one exists.
- The MaxCam kept advertising while its bonded phone was disconnected. Verified, Mac scan.

## Pairing and connecting

- Every characteristic in the detector service needs an encrypted, bonded link. Device Information reads don't. Verified, Mac GATT dump.
- From an ESP32 with NimBLE ("Just Works", bonding, Secure Connections), both Escorts paired in 1 to 3 seconds with no button press. Verified, bench capture.
- **The MaxCam doesn't keep our bond.** Reconnecting with saved keys hung until a 35-second timeout, five times. A fresh pairing worked every time. Delete your bond before each connect. Verified, bench capture.
- The MaxCam often fails 1 to 3 connection attempts before one succeeds. Verified, bench capture.
- **The Redline refused our display after one silent session.** After our display paired and sent a status request with no login, the Redline refused it for over ten minutes (HCI error `0x3E`) while a Mac could still connect. Verified, bench capture. That it blocks a client that bonds without logging in, until power-cycled, is Inferred. Don't leave an Escort session without the login.
- From a Mac, the Redline ignored macOS pairing (about 30 seconds of silence) and the MaxCam never completed a connection. Verified, Mac GATT dump. Cause Unknown.
- The Redline dropped an idle link after 30 to 60 seconds. Verified, Mac GATT dump.

## GATT

Detector service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. Characteristic UUIDs count up from the service and share the suffix `-31ee-42ab-be6a-9be0837aa344`.

- `b5e22dea`. Write. Client to detector `F5` frames. Verified on the MaxCam, bench capture.
- `b5e22deb`. Detector to client `F5` frames. Notify and read on the MaxCam, where a read returns the last frame sent (Verified, bench capture). Notify only in the Redline's Mac GATT dump (Verified, Mac GATT dump).
- `b5e22dec` to `b5e22df2`. Seven more characteristics on the Redline only (write, notify and read, write and read, in turn). Verified present, Mac GATT dump. Purpose Unknown, except that the official app writes the user's account login to two of them (Verified, HCI snoop). See Quirks.

The MaxCam showed only `...dea` and `...deb`. Verified, bench capture.

Cobra: the official app writes `F5` frames to one handle and receives on another, the same pattern as the Escort pair. Verified, HCI snoop. The Cobra's service and characteristic UUIDs are Unknown from our own evidence.

MaxCam second service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`: advertised, but our display didn't find it after connecting. Purpose Unknown. It may control the dash cam (Inferred). Dash cam control over BLE is in scope. See Dash cam below.

Device Information on the Redline (Verified, Mac GATT dump):

- Manufacturer Name: `ESCORT, Inc.`
- Model Number: `RL360CV2`
- Hardware Revision: `1.0`
- Firmware Revision `0x2A26`: `2.1`. Software Revision `0x2A28`: `8.43`. Verified, Mac GATT dump. Which one is the detector firmware is Unknown. Our guess is `2.1` (Inferred).
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x005C`, version `0x0100`.
- Serial Number: present. Never publish yours.

## Startup sequence

What works on the MaxCam. Verified, bench capture.

1. Delete any old bond, connect, pair fresh, turn on notifications on `...deb`.
2. Send status `F5 01 94`. Reply `F5 02 99 0B`.
3. Run the login in both directions. The MaxCam didn't start its half on its own for three minutes. It did after we sent `F5 01 A5`. If your session stays silent, check this first.
4. Read model `91`, version `89`, GPS fitted `97`, and all settings `84`.
5. Poll status about once a second. Handle unsolicited alerts.

After the login, the detector asks the client for data a phone normally supplies. See Quirks.

## Opcodes

Client to detector. Full list with risk classes in `opcodes.yaml`.

- `94` status. `F5 01 94`. Verified, bench capture and HCI snoop.
- `91` model info. `F5 01 91`. Verified, bench capture.
- `89` version. `F5 01 89`. Verified, bench capture.
- `97` GPS fitted. `F5 01 97`. Verified, bench capture.
- `A6` connection delay. `F5 01 A6`. Verified, bench capture. Name from public notes.
- `AC` display capabilities. `F5 01 AC`. Verified, bench capture.
- `84` all settings. `F5 02 84 00`. Verified, bench capture.
- `82` setting info. `F5 02 82 <n>`. Verified, bench capture and HCI snoop.
- `83` change setting. `F5 03 83 <n> <v>`. Ignored until the login finishes. Verified, bench capture.
- `86` band enables. `F5 01 86`. No direct reply seen. Verified, bench capture.
- `9E` mute. `F5 02 9E 01` mutes the MaxCam (Verified, bench capture with a test app) and the Cobra (Verified, HCI snoop plus listening, and from our own display, bench capture). The official app also sent `9E 00` to the Cobra (Verified, HCI snoop). Its effect is Unknown. No working unmute seen on any model. See Mute and lockout.
- `A3` login challenge, 10 data bytes. Verified opcode, bench capture.
- `A4` login answer, 10 data bytes. Verified opcode, bench capture.
- `A5` login state. `F5 01 A5`. Verified, bench capture.
- `A9` speed limit update. The official app sends `F5 03 A9 00 00` about once a second. Verified, HCI snoop on Redline and Cobra.
- `AA` actual speed update. `F5 03 AA 00 00` about once a second. Verified, HCI snoop on Cobra.
- `AB` over-speed data. `F5 02 AB 00` about every 5 seconds. Verified, HCI snoop on Cobra.
- `80` lock out current alert, `81` unlock. Inferred, public notes. Not tried.
- `85` set band enables, `9A` display message, `9B` play tone, `A0` model number, `A8` serial number, `C0` comm init. Inferred, public notes. Not tried.
- `AE`. `F5 01 AE`. The official app sent it to a Redline and a Cobra at once, about 7 seconds after each alert ended. Verified, HCI snoop. That it means end of alert or clear is Inferred. It isn't a mute.
- `D1`, `D3`, `AF`. Sent by the official app. Meaning Unknown, HCI snoop.
- `AD`. `F5 06 AD 03 01 00 <b> <x>`, sent by the official app to every connected detector at once, near the end of an alert. Seen with `<b> <x>` of `38 48`, `18 46`, and `00 4B`. `38` and `18` are laser band bytes. Meaning Unknown, HCI snoop. Don't send it.

Detector to client:

- `99` status. `F5 02 99 <s>`. Values seen: `03` idle, `0B`, and `0F` on the Cobra, `0B` and `0F` on the MaxCam. On the Cobra an unmuted alert reported `0B` and a muted one often reported `0F`. Bit 2 (`0x04`) follows some mutes but not all, see Mute and lockout. Bit 3 (`0x08`) is Unknown. Arrives about every 5 seconds in app sessions. Verified, bench capture and HCI snoop.
- `95` model info. Family byte, then name. `F5 15 95 00 "ESCORT MAXcam 360c" 00`. Cobra: `F5 0B 95 03 "RAD 700i"`. Verified, bench capture and HCI snoop. Family `00` Escort is Inferred, public notes. Family `03` Cobra is Inferred, from the one Cobra we have.
- `92` version. MaxCam: `F5 18 92 40 "ESCORT MAXcam 360cR23" 00`. Cobra: firmware string `@M1.2.4.0`. Verified, bench capture and HCI snoop. The meaning of `40` and of `R23` is Unknown (`R23` as version 2.3 is Inferred).
- `81` GPS fitted reply. `F5 02 81 01` means GPS present. Verified, bench capture.
- `A4` connection delay reply. `F5 03 A4 05 00`. Units Unknown. Verified, bench capture.
- `A8` display capabilities reply. `F5 02 A8 07`. Bit meanings Inferred, public notes.
- `8A` settings, pairs of number and value. Verified, bench capture.
- `8B` setting info, allowed values. Can arrive during alerts (MaxCam). Verified, bench capture.
- `8C` band enables. `F5 06 8C 22 02 3A 39 00` seen after a setting change. Not decoded. Verified, bench capture.
- `97` after a setting change, `F5 03 97 1B 01` (MaxCam). The Cobra sends `F5 03 97 1B 00` after every button press. Meaning Unknown. Verified, bench capture.
- `9E` mute echo. The detector sends back the same frame it received. Cobra in 60 to 150 ms (Verified, HCI snoop). MaxCam in 0.3 to 0.7 seconds (Verified, bench capture with a test app).
- `82` alert list, 4-byte records. Verified, bench capture and HCI snoop.
- `A9` alert list, 5-byte records. `F5 01 A9` (empty) answers each speed limit update. Sent about once a second while alerting, with one record per alert. Verified, HCI snoop and bench capture on Redline.
- `A1` login challenge from the detector, `A2` login answer, `A3` login state. Verified opcodes, bench capture and HCI snoop. `F5 02 A3 00` followed a successful login.
- `A6 01` and `A7`. The detector asks for speed limit and over-speed data after the login. Verified, bench capture. Meaning Inferred, public notes.
- `80` from the detector: front panel button pressed, `F5 02 80 01`. Sent on every press, with or without an alert. Verified on the Cobra, HCI snoop and bench capture. (As a write, `80` is lockout per public notes. Not tried.)
- `84` from the detector: `F5 02 84 6F` when the Cobra locks out the current alert from its buttons. `86`: `F5 02 86 6F` when it's unlocked. Verified on the Cobra, bench capture, one lock and unlock cycle. `6F` is Unknown. Public notes list `84` from the detector as a lock reply, which fits (Inferred, public notes).
- `8F`, `AE` (len 5). Seen in app sessions. Meaning Unknown, HCI snoop.
- `F0`, `F3`, `F4` unsupported or unknown setting. Inferred, public notes.

## Alert record format

Two forms. Which one a model uses is fixed per model as far as we've seen. Accept both.

**Short form, `82`, four bytes per alert.** Verified on MaxCam (bench capture with a test app) and Cobra (HCI snoop).

- r0, r1: frequency for radar. On the Cobra, laser pulse rate for laser. The MaxCam sends `00 00` for laser. Verified. See Frequency.
- r2: band. Verified, see Band byte.
- r3: strength. Only `06`, `0C`, `12`, `18`, and `1E` seen, steps of 6, on both the Cobra and the MaxCam. Verified, HCI snoop and bench capture. That this is a five-step meter scaled to 0 to 31 is Inferred.
- No direction byte. Verified.
- Empty list `F5 01 82` is the all clear. Verified.
- Only one alert per frame seen on the Cobra so far. Several records per frame is Inferred from the length rule.

```text
F5 05 82  5A 0E  32  06      MaxCam, Ka, strength 6
F5 05 82  73 0E  32  xx      Cobra, Ka
F5 05 82  58 3C  29  xx      Cobra, K
F5 05 82  7D 00  38  xx      Cobra, laser, 125 pps gun
F5 05 82  00 00  38  xx      MaxCam, laser
F5 01 82                     all clear
```

**Long form, `A9`, five bytes per alert.** Used by the Redline. Verified, bench capture with live Ka, K, and laser sources.

- Length tells the count: `F5 01 A9` none, `F5 06 A9` one, `F5 0B A9` two, `F5 10 A9` three. Verified, bench capture.
- r0, r1: frequency. Verified that they change with frequency (two K alerts 2 MHz apart differ by 2 in r0).
- r2: band, same table as the short form. Verified, see below.
- r3: Unknown. Values `5B`, `36`, `5F` seen. Public notes put strength in bits 0 to 4 and direction in bits 5 and 6 (Inferred, public notes). Under that layout our samples decode cleanly: `5B` is strength 27 with direction bits 2, `36` is strength 22 with direction bits 1, and `5F` is strength 31 with direction bits 2. Inferred. Source positions weren't recorded, so direction is still unconfirmed.
- r4: falls from `1F` to `00` as a signal fades, so it's likely strength, 0 to 31. Inferred, bench capture. Laser sent `20`, which is outside 0 to 31. Meaning of that bit Unknown.

Records from our Redline. Verified, bench capture:

```text
73 0E 32 5B 1F      Ka
57 3C 29 36 1F      K
00 00 38 5F 20      laser
```

**Several records for one source.** With one close Ka source, the Redline sent up to three Ka records in one frame, with frequency fields `74 0E`, `4B 0E`, and `1C 0F` or `1B 0F`. A Cobra beside it reported one record, `73 0E`. Verified, HCI snoop. Decoded with the frequency rule, the Redline's records are 34.676, 34.635, and 34.716 or 34.715 GHz. The true source was near 34.676 GHz, so the extras sit about 40 MHz below and above it. That they are receiver images from a strong, close source is Inferred. A client can drop Ka records that sit about 40 MHz either side of a stronger Ka record in the same frame (Inferred), and shouldn't assume each record is a separate source.

**Band byte r2.** `(r2 & 0x1F) >> 2` picks from: 0 X, 1 Ku, 2 K, 4 Ka, 5 POP, 6 laser, 7 Strelka. Layout Inferred, public notes. Three entries are Verified on our Redline, bench capture: `0x32` gives 4, Ka. `0x29` gives 2, K. `0x38` gives 6, laser. The Cobra and MaxCam send the same values (Verified, HCI snoop and bench capture). **Bit 5 (`0x20`) on the Cobra RAD 700i.** A K alert locked out with the detector's own buttons changed from `0x29` to `0x09`, and went back to `0x29` after an unlock. The mute press just before the lockout didn't change it. Verified, bench capture, one lock and unlock cycle. Bit 5 was also clear (`0x18`) on most laser records while Quiet Drive was quieting them, and laser can't be locked out. So the bit most likely means the detector itself is suppressing the alert (lockout or Quiet Drive), not lockout alone. Inferred. A user mute doesn't clear it: Ka records stayed `0x32` after app mutes. Verified, HCI snoop. On the Redline and MaxCam, bit 5 has only been seen set. Its meaning there is Unknown. Bits 0 and 1 are the top two bits of the frequency, see Frequency (Inferred).

**Photo radar, band byte bit 6.** When bit 6 (`0x40`) is set, the same index picks from a second table: 0 MultaRadar CD, 1 MultaRadar CT, 2 Gatso, 3 VG-2, 4 Robot. Inferred, public notes. Not seen on a real signal. Photo radar alerts are in scope. Camera database contents are not.

**Frequency.** One 16-bit number in MHz, packed as 2 + 7 + 7 bits:

```text
MHz = ((r2 & 0x03) << 14) | ((r1 & 0x7F) << 7) | (r0 & 0x7F)
```

Inferred, bench capture and HCI snoop. The low two bits of the band byte are the top of the number: Ka `0x32` has `10` (32768), K `0x29` and locked-out K `0x09` have `01` (16384), and laser `0x38` and `0x18` have `00`. That is the same as "add 16384 for K or 32768 for Ka", without a lookup. No record has had r0 or r1 at `80` or above, which fits seven-bit fields. An X or Ku sample, expected to have low bits `00`, would test it further.

Every sample lands inside its band. Redline Ka `73 0E` is 34.675 GHz and K `57 3C` is 24.151 GHz. MaxCam Ka `5A 0E` is 34.650 GHz and `72 0E` is 34.674 GHz. Cobra K `58 3C` is 24.152 GHz and Ka `73 0E` is 34.675 GHz.

Cross-check: for one Ka source, a Valentine One Gen2 beside the Cobra read 34.676 GHz, the Cobra sent `73 0E` (34.675 by the rule), and the official app showed 34.67. Verified to within 1 MHz on one Ka source, bench capture and app behavior. K hasn't been checked against a reference, so only show a frequency that lands inside its band.

Laser frequency field:

- Redline and MaxCam send `00 00`. Verified, bench capture. Public samples agree.
- The Cobra sends the laser gun's pulse rate, read with the same seven-bit rule as radar: `((r1 & 0x7F) << 7) | (r0 & 0x7F)`. Laser band bytes have low bits `00`, so no offset is added.
  - Bytes seen: `7D 00` (125), `64 00` (100), `7C 00` (124), `67 00` (103), `63 00` (99), `00 01` (128), and `39 01` (185). Verified, HCI snoop and bench capture. The 125 and 100 records matched the gun settings used. `67 00` and `63 00` came while the gun drifted around its 100 setting.
  - Why seven bits: on one gun the field went `7C 00`, `7D 00`, then `00 01` while the gun's own readout drifted from 125 to 128. Seven-bit gives 124, 125, 128. Plain 16-bit gives 124, 125, 256. No record has had r0 at `80` or above. Verified, HCI snoop.
  - `39 01` reads as 185, a rate one of our guns can be set to. Which gun and setting produced it wasn't logged, so that pairing is Inferred. An earlier draft read it as a plain 16-bit number (313), which was wrong.

**Direction.** The short form has no direction byte (Verified). Where the long form carries direction is Unknown (see r3). Some detectors have no arrows. The Cobra RAD 700i's manual shows no arrows (Inferred, manual). A client must treat direction as absent, not as front, whenever the record has no direction or the model has no arrows. Draw no arrow rather than a guessed one.

## Mute and lockout

- **MaxCam: `F5 02 9E 01` mutes.** During a live alert, a test app sent `F5 02 9E 01`, the alert muted, and the MaxCam echoed `F5 02 9E 01` 0.3 to 0.7 seconds later. Status bit 2 was set about 4 seconds after that. Verified, bench capture with a test app. `9E 00` also echoes (Verified), but there is no unmute that we've seen work. Treat mute as one-way.
- **Redline: no working unmute seen.** Unmute failed from the official app and from a test app on a live Redline alert. Verified, app behavior. That the Redline has no separate unmute is Inferred from that failure. Send `9E 01` to mute and don't rely on `9E 00`. Whether `9E 01` mutes a live Redline alert, and whether a second `9E 01` toggles mute off, are Unknown.
- **Cobra: `F5 02 9E 01` mutes.** With the Cobra's own auto mute off, the official app sent `F5 02 9E 01` during a live Ka alert, the Cobra echoed it in 60 to 150 ms, and the alert went quiet. Verified, HCI snoop plus listening, three times. The same frame from our own display also muted it. Verified, bench capture. Earlier presses sent `F5 02 9E 00`, also echoed. Whether `9E 00` mutes or unmutes is Unknown.
- **Status `99` bit 2 (`0x04`) is a mute hint, not proof.** Cobra RAD 700i, auto mute off: an unmuted Ka alert reported `F5 02 99 0B`. After an official app mute or the front panel mute button, it reported `F5 02 99 0F` within 2 to 7 seconds, then `0B` again 20 to 30 seconds after the alert ended. Verified, HCI snoop. After a mute sent from our own display, the Cobra echoed `9E 01` and went quiet, but status stayed `0B` for the whole alert. Verified, bench capture. Quiet Drive quieting a laser alert didn't set it either (Verified, HCI snoop plus listening). Why bit 2 follows some mutes and not others is Unknown. Use the `9E` echo and `80 01` events for mute state. Bit 3 (`0x08`) was set in both `0B` and `0F`. Its meaning is Unknown. On a MaxCam the bit stayed set from one alert into the next one about a minute later, so treat it as detector state, not a per-alert flag. Verified, bench capture.
- **The Cobra's mute button toggles.** Each press during an alert sends `F5 02 80 01`, whether it mutes or unmutes (pressed twice in a row: muted, then unmuted, by ear). When muted, one press unmutes. A client has to flip its mute state on each `80 01`. Verified, bench capture.
- **Front panel mute button: `F5 02 80 01` from the detector.** Pressing the Cobra's mute button during a Ka alert sent `F5 02 80 01`, then a settings burst (`8A`, `8C`, `97`). Status turned muted two seconds later. Verified, HCI snoop.
- With a Redline and a Cobra connected to the official app at the same time, the app sent mute only to the Cobra, never to the Redline. Verified, HCI snoop.
- In an earlier session, mutes pressed on the Cobra itself produced no `9E` from the app. Verified, HCI snoop.
- No per-alert user mute flag found. Unknown. On the Cobra, band byte bit 5 clear marks an alert the detector is suppressing, such as a lockout (Verified for one K lockout, wider meaning Inferred). See Alert record format.
- Lockout `80` and unlock `81`: Inferred, public notes. Not tried.
- **Cobra buttons during K:** press 1 mutes, press 2 opens the lockout prompt, press 3 locks out. Each press sends `80 01`, followed by a full settings dump (`8A`). Verified, bench capture.
- **Cobra lockout reports:** `F5 02 84 6F` when the Cobra locks out the current alert from its buttons, `F5 02 86 6F` when it's unlocked. Verified, bench capture, one cycle. `6F` is Unknown.
- **A second `9E 01` doesn't unmute the Cobra.** `9E 01` sets muted. The unmute write is Unknown. Verified, bench capture.
- Wait for the detector to confirm any change. The detector's buttons override the client. Verified on the Cobra, where the front button unmutes a client mute, bench capture.

## Settings

- Read all: `F5 02 84 00`. Reply `8A` with number and value pairs. Verified, bench capture.
- Allowed values: `F5 02 82 <n>`. Reply `8B <n> <values>`, then `8A <n> <current>`. Verified, bench capture.
- Write: `F5 03 83 <n> <v>`. Ignored before the login, accepted after. Verified, bench capture.
- Sensitivity write `F5 03 83 01 05` read back `8A 01 05`. Restored with `F5 03 83 01 00`. Verified twice, bench capture.

Setting numbers come from public notes. Value names come from the manuals matched to our MaxCam (Inferred unless marked). Allowed and current values listed below were read from our MaxCam (Verified, bench capture).

- `01` Sensitivity. Allowed on our MaxCam: `00 01 06 05`. `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK (by elimination).
- `02` Brightness. `00` to `04`: Dark, Min, Med, Max, Auto.
- `04` Pilot.
- `06` Meter mode. Order Unknown.
- `07` AutoMute. Off, Low, Med, High.
- `08` Tones. Mapping Unknown.
- `0A` Voice. Mapping Unknown.
- `0D` AutoPower. `00` Off.
- `0E` Units. `00` English.
- `0F` GPS filter. `01` On.
- `10` AutoLearn. `01` On.
- `13` Cruise alert, mph. `20` matches the manual's 20 mph default.
- `14` Over speed. `00` Off.
- `15` Language. `00` English.
- `16` Display color. Allowed `03 02 01 00`. `03` Blue on our unit (factory default).
- `17` Speed display.
- `1A` User mode. `01` Advanced matches the manual default.
- `1B` Arrow mode. Allowed `01 02 04`: Single, Multiple, Band.
- `09`, `1C`, `23`. Unknown.

Cobra RAD 700i, from its own menu and buttons while connected:

- `01` Sensitivity. `0A` (10) at power on, which the unit showed as Extreme. The front button cycles Extreme, High, Medium, Low, Auto, then back to Extreme. One press read back `09`. That the rest step down from there is Inferred. Verified for `0A` and the cycle order, bench capture. The manual lists Highway, Medium, Low, and Auto, which doesn't match the unit (Inferred, manual).
- `1D` (29) Quiet Drive. `01` On, `00` Off. It changed when Quiet Drive was switched in the menu. With it on, a laser alert went quiet by itself after a few seconds, with no mute frame sent and status still `0B`. Verified, bench capture and HCI snoop plus listening.
- Volume is a physical dial. No volume control was seen over BLE. Whether the dial position is reported is Unknown. The unit has GPS, but no speed has been seen in any frame. Verified by absence, HCI snoop and bench capture.
Mute button and lockout behavior on the Cobra is under Mute and lockout.

The Redline's setting values haven't been mapped. Don't assume they match. Its manual lists: Sensitivity Highway, Auto, AutoNoX, and AutoLoK. Meter mode has 8 choices. AutoPower Off, 1, 2, 4, or 8 hours. Setting `03` is Dark mode, Standard or Full. Inferred, manual and public notes. The Redline's numbering for these values is Unknown.

## Dash cam (MaxCam 360c)

Dash cam control over BLE is in scope for the MaxCam 360c. Video transfer over Wi-Fi is not.

- The `MAXcam360` advert carries a second service, `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Verified, Mac scan.
- Our display didn't find that service after connecting to the detector. Whether it's only in the advert or needs a separate connection is Unknown.
- Purpose Unknown. Camera controls such as emergency clip and microphone are Inferred from the manual.
- Next step: a full service dump from our display, and an HCI snoop of the official app while pressing camera controls.

## Quirks

- **Account login written to the detector.** Right after connecting, the official app writes the user's account email and a password or token to two of the Redline's extra characteristics. Verified, HCI snoop. Never publish captures containing them. Reset an Escort before selling it. No such writes went to the Cobra. Verified, HCI snoop.
- **Speed requests.** After the login, the MaxCam sends `F5 02 A6 01` every 5 seconds and `F5 01 A7` every 2 seconds. Our display didn't answer, and the MaxCam dropped the link about every 3 minutes. Verified, bench capture. That the two are linked is Inferred. The official app instead pushes `A9`, `AA`, and `AB` updates on its own.
- The MaxCam dropped the link after 112 seconds with no login. Verified, bench capture.
- The Redline accepted CCCD writes without encryption, but nothing arrived. Verified, Mac GATT dump.
- On the detector: hold MRK and MUTE at power-on to show serial and version. Hold MRK and BRT to restore defaults. Inferred, manual.
- The Cobra shows a Bluetooth icon while paired with a phone. Inferred, manual.
- **The Cobra can stop advertising after a client loses power.** In 48 abrupt power cuts of our client mid-session, the Cobra stopped advertising entirely 3 times. Nothing saw it for 10 minutes, and only a power cycle of the Cobra brought it back. Cutting the Cobra's own power, alone or together with the client, always recovered. Verified, bench capture.
- A Cobra front button press with no alert sent `F5 02 80 01`, then `F5 03 8A F7 F4`. Meaning of `F7 F4` Unknown. Verified, bench capture.
- Pressing mute on a locked-out Cobra alert removes the lockout. Verified, bench capture.

## Unknowns

Ranked by value to a client developer:

1. Whether `9E 01` mutes a live Redline alert, and whether any frame unmutes a Redline or a Cobra (`9E 00` on a muted Cobra hasn't been tested by ear).
2. Lockout `80` and unlock `81` on a live alert.
3. Direction in the `A9` record, the meaning of r3, and whether band byte bit 5 means lockout or any detector-side suppression (repeat with Quiet Drive off, and on a Redline and a MaxCam).
4. The radar frequency rule against a known K or X source, and whether the Redline's extra Ka records are receiver images.
5. A photo radar alert (band byte bit 6) on any Escort-family model.
6. Status byte bit 3, why bit 2 didn't follow a mute from our display, and what `AE` means.
7. Cobra service and characteristic UUIDs from our own scan.
8. How to answer `A6` and `A7`, and whether that stops the drops.
9. Redline and Cobra settings maps.
10. The MaxCam's second service (dash cam) and the Redline's extra characteristics.
11. Which Device Information string is detector firmware.
12. Whether a detector accepts more than one bonded phone.
13. Every Escort model we haven't tested.

Escort, Redline, MaxCam, Drive Smarter, Cobra, and RAD 700i are trademarks of their owners. Not affiliated with or endorsed by Escort, Cobra, or Cedar Electronics.


## Cobra RAD 700i: settings, unmute, and app lockout (official app capture)

Captured from the official app talking to a RAD 700i, every write matched to a narrated tap.

- **Unmute: `F5 02 9E 00`.** The Cobra echoes `F5 02 9E 00` in about 100 ms and status `99` goes from `07` back to `03`. Same on radar and laser. Verified, HCI snoop.
- **Mute status:** `99` reads `03` unmuted and `07` muted during an alert (bit 2 = muted). Verified, HCI snoop.
- **Settings write:** `F5 03 83 <n> <v>`. The app reads each setting at link-up with `F5 02 82 <n>`. Verified, HCI snoop.
  - `01` sensitivity: Auto 0, Low 7, Medium 8, High 9, Extreme 10. Verified.
  - `07` auto mute: 1 on, 0 off. Verified.
  - `13` cruise alert speed in mph (20 to 45 seen). 0 likely turns it off. Inferred.
  - `16` display color: red 1, green 2, blue 3, yellow 6, white 7. Verified.
  - `25` screen saver: off 0, 1 minute 1, 3 minutes 3. Verified.
  - `29` Quiet Drive: 1 on, 0 off. Verified.
- **Band settings:** read with `F5 01 86`, written whole with `F5 06 85 <b0> 00 00 00 <b4>`. In `b0` (default `26`), bit 5 is laser, bit 1 is Ka, bit 2 is Ka Super Wide. Verified, HCI snoop. Bit 0 followed an Expand toggle. Inferred. `b4` (default `06`) is Multi Radar, see below.
- **Lockout and unlock from the app:** lockout `F5 01 80`, unlock `F5 01 81`. The Cobra acknowledges with `F5 02 84 6F` and `F5 02 86 6F`. Verified, HCI snoop.
  - The lockout is stored by GPS position and applies the next time the signal shows up. The alert that was active keeps alerting. On the next encounter it alerted for a few seconds, then the record's band byte cleared bit 5 (locked out). After unlock, bit 5 was set again within seconds. Verified, HCI snoop, one cycle.
  - Without a GPS fix, two lockout requests were acknowledged with `84 6F` but nothing was locked out. So the acknowledgment alone is not proof. Use band byte bit 5. Inferred: lockout needs a GPS fix.
- **Settings dump:** after a change from the detector's own menu, the Cobra sends `8A` with `<setting> <value>` pairs, and `8C` with the band block. Verified, bench capture.
- **Multi Radar is one setting on the RAD 700i.** Its own menu has a single switch, and turning it off changed the band block `b4` from `06` to `00`. The official app shows separate MRCD and MRCT switches that sent `02` and `04`. Whether the Cobra honors one without the other is Unknown.
