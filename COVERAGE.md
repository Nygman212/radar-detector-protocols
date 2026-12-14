# Coverage

What we know for each detector model and feature, and the bench test that would close each gap.

Status words:

- **Verified.** We saw it on our own detector.
- **Inferred.** Our reasoning, public notes, a manual, or a published spec, not yet seen on our own unit.
- **Unknown.** Not seen, or the evidence conflicts.
- **Not applicable.** The model doesn't have the feature.

Evidence types are the ones in the README. Details live in each family's `PROTOCOL.md`. Run every test parked, on your own detector, and note original settings before changing them.

Features: connect and login, alerts, direction and arrows, photo radar, mute, unmute, lockout, settings, dash cam.

## Uniden R4W

- **Connect and login: Verified**, bench capture. Just Works bonding in BT Pairing mode. No app login. Test: none needed.
- **Alerts: Verified**, bench capture. K, Ka, laser, and jammer states. Test: capture X and POP sources to learn their band strings.
- **Direction and arrows: Not applicable.** No arrows. The direction field is always `0`. Verified, bench capture.
- **Photo radar: Unknown.** The `SPEEDCAM` telemetry format is Verified on an R-series unit, model not recorded. MRCD, MRCT, and Gatso band strings are Unknown. Test: drive past a known photo enforcement site with GPS on and those bands enabled, and log telemetry and alerts.
- **Mute: Verified**, bench capture. `BTreqMUTE:1`. Test: none needed.
- **Unmute: Inferred.** `BTreqMUTE:0` is Verified on an R-series unit, model not recorded. Test: mute a live K alert, send `BTreqMUTE:0`, and log field 7 going from `2` to `1`.
- **Lockout: Inferred.** Verified on the R9W only. Test: send `BTreqMMEM:1,<f>` on a K door opener alert, confirm mute state `3` on the next pass, then remove it with `BTreqMMEM:0,<f>`.
- **Settings: Inferred.** Settings 2 reads all `ff` (Verified). Writes are Verified on the R8W only. Test: read Settings 1, change sensitivity on the detector, read again and diff, then write it back with `BTreqSETC` and confirm.
- **Dash cam: Not applicable.**

## Uniden R8W

- **Connect and login: Verified**, bench capture. Test: none needed.
- **Alerts: Verified**, bench capture. Test: capture X and POP sources for band strings.
- **Direction and arrows: Verified**, bench capture. Front, side, and rear. Test: none needed.
- **Photo radar: Unknown.** As for the R4W. Test: log telemetry and alerts at a known photo enforcement site.
- **Mute: Verified**, bench capture. Test: none needed.
- **Unmute: Inferred.** As for the R4W. Test: mute and unmute a live alert, log field 7.
- **Lockout: Inferred.** Verified on the R9W. Public notes report a different reply (`RDrptMMEM`) on an R8W. Test: lock out and remove a K alert, record which reply arrives.
- **Settings: Verified** for sensitivity (byte 1) and display color (byte 53), bench capture. The rest are Unknown. Test: one-change diffs for each unmapped menu item.
- **Dash cam: Not applicable.**

## Uniden R9W

- **Connect and login: Verified**, bench capture. Test: none needed.
- **Alerts: Verified**, bench capture. Eight slots in two groups. One signal often appears in both groups, up to about 1 MHz apart, sometimes with different mute states (Inferred, decoded drive log). Test: raw capture of one K source with a lockout, logging both groups. Capture X and POP sources for band strings.
- **Direction and arrows: Verified**, bench capture, including laser. Test: none needed.
- **Photo radar: Unknown.** As for the R4W. Test: log telemetry and alerts at a known photo enforcement site.
- **Mute: Verified**, bench capture. Test: none needed.
- **Unmute: Inferred.** As for the R4W. Test: mute and unmute a live alert, log field 7.
- **Lockout: Verified**, bench capture. Lock and unlock by frequency, state `3` on a returning signal. Test: none needed. MRCD lockout encoding is still Unknown.
- **Settings: Inferred.** Same table as the R8W is assumed. Test: one-change diffs on the R9W, including the direction bars setting.
- **Dash cam: Not applicable.**

## Uniden R4

- **Connect and login: Verified**, bench capture. Slow to accept a connection after the other side restarts, up to about 90 seconds. Whether telemetry notifies is Unknown (our notes conflict). Test: subscribe to telemetry and count notifications for a minute.
- **Alerts: Verified**, bench capture. Four slots, same format as the R4W. Test: capture X and POP sources for band strings.
- **Direction and arrows: Inferred** absent. No arrows, by analogy with the R4W. Test: one radar source in front, log field 6.
- **Photo radar: Unknown.** As for the R4W. Test: log telemetry and alerts at a known photo enforcement site.
- **Mute: Inferred.** Verified on the R8W, R4W, and R9W. Test: send `BTreqMUTE:1` during a live alert and log the reply and field 7.
- **Unmute: Inferred.** Test: send `BTreqMUTE:0` after a mute and log field 7.
- **Lockout: Inferred.** Test: lock out and remove a K alert.
- **Settings: Inferred.** Test: read Settings 1, make one change on the detector, diff.
- **Dash cam: Not applicable.**

