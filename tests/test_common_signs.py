"""Common pairs beside signs and in small caps: none outside the references'
range by two measures (scripts/quality/common_signs.py) but the known ones in
data/common-signs-known*.txt ("pair  # off N: why", "sc" before a small caps'
pair, N in units, + loose). A new pair fails, a listed one now in range fails
(delete its line), and so does one gone more than SLACK further off."""

import os
import re
import sys
from pathlib import Path

import pytest
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
SLACK = 10


def judge(found, listed):
    """(new, further off, now in range)"""
    was = {p: int(re.match(r"off ([+-]\d+)", why)[1]) for p, why in listed.items()}
    return ({p: off for p, off in found.items() if p not in was or off * was[p] < 0},
            {p: (was[p], off) for p, off in found.items() if p in was and abs(off) > abs(was[p]) + SLACK},
            sorted(set(was) - set(found)))


def test_judge():
    listed = {"a.": "off +30: x", "b.": "off +30: x", "sc ku": "off -20: x"}
    assert judge({"a.": 41, "b.": 40, "c.": 25}, listed) == ({"c.": 25}, {"a.": (30, 41)}, ["sc ku"])


def test_common_signs_and_small_caps(otf_path, ufo_path):
    import common_signs

    try:
        signs, small, unjudged = common_signs.findings(Path(ufo_path).stem.split("-", 1)[-1], otf_path)
    except FileNotFoundError:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    found = signs | {f"sc {p}": off for p, off in small.items()}
    new, worse, fixed = judge(found, read_list(style_data("common-signs-known.txt", ufo_path).name))
    assert not unjudged, f"neither measure can judge these: {unjudged}"
    assert not new, f"pairs outside the references' range, units: {new}"
    assert not worse, f"further off than listed (listed, now): {worse}"
    assert not fixed, f"now in range, remove from the list: {fixed}"
