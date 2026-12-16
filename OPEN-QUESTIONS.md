# Open questions

The people who built these detectors know many of these answers, and other developers using the protocols may have worked some out. If you're a manufacturer, an app developer, or anyone with captures, please help fill them in with an issue or a pull request. `CONTRIBUTING.md` explains how.

Everything I don't know yet, grouped by detector. Each item says what would answer it. If you own one of these detectors, pick one and send a capture. See `CAPTURING.md` for how, and strip Bluetooth addresses and GPS data before you share anything.

Run every test parked, on your own detector. Note original settings before changing them, and put them back after.

Numbers stay fixed so links don't break. Questions 100 to 104 were added in 0.9.0, 105 to 109 in 0.9.3, 110 to 129 in 0.10.0, 130 in 0.10.2, 131 to 135 in 0.10.3, 136 and 137 in 0.10.4, 138 and 139 in 0.10.6, 140 and 141 in 0.10.7, 142 in 0.10.8, 143 and 144 in 0.10.9, 145 and 146 in 0.10.10, 147 in 0.10.11, 148 and 149 in 0.10.12, and 150 to 152 in 0.10.14. None were added in 0.10.5. They sit in their detector's section. Each detector also lists its messages with no captured example yet.

A **Lead** is a pointer from a public source (a manual, a support page, a published spec, or arithmetic on our own samples) that narrows a question without closing it. **Capture wanted** describes a capture that would answer it. Leads added in 0.9.1 come from public-source notes by the Dukes app developer.

## Shared Escort `F5` protocol (Redline 360c, Max 360c Mk II, MaxCam 360c, Max 4, Cobra RAD 700i, Cobra RAD 490i)

1. **Does the frequency rule hold for K and X?** Only one Ka source has been checked against a reference. **Lead:** the Max 4 K sample `57 3C 29` and the RAD 490i K sample `59 3C 29` decode to 24,151 and 24,153 MHz with the rule. That's an arithmetic check, not a reference. X has no sample at all. **How to answer:** log one K and one X source with a second detector or a known gun beside it, and compare.
2. **Photo radar records.** Band byte bit 6 (MultaRadar, Gatso) was seen on a real signal on the Redline Ci 360c on 2026-12-15: band byte `61` at 24.076, 24.086, and 24.156 GHz. Which source sent it wasn't checked, and no Gatso, VG-2, or Robot record has been seen, nor any bit 6 record in `82`. **How to answer:** enable MultaRadar in the band settings and log alert records at a known photo radar site, noting the site.
3. **Status byte bit 3 (`0x08`).** Set in some sessions, clear in others. **How to answer:** log `99` at idle, during an alert, with and without GPS fix, and after a power cycle.
4. **Why status bit 2 sometimes stays clear after a working mute.** **How to answer:** mute from a third-party client and from the official app on the same alert type, and log `99` and `9E` for both.
5. **What `AE`, `AD`, `AF`, and `8F` mean.** The official app sends `AE` after alerts end and `AD` near the end of some alerts. **How to answer:** a capture of the official app with every tap and alert timed, so each frame lines up with an action.
6. **Several records in one `82` frame.** **How to answer:** two sources at once (for example K and Ka) on a MaxCam 360c, Max 4, or Cobra, logging the `82` frames.
7. **More than one bonded phone.** **How to answer:** bond two phones, then connect each in turn and note whether the first still works.
8. **Untested Escort models.** Max 360, Max 360c, and Max 360 Mk II. **How to answer:** a scan for service `b5e22de9-31ee-42ab-be6a-9be0837aa344`, the `95` model reply, and one alert from the official app. The Redline Ci 360c was tested in 0.10.0 through a third-party client. Its own questions are under Escort Redline Ci 360c.
9. **Which reply answers which official app request.** After the login the app sends `99`, `AF`, `8C`, `95`, and `92` as requests, and the detector sends `85`, `AB`, `8F`, `9B`, and `97`. The pairing comes from request order only. **How to answer:** send each request alone with a 1 second gap and log the reply.
10. **Which detector does the official app follow when several are connected?** Pop-ups, mute, and `AE` went to one detector, the first one connected. **How to answer:** connect the Max 4 alone and trigger Ka and laser. Then connect the Max 4 first and a Cobra second and repeat, noting which alerts pop up.
100. **What `F5 02 A3 01` means.** The Redline 360c and Max 360c Mk II sent it after `A5`, with a new `A1`, before the final `A3 00`. "Not logged in yet" is Inferred. **How to answer:** log a full login from the official app on the Max 4 and a Cobra, and note whether `A3 01` ever appears without a following `A1`.

### Escort messages with no captured example yet

The Escort page gives a real hex example for every message except these. Login bytes and the pre-login step are withheld on purpose and aren't listed.

