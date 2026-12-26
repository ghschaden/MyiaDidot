"""Latin pairs in all four styles: none outside the references' range.

The upright's kerned Latin pairs (plus group members > 0.05 off their
model: italic_kerning.alike_outliers, docs/claude/spacing.md point 4), set
in the built font with kerning, their white over the style's own rhythm
(n n, H H, H n, n H: scripts/italic_kerning.py, share), against the same in
Bodoni Moda, Libre Bodoni, EB Garamond, Libertinus and Charis
(docs/claude/spacing.md, "One measure for Latin kerning"). With them the pairs
common in text, kerned or not (data/common-pairs.txt): these where they are
more than COMMON_MARGIN off and Libertinus and Charis both on that side. Each style's
known ones are in data/latin-pairs.txt, latin-pairs-Italic.txt,
latin-pairs-Bold.txt, and latin-pairs-BoldItalic.txt, "pair  # off N:
reason", N past the range in shares of the rhythm (+ loose, - tight). A new
pair fails, a listed one that is fixed fails (delete its line), and so does
one gone further off than listed (by more than SLACK). Needs the references
(build/refs/, scripts/quality/fetch_refs.py); skipped without.
After an intended change: scripts/update_test_data.py --latin --ufo UFO.
"""

import os
import re
import sys
from pathlib import Path

import pytest
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts"))
SLACK = 0.03
COMMON_MARGIN = 0.05


def common_pairs():
    lines = (ROOT / "tests" / "data" / "common-pairs.txt").read_text(encoding="utf-8").splitlines()
    return [p for line in lines if not line.startswith("#") for p in line.split()]


def latin_findings(ufo_path, otf):
    """{pair: off}; None without the references."""
    import italic_kerning

    style = Path(ufo_path).stem.split("-", 1)[-1]
    if style not in italic_kerning.ALL_STYLES:
        return {}
    try:
        kerned = italic_kerning.outside(style, otf, include_alike=True)
        common = italic_kerning.outside(style, otf, pairs=common_pairs(), cl_agree=True)
    except FileNotFoundError:
        return None
    return {p: off for p, off in common.items() if abs(off) > COMMON_MARGIN} | kerned


def test_latin_pairs(otf_path, ufo_path):
    found = latin_findings(ufo_path, otf_path)
    if found is None:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    listed = read_list(style_data("latin-pairs.txt", ufo_path).name)
    new = {p: off for p, off in found.items() if p not in listed}
    fixed = sorted(set(listed) - set(found))
    worse = {}
    for p, why in listed.items():
        m = re.match(r"off (-?[+\d.]+)", why)
        if p in found and m and abs(found[p]) > abs(float(m[1])) + SLACK:
            worse[p] = f"{m[1]} -> {found[p]}"
    assert not new, ("Latin pairs outside the references' range (scripts/italic_kerning.py; "
                     f"if intended: update_test_data.py --latin): {new}")
    assert not worse, f"Latin pairs further off than listed: {worse}"
    assert not fixed, f"Latin pairs now in range, remove from the list: {fixed}"


def test_quotes_and_hyphens(otf_path, ufo_path):
    """Capitals beside quotes and hyphens stand as in the references
    (scripts/quality/sign_pairs.py); letters' measure does not see them."""
    sys.path.insert(0, str(ROOT / "scripts" / "quality"))
    import sign_pairs

    try:
        found = sign_pairs.outside(Path(ufo_path).stem.split("-", 1)[-1], otf_path)
    except FileNotFoundError:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    assert not found, f"thousandths of the em outside the references' range (+ loose): {found}"
