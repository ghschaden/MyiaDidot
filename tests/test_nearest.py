"""No two letters all but touch (scripts/quality/nearest.py): the smallest
distance of two inks, which the pair tests' average does not see. The known ones
are in data/nearest*.txt ("pair  # N units: why", "sc" before a small caps' pair).
A new pair fails, a listed one that is fixed fails (delete its line), and so does
one more than SLACK nearer than listed."""

import os
import re
import sys
from pathlib import Path

import pytest
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
SLACK = 3


def judge(found, listed):
    """(new, nearer than listed, fixed)"""
    was = {p: int(re.match(r"(\d+) units", why)[1]) for p, why in listed.items()}
    return ({p: g for p, g in found.items() if p not in was},
            {p: (was[p], g) for p, g in found.items() if p in was and g < was[p] - SLACK},
            sorted(set(was) - set(found)))


def test_judge():
    listed = {"Tu": "20 units: x", "Tv": "20 units: x", "sc uu": "5 units: x"}
    assert judge({"Tu": 17, "Tv": 16, "Tw": 4}, listed) == ({"Tw": 4}, {"Tv": (20, 16)}, ["sc uu"])


def test_letters_do_not_all_but_touch(otf_path, ufo_path):
    import nearest

    try:
        found = nearest.findings(Path(ufo_path).stem.split("-", 1)[-1], otf_path)
    except FileNotFoundError:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    new, nearer, fixed = judge({p: g for p, (g, _) in found.items()}, read_list(style_data("nearest.txt", ufo_path).name))
    assert not new, f"letters nearer than {nearest.FLOOR} units and than in the references: {new}"
    assert not nearer, f"nearer than listed (listed, now): {nearer}"
    assert not fixed, f"no longer near, remove from the list: {fixed}"