- **`A6` connection delay request and its `A4` reply** (`F5 03 A4 05 00` was seen from a bench client whose log isn't on disk). **How to answer:** send `F5 01 A6` after the login and log the reply.
- **`80` lockout and `81` unlock** on any Escort model. Questions 13, 23, 28, and 37.
- **`AA` actual speed** and **`AD`** from the official app to an Escort model. Both are on the Cobra page. **How to answer:** a capture of the official app with a GPS fix, moving.
- **`F3` and `F4`** unknown setting replies. **How to answer:** send `F5 02 82 <n>` for a setting number the model lacks.
- **`9A`, `9B`, `A0`, `A8`, and `C0` requests** from public notes. Not tried.
- **Any MaxCam 360c frame.** **Answered in 0.10.4.** A 2026-12-14 capture of the official app connecting to our MaxCam 360c is on disk, and 12 of its frames are in the test vectors. Alerts and writes from that capture: none yet.

## Escort Redline 360c

11. **Which way the `A9` arrow points.** r3 bits 5 and 6 and r4 look like arrow and rear strength on the Max 360c Mk II. **How to answer:** hold one K source in front, then behind, then to the side, 30 seconds each, and log r3 and r4 of each record.
12. **Are the extra Ka records receiver images?** **How to answer:** log one Ka source at several distances and count the records and their spacing.
13. **Lockout `80` and unlock `81`.** **How to answer:** send `F5 01 80` during a live K alert with a GPS fix, check the next pass, then `F5 01 81`.
14. **Band byte bit 5.** Only seen set so far on the Redline 360c. **Lead:** on the Redline Ci 360c it was clear on natively locked-out K records and set on live ones. **How to answer:** log records on a returning locked-out K alert.
15. **Band block labels on the Redline 360c.** Mostly answered in 0.10.2: from the official app, K-Band is b0 bit 1, Mesta Fusion is b5 bit 1, and MultaRadar CD and CT are b4 `02` and `04`, each toggled on its own. The page has no Expand row. What is left: b0 bit 0 is X-Band by elimination only. **How to answer:** toggle X-Band on the Redline 360c in the official app and log the `85` write.
16. **What laser r0 means.** Values `00`, `01`, `02`, `09`, and `0A` seen, changing within one alert. **Lead:** on the Redline Ci 360c r0 was always `01` and r1 carried a gun ID, with values like `08` and `0A`. The Redline 360c's r0 values `09` and `0A` look like those. **How to answer:** fire known guns one at a time and log r0 for each. Then cover both laser lenses with opaque tape for 2 minutes and see whether the records stop.
17. **Does each mute button press send exactly one `80 01`?** **How to answer:** press the button once every 5 seconds for a minute, count the `80 01` frames, and note the screen.
18. **Cruise alert and over speed below the current value.** The official app sends `00` when stepping down. Seen on the Redline 360c, Max 4, Max 360c Mk II, RAD 490i, and RAD 700i. Does the Redline 360c accept, for example, `13 28` (40 mph) written directly after 50? **How to answer:** write it and read back `8A`.
19. **Answered in 0.10.2.** K filter id `06` is Ka Notch on the Redline 360c too. The official app's Ka Notch switch wrote `D0 06 01` and `D0 06 00`. Number kept so the others don't shift.
20. **A full session from a third-party client.** It needs the withheld pre-login step. **How to answer:** a capture from any non-official client that reaches a successful login on a Redline 360c or Max 360c Mk II.
21. **Which Device Information string is the detector firmware**, `2.1` or `8.43`. **How to answer:** compare with the version shown at power-on with MRK and MUTE held.

## Escort Max 360c Mk II

22. **Front and rear in r3 and r4.** **Lead:** the Max 360c Mk II's r4 value `2D` on a K alert fits two readings: full-byte strength 45, or five-bit strength 13 with bit 5 set as a flag. **How to answer:** one Ka or K source in front, then behind, 30 seconds each, with times, logging every `A9` record. For a record like `2D`, keep its r3 partner byte, and film the arrow and meter in sync.
23. **Mute, unmute, and lockout.** **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`. Lockout as for the Redline 360c.
24. **Laser records.** **How to answer:** a laser gun, logging `A9`, and check whether r0 behaves as on the Redline 360c.
25. **Setting writes.** The map matches the Redline 360c's by `82` reads only. **How to answer:** change one setting in the official app and log the `83` write and `8A` echo.

## Escort Redline Ci 360c

Everything here comes from our own Ci through a third-party iPhone client on 2026-12-14, and 150 to 152 from three more logs from that client on 2026-12-15. The official app with the Ci hasn't been captured yet. The [Redline Ci 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511) documents physical arrows ([page 23](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=23)) and GPS filtering ([page 30](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=30)).

122. **Gun names for laser r1.** `08`, `16`, `18`, `1E`, and `20` are named by shot order only. **How to answer:** shoot each tester button and a real gun twice, 30 s apart, and film the name the Ci shows, with a clock in frame.
123. **Why one first frame had r1 `0A`.** The next 14 frames of the same real LTI TruSpeed S shot had `08`. **How to answer:** several real LTI TruSpeed S shots from a cold start, logging the first frame of each.
124. **Which b4 bit is MultaRadar CD and which is CT on the Ci.** Both were turned on together. **How to answer:** turn on one at a time on the keypad and log the `8C` push after each.
125. **Does the Ci report jamming, the disarm pop-up, or Shift 4 s ending?** Two Shift-mode laser frames matched Receive mode byte for byte, and status stayed `0B`. The rest fell in link drops. **How to answer:** in Shift and then Shift 4 s, shoot 10 s with the phone next to the Ci, tap the disarm pop-up, and log every frame.
126. **What `A6 01` asks for, and what `A9` does with Metric.** `01` as limit only is Inferred. **How to answer:** set Units `0E` to `01` on the keypad, send `A9 23 00`, and note whether the Ci shows 35 or 56. Turn setting `17` off and on and look for a new `A6` value.
127. **Why the link drops.** Every session ended in CBError 6 after about 1 s of silence, parked too. **Lead:** on 2026-12-15 one drive had 56 drops in 18 minutes, and another had a 674 s session, the longest so far. **How to answer:** a 10-minute parked session with the official app alone, then the same with a third-party client alone, phone 30 cm from the Ci. Count drops in each.
128. **Why replies were doubled on one drive only.** **How to answer:** repeat a session with every other app's Bluetooth access turned off, and count `8B` replies per `82`.
129. **Does sensitivity decide whether locked-out records are sent?** They started 1 s after Auto changed to Highway, but the car was also closing on the sources. **How to answer:** parked near a locked-out source, 2 minutes in each sensitivity mode, with each change noted.
150. **Why did the Ci send two X records at once?** On 2026-12-15 it sent X at 10525 and 10511 MHz, both arrow 1, in seven frames in a row, next to a locked-out K. 10525 came first and lasted longer. One source or two, or a receiver image, I don't know. **How to answer:** one X source parked in front of the Ci for 60 s, then a second detector beside it, logging every `A9` record.
151. **Which sensitivity names go with `01` and `06` on the Ci?** Stepping from Highway round to Highway pushed `00`, `01`, `06`, `05`. `00` Auto and `05` Highway are Verified. `01` AutoNoX and `06` AutoLoK come from the Redline 360c map, Inferred. **How to answer:** step one value at a time on the keypad and film the Ci's screen with a clock in frame next to the log.
152. **What ends a mute from the Ci's own button?** Status went `0B` to `0F` on the press, held through a 12.6 s all clear, and went back to `0B` 7.3 s after the alerts cleared once and 22.6 s after the other time. **How to answer:** mute one alert, let it clear, and log `99` for 60 s. Repeat with a new alert arriving 5, 15, and 30 s after the clear.

## Escort MaxCam 360c

26. **Does `9E 00` unmute?** **How to answer:** mute a live alert with `F5 02 9E 01`, send `F5 02 9E 00`, and listen.
27. **Direction.** The `82` form has no direction byte. Does the MaxCam 360c ever switch to `A9`? **Lead:** the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=9) documents arrows and front and rear meters, so the detector knows direction. **How to answer:** rear and side sources, logging every alert frame.
28. **Lockout `80` and unlock `81`.** **Lead:** the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=13) documents a native TrueLock GPS filter with lockout and unlock from the mute button. Whether a client can reach it over BLE is a separate question. **How to answer:** as for the Redline 360c.
29. **Dash cam service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`.** **Mostly answered in 0.10.4:** the official app's full discovery found it with `b5e22df7` and `b5e22df8`, and it carries the M2's `AA 55` channel (`06`, `1F`, `07` replies seen). What is left: the camera setting names, and the `1F` reply. **How to answer:** a capture of the official app while changing each camera setting.
30. **Do speed updates stop the link drops?** **How to answer:** send `A9`, `AA`, and `AB` like the official app does and time the session.
31. **Are the setting numbers the same as the Redline 360c's?** **Mostly answered in 0.10.4:** the same 21 numbers, and the `8B` lists match the Max 360c Mk II's except Meter Mode `06` (no `05` or `07`) and Interface Mode `23` (`00 01`, not `01 02`). What is left: names from the official app. **How to answer:** a Drive Smarter settings sweep of the MaxCam 360c.
32. **A K and an X alert record.** **How to answer:** a door opener or a K and X source, logging `82`.
136. **Does the MaxCam 360c need encryption at all?** The official app logged in and read everything on an unencrypted link after the pairing was refused (2026-12-14). Whether a third-party client can skip pairing too, and whether alerts and writes work unencrypted, I don't know yet. **How to answer:** connect without pairing from a test client, log in, write one setting, and wait for an alert.
137. **MaxCam 360c Interface Mode `23`.** Its `8B` list is `00 01`, where the Max 360c Mk II allows `01 02`. What `00` and `01` are called on the MaxCam 360c I don't know yet. **How to answer:** toggle Interface Mode in the official app with the snoop log on.

## Escort Max 4

33. **What the non-`F5` notifications are.** 9 to 19 bytes after the login bursts, and 9 bytes right after each combined `99` status frame, different each time. **How to answer:** log raw notifications from a third-party client and check whether the bytes repeat, keep a fixed size, or change with the frame before them.
34. **What `b5e22dec` is for.** The official app doesn't use it. **How to answer:** read its properties and descriptors only. Don't write to it.
35. **Which part of the version `10.050\3.006` is the detector firmware.** **How to answer:** compare with the version the detector shows at power-on.
36. **An X record.** **How to answer:** an X source, logging `82`.
37. **Mute, unmute, and lockout.** The official app never sent `9E` to the Max 4. **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`. Lockout as for the Redline 360c.
38. **Does the official app see the 7.5 second re-challenge?** **How to answer:** a capture of the official app with the Max 4 alone for 5 minutes, counting `A1` frames.
130. **Does the official app show Ka Narrow 7 to 10 for the Max 4?** On 2026-12-13 those four switches were toggled under their labels and wrote b2 bit 6 and b3 bits 0 to 2. On 2026-12-14 the sweep notes say the Band Settings page showed Narrow 1 to 6 only, and nothing wrote b3. Whether the rows were really gone or just not scrolled to I don't know yet. **How to answer:** a screenshot of the whole Max 4 Band Settings page, scrolled to the end, with SuperWide off.

## Cobra RAD 700i

39. **Answered in 0.8.0.** The RAD 700i uses the same service and characteristic ids as the RAD 490i. Number kept so the others don't shift.
40. **Answered in 0.10.1.** Every setting the official app reads is named on the Cobra page, from writes in the official app. Number kept so the others don't shift.
41. **Does lockout need a GPS fix?** **Lead:** an `84` acknowledgment without a persistent lockout on the return pass is too weak to call a stored GPS point. A clear bit 5 can also come from Quiet Drive. **How to answer:** with Quiet Drive off, send `80` with and without a fix, and check band byte bit 5 on the next pass.
42. **What `6F` means in `84 6F` and `86 6F`.** **How to answer:** lock out and unlock on several bands and positions, and see if the byte ever changes.
43. **Band byte bit 5 on laser with Quiet Drive off.** **How to answer:** a laser alert with Quiet Drive off, logging the band byte.
44. **What the RAD 700i menu shows after a b4 `04` write.** X and K were confirmed in 0.10.1. The detector stores b4 `02` as `06` and `04` as `00`. Whether its own MultaRadar menu item agrees I don't know yet. **How to answer:** write b4 `02`, check the menu, write `04`, check the menu.
45. **Photo radar.** Does the RAD 700i alert on MultaRadar, and how does it look? **How to answer:** log records at a known photo radar site with MultaRadar on.
46. **Is the volume dial position reported?** **How to answer:** turn the dial and log `8A` and `99`.
47. **What `8A F7 F4` means**, sent after a button press with no alert. **How to answer:** press each button with no alert and log what follows.
48. **Why it sometimes stops advertising after a client loses power.** **How to answer:** cut a client's power mid-session and log the Cobra's adverts from a second scanner.

## Cobra RAD 490i

49. **Does the link need bonding?** The official app connected and logged in with no pairing. **How to answer:** from a client with no bond, turn on notifications on `b5e22deb` and send `F5 01 94`.
50. **Do other Cobra models send family byte `00` or `03`?** The RAD 700i sends `03`, the RAD 490i `00`. **How to answer:** the `95` reply from any other Cobra model.
51. **GPS and lockout.** `97` answers `81 00`. **Lead:** Cobra's [RAD 490i support page](https://support.cobra.com/support/solutions/articles/47001286583-cobra-rad490i) says Auto mode uses the phone's GPS. That fits `81 00`. It doesn't mention lockouts. **How to answer:** with the official app connected and location on, send `F5 01 80` on a live alert, then check band byte bit 5 on a return pass. Keep native lockout open until a return shows it held.
52. **Does `9E 00` unmute?** With auto mute on, status bit 2 stays set until the alert ends, so the link can't show it. **How to answer:** set auto mute off (`07` = `00`), mute then unmute in one long Ka alert, listen, and log `99`.
53. **Cruise Alert and Over Speed Alert stepping on the RAD 490i.** Only On (`14`, 20 mph) and Off (`00`) were tried here. **Lead:** on the RAD 700i Over Speed Alert stepped from 20 to 160 in steps of 5, each echoed. **How to answer:** step each up and down in the official app, log every `83` write, then write one mph value directly and read back `8A`.
54. **What `A6 03` means**, sent after the login where Escort models send `A6 01`. **How to answer:** log what follows `A6 03` with and without sending `A9` and `AB` once a second.
55. **An X record.** **How to answer:** an X source with X band on, logging `82`.
56. **Why it refuses a client after a client-side drop, and what clears it.** **How to answer:** drop the link from a client, then try a fresh random address, a second central, and a detector power cycle, in that order, noting which one connects.
57. **No write for a Voice off tap.** Voice Off writes `0A 00` and the `8A` echo confirms it (Verified, see the Cobra page). What's left: in one session the official app sent nothing when Voice was turned off. The app re-sends unchanged values elsewhere, so "it was already off" isn't a sure answer. **How to answer:** note the starting Voice state, read `84 00` fresh, then toggle Voice in the app with a screen recording and log the `83` writes.

### Cobra messages with no captured example yet

The Cobra page gives a real hex example for every message except these. Login bytes are withheld on purpose and aren't listed.

- **An X record in `82`.** Question 55.
- **A photo radar record in `82`** (band byte bit 6). Question 45 and shared question 2.
- **An `82` frame with several records.** Shared question 6.
- **`80` lockout on the RAD 490i**, and its reply. Question 51.

## Escort M2 dash cam (not a detector)

58. **Does the link need bonding?** The official app used it with no pairing. **How to answer:** from a client with no bond, read Device Information and turn on notifications on `b5e22df8`.
59. **Setting `0x21` bits and setting `0x22`.** **How to answer:** find the matching screens in the official app, change them one at a time, and log the `0A` writes.
60. **Value `0` for refresh rate, clip length, and resolution, and watermark bit `0x01`.** Offered but never written. **How to answer:** read `08` for each, then look for an app option that writes `0`.
61. **Speed units, GPS, and coordinate format encodings.** Matched by tap order only. **How to answer:** change each one alone and check the camera's screen or a recorded clip.
62. **SD card replies.** The middle byte of `12` and the `14` status values. **How to answer:** log `12` and `14` with no card, a full card, and a fresh card.
63. **What `06` returns** (`01 02 04`). **How to answer:** compare on a second M2 or after a firmware update.
64. **Why it advertises the Cobra service id.** Clients only need to filter it out. **How to answer:** scan other Escort cameras and see if they do the same.
101. **The first word of a type `1` allowed values reply.** Volume sent `1, 25, 25, 100` and auto shut off `1, 1, 1, 24`. **How to answer:** read `08` for every range setting and see if the first word ever differs from `1`.

Every M2 message on the page has a captured example. The `13` format request, driver ID text, and Wi-Fi details are withheld on purpose.

## Uniden R4, R4W, R8, R8W, R9W

65. **Band strings for X, POP, MRCT, and Gatso.** `K`, `KA`, `LASER`, and `MRCD` (on an R8W) have been seen. **How to answer:** an X or POP source, or a drive past a photo radar site with those bands on, logging alert slots.
66. **A live red-light camera warning.** **How to answer:** drive past a known red-light camera with GPS on and log telemetry.
67. **Telemetry fields 5 and 6**, and confirmation of fields 3 and 4. **Lead (0.10.7):** on our R8, field 6 was `D` only during the 13 seconds Dim was set to Auto and `N` with every other Dim value. Seen once. Field 4 read `0` in the first telemetry after most settings writes. **How to answer:** log telemetry with and without a GPS fix, at low supply voltage, and over the speed alert. For field 6, set Dim to Auto and back a few times on an R8 and an R4 and log telemetry.
68. **km/h speed and altitude units.** **Lead:** the [R9W manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=46) shows altitude in feet with mph and meters with km/h on the screen. Whether telemetry field 2 follows is open. **How to answer:** switch units in the menu and log telemetry while moving. For altitude, compare at one fixed spot in each unit, and skip readings right after the GPS fix arrives.
69. **Raw signal scale (field 4).** **How to answer:** log one source at several known distances.
70. **Laser gun number table (field 5).** Seen `1` and `16`. **Lead (0.10.8):** field 5 was `1` in all 942 R4 laser records on 2026-12-15, and no string the R4 sent carried a gun name. Field 1 isn't a gun ID, it's the jamming flag. So if the R4 shows or speaks a gun name, the phone only gets the number. **Lead (0.10.9):** our R8 sent `1` while an LTI 20/20 fired and `2` while a Stalker fired, 21 and 20 records on 2026-12-15, by my notes. So field 5 does change with the gun. Seen once per gun. **How to answer:** fire known guns and log field 5 with the name the detector shows.
71. **Mute state `4`, and what separates `5` from `3`.** **Lead:** the R9W manual documents learned lockouts, Auto Mute Memory ([page 41](https://uniden.info/download/ompdf/R9Wom.pdf#page=41)), and saved Mute Memory ([page 45](https://uniden.info/download/ompdf/R9Wom.pdf#page=45)). **How to answer:** a raw capture of a returning learned lockout and a returning manual lockout. **Capture wanted (R9W):** for a previously recorded event, keep every original slot, idle ones too. For each slot keep whether field 8 is present and what it holds, frequency, strength, direction, and mute value, all on one relative clock. Say whether the lockout existed before the pass or was saved during it: a `1` to `3` change on a return can happen with no new save.
72. **MRCD lockout.** **How to answer:** `BTreqMMEM:1,<f>` on a live MRCD alert, logging the reply.
73. **`BTdnGDEND` versus `RDrptMUTE` and `BTdnSDEND` versus `RDrptMMEM`.** Which firmware sends which? **Partly answered in 0.10.6:** the R4 on UI firmware 143 sends `RDrptMUTE:<arg>=<result>` and `RDrptMMEM:<op>=<result>,<f>`, for example `RDrptMUTE:1=1` and `RDrptMMEM:1=0,24151`, where the R4W, R8W, and R9W send `BTdnGDEND` and the R9W sends `BTdnSDEND`. Verified. The older inferred note left out the `=<result>` part. What's left: the R8, and whether any R8W firmware sends `RDrpt`. **How to answer:** the `0x2A26` and `0x2A28` strings plus the reply to a mute and a lockout.
74. **The rest of Settings 1.** **Mostly answered in 0.9.3** from a snoop log of the official app on our R8W: 85 settings with every value written, including GPS, Mute Memory options, colors, display mode, Dim, and the laser jammer settings. See Settings on the Uniden page. What's left is question 105, and the R9W direction bars.
75. **Settings 2.** All `ff` on the R8W and R4W. **How to answer:** read it on an R9W, R4, and R8.
76. **POI record format on real data.** **How to answer:** read POI near a known camera and compare with the documented layout. Share only the layout, never the records.
77. **What `BTdnSDSTR:1` means.** **Answered in 0.9.3.** It is the last reply to every `BTreqSETC` on an R8W, after `RDrespACK` and the Settings 1 notification, 389 times out of 389. Verified. Whether it can be `0` is question 107.
78. **The original R9 (non-W).** **How to answer:** a scan, the `0x2A26` string, and one alert.
79. **Does R4 telemetry notify?** **Answered in 0.10.3.** Yes. Our R4 (UI firmware 143) notified telemetry about once a second for 2 h 39 min with the official app subscribed, 9,392 notifications. Verified.
80. **Mute, unmute, and lockout on the R4 and R8, and lockout on the R4W and R8W.** **Partly answered for the R4 in 0.10.6:** mute and unmute get `RDrespACK`, then `RDrptMUTE:1=1` or `RDrptMUTE:0=1`, and field 7 goes to `2` and back to `1`. Verified. A lockout with no GPS fix got `RDrespACK` and `RDrptMMEM:1=0,24151`, refused, three times out of three. Verified. That it was refused for lack of a fix is my reading from using the R4, not something the reply says. What's left: an R4 lockout with a GPS fix, all three on the R8, and lockout on the R4W and R8W. **Partly answered for the R8 in 0.10.9:** mute and unmute get `RDrespACK`, then `RDrptMUTE:1=1` or `:0=1`, 11 of 11 on K, Ka, and laser on 2026-12-15, within 70 ms of the write. Verified. The R8's own mute button sends nothing on Response. What's left on the R8 is lockout (`RDrptMMEM` is the lead) and `BTreqMUTE:4` and `:3` with jammers. **How to answer:** send each command on a live K alert and log the reply and field 7.
81. **R9W duplicates in raw form.** **Why they happen is answered:** per my hands-on use, the R9W treats its front and rear antennas as separate detectors, so a close signal shows up as more than one record and a distant one may show up once. See the Uniden page. What's still open is the raw mapping below. **Lead:** the [R9W manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=45) deletes a saved mute by front, rear, or both. That alone can't show which slot group belongs to which antenna. **How to answer:** one K source in front, logging raw alert packets with a lockout set, so both groups and their mute states show. **Capture wanted:** the same slot-by-slot record as question 71, for one single source and for one known close pair, to test the 1 MHz merge rule. Keep the direction with every observation.
82. **Do the R4W, R9W, R4, and R8 use the same setting offsets as the R8W?** **Answered for the R4 in 0.10.3, lead for the R8.** The official app wrote 401 settings to our R4 with the R8W's indices, bytes, and value codes wherever both models have the setting. Verified. One R8 read matched every value on the app's Basic tab under the same map, as a read only. **Answered for the R8 in 0.10.7:** 329 writes from the official app, every index, byte, and value code the same as the R4 and R8W wherever both have the setting. Verified. What's left: the R4W and R9W. **How to answer:** a snoop log of the official app changing a few settings on each, matched to the Settings 1 notification.
102. **Display color Green on the R8W.** **Answered in 0.9.3.** The official app wrote `BTreqSETC:53=2` for Green and byte 53 went from `01` to `02`. The earlier `01` read was likely Amber still set. Verified.
105. **The R8W settings the snoop log missed.** Narrowed on 2026-12-15 (0.10.13): a re-sweep with the snoop log on wrote City Mode, Auto City Mode Speed, Speed Unit, X, K, and Ka Band, K and Ka POP, MRCD, Gatso, K and Ka Band Filter, TSF, Ka Frequency Voice, Rear X, K, and Ka Band Balance, K Block1 and 3 mode, and K Block1 to 3 direction. All are Verified on the R8W, with the same indices and codes as the R4 and R8. Still open on the R8W: K Block2 Filter Operate Mode (index 145), Auto Mute Memory, Limit Speed (only `100` over `100` written), Backlight, GMT, DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test, Laser Gun ID, and Laser Gun ID Voice. Also open: the value format of the filter frequency indices, the Ka filter mode codes past `1` Weak (and the R8W menu's -P item), and what indices 182 to 207 and bytes 198 to 227 hold. Index 0 is question 133. **Lead from the R4 (0.10.3) and R8 (0.10.7):** both give Verified indices and values for most of the open rows, so on the R8W they are Inferred until written there. **Lead from the re-sweep:** Speed Unit km/h converted byte 90 from 100 to 160 and mph put it back, so byte 90 holds Limit Speed in the current unit. Inferred until index 90 is written with a new value. **How to answer:** a snoop log of the official app while changing each open row one value at a time, with timed notes, then match each `BTreqSETC` to the Settings 1 notification after it.
106. **Which Device Information UUID holds which version string.** **Answered for the R4 and R8 in 0.10.3:** service discovery showed `0x2A26` reads `NA/NA/NA/NA/NA/NA/NA/NA` and `0x2A28` holds the model and module versions. Verified. Still open for the R8W. The R8W gave `R8W/144/...` and `REV/0/0/999/999/0/0/0/0/0/999/999/0/999/999/999`. The official app showed "H/W Rev: 0. 0. 0". **How to answer:** a capture that includes service discovery, or a read of `0x2A26`, `0x2A27`, and `0x2A28` by UUID.
107. **Does `BTdnSDSTR` ever carry `0`?** **How to answer:** send `BTreqSETC` with a value outside a setting's range, such as `BTreqSETC:65=9` on Scan Icon, and log the replies. Restore it after.
108. **The R8W with no jammers connected.** On 2026-12-10 the jammer bytes (21 to 27, 139, 140, 190 to 192) read `ff` while byte 20 read `01`. On 2026-12-14 with jammers they held values. **How to answer:** read Settings 1 and the firmware string with the jammers unplugged and again plugged in, and see whether field 7 (Laser I/F) changes. **Lead:** the R4 and R8 also read `124` in field 7, and their Laser TP byte read `00`. On 2026-12-15 the same R8 read `000` in field 7 and `999` in field 6 (question 140). **Lead (0.10.9):** after a power cycle with the jammers unplugged, the R8 read `999` in field 7, Laser TP (byte 20) read `ff`, and byte 18 read `01` (question 144). Seen once. **Lead (0.10.11):** with the jammers reseated the same R8 read `124` in field 7, byte 20 `01`, and byte 18 `ff`. Seen once.
109. **Do `BTreqMUTE:4` and `:3` change Laser TP Mode (byte 21)?** **Answered in 0.10.6 for the R4:** yes. `BTreqMUTE:4` sets byte 21 to `02` Receive and `BTreqMUTE:3` puts back the mode before (Pulse each time we sent it). Both got `RDrespACK` and a Settings 1 notification, and no `RDrptMUTE`. Verified on the R4. The R8W and R4W haven't been checked.
131. **When does R8 telemetry notify?** An earlier R8 session saw no telemetry notifications, so the page said to poll. Our R8 on UI firmware 145 notified about once a second with the official app subscribed on 2026-12-14 (378 in 6.5 minutes), and again on 2026-12-15 (7,352 in 2 h 4 min, longest gap 2.0 s). **Narrowed in 0.10.7:** with the official app it notifies every time we've looked. What's left is the third-party client case. **How to answer:** subscribe to telemetry from a third-party client and from the official app on the same R8, and count notifications for a minute each.
132. **The R8's last reply to `BTreqSETC`.** **Answered in 0.10.7:** `RDrptSETC:1`, like the R4. On 2026-12-15 all 329 writes from the official app got `RDrespACK`, a Settings 1 notification, then `RDrptSETC:1`, 0.23 to 0.30 s after the write. No `BTdnSDSTR`. Verified. Why the one write on 2026-12-14 got no `RDrptSETC` I don't know.
133. **What index 0 is.** The official app writes `BTreqSETC:0=0` and later `0=1` with no menu change, on the R8W, R4, and R8. Byte 0 reads `01` at rest. **Lead:** on the R4 the writes lined up with our helper reading the Basic tab and then the Expert tab, so it may be the app's tab. On the R8 byte 0 kept the `00` from the end of one session to the start of the next, and the app wrote `0=1` before the Expert sweep (0.10.7), so it's stored on the detector. **Lead from the R8W (0.10.13):** the app wrote `0=0` 10 s before our helper's first Basic row and `0=1` 10 s before its first Expert row. All 29 Basic changes came between them and all 59 Expert changes after, with no other index 0 write. Still no timed tap. **How to answer:** tap Basic, wait 10 s, tap Expert, with the snoop log on and the taps timed.
134. **R4 Laser Gun ID and Laser TP5.** **Answered in 0.10.5:** Laser TP5 is index 26 with the R8W values, and Laser Gun ID is index 19, `0` Off and `1` On.
135. **R8 jammer settings.** Its Laser TP byte reads `00` and the jammer bytes `ff`. **Narrowed in 0.10.7:** the official app's Expert tab on our R8 shows a Laser heading with no rows, not even the Laser TP switch, so the app can't turn them on. The jammer indices on the R8 stay Inferred from the R4 and R8W. **Lead (0.10.9):** Laser TP turned On and Off on the R8's own menu moved byte 20 and the bytes 21 to 27, 139, 140, and 190 to 192 between `ff` and values, as on the R4 and R8W. Seen once. **Answered in 0.10.11:** with the jammers reseated on 2026-12-15, the R8 read Laser TP On at connect and the official app showed the Laser rows. Laser TP Mode (21), Laser TP1 to TP6 Setting (22 to 27), Laser Gun ID Voice (138), Power Button Rx Mode (174, byte 190), and Any Button Rx Mode (175, byte 191) were each walked through every value. Same indices, bytes, and codes as the R4 and R8W, 43 of 43 writes. Verified. Laser Gun ID (19), Laser TP (20), the pulse times (139, 140), and Laser Rx Mode Tone (176) weren't written on the R8 (question 147).
138. **What R4 laser alert field 1 means.** **Answered in 0.10.8:** `02` means the jammers are jamming right now and `01` means they aren't, for any reason: receive only, Pulse mode's off phase, or just put back. It isn't a gun ID, and `01` doesn't mean receive only, so read field 8 for that. Verified on the R4 across three sessions and 935 records. The only exception: `02` with field 8 `-1` for 0.17 to 0.66 s right after a switch to receive only, 4 times. See Laser on the R4.
139. **Does the R4 report Pulse mode's automatic disarm?** **Answered in 0.10.8:** yes, only in alert field 1. With a 5 s on time, field 1 went from `02` to `01` 5.04 to 5.07 s after each jam started, 3 of 3 in two sessions. Field 8, Response, and Settings 1 stayed quiet. Verified.
140. **Why the R8's module versions changed.** Our R8 read `R8/145/113/126/107/20261110/116/124/113` on 2026-12-14 and `R8/145/113/126/107/20261110/999/000/113` on 2026-12-15, twice each day. Settings 1 was the same both days except byte 0. Fields 6 and 7 are Keypad and Laser I/F on the R8W. What changed on the detector I don't know yet. **Lead (0.10.9):** later on 2026-12-15, after a power cycle with the jammers unplugged, it read `R8/145/113/126/107/20261110/999/999/113`. **How to answer:** read `0x2A28` at each connect for a few days, noting any power cycle, firmware update, or accessory change, and compare with the app's Firmware Updates screen.
141. **Does Rear K Mute Mode set mute state `2`?** On 2026-12-15, parked with Rear K Mute Mode On, our R8 sent K alerts from the rear that went from `1` to `2` within a second with no app command, while side frames were mostly `1`. Nobody watched the detector's screen. **Lead (0.10.9):** after Rear K Mute Mode was turned Off (`BTreqSETC:79=0`) on 2026-12-15, rear K frames with no app mute stayed `1`, 12 of 12, where with it On one went to `2` in 0.53 s. The screen still wasn't recorded. **How to answer:** a rear K source with Rear K Mute Mode On, then Off, logging field 7 and noting what the screen shows.
142. **Do the R4's jammers jam with Laser TP Off?** With Laser TP Off on 2026-12-15, one R4 laser shot came in as `1,02,LASER,5,0,1,0,1` (jamming flag set) for 3 s and the next as `1,01,...`, with no field 8, the same timing as Pulse mode. Seen once. **How to answer:** with Laser TP Off, fire a 10 s burst and a second one 15 s later, note by ear whether the jammers jam, and log field 1.

143. **Does the R8 report its jammer link?** On 2026-12-15, with Laser TP On on the R8's own menu and no working jammer link, a laser shot put "laser interface disconnected" on the R8's screen and gave no laser alert. Over Bluetooth there was no laser record, nothing on Response, and no telemetry change, just two `0&0&0&0` notifications with no alert before them, which fit the shots in time. Seen once. **How to answer:** with the snoop log on, fire one shot at a timed moment with Laser TP On and the jammers unplugged, then again with them plugged in and working, and compare Alerts, Response, telemetry, and Settings 1.
144. **R8 Settings 1 byte 18, and byte 20 reading `ff`.** After a power cycle with the jammers unplugged on 2026-12-15, our R8's byte 18 went from `ff` to `01` and byte 20 (Laser TP) from `00` to `ff`. Byte 18 is `ff` on the R8W and isn't in the map. Seen once. **Lead (0.10.11):** later that day, with the jammers reseated, byte 18 read `ff` and byte 20 `01` at connect, and module versions field 7 read `124`. So bytes 18 and 20 may follow the jammer link. Seen once. **How to answer:** read Settings 1 after power cycles with the jammers plugged in and unplugged, and see whether bytes 18 and 20 follow the jammers.

145. **When does the R4 put `-1` in field 8 for a shot in receive mode?** On 2026-12-15 the tester meant shot 2 to be in Receive mode. It came in as `1,01,LASER,5,0,1,0,1,0`, field 8 `0`, and the R4 reported the switch (`RDrptMUTE:4=1`, Settings 1 byte 21 `02`) 5 s after the shot started. Earlier traces show `-1` after a switch. Whether shot 2 simply came before the switch took effect, I don't know yet. **How to answer:** switch to Receive, wait for `RDrptMUTE:4=1` and the Settings 1 notification, then fire and read field 8.
146. **Can an R4 or R8 laser record say which jammer head saw the laser?** With TP1 set to Front Rx and TP2 to Rear Rx, shots at each head gave identical field 6 and field 8 (`0`) on 2026-12-15, and Response `15005991` stayed `00 00`. R-Tach shows no direction either. Not in anything we captured. **How to answer:** the same two-head test on an R8, and a test with two heads hit at once.

147. **Which jammer rows does the R8 app show?** On 2026-12-15, with the jammers reseated and Laser TP Mode Constant, the sweep helper listed Laser Gun ID, Laser Gun ID Voice, Laser TP, Laser TP Mode, Laser TP1 to TP6, and both button Rx Mode rows. It listed no Laser Pulse Mode On or Off Time Set and no Laser Rx Mode Tone, though bytes 139, 140, and 192 held values (`01`, `00`, `04`). The R4 app shows all three. **How to answer:** set Laser TP Mode to Pulse in the R8 app, screenshot the whole Laser section, and write each row that shows up once with the snoop log on.

148. **What does the Redline 360c send when a lockout or unlock is made with its own mute button?** The official Android app's lock outs and unlocks on 2026-12-15 (`F5 01 80` and `F5 01 81`) got no reply frame and showed only in the alert records. A round with the detector's own button was done too, but the snoop log ended before it. I don't know yet whether the detector sends an `80 01` button event or a status change for it. **Lead:** on the Redline Ci 360c on 2026-12-15, an unlock with its own button sent `80 01` for each of two presses, the phone sent nothing, and the band byte got bit 5 back 0.30 s after the second press. Status stayed `0B`.

149. **What does the R8 do when a lockout is made with its own mute button?** The R8 round on 2026-12-15 was done, but the snoop log ended before it, so I have no alert records for it. The R4W's own-button lockout showed only as field 8 changing `6` to `3` to `6`. I also don't know what `BTreqSETC:87` is (values 0 and 40, written between R4W rounds).

### Uniden messages with no captured example yet

- **`SPEEDCAM` in telemetry field 1.** Question 66.
- **`BTreqUMRK`.** Not tried.

## Radenso DS1

83. **Does subscribing to Response first make alerts notify?** **How to answer:** subscribe to Response, then Settings 1, then Alerts, and log whether alerts notify.
84. **Radar alert text.** **How to answer:** log one K and one Ka slot, with direction, front and rear.
85. **Does low speed mute explain the self-muting?** **How to answer:** write `0` to byte 3, hold a steady alert, and log field 7.
86. **Display color byte 30.** One unit read Red while its screen looked Blue. **How to answer:** change the display color in the menu and diff Settings 1.
87. **Lockout with `BTreqMMEM`, and mute states 3 to 6.** **How to answer:** send `BTreqMMEM:1,<f>` on a K alert, check the next pass, then remove it.
88. **A first confirmed `BTreqSETC` write.** **How to answer:** write a harmless byte such as 65 (volume), read Settings 1 back, and restore it. Never 47, 53, or 54.
89. **Bytes 64 and 66, and the units of lockout limit and red-light auto mute.** **Lead:** the [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=8) gives the lockout radius as No Limit, 50, 100, 150, or 200 miles, and [page 9](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=9) gives red-light auto mute as Off, 55 to 70 mph in steps of 5, or 90 to 110 km/h in steps of 10. That settles the display units. The [Radenso Nexus source](https://github.com/nolimits-enterprises/RadensoNexus/blob/e04a49cbef5914ad6d0e56f7930687170752b9f6/app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java) writes the speed itself in both modes but labels both mph. The stored scale on a real DS1 and bytes 64 and 66 are still open. **How to answer:** one-change diffs from the DS1 menu, in mph and in km/h.
90. **Pairing-mode advertising marker.** **How to answer:** a scan while the DS1 is in pairing mode.
91. **Telemetry with a GPS fix, real voltage, and a camera warning.** **How to answer:** log telemetry while driving past a known camera.
92. **Photo radar alerts (MRCD, Gatso).** **How to answer:** enable both and log alerts at a known site.
93. **Why polled reads stall.** **How to answer:** poll one characteristic at a time with no overlap and time how long it runs.
103. **Does Settings 1 notify on a menu change?** Two 81-byte values 0.4 s apart differed only at byte 65 (volume 2 to 1), but the log doesn't show how the volume was changed. **Lead:** an R8W notifies the whole Settings 1 table after every `BTreqSETC` that changes a value, so the volume change was likely a write. **How to answer:** subscribe to Settings 1, change the volume on the DS1's own menu, and log any notification.

### Radenso DS1 messages with no captured example yet

Only idle telemetry, an all clear, and Settings 1 reads are on disk.

- **Any active alert slot**, including the laser alert the page shows. Question 84.
- **`BTreqMUTE:1` and `:0` on a DS1, and the replies.** **How to answer:** mute and unmute a live alert from a client and log the command, `RDrespACK`, and `BTdnGDEND`.
- **`BTreqSETC`.** Question 88.
- **`BTreqMMEM`.** Question 87.

## Valentine One Gen2

94. **A real photo radar alert row.** **How to answer:** enable the photo types in the user bytes, drive past a known photo radar site, and log `0x43` rows.
95. **`reqMuteOff` against Logic and Auto Mute on 4.1039.** **Answered from the spec in 0.9.1.** [ESP 3.016, page 30](https://github.com/ValentineResearch/AndroidESPLibrary2/blob/50fe7ba105b10adc69f29ac74053a17e3066c6e4/Specification/ESP%20Specification%203_016.pdf#page=30) gives different end conditions: a Logic override lasts until the V1 stops tracking alerts, and Auto Mute can resume when a new alert arrives. See Mute on the Valentine One page. Documented by the manufacturer. **Hardware check still wanted:** unmute a Logic-muted K alert, then bring in an overlapping second alert, and log the display mute bits. Repeat with Auto Mute.
96. **User byte writes from a client's own code.** **How to answer:** read the six user bytes, flip one bit, write all six back, read again, then restore.
97. **Battery voltage reply scale.** **Answered from the spec in 0.9.1.** The second byte is tenths: volts = first byte + second byte / 10, per the worked example in [ESP 3.016, page 39](https://github.com/ValentineResearch/AndroidESPLibrary2/blob/50fe7ba105b10adc69f29ac74053a17e3066c6e4/Specification/ESP%20Specification%203_016.pdf#page=39). Documented by the manufacturer. **Hardware check still wanted:** send `reqBatteryVoltage`, log the `63` reply, and compare with a meter at the V1's connector.
98. **Long characteristics on the built-in radio.** **How to answer:** send a request whose reply needs the long characteristic and log it.
99. **Does the built-in radio answer its own version request?** **How to answer:** send `reqVersion` addressed to the radio's device ID and log the reply.
104. **Does the V1 echo `reqMuteOn` and `reqMuteOff`?** It echoed `reqVersion` and `reqStartAlertData`. A display sent the mute requests many times, but no echo was logged. **How to answer:** log every raw notification for 2 seconds after a mute request.

### Valentine One messages with no captured example yet

The page has real frames for `01`, `41`, `02`, `31`, and `43`, and the request echo.

- **`34` reqMuteOn and `35` reqMuteOff.** Sent, but the bytes weren't logged. Question 104.
- **`36` reqChangeMode.** **How to answer:** change mode from a client and log the request and the next display packet.
- **`42` reqStopAlertData.**
- **`11` reqUserBytes, `12` respUserBytes, and `13` reqWriteUserBytes.** Question 96.
- **`62` reqBatteryVoltage and `63` respBatteryVoltage.** A display sent `62` thousands of times and logged no `63`. The scale is documented, the capture is still wanted. Question 97.

## AntiLaser Priority (ALP)

Everything here comes from one parked capture of our own ALP on 2026-12-14, through a third-party iPhone client. The official ALP app hasn't been captured yet.

110. **Disarm and jam-to-kill.** Is there a frame that tells the ALP to stop jamming, or to jam to kill, and does the ALP confirm it? None was sent or seen. **How to answer:** an Android HCI snoop log of the official ALP app while you use each jamming control, parked, with the time of every tap noted.
111. **Jam states.** Only `dir` `06` (front) and `07` (rear) were seen, with the ALP in its normal state. Does laser seen while not jamming use another value? **How to answer:** turn jamming off in the official app, shoot once front and once rear, and log the `90` frames.
112. **Park mode.** Does the ALP report park mode, and can a client turn it on? **How to answer:** switch park mode on and off in the official app, parked, and log every frame for 10 s around each change.
113. **Settings.** What do `90 0D`, `92 0A 05`, `92 0A 16`, and `92 32` hold? `90 0D` and `92 0A 05` change between profiles A, B, and C. How does the official app read and write a setting? **How to answer:** change one profile setting at a time in the official app and diff the frames. A list of what differs between your A, B, and C profiles helps too.
114. **What `90 02 00 12` means.** It came at start up and once after each profile change, and `90 03` came back about 0.8 s later. **How to answer:** log it next to the ALP's own lights or display.
115. **Does the ALP need a bond?** No ATT security error was seen. **How to answer:** connect from a phone with no bond and log every security prompt.
116. **Several wrong PINs.** One wrong PIN was rejected in 81 ms, the link stayed up, and the right PIN 9.4 s later worked. Is there a lockout after more? **How to answer:** three to five wrong PINs in a row, parked, then the right one, with times.
117. **Version and identity frames.** What do `10 01 06`, `97 05`, and `9B 06` hold? **How to answer:** read the firmware version in the official app and compare. Don't publish the `9B 06` digits until we know they aren't a serial.
118. **What is in `9E 08`?** It was constant for the whole parked session. **How to answer:** capture it at two parked places and while driving, and diff. Don't publish raw bytes until location is ruled out.
119. **Are `E0 01 00 61` and `04 05 09 12` needed?** **How to answer:** pause `E0 01` for 5, 10, and 30 s, and connect once without sending `04 05`.
120. **Front and rear at once.** What does the ALP send when both see laser? **How to answer:** two tester shots at the same time, front and rear.
121. **Real guns for the tester IDs.** Only the LTI TruSpeed S has been checked with a real gun. Do real ProLaser, Laser Atlanta, Stalker, and Marksman guns send `04`, `1F`, `12`, and `01`? **How to answer:** shoot each real gun once front and once rear and log the `90` frames.

### ALP messages with no captured example yet

- **PIN write and PIN reply.** Withheld on purpose, not missing.
- **`9B 06`, `97 05`, and `9E 08`.** Captured, but withheld until questions 117 and 118 are answered.
- **Any frame from the official ALP app.** **How to answer:** an Android HCI snoop log of the official app doing the same steps.