## Uniden R8 (original)

- **Connect and login: Verified**, bench capture. Telemetry never notifies, so poll it. Test: none needed.
- **Alerts: Verified**, bench capture. Alerts notify. Test: capture X and POP sources.
- **Direction and arrows: Verified**, bench capture. Test: none needed.
- **Photo radar: Unknown.** As for the R4W. Test: log polled telemetry and alerts at a known photo enforcement site.
- **Mute: Inferred.** Verified on the R8W, R4W, and R9W. Test: send `BTreqMUTE:1` during a live alert and log the reply and field 7.
- **Unmute: Inferred.** Test: send `BTreqMUTE:0` after a mute and log field 7.
- **Lockout: Inferred.** Test: lock out and remove a K alert.
- **Settings: Inferred.** Test: read Settings 1, make one change on the detector, diff.
- **Dash cam: Not applicable.**

## Valentine One Gen2

- **Connect and login: Verified**, bench capture. No pairing, no login. Write the CCCD explicitly. Test: none needed.
- **Alerts: Verified**, bench capture. Alert table rows on `0x43`. Test: none needed.
- **Direction and arrows: Verified**, bench capture. Test: none needed.
- **Photo radar: Inferred**, published spec. Photo type in row byte 6, bits 0 to 3, firmware 4.1037 and newer. Not seen on a real signal. Test: enable the photo types in the user bytes, drive past a known photo radar site, and log `0x43` rows.
- **Mute: Verified**, bench capture. `reqMuteOn`. Test: none needed.
- **Unmute: Verified**, bench capture. `reqMuteOff`. Its effect on Logic and Auto Mute on 4.1039 is Inferred. Test: unmute a Logic-muted K alert and log the display mute bits.
- **Lockout: Not applicable.** No lockouts in the detector. Verified by absence. Apps do them.
- **Settings: Inferred**, published spec. User byte writes relayed from a phone app worked (Verified, app behavior). Test: read the six user bytes, flip one bit from our own code, write all six back, read again, then restore.
- **Dash cam: Not applicable.**

## Escort Max 4

Not tested. Whether it uses the Escort `F5` protocol is Unknown.

- **Connect and login: Unknown.** Test: Mac scan for service `b5e22de9-31ee-42ab-be6a-9be0837aa344`, then pair from our display with a fresh bond, run the login, and read `95` and `92`.
- **Alerts: Unknown.** Test: K door opener, log whether alerts arrive as `82` or `A9`.
- **Direction and arrows: Unknown.** Whether this model has arrows is Unknown from our evidence. Treat direction as absent until shown otherwise. Test: check the manual, then front and rear sources while logging alert records.
- **Photo radar: Unknown.** Test: log alert records at a known photo enforcement site, look for band byte bit 6.
- **Mute: Unknown.** Test: send `F5 02 9E 01` during a live alert.
- **Unmute: Unknown.** Test: send `9E 00`, then a second `9E 01`, during a live muted alert.
- **Lockout: Unknown.** Test: send `80` during a live K alert, check the next pass, then `81`.
- **Settings: Unknown.** Test: `F5 02 84 00`, then one-change diffs.
- **Dash cam: Not applicable.** Not a dash cam model.

## Escort Max 360

Not tested. A public SmartCord serial log exists for this model, which is a wired link, not BLE.

- **Connect and login: Unknown.** Test: as for the Max 4.
- **Alerts: Unknown** over BLE. Band and direction tables are Inferred from the serial log. Test: K door opener over BLE, log the alert form.
- **Direction and arrows: Unknown** over BLE. Arrows on the detector are Inferred from the 360 product line. Test: front, side, and rear sources while logging records.
- **Photo radar: Unknown.** Test: log records at a known photo enforcement site.
- **Mute: Unknown.** Test: `9E 01` during a live alert.
- **Unmute: Unknown.** Test: `9E 00` and a second `9E 01` during a muted alert.
- **Lockout: Unknown.** Test: `80` then `81` on a live K alert.
- **Settings: Unknown.** Test: `84`, then one-change diffs.
- **Dash cam: Not applicable.** Not a dash cam model.

## Escort Max 360c

Not tested.

