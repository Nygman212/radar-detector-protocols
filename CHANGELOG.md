# Changelog

All notable changes to this repository. Dates are UTC.

## 0.11.11 (2026-12-17)

Uniden R8W with several signals at once.

- `uniden/PROTOCOL.md`: R8W packets with two K, K and Ka, and laser, Ka, and K, with and without jammers. The R8W orders slots laser, Ka, K. A LASER record's field 4 copies the other records when it shares a packet. Laser Gun ID on and off sent the same record. Verified.
- `CLIENT-GUIDE.md`: slot order is per model, the R8W matches Escort and Cobra.

## 0.11.10 (2026-12-17)

Several signals at once: the short `82` alert list, Uniden mixed-band slots, and client rules.

- `escort/PROTOCOL.md`: `82` frames with two and three records, Verified. Each frame is the full list of active signals in band order laser, Ka, K, and two signals in one band each get a record. Shared question 6 closed.
- `cobra/PROTOCOL.md`: the same for the Cobra short form, with a laser, Ka, and K frame.
- `uniden/PROTOCOL.md`: R9W packets with K and Ka in different slots. Every slot carries its own band, slot order is not band priority, and each packet is the full list. Verified.
- `CLIENT-GUIDE.md`: a "Several signals at once" section for every brand.

## 0.11.9 (2026-12-17)

Laser gun tables for the ALP and the TMG.

- `alp/PROTOCOL.md`: the full gun ID table, names as the official ALP Connect app shows them. Names Verified. Six IDs also Verified from the ALP, all matching the app.
- `tmg/PROTOCOL.md`: laser alert frames (`AA gg ~gg`, bit 7 rear, clear `AA 40 BF` or `AA C0 3F`) and the gun ID table `50` to `71`. Inferred, not captured yet. Question 160 reworded.

## 0.11.8 (2026-12-17)

Cobra RAD 480i and DualPro 360 added. Cobra laser text corrected. Uniden laser gun table added.

- `cobra/`: the RAD 480i (`ESCD5`, pairing required, its own `A1`, 15 settings, four markers) and the DualPro 360 (Escort 360 class, `A9` alerts, Cobra service, family byte `02`, 18 settings). Model tables, `COVERAGE.md`, `README.md`, both `opcodes.yaml` files, `CLIENT-GUIDE.md`, `CONCEPTS.md`, and 33 new test vectors.
- The RAD 490i and RAD 480i laser rate field is a fixed `00 01` (128), not the gun's pulse rate. The RAD 490i part is Inferred. Laser strength on the RAD 490i, RAD 480i, and DualPro 360 is a fixed value, so show laser as present or absent.
- `uniden/PROTOCOL.md`: the laser gun table. Field 5 of a LASER record is a number from 0 to 19 and one table of names covers every model. Names Verified, and `1`, `2`, and `16` Verified from a detector. A client matches the number and shows the raw number for anything else. Question 70 closed.

## 0.11.7 (2026-12-16)

Protocol pages describe behavior, not test procedure. No byte value or claim changed.

- `alp/PROTOCOL.md` rewritten as a protocol reference. Shot numbers, shot and frame counts, session lengths, medians, and tester button order are gone. Kept: the gun ID table, every example frame, every Verified and Inferred tag, and the timings a client needs (2 s keepalive, report rates, reply delays, the 0.42 s largest gap in a laser event).
- Test narration trimmed in the Escort, Uniden, Radenso DS1, and TMG pages and in `CLIENT-GUIDE.md`.
- `CONTRIBUTING.md` has the rule next to the "no clock times" rule.

## 0.11.6 (2026-12-16)

The Escort Max 360c (the original Wi-Fi model, name `ESCORT MAX 360c`, model `MAX360C`, firmware `1.032K3.000N3.008`, shown as `V 3.008` in the official app) from our own unit and the official Android app, 2026-12-16. It was listed as untested. It is not the Max 360c Mk II and not the Max 360 Mk II. Swept at the owner's settings, not factory.

- Identity and GATT: `95` reply `Max 360c`, `92` reply with no `00`, Device Information with no PnP ID. The nine detector characteristics have the same UUIDs as the Redline 360c and Max 360c Mk II, but from `...ded` on every handle is one lower. A client must find them by UUID. A read of `...dee` returns ATT error `0x80`, so don't read it. ATT MTU 517. Verified.
- Pairing and login: pre-login step like the Redline 360c and Max 360c Mk II, bytes withheld. The first account write is refused with ATT error `05`. Pairing was LE Legacy Just Works because the phone didn't ask for Secure Connections, and the detector's own response had the SC bit. Whether it does SC when asked is question 180. Login order matches the Max 360c Mk II. Verified.
- Settings: 22 pairs in the dump, the Redline 360c's 21 plus `2A` K Notch Filter (`00` Off, `01` On), no K filter group (`D1` gets `F0`), and Meter Mode `06` without `02`. Every setting written from the app and echoed, 171 of 171 counting band and marker writes. A one-pair `8A` can arrive with no phone write, so merge it. Verified.
- Band block: six bytes, mask `27 02 7F 7F 02 00` (no POP, one MultaRadar bit, no Mesta Fusion), Ka Narrow 1 to 10 verified by label, b3 bits 3 to 6 have no row and are written back as read. Verified.
- Alerts: `A9` long form. Ka and K came with arrow 2, the rear, in every K record and 53 of 55 Ka records, and every shot was fired from the rear. Front and side were not fired (question 182). The two K frequencies, 24114 and 24150 MHz, came from two different radar guns. Verified as bytes.
- Laser: `00 00 38 5F 20` for an LTI 20/20 and a ProLaser 3, no gun ID. The record's arrow value is fixed at 2 while the unit lights all arrows, so show laser with no direction. Verified.
- Mute: `9E 01` mutes, `9E 00` is echoed and ignored, and the button sends `80 01` and then `99 07`. Status returns to `03` about 9 s after the last record. An empty `99 03 A9` came about every 25 s after alerts. Verified.
- New questions 180 to 182. Question 8 no longer lists the Max 360c.
- `README.md`, `COVERAGE.md` (new Escort column, test vector counts brought up to date), `CONCEPTS.md`, `CLIENT-GUIDE.md`, `escort/opcodes.yaml`, 28 new frames and 4 new client frames in `test-vectors/escort.yaml`. The Escort client now also refuses `ESCORT MAX 360c`, which needs the withheld pre-login step.

## 0.11.5 (2026-12-16)

Max 3 text rewritten for client builders. No byte values changed.

- Max 3 laser: a laser record is laser whatever r0 and r1 hold (`00 00` or `7F 01`). Never read them as a gun ID.
- Max 3 empty `99 03 82`: no alerts and mute off. Handle it like any status frame.
- Max 3 `AD 02`: sent by the official app, no reply, a client does not need it.
- Removed the guesses about why, and open questions 175 to 178. Numbers stay fixed.

## 0.11.4 (2026-12-16)

The Escort Max 3 (no arrows, firmware `2.038V1.024`, shown as `V 2.038` in the official app) from our own unit and the official Android app, 2026-12-16. It was not listed before. It was swept at the owner's settings, not factory.

- Fixed: the Escort model table's last three columns were under the wrong headers since 0.11.3. The Max 360 Mk II cells sat under Max 4, the Max 4 cells under MaxCam 360c, and the MaxCam 360c cells under Max 360 Mk II. Every cell was checked against the per-model captures and moved back. No byte values changed.
- Corrected: the Max 360 Mk II's `1.0` is Software Revision (`0x2A28`), not Firmware Revision.
- Identity and GATT: name `MAX 3`, Device Information `MAX3` and `ESCORT Inc.`, the same three characteristics and TI PnP ID as the Max 360 Mk II, so no pre-login step. LE Legacy pairing. One `A1` per session, no re-challenge. The part of `92` before the letter is the firmware the app shows. Verified.
- Settings: 18 pairs in the dump. Max 4 numbers for the nine settings the app shows, all written and echoed. No Standard Plus in Audio Tones, no Interface Mode, no K Notch Filter, no K filter group, no arrow or speed limit settings. Verified.
- Band block: full six-byte map. New RDR switch at b1 bit 0, Ka Narrow 1 to 9 only, and an `8F` mask that matches the app page on both points. Verified. What RDR does is open.
- Alerts: short form `82`, Ka, K, and laser, with no direction at all. Strength 0 to 31. Laser records are `00 00` or `7F 01`, never a gun ID. Verified.
- Mute: `9E 01` mutes, `9E 00` is echoed and ignored, and the button sends `80 01`. A mute carried over to a lower band alert. Verified for these cases.
- New questions 172 to 174 and 179, and a lead on 35.
- `README.md`, `COVERAGE.md` (new Escort column, test vector counts brought up to date), `CONCEPTS.md`, `CLIENT-GUIDE.md`, `escort/opcodes.yaml`, 24 new frames and 4 new client frames in `test-vectors/escort.yaml`, and an `rdr` flag in the Escort decoder's band block bits.

## 0.11.3 (2026-12-16)

The Escort Max 360 Mk II (non-Wi-Fi, model `EM362`, firmware `2.066X4.1965`) from our own unit and the official Android app, 2026-12-16. It was listed as untested.

