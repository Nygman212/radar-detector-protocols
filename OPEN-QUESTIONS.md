# Open questions

Everything we don't know yet, grouped by detector. Each item says what would answer it. If you own one of these detectors, pick one and send a capture. See `CAPTURING.md` for how, and strip Bluetooth addresses and GPS data before you share anything.

Run every test parked, on your own detector. Note original settings before changing them, and put them back after.

## Shared Escort `F5` protocol (Redline 360c, MaxCam 360c, Max 4, Cobra RAD 700i, Cobra RAD 490i)

1. **Does the frequency rule hold for K and X?** Only one Ka source has been checked against a reference. **How to answer:** log one K and one X source with a second detector or a known gun beside it, and compare.
2. **Photo radar records.** Band byte bit 6 (MultaRadar, Gatso) has never been seen on a real signal. **How to answer:** enable MultaRadar in the band settings and log alert records at a known photo radar site.
3. **Status byte bit 3 (`0x08`).** Set in some sessions, clear in others. **How to answer:** log `99` at idle, during an alert, with and without GPS fix, and after a power cycle.
4. **Why status bit 2 sometimes stays clear after a working mute.** **How to answer:** mute from a third-party client and from the official app on the same alert type, and log `99` and `9E` for both.
5. **What `AE`, `AD`, `AF`, and `8F` mean.** The official app sends `AE` after each alert ends and `AD` near the end of some alerts. **How to answer:** a capture of the official app with every tap and alert timed, so each frame lines up with an action.
6. **Several records in one `82` frame.** **How to answer:** two sources at once (for example K and Ka) on a MaxCam or Cobra, logging the `82` frames.
7. **More than one bonded phone.** **How to answer:** bond two phones, then connect each in turn and note whether the first still works.
8. **Untested Escort models.** Max 360, Max 360c, Max 360 MKII, and Redline Ci 360c. **How to answer:** a scan for service `b5e22de9-31ee-42ab-be6a-9be0837aa344`, the `95` model reply, and one alert from the official app.
9. **Which reply answers which official app request.** After the login the app sends `99`, `AF`, `8C`, `95`, and `92` as requests, and the detector sends `85`, `AB`, `8F`, `9B`, and `97`. The pairing comes from request order only. **How to answer:** send each request alone with a 1 second gap and log the reply.

## Escort Redline 360c

10. **Direction in the `A9` record.** **How to answer:** hold one K source in front, then behind, then to the side, and log r3 of each record.
11. **Are the extra Ka records receiver images?** **How to answer:** log one Ka source at several distances and count the records and their spacing.
12. **Lockout `80` and unlock `81`.** **How to answer:** send `F5 01 80` during a live K alert with a GPS fix, check the next pass, then `F5 01 81`.
13. **Band byte bit 5.** Only seen set so far. **How to answer:** log records on a returning locked-out K alert.
14. **Band block b0 bit 1.** A band toggle, off by default. Which band is it? **How to answer:** toggle each band in the official app's menu one at a time and log the `85` write.
15. **Setting `08` value names, and the meaning of `10` and `17`.** **How to answer:** change each on the detector's own menu, one at a time, and log the `8A` dump.
16. **Laser shifter value `03` and pilot `04` mapping.** **How to answer:** set each value from the detector's menu and log `8A`.
17. **Cruise alert and over speed below the current value.** The official app sends `00` when stepping down. Does the Redline accept, for example, `13 28` (40 mph) written directly after 50? **How to answer:** write it and read back `8A`.
18. **Name of K filter id `06`.** **How to answer:** toggle each K filter item in the menu and log the `D0` write.
19. **A full session from a third-party client.** Ours paired but hasn't completed a session with a Redline yet. **How to answer:** a capture from any non-official client that reaches a successful login on a Redline.
20. **Which Device Information string is the detector firmware**, `2.1` or `8.43`. **How to answer:** compare with the version shown at power-on with MRK and MUTE held.

## Escort MaxCam 360c

21. **Does `9E 00` unmute?** **How to answer:** mute a live alert with `F5 02 9E 01`, send `F5 02 9E 00`, and listen.
22. **Direction.** The `82` form has no direction byte. Does the MaxCam ever switch to `A9`? **How to answer:** rear and side sources, logging every alert frame.
23. **Lockout `80` and unlock `81`.** **How to answer:** as for the Redline.
24. **Dash cam service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60`.** How to reach it and what it accepts. **How to answer:** a full service dump after connecting, and a capture of the official app while pressing emergency clip and microphone.
25. **Do speed updates stop the link drops?** **How to answer:** send `A9`, `AA`, and `AB` like the official app does and time the session.
26. **Are the setting numbers the same as the Redline's?** **How to answer:** `82` reads for every number, then one-change diffs.
27. **A K and an X alert record.** **How to answer:** a door opener or a K and X source, logging `82`.

## Escort Max 4

28. **What the non-`F5` notifications are.** 9 to 19 bytes after the login bursts, and 9 or 13 bytes right after each combined `99` status frame, different each time. **How to answer:** log raw notifications from a third-party client and check whether the bytes repeat, keep a fixed size, or change with the frame before them.
29. **What `b5e22dec` is for.** The official app doesn't use it. **How to answer:** read its properties and descriptors only. Don't write to it.
30. **Setting `2A`.** **How to answer:** change each Max 4 menu item once and log which `8A 2A` changes.
31. **Meter mode value names**, including `01`. **How to answer:** step meter mode on the detector and log `8A 06` with the name shown on screen.
32. **Which part of the version `10.050\3.006` is the detector firmware.** **How to answer:** compare with the version the detector shows at power-on.
33. **K, X, and laser records.** **How to answer:** a K door opener and a laser gun, logging `82`.
34. **Mute, unmute, and lockout.** **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`. Lockout as for the Redline.

