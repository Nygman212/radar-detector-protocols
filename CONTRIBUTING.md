# Contributing

Corrections and new detectors are welcome. Disagreements stay visible: if your detector behaves differently, add a line for your model and firmware. Don't overwrite ours.

## How to send it

- **Issue.** Open a new issue with the **Capture report** template. Good for a single finding or a question.
- **Pull request.** Edit the family's `PROTOCOL.md` and `opcodes.yaml` together, and `COVERAGE.md` if a status changes. The PR template has a checklist.

## What to send

- Detector model and firmware version.
- What you did, step by step, and what the detector sent back.
- How you know it: your own detector, a log of the official app, the manual, or a published spec or notes.
- A short excerpt of the relevant packets, cleaned as described below. Never a whole capture file.

## What we can't accept

- Decompiled app code, class or method names, string tables, or anything learned only from a closed-source app's internals.
- The one exception is code a maker publishes under an open source license (see the evidence policy in the README). Label facts from it Inferred and cite it by public repo and file path only, not by class or method names.
- Firmware dumps or anything taken from them.
- Login keys, key tables, cipher constants, or challenge and response bytes from any detector.
- Raw capture files (btsnoop logs, pcap files, full drive logs).

## Strip personal data before you post

Check every excerpt for these and replace them:

- **Bluetooth addresses.** Replace the whole address with `xx:xx:xx:xx:xx:xx`. Name suffixes that come from the address (the two hex digits after `@` in Uniden and DS1 names) become `@xx`.
- **Serial numbers** from Device Information or a serial request. Write `<serial>`.
- **Wi-Fi network names and passwords.** Some detectors report the saved network name. Write `<ssid>`.
- **Account emails, passwords, and tokens.** If any appear in a capture, leave those frames out entirely.
- **GPS coordinates, drive traces, and camera database records.** Uniden's POI characteristic holds real locations. Never post its contents. Use a made-up record if you need an example.
- **System ID** and similar per-unit values.
- **Your name, phone model, or anything that ties the capture to you.**

A quick check before posting:

```sh
grep -nEi '([0-9a-f]{2}:){5}[0-9a-f]{2}|ssid|serial|@[0-9a-f]{2}\b|password|token|email' your-excerpt.txt
```

The grep is a backstop. It can't see account details, Wi-Fi names, or login bytes unless those words appear, so read the excerpt yourself too.

## How to capture safely

Step-by-step instructions for Android, nRF Connect, and iOS are in `CAPTURING.md`.

- Use your own detector and your own phone.
- Android's Bluetooth HCI snoop log records what the official app sends. Describe the traffic, not the app.
- Map settings one change at a time: read the table, change one menu item on the detector, read it again, and diff.
- Don't write settings you can't restore. Note the original value first.
- Test parked.

## Style

- Plain English, American spelling, short sentences.
- No semicolons and no em dashes.
- Give the firmware or app version only, with no dates or times. Keep durations and protocol timing a developer needs, like "acks in about 60 ms".
- Describe how the detector behaves and how a client should talk to it. Leave out test procedure: shot or step numbers, how many shots or sessions you ran, frame counts per shot, session lengths, tester button order, and which log a frame came from. Keep only numbers a client needs, like a keepalive interval or the longest gap in a laser event.
- Every fact gets one tag: Verified (seen working on a real detector), Inferred (from patterns or published sources), or Documented by the manufacturer (stated in the maker's own manual, support page, or spec). No evidence details after the tag. Put the source link in the sentence before it.
- Things I don't know yet go in `OPEN-QUESTIONS.md`, with the test that would answer them.
- Keep `PROTOCOL.md` and `opcodes.yaml` in step.