- Identity and GATT: name `MAX 360 MKII`, Device Information `EM362` and `ESCORT Inc.`, three characteristics in the detector service and no account characteristics, so no pre-login step. ATT MTU 23, so long frames arrive in pieces. LE Legacy pairing, where the 360c models use Secure Connections. Verified.
- Settings: same numbers and allowed lists as the Max 360c Mk II. All 233 writes echoed. Factory defaults for every setting, the K filter group, markers, and the band block, with the factory `8A` dump. Verified.
- Band block: full six-byte map with the app's labels, Ka Narrow 1 to 7 in b2 and 8 to 10 in b3. No K-Band Narrow rows on its page. Verified.
- Alerts: Ka, K, and laser. Arrow codes in r3 fit 1 front, 2 rear, 3 side (Inferred). Laser records are `00 00 38 5F 20` with no gun ID and no direction. Verified.
- Mute: `9E 01` mutes and `9E 00` is echoed and ignored, like the Redline 360c. The top button sends `80 01`. Verified.
- Lockout: `80` with no GPS fix was refused with `F5 02 84 01`, 1 of 1. New message `84` in the reference. A successful lockout is still open.
- Corrected, Max 360c Mk II: the page said the app shows six Ka Narrow switches. The 2026-12-14 UI sweep narration shows the Band Settings page listed Ka-Band Narrow 1 to 10 and each of Narrow 7 to 10 was toggled under its label. The decoded writes reached Narrow 1 to 6 only, so the bytes of 7 to 10 on that model are Inferred from the Max 360 Mk II. New question 171.
- New questions 168 to 171, and a lead on question 22. Question 8 no longer lists the Max 360 Mk II.
- `README.md`, `COVERAGE.md` (new Escort column), `CONCEPTS.md`, `CLIENT-GUIDE.md`, `escort/opcodes.yaml`, and 13 new test vectors in `test-vectors/escort.yaml`.

## 0.11.2 (2026-12-16)

A documentation pass. The docs now give the capture date and the firmware or app version, not the time of day, because developers need what we know and not when we captured it. No byte values, tables, or test vector data changed.

- Removed clock times of our sessions from every page, the changelog, and the `source:` labels in the test vectors. Where a time anchored evidence it now names the date and the firmware or app version.
- Kept durations and protocol timing, like acks in about 60 ms and resend intervals. Trace excerpts that had a clock column now show seconds from the first line.
- TMG page: now says plainly that it is partial, early captures from one CPU with no heads connected, and lists what is verified so far.
- `CONTRIBUTING.md`: new style rule, give the capture date and the firmware or app version, not the time of day.

## 0.11.1 (2026-12-16)

A pass over the repo against bugs found in three third-party clients on 2026-12-16 (a dash display, an Android app, and an iPhone app), each with a Radenso DS1, a Valentine One Gen1, or a Redline Ci 360c. For each bug we checked whether the fact a developer needed was missing, unclear, hard to find, or wrong here, and fixed the page. New facts come from the Gen1 capture already on disk and from the iPhone client's raw logs of our DS1 and our Ci on a drive.

- Radenso DS1, corrected: mute writes are not always silent. The iPhone client got `RDrespACK` and then `RDrptMUTE:<arg>=1` on Response after 3 of 3 mute and unmute writes. The display earlier the same day got none. Verified. Question 166 asks why. Lockout and setting writes still got no reply.
- Radenso DS1: an unbonded DS1 refuses the first notify write with ATT error 15 and drops the link 4 ms later, 4 times in 9 s. Verified. Clients should show connected only once alerts can flow.
- Radenso DS1: the laser record is now in the test vectors, `1,00,LASER,5,0,00.0000,0,1&0&0&0`. Field 5 is no gun number. A K read 24.150, 24.151, and 24.152 GHz in one alert. Verified. New guidance: build the lockout code from the live slot, check field 7 before every mute from every source, never send a mute with a lockout, and check the DS1's own GPS fix. Alerts notified to the iPhone client, up to 14 a second, a lead on question 83.
- Valentine One Gen1: new section, Starting alert data. The Gen1 answered `infV1Busy` and dropped three `reqStartAlertData` requests, and only a fourth started the rows. Verified. Resend until the first `43`. Also: an empty table is the all clear, display band bits are the union of every alert (K and Ka lit together for K plus Ka rows, Verified), nothing but busy frames and empty tables shows during a mode change, tell Gen1 from Gen2 by `respVersion`, and match `V1C-LE-` by name. Question 167 asks whether a Gen1 answers the volume request.
- Valentine One Gen2 page: `reqStartAlertData` resend rule, `reqChangeMode` payloads mean K on and K off in Euro, aux1 is `00` on a Gen1, photo type bits ignored below 4.1037, and the busy quirk said "retry once", now "resend until the reply comes".
- Escort: the Ci's X read 10524, 10522, and 10525 MHz within 11 s, so match lockouts with a tolerance. Offer unlock, never lock, on a record with bit 5 clear. Ci drive with 24 link drops in 10 minutes: the shortest silence before a drop was 738 ms against a normal 613 ms median gap, which fits a short supervision timeout (Inferred). A lockout frame queued behind an unanswered write was lost in a drop. Verified.
- New "Common client mistakes" sections on the DS1, Valentine One Gen1, and Escort pages. `CLIENT-GUIDE.md`: new sections Connected isn't ready and Matching a lockout to a live signal, plus lines on link drops, DS1 mute and lockout, DS1 laser, Valentine One band bits, and empty tables.
- `opcodes.yaml` for the DS1, `CONCEPTS.md`, `COVERAGE.md`, and `README.md`: the DS1 reply lines brought up to date. 4 new DS1 test vectors (laser, `RDrespACK`, `RDrptMUTE:1=1`, `RDrptMUTE:0=1`), exact strings from the log.

## 0.11.0 (2026-12-16)

Three of our own devices on 2026-12-16, parked: the Radenso DS1 (an Android HCI snoop log of Radenso's app, then a third-party display's logs), a Valentine One Gen1 through a V1connection LE module (an Android HCI snoop log of V1connection), and a TMG laser jammer (an Android HCI snoop log of TMG Defender Lite).

- Radenso DS1: `BTreqMMEM:1,<f>` and `:0,<f>` lock out and unlock K and Ka. Verified, 4 clean lock and unlock cycles on K plus 2 more K lockouts, and 2 cycles on Ka. `<f>` is alert field 5 with the dot removed and the last digit dropped. A 1 MHz mismatch was accepted. Without a GPS fix the DS1 ignores the command, and its own double press is two single presses. Stored lockouts survive a power cycle and apply again once the fix returns.
- Radenso DS1: alert field 7 states Verified: `1` audible, `2` muted, `3` locked out, `4` auto lockout. A button lockout applies on the next pass. A mute sent to a locked-out slot is kept and shows as `2` after the unlock.
- Radenso DS1: no reply text to `BTreqMUTE`, `BTreqMMEM`, or `BTreqSETC`, with Response subscribed. Timing on a 1 s poll: mute within 3 s, unmute about 2 s, lockout 2 to 4 s, unlock 3 to 6 s.
- Radenso DS1: radar alert text. Band `KA` in capitals, direction always `0` (no arrows), strength `5` or `4`. Telemetry with a GPS fix, status `C`.
- Radenso DS1: first `BTreqSETC` write Verified, `69=1` (lockout bands all). Ka lockouts worked after it. Settings 1 byte 0 (`0` Auto, `1` Custom) Verified from a menu change. The Settings table now has a Status column.
- Radenso DS1: Radenso's app got alert notifications about five a second. A third-party display using the same subscribe order got none. Question 83 narrowed.
- New page, `valentine-one/GEN1.md`: the Valentine One Gen1 (V3.8945) through a V1connection LE module. Laser shows only in display data, never in the alert table. Idle mode letters `A`, `l`, `L`, `U`, `u`, `C`, `c`. aux0 bit 4 Euro, bit 5 custom sweeps, bit 3 clear while the main display is off. `reqChangeMode` `01` and `02` mean K on and K off in Euro. User byte 2 bit 1 is the region. Alert rows addressed to the app, not broadcast. `reqMuteOn` not echoed. V1connection's unmute sends `reqMuteOn`, and its profile write starts with `reqFactoryDefault` (`14`). The module advertises `V1C-LE-` and four hex digits.
- New page, `tmg/PROTOCOL.md`, early and partial: a laser jammer on classic Bluetooth with the Serial Port Profile. Name `LD`, PIN `1234`, RFCOMM channel 1, the firmware banner, the `C` heartbeat, and the app's `JMTR#`, `JMTW#`, `SLTW#`, and `AA` button frames. The control unit ignored every command, with no heads connected and its update light blinking.
- `opcodes.yaml` for the DS1 and Valentine One brought up to date, and a new one for the TMG.
- Test vectors: 8 DS1 values and 7 DS1 commands, and 10 Valentine One Gen1 frames, exact strings from the captures. `clients/radenso-ds1/decoder.py` decodes byte 69 as `lockout_bands`.
- `README.md`, `CONCEPTS.md`, `CLIENT-GUIDE.md`, `COVERAGE.md`, and the docs site nav cover the new pages. The DS1 lines that said every command gets `RDrespACK` are fixed.
- `OPEN-QUESTIONS.md`: 84, 87, and 88 answered. 83, 91, and 103 narrowed. New: 153 to 155 and 164 (DS1), 156 to 158 and 165 (Valentine One Gen1), and 159 to 163 (TMG).

## 0.10.15 (2026-12-15)

- New page, `CLIENT-GUIDE.md`, "Building a client: behavior that the byte tables do not tell you". Linked from the README and the docs site. Grouped by connecting, mute, lockout, alerts, settings, and test method. Each line is tagged Verified or Inferred with its evidence.
- Redline Ci 360c lockout with its own button: two presses 0.57 s apart, and 4.22 s after the second the first unlocked record (K 24.102 GHz) lost bit 5. The phone sent only `A9` speed frames. Verified, 1 of 1, from a later export of the third 2026-12-15 log.
- Band byte bit 6 on a real signal: the Ci sent band byte `61` at 24.076, 24.086, and 24.156 GHz, 121 records on 2026-12-15. Verified as bytes. MultaRadar CD stays Inferred. Open question 2 updated.
- New parser guard: the Ci sent an `AE` body inside an `A9` frame, 4 times. Skip any `A9` record whose r0 or r1 has bit 7 set.
- Stale lines fixed. The Escort Lockout section said `80` and `81` were Inferred on the Redline 360c, Verified since 0.10.12. Band byte bit 5 said it was only ever seen set on the Redline 360c. The Uniden page said `BTreqMMEM` was Inferred on the R4W and R8, and that the R8 lockout reply was open, both Verified in 0.10.12. The R4W lockout notes called the mute field "field 8" where the table says field 7.
- `COVERAGE.md`: Uniden lockout Verified on the R4W and R8, Escort lockout Verified on the Redline 360c, Ci own-button mute Verified, and Ci photo radar bit seen. README detector rows brought up to date.
- `CAPTURING.md`: new section, Logging a session with marks.

