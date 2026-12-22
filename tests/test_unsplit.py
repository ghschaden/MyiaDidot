"""derive.unsplit: the curves pathops cut apart are joined again, and only
those. A drawn base comes back to the recipes in whole units; sheared into
the upright frame, a near-straight curve of it bends by a fraction of a
unit, and pathops cut it into pieces (the Bold Italic Ɠ Ǥ's 29-unit curve
at G's 1183,402 in three, wobbles, when G was marked drawn; 2026-12-02).
A curve split exactly is one again; a node that holds an extreme (of
RENOISE or more, or any whose tangent is on an axis: the Italic's
ligatures add every extreme after the cut, and a joined one came back a
unit off, a crumb, 2026-12-02), or one where two different curves meet,
stays."""

import sys

import pathops
from conftest import ROOT
from fontTools.pens.recordingPen import RecordingPen

sys.path.insert(0, str(ROOT / "scripts"))
import derive  # noqa: E402


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _split(c, t):
    p01, p12, p23 = _lerp(c[0], c[1], t), _lerp(c[1], c[2], t), _lerp(c[2], c[3], t)
    a, b = _lerp(p01, p12, t), _lerp(p12, p23, t)
    m = _lerp(a, b, t)
    return (c[0], p01, a, m), (m, b, p23, c[3])


def _closed(curves):
    """a contour of the curves given, closed by a line back to the start"""
    rec = RecordingPen()
    rec.moveTo(curves[0][0])
    for c in curves:
        rec.curveTo(*c[1:])
    rec.lineTo((0, 0))
    rec.closePath()
    return rec


def _curves(rec):
    return [op for op, _ in rec.value if op == "curveTo"]


def test_a_split_curve_is_one_again():
    c = ((0, 0), (10, 100), (12, 200), (5, 300))  # near-straight, as G's at 1183,402
    rec = _closed(_split(c, 0.4))
    assert derive.unsplit(rec) == 1
    assert len(_curves(rec)) == 1
    got = next(args for op, args in rec.value if op == "curveTo")
    assert all(abs(p[0] - q[0]) < 1e-6 and abs(p[1] - q[1]) < 1e-6 for p, q in zip(got, c[1:]))


def test_an_extreme_keeps_its_node():
    c = ((0, 0), (200, 100), (200, 200), (0, 300))  # a bowl's side, its extreme at x 150
    rec = _closed(_split(c, 0.5))
    assert derive.unsplit(rec) == 0
    assert len(_curves(rec)) == 2


def test_two_curves_that_merely_meet_stay_two():
    a = ((0, 0), (20, 100), (40, 150), (60, 200))
    b = ((60, 200), (80, 250), (70, 280), (50, 300))  # smooth at 60,200, not one curve
    rec = _closed([a, b])
    assert derive.unsplit(rec) == 0


def test_pathops_pieces_of_a_drawn_curve_are_joined():
    """the Bold Italic G's curve near 1183,402 in the upright frame, whole
    units, cut by pathops in a union: joined back into one"""
    rec = RecordingPen()
    rec.moveTo((1045.78, 402))
    rec.curveTo((1045.79, 413), (1044.62, 421), (1044.9, 431))
    rec.lineTo((900, 431))
    rec.lineTo((900, 402))
    rec.closePath()
    path = pathops.Path()
    rec.replay(path.getPen())
    out = RecordingPen()
    pathops.union([path], out)
    derive.unsplit(out)
    assert len(_curves(out)) == 1


def test_every_base_is_unsplit():
    """the cut curves are joined again whatever the base, drawn or made in
    the same run, in every generator (2026-12-02, the designer: before,
    only make_bold's drawn bases); UNSPLIT off leaves them cut"""
    import ufoLib2

    font = ufoLib2.Font()
    base = font.newGlyph("base")
    c = ((0, 0), (10, 100), (12, 200), (5, 300))
    a, b = _split(c, 0.4)
    pen = base.getPen()
    pen.moveTo(a[0])
    pen.curveTo(*a[1:])
    pen.curveTo(*b[1:])
    pen.lineTo((-100, 300))
    pen.lineTo((-100, 0))
    pen.closePath()
    was = derive.UNSPLIT
    try:
        for on, drawn, curves in ((True, False, 1), (True, True, 1), (False, True, 2)):
            derive.UNSPLIT = on
            if drawn:
                base.lib["org.myiadidot.drawn"] = {"date": "2026-12-02"}
            out = derive.merged(font, base, RecordingPen())
            assert len(_curves(out)) == curves
    finally:
        derive.UNSPLIT = was


def test_joined_curves_rounded_smoothly():
    """a glyph with joined curves is rounded by round_smoothly (draw_path's
    smooth), but in the Bold Italic, which make_bold turns off
    (derive.ROUNDING: the stroker's fit moved, ᴅ's bowl in pieces)"""
    src = (ROOT / "scripts" / "make_bold.py").read_text(encoding="utf-8")
    assert "derive.ROUNDING = derive.Rounding(joined=not italic)" in src
    assert derive.ROUNDING.joined


def test_a_node_on_an_axis_tangent_stays():
    c = ((0, 0), (0, 60), (0, 80), (0, 100))  # a vertical run, cut where its tangent is on the axis
    rec = _closed(_split(c, 0.5))
    assert derive.unsplit(rec) == 0
