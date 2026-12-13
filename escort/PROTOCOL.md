# Escort family: REDLINE 360c, MAXcam 360c, Cobra RAD 700i

Escort's Bluetooth detectors use short binary frames that start with `F5`. The Cobra RAD 700i uses the same frames and the same official app, so it's documented here as an Escort-family device. Escort and Cobra don't publish the protocol. Everything here comes from our own detectors, captures of the official app talking to our own detectors, owner's manuals, and credited public notes.

Before settings writes work, the detector and client run a two-way challenge and response login. **This repo doesn't document how the answers are computed and doesn't publish keys.** It only names the opcodes so a parser can recognize them.

The official app's license forbids reverse compiling it. We didn't decompile any app or firmware.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

## At a glance

- **MAXcam 360c.** Works end to end from our display: pairing, login, model, version, settings read and write, mute echo, one live Ka alert. Verified, bench capture.
- **REDLINE 360c.** Paired from our display. Full sessions verified only from an HCI snoop of the official app. Verified, HCI snoop.
- **Cobra RAD 700i.** Speaks the same `F5` protocol and login. Verified, HCI snoop. Never seen in our own scans.
- Link: Bluetooth LE, encrypted and bonded. Verified, bench capture (Escort), HCI snoop (Cobra).
- Connections at once: Unknown. The MAXcam doesn't seem to keep more than one bond. Inferred, bench capture.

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

- **REDLINE 360c.** Name `REDLINE 360c`. Advertises service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. No manufacturer data. TX power 0. Verified, Mac scan.
- **MAXcam 360c.** One address, two adverts: `ESCORT MAXcam 360c` with the detector service, and `MAXcam360` with the detector service plus `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Public address. Verified, Mac scan.
- **Cobra RAD 700i.** Advertised name and services Unknown. It never appeared in our Mac scans. A phone holding its connection is the likely cause (Inferred). Its model reply says `RAD 700i` (Verified, HCI snoop).
- Filter on the detector service UUID for Escort, not the name. Verified, Mac scan.
- Pairing-mode marker: none seen. Unknown whether one exists.
- The MAXcam kept advertising while its bonded phone was disconnected. Verified, Mac scan.

## Pairing and connecting

- Every characteristic in the detector service needs an encrypted, bonded link. Device Information reads don't. Verified, Mac GATT dump.
- From an ESP32 with NimBLE ("Just Works", bonding, Secure Connections), both Escorts paired in 1 to 3 seconds with no button press. Verified, bench capture.
- **The MAXcam doesn't keep our bond.** Reconnecting with saved keys hung until a 35-second timeout, five times. A fresh pairing worked every time. Delete your bond before each connect. Verified, bench capture.
- The MAXcam often fails 1 to 3 connection attempts before one succeeds. Verified, bench capture.
- **The REDLINE refused our display after one silent session.** After our display paired and sent a status request with no login, the REDLINE refused it for over ten minutes (HCI error `0x3E`) while a Mac could still connect. Verified, bench capture. That it blocks a client that bonds without logging in, until power-cycled, is Inferred. Don't leave an Escort session without the login.
- From a Mac, the REDLINE ignored macOS pairing (about 30 seconds of silence) and the MAXcam never completed a connection. Verified, Mac GATT dump. Cause Unknown.
- The REDLINE dropped an idle link after 30 to 60 seconds. Verified, Mac GATT dump.

## GATT

Detector service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. Characteristic UUIDs count up from the service and share the suffix `-31ee-42ab-be6a-9be0837aa344`.

- `b5e22dea`. Write. Client to detector `F5` frames. Verified on the MAXcam, bench capture.
- `b5e22deb`. Notify, read. Detector to client `F5` frames. A read returns the last frame sent. Verified on the MAXcam, bench capture.
- `b5e22dec` to `b5e22df2`. Seven more characteristics on the REDLINE only (write, notify and read, write and read, in turn). Verified present, Mac GATT dump. Purpose Unknown, except that the official app writes the user's account login to two of them (Verified, HCI snoop). See Quirks.

The MAXcam showed only `...dea` and `...deb`. Verified, bench capture.

Cobra: the official app writes `F5` frames to one handle and receives on another, the same pattern as the Escort pair. Verified, HCI snoop. The Cobra's service and characteristic UUIDs are Unknown from our own evidence.

MAXcam second service `c46b558b-...`: advertised, but our display didn't find it after connecting. Purpose Unknown. It may control the dash cam (Inferred).

Device Information on the REDLINE (Verified, Mac GATT dump):

- Manufacturer Name: `ESCORT, Inc.`
- Model Number: `RL360CV2`
- Hardware Revision: `1.0`
- Two revision strings, `2.1` and `8.43`. Which is detector firmware is Unknown. Our guess is `2.1` (Inferred).
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x005C`, version `0x0100`.
- Serial Number: present. Never publish yours.

