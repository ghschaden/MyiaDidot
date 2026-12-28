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
import result_cache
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
        style = Path(ufo_path).stem.split("-", 1)[-1]
        inputs = [style, otf_path, *nearest.references(style), ROOT / "tests" / "data" / "common-pairs.txt"]
        found = result_cache.value("nearest", result_cache.PAIRS, inputs, lambda: nearest.findings(style, otf_path))
    except FileNotFoundError:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    new, nearer, fixed = judge({p: g for p, (g, _) in found.items()}, read_list(style_data("nearest.txt", ufo_path).name))
    assert not new, f"letters nearer than {nearest.FLOOR} units and than in the references: {new}"
    assert not nearer, f"nearer than listed (listed, now): {nearer}"
    assert not fixed, f"no longer near, remove from the list: {fixed}"


def test_the_gap_is_the_nearest_of_all_points(otf_path):
    """nearest.gap leaves out what cannot be nearest: against every point with every other"""
    import nearest
    import numpy as np
    import spacing_audit

    font, plain = spacing_audit.Font(otf_path), ({}, {})
    for pair in ("Tu", "Łł", "nn", "AV", "(l", "g,", "жд", "χρ", "i.", "WA"):
        (a, advance, _), (b, _, offset) = font.shape(pair, *plain)
        left, right = font.b._ink(a)[1], font.b._ink(b)[1] + (advance + offset, 0.0)
        whole = min(float(np.sqrt(((left - p) ** 2).sum(-1).min())) for p in right)
        assert nearest.gap(font, pair) == pytest.approx(whole, abs=1e-6), pair
        assert nearest.gap(font, pair, plain, whole + 0.01) == pytest.approx(whole, abs=1e-6), pair
        assert nearest.gap(font, pair, plain, whole - 0.01) is None, pair
    assert nearest.gap(font, "n ") is None
