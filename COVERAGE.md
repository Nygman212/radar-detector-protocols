# Coverage

What works on each detector model, feature by feature. Details live in each family's `PROTOCOL.md`. Gaps, with the test that would close each one, are in `OPEN-QUESTIONS.md`.

- **Verified**: seen working on a real detector.
- **Inferred**: from patterns, published code, or published notes, not yet confirmed.
- **Open**: nobody knows yet. See `OPEN-QUESTIONS.md`.
- **n/a**: the model doesn't have the feature.

## Uniden

| Feature | R4 | R4W | R8 | R8W | R9W |
|---|---|---|---|---|---|
| Connect | Verified | Verified | Verified | Verified | Verified |
| Alerts | Verified | Verified | Verified | Verified | Verified |
| Direction | n/a (Inferred) | n/a | Verified | Verified | Verified |
| Telemetry | Verified, notify open | Verified | Verified, poll only | Verified | Verified |
| Photo radar | Open | Open | Open | Open | Open |
| Mute | Inferred | Verified | Inferred | Verified | Verified |
| Unmute | Inferred | Inferred | Inferred | Inferred | Inferred |
| Lockout | Inferred | Inferred | Inferred | Inferred | Verified |
| Settings | Inferred | Inferred | Inferred | Verified (2 settings) | Inferred |

- Unmute (`BTreqMUTE:0`) works on the R-series. Which models exactly is Inferred.
- Laser jammer modes (`BTreqMUTE:3` and `:4`): Verified on the R4W with jammers.
- R9W front and rear duplicates: Inferred. See the Uniden page.
- The original R9 (non-W) hasn't been tested.

## Valentine One Gen2

| Feature | Status |
|---|---|
| Connect | Verified |
| Alerts | Verified |
| Direction | Verified |
| Photo radar | Inferred |
| Mute | Verified |
| Unmute | Verified |
| Lockout | n/a, apps do it |
| Settings | Inferred |

## Escort

| Feature | Redline 360c | MAX 360c MKII | MaxCam 360c | Max 4 |
|---|---|---|---|---|
| Connect and login | Verified with the official app. Third-party client open (pre-login step) | Verified with the official app. Third-party client open (pre-login step) | Verified | Verified |
| Alerts | Verified (`A9`), Ka, K, laser | Verified (`A9`), Ka, K | Verified (`82`) | Verified (`82`), Ka, K, laser. X open |
| Direction | Inferred (r3 and r4) | Inferred (r3 and r4) | Open | n/a (Inferred) |
| Photo radar | Open | Open | Open | Open |
| Mute | Verified. Button state in `99` | Open | Verified | Open |
| Unmute | Verified none | Open | Open | Open |
| Lockout | Inferred | Inferred | Inferred | Inferred |
| Settings | Verified (full map) | Verified (read, Redline map). Writes open | Verified (read, sensitivity write) | Verified (full map, writes) |
| Band block | Verified, three labels Inferred | Verified (read) | Inferred | Verified (full map, writes) |
| Laser pulse rate | n/a. r0 type field open | Open | n/a | n/a |
| Dash cam | n/a | n/a | Open | n/a |

Not tested: Max 360, Max 360c, Max 360 MKII, Redline Ci 360c. Whether they use the Escort protocol is open.

## Escort M2 dash cam

Not a detector. Clients that look for detectors must filter it out. Camera control is on `escort/M2.md`.

| Feature | Status |
|---|---|
| Connect | Verified with the official app. Bonding open |
| `AA 55` framing and checksum | Verified |
| Settings read, allowed values, write | Verified (19 of 21 settings decoded, 3 of them Inferred) |
| Wi-Fi access point switch | Verified |
| Driver ID text | Verified |
| SD card info, format, status | Verified. Some reply fields open |
| Camera events over BLE | Verified none for the emergency button |

## Cobra

Uses the Escort framing and login. Details in `cobra/PROTOCOL.md`.

| Feature | RAD 700i | RAD 490i |
|---|---|---|
| Connect and login | Verified | Verified, official app and third-party client |
| Services and characteristics | Verified (same as the RAD 490i) | Verified |
| Alerts | Verified (`82`) | Verified (`82`), Ka, K, laser. X open |
| Direction | n/a (Inferred) | n/a (Inferred) |
| Photo radar | Open | Open |
| Mute | Verified | Verified (echo and status) |
| Unmute | Verified (`9E 00`) | Echoed. Effect open (auto mute) |
| Lockout | Verified (needs GPS fix, Inferred) | Open (no GPS, Inferred) |
| Settings | Verified (6 settings) | Verified (all 13 named, writes. Cruise and over speed stepping open) |
| Band block | Verified | Verified (X, K, Ka Super Wide, laser bits) |
| Markers (`93`, `97`, `9B`) | Open (`97` seen) | Verified (red light camera, speed camera, speed trap) |
| Laser pulse rate | Verified | Verified |
| Dash cam | n/a | n/a |

## Radenso DS1

| Feature | Status |
|---|---|
| Connect | Verified |
| Alerts | Verified for laser. Radar text open |
| Direction | Open |
| Telemetry | Verified, poll only |
| Photo radar | Open |
| Mute | Verified |
| Unmute | Verified |
| Lockout | Open |
| Settings | Inferred (full layout from Radenso's published code) |
