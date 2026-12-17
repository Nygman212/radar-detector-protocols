# Escort: Redline 360c, Redline Ci 360c, Max 360c, Max 360c Mk II, Max 360 Mk II, MaxCam 360c, Max 4, Max 3

Escort's Bluetooth detectors use short binary frames that start with `F5`.

The Cobra RAD 700i and RAD 490i use the same framing and login. They have their own page: [`../cobra/PROTOCOL.md`](../cobra/PROTOCOL.md).

The Escort M2 dash cam is not a detector. It has its own page: [`M2.md`](M2.md).

Each fact is tagged **Verified** (seen working on a real detector), **Inferred** (from patterns or published notes, not yet confirmed), or **Documented by the manufacturer** (stated in the maker's own manual or support page, linked, not yet seen in our captures). A heading tagged Verified covers everything under it. Things I don't know yet are in `../OPEN-QUESTIONS.md`.

Before settings writes work, the detector and client run a two-way challenge and response login. **This repo doesn't document how the answers are computed and doesn't publish keys.** It only names the opcodes so a parser can recognize them.

Every hex example on this page was captured from a real detector. Redline Ci 360c examples come from a third-party iPhone client's diagnostic logs of our own Redline Ci 360c on 2026-12-14 and 2026-12-15, with times local (UTC-8) as written in the logs. Every other example comes from the official app's traffic. Login challenge and answer bytes are never shown, and neither is the pre-login step.

Reference code: [`../clients/escort/`](../clients/escort/client.py). Test vectors: [`../test-vectors/escort.yaml`](../test-vectors/escort.yaml).

Spelling: prose uses Redline 360c, Max 360c, Max 360c Mk II, Max 360 Mk II, MaxCam 360c, Redline Ci 360c, Max 4, and Max 3. Plain "Redline" is a different, older detector, so this page always writes Redline 360c. The Max 360c is the original Wi-Fi model. It is not the Max 360c Mk II and not the Max 360 Mk II. Strings the detector itself sends are quoted exactly, for example `REDLINE 360c`, `ESCORT MAX 360c`, `Max 360c`, `MAXcam360`, `MAX 360 MKII`, `MAX 4`, and `MAX 3`.

## Model differences at a glance

| | Redline 360c | Redline Ci 360c | Max 360c Mk II | Max 360 Mk II | MaxCam 360c | Max 4 | Max 3 | Max 360c |
|---|---|---|---|---|---|---|---|---|
| Alert frame | `A9`, 5-byte records | `A9`, 5-byte records | `A9`, 5-byte records | `A9`, 5-byte records | `82`, 4-byte records | `82`, 4-byte records | `82`, 4-byte records | `A9`, 5-byte records |
| Direction in alerts | r3 and r4, Inferred | r3 and r4, Inferred | r3 and r4, Inferred | r3 and r4, Inferred | none in `82` | none in `82`, no arrows | none in `82`, no arrows | r3 bits 5 and 6, Inferred. Arrow 2 (rear) in every radar record, all shots were from the rear. Laser: fixed arrow value, treat as no direction |
| Strength in alerts | 0 to 31 | 0 to 31 | see Long form | 0 to 31 per antenna, see Long form | steps of 6 | 0 to 31 | 0 to 31 | 0 to 31 |
| Pre-login step | yes | open | yes | **no**. No account characteristics on this model | not needed by a third-party client. The official app does it | no | **no**. No account characteristics on this model | yes |
| Mute `9E 01` | works | not tested | not tested | works | works | not tested | works | works |
| Unmute `9E 00` | **no unmute** (echoed, ignored) | not tested | not tested | **no unmute** (echoed, ignored) | not confirmed | not tested | **no unmute** (echoed, ignored) | **no unmute** (echoed, ignored) |
| Lockout `80` / unlock `81` | **Verified** (official app, 2026-12-15) | Inferred | Inferred | `80` refused with `84 01` with no GPS fix. Successful lockout not seen | Inferred | Inferred | not tested | not tested |
| Locked-out alerts | not seen | band byte bit 5 clear. Own-button unlock and its own lockouts seen | not seen | not seen | not seen | not seen | not seen | not seen |
| Detector challenge `A1` | with its first `A2` | with its first `A2` | not documented | with its first `A2` | after `A5` | with its first `A2`, then again every 7.5 s | with its first `A2` | with its first `A2`, and again after `A5 00` |
| Settings map | full map below | Redline 360c numbers, see Redline Ci 360c | full map below, same numbers as the Redline 360c | same numbers and allowed lists as the Max 360c Mk II, all written, factory defaults below | Redline 360c numbers and allowed lists read from the unit, not swept | full map below | full map below, Max 4 numbers, 18 settings | full map below, Redline 360c numbers and option bytes plus `2A`, no Meter Mode `02`, all written |
| K filter group `D1` | yes | yes | yes | yes | yes, read only | no (`F0`). K Notch is setting `2A` | no (`F0`). No K Notch setting `2A` either | no (`F0`). K Notch Filter is setting `2A` |
| Band block | 6 bytes, map below, labels from the official app | 6 bytes, X, MultaRadar, and Mesta Fusion bits seen | 6 bytes, full map below | 6 bytes, full map below, Ka Narrow 1 to 10 | 5 bytes. Mask has no POP bit and no b5 | 6 bytes, full map below | 6 bytes, full map below, adds RDR, Ka Narrow 1 to 9 | 6 bytes, full map below. Mask `27 02 7F 7F 02 00`: no POP, one MultaRadar bit, no Mesta Fusion. Ka Narrow 1 to 10 |
| Laser frequency field | `00 00`. r0 not always `00`, see Laser | r0 `01`, r1 gun ID, see Laser | not captured | `00 00`, no gun ID | `00 00` | `00 00` | `00 00`, no gun ID. A `7F 01` record is also laser, see Laser | `00 00`, no gun ID |
| Idle combined status | `99 03 A9` | `99 0B A9` | `99 03 A9` every 55 s | `99 03 A9` about every 60 s | not captured | `99 03 82` every 80 s | `99 03` alone every 5 s. An empty `99 03 82` also arrives, see Combined status | `99 03 A9` about every 25 s after alerts |
| Family byte in `95` | `00` | `00` | `00` | `00` | `00` | `00` | `00` | `00` |

The other Escort model (Max 360) hasn't been tested. The Max 3 and the Max 360c were tested with the official app on 2026-12-16. The Redline Ci 360c has been tested only through a third-party client so far, and the Redline Ci 360c section below collects what is different about it. Whether they use this protocol is an open question.

## Main flow

Connect, log in, subscribe, receive an alert, and mute it. Frames from a Redline 360c session with the official app on 2026-12-13. Login bytes are left out, and so is the withheld pre-login step.

```mermaid
sequenceDiagram
    participant P as Phone
    participant D as Redline 360c
    P->>D: Connect, pair (Just Works), discover b5e22de9
    P->>D: Notify on b5e22deb (CCCD 01 00)
    Note over P,D: Redline 360c and Max 360c Mk II: withheld pre-login step here
    P->>D: F5 0B A3 + 10 bytes, your challenge
    D-->>P: F5 0B A1 + 10 bytes, its challenge
    P->>D: F5 0B A4 + 10 bytes, your answer
    D-->>P: F5 0B A2 + 10 bytes, its answer
    P->>D: F5 02 A5 00
    D-->>P: F5 0B A1 + 10 bytes, a new challenge
    D-->>P: F5 02 A3 01, not logged in yet
    P->>D: F5 0B A4 + 10 bytes, your answer
    D-->>P: F5 02 A3 00, login accepted
    D-->>P: F5 02 A6 01, F5 01 A7
    P->>D: F5 01 94, status
    D-->>P: F5 02 99 03
    P->>D: F5 01 91, model
    D-->>P: F5 0F 95 00 REDLINE 360c 00
    loop About once a second
        P->>D: F5 03 A9 00 00, speed limit
        D-->>P: F5 01 A9, no alerts
    end
    D-->>P: F5 06 A9 75 0E 32 51 17, Ka 34.677 GHz
    P->>D: F5 02 9E 01, mute
    D-->>P: F5 02 9E 01, echo
    D-->>P: F5 02 99 07, muted
```

The order of `A1`, `A2`, and `A4` varies by model and session. Accept `A1` at any point after your `A3` and answer each one. See Login order.

## Framing (Verified)

```text
F5  len  cmd  data...
```

- `F5` starts every frame.
- `len` counts `cmd` plus data. It doesn't count `F5` or itself.
- `cmd` always has bit 7 set. Data bytes can have bit 7 set too, so don't reject them.
- No checksum and no end byte.
- Notifications can split a frame (20-byte chunks) or carry several. Buffer until you have `len + 2` bytes.
- Strings are ASCII, usually ending in `00` inside the length. The Max 4, Max 3, and Max 360c version strings have no `00`, so don't require it.
- **Non-`F5` notifications.** The Max 4 also sends notifications that don't start with `F5`, 9 to 19 bytes long, after the login and after each combined status frame. Verified. What they are is open. When your buffer is empty and a notification doesn't start with `F5`, drop it whole. The Max 3 sent none in 35 minutes. Verified, 2026-12-16.

## Finding the detector

- **Redline 360c.** Name `REDLINE 360c`. Advertises service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. No manufacturer data. Verified.
- **MaxCam 360c.** One address, two adverts: `ESCORT MAXcam 360c` with the detector service, and `MAXcam360` with the detector service plus `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Public address. Keeps advertising while its bonded phone is away. Verified.
- **Max 4.** Name `MAX 4`. Advertises the detector service. Public address. Verified.
- **Max 360c Mk II.** Name `MAX 360c MKII`. Advertises the detector service. No manufacturer data. Public address. Verified.
- **Max 360 Mk II.** Name `MAX 360 MKII`. Advertises the detector service. No manufacturer data. Verified, 2026-12-16.
- **Max 3.** Name `MAX 3`. Advertises the detector service. No manufacturer data. Public address. Verified, 2026-12-16.
- **Max 360c.** Name `ESCORT MAX 360c`. Advertises the detector service. No manufacturer data. Public address. Verified, 2026-12-16.
- **Redline Ci 360c.** Name `REDLINE Ci 360c`. Verified. Its advertised services weren't logged.
- For Escort, filter on the service UUID, not the name. Verified. If a saved device has no name, pick the session type from the services you discover, not from the name.
- No pairing-mode marker seen in any advert.

### Not a detector: Escort M2 dash cam (Verified)

- The Escort M2 advertises name `M2`, the Cobra service id `2a668fa4-2902-4468-8568-3ebe69a930a0`, and `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`.
- It is a dash cam, not a detector. After connecting, neither the Cobra service nor `b5e22de9` exists, and there is no `b5e22dea` and `b5e22deb` pair. It doesn't speak `F5`.
- A client that scans for the Cobra service id will find it. Filter it out: skip a device named `M2`, or one that advertises `c46b558b` without `b5e22de9`. After connecting, give up if `b5e22dea` and `b5e22deb` aren't there.
- How to control the camera itself is on [`M2.md`](M2.md).

## Pairing and connecting

- Every characteristic in the detector service needs an encrypted, bonded link. Device Information reads don't. Verified on the Redline 360c, Max 360c Mk II, and Max 4. **Not on the MaxCam 360c:** see below.
- "Just Works" bonding with Secure Connections works on the Redline 360c, Max 360c Mk II, MaxCam 360c, and Max 4 with no button press, in 1 to 3 seconds. The detector reports NoInputNoOutput. Verified.
- Max 4 and Max 360c Mk II: a write before pairing fails with ATT error `05` (Insufficient Authentication). Pair, then write again. Verified.
- **MaxCam 360c: delete your bond before each connect.** Reconnecting with saved keys hangs. A fresh pairing works every time. It also often fails 1 to 3 connection attempts before one succeeds. Verified. The first pairing after a reconnect can fail and then work on a retry 2 seconds later. Verified. Don't show that as a refusal.
- **MaxCam 360c works unencrypted.** On 2026-12-14 the MaxCam 360c sent an SMP Security Request (bond, Secure Connections, no MITM) 33 ms after the link came up. The phone answered 8 s later with Pairing Failed, reason `09`, and never sent a Pairing Request or Start Encryption. The official app still logged in, read every setting, the band block, markers, and K filters, and used the dash cam channel on that link for 2 minutes 19 seconds. Verified. So the MaxCam 360c doesn't require encryption for `F5` traffic. Whether a bonded link behaves any differently I don't know yet.
- **Stale bond on the Redline 360c.** If the detector no longer has your bond, the link comes up, your encryption request gets no answer, and the link drops after about 5 seconds. Verified. Delete your bond and pair again. Another central pairing with the detector may replace your bond. Inferred.
- **Always finish the login.** After a session that paired and sent a status request with no login, a Redline 360c refused the same client for over ten minutes while other centrals could still connect. Verified. That only a power cycle clears it is Inferred.
- **Pre-login step on the Redline 360c, Max 360c, and Max 360c Mk II.** The official app performs an extra step before the login on the Redline 360c, the Max 360c, and the Max 360c Mk II. Details are withheld for now while we follow up with the manufacturer. A third-party client that skips it pairs and subscribes, but gets no reply at all to `A3` or `94`. Verified. That the step is required for the login is Inferred. Back off and show a clear status instead of re-pairing in a loop.
- The official app performed the same withheld step on the MaxCam 360c on 2026-12-14, before its `A3`. Verified. A third-party client logged in to the MaxCam 360c without it earlier, so it isn't needed there. Verified.
- **Max 360c needs an encrypted, bonded link before the account characteristic write.** Until the link is paired and encrypted the write is refused with ATT error `05`. Verified, 2026-12-16.
- **Max 360c Mk II needs an encrypted, bonded link before the account characteristic write.** It uses numeric comparison pairing. Without the bond the write fails with ATT error `05`, and the detector does not answer until the link is bonded and encrypted. Verified.
- **Max 360 Mk II uses LE Legacy pairing.** Just Works, with the detector reporting NoInputNoOutput, bonding, and no Secure Connections. The Redline 360c and Max 360c Mk II use LE Secure Connections. The first write before pairing is refused with ATT error `05`, which starts pairing. Verified, firmware `2.066X4.1965`, 2026-12-16. Legacy Just Works has no protection against a sniffer present during pairing, so treat a bond on this model as convenience, not secrecy. Inferred.
- **Max 3 uses LE Legacy pairing**, like the Max 360 Mk II. Just Works, the detector reports NoInputNoOutput, bonding, no Secure Connections. The first `F5` write before pairing is refused with ATT error `05`, which starts pairing. Verified, firmware `2.038V1.024`, 2026-12-16. The same sniffer caveat applies. Inferred.
- **Max 360c: LE Legacy pairing seen when the phone didn't ask for Secure Connections.** The first account write before pairing is refused with ATT error `05`, which starts pairing. The phone asked for bonding and MITM without Secure Connections. The detector answered NoInputNoOutput, bonding, Secure Connections, no MITM. With no SC from the phone the result was LE Legacy Just Works. Verified, firmware `1.032K3.000N3.008`, 2026-12-16. The detector's own response had the SC bit, so Legacy came from the phone's request. Whether a phone that asks for SC gets it is untested, question 180.
- The Redline 360c drops an idle link after 30 to 60 seconds. Verified.
- **Redline Ci 360c link drops.** In every Ci session so far the link dropped with iOS CBError 6 (connection timed out), typically within 15 to 60 s of coming up and often sooner, parked too. See Link drops under Redline Ci 360c. This is an observation. The cause is open.

## GATT

Detector service `b5e22de9-31ee-42ab-be6a-9be0837aa344`. Characteristic UUIDs count up from the service and share the suffix `-31ee-42ab-be6a-9be0837aa344`.

- `b5e22dea`. Write. Client to detector `F5` frames. Verified.
- `b5e22deb`. Notify. Detector to client `F5` frames. On the MaxCam 360c a read returns the last frame sent. Verified.
- `b5e22dec` to `b5e22df2`. Seven more characteristics on the Redline 360c, Max 360c, and Max 360c Mk II (write, notify and read, write and read, in turn). Verified present. Purpose open. Don't write to them.
- **Max 360c: the same nine characteristics at different handles.** The UUIDs and properties match the Redline 360c and Max 360c Mk II, but from `...ded` on every handle is one lower. A client must find characteristics by UUID. Verified, 2026-12-16.

```text
dea h002a write         deb h002c notify (CCCD h002d)   dec h002f write
ded h0031 (CCCD h0032)  dee h0034   def h0036   df0 h0038 (CCCD h0039)
df1 h003b               df2 h003d
```

- Max 360c: a read of `...dee` after encryption returned ATT error `0x80`. The Max 360c Mk II returned 32 zero bytes. Don't read it. Verified.
- Max 360c: ATT MTU 517. The 45-byte `8A` dump came in one notification. Verified.
- The Max 4 has `...dea`, `...deb`, and `...dec` (write) only. The official app doesn't use `...dec`. Verified.
- The Max 360 Mk II has the same three, `...dea` (write), `...deb` (notify, one CCCD), and `...dec` (write, never written by the official app). There are no `...ded` to `...df2` characteristics, so no account step. Verified, 2026-12-16.
- The Max 3 has the same three characteristics at the same handles as the Max 360 Mk II: `...dea` (write), `...deb` (notify, one CCCD), and `...dec` (write, never written by the official app). There are no `...ded` to `...df2` characteristics, so no account step. Verified, 2026-12-16.
- MaxCam 360c: the detector service holds only `...dea` (write) and `...deb` (notify). Verified. A full discovery by the official app on 2026-12-14 also found the service `8e6ed51a-eadb-4809-8b87-a972f8f58359` with `b5e22ded` to `b5e22df6`, as on the Redline 360c, and the dash cam service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60` with `b5e22df7` (write) and `b5e22df8` (notify). Verified. An earlier third-party session found only the detector service. See Dash cam.

Device Information on the Redline 360c (Verified):

- Manufacturer Name `ESCORT, Inc.`, Model Number `RL360CV2`, Hardware Revision `1.0`.
- Firmware Revision `0x2A26` `2.1` and Software Revision `0x2A28` `8.43`. Which one is the detector firmware is open. Likely `2.1`. Inferred.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x005C`, version `0x0100`.
- Serial Number: present. Never publish yours.

Device Information on the Max 4 (Verified):

- Manufacturer Name `ESCORT, Inc.`, Model Number `MAX4`, Software Revision `1.0`.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x0061`, version `0x0100`.
- Serial Number: present.

Device Information on the Max 360c Mk II (Verified):

- Manufacturer Name `ESCORT, Inc.`, Model Number `MAX360CM2`, Software Revision `0x2A28` `6.43`.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x0059`, version `0x0100`.
- Serial Number: present.

Device Information on the Max 360 Mk II (Verified, firmware `2.066X4.1965`, 2026-12-16):

- Manufacturer Name `ESCORT Inc.` (no comma), Model Number `EM362`, Software Revision `0x2A28` `1.0`.
- PnP ID: Bluetooth SIG vendor source (`01`), vendor `0x000D`, product `0x0000`, version `0x0110`. The 360c models report a USB vendor source and `0x22E3`.
- Serial Number: present.
- `95` reply `F5 0F 95 00 4D 41 58 20 33 36 30 20 4D 4B 49 49 00` (`MAX 360 MKII`). `92` reply `F5 0E 92 40` followed by `2.066X4.1965`.
- ATT MTU 23. A frame longer than 20 bytes arrives in several notifications, so reassemble by the `F5` length byte. The 43-byte `8A` dump came as 20 + 20 + 5 bytes.
- Login: `A3`, then `A1` and `A2` together, a second `A3` answered with `A2`, then one `A4`, then `A3 00` (accepted) before `A5`. Bytes withheld.
- Start replies match the Max 360c Mk II: `81 01`, `A8 07`, `85 0A`, `8F 2F 02 7F 7F 06 02`, `9B 1B 21`, `97 1B 01`, and `AE <id> 00 00 01` for 02, 03, 05, and 06. Also `AB 00`.

Device Information on the Max 3 (Verified, firmware `2.038V1.024`, 2026-12-16):

- Manufacturer Name `ESCORT Inc.` (no comma), Model Number `MAX3`, Software Revision `0x2A28` `1.0`.
- PnP ID: Bluetooth SIG vendor source (`01`), vendor `0x000D`, product `0x0000`, version `0x0110`. The same as the Max 360 Mk II.
- Serial Number: present. Never publish yours.
- `95` reply `F5 08 95 00 4D 41 58 20 33 00` (`MAX 3`). `92` reply `F5 0D 92 40` followed by `2.038V1.024`, with no `00`.
- ATT MTU 23. Reassemble by the `F5` length byte.
- Login: `A3`, then `A1` and `A2` together, one `A4`, then `A3 00` (accepted) before `A5`. Later `A3`s were answered with `A2`. One `A1` per session with the official app, in 28 minutes. Bytes withheld.
- Start replies: `81 01`, `A8 07`, `85 0A`, `AB 00`, `8F 2F 03 7F 7B 06 02`, `9B 1B 21`, `97 03 01`, `8C 22 02 7A 39 00 00`. `D1 00` gets `F5 02 F0 D1`.

Device Information on the Max 360c (Verified, firmware `1.032K3.000N3.008`, 2026-12-16):

- Manufacturer Name `ESCORT, Inc.`, Model Number `MAX360C`, Software Revision `0x2A28` `1.8`.
- No PnP ID characteristic. The Max 360c Mk II has one.
- Serial Number: present. Never publish yours.
- `95` reply `F5 0B 95 00 4D 61 78 20 33 36 30 63 00` (`Max 360c`, mixed case). `92` reply `F5 13 92 40` followed by `1.032K3.000N3.008`, with no `00`.
- Login: `A3`, then `A1` and `A2` together, `A4`, `A5 00`, `A3 01`, a second `A1`, `A4`, and `A3 00`. The same shape as the Max 360c Mk II. Bytes withheld.
- Start replies: `81 01`, `A8 07`, `85 0A`, `AB 00`, `8F 27 02 7F 7F 02 00`, `9B 1B 21`, `97 03 01`, `8C 20 00 7A 01 00 00`. `D1 00` gets `F5 02 F0 D1`.

Device Information on the MaxCam 360c (Verified, 2026-12-14):

- Manufacturer Name `ESCORT, Inc.`, Model Number `MXC360C`, Software Revision `0x2A28` `1.15`.
- PnP ID: USB vendor source, vendor `0x22E3`, product `0x0053`, version `0x0100`.
- Serial Number: present.
- `b5e22df4` in the `8e6ed51a` service reads back a string made of the model and the serial number. Never publish yours.

## Startup sequence

What works from a third-party client on the MaxCam 360c, the Max 4, and the Cobra. Verified. The Redline 360c, Max 360c, and Max 360c Mk II also need the withheld pre-login step. The Max 360 Mk II and Max 3 have no such step, but a third-party client hasn't been tried on them.

1. MaxCam 360c: delete any old bond. Connect, pair, turn on notifications on `...deb`.
2. Send status `F5 01 94`. Reply `F5 02 99 <s>`.
3. Run the login both ways. See Login order.
4. Read model `91`, version `89`, GPS `97`, and all settings `F5 02 84 00`.
5. Poll status about once a second. Handle alerts as they arrive.

The official app, after the login, reads status, model, all settings, setting info `82` for each setting, GPS, version, capabilities `AC`, band enables `86`, and on the Redline 360c the K filter group `D1` and `D3`. The Max 4, Max 3, and Max 360c answer `D1 00` with `F5 02 F0 D1` (unsupported). It then sends speed updates about once a second. Verified.

## Login order (Verified)

Your challenge `A3`, the detector's answer `A2`, then `F5 02 A5 00`, the detector's challenge `A1`, your answer `A4`, and `F5 02 A3 00` on success. See [`../CONCEPTS.md`](../CONCEPTS.md#login-and-authentication).

- **`A5` is `F5 02 A5 00`.** Earlier versions of this page said `F5 01 A5`. Every capture shows the two-byte form: the official app sent `F5 02 A5 00` to the Redline 360c, the Max 4, and the Max 360c Mk II, seven times in all, and never `F5 01 A5`. Verified.
- The MaxCam 360c didn't send its challenge until it got `A5`. The Max 4 and Redline 360c send their challenge `A1` right after their first answer `A2`, or even before it, before any `A5`. Accept `A1` at any point after your `A3`.
- The Redline 360c, Max 360c, and Max 360c Mk II sent `F5 02 A3 01` after `A5`, then a new `A1`. After the app answered it, `F5 02 A3 00` followed. Verified. That `01` means "not logged in yet" is Inferred.
- **Max 4 re-challenges.** For the whole session the Max 4 sends a new `A1` about every 7.5 seconds. Answer each with `A4`. Login state replies follow, and the link stays up. Verified with a third-party client. Whether the official app sees the same is open. Don't log every round.
- **Max 3 login.** `A3`, then `A1` and `A2` together 30 ms apart, one `A4`, and `A3 00` before any `A5`. The Max 3 sent one `A1` in 28 minutes with the official app, so unlike the Max 4 it didn't re-challenge. Verified, 2026-12-16.

## Message reference

Offsets count from the `F5`. Every frame is `F5`, `len`, `cmd`, then data, with no checksum. See [Framing](../CONCEPTS.md#framing). Full list with risk classes in `opcodes.yaml`.

| Cmd | Name | Direction | Captured example |
|---|---|---|---|
| `94` | Status request | phone to detector | `F5 01 94` |
| `91` | Model request | phone to detector | `F5 01 91` |
| `89` | Version request | phone to detector | `F5 01 89` |
| `97` | GPS request | phone to detector | `F5 01 97` |
| `A6` | Connection delay request | phone to detector | No captured example yet |
| `AC` | Display capabilities request | phone to detector | `F5 01 AC` |
| `A3` | Login challenge | phone to detector | withheld |
| `A5` | Login state | phone to detector | `F5 02 A5 00` |
| `A4` | Login answer | phone to detector | withheld |
| `84` | Read all settings | phone to detector | `F5 02 84 00` |
| `82` | Setting info request | phone to detector | `F5 02 82 01` |
| `83` | Change setting | phone to detector | `F5 03 83 16 02` |
| `86` | Read band block | phone to detector | `F5 01 86` |
| `85` | Write band block | phone to detector | `F5 07 85 00 02 3A 79 00 00` |
| `93` | Write marker bits | phone to detector | `F5 03 93 1B 21` |
| `D0` | Write one K filter | phone to detector | `F5 03 D0 02 00` |
| `D1` | Read all K filters | phone to detector | `F5 02 D1 00` |
| `D3` | Read one K filter's range | phone to detector | `F5 02 D3 02` |
| `9E` | Mute and unmute | phone to detector | `F5 02 9E 01` |
| `80`, `81` | Lock out, unlock | phone to detector | `F5 01 80` |
| `A9`, `AA`, `AB` | Speed data | phone to detector | `F5 03 A9 00 00` |
| `A2` | Login answer | detector to phone | withheld |
| `A1` | Login challenge | detector to phone | withheld |
| `A3` | Login state | detector to phone | `F5 02 A3 00` |
| `A6`, `A7` | After the login | detector to phone | `F5 02 A6 01` |
| `99` | Status | detector to phone | `F5 02 99 03` |
| `95` | Model | detector to phone | `F5 0F 95 00 52 45 44 4C 49 4E 45 20 33 36 30 63 00` |
| `92` | Version | detector to phone | `F5 0E 92 40 34 2E 30 36 38 57 33 2E 32 31 33 39` |
| `81` | GPS fitted | detector to phone | `F5 02 81 01` |
| `A4` | Connection delay | detector to phone | No captured example yet |
| `A8` | Display capabilities | detector to phone | `F5 02 A8 07` |
| `8A` | Settings | detector to phone | `F5 03 8A 16 02` |
| `8B` | Setting info | detector to phone | `F5 06 8B 01 00 01 05 06` |
| `8C` | Band block | detector to phone | `F5 07 8C 20 02 3A 79 00 00` |
| `8F` | Supported band mask | detector to phone | `F5 07 8F 2F 02 7F 7F 06 02` |
| `97` | Marker bits | detector to phone | `F5 03 97 1B 01` |
| `9B` | Supported marker mask | detector to phone | `F5 03 9B 1B 21` |
| `AC` | K filter values | detector to phone | `F5 09 AC 02 01 03 01 05 01 06 00` |
| `AE` | K filter range | detector to phone | `F5 05 AE 02 00 00 01` |
| `82` | Alert list, short form | detector to phone | `F5 05 82 74 0E 32 1E` |
| `A9` | Alert list, long form | detector to phone | `F5 06 A9 75 0E 32 51 17` |
| `9E` | Mute echo | detector to phone | `F5 02 9E 01` |
| `80` | Button pressed | detector to phone | `F5 02 80 01` |
| `84` | Lockout refused | detector to phone | `F5 02 84 01` |
| `F0` | Unsupported command | detector to phone | `F5 02 F0 D1` |
| `F3`, `F4` | Unknown setting | detector to phone | No captured example yet |

Login bytes are withheld on purpose, not missing. The repo doesn't publish them. Every other example on this page comes from the official app's traffic with a Redline 360c, Max 4, or Max 360c Mk II on 2026-12-13 or 2026-12-14. Max 360 Mk II and Max 3 examples come from the official app on 2026-12-16. The first MaxCam 360c capture is from 2026-12-14 (the official app connecting and reading, no setting writes). MaxCam 360c samples marked with that date come from it. Older MaxCam 360c samples are listed as text only.

### Phone to detector

#### `94` Status request (Verified)

Phone to detector. Reply: `99`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `94` |

```text
F5 01 94      status request. Redline 360c, official app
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
F5 01 91      model request. Redline 360c, official app
```

#### `89` Version request (Verified)

Phone to detector. Reply: `92`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `89` |

```text
F5 01 89      version request. Redline 360c, official app
```

#### `97` GPS request (Verified)

Phone to detector. Reply: `81`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `97` |

```text
F5 01 97      GPS request. Redline 360c, official app
```

#### `A6` Connection delay request (Verified)

Phone to detector. Reply: `F5 03 A4 05 00`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `A6` |

No captured example yet. The official app didn't send it in any capture on disk.

- Not to be confused with the detector's own `F5 02 A6 01` after the login.

#### `AC` Display capabilities request (Verified)

Phone to detector. Reply: `A8`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `AC` |

```text
F5 01 AC      capabilities request. Redline 360c, official app
```

#### `A3` Login challenge (Verified)

Phone to detector. Starts the login. Reply: `A2`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A3` |
| 3 | 10 | challenge | your challenge. Not documented |

Example withheld.

#### `A5` Login state (Verified)

Phone to detector, after the detector's `A2`. The MaxCam 360c sends its challenge `A1` only after this.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A5` |
| 3 | 1 | value | `00`, the only value seen |

```text
F5 02 A5 00
         00   Redline 360c, Max 4, and Max 360c Mk II, official app
```

- Not `F5 01 A5`. See Login order.

#### `A4` Login answer (Verified)

Phone to detector, answering the detector's `A1`. Reply: `A3`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A4` |
| 3 | 10 | answer | your answer. Not documented |

Example withheld.

#### `84` Read all settings (Verified)

Phone to detector. Reply: `8A` with every setting.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `84` |
| 3 | 1 | value | `00` |

```text
F5 02 84 00
         00   Redline 360c, official app
```

#### `82` Setting info request (Verified)

Phone to detector. Reply: `8B` with the allowed values.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `82` |
| 3 | 1 | setting | setting number. See Settings |

```text
F5 02 82 01
         01   sensitivity. Redline 360c, official app
```

- On the Max 4, `82 <n>` returns `8B` only.

#### `83` Change setting (Verified)

Phone to detector. Reply: `F5 03 8A <n> <v>` within about 0.2 s. Ignored until the login finishes.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `83` |
| 3 | 1 | setting | setting number |
| 4 | 1 | value | new value. Read `8B` first |

```text
F5 03 83 16 02
         16      display color
            02   Green. Redline 360c, official app. Reply F5 03 8A 16 02
F5 03 83 09 02
         09      laser shifter mode
            02   Shift. Redline Ci 360c. Reply F5 03 8A 09 02 167 ms later, sent once
```

#### `86` Read band block (Verified)

Phone to detector. Reply: `8C`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `86` |

```text
F5 01 86      read band block. Redline 360c, official app
```

#### `85` Write band block (Verified)

Phone to detector. Reply: `8C` with the same bytes. Write back every byte you read.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `07` for six bytes |
| 2 | 1 | cmd | `85` |
| 3 | 6 | block | b0 to b5. See Band block |

```text
F5 07 85 00 02 3A 79 00 00
         00                  b0: X, K, Ka SuperWide, POP, and laser all off
            02 3A 79 00 00   b1 to b5 unchanged. Redline 360c, official app, X toggled from the default 20
```

#### `93` Write marker bits (Verified, Redline 360c, Max 4, Max 360c, and Max 360c Mk II)

Phone to detector. Reply: `F5 03 97 <m1> <m2>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `93` |
| 3 | 1 | m1 | marker bits. See Settings |
| 4 | 1 | m2 | marker bits |

```text
F5 03 93 1B 21
         1B      red light camera, speed camera, speed trap, other
            21   red light and speed camera, air patrol on. Redline 360c, official app
```

#### `D0` Write one K filter (Verified, Redline 360c and Max 360c Mk II)

Phone to detector. Reply: `F5 03 AC <id> <v>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `D0` |
| 3 | 1 | id | `02` K Filter, `03` K Notch, `05` K Notch 2, `06` Ka Notch (name Verified on the Max 360c Mk II) |
| 4 | 1 | value | `00` off, `01` on |

```text
F5 03 D0 02 00
         02      K filter
            00   off. Redline 360c, official app
```

#### `D1` Read all K filters (Verified, Redline 360c and Max 360c Mk II)

Phone to detector. Reply: `AC` with id and value pairs. The Max 4 answers `F5 02 F0 D1`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `D1` |
| 3 | 1 | value | `00` |

```text
F5 02 D1 00      Redline 360c, official app
```

The Max 4, Max 3, and Max 360c answer `D1 00` with `F5 02 F0 D1`. See `F0`.

#### `D3` Read one K filter's range (Verified, Redline 360c and Max 360c Mk II)

Phone to detector. Reply: `F5 05 AE <id> 00 00 01`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `D3` |
| 3 | 1 | id | K filter id, as in `D0` |

```text
F5 02 D3 02
         02   K filter. Redline 360c, official app
```

#### `9E` Mute and unmute (Verified)

Phone to detector. The detector echoes the frame. See Mute.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `9E` |
| 3 | 1 | value | `01` mute, `00` unmute |

```text
F5 02 9E 01
         01   mute. Redline 360c, official app, during Ka. Echo 160 ms later, status 07
```

- The Redline 360c echoes `9E 00` but doesn't unmute. The Max 360 Mk II and Max 3 do the same, see Mute.

#### `80` Lock out, `81` Unlock (Verified, Redline 360c)

Phone to detector. The official Android app sent them on a Redline 360c on 2026-12-15, four times (two lock outs, two unlocks). They also work on the Cobra RAD 700i, see the Cobra page. On the Max 360 Mk II the detector refused `80` with no GPS fix, see below. Not tried on the other Escort models.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` |
| 2 | 1 | cmd | `80` lock out, `81` unlock |

```text
F5 01 80
      80   lock out the alert on screen. Redline 360c, official app
F5 01 81
      81   unlock it. Redline 360c, official app
```

- **No reply frame.** The detector sent no `80` or `81` answer in any of the four. The result shows up in the alert records, see below. Verified.
- **The alert record flips in the same second.** The band byte (r2) loses bit 5 when the signal is locked out and gets it back when it's unlocked. Verified, 4 of 4.

```text
F5 06 A9 0A 3D 29 59 1E    before, band byte 29: not locked out
F5 01 80                   lock out, phone to detector
F5 06 A9 0A 3D 09 19 1E    same second, band byte 09: locked out
```

- **A lockout lasts.** After it, the signal faded to strength 0 and the alert cleared. When the same signal came back 24 s later, it arrived already locked out (`09`). The unlock sent 2 s later flipped it back to `29` in the next record. Verified, 1 of 1.
- **It applies to one alert.** With two K signals showing, a lock out changed only one of them (`323D 29` became `323D 09`) and left the other (`623C 29`) alone. The locked one was the first record of the list. Verified, 1 of 1. **So send `80` only when your target is the first record with bit 5 set in the latest `A9`.** Which record `81` acts on with several locked out isn't known. Inferred.
- **Read bit 5 before you offer a button.** A record with bit 5 clear is already locked out in the detector. Offer unlock (`81`) for it, never lock (`80`), even if your client has no lockout of its own for that signal. Inferred, from the Verified bit 5 meaning. A third-party client offered Add Lockout on a K the Ci had locked out itself.
- **Match the target with a tolerance.** The live frequency moves by a few MHz within one alert, see Frequency under Alert records.
- **No `80 01` button event came with these.** `80` from the detector to the phone is a different frame, see Button pressed.
- **Max 360 Mk II with no GPS fix: `80` refused.** The official app sent `F5 01 80` on a live rear K. The detector answered `F5 02 84 01` about 130 ms later, and every later record kept band byte `29` (bit 5 set, not locked out). Verified, 2026-12-16, 1 of 1. That `84 01` means refused for lack of a GPS fix is Inferred. What a successful `84` looks like is open. The app showed a thank-you message anyway, so a client should trust `84` and the band byte, not its own button.

```text
F5 01 80
      80   lock out. Max 360 Mk II, official app, no GPS fix
F5 02 84 01
      84 01   refused, about 130 ms later
```

- **Not covered:** a lockout or unlock made with the detector's own button. That round happened too, but the log ends before it. Open question 148. On the Redline Ci 360c an unlock with its own button sent `80 01` for each press and no phone frame. See Locked-out signals under Redline Ci 360c.

#### `A9`, `AA`, `AB` Speed data (Verified as sent)

Phone to detector. The official app sends `A9` about once a second and `AB` every 4 to 5 seconds. The detector answers each `A9` with an empty `F5 01 A9`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` for `A9` and `AA`, `02` for `AB` |
| 2 | 1 | cmd | `A9` speed limit, `AA` actual speed, `AB` over-speed data |
| 3 | 1 or 2 | value | `A9`: speed limit in mph, then `00`. `00 00` means no limit. Redline Ci 360c Verified. Other models: only `00` bytes seen |

```text
F5 03 A9 00 00      speed limit. Redline 360c, Max 4, and Max 360c Mk II, official app
F5 02 AB 00         over-speed data
F5 03 A9 23 00
         23         35 mph
            00      only 00 seen. Redline Ci 360c, third-party client
```

- `AA`: no captured example yet on an Escort model. The Cobra page has one.
- On the Max 4, sending `A9` and `AB` about once a second stops its `A6 01` and `A7` requests. Verified.
- **Redline Ci 360c: the limit is in mph.** The client sent `A9 1E 00` (30), `A9 23 00` (35), `A9 2D 00` (45), and `A9 3C 00` (60), and `A9 00 00` when it had no limit. On a 35 mph road the Ci showed 35 while it got `A9 23 00`, with its Units setting `0E` at `00` Imperial. Verified. That `00 00` means no limit is Inferred. What the Ci does with Metric is open. It answered every `A9` with an empty `F5 01 A9`.

#### Sent by the official app, meaning open (Verified as sent)

Don't send these from your own client.

| Frame | When | Example |
|---|---|---|
| `AE` | 3 to 7 seconds after an alert ends, and after a lockout tap. Not a mute. With several detectors connected it goes to some of them at once, not always all | `F5 01 AE` |
| `AD` | near the end of an alert, to every connected detector. Seen with `38 48`, `18 46`, `00 4B` | On the Max 3 the official app sends `F5 06 AD 02 ...` during alerts and the detector sends no reply. A client doesn't need it. Verified, 2026-12-16 |
| `AF` | after the login | `F5 01 AF` |
| `95`, `92`, `99`, `8C` | after the login, as requests | `F5 01 95` |

#### From public notes, not tried (Inferred)

`9A` display message, `9B` play tone, `A0` model number, `A8` serial number, `C0` comm init. No captured example yet. Don't confuse the `9B` and `A8` requests with the detector's own `9B` and `A8` replies below.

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

Detector to phone. Answer it with `A4`. When it arrives depends on the model, see Login order.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `0B` |
| 2 | 1 | cmd | `A1` |
| 3 | 10 | challenge | not documented |

Example withheld.

#### `A3` Login state (Verified)

Detector to phone, after `A5` or `A4`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A3` |
| 3 | 1 | result | `00` accepted. `01` seen before the last `A4`, "not logged in yet" Inferred |

```text
F5 02 A3 01
         01   Redline 360c, official app, after A5. A new A1 came in the same notification
F5 02 A3 00
         00   accepted, 150 ms later
```

#### `A6` and `A7` After the login (Verified)

Detector to phone, right after `A3 00`, then every 5 and 2 seconds on the MaxCam 360c and Max 4. Asking for speed limit and over-speed data is Inferred.

The Redline Ci 360c sends `A6 01` inside the login-accepted notification, not again during the session, and never `02` or `03`. Verified. A client that answered with `A9` alone, once a second, was never asked again. That `01` asks for the speed limit only is Inferred.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` for `A6`, `01` for `A7` |
| 2 | 1 | cmd | `A6` or `A7` |
| 3 | 1 | value | `A6` only. `01` on Escort models. The Cobra sends `03` |

```text
F5 02 A6 01
         01   Redline 360c, Max 4, and Max 360c Mk II, official app
F5 01 A7      same models
F5 02 A3 00 F5 06 A9 19 3C 09 00 00 F5 02 A6 01
                                    F5 02 A6 01   Redline Ci 360c, in one notification with A3 00 and an alert
```

- On the Max 4 they stop once the client sends `A9` and `AB` about once a second. Verified.
- On the MaxCam 360c a client that doesn't answer gets dropped about every 3 minutes. See Quirks.

#### `99` Status (Verified)

Detector to phone, after `94` and on its own about every 5 seconds in app sessions. A longer `99` carries an alert list too, see Combined status frame.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02`. Longer for a combined status frame |
| 2 | 1 | cmd | `99` |
| 3 | 1 | status | bit 2 (`04`) mute. Bit 3 (`08`) meaning open. See Status byte |
| 4 | rest | alert list | combined status frame only: `82` or `A9`, then records |

```text
F5 02 99 07
         07   bits 0, 1, and 2: muted. Redline 360c, official app, 40 ms after the mute echo
```

#### `95` Model (Verified)

Detector to phone, after `91`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | name length + 3 |
| 2 | 1 | cmd | `95` |
| 3 | 1 | family | `00` on every Escort model. The Cobra RAD 700i sends `03` |
| 4 | n | name | ASCII, ends `00` |

```text
F5 0F 95 00 52 45 44 4C 49 4E 45 20 33 36 30 63 00
         00                                           family
            52 45 44 4C 49 4E 45 20 33 36 30 63 00    "REDLINE 360c". Redline 360c, official app
```

Other models: `F5 08 95 00 "MAX 4" 00`, `F5 08 95 00 "MAX 3" 00`, `F5 10 95 00 "MAX 360c MKII" 00`, `F5 0B 95 00 "Max 360c" 00`. The MaxCam 360c sends `F5 15 95 00 "ESCORT MAXcam 360c" 00`.

- The family byte doesn't tell Escort from Cobra. Identify by name or service. Verified.

#### `92` Version (Verified)

Detector to phone, after `89`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | string length + 2 |
| 2 | 1 | cmd | `92` |
| 3 | 1 | prefix | `40` |
| 4 | n | version | ASCII. No `00` on the Redline 360c, Max 4, Max 3, Max 360c, or Max 360c Mk II |

```text
F5 0E 92 40 34 2E 30 36 38 57 33 2E 32 31 33 39
         40                                        prefix
            34 2E 30 36 38 57 33 2E 32 31 33 39    "4.068W3.2139". Redline 360c, official app
```

Other models: Max 4 `"10.050\3.006"`, Max 3 `"2.038V1.024"`, Max 360c Mk II `"1.066X4.1965"`, Max 360c `"1.032K3.000N3.008"`. The MaxCam 360c sends `F5 18 92 40 "ESCORT MAXcam 360cR23" 00`. On the Max 3 the part before the letter, `2.038`, is the firmware the official app shows as `V 2.038`. Verified. Expect the same on the other models. Inferred.

#### `81` GPS fitted (Verified)

Detector to phone, after `97`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `81` |
| 3 | 1 | gps | `01` GPS present |

```text
F5 02 81 01
         01   GPS present. Redline 360c, official app. Max 4 and Max 360c Mk II the same
```

#### `A4` Connection delay (Verified)

Detector to phone, after your `A6`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `A4` |
| 3 | 2 | value | `05 00` seen. Meaning open |

No captured example yet.

#### `A8` Display capabilities (Verified)

Detector to phone, after `AC`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `A8` |
| 3 | 1 | value | `07` on every Escort model. Bits Inferred |

```text
F5 02 A8 07
         07   Redline 360c, official app
```

#### `8A` Settings (Verified)

Detector to phone, after `84 00`, after each `83` write, and after any menu change on the detector.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `2B` for the Redline 360c's full dump, `03` for one setting |
| 2 | 1 | cmd | `8A` |
| 3 | 2 per setting | pairs | setting number, value. See Settings |

```text
F5 03 8A 16 02
         16      display color
            02   Green. Redline 360c, official app, 210 ms after F5 03 83 16 02
```

The Redline 360c's full dump, 21 pairs in one frame:

```text
F5 2B 8A 01 00 02 04 04 00 06 07 1B 01 07 03 08 03 09 03 0A 00 0D 00 0E 00 0F 01 10 01 13 00 14 00 15 00 16 01 17 01 1A 01 1C 00 23 01
```

- The Max 4 sends 20 pairs, `F5 29 8A ...`. The Max 360c Mk II sends 21, like the Redline 360c. The Max 3 sends 18, `F5 25 8A ...`, with no `1B`, `1C`, `23`, or `2A`. The Max 360c sends 22, `F5 2D 8A ...`: the Redline 360c's 21 plus `2A`.
- Pairs aren't in numeric order. `1B` comes after `06`.
- A single `F5 03 8A 01 00` also arrives with the login accepted frame.
- **Redline Ci 360c keypad pushes.** Each step of a setting on the Ci's own keypad sent a one-pair `8A` about 1 s apart, right after a button frame `80 01`. Verified. On 2026-12-15 four sensitivity steps came with only one `80 01`, 3.1 s before the first push, and none with the steps. So a client can't count on an `80 01` per step. Verified. A client must merge a one-pair `8A` into what it has, not treat it as a full dump.

```text
F5 02 80 01        keypad press
F5 03 8A 01 01     sensitivity 01, +2.85 s after the press
F5 03 8A 01 06     sensitivity 06, +3.60 s
F5 03 8A 01 05     sensitivity 05, +4.56 s. Redline Ci 360c
```

- **Max 360c: a one-pair `8A` can arrive with no phone write.** Three sensitivity changes the phone did not write came as `F5 03 8A 01 01`, `01 06`, and `01 05`, one frame each. Writes from the official app are echoed twice. Merge a one-pair `8A` into the settings you hold. Verified, 2026-12-16.
- In an earlier keypad visit the Ci instead pushed a full `8A`, then `8C` and `97`, when its menu closed, twice. Verified. Which pattern follows which keypad action is open.

#### `8B` Setting info (Verified)

Detector to phone, after `82 <n>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | count + 2 |
| 2 | 1 | cmd | `8B` |
| 3 | 1 | setting | setting number |
| 4 | rest | allowed | allowed values in menu order. For speed settings: min, max, step |

```text
F5 06 8B 01 00 01 05 06
         01               sensitivity
            00 01 05 06   Auto, AutoNoX, Highway, AutoLoK. Redline 360c, official app
F5 05 8B 13 14 A0 05
         13               cruise alert
            14 A0 05      20 to 160 mph, step 5
```

- The list comes in menu order, not numeric order: meter mode is `00 04 05 02 06 07 08 03`.

#### `8C` Band block (Verified)

Detector to phone, after `86` and after `85`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `07` for six bytes. The MaxCam 360c sent five |
| 2 | 1 | cmd | `8C` |
| 3 | 6 | block | b0 to b5. See Band block |

```text
F5 07 8C 20 02 3A 79 00 00
         20                  b0: laser on, X, K, Ka SuperWide, and POP off
            02               b1: TSR on
               3A 79         b2, b3: Ka and K segments
                     00 00   b4, b5: MultaRadar and Mesta Fusion off. Redline 360c default
```

#### `8F` Supported band mask (Verified as sent, meaning Verified on the Max 3)

Detector to phone, after the app's `F5 01 8C` request.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `07` |
| 2 | 1 | cmd | `8F` |
| 3 | 6 | mask | the band block bits this model supports. Inferred |

```text
F5 07 8F 2F 02 7F 7F 06 02      Redline 360c, Max 4, and Max 360c Mk II, the same bytes
F5 07 8F 0F 02 7F 7F 06 02      Redline Ci 360c. b0 bit 5 (laser) is not in its mask
F5 07 8F 2F 03 7F 7B 06 02      Max 3. b1 bit 0 (RDR) added, b3 bit 2 (Ka Narrow 10) missing
F5 07 8F 27 02 7F 7F 02 00      Max 360c. No POP bit in b0, one bit in b4, no b5
```

On the Max 3 both differences match the official app's Band Settings page, which has an RDR switch and stops at Ka-Band Narrow 9. That supports reading `8F` as the supported band mask. Verified on the Max 3. The Max 360c matches too: its mask has no POP, one MultaRadar bit, and no Mesta Fusion, and its Band Settings page has no POP, MultaRadar CT, or Mesta Fusion row. Verified. Inferred for the other models.

#### `97` Marker bits (Verified)

Detector to phone, after `93`, after `97`, and after setting changes.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `97` |
| 3 | 1 | m1 | marker bits. See Settings |
| 4 | 1 | m2 | marker bits |

```text
F5 03 97 1B 01
         1B      red light camera, speed camera, speed trap, other
            01   red light and speed camera. Redline 360c default
```

#### `9B` Supported marker mask (Verified as sent, meaning Inferred)

Detector to phone, at connect on the Redline 360c, Max 4, and Max 360c Mk II.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `03` |
| 2 | 1 | cmd | `9B` |
| 3 | 2 | mask | m1, m2 bits this model supports. Inferred |

```text
F5 03 9B 1B 21      matches every marker bit used. Redline 360c, official app
```

#### `AC` K filter values (Verified, Redline 360c and Max 360c Mk II)

Detector to phone, after `D1 00` (all) or `D0` (the one written).

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | pairs × 2 + 1 |
| 2 | 1 | cmd | `AC` |
| 3 | 2 per filter | pairs | id, value. See `D0` |

```text
F5 09 AC 02 01 03 01 05 01 06 00
         02 01                      K filter on
               03 01                K notch on
                     05 01          K notch 2 on
                           06 00    Ka Notch off (name Verified on the Max 360c Mk II). Redline 360c, official app
```

#### `AE` K filter range (Verified, Redline 360c and Max 360c Mk II)

Detector to phone, after `D3 <id>`.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `05` |
| 2 | 1 | cmd | `AE` |
| 3 | 1 | id | K filter id |
| 4 | 3 | range | `00 00 01`, meaning 0 or 1 |

```text
F5 05 AE 02 00 00 01
         02             K filter
            00 00 01    off or on. Redline 360c, official app
```

#### `82` Alert list, short form (Verified, MaxCam 360c, Max 4, and Max 3)

Detector to phone, about once a second while alerting, and `F5 01 82` when clear. Four bytes per alert. The Cobra models use this form too.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` all clear, `05` one record. Several per frame is Inferred |
| 2 | 1 | cmd | `82` |
| 3 | 1 | r0 | frequency low 7 bits. Laser: `00` |
| 4 | 1 | r1 | frequency middle 7 bits. Laser: `00` |
| 5 | 1 | r2 | band byte. See Band byte |
| 6 | 1 | r3 | strength. Max 4 and Max 3: 0 to 31. MaxCam 360c: steps of 6 |

```text
F5 05 82 74 0E 32 1E
         74 0E          frequency: ((0x32 & 3) << 14) | (0x0E << 7) | 0x74 = 34676 MHz
               32       band: (0x32 & 0x1F) >> 2 = 4, Ka
                  1E    strength 30. Max 4, official app
```

More detail and samples under Alert records.

#### `A9` Alert list, long form (Verified, Redline 360c, Max 360c, Max 360c Mk II, and Max 360 Mk II)

Detector to phone, about once a second while alerting, `F5 01 A9` when clear, and `F5 01 A9` in reply to each speed limit `A9`. Five bytes per alert.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `01` none, `06` one, `0B` two, `10` three |
| 2 | 1 | cmd | `A9` |
| 3 | 1 | r0 | frequency low 7 bits. Redline 360c laser: a type field |
| 4 | 1 | r1 | frequency middle 7 bits. Laser: `00` |
| 5 | 1 | r2 | band byte. See Band byte |
| 6 | 1 | r3 | bits 5 and 6 arrow, bits 0 to 4 front strength. Inferred |
| 7 | 1 | r4 | rear strength. Inferred |

```text
F5 06 A9 75 0E 32 51 17
         75 0E             frequency: ((0x32 & 3) << 14) | (0x0E << 7) | 0x75 = 34677 MHz
               32          band: Ka
                  51       arrow (0x51 >> 5) & 3 = 2, front strength 0x51 & 0x1F = 17
                     17    rear strength 23. Redline 360c, official app
```

Laser and Ka in one frame:

```text
F5 0B A9 02 00 38 5F 20 72 14 32 28 00
         02 00 38 5F 20                   laser, r0 = 02
                        72 14 32 28 00    Ka 35442 MHz. Redline 360c, official app
```

More detail and samples under Alert records.

#### `9E` Mute echo (Verified)

Detector to phone, after your `9E`. Same bytes as the request.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `9E` |
| 3 | 1 | value | `01` mute, `00` unmute, as sent |

```text
F5 02 9E 01
         01   mute echoed. Redline 360c, 160 ms after the request, in one notification with an A9
```

- Redline 360c in about 0.2 s, MaxCam 360c in 0.3 to 0.7 s.

#### `80` Button pressed (Verified, Redline 360c and Redline Ci 360c)

Detector to phone, on each press of the Redline 360c's or Redline Ci 360c's mute button.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `80` |
| 3 | 1 | value | `01`, the only value seen |

```text
F5 02 80 01
         01   mute button. Redline 360c, official app, during laser
F5 02 80 01
         01   mute button. Redline Ci 360c, 2026-12-15, during laser. F5 02 99 0F came 3 ms later
```

- Take the mute state from the next `99`, not from counting `80 01`. See Mute.
- **Redline Ci 360c.** Six presses on 2026-12-15 each sent one `F5 02 80 01` (one during laser). Verified. The frame is the same for every press. What the press did shows only in `99` and the alert records: two muted a live alert, two in a row unlocked one locked-out K, and two with no alert showing changed nothing. Verified. See Mute and Locked-out signals.

#### `F0` Unsupported command (Verified, Max 4, Max 3, and Max 360c)

Detector to phone, when it doesn't support a request.

| Offset | Size | Field | Values/meaning |
|---|---|---|---|
| 0 | 1 | start | `F5` |
| 1 | 1 | len | `02` |
| 2 | 1 | cmd | `F0` |
| 3 | 1 | request | the command byte it refused |

```text
F5 02 F0 D1
         D1   Max 4 has no K filter group. Official app. The Max 3 and Max 360c answer the same
```

#### `F3`, `F4` Unknown setting (Inferred)

Unknown or unsupported setting. No captured example yet.

#### Other replies, meaning open (Verified as sent)

| Frame | Model | When |
|---|---|---|
| `F5 02 85 0A` | Redline 360c, Max 4, Max 3, Max 360c, Max 360c Mk II | after the login, among the replies to the app's requests |
| `F5 02 AB 00` | Redline 360c, Max 4, Max 3, Max 360c, Max 360c Mk II | same |

Which request each answers is open question 9. Not to be confused with your own `85` band block write or `AB` over-speed data.

## Status byte

`F5 02 99 <s>`. Arrives about every 5 seconds in app sessions, or when polled.

- Bit 2 (`0x04`) is mute. Redline 360c: `03` normal, `07` muted, back to `03` on unmute. Verified.
- Bit 3 (`0x08`) is set in some sessions (`0B` and `0F` instead of `03` and `07`). Meaning open.
- On a MaxCam 360c the mute bit stayed set from one alert into the next, so treat it as detector state, not per alert. Verified.
- The Max 4 stayed at `03` through Ka, K, and laser alerts with auto mute set to Med. Verified.
- The Max 3 went to `07` after an app mute or a button mute and back to `03` about 9 seconds after all clear. Verified, 2026-12-16. See Mute.
- On the Redline 360c, status follows the physical mute button. See Mute. Verified.
- Redline Ci 360c: `0B` normal, `0F` after its mute button muted a live alert, back to `0B` later. Verified. See Mute.

### Combined status frame (Verified)

Alerting or not, the detector sends status followed by its full alert list in one `99` frame. About every 80 seconds on the Max 4, every 55 seconds on the Max 360c Mk II. Parse the byte after `99` as status, then the rest as an alert list frame without its `F5` and `len`.

```text
F5 07 99 03 82 74 0E 32 1E      Max 4, status 03, one Ka record
F5 03 99 03 82                  Max 4, status 03, no alerts
F5 03 99 03 A9                  Redline 360c or Max 360c Mk II, status 03, no alerts
F5 08 99 0B A9 19 3C 09 00 00   Redline Ci 360c, status 0B, one locked-out K
F5 08 99 0B A9 01 08 38 3F 00   Redline Ci 360c, status 0B, laser
```

On the Redline Ci 360c the laser one came in the same notification as a plain `F5 02 99 0B`, in place of that second's `A9` reply. Verified.

On the Max 4 each combined frame is followed within a few ms by a 9-byte non-`F5` notification. Drop it.

The Max 3 sent no combined frame in its first 43 minutes. It sent only `F5 01 82` about every second and `F5 02 99 03` every 5 seconds, plus a combined frame when its status changed, such as `F5 07 99 07 82 74 0E 32 1F` right after an app mute. Verified, 2026-12-16.

It also sends an empty `F5 03 99 03 82` now and then, alongside the 5 s `99 03`. It means status `03` (mute off) and no alerts. Handle it like any status frame. Verified, 2026-12-16.

The Max 360c sent an empty `F5 03 99 03 A9` about every 25 s after alerts, with no records. Verified, 2026-12-16.

## Alert records

Accept both forms. Which form a model uses is fixed per model.

### Short form `82`, four bytes per alert (MaxCam 360c, Max 4, Max 3) (Verified)

The Cobra RAD 700i and RAD 490i use this form too. Their samples and laser pulse rate are on the Cobra page.

- r0, r1: frequency for radar. The MaxCam 360c and Max 4 send `00 00` for laser. The Max 3 sends `00 00` for laser, and sometimes `7F 01`, see Laser.
- r2: band. See Band byte.
- r3: strength.
  - MaxCam 360c: only `06`, `0C`, `12`, `18`, `1E` seen, steps of 6. A five-step meter scaled to 0 to 31 is Inferred.
  - Max 4: any value from `00` to `1F`, rising and falling smoothly. A 0 to 31 scale, like the Redline 360c's r4, is Inferred.
  - Max 3: `00` to `1F`. It falls 6 per frame as an alert ends (`1F 19 13 0D 07 01`), then radar records repeat at `00` for 2 to 5 frames before `F5 01 82`. Laser ended at `04` with no `00` records. Verified, 2026-12-16.
- No direction byte.
- `F5 01 82` is the all clear. The Max 4 keeps sending its record at strength `00` for about 4 seconds after a signal fades, then sends the all clear. Verified.
- Only one record per frame seen so far. Several per frame is Inferred from the length. Where the Redline 360c sent a second Ka image record, the Max 4 sent one record. Verified.

```text
F5 05 82  5A 0E  32  06      MaxCam 360c, Ka, strength 6
F5 05 82  00 00  38  xx      MaxCam 360c, laser
F5 05 82  74 0E  32  1E      Max 4, Ka 34.676 GHz, strength 30
F5 05 82  57 3C  29  1F      Max 4, K 24.151 GHz, strength 31
F5 05 82  00 00  38  1F      Max 4, laser, strength 31
F5 05 82  58 3C  29  0E      Max 3, K 24.152 GHz, strength 14
F5 09 82  0A 0F  32  12  73 0E  32  0E      Max 3, two Ka records in one frame, 34698 and 34675 MHz
F5 01 82                     all clear
```

### Long form `A9`, five bytes per alert (Redline 360c, Max 360c, Max 360c Mk II, Max 360 Mk II)

- Length gives the count: `F5 01 A9` none, `F5 06 A9` one, `F5 0B A9` two, `F5 10 A9` three. Sent about once a second while alerting. Verified.
- r0, r1: frequency for radar. Verified. For laser see Laser below.
- r2: band, same table as the short form. Verified.
- r3 and r4 carry strength and direction. Inferred, from the Max 360c Mk II:
  - r3 bits 5 and 6: the arrow. Only `1` and `2` (and `0`) seen. Public notes say 1 front, 2 rear, 3 side.
  - r3 bits 0 to 4: front antenna strength.
  - r4: rear antenna strength. When r3 is `2x` (front), r4 is `00`. When r3 is `40` (rear), r3 bits 0 to 4 are `0` and the strength is in r4. Verified as a pattern.
  - r4 reached `2D` on a K alert. Verified. Read as a full byte that is strength 45, past the 0 to 31 scale. Read as five bits plus a flag it is strength 13 with bit 5 set. Both fit. Redline 360c laser records carry r4 `20` (bit 5 alone), which fits a flag. Which reading is right is open, question 22.
  - Which way "front" points hasn't been checked with a known source. Open.
- Laser on the Redline 360c sent r4 `20` in every record. Verified.
- **Max 360 Mk II, arrow codes.** One Ka source moved rear, side, front, side, rear gave r3 bits 5 and 6 of `2`, `0`, `1`, `3`, `2`. That fits 2 rear, 1 front, 3 side. Inferred, 2026-12-16. Every K record that session was arrow 2, with the K source mostly behind. Verified as bytes.
- **Max 360 Mk II, r4 bit 5 on radar.** During the first "side" the Ka records were arrow 0 with r4 `3E` and `3C`, bit 5 set. Read as five bits of strength plus a flag, this fits question 22. What the flag means is open.
- At close range both meters were non-zero in almost every Max 360 Mk II record, so the `2x` with r4 `00` front pattern of the Max 360c Mk II was not seen.
- **Max 360c, arrow.** One Ka source behind the detector gave arrow 2 in 53 of 55 records and arrow 0 in the first two. Two K shots, also from behind, gave arrow 2 in all 11 records. Every K and Ka shot on this unit came from the rear, so arrow 2 as rear fits. Front and side were not fired, so arrows 1 and 3 are not seen on this model. Verified as bytes, 2026-12-16.
- **Max 360c, strength.** r3 bits 0 to 4 and r4 moved together, 0 to 31, falling at the end of an alert.
- **Max 360c, K.** The frequency uses the formula under Frequency. Two shots from two different radar guns read 24114 and 24150 MHz, 5 and 6 records, about 1.05 s apart. Verified, 2026-12-16. The K alerts came with K-Band on in the band block.

```text
73 0E 32 5B 1F      Redline 360c, Ka
57 3C 29 36 1F      Redline 360c, K
00 00 38 5F 20      Redline 360c, laser
2C 08 32 23 00      Max 360c Mk II, Ka, front arrow, strength in r3
67 07 32 40 17      Max 360c Mk II, Ka, rear arrow, strength in r4
```

```text
F5 06 A9 73 0E 32 5F 1F      Max 360 Mk II, Ka 34675 MHz, arrow 2, front 31, rear 31
F5 06 A9 73 0E 32 3D 1F      arrow 1, front 29
F5 06 A9 73 0E 32 7D 1D      arrow 3
F5 06 A9 73 0E 32 1F 3E      arrow 0, r4 bit 5 set. Max 360 Mk II, official app
```

```text
F5 06 A9 74 0E 32 5F 1F      Max 360c, Ka 34676 MHz, arrow 2, front 31, rear 31
F5 06 A9 74 0E 32 1B 1F      arrow 0, one of the first two records of the alert
F5 06 A9 32 3C 29 5F 1F      Max 360c, K 24114 MHz, arrow 2, front 31, rear 31
F5 06 A9 56 3C 29 5B 1F      K 24150 MHz, arrow 2, front 27, rear 31
F5 06 A9 56 3C 29 40 00      last record of that alert, front 0, rear 0
F5 08 99 03 A9 56 3C 29 59 1F   status and a K record in one frame
```

**Radar and laser in one frame.** The Redline 360c sends a laser record and a Ka record together in one `F5 0B A9` frame. Verified. Read every record in the frame and show each alert.

```text
F5 0B A9  02 00 38 5F 20  72 14 32 28 00      laser plus Ka 35.442 GHz
```

**Several records for one source.** One close Ka source gave the Redline 360c up to three Ka records in one frame, at about 34.676, 34.635, and 34.716 GHz. A Cobra beside it sent one record. Verified. That the extras are receiver images about 40 MHz either side is Inferred. A client can drop a Ka record about 40 MHz from a stronger Ka record in the same frame. Inferred.

### Band byte r2

`(r2 & 0x1F) >> 2` picks: 0 X, 1 Ku, 2 K, 4 Ka, 5 POP, 6 laser, 7 Strelka. The table is Inferred. `0x32` Ka, `0x29` K, and `0x38` laser are Verified on the Redline 360c, the Max 360c Mk II, the MaxCam 360c, the Max 4, and the Cobra models.

- **Bit 5 (`0x20`):** set on a live signal. On the Redline 360c it clears when the signal is locked out, see `80` Lock out, `81` Unlock. On the MaxCam 360c it has only been seen set. On the Cobra it marks a suppressed alert, see the Cobra page.
- **Redline Ci 360c: bit 5 clear marks a locked-out signal.** A K that we had locked out on the Ci came as `09`, bit 5 clear. A live K came as `29`, bit 5 set. Verified. Locked-out records carried no arrow bits, but r3 and r4 still carried front and rear strength, rear up to 11. Up to three locked-out records came in one `A9`. Verified.

```text
F5 06 A9 19 3C 09 01 00
         19 3C             frequency 24089 MHz
               09          band: (0x09 & 0x1F) >> 2 = 2, K. Bit 5 clear: locked out
                  01       no arrow, front strength 1
                     00    rear strength 0. Redline Ci 360c
```
- **Bit 6 (`0x40`), photo radar:** the same index picks from a second table: 0 MultaRadar CD, 1 MultaRadar CT, 2 Gatso, 3 VG-2, 4 Robot. The table is Inferred. **Seen on a real signal on the Redline Ci 360c**, 2026-12-15: 121 records with band byte `61` (bits 6 and 5 set, index 0) at 24.076, 24.086, and 24.156 GHz, which the third-party client showed as MRCD. Verified as bytes. That they were MultaRadar CD sources is Inferred, since nobody checked the site.

```text
F5 06 A9 5C 3C 61 49 20
         5C 3C             frequency 24156 MHz
               61          bit 6 set, index 0: MultaRadar CD by the second table. Bit 5 set: live
                  49 20    r3, r4. Redline Ci 360c, 2026-12-15
```

- **An `AE` body can arrive inside an `A9` frame.** The Ci sent `F5 06 A9 AE 05 00 00 01` three times and `F5 0B A9 6E 3C 09 00 00 AE 02 00 00 01` once, on 2026-12-15. Verified as bytes. The frequency packs 7 bits into each of r0 and r1, so an r0 of `AE` doesn't fit a record. That these are `AE` K filter range bodies is Inferred. Skip any `A9` record whose r0 or r1 has bit 7 set, and don't show it as an alert. One client decoded it as an X alert at 0.686 GHz, which is how a missing guard shows up.
- **Bits 0 and 1** are the top two bits of the frequency. Inferred.

### Frequency

One 16-bit number in MHz, packed as 2 + 7 + 7 bits. Inferred.

```text
MHz = ((r2 & 0x03) << 14) | ((r1 & 0x7F) << 7) | (r0 & 0x7F)
```

- Same as adding 16384 for K or 32768 for Ka.
- Every sample lands in its band: Ka `73 0E` 34.675 GHz, K `57 3C` 24.151 GHz.
- One Ka source matched a reference detector to within 1 MHz. Verified. A Max 4 and a Redline 360c gave the same Ka frequency, `74 0E`, for the same source. Verified. One K source read 24151 MHz on the Max 4, 24151 on the Max 360c Mk II, and 24153 to 24158 on a Cobra RAD 490i. Verified. K hasn't been checked against a reference, so only show a frequency that lands inside its band.
- **The frequency moves within one alert.** On the Redline Ci 360c one X source read 10524, then 10522, then 10525 MHz over 11 s, across one link drop. Verified, 2026-12-16, a third-party iPhone client's log. A client that saves a lockout at one reading and later looks for an exact match won't find it. Match a saved frequency against live records within a tolerance, such as the client's own lockout width, and take the nearest. Inferred.

### Laser

- The MaxCam 360c and Max 4 send `00 00` in the frequency field. Verified.
- **Max 3 laser: treat the record as laser whatever r0 and r1 hold, and never read them as a gun ID or a frequency.** An LTI 20/20 and a ProLaser 3 both sent `00 00 38 xx` in every record, so the record can't tell guns apart. Some records carry `7F 01 38 xx` instead. Both forms are laser, so test the band bits in r2 (`38`) and ignore r0 and r1. Verified, 2026-12-16.
- **Redline 360c laser r0 is a type field, not frequency.** r1 is always `00`. r0 has been `00`, `01`, `02`, `09`, and `0A`. Verified. Exactly one of bit 0 and bit 1 is set in the non-zero values, and bit 3 is sometimes set, so a bit field is Inferred. What it encodes (laser type, sensor, or a flag) is open. r0 changes within one alert while r3 and r4 stay the same. Verified. Show a laser alert whatever r0 is, and don't decode it as a frequency.
- The Cobra sends the gun's pulse rate there instead. See the Cobra page.
- **Max 360 Mk II: no gun ID and no laser direction.** Every laser record was `00 00 38 5F 20` (strength fading at the end) for both an LTI 20/20 and a ProLaser 3. r0 and r1 stay `00`, r3 holds arrow 2 with strength 31, r4 `20`. All arrows were lit on the detector for both guns, so the bytes don't follow the display. Verified, 2026-12-16. Don't draw a laser direction from these bytes on this model.
- **Max 360c: no gun ID and no laser direction.** Every record for an LTI 20/20 and a ProLaser 3 was `00 00 38 5F 20`, and only the last records differ in strength (`56`, `4A` and `5B`, `4F`, `44`). The detector lit all arrows for the LTI while r3 held arrow 2 in every record. Treat laser as having no direction, and show plain "Laser". Verified, 2026-12-16.
- **Redline Ci 360c: r1 is a gun ID.** r0 was `01` on all 76 laser records. r1 changed with each source and stayed the same for every frame of a shot, across repeats and across a reconnect. Verified. r2 `38`, r3 front arrow plus strength 0 to 31, r4 `00`. The same in Receive and Shift mode. Verified.

```text
F5 06 A9 01 08 38 3F 00
         01                r0, 01 on every laser record
            08             r1, gun ID: the real LTI TruSpeed S
               38          laser, bit 5 set
                  3F       arrow 1 (front), strength 31
                     00    r4. Redline Ci 360c
```

| r1 | Source | Kind | Frames |
|---|---|---|---|
| `08` | LTI TruSpeed S | real gun | 17 in Receive, 2 in Shift, 14 on the morning drive |
| `08` | TruSpeed/TruCam button | tester | 11 |
| `16` | PL3/PL4/ProLite+ button | tester | 2 |
| `18` | PL2/Laser Atlanta button | tester | 12 |
| `1E` | Stalker/StalkerLR button | tester | 14 |
| `20` | LRB/100/200/Compact/Marksman button | tester | 3 |

- **The source names are by shot order only.** They come from the order the shots were fired, not yet checked against the name the Ci showed on its screen. Inferred.
- The real LTI TruSpeed S and the tester's TruSpeed/TruCam button gave the same `08` on the Ci. Verified. The ALP laser jammer, shot in the same session, told them apart. See [the ALP page](../alp/PROTOCOL.md#gun-ids).
- The first frame of the morning's real LTI TruSpeed S shot had r1 `0A`, and the next 14 had `08` on the Ci's morning drive. Verified. Why is open.
- Read as `r0 | r1 << 7`, the values would be 1025 to 4097, which isn't a plausible pulse rate. Inferred.

### Direction

- The short form has no direction. Verified.
- The MaxCam 360c itself shows arrows (single, multiple, or per band) and front and rear strength meters, per the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=9). Documented by the manufacturer. Its `82` records still carry no arrow, so a client can't show one from `82` alone. Whether it sends direction anywhere else is question 27.
- The long form carries an arrow in r3 bits 5 and 6. Inferred. See Long form.
- The Max 4 has no direction byte and no arrow mode setting. That it has no arrows is Inferred.
- **Laser has a fixed arrow value on the Max 360c and Max 360 Mk II.** The records say arrow 2 while the unit lights all arrows. A client should show no laser direction on those models. Verified, 2026-12-16.
- The Max 3 has no arrows. r3 is strength only, and its bits 5 to 7 were `0` in every record, laser included. There is no fifth byte. Verified, 2026-12-16.
- Treat direction as absent, not front, when the record has none or the model has no arrows. Draw no arrow rather than a guessed one.

## Mute

- **`F5 02 9E 01` mutes** the Redline 360c and MaxCam 360c during a live alert. The detector echoes the frame. Verified.
- **Redline 360c: no unmute.** `9E 00` is echoed, but status stays `07` and the alert stays muted. Verified.
- **MaxCam 360c:** `9E 00` is echoed. Whether it unmutes is open. Expect the Redline 360c's behavior. Inferred.
- **Max 360 Mk II:** `9E 01` mutes. Echo about 160 ms after the write and `99 07` about 190 ms after it. Verified, 2026-12-16. `9E 00` was echoed twice and ignored: status stayed `07` and the alert stayed muted, the same as the Redline 360c. Verified. No error frame came back.
- **Max 360 Mk II top button:** each press sends `80 01`. The first press on a Ka alert muted it (`99 07` about 50 ms later). Five more presses on the same alert changed nothing, no unmute and no lockout. One press muted a laser alert. Verified.
- **Max 360 Mk II mute carry over.** After a laser mute, a K, Ka, and laser that arrived 7 s later came in already muted, and status went back to `03` about 9 s after all clear. In two other cases a higher band alert cleared the mute at once. Inferred from three cases, not a planned test.
- **Max 3:** `9E 01` mutes. Echo about 0.2 s after the write (211 ms) and `99 07` at 267 ms, in one notification with a combined `99 07 82 <record>` frame. Verified, 2026-12-16. `9E 00` was echoed in 145 ms and ignored: status stayed `99 07` and the alert stayed muted, the same as the Redline 360c and Max 360 Mk II. No error frame came back. Verified.
- **Max 3 top button:** one press sends `F5 02 80 01` and `99 07` followed 66 ms later. The records did not change. Verified.
- **Max 3 mute latch.** An app mute on Ka held until a laser appeared, and the laser cleared it within 0.1 s. A button mute on that laser then covered a K that began 6.3 s after the laser ended, with no new press. Status went back to `99 03` 9.2 s after the last K record. Verified for these cases. That a mute covers new alerts of the same or a lower band for at least 6 s, that a higher band clears it at once, and that it ends about 9 s after all clear, is Inferred.
- **Max 360c:** `9E 01` mutes. The echo came in about 0.23 s and `99 07` right after it. `9E 00` was echoed and ignored: status stayed `07` and the alert stayed muted, as on the other models. Verified, 2026-12-16.
- **Max 360c top button:** one press sends `F5 02 80 01`, and `99 07` follows about 55 ms later. The records did not change. Verified.
- **Max 360c, end of mute.** After an app mute, a button mute, and an ignored unmute alike, status went back to `03` about 9 s after the last alert record. Verified for those three cases, 2026-12-16.
- **Max 4 and Max 360c Mk II:** mute and unmute haven't been tested.
- The detector's own buttons override the client. Wait for the echo or status before showing a change. Verified.
- **Redline 360c mute button.** Each press sends `F5 02 80 01`, and the next `99` shows the new state: `07` muted, `03` unmuted, within about 0.1 to 0.4 s. Verified. Take the mute state from `99`, not from counting `80 01` events. A burst of `80 01` can arrive faster than a person presses. Verified.
- **Redline Ci 360c mute button.** On a live alert a press sent `80 01`, and `F5 02 99 0F` followed 3 ms and 22 ms later (one during laser and one on a radar alert at 24.076 GHz, on 2026-12-15). Status went `0B` to `0F`, bit 2 set. The phone sent no `9E` or other mute frame. Verified, 2 of 2.
- **When the Ci's mute ends.** Status stayed `0F` through a 12.6 s all clear and through the alerts that came back after it. It went back to `0B` 7.3 s after the last all clear began in one case and 22.6 s after in the other. Verified as times. What ends it is open, question 152.
- **A Ci press with no alert showing changed nothing.** Status stayed `0B` and no alert record changed. Verified, 2 of 2.
- **A Ci press on a locked-out alert unlocks it, not mutes it.** Status stayed `0B`. See Locked-out signals under Redline Ci 360c. Verified, 1 of 1.
- **No low speed mute in the Ci's `99`.** With alerts live at 2.6 to 6.6 mph by the phone's GPS, status stayed `0B` until the mute button press. Verified. Whether the Ci's own low speed mute was on isn't known, since its setting names are Inferred.
- No per-alert mute flag in the alert records has been found.

## Several detectors at once

- The official app can hold links to several detectors at once, and each one sends its own alerts. Verified.
- The official app shows pop-ups, sends mute, and sends `AE` for one detector at a time. Alerts from the others reach the phone but aren't shown. Inferred. In one session it followed the detector that connected first.
- A client that wants every detector's alerts should parse each link on its own and route mute to the detector that is alerting.

## Lockout

- **Redline 360c:** `F5 01 80` locks out and `F5 01 81` unlocks. The official app sent them four times, no reply frame came, and band byte bit 5 flipped in the next record. Verified. See `80` Lock out, `81` Unlock.
- **Max 360 Mk II:** `80` with no GPS fix was refused with `F5 02 84 01`. Verified, 1 of 1. See `80` Lock out, `81` Unlock.
- Max 360c Mk II, MaxCam 360c, Max 4, and Max 3: `80` and `81` are Inferred. Not tried.
- They work on the Cobra RAD 700i. See the Cobra page.
- Redline Ci 360c: unlocks with its own button and lockouts it made by itself show only in the alert records, band byte bit 5. See Locked-out signals under Redline Ci 360c.
- The MaxCam 360c has its own TrueLock GPS filter. Three mute presses on an X, K, or laser alert lock it out, per the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=13). Documented by the manufacturer. Whether `80` and `81` reach that store from a client is question 28.
- **The "Unlock?" prompt.** The [MaxCam 360c](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=13) and [Redline Ci 360c](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=30) manuals say the first mute press on a stored, locked-out signal shows "Unlock?" and a second press removes it from memory. The Cobra RAD 700i manual says the same. Documented by the manufacturer. On the RAD 700i a mute press on a locked-out alert removed the lockout, Verified, see the Cobra page. Never retry mute automatically on a locked-out alert: a repeat can delete the saved point. Whether a client's `9E 01` follows the same path as the button is open.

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
| `04` | Pilot | `00` Full Word, `0A` Full Word Scanning Bar. Names Inferred from the Max 4. The app's Pilot Mode page showed Full Word while `04` read `00` |
| `06` | Meter mode | `00` Standard, `04` Standard FR1, `05` Standard FR2, `02` Spec, `06` Spec FR1, `07` Spec FR2, `08` Expert, `03` Simple. No `01` |
| `07` | Auto mute | `00` Off, `02` Low, `03` Med, `04` High |
| `08` | Audio tones | `00` Standard, `02` Mild, `03` Standard Plus. Names Inferred from the Max 4. The app's Audio Tones page showed Standard Plus while `08` read `03` |
| `09` | Shifts (laser shifter) | `00` Off, `01` Receive Only, `02` Shift, `03` Shift 4 Seconds, `04` Shift 6 Seconds, `05` Shift 8 Seconds, `06` Shift 10 Seconds. All seven written under the app's labels (2026-12-14) |
| `0A` | Voice | `00` Off, `01` On |
| `0D` | Auto power off | `00` Off, `02` 1 h, `03` 2 h, `04` 4 h, `05` 8 h |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0F` | GPS filter | `00` Off, `01` On |
| `10` | AutoLearn | `00` Off, `01` On. Name Inferred from the Max 4. The app's AutoLearn page showed On while `10` read `01` |
| `13` | Cruise alert | mph value, `00` Off. Range 20 to 160, step 5 |
| `14` | Over speed | mph value, `00` Off. Range 20 to 160, step 5 |
| `15` | Language | `00` English, `01` Spanish |
| `16` | Display color | `00` Amber, `01` Red, `02` Green, `03` Blue |
| `17` | Display Actual Speed | `00` Off, `01` On. Written under the app's label (2026-12-14) |
| `1A` | User mode | `00` Novice, `01` Advanced |
| `1B` | Arrow mode | `01` Single, `02` Multiple, `04` Band |
| `1C` | Over Speed Limit Alert | `00` Off, `01` At Limit, `02` 5 Over, `03` 7 Over, `04` 10 Over, `05` 15 Over, `06` 20 Over, `07` 25 Over. All eight written under the app's labels (2026-12-14) |
| `23` | Interface Mode | `01` Mode 1, `02` Mode 2 |

On 2026-12-14 the official app's settings pages for the Redline 360c were read on screen, and every value shown matched the `8A` dump. `08`, `10`, and `04` were not written in that session, so their names stay Inferred.

Sensitivity is confirmed with two identical `8A` frames on the Redline 360c and Max 4. Verified.

**Cruise alert and over speed.** When the user steps either one down, the official app sends `00`, which turns the alert off. Seen on the Redline 360c, Max 4, Max 360c Mk II, Cobra RAD 490i, and Cobra RAD 700i. Verified. A second Max 4 sweep on 2026-12-14 showed it again: 3 of 3 over speed and 3 of 3 cruise step downs wrote `00`, and cruise On wrote `13 14`. Stepping up sends the right mph value. Verified. When the alert is turned off and on again, the official app sends `14` (20 mph). Verified on the Max 4 and Max 360c Mk II. On the Max 360c Mk II the cruise speed was 40 before the steps. Stepping 55, 50, 45, 40 wrote `13 00` three times, so the detector was already off at the first step down. Off wrote `00` again and On wrote `13 14`. So the speed shown after On came from the app, not from a value the detector kept. These look like app quirks, not detector behavior. Inferred. Write the mph value you want directly.

**K filter group, Redline 360c and Max 360c Mk II.** Written with `F5 03 D0 <id> <v>`, confirmed with `AC <id> <v>`. Each is `00` off or `01` on. Verified on both. On the Max 360c Mk II each id was toggled from the official app under its label.

- `02` K Filter.
- `03` K Notch.
- `05` K Notch 2.
- `06` Ka Notch, off by default. Verified on the Max 360c Mk II, where the app's Ka Notch switch wrote `D0 06 01` and `D0 06 00`. Verified on the Redline 360c on 2026-12-14 the same way: Ka Notch On wrote `D0 06 01`, echoed `AC 06 01`, and Off wrote `D0 06 00`. K Filter, K Notch, and K Notch 2 were toggled under their labels in the same session and wrote `D0 02`, `D0 03`, and `D0 05`. Escort's [K Notch Filters page](https://support.escortradar.com/support/solutions/articles/47001187365-k-notch-filters) lists four controls on the Redline 360c, Max 360c Mk II, and Max 360 Mk II: K Notch, K Notch 2, Ka Notch, and K Filter. Documented by the manufacturer. That makes Ka Notch the candidate name for `06`. The name alone can't confirm the id, question 19.

**Marker bits, Redline 360c, Max 4, Max 360c, and Max 360c Mk II.** Written with `F5 03 93 <m1> <m2>`, confirmed with `97`. A set bit shows that marker type. Verified on all four. On each, each of the six switches was toggled from the official app under its label: Red Light Camera, Speed Camera, Speed Trap, Other, Red Light & Speed Camera, and Air Patrol. The sweeps were on 2026-12-14 (Redline 360c, Max 4, Max 360c Mk II) and 2026-12-16 (Max 360c), and the twelve writes were byte for byte the same on each model. The Max 360c's mask is `9B 1B 21` and its owner state was `03 01`.

- m1 bit 0 (`0x01`) red light camera, bit 1 (`0x02`) speed camera, bit 3 (`0x08`) speed trap, bit 4 (`0x10`) other.
- m2 bit 0 (`0x01`) red light and speed camera, bit 5 (`0x20`) air patrol.
- Other bits never used. The `9B 1B 21` mask at connect matches the used bits. Inferred.

### Max 360c Mk II (Verified)

- Same setting numbers as the Redline 360c. Every `82` allowed list is byte for byte the Redline 360c's, including meter mode and arrow mode `1B` and over speed limit `1C`.
- `84 00` returns all 43 bytes in one `8A` frame.
- Other replies at connect: GPS `81 01`, capabilities `A8 07`, markers `97 1B 01`, marker mask `9B 1B 21`.
- Every setting below was written from the official app and confirmed with the `8A` echo. Names are the official app's labels. Firmware `1.066X4.1965`.

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum, `04` Auto |
| `04` | Pilot Mode | `00` Full Word, `0A` Full Word Scanning Bar |
| `06` | Meter Mode | `00` Standard Signal Meter, `04` Standard Front/Rear 1 Signal, `05` Standard Front/Rear 2 Signals, `02` SpecDisplay / Tech Display, `06` SpecDisplay/ Tech Display Front/Rear 1 Signal, `07` SpecDisplay/ Tech Display Front/Rear 2 Signals, `08` Expert Meter / Threat Display Front/Rear, `03` Simple |
| `07` | AutoMute | `00` Off, `02` Low, `03` Medium, `04` High |
| `08` | Audio Tones | `00` Standard, `02` Mild, `03` Standard Plus |
| `09` | Shifts | `00` Off, `01` Receive Only, `02` Shift, `03` Shift 4 Seconds, `04` Shift 6 Seconds, `05` Shift 8 Seconds, `06` Shift 10 Seconds |
| `0A` | Voice | `00` Off, `01` On |
| `0D` | Auto Power | `00` Off, `02` 1 Hour, `03` 2 Hours, `04` 4 Hours, `05` 8 Hours |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0F` | GPS Filter | `00` Off, `01` On |
| `10` | AutoLearn | `00` Off, `01` On |
| `13` | Cruise Alert | mph value, `00` Off. `14` (20) to `37` (55) written |
| `14` | Over Speed Alert | mph value, `00` Off. `14` (20) to `23` (35) written |
| `15` | Language | `00` English, `01` Spanish |
| `16` | Display Color | `00` Amber, `01` Red, `02` Green, `03` Blue |
| `17` | Display Actual Speed | `00` Off, `01` On |
| `1A` | User Mode | `00` Novice, `01` Advanced |
| `1B` | Arrow Mode | `01` Single, `02` Multiple, `04` Band |
| `1C` | Over Speed Limit Alert | `00` Off, `01` At Limit, `02` 5 Over, `03` 7 Over, `04` 10 Over, `05` 15 Over, `06` 20 Over, `07` 25 Over |
| `23` | Interface Mode | `01` Mode 1, `02` Mode 2 |

- The meter mode names are the official app's strings as shown, spacing included.
- These labels confirm, for the Max 360c Mk II, the names marked Inferred in the Redline 360c table: pilot, audio tones, Shift 4 s, AutoLearn, and display actual speed.
- K filter group: all four ids written with their labels, see K filter group above.
- Marker bits: all six switches written with their labels, see Marker bits above.
- The official app sends `00` when stepping cruise or over speed down, and `14` when the alert is turned back on. See Cruise alert and over speed above.

### Max 360 Mk II (Verified)

- Same setting numbers, allowed lists, and option bytes as the Max 360c Mk II and Redline 360c. No setting differs. Every option of every setting was written from the official app under its label and echoed with `8A` (2026-12-16, firmware `2.066X4.1965`). 233 writes, 233 echoes, 66 to 208 ms.
- Sensitivity is echoed twice, like the Redline 360c and Max 4.
- Over Speed Alert and Cruise Alert: every mph value from `14` (20) to `A0` (160) was written stepping up and echoed.
- The step down quirk is the same: stepping either alert down wrote `00` every time (18 of 18 over speed, 28 of 28 cruise), and On wrote `14` (20).
- Pilot Mode and Display Actual Speed sit under Interface on this model's settings page.

Factory defaults, read from a unit reset to factory. This is the only factory state on this page. The other models' dumps were taken after owner use.

| No. | Setting | Factory |
|---|---|---|
| `15` | Language | `00` English |
| `1A` | User Mode | `01` Advanced |
| `0E` | Units | `00` Imperial |
| `0A` | Voice | `01` On |
| `0D` | Auto Power | `04` 4 Hours |
| `23` | Interface Mode | `01` Mode 1 |
| `02` | Brightness | `04` Auto |
| `16` | Display Color | `03` Blue |
| `06` | Meter Mode | `04` Standard Front/Rear 1 Signal |
| `1B` | Arrow Mode | `01` Single |
| `04` | Pilot Mode | `0A` Full Word Scanning Bar |
| `17` | Display Actual Speed | `01` On |
| `14` | Over Speed Alert | `46` (70) |
| `1C` | Over Speed Limit Alert | `01` At Limit |
| `13` | Cruise Alert | `14` (20) |
| `0F` | GPS Filter | `01` On |
| `10` | AutoLearn | `01` On |
| `07` | AutoMute | `03` Medium |
| `08` | Audio Tones | `00` Standard |
| `01` | Sensitivity | `00` Auto |
| `09` | Shifts | `02` Shift |
| K filter `02` | K Filter | `01` On |
| K filter `03` | K Notch | `00` Off |
| K filter `05` | K Notch 2 | `00` Off |
| K filter `06` | Ka Notch | `00` Off |
| Markers | m1 m2 | `1B 01`: all on except Air Patrol |
| Band block | b0 to b5 | `23 02 12 79 00 00` |

```text
F5 2B 8A 01 00 02 04 04 0A 06 04 1B 01 07 03 08 00 09 02 0A 01 0D 04 0E 00 0F 01 10 01 13 14 14 46 15 00 16 03 17 01 1A 01 1C 01 23 01
      Max 360 Mk II, factory, firmware 2.066X4.1965, 2026-12-16 (arrives as 20 + 20 + 5 bytes)
```

- K filter group and markers: the same ids, bits, and twelve marker writes as the Max 360c Mk II and Redline 360c. Verified.

### Max 360c (Verified)

- Same setting numbers and option bytes as the Redline 360c and Max 360c Mk II, plus `2A` K Notch Filter, which is the Max 4's number. `84 00` returns 22 pairs in one `F5 2D 8A` frame.
- Every setting below was written from the official app under its label and confirmed with the `8A` echo. 2026-12-16, firmware `1.032K3.000N3.008` (the app's About page shows `V 3.008`). 171 writes (127 settings, 32 band block, 12 markers), 171 echoes, 125 to 300 ms. No write went without a reply, and no `8A`, `8C`, or `97` arrived unasked during the sweep.
- Sensitivity is echoed twice, both frames in one notification, like the Redline 360c, Max 4, Max 360 Mk II, and Max 3. Every other setting is echoed once.
- Read at owner settings, not factory. This model's factory defaults are open.
- The settings page also has a Wi-Fi Hotspot Configuration row. It was not opened, so no write for it is known. Don't write to it.

| No. | App label | Values | Owner state at capture (not factory) |
|---|---|---|---|
| `15` | Language | `00` English, `01` Spanish | `00` |
| `1A` | User Mode | `00` Novice, `01` Advanced | `01` |
| `0E` | Units | `00` Imperial, `01` Metric | `00` |
| `0A` | Voice | `00` Off, `01` On | `00` |
| `0D` | Auto Power | `00` Off, `02` 1 Hour, `03` 2 Hours, `04` 4 Hours, `05` 8 Hours | `04` |
| `23` | Interface Mode | `01` Mode 1, `02` Mode 2 | `01` |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum, `04` Auto | `03` |
| `16` | Display Color | `00` Amber, `01` Red, `02` Green, `03` Blue | `01` |
| `06` | Meter Mode | `00` Standard Signal Meter, `04` Standard Front/Rear 1 Signal, `05` Standard Front/Rear 2 Signals, `06` SpecDisplay / Tech Display Front/Rear 1 Signal, `07` SpecDisplay / Tech Display Front/Rear 2 Signals, `08` Expert Meter / Threat Display Front/Rear, `03` Simple. No `02` | `07` |
| `1B` | Arrow Mode | `01` Single, `02` Multiple, `04` Band | `02` |
| `04` | Pilot Mode | `00` Full Word, `0A` Full Word Scanning Bar | `00` |
| `17` | Display Actual Speed | `00` Off, `01` On | `01` |
| `14` | Over Speed Alert | mph value, `00` Off. The app shows a switch only: On writes `14` (20), Off writes `00` | `00` |
| `1C` | Over Speed Limit Alert | `00` Off, `01` At Limit, `02` 5 Over, `03` 7 Over, `04` 10 Over, `05` 15 Over, `06` 20 Over, `07` 25 Over | `00` |
| `13` | Cruise Alert | mph value `14` (20) to `A0` (160) in steps of 5, `00` Off. Every value written and echoed | `23` (35) |
| `0F` | GPS Filter | `00` Off, `01` On | `01` |
| `2A` | K Notch Filter | `00` Off, `01` On | `01` |
| `10` | AutoLearn | `00` Off, `01` On | `01` |
| `07` | AutoMute | `00` Off, `02` Low, `03` Medium, `04` High | `03` |
| `08` | Audio Tones | `00` Standard, `02` Mild, `03` Standard Plus | `03` |
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK | `05` |
| `09` | Shifts | `00` Off, `01` Receive Only, `02` Shift, `03` Shift 4 Seconds, `04` Shift 6 Seconds, `05` Shift 8 Seconds, `06` Shift 10 Seconds | `03` |

```text
F5 2D 8A 01 00 02 03 04 00 06 07 1B 02 07 03 08 03 09 03 0A 00 0D 04 0E 00 0F 01 10 01 13 23 14 00 15 00 16 01 17 01 1A 01 1C 00 23 01 2A 01
      Max 360c, owner settings at connect, firmware 1.032K3.000N3.008, 2026-12-16
F5 09 8B 06 00 04 05 06 07 08 03
         06         Meter Mode. No 02. Max 360c, official app
F5 03 83 2A 00      K Notch Filter Off, echoed F5 03 8A 2A 00. Max 360c, official app
```

**Max 360c compared with the Redline 360c and Max 360c Mk II** (setting numbers and option bytes only, from official app writes):

| | Max 360c | Redline 360c and Max 360c Mk II |
|---|---|---|
| Settings in `84 00` | 22 pairs | 21 pairs |
| Meter Mode `06` | 7 values, no `02` SpecDisplay / Tech Display | 8 values |
| K filters | one setting, K Notch Filter `2A`. `D1` answered with `F0`, as on the Max 4 | `D0` group: K Filter, K Notch, K Notch 2, Ka Notch |
| Over Speed Alert `14` | same byte. The app shows a switch, On writes `14` | same byte. The app shows mph values |
| All other settings | same numbers and option bytes | same |
| Markers `93` | same six bits, mask `9B 1B 21` | same |
| Band block | Ka Narrow 1 to 10. No POP, MultaRadar CT, Mesta Fusion, or K-Band Narrow rows | Redline 360c: all rows. Mk II: Ka Narrow 1 to 6 decoded |

- Cruise and over speed step down: 25 of 25 cruise step downs wrote `13 00`. Off wrote `00`, On wrote `13 14`, and Over Speed On wrote `14 14`. The same app quirk as the other models. Write the mph value directly. Verified.
- Marker bits: all six switches written under their labels, byte for byte the same as the Redline 360c and Max 360c Mk II. Owner state `03 01`. Verified.
- Check `8B 2A` and `D1` before choosing between `2A` and the `D0` group. Build the Meter Mode menu from `8B 06`, because `02` is not offered.

### Max 3 (Verified)

- `84 00` returns one `8A` frame with 18 pairs. The official app reads `82` allowed lists only for the nine settings it shows.
- Every setting below was written from the official app under its label and confirmed with the `8A` echo. 2026-12-16, firmware `2.038V1.024`. 85 writes (35 settings, 38 band block, 12 markers), 85 echoes, 93 to 214 ms. No write went without a reply.
- Sensitivity is echoed twice, like the Redline 360c, Max 4, and Max 360 Mk II.
- No `1B` arrow mode, no `1C` over speed limit, no `23` interface mode, no `2A` K Notch Filter, and no K filter group.
- The app shows no Language, Units, User Mode, Display Color, Display Actual Speed, Over Speed, Cruise, GPS Filter, or AutoLearn row for this model. Their numbers (`15`, `0E`, `1A`, `16`, `17`, `14`, `13`, `0F`, `10`) are in the dump. Whether the detector takes writes to them is open.
- Read at owner settings, not factory. The Max 3 has not been reset, so its factory defaults are open.

| No. | App label | Values | Owner state at capture (not factory) |
|---|---|---|---|
| `0A` | Voice | `00` Off, `01` On | `00` |
| `0D` | Auto Power | `00` Off, `02` 1 Hour, `03` 2 Hours, `04` 4 Hours, `05` 8 Hours | `00` |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum, `04` Auto | `02` |
| `06` | Meter Mode | `00` Standard Signal Meter, `01` Expert Meter / Threat Display, `02` SpecDisplay / Tech Display, `03` Simple | `02` |
| `04` | Pilot Mode | `00` Full Word, `0A` Full Word Scanning Bar | `00` |
| `07` | AutoMute | `00` Off, `02` Low, `03` Medium, `04` High | `03` |
| `08` | Audio Tones | `00` Standard, `02` Mild. No Standard Plus | `00` |
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK | `00` |
| `09` | Shifts | `00` Off, `01` Receive Only, `02` Shift, `03` Shift 4 Seconds, `04` Shift 6 Seconds, `05` Shift 8 Seconds, `06` Shift 10 Seconds | `03` |

```text
F5 25 8A 01 00 02 02 04 00 06 02 07 03 08 00 09 03 0A 00 0D 00 0E 00 0F 01 10 01 13 23 14 00 15 00 16 03 17 01 1A 01
      Max 3, owner settings, firmware 2.038V1.024, 2026-12-16
F5 04 8B 08 00 02
         08         Audio Tones
            00 02   Standard, Mild. Max 3, official app
```

**Max 3 compared with the Max 4, Max 360 Mk II, and Redline 360c** (setting numbers and option bytes only, from official app writes):

| | Max 3 | Max 4 | Max 360 Mk II and Redline 360c |
|---|---|---|---|
| Settings in `84 00` | 18 pairs | 20 pairs | 21 pairs |
| Meter Mode | 4 values, Expert is `01` | same as Max 3 | 8 values, Expert Front/Rear is `08`, no `01` |
| Audio Tones | `00` Standard, `02` Mild | adds `03` Standard Plus | adds `03` Standard Plus |
| Interface Mode `23` | not present | present | present |
| Arrow Mode `1B`, Over Speed Limit Alert `1C` | not present | not present | present |
| K filters | none. `D1` answered with `F0`, no `2A` | setting `2A`, `D1` answered with `F0` | `D0` group |
| Voice, Auto Power, Brightness, Pilot, AutoMute, Sensitivity, Shifts | same | same | same |
| Markers `93` | same six bits | same | same |
| Band block | same layout plus RDR, Ka Narrow 1 to 9 | Ka Narrow 1 to 10 | Ka Narrow 1 to 10 |

- Marker bits `93` work as on the other models. Owner state `03 01`. Air Patrol m2 `20`, Other m1 `10`, Red Light & Speed Camera m2 `01`, Red Light Camera m1 `01`, Speed Camera m1 `02`, Speed Trap m1 `08`. Each was written under its label. Verified.

### Redline Ci 360c

- `84 00` returns 21 pairs in one `F5 2B 8A` frame, with the same setting numbers as the Redline 360c. Verified. Names below are from the Redline 360c and Max 4 maps. Inferred for the Ci until each is checked on its menu.
- **`09` laser shifter mode.** `8B 09` allows `00` to `06`. Verified. Values seen:

| Value | Mode | How it was seen |
|---|---|---|
| `01` | Receive | in every `8A` dump before the writes, our setting on the Ci. Verified |
| `02` | Shift | `83 09 02` written, `8A 09 02` back in 167 ms, read back after a reconnect. Verified |
| `03` | Shift 4 s | `83 09 03` written, `8A 09 03` back in 189 ms, read back in three later sessions. Verified |

  The mode names for `02` and `03` are the client's menu labels and match the Redline 360c and Max 4 maps. Inferred for the Ci. What the Ci does in `03` (stop shifting after 4 s) wasn't captured. The band block didn't change with `09`: b1 stayed `02` with `09` at `01` and at `03`. Verified.
- **`01` sensitivity.** `8B 01` allows `00 01 05 06`, as on the Redline 360c. Verified. Values seen from the keypad: `01`, `06`, and `05`, each pushed as a one-pair `8A`, while stepping from Auto to Highway. Our own notes say the Ci was on Auto before and Highway after, which matches `00` and `05` in the Redline 360c map. Verified for `00` and `05`. `01` AutoNoX and `06` AutoLoK are Inferred from the map.
- **`01` on 2026-12-15.** A full read showed `05`. Stepping on the keypad from Highway all the way round back to Highway pushed `8A 01 00`, then `01`, `06`, and `05`, 1.7 to 2.8 s apart, with no read from the phone. Verified. So the keypad order is `05`, `00`, `01`, `06`, `05`, which fits the 2026-12-14 steps. Nothing in the bytes names `01` or `06`, so those names stay Inferred. Question 151.
- **`0E` units** read `00` (Imperial) in every dump. **`17`** read `01`. Verified as values.

### MaxCam 360c

- `84 00` returns 21 pairs in one `F5 2B 8A` frame, with the same 21 setting numbers as the Redline 360c and Max 360c Mk II. Verified (official app, 2026-12-14).
- The official app then asked `82 <n>` for each of the 21. Every allowed list below is the MaxCam 360c's own `8B` reply. Verified.
- The MaxCam 360c settings were not swept. No setting was written from the official app, so the names are the Max 360c Mk II's labels. Inferred for the MaxCam 360c.
- Sensitivity write `F5 03 83 01 05` read back `8A 01 05`, restored with `01 00`. Verified (third-party client, earlier).

| No. | Setting (Max 360c Mk II label) | Read | `8B` allowed list | Same as the Max 360c Mk II? |
|---|---|---|---|---|
| `01` | Sensitivity | `00` | `00 01 06 05` | same values, other order |
| `02` | Brightness | `04` | `00 01 02 03 04` | same |
| `04` | Pilot Mode | `00` | `00 0A` | same |
| `06` | Meter Mode | `06` | `00 04 02 06 08 03` | **no `05` and no `07`**, the two "Front/Rear 2 Signals" modes |
| `07` | AutoMute | `03` | `00 02 03 04` | same |
| `08` | Audio Tones | `03` | `00 03 02` | same values, other order |
| `09` | Shifts | `04` | `00 01 02 03 04 05 06` | same |
| `0A` | Voice | `00` | `00 01` | same |
| `0D` | Auto Power | `00` | `00 02 03 04 05` | same |
| `0E` | Units | `00` | `00 01` | same |
| `0F` | GPS Filter | `01` | `00 01` | same |
| `10` | AutoLearn | `01` | `00 01` | same |
| `13` | Cruise Alert | `00` | `14 A0 05` (20 to 160, step 5) | same |
| `14` | Over Speed Alert | `00` | `14 A0 05` | same |
| `15` | Language | `00` | `00 01` | same |
| `16` | Display Color | `03` | `03 02 01 00` | same values, reversed |
| `17` | Display Actual Speed | `01` | `00 01` | same |
| `1A` | User Mode | `01` | `01 00` | same values, reversed |
| `1B` | Arrow Mode | `01` | `01 02 04` | same |
| `1C` | Over Speed Limit Alert | `00` | `00 01 02 03 04 05 06 07` | same |
| `23` | Interface Mode | `00` | `00 01` | **different**. The Max 360c Mk II allows `01 02` |

- What `23` `00` and `01` are called on the MaxCam 360c I don't know yet. Don't write `02` to it.
- Other replies at connect (Verified): GPS `81 01`, capabilities `A8 07`, markers `97 1B 01`, marker mask `9B 1B 21`, K filters `AC 02 01 03 01 05 01 06 00`, and `AE <id> 00 00 01` for each of `D3 02`, `03`, `05`, `06`. The same K filter ids and marker bits as the Max 360c Mk II. Not written on the MaxCam 360c.
- The login ran in the documented MaxCam 360c order: `A3`, the detector's `A2`, `A5`, then the detector's `A1` 4.3 s after `A5`, `A4`, and `F5 02 A3 00`. Verified.

### Max 4 (Verified)

- `84 00` returns one `8A` frame with 20 pairs. `82 <n>` returns `8B` only.
- Every setting below was written from the official app and confirmed with the `8A` echo within about 0.2 s. Names are the official app's labels, quoted as shown.
- Swept twice in the official app, on 2026-12-13 and again on 2026-12-14. The second sweep had 109 narrated changes and 109 writes, every one echoed, with the same values as the first. Language, Units, and Auto Power were checked only in the first sweep.
- No `1B` arrow mode and no `1C` over speed limit.

| No. | Setting | Values |
|---|---|---|
| `01` | Sensitivity | `00` Auto, `01` AutoNoX, `05` Highway, `06` AutoLoK |
| `02` | Brightness | `00` Full dark, `01` Minimum, `02` Medium, `03` Maximum, `04` Auto |
| `04` | Pilot Mode | `00` Full Word, `0A` Full Word Scanning Bar |
| `06` | Meter Mode | `00` Standard Signal Meter, `01` Expert Meter / Threat Display, `02` SpecDisplay / Tech Display, `03` Simple. No Front/Rear modes |
| `07` | AutoMute | `00` Off, `02` Low, `03` Medium, `04` High |
| `08` | Audio Tones | `00` Standard, `02` Mild, `03` Standard Plus |
| `09` | Shifts | `00` Off, `01` Receive Only, `02` Shift, `03` Shift 4 Seconds, `04` Shift 6 Seconds, `05` Shift 8 Seconds, `06` Shift 10 Seconds |
| `0A` | Voice | `00` Off, `01` On |
| `0D` | Auto Power | `00` Off, `02` 1 h, `03` 2 h, `04` 4 h, `05` 8 h |
| `0E` | Units | `00` Imperial, `01` Metric |
| `0F` | GPS Filter | `00` Off, `01` On |
| `10` | AutoLearn | `00` Off, `01` On |
| `13` | Cruise Alert | mph value `14` to `A0` (20 to 160), step 5, `00` Off. `14` to `32` (20 to 50) written |
| `14` | Over Speed Alert | mph value `14` to `A0` (20 to 160), step 5, `00` Off. `14` to `23` (20 to 35) written |
| `15` | Language | `00` English, `01` Spanish |
| `16` | Display Color | `00` Amber, `01` Red, `02` Green, `03` Blue |
| `17` | Display Actual Speed | `00` Off, `01` On |
| `1A` | User Mode | `00` Novice, `01` Advanced |
| `23` | Interface Mode | `01` Mode 1, `02` Mode 2 |
| `2A` | K Notch Filter | `00` Off, `01` On |

**Max 4 compared with the Max 360c Mk II and Redline 360c** (all from official app writes):

| | Max 4 | Max 360c Mk II and Redline 360c |
|---|---|---|
| Settings in `84 00` | 20 pairs | 21 pairs |
| Meter Mode | 4 values, Expert Meter / Threat Display is `01` | 8 values in menu order, Expert Meter / Threat Display Front/Rear is `08`, no `01` |
| Arrow Mode `1B`, Over Speed Limit Alert `1C` | not present | present |
| K filters | one switch, K Notch Filter, setting `2A`. `D1` answered with `F0` | K Filter, K Notch, K Notch 2, Ka Notch in the `D0` group |
| Every other setting number and value | same | same |
| Markers `93` | same six bits | same six bits |
| Band block | same layout, see Band block | same layout |

- Meter mode Expert is `01` on the Max 4 and `08` on the Redline 360c. Read `8B` before writing.
- The K notch filter is a normal setting (`2A`) on the Max 4. The Redline 360c uses the `D0` K filter group instead, and the Max 4 answers `D1` with `F0`.
- Marker bits `93` work as on the Redline 360c. Default `1B 01`.

### Band block

Read with `F5 01 86`. Written whole with `85`, echoed back in `8C`. Always write back every byte you read.

**Max 4, six bytes**, `F5 07 85 b0 b1 b2 b3 b4 b5`. Default `22 02 3A 79 00 00`. Each bit toggled from the official app with its label. Verified:

| Byte | Bit | Mask | Band |
|---|---|---|---|
| b0 | 0 | `01` | X band |
| b0 | 1 | `02` | K band |
| b0 | 2 | `04` | Ka SuperWide |
| b0 | 3 | `08` | POP |
| b0 | 5 | `20` | Laser |
| b1 | 1 | `02` | TSR |
| b2 | 0 to 6 | `01` to `40` | Ka Narrow 1 to 7 |
| b3 | 0 to 2 | `01` to `04` | Ka Narrow 8 to 10 |
| b3 | 3 to 6 | `78` | no switch on the Max 4. K-Band Narrow 1 to 4 on the Redline 360c |
| b4 | 1 | `02` | MultaRadar CD |
| b4 | 2 | `04` | MultaRadar CT |
| b5 | 1 | `02` | Mesta Fusion |

- The 2026-12-14 sweep toggled every switch above except Ka Narrow 7 to 10 again, with the same bytes. MultaRadar CD wrote b4 `02` and CT wrote `04`, each on its own, and the Max 4 echoed each as written. Verified. The Cobra RAD 700i stores the same writes differently, see the Cobra page.
- **SuperWide keeps the Narrow bits on the Max 4 too.** Ka-Band SuperWide On wrote `85 26 02 3A 79 00 00`, b2 still `3A`, and a read 3.5 minutes later returned the same block. The app hid the Narrow rows meanwhile. Verified.
- Ka Narrow 7 to 10 were toggled under their labels on 2026-12-13. On 2026-12-14 the sweep notes say the page showed Narrow 1 to 6 only. Why the page differed I don't know yet, see the open questions.

```text
F5 07 8C 26 02 3A 79 00 00      Ka-Band SuperWide on. b2 keeps 3A (Narrow 2, 4, 5, 6)
F5 07 8C 22 02 3A 79 02 00      MultaRadar CD on
F5 07 8C 22 02 3A 79 04 00      MultaRadar CT on
F5 07 8C 22 02 3A 79 00 02      Mesta Fusion on. Max 4, official app, 2026-12-14
```

**Redline 360c, six bytes.** Same layout. Default `20 02 3A 79 00 00`. Verified for bits 2, 3, and 5 of b0, TSR, the Ka and K segments, and MultaRadar CD and CT. On 2026-12-14 the official app's Band Settings page was read on screen and four switches were toggled under their labels. Verified:

| Byte | Bit | Mask | App label | How |
|---|---|---|---|---|
| b0 | 1 | `02` | K-Band | Off wrote `20`, On wrote `22`, each echoed |
| b4 | 1 | `02` | MultaRadar CD | On wrote b4 `02`, Off `00`, each echoed |
| b4 | 2 | `04` | MultaRadar CT | On wrote b4 `04`, Off `00`, each echoed |
| b5 | 1 | `02` | Mesta Fusion | On wrote b5 `02`, Off `00`, each echoed |

- The page lists, in order: Laser, POP, X-Band, TSR, Ka-Band SuperWide, Ka-Band Narrow 1 to 10, K-Band, K-Band Narrow 1 to 4, MultaRadar CD, MultaRadar CT, Mesta Fusion. There is no row called Expand. Every switch shown matched the block read at the time, `20 02 3A 79 00 00`, under this layout. Verified.
- So the K segments in b3 bits 3 to 6 are the app's K-Band Narrow 1 to 4.
- b0 bit 0 is X-Band by elimination: its write was seen on 2026-12-13, and the page has no other row left for it. The X-Band switch itself wasn't toggled on 2026-12-14, so the label stays Inferred. The Redline Ci 360c confirms X at that bit on its own unit.
- MultaRadar CD and CT echo as written on the Redline 360c, unlike the RAD 700i.

```text
F5 07 85 22 02 3A 79 00 00      K-Band on (default has it off)
F5 07 85 22 02 3A 79 02 00      MultaRadar CD on
F5 07 85 22 02 3A 79 04 00      MultaRadar CT on
F5 07 85 22 02 3A 79 00 02      Mesta Fusion on. Redline 360c, official app, 2026-12-14
```

- **App quirk, K-Band tap not shown.** One K-Band On tap wrote `85 22 02 3A 79 00 00` and the Redline 360c echoed it, but the app's switch kept showing Off for more than 3 minutes. Three later `86` reads returned `22`. K band stayed on for about 20 minutes until it was turned off again. Verified. A client should trust the `8C` echo, not the app's screen.

**Redline Ci 360c, six bytes.** Same layout. We turned on X, MultaRadar CD, MultaRadar CT, and Mesta Fusion on the Ci's keypad, all in one menu visit. The Ci pushed the new block when the menu closed. Verified:

```text
F5 07 8C 02 02 3A 79 00 00      before
F5 07 8C 03 02 3A 79 06 02      after, about 14 s later. Redline Ci 360c
         03                     b0 bit 0 (01) set: X on
                     06         b4 bits 1 and 2 (02, 04) set: MultaRadar CD and CT on
                        02      b5 bit 1 (02) set: Mesta Fusion on
```

- X is b0 bit 0 and Mesta Fusion is b5 bit 1. Verified on the Ci. Each was the only change in its byte.
- MultaRadar CD and CT are `02` and `04` in b4. Verified as a pair. **Which bit is CD and which is CT is open on the Ci**, because both were turned on together. The Max 4 labels say `02` CD and `04` CT.
- The Ci's supported mask is `8F 0F 02 7F 7F 06 02`. b0 bit 5 (laser), which the other models offer, isn't in it, and stayed clear all session. Verified.

**Max 360c Mk II, six bytes.** Same layout as the Max 4. Default `22 02 12 79 00 00`. Each switch on the official app's Band Settings page was toggled under its label, and the detector echoed each write. Verified:

| Byte | Bit | Mask | Band |
|---|---|---|---|
| b0 | 0 | `01` | X-Band |
| b0 | 1 | `02` | K-Band |
| b0 | 2 | `04` | Ka-Band SuperWide |
| b0 | 3 | `08` | POP |
| b0 | 5 | `20` | Laser |
| b1 | 1 | `02` | TSR |
| b2 | 0 to 5 | `01` to `20` | Ka-Band Narrow 1 to 6 |
| b4 | 1 | `02` | MultaRadar CD |
| b4 | 2 | `04` | MultaRadar CT |
| b5 | 1 | `02` | Mesta Fusion |

```text
F5 07 85 22 02 12 79 00 00      default
F5 07 85 26 02 12 79 00 00      Ka-Band SuperWide on. b2 keeps 12 (Narrow 2 and 5)
F5 07 85 22 02 12 79 02 00      MultaRadar CD on
F5 07 85 22 02 12 79 04 00      MultaRadar CT on
F5 07 85 22 02 12 79 00 02      Mesta Fusion on. Max 360c Mk II, official app
```

- On the Max 360c Mk II, MultaRadar CD is b4 `02` and CT is b4 `04`, each echoed on its own. Verified.
- The decoded writes on the Max 360c Mk II reached Ka-Band Narrow 1 to 6 (b2 bits 0 to 5). That is not the whole page. In the 2026-12-14 UI sweep the app's Band Settings page listed Ka-Band Narrow 1 to 10, and each of Narrow 7, 8, 9, and 10 was toggled under its label. Verified as app behavior. The bytes of those four writes weren't decoded on this model. On the Max 360 Mk II, Narrow 7 to 10 are b2 bit 6 and b3 bits 0 to 2, Verified. Expect the same here, Inferred. The factory b3 `79` already has bit 0 set, which fits Narrow 8 on in the sweep. b3 bits 3 to 6 (`78`) have no row on the page.
- **SuperWide hides the Narrow rows, the detector keeps the bits.** With SuperWide on, the app hides the Ka-Band Narrow rows. The SuperWide write kept b2 at `12`, so the Narrow choices are still stored. Verified. The hiding is the app's page, not the detector.

**Max 360 Mk II, six bytes.** Same layout as the Max 4 and Redline 360c. Factory `23 02 12 79 00 00`: X, K, Laser, TSR on, Ka Narrow 2, 5, and 8 on, POP, SuperWide, MultaRadar, and Mesta Fusion off. Every switch on the official app's Band Settings page was toggled under its label, and each write changed only its own bit and was echoed as written. Verified, 2026-12-16:

| Byte | Bit | Mask | App label |
|---|---|---|---|
| b0 | 0 | `01` | X-Band |
| b0 | 1 | `02` | K-Band |
| b0 | 2 | `04` | Ka-Band SuperWide |
| b0 | 3 | `08` | POP |
| b0 | 5 | `20` | Laser |
| b1 | 1 | `02` | TSR |
| b2 | 0 to 6 | `01` to `40` | Ka-Band Narrow 1 to 7 |
| b3 | 0 to 2 | `01` to `04` | Ka-Band Narrow 8 to 10 |
| b4 | 1 | `02` | MultaRadar CD |
| b4 | 2 | `04` | MultaRadar CT |
| b5 | 1 | `02` | Mesta Fusion |

```text
F5 07 85 23 02 52 79 00 00      Ka-Band Narrow 7 on (b2 bit 6)
F5 07 85 23 02 12 78 00 00      Ka-Band Narrow 8 off (b3 bit 0)
F5 07 85 23 02 12 7B 00 00      Ka-Band Narrow 9 on (b3 bit 1)
F5 07 85 23 02 12 7D 00 00      Ka-Band Narrow 10 on (b3 bit 2). Max 360 Mk II, official app
```

- The page has no K-Band Narrow rows. b3 bits 3 to 6 (`78`, on at factory) were never written. The Redline 360c shows them as K-Band Narrow 1 to 4.
- SuperWide on wrote b0 `27` and kept b2 `12`, like the Max 4 and Max 360c Mk II.

**Max 3, six bytes.** Same layout as the Max 4, plus one new switch. Owner state `22 02 7A 39 00 00`. Every switch on the official app's Band Settings page was toggled under its label, and each write changed only its own bit and was echoed as written (19 rows, 38 writes). Verified, 2026-12-16:

| Byte | Bit | Mask | App label |
|---|---|---|---|
| b0 | 0 | `01` | X-Band |
| b0 | 1 | `02` | K-Band |
| b0 | 2 | `04` | Ka-Band SuperWide |
| b0 | 3 | `08` | POP |
| b0 | 5 | `20` | Laser |
| b1 | 0 | `01` | **RDR**. New, no other Escort here has it |
| b1 | 1 | `02` | TSR |
| b2 | 0 to 6 | `01` to `40` | Ka-Band Narrow 1 to 7 |
| b3 | 0 to 1 | `01` to `02` | Ka-Band Narrow 8 to 9 |
| b4 | 1 | `02` | MultaRadar CD |
| b4 | 2 | `04` | MultaRadar CT |
| b5 | 1 | `02` | Mesta Fusion |

```text
F5 07 85 22 03 7A 39 00 00      RDR on (b1 bit 0)
F5 07 85 22 02 7A 3B 00 00      Ka-Band Narrow 9 on (b3 bit 1)
F5 07 85 26 02 7A 39 00 00      Ka-Band SuperWide on. b2 keeps 7A. Max 3, official app, 2026-12-16
```

- The page lists Laser, POP, X-Band, TSR, RDR, Ka-Band SuperWide, Ka-Band Narrow 1 to 9, K-Band, MultaRadar CD, MultaRadar CT, and Mesta Fusion. There is no Ka-Band Narrow 10 and no K-Band Narrow row. Verified.
- b3 bit 2 (Ka Narrow 10 on the other models) is not in the Max 3 mask `8F`. b3 bits 3 to 6 are in the mask but have no row and were never written. b3 read `39` (bit 6 clear), like the MaxCam 360c, where the Max 4 and Mk II models hold `79`. Verified as read. Whether that is a model default is open.
- What RDR detects or filters is open. That it is a radar band or filter is Inferred.
- MultaRadar CD and CT echoed as written, and SuperWide kept the Narrow bits, as on the Max 4. Verified.

**Max 360c, six bytes.** Same layout as the Redline 360c. Owner state `22 00 7A 79 00 00`. Each switch on the official app's Band Settings page was toggled under its label, and the detector echoed each write as written (32 writes). Verified, firmware `1.032K3.000N3.008`, 2026-12-16:

| Byte | Bit | Mask | App label |
|---|---|---|---|
| b0 | 0 | `01` | X-Band |
| b0 | 1 | `02` | K-Band |
| b0 | 2 | `04` | Ka-Band SuperWide |
| b0 | 5 | `20` | Laser |
| b1 | 1 | `02` | TSR |
| b2 | 0 to 6 | `01` to `40` | Ka-Band Narrow 1 to 7 |
| b3 | 0 to 2 | `01` to `04` | Ka-Band Narrow 8 to 10 |
| b3 | 3 to 6 | `78` | no row on this page. Write back as read |
| b4 | 1 | `02` | MultaRadar CD |

```text
F5 07 85 22 00 7A 79 00 00      owner state. Max 360c, official app, 2026-12-16
F5 07 85 22 00 3A 79 00 00      Ka-Band Narrow 7 off (b2 bit 6)
F5 07 85 22 00 7A 78 00 00      Ka-Band Narrow 8 off (b3 bit 0)
F5 07 85 22 00 7A 7D 00 00      Ka-Band Narrow 10 on (b3 bit 2)
F5 07 85 22 00 7A 79 02 00      MultaRadar CD on
```

- The page has no POP, MultaRadar CT, Mesta Fusion, K-Band Narrow, or RDR row. That matches the mask `8F 27 02 7F 7F 02 00`. Verified.
- Ka-Band Narrow 7 to 10 (b2 bit 6, b3 bits 0 to 2) are verified by label on the Max 360c. The Max 360c Mk II's Narrow 7 to 10 stay Inferred.
- b3 bits 3 to 6 (`78`) stayed set through the sweep and no row touches them. Write them back as read. An earlier session the same day wrote b3 `09`, `19`, `39`, and `79` one at a time from the official app, and the detector echoed each.

**MaxCam 360c, five bytes.** Read with `F5 01 86` on 2026-12-14: `F5 06 8C 22 02 3A 39 00`. Its supported mask is `F5 06 8F 27 02 7F 7F 06`, also five bytes. Verified.

- Compared with the `2F 02 7F 7F 06 02` mask of the Redline 360c, Max 4, and Max 360c Mk II, the MaxCam 360c mask has no b0 bit 3 (POP on the other models) and no b5 (Mesta Fusion on the other models). Verified as read.
- The layout of b0 to b4 is the Redline 360c's. Inferred. No band switch was toggled on the MaxCam 360c, so no bit has a MaxCam 360c label yet.

## Redline Ci 360c

Our own Redline Ci 360c on 2026-12-14, through a third-party iPhone client: a 21-minute drive, a parked laser test, and a 23-minute drive. Three more logs from the same client on 2026-12-15 (about 20, 18, and 2 minutes) add the mute button, lockouts the Ci made itself, and two X records at once. A later export of the third log, running a little longer, adds a lockout made with the Ci's own button. The official app's traffic with the Ci hasn't been captured yet. It speaks the same `F5` protocol as the Redline 360c: same detector characteristics, the same login order, `A9` long-form alerts, and `95` family `00` with the name `REDLINE Ci 360c`. Verified.

A laser shot in Shift mode, then a link drop. Frames from the parked laser test.

```mermaid
sequenceDiagram
    participant P as Phone
    participant D as Redline Ci 360c
    P->>D: Connect, log in (A3, A4, A5)
    D-->>P: F5 02 A3 00, then F5 02 A6 01 in the same notification
    P->>D: F5 02 84 00, read all settings
    D-->>P: F5 2B 8A ... 09 01 ..., shifter Receive
    P->>D: F5 03 83 09 02, shifter Shift
    D-->>P: F5 03 8A 09 02, once, 167 ms later
    loop About once a second
        P->>D: F5 03 A9 00 00, no speed limit
        D-->>P: F5 01 A9, no alerts
    end
    D-->>P: F5 06 A9 01 08 38 3F 00, laser, r1 08
    D-->>P: F5 06 A9 01 08 38 3F 00, the same a second later
    Note over P,D: About 1 s with no notification and no write response
    Note over P,D: iOS ends the link, CBError 6
```

### Link drops (observation)

These are observations from three runs. The cause is open.

- **Every Ci session ended in a drop**, iOS CBError 6 ("The connection has timed out unexpectedly"). 27 drops in 21 minutes, 12 in 5.8 minutes, and 30 in 22.6 minutes. Median sessions were 34.4, 17.7, and 19.7 s. The shortest was 1.1 s and the longest 409.8 s. Typical sessions lasted about 15 to 60 s, and many were shorter. Verified.
- **About 1 s of silence first.** Notifications and write responses stopped 0.4 to 2.2 s before iOS ended the link, about 1 s in most cases (for example a last notification 0.94 s before the drop). Verified.
- **Parked too.** 12 drops came while parked, with no alert, no speed limit (`A9 00 00`), and the phone app in the background. So motion, laser, and a limit value are not needed for a drop. Verified.
- Drops came at every stage: during the settings reads, in steady state, during laser, and right after a keypad menu visit. No one client frame lined up with them. Verified.
- The first reconnect after a drop sometimes failed with CBError 15 ("Failed to encrypt the connection"), 4 times in all. The next try worked without pairing again. Verified.
- **2026-12-15.** The first log had 7 drops in about 20 minutes: 4 in its first 1.5 minutes, then sessions of 674, 113, and 169 s. 674 s is the longest Ci session seen so far. The second log had 56 drops in 18 minutes, about 3 a minute, median session 5.2 s. The third had 6 drops in under 2 minutes. All were CBError 6. No CBError 15 this time. Verified.
- That the Ci's radio or firmware stalls and iOS's short supervision timeout then ends the link is one reading. Inferred. A capture of the official app on the same Ci would tell whether the drops follow the Ci or the client.
- **2026-12-16, a 10 minute drive.** 24 drops, all CBError 6, 14 with the app in the foreground and 10 in the background. 9 came within 5 s of connecting, 2 of them during setup. 4 connects failed with CBError 15. Verified, a third-party iPhone client's log.
- **The silence before a drop is short.** The Ci's notifications normally came a median 613 ms apart (90% within 1051 ms). Before each drop they just stopped, and the shortest silence before a drop was 738 ms. Write responses over 200 ms rose from 7.9% to 18.4% in the last 3 s before drops. Verified from the same log. A link supervision timeout of about 0.75 to 1 s, set by the Ci, fits that. Inferred. Apple recommends 2 to 6 s, and an iOS app can't change it.
- **The client's writes didn't explain it.** 645 writes, all with response, one at a time. The `A9` speed reply was the last write before 18 of 24 drops, which matches its 63% share of all writes. Verified.
- **What a client must do about it.** A frame that is queued, or written but not yet answered, when the link drops is lost. One lockout `80` sat behind an unanswered write and never went out, while the client had already told the driver it was saved. Verified, 2026-12-16. Keep a pending lockout or unlock across the drop, send it again after the reconnect only if the same signal is live, and give up after a set time. Inferred.

### Doubled replies (observation)

On the morning drive the Ci sent every query reply twice, 30 to 300 ms apart, in separate notifications. 396 `82` requests got 792 `8B` replies, and `95`, `92`, `8A`, `8C`, and the rest were doubled the same way. `A9` speed replies were not. Verified. In the two later runs every reply came once (145 `8B` for 145 `82`). Verified. Why it happened is open. A client that counts replies, or treats the reply after an `83` write as its confirmation, must allow for a second copy.

```text
F5 06 8B 01 00 01 05 06
F5 06 8B 01 00 01 05 06      +0.08 s, the same reply again. Redline Ci 360c
```

### Locked-out signals

- A K we had locked out on the Ci kept coming as records with band byte bit 5 clear, before and after an "Unlock?" prompt on the Ci's keypad, so no unlock was stored. Verified. The prompt itself fell in a link drop, so whether BLE marks it is open. See Band byte r2.
- **Unlock with the Ci's own button, 2026-12-15.** A K at 24.070 GHz came locked out. Two mute button presses 0.78 s apart each sent `80 01`. After the first nothing changed. 0.30 s after the second the record came back with bit 5 set and its arrow bits back. Status stayed `0B`. The phone sent only its once-a-second `A9` speed frame in that time, no `80`, `81`, or `9E`. Verified, 1 of 1. This fits the manual's "Unlock?" then a second press. The "Unlock?" step itself sends nothing but the `80 01`. Verified.

```text
F5 06 A9 06 3C 09 00 09    locked out
F5 02 80 01                +0.65 s, first press
F5 06 A9 06 3C 09 00 04    +1.05 s, still locked out
F5 02 80 01                +1.44 s, second press
F5 06 A9 06 3C 29 40 0D    +1.74 s, bit 5 set: unlocked, rear arrow
F5 02 99 0B                +1.80 s, status unchanged
```

- **Lock with the Ci's own button, 2026-12-15.** With K 24.102 GHz live and K 24.174 GHz locked out in the same `A9`, two mute button presses 0.57 s apart each sent `80 01`. 4.22 s after the second, the first record (24.102) lost bit 5 and its arrow bits. Status stayed `0F`, since an earlier press had muted. The phone sent only its once-a-second `A9` speed frame. Verified, 1 of 1. The record that changed was the first unlocked one, as with the Redline 360c's `80`.

```text
F5 0B A9 26 3C 29 40 06 6E 3C 09 00 0D    24.102 live, 24.174 locked
F5 02 80 01                               +0.10 s, first press
F5 02 80 01                               +0.67 s, second press
F5 0B A9 26 3C 09 00 05 6E 3C 09 00 00    +4.89 s, 24.102 locked out
```

- **Compared with the Redline 360c.** There the phone sent `80` or `81` and no button frame came (see `80` Lock out, `81` Unlock). Here the button frame came and the phone sent nothing. Both show the result only as band byte bit 5 changing in the next record. Verified.
- **The Ci locks out signals by itself.** A K at 24.247 GHz came live and was locked out 5.4 s later. No button frame came, and the phone sent only reads and its `A9` speed frame. Verified, 1 of 1. The pattern matches the Redline 360c in 0.10.12: band byte `29` live, `09` locked out, and the arrow bits cleared. Verified. That the Ci did it because it had learned a repeat false alert is Inferred.

```text
F5 06 A9 37 3D 29 40 00    live, rear arrow
F5 06 A9 37 3D 09 00 0A    +0.93 s, locked out by the Ci, no phone write
```

- **Locked out on first sight, live later.** A K at 24.089 GHz first showed already locked out (`19 3C 09 01 00`), on a link that had been up for several minutes, with no press or phone write that could have locked it. Verified. So the lockout was stored before that log. Inferred. 61 s later, after the car had moved, the same frequency came back live (`19 3C 29 22 00`) with no unlock, for 28 records. Verified. That the Ci's lockouts are tied to a place is Inferred, as its manual's GPS filtering suggests.
- On the second drive, locked-out K records from six frequencies (24.095 to 24.147 GHz) started 1.05 s after the sensitivity went from Auto to Highway on the keypad, with none in the 30 s before. Verified for the timing. The car was also closing on the sources then, so whether the sensitivity change caused it is open.

### Two X records (observation)

On 2026-12-15 the Ci sent two X records and a locked-out K in one frame, in seven frames in a row over about 6 s. Verified.

```text
F5 10 A9 0F 52 20 23 00 1D 52 20 20 00 6E 3C 09 00 0A
         0F 52 20 23 00                                  X 10511 MHz, bit 5 set, r3 23: arrow 1, front 3
                        1D 52 20 20 00                   X 10525 MHz, arrow 1, front 0
                                       6E 3C 09 00 0A    K 24174 MHz, bit 5 clear: locked out, rear 10
```

- Both X records had arrow 1 (front, per public notes, Inferred), front strength 0 to 6, and r4 `00`. Verified. 10525 came alone a second earlier (`F5 06 A9 1D 52 20 23 00`) and stayed after 10511 ended, for 3 s more. Verified.
- The two are 14 MHz apart. Why the Ci sent two X records is open, question 150.

## Common client mistakes

Each of these was found in a real third-party client in 2026-12. The fix is on this page.

- **Sending `80` for a signal that isn't the first live record.** It locks out the first record with bit 5 set, whatever your client meant. See `80` Lock out, `81` Unlock.
- **Offering "lock out" on a record with bit 5 clear.** The detector already has it locked out. Offer unlock instead.
- **Matching a saved lockout to a live signal by exact frequency.** The same X read 10522 to 10525 MHz within seconds. Use a tolerance. See Frequency under Alert records.
- **Telling the driver it's stored in the detector when the frame was only queued.** No reply comes. Only band byte bit 5 proves it, and a link drop can lose the frame. See Link drops under Redline Ci 360c.
- **Hard-coding GATT handles across Escort models.** The Max 360c has the account and extra characteristics one handle lower than the Redline 360c and Max 360c Mk II. Discover every characteristic by UUID.
- **Treating a Ci link drop as the end of the session.** The Ci drops often and comes back within seconds. Keep alerts and pending commands across it.

## Dash cam (MaxCam 360c)

Dash cam control over BLE is in scope. Video transfer over Wi-Fi is not.

- The `MAXcam360` advert carries a second service, `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`. Verified.
- An earlier third-party session didn't find it after connecting. The official app's full discovery on 2026-12-14 did: `b5e22df7` (write) and `b5e22df8` (notify), the same characteristics as on the Escort M2. Verified.
- **It carries the M2's `AA 55` camera channel.** The official app turned on notifications on `df8` and wrote `AA 55` frames to `df7`. Each reply came back on `df8` in the M2 framing: header `AA 55`, 16-bit little-endian length of `cmd` plus data, `cmd`, data, a 16-bit little-endian byte sum of `cmd` plus data, and `BB 66`. All six replies checked. See [`M2.md`](M2.md). Verified.
- Commands the official app sent at connect, all with no data: `06`, `15`, `17`, `16`, `1F`. Then `07` (read all settings) about 1 minute 40 s later. Verified.
- `06` reply: `AA 55 05 00 06 01 02 04 05 12 00 BB 66`. The M2 sent `01 02 04` with a length of 4. Meaning open on both.
- `15`, `16`, `17` replies: Wi-Fi details, out of scope as on the M2. Not reproduced.
- `1F` reply: 26 bytes of data, not the M2's ASCII version string. What it holds I don't know yet.
- `07` reply: 21 pairs of 16-bit id and 16-bit value, 85 bytes of body over five notifications, the same layout as the M2. Ids `01 02 03 05 06 0B 0D 0E 0F 11 12 14 15 16 17 18 1A 1D 21 24 26`. Verified. Compared with the M2's settings table, `01`, `0D`, `15`, `1D`, and `26` are new, and the M2's `09`, `0C`, `19`, `22`, and `25` are missing. Names for the MaxCam 360c camera settings I don't know yet. The M2 names are a lead only.
- No camera setting was written. Don't write one from a client until a capture shows the official app doing it.
- Camera controls such as emergency clip and microphone are Inferred from the manual.

## Quirks

- **MaxCam 360c speed requests.** After the login the MaxCam 360c asks for speed data (`A6 01`, `A7`). A client that doesn't answer gets dropped about every 3 minutes. Verified. The official app pushes `A9`, `AA`, and `AB` instead. Sending those may keep the link up. Inferred.
- The MaxCam 360c drops the link after about 2 minutes with no login. Verified.
- **Redline Ci 360c.** Replies were doubled on one drive and single on two others, and every session so far ended in a CBError 6 drop. See Redline Ci 360c.
- On the detector: hold MRK and MUTE at power-on to show serial and version. Hold MRK and BRT to restore defaults. Inferred, from the manual.

Escort, Redline 360c, Redline Ci 360c, Max 360c Mk II, MaxCam 360c, Max 4, M2, and Drive Smarter are trademarks of their owners. Not affiliated with or endorsed by Escort or Cedar Electronics.