## 0.10.14 (2026-12-15)

Our Redline Ci 360c on 2026-12-15, three logs from a third-party iPhone client that records every raw detector frame. Every claim below was checked against the raw notification hex.

- Redline Ci 360c mute button: each press sends `F5 02 80 01`, 6 of 6. On a live alert, `99` went `0B` to `0F` 3 and 22 ms later, and the phone sent no mute frame. Verified, 2 of 2. A press with no alert changed nothing, 2 of 2. Status went back to `0B` 7.3 s and 22.6 s after the alerts cleared, and held through a 12.6 s all clear. With alerts live at 2.6 to 6.6 mph, status stayed `0B`, so no low speed mute showed in `99`. Verified.
- Redline Ci 360c own-button unlock: two presses on a locked-out K at 24.070 GHz, and 0.30 s after the second the record got bit 5 back. Status stayed `0B` and the phone sent no `80`, `81`, or `9E`. Verified, 1 of 1. The Redline 360c in 0.10.12 was the other way round: the phone sent `80` or `81` and no button frame came.
- The Ci locked out a K at 24.247 GHz by itself, 5.4 s after it first showed, with no button frame and no phone write. Band byte `29` to `09` and arrow bits cleared, the same pattern as the Redline 360c in 0.10.12. Verified. The reason (a learned repeat false alert) is Inferred.
- A K at 24.089 GHz showed up already locked out, then came back live 61 s later after the car had moved, with no unlock. Verified. Lockouts tied to a place is Inferred.
- New subsection, Two X records: X 10511 and 10525 MHz in one `A9`, both arrow 1, with a locked-out K, seven frames in a row. Raw hex on the page. Verified. Why two is open.
- Keypad sensitivity cycle Highway round to Highway pushed `8A 01 00`, `01`, `06`, `05`, with only one `80 01` before the first push. Verified. Names for `01` and `06` stay Inferred.
- Link drops: 7 in about 20 minutes on the first log, including a 674 s session, the longest so far, and 56 in 18 minutes on the second. All CBError 6. Verified.
- 3 new frames in `test-vectors/escort.yaml`, exact strings from the logs. `COVERAGE.md` counts brought up to date (client frames had read 39, the file has 41).
- `OPEN-QUESTIONS.md`: new 150 (two X records), 151 (names for sensitivity `01` and `06` on the Ci), and 152 (what ends a mute from the Ci's button). Leads on 127 and 148.

## 0.10.13 (2026-12-15)

Our R8W (UI firmware 144) on 2026-12-15. The official Android app with an HCI snoop log re-walked the rows the first R8W sweep missed. Every narrated change was matched to its write and the byte that changed in the Settings 1 notification.

- New section, R8W re-sweep. Written and Verified on the R8W: City Mode (1), Auto City Mode Speed (5), Speed Unit (68), X, K, and Ka Band (15 to 17), K POP, MRCD, Gatso, Ka POP (28 to 31), K and Ka Band Filter and TSF (32 to 34), Ka Frequency Voice (14), Rear K, Ka, and X Band Balance (177 to 179, bytes 193 to 195, every value), K Block1 and 3 mode (141, 149, bytes 141, 153), and K Block1 to 3 direction (142, 146, 150, bytes 142, 148, 154). Same indices, bytes, and codes as the R4 and R8. No differences.
- 92 `BTreqSETC` writes and 88 timed notes. All 88 notes matched a write within -0.2 to +0.7 s. All 92 writes got `RDrespACK` (+35 to +101 ms), Settings 1 (+143 to +212 ms), then `BTdnSDSTR:1` (+221 to +342 ms). No `RDrptSETC`. The four writes with no note were index 0.
- Side effects, Verified: City Mode City lowered six K filter modes to Level 0.5 and 1.0, as on the R8, and Advanced put them back. Speed Unit km/h converted bytes 5, 11, 87, and also byte 90 (Limit Speed 100 to 160). mph put all four back.
- Restore check: the last Settings 1 notification matched the read at connect in all 240 bytes.
- `clients/uniden/decoder.py`: the R8W view now decodes bytes 5, 15 to 17, 28 to 34, 68, and 193 to 195.
- `opcodes.yaml`: the R8W is listed on the rows above. Settings map rows added to `uniden/PROTOCOL.md`.
- 3 Settings 1 values, 4 client frames, and 21 index rows in `test-vectors/uniden.yaml`, exact strings from the capture.
- `OPEN-QUESTIONS.md`: 105 narrowed. Still open on the R8W: K Block2 Filter Operate Mode, Auto Mute Memory, Limit Speed, Backlight, GMT, DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test, Laser Gun ID, and Laser Gun ID Voice. New lead on 133: index 0 was written `0` before the Basic rows and `1` before the Expert rows.

## 0.10.12 (2026-12-15)

Our Redline 360c, R8, and R4W on 2026-12-15, outdoors, with the Bench Logger app on an Android phone (Bluetooth log of the official apps).

- Escort `80` lock out and `81` unlock are now Verified on the Redline 360c: four official-app frames, no reply frame, and the alert record's band byte loses or regains bit 5 in the same second. A lockout survives the signal going away. With two signals showing, a lock out changed one of them. Two test vectors added.
- Uniden: new section, Lockouts on the R8 and R4W. The R8 refuses `BTreqMMEM` without a GPS fix (4 of 4) and accepts it with one. The R4W answers `BTdnSDEND`. Lockouts with the R4W's own button show only as alert field 8 changing `6` to `3` to `6`.
- New questions 148 and 149: the Redline 360c's and the R8's own-button lockouts. The logs ended before those rounds.

## 0.10.11 (2026-12-15)

Our R8 (UI firmware 145) on 2026-12-15, after the laser jammers were reseated. The official Android app with an HCI snoop log walked the Laser rows, then X and K Band Sensitivity. Every narrated change was matched to its write and the byte that changed in the Settings 1 notification.

- New section, Laser jammer settings on the R8. With the jammers reseated the R8 read Laser TP On at connect and the app showed the Laser rows. Laser TP Mode (21), Laser TP1 to TP6 Setting (22 to 27, all five values on all six), Laser Gun ID Voice (138), Power Button Rx Mode (174, byte 190), and Any Button Rx Mode (175, byte 191) use the same indices, bytes, and codes as the R4 and R8W. 43 of 43 writes. No differences and no side effects. Verified.
- X Band Sensitivity is index 2 and K Band Sensitivity index 3, with the Ka codes, `0` 30% to `7` 100%. X got every value. K got 30% to 90%, because its last two writes came after the snoop log ended. Verified on the R8.
- 57 `BTreqSETC` writes and 59 timed notes. All 57 writes matched a note within 1 s, and all 57 got `RDrespACK` (+26 to +92 ms), Settings 1 (+148 to +218 ms), then `RDrptSETC:1` (+227 to +283 ms). The two notes left over are K Band Sensitivity 100% and 70%, after the log ended.
- Restore check: the last Settings 1 notification matched the read at connect in every byte except byte 3 (K Band Sensitivity 90%, from the last captured write). Every Laser row went back, with Laser TP On and Constant Mode.
- With the jammers reseated, module versions field 7 read `124` (it read `999` unplugged), byte 20 `01`, and byte 18 `ff`. Seen once.
- Telemetry notified 1,223 times in 20.6 minutes, longest gap 1.2 s.
- `clients/uniden/decoder.py`: the R4 view now decodes byte 26 (Laser TP5), verified on the R4 in 0.10.5 and now on the R8.
- `opcodes.yaml`: the R8 is listed on Laser TP Mode, Laser TP1 to TP6, Laser Gun ID Voice, and both button Rx modes. New R8 row for X and K Band Sensitivity. The module versions example with field 7 `124` added.
- 4 Settings 1 values, 1 module versions value, 1 client frame, and 4 index rows in `test-vectors/uniden.yaml`, exact strings from the capture.
- `COVERAGE.md`: Uniden test vector counts brought up to date.
- `OPEN-QUESTIONS.md`: 135 answered. Leads on 108 and 144. New: 147 (which jammer rows the R8 app shows, since the pulse times and Laser Rx Mode Tone weren't listed).

## 0.10.10 (2026-12-15)

Our R4 (UI firmware 143) with Uniden laser jammers on 2026-12-15, two iPhone app logs that record every raw detector string. Settings 1 changed for TP1 Front Rx and TP2 Rear Rx between the sessions.

- New section under Laser on the R4, Which jammer head saw the laser. With TP1 set to Front Rx and TP2 to Rear Rx, shots at the front head and at the rear head gave the same field 6 and field 8 (`0`), and an earlier single head set up as rear did too. No laser record says which head saw it. Verified for three shots, and consistent with the earlier session. Clients should not draw a front or rear arrow for Uniden laser from field 6 `0`. R-Tach shows no direction either. Seen once.
- Response `15005991` sent only `00 00`, 535 notifications, through every laser shot and head change. No jammer link or head data there. Verified across two logs.
- Settings 1 bytes 22 and 23 held `00` and `02` for TP1 Front Rx and TP2 Rear Rx, as the page already says for bytes 22 to 27. Byte 21 went to `02` and back to `01` with `RDrptMUTE:4=1` and `:3=1`. Verified.
- `OPEN-QUESTIONS.md`: new 145 (when field 8 reads `-1` for a shot in Receive mode) and 146 (can any laser record say which head saw it). Leads for 143 stay as they were.

## 0.10.9 (2026-12-15)

Our R8 (UI firmware 145), parked, on 2026-12-15: the official Android app with an HCI snoop log, then an iPhone app log that records every raw detector string. Laser TP was tried On with no working jammer link, then the R8 was power cycled with the jammers unplugged.

- Uniden R8 mute and unmute: `BTreqMUTE:1` and `:0` get `RDrespACK`, then `RDrptMUTE:1=1` or `:0=1`, as notifications on Response `5987b4ef`. Never `BTdnGDEND`. Verified, 11 of 11 (8 in the snoop log, 3 in the iPhone log) on K, Ka, and laser. `RDrespACK` +30 to +54 ms, `RDrptMUTE` +37 to +69 ms after the write. Then no alert notifications for 2.03 to 2.10 s, as on the R4. This was the lead in question 80.
- The R8's own mute button sends nothing on Response. Verified, 6 of 6 presses on K, Ka, and laser. Field 7 changes in the alert records, after a 2.39 to 2.68 s pause in notifications.
- New section, Laser on the R8. 105 R8 laser records with no jammers: field 1 `01`, field 3 `8` (the R4 sends `5`), field 4 `0`, field 6 `0` (no direction for laser), eight fields. All 105 of 105. Verified.
- Field 5 is a gun number: `1` while an LTI 20/20 fired and `2` while a Stalker fired. Verified that it changes with the gun. The two names are Seen once, from my notes. First gun names on the page.
- New section, Mute on the R8. After both laser app mutes, the R8 sent `0&0&0&0` at the end of the 2 s pause and then the same gun still muted (`2`), 2 ms and 57 ms later. Seen twice. The page now tells clients to take mute from field 7 of every record and not to reset it on an all clear. The R4's separate carry-over into a new Ka 10 s later stays Seen once.
- New section, Laser TP on the R8 with no jammers. Laser TP On and Off on the R8's own menu sent Settings 1 notifications and moved the same bytes as on the R4 and R8W. With Laser TP On the R8's screen said "laser interface disconnected" and no laser record came over Bluetooth. Nothing we captured carries the jammer link state. Seen once.
- After the power cycle with the jammers unplugged, the module versions string read `R8/145/113/126/107/20261110/999/999/113` (field 7 `999`), byte 20 read `ff`, and byte 18 read `01`. Seen once.
- The R8 notified Settings 1 for Volume changed on its own buttons, 2 of 2. Seen in one session.
- Rear K frames stayed `1`, 12 of 12, after Rear K Mute Mode was turned Off. Lead on question 141.
- `opcodes.yaml`: `BTreqMUTE:1` and `:0`, `RDrptMUTE`, alert fields 1, 3, and 5, and the module versions examples updated for the R8.
- 8 new R8 values and 2 client frames in `test-vectors/uniden.yaml`, exact strings from the captures.
- `OPEN-QUESTIONS.md`: 80 partly answered for the R8. Leads on 70, 108, 135, 140, and 141. New: 143 (does the R8 report its jammer link) and 144 (R8 Settings 1 byte 18, and byte 20 reading `ff`).

## 0.10.8 (2026-12-15)

Our R4 (UI firmware 143) with Uniden laser jammers, checked across three sessions on 2026-12-15: the official Android app with an HCI snoop log, and two iPhone app logs that record every raw detector string. A third-party display's log agrees. 942 R4 laser records in all.

- Uniden R4 laser alert field 1: `02` means the jammers are jamming right now, `01` means they aren't. It isn't a gun ID, and `01` doesn't mean receive only (193 records had `01` with field 8 `0`, armed). Verified. The one exception is `02` with field 8 `-1` for under 0.7 s right after a switch to receive only, 4 times. New section, Laser on the R4, with counts per session.
- Field 1 is the R4's only report of Pulse mode's automatic disarm: `02` to `01` 5.04 to 5.07 s after each jam started with a 5 s on time, 3 of 3. A new shot inside the 30 s off time starts at `01`. Verified.
- Laser strength is fixed: field 3 was `5` and field 4 `0` in all 942 R4 laser records. Our one R8W laser test sent `8`. The page now says not to draw a meter for Uniden laser.
- Field 5 was `1` in every R4 laser record and no string carried a gun name. The page says plainly that the phone gets a gun number, never a name.
- Response `5987b4ef` (properties `0x12`, read and notify): every reply arrives only as a notification there. An iPhone app that didn't subscribe to it got no replies to `BTreqMUTE:1` and `:0`. After subscribing it got `RDrespACK` at +35 ms and `RDrptMUTE:1=1` at +66 ms. Verified on the R4. Now called out in the GATT section, the startup sequence, `CONCEPTS.md`, and the README.
- New vs 0.10.6: R4 reply timing on iOS (`RDrespACK` +35 and +63 ms, `RDrptMUTE` +66 and +64 ms) and on Android (+27 to +63 ms and +52 to +76 ms). Front-panel mute during an armed laser alert sends `RDrptMUTE:4=1` and a Settings 1 notification 21 to 35 ms later, now 2 of 2 (was seen once). Putting the jammers back on the R4 sends `RDrptMUTE:3=1`, now 3 of 3. App `RDrptMUTE:1=1` and `:0=1`, now 11 of 11.
- `opcodes.yaml`: alert field 1, field 3, field 5, Response, and `RDrptMUTE` updated.
- 6 new R4 laser values in `test-vectors/uniden.yaml`, exact strings from the captures.
- `OPEN-QUESTIONS.md`: 138 and 139 answered. Lead on 70. New: 142 (do the R4's jammers jam with Laser TP Off).

## 0.10.7 (2026-12-15)

An official app settings sweep of our own Uniden R8 (UI firmware 145), from Android HCI snoop logs on 2026-12-15. Every narrated change was matched to its write and the byte that changed in the Settings 1 notification.

- Uniden R8: 329 `BTreqSETC` writes, 328 matched to timed notes within 1 s. The other one was index 0. Every index, byte, and value code the R4 or R8W already had is the same on the R8. No differences.
- The R8 ends each setting change with `RDrptSETC:1`, like the R4: `RDrespACK`, then Settings 1, then `RDrptSETC:1`, 329 of 329. No `BTdnSDSTR`. Verified.
- New on any Uniden: Ka Band Sensitivity is index 4, `0` 30% to `7` 100%. Rear K, Ka, and X Band Balance are indices 177, 178, and 179 (bytes 193 to 195) with the same codes. K Block1 to 3 Filter Direction are indices 142, 146, and 150 (bytes 142, 148, 154), `0` Front, `1` Rear, `2` Side. All Verified on the R8.
- R8 side effects: City Mode City lowers six K filter modes further than on the R4 (K Block1 to Level 0.5, User K Block4 to 1.0), and leaving City puts them back. Speed Unit km/h and back turned Quiet Ride 40 into 35, as on the R4. GPS Off moves Left Display to Voltage.
- R8 telemetry notified about once a second for the whole 2 h 4 min session (7,352 notifications). Field 6 was `D` only while Dim was Auto. Field 4 read `0` right after most settings writes.
- The R8's module versions string read `.../999/000/113` where it read `.../116/124/113` the day before, on the same unit.
- The official app shows no Laser rows on our R8, not even Laser TP.
- New section, Settings on the R8, on the Uniden page. `opcodes.yaml` lists the R8 on every setting it verified.
- 8 new values, 3 client frames, and 7 index rows in `test-vectors/uniden.yaml`, all from the R8.
- `OPEN-QUESTIONS.md`: 132 answered. 82 answered for the R8. 131 and 135 narrowed. Leads on 67, 80, 105, 108, and 133. New: 140 (why the R8's module versions changed) and 141 (Rear K Mute Mode and mute state `2`).

## 0.10.6 (2026-12-15)

A bench session on our R4 (UI firmware 143) with Uniden laser jammers and the official app, from an Android HCI snoop log on 2026-12-15.

- Uniden R4 mute and unmute: `BTreqMUTE:1` and `:0` get `RDrespACK`, then `RDrptMUTE:1=1` or `RDrptMUTE:0=1`, never `BTdnGDEND`. Verified, 6 of 6 on Ka, K, and laser.
- Uniden R4 lockout: `BTreqMMEM:1,24151` with no GPS fix got `RDrespACK` and `RDrptMMEM:1=0,24151`, refused, three times out of three. Verified. That the missing fix is why is my reading from using the R4.
- `RDrptMUTE` and `RDrptMMEM` moved from Inferred with no captured example to Verified on the R4, with the exact strings and the `=<result>` part the old note left out. New section on the Uniden page.
- `clients/uniden/decoder.py` parses `RDrptMUTE:<arg>=<r>` (and the bare `RDrptMUTE:<arg>`) and `RDrptMMEM:<arg>=<r>,<f>` into command, arg, result, accepted, and freq. Five R4 test vectors added.
- Uniden R4 jammer control: `BTreqMUTE:4` sets Settings 1 byte 21 to `02` Receive and `:3` puts back the mode before. Both get `RDrespACK` and a Settings 1 notification, no `RDrptMUTE`. Verified. New section, Jammer receive mode on the R4, with an annotated log.
- After each app mute or unmute on a K or Ka alert, the R4 sent no alert or telemetry notifications for about 2 s. Verified, 4 of 4.
- Front-panel mute on the R4 during a radar alert sends no reply, as on the other models. Verified. During a laser alert with the jammers armed it disarmed them and sent `RDrptMUTE:4=1` unprompted plus a Settings 1 notification with byte 21 to `02`. Seen once.
- Seen once each on the R4: unmuting doesn't end an alert, a mute carried over to the next Ka on the same frequency within 0.2 s, and Pulse mode's automatic disarm sent nothing.
- R4 laser records with Laser TP On carry field 8, and field 1 was `01` or `02`. Two R4 laser examples added.
- `OPEN-QUESTIONS.md`: 109 answered for the R4. 73 and 80 partly answered. New: 138 (R4 laser field 1) and 139 (does the R4 report Pulse mode's automatic disarm).

## 0.10.5 (2026-12-15)

A short R4 session with the official app, from an Android HCI snoop log on 2026-12-15.

- Uniden R4 Laser TP5 Setting: index 26, byte 26, values `0` Front Rx, `1` Front Tx, `2` Rear Rx, `3` Rear Tx, `4` Off, the same as the R8W. Each value was written and read back. The app does show a TP5 row with Laser TP On, so the 0.10.3 note that it has none was wrong.
- Laser TP Off on the R4 hid the same bytes as before: 21 to 27, 139, 140, and 190 to 192 to `ff`.
- Uniden R4 Laser Gun ID: index 19, byte 19, `0` Off and `1` On. Laser TP Off doesn't hide it.
- `OPEN-QUESTIONS.md`: 134 answered.

## 0.10.4 (2026-12-15)

The first capture of our own MaxCam 360c with the official app, from an Android HCI snoop log on 2026-12-14. The app connected and read the detector for 2 minutes 19 seconds. No setting was written, so this is a read-only map, not a sweep.

- MaxCam 360c settings: `84 00` returns the same 21 numbers as the Redline 360c and Max 360c Mk II. Every `8B` allowed list was read. Two differ from the Max 360c Mk II: Meter Mode `06` has no `05` or `07`, and Interface Mode `23` allows `00 01`, not `01 02`. Names stay Inferred from the Max 360c Mk II.
- MaxCam 360c band block: five bytes, `22 02 3A 39 00`, now from our capture. Its supported mask `27 02 7F 7F 06` has no POP bit and no b5 (Mesta Fusion on the other models).
- MaxCam 360c markers `97 1B 01` with mask `9B 1B 21`, and the K filter group `D1` and `D3` with the same ids and replies as the Max 360c Mk II. Read only.
- MaxCam 360c link: it sends an SMP Security Request right after connecting. The pairing was refused, and the official app still logged in and read everything on the unencrypted link. The official app also ran the withheld pre-login step on it.
- MaxCam 360c GATT: the official app's full discovery found the `8e6ed51a` service and the dash cam service `c46b558b` with `b5e22df7` and `b5e22df8`. That service carries the M2's `AA 55` channel, same framing and checksum. Commands `06`, `15`, `16`, `17`, `1F`, and `07` seen. The settings ids differ from the M2's. Wi-Fi details are not reproduced.
- MaxCam 360c Device Information: Model `MXC360C`, Software Revision `1.15`, PnP product `0x0053`.
- 12 MaxCam 360c frames and 3 client frames in the Escort test vectors, the first from a MaxCam 360c.
- `OPEN-QUESTIONS.md`: "Any MaxCam 360c frame" answered. 29 and 31 mostly answered. New 136 (encryption) and 137 (Interface Mode names).
- Not covered: no new Max 4, Redline 360c, or Uniden R8 traffic. The planned MaxCam 360c and R8 sweeps did not run (the phone was locked).

## 0.10.3 (2026-12-15)

An official app settings sweep of our own Uniden R4 and a short R8 session, from Android HCI snoop logs on 2026-12-14. Every narrated R4 change was matched to its write and the byte that changed in the Settings 1 notification.

- Uniden R4 (UI firmware 143): 401 `BTreqSETC` writes, 397 matched to timed notes. Same indices, bytes, and values as the R8W wherever both have the setting. New with indices: City Mode values written, Auto City Mode Speed `5`, X, K, and Ka Band `15` to `17`, K POP, MRCD, Gatso, Ka POP `28` to `31`, K and Ka Band Filter and TSF `32` to `34`, Auto Mute Memory `50`, Speed Unit `68`, Auto Dim Mode `81`, Bright and Dim Brightness Set `83` and `85`, Backlight `86`, Limit Speed `90`, GMT `91`, DST, Low Battery Voltage Warning, Vehicle Battery Saver, and Self Test `92` to `95`, Laser Gun ID Voice `138`, and K Block1 to 3 mode (`141`, `145`, `149` at bytes 141, 147, 153).
- Filter mode codes: K `2` is Max (was Inferred), K Levels up to 5.0 written. Ka codes differ: `2` Mute, then Level 0.5 to 3.5 as `2 + 2 × level`.
- The R4 ends each setting change with `RDrptSETC:1` (401 of 401), where the R8W sends `BTdnSDSTR:1`. `RDrptSETC` is Verified now. The R8 sent neither after its one write.
- Detector side effects: City Mode City lowers six K filter modes and Advanced restores them. Speed Unit converts the stored speeds, and a mph, km/h, mph round trip turned Quiet Ride 40 into 35. GPS Off also changes Display Mode and Left Display.
- R4 laser jammer settings: Laser TP hides and shows the same bytes as on the R8W. The app shows no Laser TP5 row, but byte 26 holds a value.
- R4 and R8 GATT: service discovery shows `0x2A26` reads `NA/...` and `0x2A28` holds the model and module versions (`R4/143/...`, `R8/145/...`). Neither answers `BTreqGURL:`, and both refuse `BTreqGWAP:` with `RDrespNAK`. Telemetry and POI (`00 00`) notified about once a second on both, so the R8 "never notifies" note is softened to "poll to be safe".
- R8 (UI firmware 145): one Settings 1 read matched every value on the app's Basic tab. No setting was written, so R8 indices stay Inferred.
- `clients/uniden/decoder.py`: `SETTINGS1_R4`, an `r4` view in `decode_settings1`, filter `mode_label` for K and Ka, and `RDrptSETC`. 11 new values, 5 client frames, and 10 index rows in `test-vectors/uniden.yaml`.
- `OPEN-QUESTIONS.md`: 79 answered, 82 answered for the R4, 106 answered for the R4 and R8, leads on 105 and 108, new 131 to 135.
- Not covered: the MaxCam 360c and the R8 jammer settings were not swept. No new Escort writes in these captures.

## 0.10.2 (2026-12-15)

A Redline 360c recheck and a second Max 4 sweep in the official app, from our own Android HCI snoop logs on 2026-12-14. Every narrated change was matched to its write and the detector's echo.

- Redline 360c: the band switches are named from the app's Band Settings page. K-Band is b0 bit 1, Mesta Fusion is b5 bit 1, MultaRadar CD is b4 `02` and CT is b4 `04`, each toggled on its own and echoed as written. The b3 K segments are the app's K-Band Narrow 1 to 4. b0 bit 0 is X-Band by elimination.
- Redline 360c: Display Actual Speed `17`, all seven Shifts values (`03` is Shift 4 Seconds), all eight Over Speed Limit Alert values, Interface Mode, the six marker switches, and the four K filters were written under their labels. K filter id `06` is Ka Notch. Every value on the app's settings pages matched the `8A` dump. `08` and `10` were not written, so their names stay Inferred.
- Redline 360c app quirk: one K-Band On tap was written and echoed while the app kept showing Off for more than 3 minutes. K band stayed on until it was turned off about 20 minutes later.
- Max 4: second full sweep, 109 narrated changes and 109 writes, all echoed, same values as 2026-12-13. Labels now quoted as the app shows them. New comparison table with the Max 360c Mk II and Redline 360c. With Ka-Band SuperWide on, the Max 4 keeps the Narrow bits, as the Max 360c Mk II does. MultaRadar CD and CT echo as written.
- Max 4: step down again wrote `00` for 3 of 3 over speed and 3 of 3 cruise taps. Cruise On wrote `13 14` (20 mph).
- `clients/escort/decoder.py` band block bits add `k_narrow` (b3 bits 3 to 6). 16 new frames and 5 client frames in the Escort test vectors.
- `OPEN-QUESTIONS.md`: 19 answered for the Redline 360c. 15 mostly answered. New 130 (Max 4 Ka Narrow 7 to 10 rows).
- Not covered: the MaxCam 360c was missing from the app's device list, and the Uniden R8 needed a new pairing in R-Tach, so neither was swept.

## 0.10.1 (2026-12-14)

Official app settings sweeps of our own Cobra RAD 700i and Escort Max 360c Mk II, from one Android HCI snoop log on 2026-12-14. Every narrated change was matched to its write and the detector's echo.

- Cobra RAD 700i: all 17 settings the official app reads are now named and written: Brightness `02`, Voice `0A`, Units `0E`, AutoLearn `10`, Over Speed Alert `14`, Language `15`, Detail `24`, Smart Power `26`, Low Voltage Alert `28`, K Low Band Enable `2B`, and Caution Area `2C` are new. Over Speed Alert was stepped through every value from 20 to 160 in steps of 5.
- Cobra RAD 700i: markers `93` work as on the RAD 490i. Band block X and K bits confirmed. The detector stores a MultaRadar CD write of b4 `02` as `06` and a CT write of `04` as `00`.
- Max 360c Mk II: every setting written under its official app label, with the same numbers and values as the Redline 360c. Meter mode strings are quoted as the app shows them.
- Max 360c Mk II: full band block map, each switch toggled on its own, including MultaRadar CD `02` and CT `04` in b4 and Mesta Fusion in b5. With Ka-Band SuperWide on, the app hides the Narrow switches but the detector keeps the Narrow bits.
- Max 360c Mk II: K filter id `06` is Ka Notch (the app's label). All six marker switches written.
- Step down in the official app writes `00` (off) for Over Speed Alert on the RAD 700i (29 of 29 taps) and for Cruise and Over Speed Alert on the Max 360c Mk II. Turning cruise back on writes `14` (20 mph).
- Three RAD 700i K Low Band Enable taps during an app spinner sent no write.
- `clients/escort/decoder.py` band block bits add `ka_narrow`, `multaradar_cd`, and `multaradar_ct`. `clients/cobra/decoder.py` returns band block `bits`. 20 new frames and 9 client frames in the Escort and Cobra test vectors.
- `OPEN-QUESTIONS.md`: 40 answered. 19 answered for the Max 360c Mk II. 44 and 53 narrowed. Lead added to 18.

## 0.10.0 (2026-12-14)

A new brand, the AntiLaser Priority (ALP) laser jammer, from one parked capture of our own ALP through a third-party iPhone client.

- New `alp/` page and `alp/opcodes.yaml`: the advertised service `6570`, the GATT service `7fa87280` with its data, PIN, and accept characteristics, and the framing. Frames have no length byte, the header fixes the length, and the last byte is the sum of the earlier bytes AND `7F`. It held on all 730 ALP frames and 84 phone frames.
- PIN: the ALP sends nothing until it gets a correct PIN. A wrong PIN was rejected in 81 ms, the link stayed up, and the right PIN 9.4 s later worked. PINs, the PIN encoding, and PIN reply bytes are not published.
- Profiles: `E0 0D 00 6D` steps to the next profile, and the ALP answers `90 11 <p>` with `00` A, `01` B, `02` C.
- Laser: `90 <dir> <gun> <ck>` about 5 times a second, `06` front and `07` rear, with no end frame. Gun IDs for a real LTI TruSpeed S (`0E`) and five tester buttons, listed apart. The real LTI TruSpeed S and the tester's TruSpeed/TruCam button gave different IDs.
- `clients/alp/`: decoder and a bleak client that takes a PIN module you supply. Test vectors in `test-vectors/alp.yaml` and checksum rules in `tests/test_alp.py`.
- `9B 06`, `97 05`, and `9E 08` are withheld until we know they carry no serial or location.
- `OPEN-QUESTIONS.md`: new questions 110 to 121 (disarm, jam states, park mode, settings, and more). `COVERAGE.md`, `README.md`, `CONCEPTS.md`, and the docs nav list the ALP.

Escort Redline Ci 360c, from our own unit through a third-party iPhone client on 2026-12-14: two drives and a parked laser test.

- `escort/`: the Ci is a tested model now, with its own column in the model table and a Redline Ci 360c section with a Mermaid flow. Name `REDLINE Ci 360c`, same `F5` login order, `A9` long-form alerts.
- Laser: r0 is `01` and **r1 is a gun ID**. `08` for a real LTI TruSpeed S and for the tester's TruSpeed/TruCam button, `16`, `18`, `1E`, and `20` for four more tester buttons. Names are by shot order until checked against the Ci's screen. One first frame had `0A`.
- Setting `09` laser shifter: `01` Receive, `02` Shift, and `03` Shift 4 s were written, echoed, and read back. Names Inferred from the Redline 360c and Max 4 maps.
- Band block on the Ci: X is b0 bit 0 and Mesta Fusion is b5 bit 1. MultaRadar CD and CT are `02` and `04` in b4, but which is which is open. The Ci's `8F` mask lacks the b0 laser bit.
- Band byte bit 5 is clear on locked-out records and set on live ones, on the Ci. Up to three locked-out records came in one `A9`.
- `A6 01` comes inside the login-accepted notification (limit only, Inferred). `A9` carries the speed limit in mph: `23` is 35, and `00` means none (Inferred).
- Keypad steps push one-pair `8A` frames. Sensitivity steps `01`, `06`, `05` seen.
- Observations, causes open: every query reply came twice on one drive and once on two later runs. Every Ci session ended in an iOS CBError 6 drop, typically within 15 to 60 s, with about 1 s of silence first, parked too.
- `clients/escort/decoder.py` returns `laser_r1`, band byte `bit5`, and band block `bits`, and has a `CI_LASER_R1` table. 23 new frames, 3 streams, and 5 client frames in `test-vectors/escort.yaml`. New `tests/test_escort_ci.py`.
- `OPEN-QUESTIONS.md`: question 8 updated, leads on 14, 15, and 16, and new questions 122 to 129.

## 0.9.3 (2026-12-14)

Uniden R8W settings and laser jammer controls, from our own Android HCI snoop log of the official app talking to our R8W with laser jammers connected (UI firmware 144). Every write was matched to a timed note of the menu change.

- `uniden/`: `BTreqSETC` now has captured examples. 389 writes covered 85 settings. Each got `RDrespACK`, then a Settings 1 notification with the whole new table when the value changed, then `BTdnSDSTR:1`. Settings 1 notifies, so its properties are read and notify now.
- **Correction:** the reply to `BTreqSETC` on this firmware is `BTdnSDSTR:1`, not `RDrptSETC`. `RDrptSETC` was never sent and is Inferred now.
- **Correction:** the `BTreqSETC` index equals the Settings 1 byte offset only up to 140. Filter blocks take four indices but six bytes, because their frequencies are 16-bit big-endian MHz. Index 174 is byte 190, and index 208 is byte 228. The page has the full rule.
- `uniden/`: full R8W settings map (GPS, camera alerts, Quiet Ride, voice, scan ranges, Ka segments, priority, mute memory options, colors, display modes, tones, volumes, Dim, filter modes and directions), with every value written.
- `uniden/`: new Laser jammer settings section. Laser TP, Laser TP Mode (Constant, Pulse, Receive), pulse on and off times, TP1 to TP6 port settings (Front Rx, Front Tx, Rear Rx, Rear Tx, Off), Power Button Rx Mode, Any Button Rx Mode, and Laser Rx Mode Tone. Laser TP Off hides the other jammer bytes as `ff`.
- `uniden/`: the jammer firmware version is field 7 (Laser I/F) of the Device Information string that starts with the model, `R8W/144/113/127/107/20261110/116/124/126/999/999/999`. All eight fields matched the official app's Firmware Updates screen.
- `uniden/`: `BTdnSDSTR:1` means setting change done. Display color Green is `02`.
- `clients/uniden/decoder.py`: decodes the mapped R8W settings and filter records, `BTdnSDSTR`, and the firmware string. New `settings1_offset()` maps a `BTreqSETC` index to its Settings 1 byte.
- Test vectors: four Settings 1 notifications, five `BTreqSETC` commands, `BTdnSDSTR`, the R8W update URL, the firmware string, and 22 index to byte pairs. New `tests/test_uniden_settings.py`.
- `OPEN-QUESTIONS.md`: questions 74, 77, and 102 answered. New questions 105 to 109. Lead on 103.

## 0.9.2 (2026-12-14)

Naming, one Uniden answer, and wording. No new captures.

- Escort model names: prose now uses Redline 360c, MaxCam 360c, Max 360c Mk II, and Redline Ci 360c. Plain Redline is a different, older detector, so it's never used for the 360c. Advertised names, model replies, and strings the code matches on keep the detector's own spelling, such as `REDLINE 360c`, `MAX 360c MKII`, and `ESCORT MAXcam 360c`.
- `uniden/`: why the R9W reports duplicates. Per my hands-on use, it treats its front and rear antennas as separate detectors. A close signal reaches both and shows up as more than one alert record, and a distant one may reach only the antenna aimed at it and show up once. The captured four-slot copies and copies that disagree on mute state are tied to this. Question 81 now covers only the raw slot mapping.
- Open questions are worded as things I don't know yet, not things nobody knows. The top of `OPEN-QUESTIONS.md` invites manufacturers, app developers, and anyone with captures to help through an issue or a pull request.

## 0.9.1 (2026-12-14)

Public-source notes from the Dukes app developer: two answers from Valentine's spec, and leads from Escort, Cobra, Uniden, and Radenso manuals and support pages. We opened each cited source before using it. No new captures.

- New label, **Documented by the manufacturer**, for facts stated in a maker's own manual, support page, or spec. Defined in `README.md`, `CONTRIBUTING.md`, and each detector page. The YAML adds a `documented` status.
- `valentine-one/`: `63` respBatteryVoltage is whole volts plus tenths, from ESP 3.016 page 39. After `reqMuteOff` on 4.1039, a Logic override lasts until tracking ends, and Auto Mute can resume on a new alert, from ESP 3.016 page 30. Both documented, both linked, no spec text copied. Questions 95 and 97 answered from the spec, with the hardware check kept.
- `cobra/`: the "Unlock?" prompt. The RAD 700i, Redline Ci 360c, and MaxCam 360c manuals say the first mute press on a locked-out signal asks to unlock and the second removes it, next to our RAD 700i finding. Don't retry mute automatically on a locked-out alert. The RAD 490i uses the phone's GPS for Auto mode, per Cobra's support page. Voice Off notes point at question 57's remaining gap.
- `escort/`: Ka Notch is the candidate name for K filter id `06`. The MaxCam 360c's arrows, front and rear meters, and TrueLock, from its manual. The unlock prompt. Correction: r4 `2D` on the Max 360c Mk II was called strength 45 past the 31 cap. It could also be 13 with a bit 5 flag, so that is open now.
- `uniden/`: the R9W screen shows altitude in feet with mph and meters with km/h, from its manual.
- `radenso-ds1/`: lockout limit and red-light auto mute choices from the DS1 manual, and how Radenso Nexus writes the auto mute speed (Inferred).
- `OPEN-QUESTIONS.md`: leads on questions 1, 19, 22, 27, 28, 41, 44, 51, 57, 68, 71, 81, and 89. Capture wanted notes on questions 8, 71, and 81. Numbers unchanged.

## 0.9.0 (2026-12-14)

The reference format now covers every brand: Escort and the M2 dash cam, Uniden, Radenso DS1, and Valentine One, each with a client, a decoder, and test vectors.

- **Correction, Escort login:** the login state frame is `F5 02 A5 00`, not `F5 01 A5`. The official app sent `F5 02 A5 00` to the Redline 360c, the Max 4, and the Max 360c Mk II seven times across the captures, and `F5 01 A5` never. Fixed in `escort/PROTOCOL.md` and `escort/opcodes.yaml`.
- `escort/`: every message is a reference entry with direction, byte table, and a captured hex example with a decode. A Mermaid diagram shows a Redline 360c session from login to mute. New: the Redline 360c and Max 360c Mk II send `F5 02 A3 01` after `A5`, then a new `A1`, before `A3 00` ("not logged in yet" Inferred). The `8F` band mask is `2F 02 7F 7F 06 02` on all three models captured.
- `escort/M2.md`: reference entries for every camera command with captured frames, and a main flow diagram. Correction: a type `1` allowed values reply carries four words, not three. The first was `1` both times, meaning open.
- `uniden/`: reference entries and a main flow from an R4W mute. `MRCD` band text is Verified on an R8W. Correction: telemetry field 5 is `C` on the R4W, not `D`. Settings 1 reads confirm byte 53 as display color (`01` Amber, `00` Blue) on the R8W.
- `radenso-ds1/`: reference entries for the DS1's differences, and a main flow from a polled session. An 81-byte Settings 1 read is on disk now. Most DS1 messages have no captured example yet.
- `valentine-one/`: reference entries from real V1 Gen2 frames, checksums checked, replacing the synthetic alert example. The V1 echoing your own requests is Verified. Request bytes for mute and mode change were never captured, so they are no longer shown.
- New clients and decoders: `clients/escort/` (MaxCam 360c and Max 4, login module supplied by you, plus `m2.py` for the M2), `clients/uniden/`, `clients/radenso-ds1/` (reuses the Uniden decoder), and `clients/valentine-one/`.
- New test vectors: `escort.yaml`, `escort-m2.yaml`, `uniden.yaml`, `radenso-ds1.yaml`, and `valentine-one.yaml`, every one from a real capture with its source. `tests/test_vectors.py` now handles text protocols and non-`F5` frame layouts. 213 tests pass.
- `CONCEPTS.md`: Valentine One and text framing, how to read a reference entry, the `A3 01` login step, and how each brand confirms a command.
- `mkdocs.yml`: strict builds now also check links to headings.
- `README.md`: quick start for every client, and a table of clients, decoders, and test vectors. `COVERAGE.md`: a reference format table with captured example counts per page. `OPEN-QUESTIONS.md`: questions 100 to 104, and a list of messages with no captured example yet for each brand.

## 0.8.0 (2026-12-14)

Reference format pilot on the Cobra page, plus shared concepts, reference code, test vectors, and a docs site.

- New `CONCEPTS.md`: connection, pairing and bonding, framing, checksums, and the login, explained once with brand differences called out.
- `cobra/`: every message is now a reference entry with its direction, a byte table, and a real captured hex example with a decode. Existing notes sit below each table. A Mermaid diagram shows the main flow: connect, log in, subscribe, alert, and mute. Login bytes stay withheld.
- `cobra/`: the RAD 700i advertises the Cobra service and uses the same service and characteristic ids as the RAD 490i, with a public address. Verified from a GATT capture. The RAD 700i also answers `97` with `81 01`, `AC` with `A8 07`, sends `8F 27 00 00 00 06` and `9B 0B 00` at login, and sends `A7` after `A6 03`. Both models send `85` and `AB` replies after the login, meaning open. The official app's `A5` is `F5 02 A5 00`.
- New `clients/cobra/`: `decoder.py`, a small decoder with no Bluetooth code, and `client.py`, a minimal bleak client that connects, logs in through a module you supply, subscribes, and prints alerts.
- New `test-vectors/cobra.yaml`: 41 captured frames, 2 notification streams, and 11 client frames with expected results. New `tests/test_vectors.py` runs every brand's vectors with pytest.
- New `mkdocs.yml`: Material theme over the existing files, no files moved.
- `README.md`: links to the concepts page, a repository structure section, and a quick start.
- `COVERAGE.md` and `cobra/opcodes.yaml` updated. `OPEN-QUESTIONS.md`: question 39 answered (number kept), and a list of Cobra messages with no captured example yet.

## 0.7.1 (2026-12-14)

RAD 490i settings map completed, and a Max 360c Mk II pairing note.

- `cobra/`: RAD 490i settings now all named: `24` Detail, `14` Over Speed Alert, `2B` K Low Band Enable, `2C` Caution Area. Voice Off writes `0A 00`. Auto mute is now a verified write.
- `cobra/`: marker command on the RAD 490i. `93` writes, `97` echoes the current bits, `9B` is the supported mask (bits 0 red light camera, 1 speed camera, 3 speed trap). `8F` at login is the supported band mask. The app re-sends a value even when it is already selected.
- `escort/`: the Max 360c Mk II needs a bonded, encrypted link (numeric comparison pairing) before it accepts the account characteristic write, and won't answer until then. The pre-login step details stay withheld.
- `COVERAGE.md` and `cobra/opcodes.yaml` updated. `OPEN-QUESTIONS.md`: unmapped RAD 490i settings removed, new question on cruise and over speed stepping.

## 0.7.0 (2026-12-14)

One new detector, the Escort Max 360c Mk II, and a new page for the Escort M2 dash cam.

- `escort/`: Max 4 full settings map with the official app's labels, every value written and echoed. Shifts `00` to `06`, meter mode `01` Expert, pilot names, audio tones, and `2A` K notch filter. Full band block map (X, K, Ka SuperWide, POP, laser, TSR, Ka Narrow 1 to 10, MultaRadar CD and CT, Mesta Fusion). Marker bits work as on the Redline 360c. K and laser records, laser frequency field `00 00`. A third-party client logs in, and the Max 4 sends a new `A1` about every 7.5 seconds.
- `escort/`: Max 360c Mk II. Advert, Device Information, model and version replies, the Redline 360c GATT layout, settings and allowed values matching the Redline 360c, the K filter group, band block, and `A9` alerts. It uses the same pre-login step as the Redline 360c. Details are withheld for now while we follow up with the manufacturer.
- `escort/`: long form r3 and r4 read as arrow, front strength, and rear strength (Inferred, from the Max 360c Mk II). Redline 360c laser r0 is a type field with values `00`, `01`, `02`, `09`, `0A`, meaning open. Radar and laser records together in one `A9` frame. The Redline 360c mute button sends `80 01` and status follows it.
- `escort/`: Redline 360c names for `04`, `08`, `09`, `10`, and `17`, and band labels, taken from the Max 4 (Inferred). Stale bond and pre-login connection behavior. MaxCam 360c pairing retry.
- `escort/`: new section on several detectors at once. The official app follows one detector at a time for pop-ups and mute (Inferred). Cruise alert and over speed step down: the official app sends `00` on the Redline 360c, Max 4, and RAD 490i, and resets to 20 mph when turned back on.
- New `escort/M2.md`: the M2 dash cam's `AA 55` frame format (header, length, command, checksum, trailer), read and write commands, 21 settings, the Wi-Fi access point switch, driver ID, and SD card commands. It still must not be treated as a detector.
- `cobra/`: RAD 490i settings map with the official app's labels (brightness, voice, units, language, cruise alert, screen saver), mute echo and status, unmute echoed with the auto mute caveat, K and laser records with pulse rate, laser gaps, and a quirk where it refuses a client after a client-side drop.
- Correction: Cobra band block b0 bit 1 is K band, not Ka. Bit 0 is X band.
- `radenso-ds1/`: the DS1's short supervision timeout request and bounded reads.
- `README.md`, `COVERAGE.md`, and both `opcodes.yaml` files cover the Max 360c Mk II and M2. `escort/opcodes.yaml` has an `m2_dash_cam` section.
- `OPEN-QUESTIONS.md`: answered questions removed (Redline 360c band bit 1, Redline 360c setting names, Max 4 `2A`, meter mode, K and laser records, RAD 490i mute, K and laser, Cobra cruise `00`, M2 camera events). New questions on the multi-detector app behavior, Redline 360c laser r0 and mute button, the Max 360c Mk II, the RAD 490i refusal, and M2 settings. Questions are renumbered.

## 0.6.0 (2026-12-14)

Two new detectors: the Escort Max 4 and the Cobra RAD 490i.

- `escort/`: Max 4. Advert, GATT (`dea`, `deb`, and an unused `dec`), pairing before the first write, Device Information, and the login order (it sends `A1` right after its first `A2`, before `A5`). Model `F5 08 95 00 "MAX 4" 00` and version `10.050\3.006` with no ending `00`. Short `82` alert records with strength 0 to 31 and no direction. The settings list with allowed values (no `1B` or `1C`, new `2A`), the six-byte band block, and `D1` unsupported (`F5 02 F0 D1`).
- `escort/`: the long `99` frame is status plus a full alert list, sent about every 80 seconds. Verified on the Max 4 and Redline 360c. `F0` is the unsupported command reply, now Verified. The Max 4 sends non-`F5` notifications. Clients drop them.
- `escort/`: short note on the Escort M2 dash cam. It advertises the Cobra service id, isn't a detector, and doesn't use `F5`. Clients filter it out.
- `cobra/`: RAD 490i. Cobra service `2a668fa4-2902-4468-8568-3ebe69a930a0` with the Escort `dea` and `deb` characteristics, Device Information, login order, family byte `00`, no GPS, no display color setting, settings with allowed values, `82` answered with `8B` and `8A`, the five-byte band block, `A6 03`, and Ka alerts. Moved from "not yet captured" to covered.
- Correction: the family byte doesn't mean Cobra. The RAD 490i sends `00`. Identify by name or service.
- `README.md`, `COVERAGE.md`, and both `opcodes.yaml` files cover the Max 4 and RAD 490i.
- `OPEN-QUESTIONS.md`: new sections for the Max 4, RAD 490i, and M2, and a shared question on which reply answers which official app request. The Redline 360c long `99` question is answered and removed. The RAD 700i UUID question points at the RAD 490i ids. Questions are renumbered.

## 0.5.1 (2026-12-14)

Cobra moved to its own folder, the same way `radenso-ds1/` sits apart from `uniden/`. No new facts.

- New `cobra/PROTOCOL.md` and `cobra/opcodes.yaml` for the Cobra RAD 700i. They link to `escort/` for the shared framing, login, and alert record layout. The RAD 490i is listed as not yet captured.
- `escort/PROTOCOL.md` and `escort/opcodes.yaml` now cover the Redline 360c and MaxCam 360c, with a pointer to `cobra/`. Lockout `80` and unlock `81` stay in `escort/` as Inferred for the Redline 360c and MaxCam 360c.
- `README.md`, `COVERAGE.md`, and `CAPTURING.md` point to `cobra/`. `COVERAGE.md` has a separate Cobra table.
- `OPEN-QUESTIONS.md`: the shared section is now "Shared Escort `F5` protocol". The `6F` question moved under Cobra RAD 700i, since only the Cobra sends `84 6F` and `86 6F`. Questions are renumbered.

## 0.5.0 (2026-12-14)

First public version, written for forum readers and developers.

- New `OPEN-QUESTIONS.md`: 73 open questions across every detector, each with the capture or test that would answer it.
- New labeling: each fact is tagged Verified (seen working on a real detector) or Inferred (from patterns or published sources). Evidence details after the tags are gone. Unknowns moved to `OPEN-QUESTIONS.md`. The evidence policy is one short README section.
- README rewritten as a short intro: what this is, which detectors, how facts are labeled, how to contribute a capture safely, and a coverage summary per detector.
- `COVERAGE.md` is now one table per family that matches the pages. The tests moved to `OPEN-QUESTIONS.md`.
- `opcodes.yaml` (all families): schema version 2. Status is `verified`, `inferred`, or `open`. Evidence fields removed.
- `escort/`: Redline 360c full settings map (21 settings with values), K filter group (`D0`, `D1`, `D3`, replies `AC` and `AE`), marker bits (`93`, `97`, mask `9B`), and the six-byte band block. Redline 360c mute `9E 01` works. Redline 360c has no unmute: `9E 00` is echoed and ignored.
- `escort/`: Cobra RAD 700i unmute `F5 02 9E 00`, settings `01`, `07`, `13`, `16`, `25`, `29`, the five-byte band block, MultaRadar as one setting, and lockout `F5 01 80` and unlock `F5 01 81` (stored by GPS, applies on the next encounter, the `84 6F` acknowledgment alone is not proof).
- `escort/`: status byte bit 2 is mute (`03` normal, `07` muted) on the Redline 360c and Cobra. Model differences table at the top of the page.
- `escort/`: the Redline 360c pre-login step is noted. Details are withheld for now while we follow up with the manufacturer.
- Corrections: Cobra Quiet Drive is setting `29` (hex), not `1D`. Cobra sensitivity is `00` Auto, `07` Low, `08` Medium, `09` High, `0A` Extreme. MaxCam 360c and Redline 360c sensitivity `06` is AutoLoK. `97` is the marker bits report.
- `uniden/`: model differences table, commands table, and the R9W front and rear duplicate section, rewritten in the new style.
- `radenso-ds1/` and `valentine-one/`: rewritten in the new style. No new facts.
- `CONTRIBUTING.md`, `CAPTURING.md`, and the templates follow the new labels and point to `OPEN-QUESTIONS.md`.

## 0.4.0 (2026-12-14)

Applied two independent reviews. Corrections first.

- Evidence policy: new evidence type **published GPL code**, for code a maker publishes under an open source license (so far Radenso's Nexus repo). Facts from it are always Inferred and cited by repo and file path only. The ban on closed-source app internals and firmware dumps stays. The legend now lists the sub-types the pages use.
- `escort/`: the seven-bit pulse rate rule is now in `opcodes.yaml` and `COVERAGE.md` too. The `00 01` record (128, not 256) settles seven-bit over 16-bit. The `48 01` (200 pps) sample and the Dragon Eye attribution are dropped, since no capture on file backs them.
- `escort/`: Cobra mute `9E 01` is Verified in every file. I don't know yet whether unmute works over BLE. Status `99` bit 2 is a hint, not proof: it didn't set after a mute from our display. Redline 360c mute now states only what was observed.
- `escort/`: Cobra band byte bit 5 is Verified for one K lockout and unlock only. It was also clear on laser while Quiet Drive was on, so a wider "detector is suppressing this alert" meaning is Inferred. I don't know yet what it does on the Redline 360c and MaxCam 360c.
- `uniden/`: the R9W duplicate merge rule was Verified at 3 MHz. It is now Inferred at 1 MHz and marked as our recommendation. Mute state `5` seen with Mute Memory on screen. Lockable bands other than K are from the manual.
- `radenso-ds1/`: settings notifications are 81 bytes, not 130. The byte 53 frame color claim is retracted. New safety section: `BTreqSETC:53=1` is Amber on a Uniden but deletes all user marks on a DS1, 54 deletes all GPS lockouts. Never test them on a unit you care about.
- Privacy process: `CAPTURING.md` now says name suffixes become `@xx` (the placeholder was empty). The `CONTRIBUTING.md` grep now includes `email`.

Additions, each labeled:

- `escort/`: one frequency formula using the band byte's low two bits (Inferred), a Ka cross-check within 1 MHz (Verified), Redline 360c extra Ka records about 40 MHz either side (images, Inferred), detector replies `80`, `84`, `86`, Cobra settings `01` and `1D`, the official app write `AD` (meaning I don't know yet), Cobra advertising stop after client power cuts (Verified), and Cobra hardware facts.
- `radenso-ds1/`: the 81-byte settings layout, `BTreqSETC` format, mute rule, subscribe order, telemetry tokens, and Device Information meaning, all Inferred, published GPL code.
- `uniden/`: band string candidates and telemetry field hints from the DS1 code (Inferred), R9W mixed mute states and single-slot case, `RDrptMUTE`, and a COVERAGE section for the R4.

## 0.3.4 (2026-12-13)

- Escort family: band byte bit 5 clear means locked out (verified on the Cobra). Cobra lockout reports `84` and `86` verified. A second `9E 01` doesn't unmute.

## 0.3.3 (2026-12-13)

- Cobra settings: sensitivity `01` and its button cycle, Quiet Drive `1D`, and the lockout and unlock reports (inferred).

## 0.3.2 (2026-12-13)

- Cobra laser pulse rate uses the seven-bit rule (185 and 200 pps, not 313 and 328). Cobra mute button toggles, each press sends `80 01`.

## 0.3.1 (2026-12-13)

- Escort family: Cobra mute `9E 01` verified by ear, mute state in status `99` bit 2 verified, front panel mute button event `80 01` verified.

## 0.3.0 (2026-12-13)

- Ready for public contributors: README status and "How to report a capture" section, `CAPTURING.md` (Android HCI snoop, nRF Connect, iOS PacketLogger, privacy stripping), a capture report issue template, and a pull request template.
- Spelling: prose now uses Redline, MaxCam, Max 4, Max 360, and Max 360c. Over-the-air strings keep the detector's own spelling, such as `REDLINE 360c` and `MAXcam360`.
- `escort/`: Cobra RAD 700i laser records carry the gun's pulse rate in the frequency field, read as little-endian 16-bit (125, 100, 313 pps, Verified). Corrected in 0.3.2: the seven-bit rule applies, so `39 01` is 185, not 313. Redline 360c and MaxCam 360c send `00 00` there.
- `escort/`: Cobra mute. The official app sent `F5 02 9E 00` on one press and `F5 02 9E 01` on another. The Cobra echoes the same frame in 70 to 150 ms. I don't know yet which value mutes. The app sent no mute to a Redline 360c connected at the same time.
- `escort/`: MaxCam 360c alerts use `82` 4-byte records (Ka and laser). `F5 02 9E 01` mutes it, echoed in about 0.7 s (Verified). No unmute seen.
- `escort/`: `82` strength only seen in steps of 6 (`06` to `1E`). `F5 01 AE` from the official app about 7 s after an alert ends (Inferred end of alert). Redline 360c can report one close Ka source as several records (Inferred overload).
- `radenso-ds1/`: alerts often aren't notified, so poll. The DS1 seems to change its own mute state (Inferred, possibly GPS low-speed muting).

## 0.2.0 (2026-12-13)

- Scope: photo radar and photo enforcement alerts are in scope for every detector. Dash cam control over BLE on the MaxCam 360c is in scope. Camera database contents stay out.
- Added `COVERAGE.md`: every model and feature with Verified, Inferred, Unknown, or Not applicable, and a bench test to close each gap.
- `escort/`: live Redline 360c `A9` alert records for Ka, K, and laser, with one to three records per frame. The band table decode is now verified for `0x32` Ka, `0x29` K, and `0x38` laser. I don't know yet what band byte bit 5 means. The last record byte is likely strength (Inferred).
- `escort/`: photo radar second band table (bit 6) documented as in scope.
- `escort/`: Redline 360c mute treated as a button press with no separate unmute (Inferred, app behavior).
- `escort/`: Cobra RAD 700i model reply, family byte `03`, firmware string `@M1.2.4.0`, `82` alerts, and polling by the official app.
- `escort/`: clients must handle models with no arrows by treating direction as absent.
- `escort/`: MaxCam 360c dash cam service section.
- `uniden/`: photo radar and photo enforcement section.
- README: scope and status updated. Bench capture now covers any of our own clients.

## 0.1.0 (2026-12-13)

First private draft.

- Added README with scope, per-detector status, and the confidence legend.
- Added CONTRIBUTING with capture and privacy rules.
- Added MIT (code) and CC BY 4.0 (docs) licenses.
- Added `uniden/`: R4, R4W, R8, R8W, R9W text protocol, GATT, alerts, telemetry, mute, jammer modes, lockout.
- Added `valentine-one/`: V1 Gen2 BLE layout and the ESP packets we verified, with links to Valentine's spec.
- Added `escort/`: shared `F5` framing, Redline 360c, MaxCam 360c, and Cobra RAD 700i as an Escort-family device.
- Added `radenso-ds1/`: differences from Uniden, verified laser alerts and mute.
- Added an `opcodes.yaml` per family.