## Cobra RAD 700i

35. **Service and characteristic UUIDs.** The RAD 490i uses `2a668fa4-2902-4468-8568-3ebe69a930a0` with `b5e22dea` and `b5e22deb`. Is the RAD 700i the same? **How to answer:** a scan and GATT dump with every phone's Bluetooth off.
36. **Unmapped settings** `02`, `0A`, `0E`, `10`, `14`, `15`, `24`, `26`, `28`, `2B`, `2C`. **How to answer:** change one menu item on the detector and log the `8A` dump before and after.
37. **Does lockout need a GPS fix?** **How to answer:** send `80` with and without a fix, and check band byte bit 5 on the next pass.
38. **What `6F` means in `84 6F` and `86 6F`.** **How to answer:** lock out and unlock on several bands and positions, and see if the byte ever changes.
39. **Band byte bit 5 on laser with Quiet Drive off.** **How to answer:** a laser alert with Quiet Drive off, logging the band byte.
40. **Band block b0 bit 0 (Expand), and separate MRCD and MRCT.** **How to answer:** toggle Expand and read back `8C`. Write b4 `02` and `04` and see what the detector's menu shows.
41. **Cruise alert `00`.** Off is assumed. **How to answer:** turn cruise alert off in the menu and log `8A`.
42. **Photo radar.** Does the RAD 700i alert on MultaRadar, and how does it look? **How to answer:** log records at a known photo radar site with MultaRadar on.
43. **Is the volume dial position reported?** **How to answer:** turn the dial and log `8A` and `99`.
44. **What `8A F7 F4` means**, sent after a button press with no alert. **How to answer:** press each button with no alert and log what follows.
45. **Why it sometimes stops advertising after a client loses power.** **How to answer:** cut a client's power mid-session and log the Cobra's adverts from a second scanner.

## Cobra RAD 490i

46. **Does the link need bonding?** The official app connected and logged in with no pairing. **How to answer:** from a client with no bond, turn on notifications on `b5e22deb` and send `F5 01 94`.
47. **Do other Cobra models send family byte `00` or `03`?** The RAD 700i sends `03`, the RAD 490i `00`. **How to answer:** the `95` reply from any other Cobra model.
48. **GPS and lockout.** `97` answers `81 00`. **How to answer:** check the manual or screen for GPS, then send `F5 01 80` on a live alert and check band byte bit 5 on the next pass.
49. **Status bit 2 during alerts.** It set about 1 second into each Ka alert with auto mute on. **How to answer:** set auto mute off (`07` = `00`) and repeat a Ka alert. If status stays `03`, bit 2 shows auto mute.
50. **Unmapped settings** `02`, `0A`, `0E`, `14`, `15`, `24`, `2B`, `2C`. **How to answer:** change each in the menu or the official app and log the `8A` dump before and after.
51. **What `A6 03` means**, sent after the login where Escort models send `A6 01`. **How to answer:** log what follows `A6 03` with and without sending `A9` and `AB` once a second.
52. **Mute and unmute.** **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`.
53. **K, X, and laser records**, and whether laser carries the pulse rate like the RAD 700i. **How to answer:** a K source and a laser gun, logging `82`.

## Escort M2 dash cam (not a detector)

54. **Does the link need bonding?** The official app used it with no pairing. **How to answer:** from a client with no bond, read Device Information and turn on notifications on `b5e22df8`.
55. **Camera events over BLE.** None seen while detectors alerted. **How to answer:** trigger an impact or manual save on the M2 and log notifications on every characteristic.
56. **Camera service commands.** What service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60` and the other M2 characteristics accept. **How to answer:** use the official app's live view and settings screens while logging.
57. **Why it advertises the Cobra service id.** Clients only need to filter it out. **How to answer:** scan other Escort cameras and see if they do the same.

## Uniden R4, R4W, R8, R8W, R9W

