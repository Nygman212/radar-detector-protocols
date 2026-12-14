"""Run each brand's decoder against its test vectors.

Every test-vectors/<brand>.yaml names its decoder module. Binary brands give hex,
text brands give text. Run with: pytest
"""
import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
VECTOR_FILES = sorted((ROOT / "test-vectors").glob("*.yaml"))


def load(path):
    spec = yaml.safe_load(path.read_text())
    mod_path = ROOT / spec["decoder"]
    mspec = importlib.util.spec_from_file_location("%s_decoder" % spec["brand"].replace("-", "_"), mod_path)
    mod = importlib.util.module_from_spec(mspec)
    mspec.loader.exec_module(mod)
    return spec, mod


def unhex(s):
    return bytes.fromhex(s.replace(" ", ""))


def subset(expected, actual, where):
    """Check that every key in expected matches actual. Lists must match in length."""
    if isinstance(expected, dict):
        assert isinstance(actual, dict), where
        for k, v in expected.items():
            assert k in actual, "%s: missing %r" % (where, k)
            subset(v, actual[k], "%s.%s" % (where, k))
    elif isinstance(expected, list) and expected and isinstance(expected[0], dict):
        assert len(expected) == len(actual), where
        for i, (e, a) in enumerate(zip(expected, actual)):
            subset(e, a, "%s[%d]" % (where, i))
    else:
        assert expected == actual, "%s: expected %r, got %r" % (where, expected, actual)


def cases(section):
    out = []
    for path in VECTOR_FILES:
        spec = yaml.safe_load(path.read_text())
        for i, case in enumerate(spec.get(section, [])):
            out.append(pytest.param(path, case, id="%s:%s:%s" % (path.stem, case.get("model", ""), case["name"])))
    return out


@pytest.mark.parametrize("path,case", cases("frames"))
def test_frame(path, case):
    _, mod = load(path)
    data = case["text"].encode() if "text" in case else unhex(case["hex"])
    args = [case["char"]] if "char" in case else []  # Uniden, Radenso DS1: which characteristic
    subset(case["expect"], mod.decode(data, *args), case["name"])


@pytest.mark.parametrize("path,case", cases("streams"))
def test_stream(path, case):
    _, mod = load(path)
    buf = mod.FrameBuffer()
    frames = [f for chunk in case["notifications"] for f in buf.feed(unhex(chunk))]
    cmd_of = getattr(mod, "frame_cmd", lambda f: f[2])
    assert ["%02X" % cmd_of(f) for f in frames] == case["expect_cmds"]
    assert not buf.buf, "bytes left over"


@pytest.mark.parametrize("path,case", cases("client_frames"))
def test_client_frame(path, case):
    _, mod = load(path)
    if "text" in case:
        assert mod.frame(case["code"], case["args"]) == case["text"].encode()
        return
    data = [int(x, 16) for x in case["data"]]
    assert mod.frame(int(case["cmd"], 16), *data) == unhex(case["hex"])


def test_have_vectors():
    assert VECTOR_FILES, "no test vector files found"