- **Connect and login: Unknown.** Test: as for the Max 4.
- **Alerts: Unknown.** Test: K door opener, log the alert form.
- **Direction and arrows: Unknown** over BLE. Arrows on the detector are Inferred from the 360 product line. Test: front, side, and rear sources.
- **Photo radar: Unknown.** Test: log records at a known photo enforcement site.
- **Mute: Unknown.** Test: `9E 01` during a live alert.
- **Unmute: Unknown.** Test: `9E 00` and a second `9E 01` during a muted alert.
- **Lockout: Unknown.** Test: `80` then `81` on a live K alert.
- **Settings: Unknown.** Test: `84`, then one-change diffs.
- **Dash cam: Not applicable.** Not a dash cam model.

## Escort Max 360 MKII

Not tested.

- **Connect and login: Unknown.** Test: as for the Max 4.
- **Alerts: Unknown.** Test: K door opener, log the alert form.
- **Direction and arrows: Unknown** over BLE. Arrows on the detector are Inferred from the 360 product line. Test: front, side, and rear sources.
- **Photo radar: Unknown.** Test: log records at a known photo enforcement site.
- **Mute: Unknown.** Test: `9E 01` during a live alert.
- **Unmute: Unknown.** Test: `9E 00` and a second `9E 01` during a muted alert.
- **Lockout: Unknown.** Test: `80` then `81` on a live K alert.
- **Settings: Unknown.** Test: `84`, then one-change diffs.
- **Dash cam: Not applicable.** Not a dash cam model.

## Escort Redline 360c

