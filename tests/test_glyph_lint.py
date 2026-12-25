"""Outlines gone wrong: no specks, pinholes, slivers, notches or steps beyond
the known ones.

scripts/glyph_lint.py finds them; each style has its list of known findings,
data/glyph-lint.txt (the Regular's), glyph-lint-Italic.txt, glyph-lint-Bold.txt:
one "glyph kind count" per line with a reason. A new finding fails, and so
does a listed one that is gone (delete its line), so the lists only shrink.
After an intended change: scripts/update_test_data.py --lint.
"""

import pathops
from conftest import style_data
from glyph_lint import cross_findings
from lint_cache import lint
from make_bold import uncross
from test_composites import read_list
from ufoLib2.objects import Glyph


def _poly(pts):
    g = Glyph("x")
    pen = g.getPen()
    pen.moveTo(pts[0])
    for pt in pts[1:]:
        pen.lineTo(pt)
    pen.closePath()
    return g


def test_cross_findings_and_uncross():
    # a simple rectangle does not cross itself
    box = _poly([(0, 0), (0, 200), (100, 200), (100, 0)])
    assert cross_findings(box) == []
    assert uncross(box) is box

    # an inverted crotch bridge (arch running back into a vertical stem)
    bowtie = _poly([(0, 0), (0, 300), (100, 300), (100, 100), (40, 100), (140, 250), (200, 250), (200, 0)])
    found = cross_findings(bowtie)
    assert len(found) == 1 and found[0][0] == "cross"
    cleaned = uncross(bowtie)
    assert cross_findings(cleaned) == []
    # compiled ink (pathops.simplify) is unchanged
    p0, p1 = pathops.Path(), pathops.Path()
    bowtie.draw(p0.getPen())
    cleaned.draw(p1.getPen())
    assert abs(pathops.op(pathops.simplify(p0), pathops.simplify(p1), pathops.PathOp.XOR).area) < 1.0

    # a figure-8 crossing (zero net area, splits into two contours)
    fig8 = _poly([(0, 0), (0, 100), (100, 0), (100, 100)])
    found8 = cross_findings(fig8)
    assert len(found8) == 1 and found8[0][0] == "cross" and "2 contours" in found8[0][2]


def lint_keys(ufo):
    """{"glyph kind count": the findings, as text} for a font."""
    keys = {}
    for name, items in lint(ufo).items():
        kinds = {}
        for kind, where, detail in items:
            kinds.setdefault(kind, []).append(f"{where} {detail}")
        for kind, found in kinds.items():
            keys[f"{name} {kind} {len(found)}"] = "; ".join(found)
    return keys


def test_glyph_lint(ufo, ufo_path):
    listed = read_list(style_data("glyph-lint.txt", ufo_path).name)
    found = lint_keys(ufo)
    new = {k: v for k, v in found.items() if k not in listed}
    stale = sorted(set(listed) - set(found))
    assert not new, ("outlines gone wrong (python scripts/glyph_lint.py UFO GLYPH; if intended: "
                     f"update_test_data.py --lint): {new}")
    assert not stale, f"glyph-lint findings fixed, remove from the list: {stale}"
