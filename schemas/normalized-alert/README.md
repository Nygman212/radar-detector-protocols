# Standardized Cross-Detector Alert Schema (Draft v1.0.0)

A vendor-agnostic abstraction layer designed to sit above individual radar detector and laser countermeasure protocols (Valentine One Gen 2 ESP, Uniden R4/R8/R9 BLE, Radenso DS1, Escort Redline/Max 360c, and AntiLaser Priority).

The goal is to allow companion apps, HUDs, and vehicle bridges to support drop-in detectors without rewriting downstream alert, display, or filtering logic.

---

## Architecture Overview

The contract is split into three layers:

1. **Capability Manifest (Handshake):** Sent once on connect. Distinguishes between *"this hardware does not support arrows or onboard GPS"* and *"this frame did not include a value."*
2. **Alert Frame (Snapshot Model):** Sent on state change plus a low-rate heartbeat. Each frame carries the full authoritative list of active alerts so a dropped BLE/serial packet never leaves a phantom alert stuck on screen.
3. **Enumerated Trigger Taxonomy + `vendor_ext`:** Standardizes common threat categories and suppression states while preserving an optional vendor-namespaced object (`vendor_ext`) for experimental or brand-specific telemetry.

---

## Core Default Rules (Blank Fields)

To ensure safe, predictable behavior across all supported hardware:

1. **Never fabricate measurements:** Unreported numeric telemetry (`frequency_mhz`, `bars`, `vehicle_speed_kph`, `lat`/`lon`) defaults to `null`, never `0` (since `0` is a valid real-world reading such as stationary speed or V1's 0-bar LED state). Unreported enums default to `"UNKNOWN"`.
2. **Fail-loud on threat flags:** Every suppression or demotion flag (`is_muted`, `is_low_priority`, `is_suspected_false`, `is_locked_out`) defaults to `false`, and `suppression.reason` defaults to `"NONE"`. A blank field must never silence a live threat.
3. **Conservative capability defaults:** Optional hardware features in the manifest default to `false` (and `max_concurrent_alerts` defaults to `1`). Adapters opt into what their hardware actually exposes.

See [`defaults.json`](./defaults.json) for the baseline JSON objects adapters can deep-merge live telemetry onto.

---

## Cross-Detector Trigger Matrix

| Trigger Domain | V1 Gen 2 (ESP) | Uniden R4 / R8 / R8w / R9 (BLE) | Escort Redline / Max 360c | Radenso DS1 | ALP / R9 Transponders |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Core Radar Bands** | X, K, Ku, Ka | X, K, Ka | X, K, Ka, POP | X, K, Ka | Via 3rd-party radar head |
| **Photo / Low-Powered RF** | MRCD/T (via Euro/K window) | MRCD/T, Gatso RT3/RT4 | MultaRadar (region-dependent) | MRCD/T, Gatso | N/A |
| **Frequency & Strength** | Exact GHz + 0–6 bars + raw front/rear | Exact GHz + 1–8 bars (0.5 increments) + raw signal | Exact GHz + bar scale | Exact GHz + bar scale | N/A |
| **Directionality** | Front, Side, Rear | Front, Side, Rear (R8/R9) | Front, Side, Rear | None (single antenna) | Per-head zone (F1–F3, R1–R2) |
| **Laser / LIDAR** | Generic Laser | Laser + Gun ID + Direction | Generic Laser + Direction | Generic Laser | Gun ID, pulse rate, jamming state, parking mode |
| **Hardware Filtering Flags** | Priority, Junk/Trash, Mute | Mute, K/Ka Block (`Weak`, `Mute`, `-P` low priority), Auto/Manual Lockout | IVT/BSM filter, AutoLearn Lockout | Auto/Manual GPS Lockout | LCC (Laser Cruise Control) filter |
| **GPS / POI Triggers** | None (app-side) | RLC, Speed Cam, User Mark, Overspeed | RLC, Speed Cam, Speed Traps | RLC, Speed Cam, User Mark | Optional GPS speed-threshold |
| **System / Health Events** | Low voltage, mode changes | Low battery, GPS fix, memory full | Wi-Fi/BT/GPS status | GPS/USB status | Disconnected sensor head, low voltage, jam timeout |

---

## Enumerated Taxonomy

* **`category`:** `RF_RADAR`, `LASER`, `GPS_POI`, `SYSTEM`, `UNKNOWN`
* **`subtype` (`RF_RADAR`):** `X`, `K`, `KA`, `KU`, `MRCD`, `MRCT`, `GATSO_RT3`, `GATSO_RT4`, `GATSO_24G`, `STRELKA`, `REDFLEX`, `MULTANOVA`, `RDD_VG2`, `RDD_SPECTRE`, `UNKNOWN_RF`
* **`subtype` (`LASER`):** `LIDAR_GENERIC`, `LIDAR_IDENTIFIED`, `LASER_CRUISE_CONTROL`, `PARKING_OBSTACLE`
* **`subtype` (`GPS_POI`):** `RED_LIGHT_CAM`, `SPEED_CAM`, `RLC_SPEED_COMBO`, `AVG_SPEED_ZONE`, `USER_MARK`, `SCHOOL_ZONE`, `OVERSPEED_LIMIT`
* **`subtype` (`SYSTEM`):** `LOW_VOLTAGE`, `GPS_FIX_LOST`, `GPS_FIX_ACQUIRED`, `SENSOR_FAULT`, `OVERHEAT`, `MEMORY_FULL`
* **`direction`:** `FRONT`, `SIDE`, `REAR`, `OMNI`, `UNKNOWN`
* **`suppression.reason`:** `NONE`, `USER_MUTE`, `AUTO_MUTE`, `LOW_SPEED_MUTE`, `GPS_LOCKOUT`, `FREQ_BLOCK`, `BSM_IVT_FILTER`, `JUNK_FIGHTER`
* **`laser.defense_state`:** `RECEIVE_ONLY`, `JAMMING`, `JTK_TIMEOUT`, `PARKING`

---

## Protocol Edge Cases Addressed

* **Normalized + Native Strength:** Stores both `normalized` (`0.0–1.0`) and native `bars` (float, supporting 0.5-bar increments) / `bars_max` / `raw_front` / `raw_rear`.
* **Muted vs. Low Priority vs. Filtered:** `is_muted`, `is_low_priority` (e.g., Uniden Ka Block `-P`), `is_suspected_false` (V1G2 Junk/Trash, IVT/BSM), and `is_locked_out` are tracked independently.
* **Synthetic `alert_id`:** Hardware without native alert IDs must have stable encounter IDs synthesized by the adapter (e.g., `<category>_<subtype>_<freq_or_slot>`).
* **Hardware Command Carve-Outs:** Manifest explicitly advertises `can_unmute_laser` (e.g., `false` for V1G2 ESP) and supported `commands`.