## Startup sequence

What works on the MAXcam. Verified, bench capture.

1. Delete any old bond, connect, pair fresh, turn on notifications on `...deb`.
2. Send status `F5 01 94`. Reply `F5 02 99 0B`.
3. Run the login in both directions. The MAXcam didn't start its half on its own for three minutes. It did after we sent `F5 01 A5`. If your session stays silent, check this first.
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
- `9E` mute. `F5 02 9E 01` mute, `F5 02 9E 00` unmute. Verified echo, bench capture. Effect on a live alert Unknown.
- `A3` login challenge, 10 data bytes. Verified opcode, bench capture.
- `A4` login answer, 10 data bytes. Verified opcode, bench capture.
- `A5` login state. `F5 01 A5`. Verified, bench capture.
- `A9` speed limit update. The official app sends `F5 03 A9 00 00` about once a second. Verified, HCI snoop on REDLINE and Cobra.
- `AA` actual speed update. `F5 03 AA 00 00` about once a second. Verified, HCI snoop on Cobra.
- `AB` over-speed data. `F5 02 AB 00` about every 5 seconds. Verified, HCI snoop on Cobra.
- `80` lock out current alert, `81` unlock. Inferred, public notes. Not tried.
- `85` set band enables, `9A` display message, `9B` play tone, `A0` model number, `A8` serial number, `C0` comm init. Inferred, public notes. Not tried.
- `D1`, `D3`, `AE`, `AF`. Sent by the official app. Meaning Unknown, HCI snoop.

Detector to client:

- `99` status. `F5 02 99 <s>`. Values seen: `03` idle (Cobra), `0B`, `0F`. Bit meanings Unknown. Arrives about every 5 seconds in app sessions. Verified, bench capture and HCI snoop.
- `95` model info. Maker byte, then name. `F5 15 95 00 "ESCORT MAXcam 360c" 00`. Cobra sent maker byte `03` and `RAD 700i`. Verified, bench capture and HCI snoop. Maker `00` Escort is Inferred, public notes. Maker `03` Cobra is Inferred.
- `92` version. MAXcam: `F5 18 92 40 "ESCORT MAXcam 360cR23" 00`. Cobra: a string like `@M1.2.4.0`. Verified. The meaning of `40` and of `R23` is Unknown (`R23` as version 2.3 is Inferred).
- `81` GPS fitted reply. `F5 02 81 01` means GPS present. Verified, bench capture.
- `A4` connection delay reply. `F5 03 A4 05 00`. Units Unknown. Verified, bench capture.
- `A8` display capabilities reply. `F5 02 A8 07`. Bit meanings Inferred, public notes.
- `8A` settings, pairs of number and value. Verified, bench capture.
- `8B` setting info, allowed values. Verified, bench capture.
- `8C` band enables. `F5 06 8C 22 02 3A 39 00` seen after a setting change. Not decoded. Verified, bench capture.
- `97` after a setting change, `F5 03 97 1B 01`. Meaning Unknown. Verified, bench capture.
- `9E` mute echo. Verified, bench capture.
- `82` alert list, 4-byte records. Verified, bench capture and HCI snoop.
- `A9` alert list, 5-byte records. `F5 01 A9` (empty) answers each speed limit update. Verified, HCI snoop on REDLINE.
- `A1` login challenge from the detector, `A2` login answer, `A3` login state. Verified opcodes, bench capture and HCI snoop. `F5 02 A3 00` followed a successful login.
- `A6 01` and `A7`. The detector asks for speed limit and over-speed data after the login. Verified, bench capture. Meaning Inferred, public notes.
- `80` mute button pressed. Inferred, public notes.
- `8F`, `AE`. Seen in app sessions. Meaning Unknown, HCI snoop.
- `F0`, `F3`, `F4` unsupported or unknown setting. Inferred, public notes.

## Alert record format

Two forms.

**Short form, `82`, four bytes per alert.** Verified on MAXcam (bench capture) and Cobra (HCI snoop).

- r0, r1: frequency.
- r2: band.
- r3: strength, 0 to 31. Values `06` to `1E` seen.
- No direction byte.
- Empty list `F5 01 82` is the all clear. Verified.

```text
F5 05 82  5A 0E  32  06      MAXcam, Ka, strength 6
F5 01 82                     all clear
```

**Long form, `A9`, five bytes per alert.** REDLINE uses `A9` (Verified, HCI snoop, empty lists only). Record layout from public notes (Inferred):

- r0, r1: frequency.
- r2: band.
- r3: bits 0 to 4 strength 0 to 31. Bits 5 and 6 direction: 0 none, 1 front, 2 rear, 3 side.
- r4: Unknown. Changes during an alert.
- Several alerts mean several records. A status reply can also carry `A9` and records after its status byte (Inferred, public notes).

