"""Core-set node-economy check (scripts/quality/node_economy.py; TODO.md).

Holds each style's core glyphs (~184 contour-bearing glyphs: a-z with
dotlessi/uni0237, A-Z, lining and old-style figures, basic punctuation, core
f-ligatures, Greek and Cyrillic basic alphabets) to two measures:
  - surplus: on-curve nodes exceeding its counterpart (Regular for Italic and
    Bold, Italic for BoldItalic) by more than MAX_SURPLUS (4, redraw.py's gate)
  - off: on-curve nodes between two curves that are neither true corners
    (> 8 degrees) nor at horizontal/vertical extremes

data/node-economy.txt (and node-economy-Italic.txt, node-economy-Bold.txt,
node-economy-BoldItalic.txt) lists what is known and only shrinks; after an
intended change: scripts/update_test_data.py --node-economy --ufo UFO.
"""

import math
import sys

import ufoLib2
from conftest import ROOT, style_data
from fontTools.pens.pointPen import ReverseContourPointPen
from test_composites import read_list
from ufoLib2.objects import Glyph

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import node_economy  # noqa: E402

K = 0.5523  # quarter-circle handle over radius


def _circle(radius=400, cx=500, cy=500, split_top_right=False):
    g = Glyph("o")
    g.width = 1000
    r, k = radius, K * radius
    pen = g.getPen()
    pen.moveTo((cx + r, cy))
    if split_top_right:
        # split the first quarter circle at t = 0.5 (45 degrees, off extremes)
        p0 = (cx + r, cy)
        p1 = (cx + r, cy + k)
        p2 = (cx + k, cy + r)
        p3 = (cx, cy + r)
        m01 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        m12 = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        m23 = ((p2[0] + p3[0]) / 2, (p2[1] + p3[1]) / 2)
        q0 = ((m01[0] + m12[0]) / 2, (m01[1] + m12[1]) / 2)
        q1 = ((m12[0] + m23[0]) / 2, (m12[1] + m23[1]) / 2)
        mid = ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2)
        pen.curveTo(m01, q0, mid)
        pen.curveTo(q1, m23, p3)
    else:
        pen.curveTo((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))
    pen.curveTo((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))
    pen.curveTo((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))
    pen.curveTo((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))
    pen.closePath()
    return g


def test_circle_at_extremes_has_no_off_nodes():
    g = _circle()
    assert node_economy.node_count(g) == 4
    assert node_economy.off_structure_nodes(g) == []


def test_off_extreme_smooth_node_is_found():
    g = _circle(split_top_right=True)
    assert node_economy.node_count(g) == 5
    found = node_economy.off_structure_nodes(g)
    assert len(found) == 1
    expected = round(500 + 400 / math.sqrt(2))
    assert abs(found[0][0] - expected) <= 2 and abs(found[0][1] - expected) <= 2


def test_corners_and_line_ends_are_not_off_nodes():
    g = Glyph("dshape")
    g.width = 600
    pen = g.getPen()
    pen.moveTo((100, 0))
    pen.lineTo((100, 500))
    # curve from line end to a sharp corner (90 deg turn into another curve)
    pen.curveTo((260, 500), (400, 400), (400, 250))
    pen.curveTo((320, 200), (260, 0), (100, 0))
    pen.closePath()
    assert node_economy.off_structure_nodes(g) == []


def test_surplus_threshold():
    src = ufoLib2.Font()
    dst = ufoLib2.Font()
    src.layers.defaultLayer.insertGlyph(_circle(), "o")
    # 4 nodes vs 4 -> clean; 9 nodes vs 4 (+5 > MAX_SURPLUS=4) -> flagged
    g = Glyph("o")
    pen = g.getPen()
    pts = [(round(500 + 400 * math.cos(2 * math.pi * i / 9)), round(500 + 400 * math.sin(2 * math.pi * i / 9)))
           for i in range(9)]
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()
    dst.layers.defaultLayer.insertGlyph(g, "o")
    keys = node_economy.economy_keys(dst, src, glyphs=["o"])
    assert keys == {"o surplus 5": "9 vs 4 (+5)"}


def test_off_structure_invariant_to_winding_and_start(ufo):
    """Reversing contours or starting at another node gives the same off-structure nodes."""
    def transform(glyph, reverse):
        g = Glyph(glyph.name)
        pen = g.getPointPen()
        for c in glyph.contours:
            if reverse:
                c.drawPoints(ReverseContourPointPen(pen))
                continue
            pts = list(c.points)
            ons = [i for i, p in enumerate(pts) if p.type]
            k = ons[len(ons) // 2] if ons else 0
            pen.beginPath()
            for p in pts[k:] + pts[:k]:
                pen.addPoint((p.x, p.y), p.type, p.smooth)
            pen.endPath()
        return g

    for name in ("a", "e", "g", "n", "o", "s", "S", "two"):
        if name not in ufo or not ufo[name].contours:
            continue
        expected = node_economy.off_structure_nodes(ufo[name])
        assert node_economy.off_structure_nodes(transform(ufo[name], True)) == expected, name
        assert node_economy.off_structure_nodes(transform(ufo[name], False)) == expected, name


def test_core_node_economy(ufo, ufo_path):
    listed = read_list(style_data("node-economy.txt", ufo_path).name)
    found = node_economy.economy_keys(ufo, node_economy.counterpart_font(ufo_path))
    new = {k: v for k, v in found.items() if k not in listed}
    stale = sorted(set(listed) - set(found))
    assert not new, ("core node-economy findings (python scripts/quality/node_economy.py UFO; "
                     f"if intended: update_test_data.py --node-economy --ufo UFO): {new}")
    assert not stale, f"core node-economy findings improved, remove from the list: {stale}"


def test_update_test_data_node_economy_preserves_existing_reasons(tmp_path, monkeypatch):
    import update_test_data as updater

    ufo_path = tmp_path / "MyiaDidot-Regular.ufo"
    ufo = ufoLib2.Font()
    ufo.layers.defaultLayer.insertGlyph(_circle(split_top_right=True), "o")
    ufo["o"].unicodes = [ord("o")]
    ufo.save(ufo_path)
    baseline = tmp_path / "node-economy.txt"
    baseline.write_text("# header\no off 1                          # kept note\n")
    monkeypatch.setattr(updater, "style_data", lambda *_: baseline)
    monkeypatch.setattr(updater, "read_list", lambda *_: {"o off 1": "kept note"})
    monkeypatch.setattr(sys, "argv", ["update_test_data.py", "--node-economy", "--ufo", str(ufo_path)])
    updater.main()
    lines = [ln for ln in baseline.read_text().splitlines() if not ln.startswith("#")]
    assert lines == ["o off 1                          # kept note"]
