"""Uniden BTreqSETC index to Settings 1 byte offset, from test-vectors/uniden.yaml setc_offsets."""
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
SPEC = yaml.safe_load((ROOT / "test-vectors" / "uniden.yaml").read_text())


def decoder():
    mspec = importlib.util.spec_from_file_location("uniden_settings_decoder", ROOT / SPEC["decoder"])
    mod = importlib.util.module_from_spec(mspec)
    mspec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("row", SPEC["setc_offsets"], ids=lambda r: "SETC %d" % r["index"])
def test_setc_offset(row):
    assert decoder().settings1_offset(row["index"]) == row["offset"]


def test_mapped_offsets_have_a_setc_row_or_low_index():
    """Every named Settings 1 offset above 140 must be backed by a captured index."""
    mod = decoder()
    captured = {r["offset"] for r in SPEC["setc_offsets"]}
    for off in mod.SETTINGS1_R8W:
        if off > 140:
            assert off in captured, off
