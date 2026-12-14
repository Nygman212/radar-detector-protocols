---
name: Capture report
about: Share what your detector sent over Bluetooth LE, or correct a fact
title: "[capture] <model>: <what you tested>"
labels: capture
---

<!-- Read CAPTURING.md first. Strip personal data before posting. Never attach a full log, pcap, or bug report. -->

**Detector**

- Model:
- Firmware version:
- Region, if it matters:

**Gap or fact this addresses**

<!-- Give the question number from OPEN-QUESTIONS.md, link the line in PROTOCOL.md, or say what's new. -->

**How you captured it**

- [ ] Android HCI snoop log of the official app
- [ ] nRF Connect
- [ ] iOS PacketLogger
- [ ] My own client or test app
- [ ] Other:

**What you did, step by step, with times**

1.
2.

**What the detector sent back**

```text
time  direction  handle or UUID  bytes or text
```

**What you saw and heard on the detector**

<!-- For example: "tone stopped", "mute icon on", "no change". -->

**Confidence**

- [ ] Verified: seen on my own detector
- [ ] Inferred: my reasoning from what I saw
- [ ] Not sure: unclear or conflicting

**Privacy check**

- [ ] Bluetooth addresses replaced with `xx:xx:xx:xx:xx:xx`, and name suffixes after `@` with `@xx`
- [ ] No login challenge or answer bytes, keys, or account details
- [ ] No serial numbers, Wi-Fi names, GPS, or camera database records
- [ ] Nothing that identifies me or my phone
- [ ] Nothing taken from decompiled apps or firmware
