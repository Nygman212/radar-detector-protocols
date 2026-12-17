# Building a client: behavior that the byte tables do not tell you

The detector pages say what each byte means. This page covers what a client has to do with those bytes: when to trust them, what to keep, and what to show the driver. It's for anyone building an app, a dash display, or an integration.

Every line here comes from a capture of a real detector, or says that it doesn't. Each one is tagged:

- **Verified**: seen in a capture of a real detector. The evidence follows on the same line.
- **Inferred**: our reading of a pattern, or a recommendation built on Verified facts. The reason follows on the same line.

The brand page wins if the two ever disagree. Things we believe but can't back yet are in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md), not here.

## Connecting

### One client at a time

- **Each detector holds one link.** A phone app that's still connected keeps your client out. Close other apps, and turn off Bluetooth on other paired phones, before you test. **Inferred**: every bench session we logged had one central at a time, and a second client couldn't connect while the first held the link.
- **Forgetting the detector in the phone's Bluetooth settings doesn't stop an app from grabbing it again.** **Verified**: on our bench a phone app took a Redline 360c back while another client was meant to hold it.
- **A client that reconnects on its own can take the detector back within seconds of power up**, before a phone gets a chance. A power cycle doesn't free the detector for a second client. **Verified**: seen with our own dash display on the Escort models.
- **Back off when the link is taken.** Don't retry pairing in a tight loop. **Inferred**: a loop is how a client steals a bond from the app the driver actually uses (see the next section).

### Bonds

