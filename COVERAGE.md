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

## Escort family

| Feature | Redline 360c | MaxCam 360c | Cobra RAD 700i |
|---|---|---|---|
| Connect and login | Verified with the official app. Third-party client open | Verified | Verified |
| Alerts | Verified (`A9`) | Verified (`82`) | Verified (`82`) |
| Direction | Open | Open | n/a (Inferred) |
| Photo radar | Open | Open | Open |
| Mute | Verified | Verified | Verified |
| Unmute | Verified none | Open | Verified (`9E 00`) |
| Lockout | Inferred | Inferred | Verified (needs GPS fix, Inferred) |
| Settings | Verified (full map) | Verified (read, sensitivity write) | Verified (6 settings) |
| Band block | Verified | Inferred | Verified |
| Laser pulse rate | n/a | n/a | Verified |
| Dash cam | n/a | Open | n/a |

Not tested: Max 4, Max 360, Max 360c, Max 360 MKII, Redline Ci 360c. Whether they use the Escort protocol is open.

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