58. **Band strings for X, POP, MRCD, MRCT, and Gatso.** Only `K`, `KA`, and `LASER` have been seen. **How to answer:** an X or POP source, or a drive past a photo radar site with those bands on, logging alert slots.
59. **A live red-light camera warning.** **How to answer:** drive past a known red-light camera with GPS on and log telemetry.
60. **Telemetry fields 5 and 6**, and confirmation of fields 3 and 4. **How to answer:** log telemetry with and without a GPS fix, at low supply voltage, and over the speed alert.
61. **km/h speed and altitude units.** **How to answer:** switch units in the menu and log telemetry while moving.
62. **Raw signal scale (field 4).** **How to answer:** log one source at several known distances.
63. **Laser gun number table (field 5).** Seen `1` and `16`. **How to answer:** fire known guns and log field 5 with the gun's name.
64. **Mute state `4`, and what separates `5` from `3`.** **How to answer:** a raw capture of a returning learned lockout and a returning manual lockout.
65. **MRCD lockout.** **How to answer:** `BTreqMMEM:1,<f>` on a live MRCD alert, logging the reply.
66. **`BTdnGDEND` versus `RDrptMUTE` and `BTdnSDEND` versus `RDrptMMEM`.** Which firmware sends which? **How to answer:** the `0x2A26` and `0x2A28` strings plus the reply to a mute and a lockout.
67. **The rest of Settings 1.** Only bytes 1 and 53 are mapped. **How to answer:** read Settings 1, change one menu item on the detector, read again, and diff. GPS, gun ID, Mute Memory, colors, display mode, units, time zone, Dim, and the R9W direction bars are all open.
68. **Settings 2.** All `ff` on the R8W and R4W. **How to answer:** read it on an R9W, R4, and R8.
69. **POI record format on real data.** **How to answer:** read POI near a known camera and compare with the documented layout. Share only the layout, never the records.
70. **What `BTdnSDSTR:1` means.** **How to answer:** note what the detector was doing each time it appears.
71. **The original R9 (non-W).** **How to answer:** a scan, the `0x2A26` string, and one alert.
72. **Does R4 telemetry notify?** **How to answer:** subscribe and count notifications for a minute.
73. **Mute, unmute, and lockout on the R4 and R8, and lockout on the R4W and R8W.** **How to answer:** send each command on a live K alert and log the reply and field 7.
74. **R9W duplicates in raw form.** **How to answer:** one K source in front, logging raw alert packets with a lockout set, so both groups and their mute states show.
75. **Do the R4W, R9W, R4, and R8 use the same setting offsets as the R8W?** **How to answer:** read Settings 1, change sensitivity on the detector, read again, and diff.

## Radenso DS1

76. **Does subscribing to Response first make alerts notify?** **How to answer:** subscribe to Response, then Settings 1, then Alerts, and log whether alerts notify.
77. **Radar alert text.** **How to answer:** log one K and one Ka slot, with direction, front and rear.
78. **Does low speed mute explain the self-muting?** **How to answer:** write `0` to byte 3, hold a steady alert, and log field 7.
79. **Display color byte 30.** One unit read Red while its screen looked Blue. **How to answer:** change the display color in the menu and diff Settings 1.
80. **Lockout with `BTreqMMEM`, and mute states 3 to 6.** **How to answer:** send `BTreqMMEM:1,<f>` on a K alert, check the next pass, then remove it.
81. **A first confirmed `BTreqSETC` write.** **How to answer:** write a harmless byte such as 65 (volume), read Settings 1 back, and restore it. Never 47, 53, or 54.
82. **Bytes 64 and 66, and the units of lockout limit and red-light auto mute.** **How to answer:** one-change diffs from the DS1 menu.
83. **Pairing-mode advertising marker.** **How to answer:** a scan while the DS1 is in pairing mode.
84. **Telemetry with a GPS fix, real voltage, and a camera warning.** **How to answer:** log telemetry while driving past a known camera.
85. **Photo radar alerts (MRCD, Gatso).** **How to answer:** enable both and log alerts at a known site.
86. **Why polled reads stall.** **How to answer:** poll one characteristic at a time with no overlap and time how long it runs.

## Valentine One Gen2

87. **A real photo radar alert row.** **How to answer:** enable the photo types in the user bytes, drive past a known photo radar site, and log `0x43` rows.
88. **`reqMuteOff` against Logic and Auto Mute on 4.1039.** **How to answer:** unmute a Logic-muted K alert and log the display mute bits.
89. **User byte writes from a client's own code.** **How to answer:** read the six user bytes, flip one bit, write all six back, read again, then restore.
90. **Battery voltage reply scale.** Tenths or hundredths in the second byte. **How to answer:** send `reqBatteryVoltage` and compare with a meter.
91. **Long characteristics on the built-in radio.** **How to answer:** send a request whose reply needs the long characteristic and log it.
92. **Does the built-in radio answer its own version request?** **How to answer:** send `reqVersion` addressed to the radio's device ID and log the reply.