- **Each family's bonding rules differ.** Escort and Cobra bond with "Just Works" in 1 to 3 s with no button press, Uniden and the DS1 only while the pairing menu is on, and the Valentine One doesn't bond. **Verified**: see [CONCEPTS.md](CONCEPTS.md#pairing-and-bonding) and each brand page.
- **A lost bond looks like silence, not a refusal.** When the detector no longer has your keys, the link comes up, your encryption request gets no answer, and the link drops about 5 s later. **Verified**: Redline 360c, 12 of 14 attempts over about 14 minutes dropped 5.3 s after the encryption request, and the Max 360c Mk II showed the same 5.2 s pattern.
- **Treat that 5 s drop as "bond lost", delete your own bond, and pair again.** Don't report it as the detector being off. **Inferred**: on the Redline 360c the drops stopped once the client paired again.
- **Another client pairing can replace your bond.** **Inferred**: on our bench a Max 360c Mk II lost the phone's bond during a display test, and the display re-pairs on every try.
- **The MaxCam 360c is the exception.** Reconnecting with saved keys hangs, so delete your bond before every connect. **Verified**: 5 of 5 fresh pairings worked, and the saved-key encryption hung every time.
- **A detector that lost an Android phone's bond can start a pairing storm.** The phone auto-connects and shows a pairing dialog every 6 to 15 s. **Verified**: seen on our Android bench phone.

### Connected isn't ready

- **Find Escort characteristics by UUID, never by handle.** The Max 360c has `...ded` to `...df2` one handle lower than the Redline 360c and Max 360c Mk II. **Verified**.
- **Call a detector connected only once alerts can flow.** An unbonded DS1 accepts the link, refuses the first notify write with ATT error 15 ("Encryption is insufficient"), and drops the link 4 ms later. A client that said "Connected" at link-up flashed Connected four times in 9 s while nothing worked. **Verified**: DS1, a third-party iPhone client. Show Connecting until the alert subscription succeeds or the first alert read returns, and show "put the detector in pairing mode" on that error. See [the DS1 page](radenso-ds1/PROTOCOL.md#pairing-and-connecting).
- **Some detectors drop a request while busy.** The Valentine One Gen1 answered `reqStartAlertData` with `infV1Busy` and never started the alert rows until a later request. **Verified**: V3.8945. Resend a start or status request until its reply comes. See [Starting alert data](valentine-one/GEN1.md#starting-alert-data-verified).
- **Don't hold start-up for a reply a model may never send.** Wait for the replies you need to show alerts, and fetch the rest in the background. **Inferred**: a display that waited for a volume reply risked never finishing on a Gen1, which may not answer it.
- **Name the model from what it says, not from the advert.** One V1connection LE module ran a Gen1 and a Gen2. `respVersion` `V3` was the Gen1 and `V4` the Gen2. **Verified**. Two clients labelled the Gen1 a Gen2.

### Link drops

- **The Redline Ci 360c drops the link often, parked too.** Every Ci session we have ended in iOS CBError 6. Rates ranged from about 0.35 a minute to about 3 a minute. **Verified**: 27 drops in 21 minutes, 12 in 5.8, and 30 in 22.6, then 7 in about 20, 56 in 18, and 6 in under 2.
- **About 1 s of silence comes first.** **Verified**: notifications and write responses stopped 0.4 to 2.2 s before iOS ended the link.
- **It isn't an idle timeout.** **Verified**: a 6.4 s stretch with no client writes didn't drop the link.
- **The first reconnect after a drop can fail with CBError 15** ("Failed to encrypt the connection"). The next try worked without pairing again. **Verified**: 4 times in the earlier logs, none in the later ones. Don't delete the bond on a single CBError 15.
- **Other models drop too.** **Verified**: an R4 and an R9W each dropped with CoreBluetooth error 6, the Redline 360c drops an idle link after 30 to 60 s, and the MaxCam 360c drops about every 3 minutes when its speed requests go unanswered.
- **Keep a link alive.** Poll status (`F5 01 94`) once a second on Escort and Cobra. **Verified**: see [CONCEPTS.md](CONCEPTS.md#connection).
- **The Ci's silence before a drop can be under 1 s.** Its notifications normally came a median 613 ms apart, and the shortest silence before a drop was 738 ms. **Verified**: 24 drops on a 10 minute drive. A short link supervision timeout set by the Ci fits. **Inferred**. An iOS app can't change it, so plan for drops rather than trying to stop them.
- **A frame waiting to go out when the link drops is lost.** A lockout `80` queued behind an unanswered write never reached the Ci, and the client had already said it was saved. **Verified**: Ci. Keep a pending lockout or unlock across the drop and resend it after the reconnect only if the same signal is live. **Inferred**.

### Reconnect and what to keep

- **An alert can arrive before your startup reads are done.** On the Ci, the login accept, an alert record, and `A6 01` came in one notification. **Verified**: Ci. Parse alerts from the first notification on, not only after setup finishes.
- **A full settings read can take longer than the link lasts.** The Ci's reconnects each re-ran 21 setting info reads at one a second, 24 to 39 s, and most sessions were shorter, so the settings never finished loading. **Verified**: Ci drive log.
- **Keep what doesn't change across a reconnect:** model, version, the settings map, and the setting info lists. Re-read the version (`89`) and the values, not the lists. **Inferred**: that would cut the Ci's re-read to about 4 s.
- **Hold the last alert for a few seconds across a drop** instead of clearing it. A drop on the Ci comes with about 1 s of silence and then a reconnect, and a client that clears on disconnect makes a live K vanish and sound again. **Inferred**: built on the Verified silence before each drop. No capture shows an alert hidden this way.
- **Don't clear state on a reset or reconnect that the detector didn't ask for.** Lockouts and mutes live in the detector and come back in the next alert record. **Verified**: Uniden lockouts agreed across the detector and every client with nothing stored on the phone, and a Redline 360c signal that came back 24 s after its lockout arrived already locked out.
- **A quiet gap isn't an all clear on a Uniden.** After a mute, the R4 and R8 sent no alert notification for about 2 s. **Verified**: R8, 2.03 to 2.10 s after `RDrptMUTE`, 11 of 11. Wait for `0&0&0&0`.

## Mute

### Take mute state from the detector, never from the press

- **A button press isn't a mute.** On the Ci, all 6 own-button presses sent `F5 02 80 01`, but only 2 muted. **Verified**: Ci. Status `99` went `0B` to `0F` 3 and 22 ms after the 2 presses on live alerts. Two more presses unlocked a locked-out K instead, and 2 with no alert changed nothing.
- **A mute can end long after the alert does.** The Ci's own-button mute held through a 12.6 s all clear and ended 7.3 s and 22.6 s after the alerts cleared. **Verified**: Ci status `99`. What ends it is question 152.
- **So show "muted" only while the status byte or the alert record says so.** Escort and Cobra: status `99` bit 2 and the `9E` echo. Uniden and the DS1: field 7 of each record. Valentine One: the soft mute and MUTE LED bits. **Verified**: see [Confirming a command](CONCEPTS.md#confirming-a-command).
- **Status bit 2 isn't always right on Escort and Cobra.** A display mute the Cobra obeyed left `99` at `0B`, and the MaxCam 360c's bit could stay set into the next alert. **Verified**: Cobra and MaxCam 360c bench logs. Use the `9E` echo together with status.
- **Don't count `80 01` events to work out mute state.** A burst can arrive faster than a person presses. **Verified**: Redline 360c.
- **A Uniden mute can carry over.** The R8 kept a laser mute across an all clear, and the R4 muted a returning Ka at the same frequency by itself. **Verified**: R8, 2 of 2 laser app mutes. R4 seen once. Don't reset your mute flag on `0&0&0&0`.
- **A client that tracks its own mute latch can send the wrong command.** A tap meant to unmute a detector-muted laser sent nothing, because the client's latch said "not muted". **Verified**: R8, third-party client log. Decide mute or unmute from field 7.

### Which models take a mute from a client

| Model | App mute (`9E 01` or `BTreqMUTE:1`) | App unmute | Evidence |
|---|---|---|---|
| Escort Redline 360c | Verified | No. `9E 00` is echoed but the alert stays muted | official app snoop and third-party client |
| Escort MaxCam 360c | Verified | Echoed, effect open | echo in 0.26 to 0.7 s, then `99` muted |
| Escort Redline Ci 360c, Max 360c Mk II, Max 4 | Not tested | Not tested | |
| Escort Max 360 Mk II, Max 3, Max 360c | Verified | No. `9E 00` is echoed but the alert stays muted | official app snoop |
| Cobra RAD 700i | Verified | Verified | official app snoop |
| Cobra RAD 490i | Verified | Echoed, effect open | echo in 80 to 130 ms |
| Cobra RAD 480i | Not tested | Not tested | |
| Cobra DualPro 360 | Verified | No. `9E 00` is echoed but the alert stays muted | official app snoop |
| Uniden R4, R8 | Verified | Verified | `RDrptMUTE`, 11 of 11 on the R8 |
| Uniden R4W, R8W, R9W | Verified | Inferred | `BTdnGDEND` |
| Radenso DS1 | Verified | Verified | field 7. One client got `RDrespACK` and `RDrptMUTE`, another got no reply |
| Valentine One Gen2 | Verified | Verified | see its page |
| Valentine One Gen1 | Verified | Verified with `reqMuteOff`. V1connection sends `reqMuteOn` for unmute | see its page |

- One third-party client sends app mute only on the Redline 360c, MaxCam 360c, and RAD 700i, and refuses it on the Ci. That's the client's choice, not a refusal by the detector. **Verified**: its log shows the refusal, and no mute frame was sent.
- **Don't mute a locked-out DS1 alert.** `BTreqMUTE:1` on a slot reading `3` changed nothing visible, but after the unlock the slot read `2`, muted, until `BTreqMUTE:0`. **Verified**: DS1. Treat `4` the same. Check field 7 right before every `BTreqMUTE:1`, from every part of your client that can mute (user tap, auto mute, low speed mute, lockout rules). **Inferred**.
- **Don't send a mute with a DS1 lockout.** The lockout lands 2 to 4 s after `BTreqMMEM:1`, so a mute sent with it reaches a slot still at `1` and sticks under the lockout. Silence your own audio while you wait for `3`. **Inferred**: a third-party client sent `BTreqMMEM:1` then `BTreqMUTE:1` for every lock.
- **Never retry a mute on a locked-out alert.** On the Ci, the RAD 700i, and per the manuals the MaxCam 360c, a press on a locked-out alert starts an unlock, and a second one removes the saved point. **Verified**: Ci unlock, and RAD 700i.

### Uniden mute values

Field 7 of each alert record. See the [Uniden page](uniden/PROTOCOL.md#mute-and-lockout) for the full table.

- `1` not muted, `2` muted by a person, `3` mute memory (saved lockout), and `6` Quiet Ride. **Verified**: R9W, R4, R8, and R4W.
- `4` learned lockout and `5` K Block. **Inferred**: seen on an R9W with the right features on, but nobody recorded the screen.
- **Any value other than `1` means the detector is holding the alert quiet.** Don't sound an alert the detector has muted. **Inferred**: values 3 to 6 were all detector-made mutes in our logs.
- **Muting a Quiet Ride alert is refused** with `BTdnGDEND:1=0`, and muting an already muted alert gets `RDrespNAK`. **Verified**: R9W. Treat both as "already quiet", not as an error.
- **Quiet Ride can unmute a hand-muted alert when speed rises.** **Verified**: R9W.

### Several signals at once

- **Treat each alert record on its own.** Band, frequency, direction, strength, and mute belong to that record. Never reuse the first or strongest record's band for the others. **Verified**: Uniden R9W slots and Escort and Cobra records each carry their own band.
- **Each message is the full list of active signals.** Replace your list every time, and treat a signal that's missing as ended. **Verified**: Uniden, Escort, and Cobra.
- **Order differs by model.** Escort, Cobra, and the Uniden R8W send laser, then Ka, then K. The Uniden R9W's slot order isn't band priority (it had K in slot 0 and Ka in slot 4). **Verified**. Sort yourself if your screen needs a fixed order.
- **Count a signal once per alert, not once per packet or slot.** Packets repeat about every second, and the R9W repeats one signal in several slots (next section).

### R9W duplicate rows

- **One signal can fill several slots, with different mute values at the same moment.** **Verified**: one Ka filled slots 0, 1, 4, and 5, and one K carried `5` in slot 0 and `1` in slots 1 and 4.
- **Merge copies within 1 MHz in different slot groups, or at the exact same frequency in one group, and keep the strongest.** Show the merged alert as muted only if every copy is muted. **Inferred**: our recommendation, see [R9W front and rear duplicates](uniden/PROTOCOL.md#r9w-front-and-rear-duplicates). Merging wider can hide two real K sources close together.

### Quiet modes the status byte doesn't show

- **No low speed mute shows in the Ci's status.** With alerts live at 2.6 to 6.6 mph, `99` stayed `0B` until a button press. **Verified**: Ci. Whether the Ci's own low speed mute was on isn't known.
- **The RAD 490i sets status bit 2 about 1 s into each alert with auto mute on.** **Inferred**: the bit pattern fits auto mute. Don't read that bit as a person's mute.
- **Cobra Quiet Drive silently muted laser alerts.** **Verified**: RAD 700i bench log.

## Lockout

### How it shows up

- **Escort and Cobra report a lockout as band byte bit 5 clear in the alert record.** Bit 5 set is live, clear is locked out. **Verified**: Redline 360c (`29` to `09`, 4 of 4) and Ci (`29` and `09` on many records). On the Cobra the same bit marks a suppressed alert.
- **A locked-out record keeps coming.** Show it as locked out, or hide it, but keep reading it. **Verified**: the Ci sent up to three locked-out records in one `A9`, with strengths but no arrow bits.
- **Uniden reports a lockout as mute value `3`.** A returning locked-out signal reads `1`, then `3` about 0.3 s later. **Verified**: R9W and R4W. Don't sound the alert in that 0.3 s. **Inferred**: it's the same signal.
- **The DS1 uses `3` too, and `4` for a lockout it learned itself.** A returning locked-out K read `1`, then `3` within 0.2 s. An auto lockout showed `4` 0.2 to 0.6 s after the alert started. **Verified**: DS1.

### Escort `80` and `81`

- **`F5 01 80` locks out and `F5 01 81` unlocks.** No reply frame comes. The next alert record shows the result. **Verified**: Redline 360c, official app, 4 of 4. Cobra RAD 700i answers `84 6F` and `86 6F`, Verified.
- **It acts on the first unlocked record.** With two K signals showing, a lockout changed only the first one. **Verified**: Redline 360c, 1 of 1. So send `80` only when your target is the first unlocked record in the latest frame. **Inferred**: the frame doesn't name a target.
- **Wait several seconds for the result.** The Redline 360c flipped in the same second, but the Ci's own-button lock flipped 4.22 s after the second press. **Verified**: Ci. A 6 s watch window covers both. **Inferred**.
- **Not tried yet** on the Max 360c, Max 360c Mk II, MaxCam 360c, or Max 4.

### Lockouts made on the detector

- **The Ci locks and unlocks with a double press of its own mute button**, and the phone sends nothing. **Verified**: unlock, two presses 0.78 s apart, flipped 0.30 s after the second. Lock, two presses 0.57 s apart, the first unlocked record (24.102 GHz) flipped 4.22 s after the second. Both, 1 of 1 each. The only sign is the `80 01` presses and the band byte change.

```text
F5 0B A9 26 3C 29 40 06  6E 3C 09 00 0D    24.102 live, 24.174 locked
F5 02 80 01                                first press, +0.10 s
F5 02 80 01                                second press, +0.67 s
F5 0B A9 26 3C 29 40 00  6E 3C 09 00 00    still live, +4.20 s
F5 0B A9 26 3C 09 00 05  6E 3C 09 00 00    24.102 locked, +4.89 s. Redline Ci 360c
```

- **The Ci locks out signals by itself.** **Verified**: a K at 24.247 GHz went `29` to `09` 5.4 s after it first showed, with no press and no phone write. That it learned a repeat false alert is Inferred.
- **A locked-out signal can come back live after the car moves.** **Verified**: a K at 24.089 GHz showed locked out, then 61 s later, after the car had moved, came back live with no unlock, for 28 records. That Ci lockouts are tied to a place is Inferred.
- **Uniden own-button lockouts send no reply**, only the field 7 change. **Verified**: R4W, 3 of 3.
- **The DS1's own double press locks out on the next pass, and only with a GPS fix.** The current alert stays `1`, and the next time the source comes on it goes to `3`. Without a fix a double press is mute on, then mute off. Radenso's app sends nothing for either. **Verified**: DS1.
- **So a client can't learn about a lockout from a command reply alone.** Watch every alert record. **Inferred**: from all of the above.
- **Offer unlock, not lock, on a signal the detector reports locked out**, even when your client has no lockout of its own for it: Escort and Cobra band byte bit 5 clear, Uniden and DS1 field 7 `3`. **Inferred**: two clients offered only "lock out" on such a signal, and one had no way to unlock it at all.

### Matching a lockout to a live signal

- **The frequency moves within one alert.** A DS1 K read 24.150, 24.151, and 24.152 GHz within 4 s. A Ci X read 10524, 10522, and 10525 MHz within 11 s. **Verified**: a third-party iPhone client's logs.
- **So match with a tolerance, never exactly, and take the nearest live signal of the same band.** Refuse when two of that band are inside the window. **Inferred**: a client matching within 0.5 MHz failed to unlock a Ci X saved at 10522 while it read 10524 to 10525.
- **Build the detector's lockout code from the live signal when you send**, not from the frequency your app saved. **Inferred**: the DS1 accepted a 1 MHz mismatch, Verified, and how much more it takes is question 154.

### Uniden `BTreqMMEM`

- **The frequency form works.** `BTreqMMEM:1,<f>` locks out and `BTreqMMEM:0,<f>` unlocks. **Verified**: R9W, R4W (4 of 4), and R8 (after a GPS fix). Some client code still calls this form unverified. The captures settle it for K.
- **No GPS fix means a refusal, not an error.** **Verified**: R8 refused 4 of 4 with `RDrptMMEM:1=0,24201` before its fix and accepted after. The R4 refused 3 of 3 with no fix. Show "needs GPS" and don't retry in a loop.
- **The reply style follows the model, not the command.** The R4 and R8 answer `RDrptMMEM`, and the R4W and R9W answer `BTdnSDEND`. **Verified**. Accept both.
- **Build `<f>` from field 5**: remove the dot and drop the last digit. **Verified**: R9W and DS1.
- **The DS1 takes the same form and needs a GPS fix too, but never answers.** Without a fix it ignored the lockout with no reply. With one, field 7 changed 2 to 6 s after the write on a 1 s poll. **Verified**: DS1. Watch field 7 for at least 6 s before calling it failed. **Inferred**.
- **DS1 lockouts outlive a power cycle but wait for a GPS fix.** After power up with no fix a locked K read `1`, and `3` once the fix was back. **Verified**: DS1. Don't treat a `1` right after power up as a lost lockout.

### Which bands lock

- **K locks out on every family we tried.** **Verified**: Escort, Cobra, and Uniden.
- **MRCD locks out on the R9W.** **Verified**: a rear MRCD went `6` to `3` when locked by hand.
- **Ka locks out on the DS1** with lockout bands set to all (Settings 1 byte 69 = `1`). **Verified**: `BTreqMMEM` and the DS1's own button. With the default `0` it isn't known, question 153.
- **X has no lockout capture on any model.** Laser and Gatso lockout rules come only from manuals. **Inferred**. A client that syncs its own lockouts to the detector should stick to K, and Ka only on a DS1 set to all bands, until captures say more.

### App lockouts and detector lockouts together

- **The detector keeps its own lockouts.** A client that also stores lockouts must not delete the detector's copy when its own copy expires. **Inferred**: lockouts live in the detector (Verified above), so a delete is a real `81` or `BTreqMMEM:0`.
- **Say what really happened.** If the detector part was skipped (wrong record, no GPS, no reply), don't tell the driver it was saved in both places. **Inferred**: the detector gives no reply on Escort, so only the record change proves it.

## Alerts

### Parse every record, guard every record

- **Read every record in a frame.** One `A9` can hold radar and laser together, three Ka records for one close source, or two X records plus a locked-out K. **Verified**: Redline 360c and Ci.
- **Skip any `A9` record whose r0 or r1 has bit 7 set.** The Ci sent an `AE` body inside an `A9` frame (`F5 06 A9 AE 05 00 00 01`), and a client without the guard showed it as an X alert at 0.686 GHz. **Verified**: Ci, 4 frames.
- **Show a frequency only when it lands inside its band.** **Inferred**: K hasn't been checked against a reference.

### Band byte bit 6

- **Band byte bit 6 does come on real signals.** The Ci sent band byte `61` at 24.076, 24.086, and 24.156 GHz, 121 records. **Verified** as bytes. That it means MultaRadar CD is Inferred from the photo radar table. Don't drop records with bit 6 set as invalid.

### Laser

- **Uniden laser strength is fixed.** `5` on the R4 (942 of 942) and `8` on the R8 (105 of 105). Don't draw a meter. **Verified**.
- **Escort-platform Cobra laser strength is fixed.** The RAD 490i and RAD 480i send `06` and the DualPro 360 sends a fixed strength and arrow in every laser record. Show laser as present or absent, with no meter. **Verified**.
- **The RAD 490i and RAD 480i laser rate field is a constant.** It reads 128 (`00 01`) whatever the gun's rate, so never show it as a pulse rate. **Verified**: RAD 480i, guns at 125 and 200 pps. **Inferred**: RAD 490i, which has only shown `00 01`. The RAD 700i does send the gun's pulse rate.
- **The R4 and R8 laser records carry no direction.** The R4 gave the same fields whichever jammer head was hit. **Verified**: R4, and R8, 105 of 105 with direction `0`. The R9W does carry one. **Verified**.
- **Escort short form `82` and Cobra RAD laser records have no arrow.** **Verified** as a format fact. The Ci's `A9` laser records do carry a front arrow. **Verified**: 76 records.
- **The Max 360c, Max 360 Mk II, and Cobra DualPro 360 laser records carry a fixed arrow value.** Every record said arrow 2 while the unit lit all arrows. Draw no laser direction on those models. **Verified**: Max 360c, LTI 20/20 and ProLaser 3.
- **The Valentine One Gen1 never puts laser in the alert table.** Laser showed only in display data, with front and rear arrows, while every `43` frame was the all clear. **Verified**: V3.8945. Take laser from display data.
- **Escort laser r0 and r1 aren't a frequency.** The Ci puts a gun ID in r1, and the Cobra RAD 700i puts the pulse rate there. The Max 3 sends `00 00` or `7F 01` for laser and never a gun ID. **Verified** with an LTI 20/20 and a ProLaser 3. Show plain "Laser" whatever r0 and r1 hold.
- **The DS1 laser record has no gun number.** Field 5 is `00.0000`, where a Uniden puts a gun number. **Verified**: `1,00,LASER,5,0,00.0000,0,1&0&0&0`. Show plain "Laser". A client that read it as a Uniden gun ID showed "Laser ID 00".
- **Take Valentine One radar band and arrows from the `43` row, not from display data.** The display's band bits are the union of every alert: with one K and two Ka rows it lit K and Ka together, and laser added front and rear to rear-only radar rows. **Verified**: Gen1 V3.8945.
- **An empty Valentine One table is the all clear.** Count 0 came at idle, during mode changes, and during laser. **Verified**: Gen1. A client that counted it as an alert drew a bogey count of 0 over the mode letter.

### Strength and direction

- **Scales differ by model.** Escort long form 0 to 31, Ci X front strength 0 to 6 in our records, MaxCam 360c and Cobra in steps of 6, and Uniden 1 to 8. **Verified**. Scale each model to your own meter, and don't compare raw numbers across models.
- **A missing arrow is unknown, not front.** Draw no arrow. **Verified** that `82` records and Uniden `0` carry none. The DS1 has no arrows at all, so every DS1 alert reads `0`. A client that defaulted `0` to front drew a front arrow on every DS1 alert.

### Two X records at once

- **The Ci sent X at 10511 and 10525 MHz in one frame, both arrow 1, seven frames in a row.** **Verified**. Why is question 150. Show both until it's answered. **Inferred**: merging could hide a second source.

## Settings

### How each model confirms a write

| Model | After a write | Evidence |
|---|---|---|
| Uniden R4, R8 | `RDrespACK`, a full Settings 1, then `RDrptSETC:1` | Verified: 401 of 401 (R4), 329 of 329 (R8) |
| Uniden R8W | `RDrespACK`, a full Settings 1, then `BTdnSDSTR:1` | Verified: 92 of 92, and 390 of 390 in an earlier sweep |
| Escort and Cobra | `8A` with the new value, within about half a second | Verified: Max 4 109 of 109, Max 360c Mk II 141, Max 3 85 of 85, Max 360c 171 of 171, RAD 700i 104 |
| Escort MaxCam 360c | `8A`, then a full settings dump, `8C`, and `97` | Verified |

- **Accept both Uniden end replies on every model.** **Verified** that the same command gets a different reply per model.
- **Read the echo, not your own value.** The RAD 700i echoed a MultaRadar CD value of `02` as `06`. **Verified**. Show what the detector sends back.
- **Read back after a write that has no clear echo.** A Redline 360c write was echoed, yet a client showed Off while reads returned On. Only a read showed the bug. **Verified**.
- **Escort writes need the login first.** **Verified**: MaxCam 360c.
- **Settings can arrive unasked.** The Ci pushes an `8A` for each step of a keypad change, and the RAD 700i sends a full `8A` dump after each change in its own menu. **Verified**. Update your copy from any `8A`, not only after your own writes.

### Side effects

- **City Mode City moves six K filter modes**, and Advanced puts them back. **Verified**: R4, R8, and R8W. The levels differ by model.
- **Speed Unit km/h converts stored speeds**, including byte 90 on the R8W, and mph converts them back with rounding. **Verified**: R4, R8, and R8W. On the R4 and R8 a round trip changed Quiet Ride 40 to 35 for good. Read the whole table after a unit change, and don't switch units just to test.
- **GPS Off moves Left Display to Voltage**, and on the R4 sets Display Mode to Scan. **Verified**: R4 and R8.
- **Laser TP Off rewrites 12 bytes**, and Laser TP On puts all 12 back. **Verified**: R4.
- **Re-read the whole table after any write.** **Inferred**: the side effects above changed bytes the client didn't write.

### Leave it as you found it

- **Read the full table before you change anything, and diff the first read against the last.** **Verified**: our R8W re-sweep matched in all 240 bytes after 92 writes, and the Max 4 sweep matched its start dump.
- **Check the capture covers the last write.** An R8 log stopped about 25 s before the last two writes, so the restore looked wrong by one byte. **Verified**.
- **Put back every user setting you changed, including mode and sensitivity.** **Inferred**: a test client that leaves a detector in another mode changes how it warns the driver.

## Test method

How we check a change before we write it up. Use your own detector, and run setting and mute tests parked.

- **Log the official app and narrate.** Use the Android HCI snoop log (see [CAPTURING.md](CAPTURING.md)) and write down the time of each tap as you make it. Match each note to one write and one reply. **Verified** as a method: 88 of 88 R8W notes matched a write within -0.2 to +0.7 s, and 328 of 328 on the R8.
- **Snoop times are UTC.** Convert them before you compare with your notes. **Verified**: our snoop timestamps read 8 hours off our Pacific notes until we converted them.
- **Log your own client with raw hex and marks.** Record every RX and TX frame with a timestamp, plus a "mark" line for each thing you do (press mute, fire laser, change a setting). **Verified** as a method: the Ci logs answered the mute, unlock, and lockout questions on this page.
- **Check every claim against the raw hex, not your decoder.** A decoded log called a run of keypad pushes a settings read. The raw frames showed otherwise. **Verified**: Ci.
- **Look before each mark.** Marks tend to land just after the event. **Inferred**: in our logs marks were often made after the alert had cleared.
- **Check the last timestamp.** A log can end before your test does. Compare its last frame with your last mark before you say something didn't happen. **Verified**: the R8 laser log.
- **One client at a time.** Close the official app before you run your own, and the other way round. **Verified**: see Connecting.
- **One change at a time**, read before and after, and put it back. **Verified**: see Settings.

### What to capture for an open question

Each question in [OPEN-QUESTIONS.md](OPEN-QUESTIONS.md) says what would answer it. Most need the same few things:

- The model, firmware, and which settings were on (Quiet Ride, auto mute, GPS fix).
- A log with every frame in both directions, not just decoded alerts.
- A timed note or mark for each action, and what the detector's screen showed. Film the screen with a clock in frame when a screen label is the question.
- Several tries. "1 of 1" stays labeled that way on the pages.
- A clean excerpt, as in [CONTRIBUTING.md](CONTRIBUTING.md#strip-personal-data-before-you-post).
