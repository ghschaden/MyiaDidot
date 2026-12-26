"""Whole kinds of characters stand as far apart as in the references.

The pair tests measure over the font's own n n or H H, so a kind standing
too tight as a whole, or too wide a word space, passes them. Here the median
pair of each two kinds (letters, figures, stops, brackets and quotes, dashes,
signs: scripts/quality/spacing_audit.py) and the word space are held inside
the references' range. Single pairs are too noisy to hold.
Known ones: data/spacing-kinds*.txt, "kind kind  # off N: reason", N in units
(+ loose, - tight). A new one fails, a mended one still listed fails, and one
gone further off than listed by more than SLACK.
After an intended change: scripts/update_test_data.py --kinds --ufo UFO.
"""

import os
import re
import sys

import pytest
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
SLACK = 6


def kind_findings(ufo_path, otf):
    """{"kind kind": off}; None without the references."""
    import spacing_audit

    try:
        return spacing_audit.kinds_outside(ufo_path.stem.split("-", 1)[-1], otf)
    except FileNotFoundError:
        return None


def test_kinds_inside_the_references_range(otf_path, ufo_path):
    found = kind_findings(ufo_path, otf_path)
    if found is None:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    listed = read_list(style_data("spacing-kinds.txt", ufo_path).name)
    offs = {k: float(m[1]) for k, why in listed.items() if (m := re.match(r"off ([+-][\d.]+)", why))}
    assert set(offs) == set(listed), "a line without its off"
    new = {k: v for k, v in found.items() if k not in listed}
    worse = {k: f"{offs[k]:+.0f} -> {found[k]:+d}" for k in offs
             if k in found and (abs(found[k]) > abs(offs[k]) + SLACK or found[k] * offs[k] < 0)}
    assert not new, f"kinds outside the references' range, units (+ loose): {new}"
    assert not worse, f"kinds further off than listed: {worse}"
    assert not set(listed) - set(found), f"now in range, delete the lines: {sorted(set(listed) - set(found))}"


def test_a_kind_moved_is_found():
    from spacing_audit import verdict

    assert verdict(50, 40, [45, 55], [40, 40]) == 0
    assert verdict(60, 40, [45, 55], [40, 40]) == 5
    assert verdict(30, 40, [45, 55], [40, 40]) == -15