- **Connect and login: Verified**, HCI snoop of the official app and bench capture. Never leave a session without the login, or the detector may refuse the client for a while. Test: none needed.
- **Alerts: Verified**, bench capture. `A9` long form, one to three records per frame, live Ka, K, and laser. One close Ka source can show up as several Ka records about 40 MHz apart (Verified, HCI snoop). That the extras are receiver images is Inferred. Test: log one Ka source at several distances and count the records. Capture X and POP to check the band table further.
- **Direction and arrows: Unknown.** The detector has arrows (Inferred, manual's arrow mode). Where `A9` carries direction is Unknown. Test: hold one K source in front, then behind, then to the side, and log r3 of each record.
- **Photo radar: Unknown.** Band byte bit 6 second table is Inferred, public notes. Test: enable MultaRadar in the band enables, log `A9` records at a known MRCD or Gatso site.
- **Mute: Inferred.** The official app sends `9E` (Verified, HCI snoop), though with a Cobra connected at the same time it sent mute only to the Cobra. Unmute failed from two clients on a live alert (Verified, app behavior), so no separate unmute is Inferred. Test: send `F5 02 9E 01` during a live K alert, note whether the audio stops, and log any frame that changes.
- **Unmute: Not available as far as we know.** Unmute failed on a live alert (Verified, app behavior). That there is no separate unmute is Inferred. Test: during a muted alert, send `9E 00`, then a second `9E 01`, and note the audio after each.
- **Lockout: Inferred**, public notes. `80` lock, `81` unlock. Not tried. Test: send `80` during a live K door opener alert, check it stays quiet on the next pass, then send `81`.
- **Settings: Unknown** mapping. Setting info reads by the official app are Verified, HCI snoop. Test: read all with `84`, change one menu item on the detector, read again, and diff.
- **Dash cam: Not applicable.**

## Escort Redline Ci 360c

Not tested. This is an installed system, so BLE may differ from the windshield Redline.

- **Connect and login: Unknown.** Test: Mac scan for the Escort service, then pair from our display and run the login.
- **Alerts: Unknown.** Test: K door opener, log the alert form.
- **Direction and arrows: Unknown** over BLE. Arrows on the display are Inferred from the 360 product line. Test: front, side, and rear sources.
- **Photo radar: Unknown.** Test: log records at a known photo enforcement site.
- **Mute: Unknown.** Test: `9E 01` during a live alert.
- **Unmute: Unknown.** Test: `9E 00` and a second `9E 01` during a muted alert.
- **Lockout: Unknown.** Test: `80` then `81` on a live K alert.
- **Settings: Unknown.** Test: `84`, then one-change diffs.
- **Dash cam: Not applicable.** Not a dash cam model.

## Escort MaxCam 360c

- **Connect and login: Verified**, bench capture. Fresh bond each time, login both ways. Test: none needed.
- **Alerts: Verified**, bench capture with a test app. `82` short form, live Ka and laser. Strength in steps of 6. Laser frequency field `00 00`. Test: a K source, and two sources at once.
- **Direction and arrows: Unknown.** The detector has an arrow mode setting (Verified, bench capture). The `82` form has no direction byte. Test: rear and side sources, check whether direction appears or the detector switches to `A9`.
- **Photo radar: Unknown.** Test: log records at a known photo enforcement site, look for band byte bit 6.
- **Mute: Verified**, bench capture with a test app. `F5 02 9E 01` muted a live alert and the MaxCam echoed it in 0.3 to 0.7 seconds. Test: none needed.
- **Unmute: Not available as far as we know.** No unmute seen to work. `9E 00` echoes (Verified), with no unmute effect seen. Inferred. Test: during a muted alert, send `9E 00`, then a second `9E 01`, and note the audio after each.
- **Lockout: Inferred**, public notes. Test: `80` then `81` on a live K alert.
- **Settings: Verified**, bench capture. Read, allowed values, and a sensitivity write and restore. Most value names are Inferred. Test: one-change diffs for the unmapped items.
- **Dash cam: Unknown.** Second service `c46b558b-8dbb-46a8-a991-d0b6ea0ddd60` is advertised (Verified, Mac scan) but wasn't found after connecting. Test: a full service dump from our display, then an HCI snoop of the official app while pressing emergency clip and microphone.

## Cobra RAD 700i

- **Connect and login: Verified**, HCI snoop and bench capture. Same `F5` login as Escort. Our own display connects, logs in, reads settings, and gets alerts. It advertises as `RAD 700i` (Verified, bench capture). Service UUIDs are Unknown from our own evidence. Test: with every phone's Bluetooth off, Mac scan and GATT dump.
- **Alerts: Verified**, HCI snoop. `82` short form, 4-byte records, Ka, K, and laser. Strength in steps of 6. The laser record carries the gun's pulse rate, read with the seven-bit rule (125, 100, 128, and 185 pps seen, Verified, HCI snoop). Test: two sources at once to see several records in one frame.
- **Direction and arrows: Not applicable.** No arrows in the manual (Inferred, manual). No direction byte (Verified, HCI snoop).
- **Photo radar: Unknown.** The manual lists X, K, Ka, and laser only (Inferred). Camera alerts the app shows come from its database and are out of scope. Test: check the band menu for MultaRadar, then log records at a known photo radar site.
- **Mute: Verified.** `F5 02 9E 01` mutes, echoed in 60 to 150 ms (HCI snoop plus listening, and from our own display, bench capture). The front button sends `80 01` on each press and toggles mute (Verified, bench capture). Test: none needed.
- **Unmute: Unknown** over BLE. A second `9E 01` doesn't unmute (Verified, bench capture). The effect of `9E 00` is Unknown. One front button press unmutes (Verified, bench capture). Test: during a muted alert, send `9E 00` and listen.
- **Lockout: Verified** as a report. A button lockout sends `F5 02 84 6F` and clears band byte bit 5 on the K record. Unlock sends `F5 02 86 6F` and sets it again. Bench capture, one cycle. Bit 5 was also clear on laser with Quiet Drive on, so its wider meaning is Inferred. Lockout writes from a client are Unknown. Test: try `80` and `81` from our client on a live K alert, then repeat the button lockout twice and a laser with Quiet Drive off.
- **Settings: Verified** for `01` sensitivity (`0A` Extreme) and `1D` Quiet Drive, bench capture. The rest are Unknown. Test: `84`, then one-change diffs.
- **Dash cam: Not applicable.**

## Radenso DS1

- **Connect and login: Verified**, bench capture. Just Works bonding in pairing mode. No app login. Test: none needed.
- **Alerts: Verified** for laser, bench capture. Ka alerts also reached our display, but their slot text wasn't logged, so the radar record format is Unknown. The DS1 often sends no notifications, so poll (Verified, bench capture). Radenso's app subscribes to Response first (Inferred, published GPL code). Test: subscribe to Response, then Settings 1, then Alerts, and log whether alerts notify. Then log one K and one Ka slot.
- **Direction and arrows: Unknown.** Laser sent `0`. Front and rear arrows on the detector are Inferred. Test: one radar source in front, then behind.
- **Photo radar: Unknown.** MRCD and Gatso are in the band menu (Inferred, published GPL code). Test: enable both, log alerts and telemetry at a known photo enforcement site.
- **Mute: Verified**, bench capture. Field 7 other than `1` means muted (Inferred, published GPL code). The DS1's own mute state also seems to change with no user input (Inferred, bench capture), even after our display stopped re-sending mutes. Low speed mute (bytes 3, 72, 79) and auto mute (byte 61) are the likely cause (Inferred, published GPL code). Test: write `0` to byte 3, hold a steady alert, and log field 7.
- **Unmute: Verified**, bench capture. Test: none needed.
- **Lockout: Unknown.** Test: send `BTreqMMEM:1,<f>` on a K alert, look for state `3` on the next pass, then remove it.
- **Settings: Inferred**, published GPL code. Settings 1 is 81 bytes (Verified, HCI snoop) with a full layout in Radenso's code. The old byte 53 display color claim is retracted. Bytes 47, 53, and 54 are destructive actions. Never send Uniden setting numbers. Test: read Settings 1, change one menu item on the DS1, read again, and diff against the layout. Check byte 30 against the screen.
- **Dash cam: Not applicable.**
