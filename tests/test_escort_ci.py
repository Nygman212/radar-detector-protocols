"""Redline Ci 360c rules, from test-vectors/escort.yaml."""
import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = yaml.safe_load((ROOT / "test-vectors" / "escort.yaml").read_text())
CI = [c for c in SPEC["frames"] if c.get("model") == "Redline Ci 360c"]


def decoder():
    mspec = importlib.util.spec_from_file_location("escort_ci_decoder", ROOT / SPEC["decoder"])
    mod = importlib.util.module_from_spec(mspec)
    mspec.loader.exec_module(mod)
    return mod


def _laser_records(mod):
    for case in CI:
        out = mod.decode(bytes.fromhex(case["hex"].replace(" ", "")))
        for rec in out.get("alerts", []):
            if rec["band"] == "Laser":
                yield case, rec


def test_ci_laser_r0_is_01_and_r1_is_known():
    """r0 was 01 on every Ci laser record. Every r1 but the one-off 0A is in the table."""
    mod = decoder()
    seen = set()
    for case, rec in _laser_records(mod):
        assert rec["laser_r0"] == 1, case["name"]
        seen.add(rec["laser_r1"])
    assert seen - {0x0A} == set(mod.CI_LASER_R1)


def test_ci_locked_out_records_clear_bit5():
    mod = decoder()
    for case in CI:
        if "locked-out" not in case["name"]:
            continue
        out = mod.decode(bytes.fromhex(case["hex"].replace(" ", "")))
        assert out["alerts"] and all(not r["bit5"] for r in out["alerts"]), case["name"]


def test_ci_band_block_change_is_x_multaradar_mesta():
    mod = decoder()
    before = mod.band_block_bits(bytes.fromhex("0202 3A79 0000"))
    after = mod.band_block_bits(bytes.fromhex("0302 3A79 0602"))
    changed = {k for k in before if before[k] != after[k]}
    assert changed == {"x", "multaradar", "multaradar_cd", "multaradar_ct", "mesta_fusion"}
