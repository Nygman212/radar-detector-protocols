"""ALP checksum and decoder rules, from test-vectors/alp.yaml."""
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = yaml.safe_load((ROOT / "test-vectors" / "alp.yaml").read_text())


def decoder():
    mspec = importlib.util.spec_from_file_location("alp_rules_decoder", ROOT / SPEC["decoder"])
    mod = importlib.util.module_from_spec(mspec)
    mspec.loader.exec_module(mod)
    return mod


DATA_FRAMES = [c for c in SPEC["frames"] if c.get("char", "data") == "data"]


@pytest.mark.parametrize("case", DATA_FRAMES, ids=lambda c: c["name"])
def test_checksum_holds(case):
    """Every captured data frame ends with the sum of the earlier bytes AND 7F."""
    fr = bytes.fromhex(case["hex"].replace(" ", ""))
    assert decoder().checksum(fr[:-1]) == fr[-1]


@pytest.mark.parametrize("case", DATA_FRAMES, ids=lambda c: c["name"])
def test_length_matches_header(case):
    fr = bytes.fromhex(case["hex"].replace(" ", ""))
    assert decoder().LENGTHS[fr[0]] == len(fr)


def test_bad_checksum_rejected():
    with pytest.raises(ValueError):
        decoder().decode(bytes.fromhex("90060E25"))


def test_front_and_rear_differ_only_in_direction_and_checksum():
    mod = decoder()
    lasers = [bytes.fromhex(c["hex"].replace(" ", "")) for c in DATA_FRAMES if c["expect"].get("type") == "laser"]
    by_gun = {}
    for fr in lasers:
        by_gun.setdefault(fr[2], {})[fr[1]] = fr
    for gun, pair in by_gun.items():
        assert set(pair) == {0x06, 0x07}, gun
        assert pair[0x07][3] == pair[0x06][3] + 1
        assert mod.decode(pair[0x06])["gun"] == mod.decode(pair[0x07])["gun"]


def test_pin_characteristic_not_decoded():
    with pytest.raises(ValueError):
        decoder().decode(b"", "pin")