**Band byte r2.** `(r2 & 0x1F) >> 2` picks from: 0 X, 1 Ku, 2 K, 4 Ka, 5 POP, 6 laser, 7 Strelka. Bit 6 switches to a second list: MultaRadar CD, MultaRadar CT, Gatso, VG-2, Robot. Bits 0, 1, and 5 are Unknown. Layout Inferred, public notes. Values seen, consistent with it: `32` Ka, `29` K, `38` laser. Verified, bench capture and HCI snoop.

**Frequency.** Read r0 and r1 as seven bits each: `(r1 << 7) | r0` MHz. Add 16384 for K-band types or 32768 for Ka. Inferred. Every sample we have lands inside its band: MAXcam Ka `5A 0E` is 34.650 GHz, Cobra K `58 3C` is 24.152 GHz, Cobra Ka `73 0E` is 34.675 GHz, plus three public X and K samples. None came from a source of known frequency, so only show a frequency that lands inside its band. Laser sent `00 00` in public samples but `7D 00` on our Cobra (Verified, HCI snoop). Whether that's a pulse rate is Unknown.

Synthetic long-form example, Ka 34.700 GHz, front, strength 20:

```text
F5 06 A9  0C 0F  10  34  00
```

## Mute and lockout

- `F5 02 9E 01` and `F5 02 9E 00` echo on the MAXcam. Verified, bench capture. Effect on a live alert Unknown.
- In one bench session, unmute from the official app didn't unmute a live REDLINE alert. Inferred, app behavior. Treat `9E 00` as unreliable until tested.
- The official app sent no `9E` during a Cobra session where mutes were pressed on the detector. Verified, HCI snoop. So Cobra mute over BLE is Unknown.
- No per-alert mute or lockout flag found. Unknown.
- Lockout `80` and unlock `81`: Inferred, public notes. Not tried.
- Wait for the detector to confirm any change. The detector's buttons override the client.

## Settings

- Read all: `F5 02 84 00`. Reply `8A` with number and value pairs. Verified, bench capture.
- Allowed values: `F5 02 82 <n>`. Reply `8B <n> <values>`, then `8A <n> <current>`. Verified, bench capture.
- Write: `F5 03 83 <n> <v>`. Ignored before the login, accepted after. Verified, bench capture.
- Sensitivity write `F5 03 83 01 05` read back `8A 01 05`. Restored with `F5 03 83 01 00`. Verified twice, bench capture.

Setting numbers come from public notes. Value names come from the manuals matched to our MAXcam (Inferred unless marked).

- `01` Sensitivity. Allowed on our MAXcam: `00 01 06 05`. `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK (by elimination).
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

The REDLINE's and Cobra's setting values haven't been mapped. Don't assume they match.

## Quirks

- **Account login written to the detector.** Right after connecting, the official app writes the user's account email and a password or token to two of the REDLINE's extra characteristics. Verified, HCI snoop. Never publish captures containing them. Reset an Escort before selling it. No such writes went to the Cobra. Verified, HCI snoop.
- **Speed requests.** After the login, the MAXcam sends `F5 02 A6 01` every 5 seconds and `F5 01 A7` every 2 seconds. Our display didn't answer, and the MAXcam dropped the link about every 3 minutes. Verified, bench capture. That the two are linked is Inferred. The official app instead pushes `A9`, `AA`, and `AB` updates on its own.
- The MAXcam dropped the link after 112 seconds with no login. Verified, bench capture.
- The REDLINE accepted CCCD writes without encryption, but nothing arrived. Verified, Mac GATT dump.
- On the detector: hold MRK and MUTE at power-on to show serial and version. Hold MRK and BRT to restore defaults. Inferred, manual.
- The Cobra shows a Bluetooth icon while paired with a phone. Inferred, manual.

## Unknowns

Ranked by value to a client developer:

1. Whether `9E` mutes a live alert, and whether `9E 00` unmutes.
2. Lockout `80` and unlock `81` on a live alert.
3. The `A9` record from our own captures, with direction.
4. The frequency rule against a known source.
5. Status byte bits (`03`, `0B`, `0F`).
6. Cobra service and characteristic UUIDs, and its advertising.
7. How to answer `A6` and `A7`, and whether that stops the drops.
8. REDLINE and Cobra settings maps.
9. The REDLINE's extra characteristics and the MAXcam's second service.
10. Which Device Information string is detector firmware.
11. Whether a detector accepts more than one bonded phone.

Escort, REDLINE, MAXcam, Drive Smarter, Cobra, and RAD 700i are trademarks of their owners. Not affiliated with or endorsed by Escort, Cobra, or Cedar Electronics.
