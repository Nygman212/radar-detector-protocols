# Radenso DS1

The Radenso DS1 talks almost exactly like a Uniden R-series detector: same services and characteristics, same text formats, same `BTreq...` commands. Read `../uniden/PROTOCOL.md` first. This page covers the differences and what we haven't checked.

Radenso publishes the Java source of its Android app, Radenso Nexus, under GPL-3.0 (https://github.com/nolimits-enterprises/RadensoNexus). The wire protocol sits in a compiled library in that repo, which we didn't open. Wire facts below come from our own DS1.

Labels: **Verified**, **Inferred**, **Unknown**, each with an evidence type. See the README.

## At a glance

- Link: Bluetooth LE. Verified, bench capture.
- Pairing: required, in the DS1's Bluetooth pairing mode. Verified, bench capture.
- Connections at once: one. Verified, bench capture.
- GATT layout: identical to Uniden. Verified, Mac GATT dump.
- Telemetry: must be polled. Never notified on ours. Verified, bench capture.
- Alerts: often not notified, so poll them too. Verified, bench capture.
- Our display links to the DS1 without trouble. Verified, bench capture.
- Alerts seen so far: laser only. Verified, bench capture.

## Finding the detector

- Name `DS1@xx`. The two hex digits are the last byte of the address. Verified, bench capture.
- Random static address starting `E0:00:01`. Uniden uses `E0:00:00:00`. Verified, bench capture.
- No service UUIDs and no manufacturer data in the advert, out of pairing mode. Verified, Mac scan. Uniden sends a manufacturer byte even outside pairing mode, so the DS1 differs here.
- Pairing-mode marker: Unknown. Needs a scan while the DS1 is in pairing mode.
- Radenso's app lists a device only if the name starts `DS1` and the address starts `E0:00:01`. Inferred, published app source. Matches what we saw: an Android phone running it ignored our display until the display used a DS1-style address (Verified, app behavior).

## Pairing and connecting

- Turn on Bluetooth pairing in the DS1 menu. It shows "Pairing DS1@XX". The window lasts 30 seconds. Inferred, Radenso's published instructions.
- Plain "Just Works" bonding. No PIN, no app-level login. Verified, bench capture.
- Without a bond, Device Information reads work. The first data read (Settings 1) fails with ATT `0x0F` (Insufficient Encryption) and the DS1 drops the link. Verified, Mac GATT dump.
- Later connects from the same Mac timed out after 25 to 30 seconds while the DS1 kept advertising. Verified. That it refuses an unbonded client for a while is Inferred.

## GATT

Same UUIDs as Uniden. Properties from a Mac dump. Verified, Mac GATT dump.

Data service `18424398-7cbc-11e9-8f9e-2a86e4085a59`, every characteristic read, write without response, notify:

- Settings 1 `2d86686a-53dc-25b3-0c4a-f0e10c8dee20`.
- Settings 2 `5a87b4ef-3bfa-76a8-e642-92933c31434f`. Not read.
- POI `15005991-b131-3396-014c-664c9867b917`. Not read.
- Alerts `6eb675ab-8bd1-1b9a-7444-621e52ec6823`. The DS1 often sent no notification on it during live alerts, so our display polls it once a second. Verified, bench capture. Whether it ever notifies reliably is Unknown.
- Telemetry `6c290d2e-1c03-aca1-ab48-a9b908bae79e`. Lists notify but never notified on ours.

Command service `1842467c-7cbc-11e9-8f9e-2a86e4085a59`:

- Command `2c86686a-53dc-25b3-0c4a-f0e10c8dee20`. Write without response.
- Response `5987b4ef-3bfa-76a8-e642-92933c31434f`. Read, notify.

Device Information (Verified, Mac GATT dump):

- Manufacturer Name: `ATTOWAVE`.
- Model Number: `BTM10`, a module ID, not the detector model.
- Two revision strings, both starting `DS1/`, slash-separated with version numbers and a build date. Which is firmware and which is software is Unknown.
- Readable before bonding.

## Framing

Same as Uniden. Text, `&` between fields or slots, `,` between values. Verified, bench capture.

## Opcodes

- `BTreqMUTE:1`. Mutes. Verified, bench capture.
- `BTreqMUTE:0`. Unmutes. Verified, bench capture.
- `BTreqMMEM:1,<f>` and `:0,<f>`. Lockout, Uniden style. Unknown on the DS1. Not tested.
- `BTreqSETC:<n>=<v>`. **Don't send Uniden setting numbers to a DS1.** The layouts differ. Unknown, not tested.

## Telemetry

Five fields, not seven. Verified, bench capture:

```text
00.0&0&0,0,0,D&0&14
```

- 0: voltage. `00.0` on our bench. Whether it shows real voltage in a car is Unknown.
- 1: camera warning. `0` seen. Unknown with a camera.
- 2: GPS group, `0,0,0,D` without a fix. Unknown with a fix.
- 3: `0`. Unknown.
- 4: 0, or 12 to 14. Unknown.

Accept fewer fields than Uniden. Treat anything unreadable as unknown, not zero.

## Alert record format

Same slot format as Uniden. A laser alert from our DS1. Verified, bench capture:

```text
1,00,LASER,5,0,00.0000,0,1&0&0&0
```

Differences from Uniden. Verified, bench capture:

- Alert ID is `00` for laser. Uniden sends `01`.
- Field 5 is `00.0000` for laser instead of a gun number.
- Direction is `0`.
- A mute pressed on the DS1 shows as mute state `2`, like Uniden.

Not seen yet: radar alerts, POP, photo radar (MRCD, Gatso, both in the DS1's band menu), camera warnings in telemetry, lockout states, direction on radar. Photo radar and photo enforcement alerts are in scope. Don't assume Uniden spellings. Show an unparsed alert as a generic alert rather than dropping it.

## Mute and lockout

- Mute and unmute verified, as above.
- **The DS1 seems to change its own mute state.** On the bench, the DS1 reported an alert as unmuted after a manual mute. Inferred, bench capture. GPS low-speed muting is a likely cause (Inferred). A client must show the mute state the DS1 reports and must not keep re-sending `BTreqMUTE:1` to hold a mute. Our display did that at first, and it fought the detector.
- Lockout states and commands: Unknown.

## Settings

- The frame color byte lines up with Uniden byte 53. Our display read Blue, matching the DS1's screen. Verified, bench capture.
- Uniden's sensitivity byte (1) doesn't line up. A DS1 set to Custom read as Highway. Verified, bench capture.
- An HCI snoop of the official app showed two 130-byte settings-style notifications that differed in one byte, likely a setting change. Verified, HCI snoop. Not decoded.

Menu options the official app exposes (Inferred, published app source). Byte positions and command numbers Unknown:

- Mode (Auto/City or Custom) and region (US, Canada, Australia).
- Bands: K, Ka, laser, MRCD, Gatso, POP on K, POP on Ka.
- K and Ka sensitivity, nine Ka segments, K and Ka sweep width.
- Filters: K, Ka, TSR, K notch.
- GPS: on or off, auto lockout and its distance, lockout bands, red-light and speed camera alerts, alert distance.
- Muting: auto mute, low-speed mute, overspeed warning.
- Sound: tones per band, volume, Ka frequency voice.
- Display: brightness, frame and band colors, idle display, sub display, units.
- Time zone, DST, auto power-off.

## Quirks

- Reading the `0x2901` descriptors and then settings right after connecting got no answer, and the link hung until our watchdog dropped it. Read only what you need. Verified, bench capture.
- Polled reads sometimes stopped answering after several minutes, more often with a phone relayed at the same time. Bound every read and reconnect. Verified, bench capture.
- An Android app listed DS1s only at `E0:00:01` addresses. Verified, app behavior.
- An Android phone keeps the name it saw at bonding. After a relay switches between a DS1 and a Uniden, an app may skip it until re-paired. Verified, app behavior.
- Firmware updates go over Bluetooth through the official Android app, or over USB with Radenso's desktop tools. Inferred, Radenso's published instructions. We didn't look at the update protocol.

## Unknowns

Ranked by value:

1. Radar alert format, band names, IDs, and direction.
2. Settings 1 layout and `BTreqSETC` numbers.
3. Lockout support and mute states 3 to 6.
4. Pairing-mode advertising marker.
5. GPS telemetry with a fix.
6. Telemetry fields 3 and 4, and real voltage.
7. Why polled reads stall.
8. Which Device Information string is which.
9. Whether alerts ever notify reliably, and what changes the DS1's own mute state.

Radenso and DS1 are trademarks of their owners. Not affiliated with or endorsed by Radenso.
