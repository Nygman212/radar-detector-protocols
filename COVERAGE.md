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

| Feature | Redline 360c | MaxCam 360c | Max 4 |
|---|---|---|---|
| Connect and login | Verified with the official app. Third-party client open | Verified | Verified with the official app. Third-party client open |
| Alerts | Verified (`A9`) | Verified (`82`) | Verified for Ka (`82`). K, X, laser open |
| Direction | Open | Open | n/a (Inferred) |
| Photo radar | Open | Open | Open |
| Mute | Verified | Verified | Open |
| Unmute | Verified none | Open | Open |
| Lockout | Inferred | Inferred | Inferred |
| Settings | Verified (full map) | Verified (read, sensitivity write) | Verified (read and allowed values). Names Inferred, writes open |
| Band block | Verified | Inferred | Verified (read) |
| Laser pulse rate | n/a | n/a | Open |
| Dash cam | n/a | Open | n/a |

Not a detector: the Escort M2 dash cam advertises the Cobra service id but doesn't use the `F5` protocol. Filter it out.

Not tested: Max 360, Max 360c, Max 360 MKII, Redline Ci 360c. Whether they use the Escort protocol is open.

## Cobra

Uses the Escort framing and login. Details in `cobra/PROTOCOL.md`.

| Feature | RAD 700i | RAD 490i |
|---|---|---|
| Connect and login | Verified | Verified with the official app. Third-party client open |
| Services and characteristics | Inferred (same as the RAD 490i) | Verified |
| Alerts | Verified (`82`) | Verified for Ka (`82`). K, X, laser open |
| Direction | n/a (Inferred) | n/a (Inferred) |
| Photo radar | Open | Open |
| Mute | Verified | Open |
| Unmute | Verified (`9E 00`) | Open |
| Lockout | Verified (needs GPS fix, Inferred) | Open (no GPS, Inferred) |
| Settings | Verified (6 settings) | Verified (read and allowed values, 5 names). Writes open |
| Band block | Verified | Verified (read) |
| Laser pulse rate | Verified | Open |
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
