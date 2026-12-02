"""scripts/redraw.py: an outline redrawn onto extremes, corners and line ends."""

import math

import numpy as np
import pytest
import redraw as R
import ufoLib2
from conftest import SOURCES
from quality.checks import construction
from ufoLib2.objects import Glyph


def oval(name="o", arcs=8, slant=0.27, rx=400, ry=450, turn=0.3):
    """a slanted oval drawn with `arcs` curves, its nodes off the extremes"""
    g = Glyph(name)
    pen = g.getPen()
    k = 4 / 3 * math.tan(math.pi / (2 * arcs))
    P = lambda x, y: (round(500 + x + slant * y), round(430 + y))  # noqa: E731
    at = lambda a: (rx * math.cos(a), ry * math.sin(a))  # noqa: E731
    d = lambda a: (-rx * math.sin(a), ry * math.cos(a))  # noqa: E731
    pen.moveTo(P(*at(turn)))
    for i in range(arcs):
        a, b = turn + 2 * math.pi * i / arcs, turn + 2 * math.pi * (i + 1) / arcs
        (x0, y0), (x1, y1), (dx0, dy0), (dx1, dy1) = at(a), at(b), d(a), d(b)
        pen.curveTo(P(x0 + k * dx0, y0 + k * dy0), P(x1 - k * dx1, y1 - k * dy1), P(x1, y1))
    pen.closePath()
    g.width = 1000
    return g


def stem_and_arch():
    """a stem whose side runs into an arch with a kink of about 4 degrees,
    a line of 4 units left in the crotch, square corners at the foot"""
    g = Glyph("h")
    pen = g.getPen()
    pen.moveTo((100, 0))
    pen.lineTo((100, 600))
    pen.curveTo((114, 800), (240, 900), (400, 900))  # leaves the stem 4 degrees off upright
    pen.curveTo((560, 900), (700, 780), (700, 600))
    pen.lineTo((700, 0))
    pen.lineTo((560, 0))
    pen.lineTo((560, 600))
    pen.curveTo((560, 700), (500, 780), (400, 780))
    pen.curveTo((320, 780), (262, 700), (242, 603))
    pen.lineTo((240, 600))                            # the crotch's leftover
    pen.curveTo((240, 400), (240, 200), (240, 0))     # a straight side drawn as a curve
    pen.closePath()
    g.width = 800
    return g


def kinds(glyph):
    out = []
    for c in glyph.contours:
        pts = list(c.points)
        for i, p in enumerate(pts):
            if p.type:
                out.append(("smooth" if p.smooth else "corner", p.x, p.y, pts[i - 1], pts[(i + 1) % len(pts)]))
    return out


def test_oval_onto_its_four_extremes():
    g = oval()
    new, rep = R.redraw(g)
    assert rep["nodes_before"] == 8 and rep["nodes_after"] == 4
    assert rep["count"] == {"corner": 0, "line": 0, "extreme": 4, "extra": 0}
    assert rep["dev"] < 1.5 and rep["bounds_moved"] <= 1 and abs(rep["area"]) < 0.3
    assert R.gate(rep) == ([], [])
    # every node smooth, on whole units, its handles level or upright
    for kind, x, y, before, after in kinds(new):
        assert kind == "smooth" and x == int(x) and y == int(y)
        assert (before.x == x == after.x) or (before.y == y == after.y)
    assert not construction(new)
    # one curvature at the nodes, which the eight arcs' rounding had not
    assert rep["jump"] < 0.1


def test_redrawing_the_redrawn_changes_nothing_much():
    once, _ = R.redraw(oval())
    twice, rep = R.redraw(once)
    assert rep["nodes_after"] == R.node_count(once) and rep["dev"] < 1


def test_kink_made_smooth_short_line_closed_corners_kept():
    g = stem_and_arch()
    assert any(f[0] == "kink" for f in construction(g))
    new, rep = R.redraw(g)
    assert not rep["findings"] and R.gate(rep)[0] == []
    assert any("made smooth" in n for n in rep["notes"]) and any("closed" in n for n in rep["notes"])
    corners = {(x, y) for kind, x, y, *_ in kinds(new) if kind == "corner"}
    assert {(100, 0), (700, 0), (560, 0), (240, 0)} <= corners
    # the stem's side still a line, the arch leaving it in its direction
    stem = next(k for k in kinds(new) if (k[1], k[2]) == (100, 600))
    assert stem[0] == "smooth" and stem[4].x == 100 and stem[4].y > 600
    assert rep["nodes_after"] <= rep["nodes_before"]


def test_an_extra_node_only_where_one_curve_does_not_hold():
    g = oval(rx=250, ry=450, slant=0.6)  # a narrow oval far slanted: its long flanks
    loose, rep_loose = R.redraw(g, tol=8)
    tight, rep_tight = R.redraw(g, tol=0.3)
    assert rep_loose["count"]["extra"] == 0
    assert rep_tight["count"]["extra"] > 0 and rep_tight["dev"] < rep_loose["dev"]
    assert R.gate(rep_tight)[1]  # extras off extremes and inflections are remarked


def test_spec_adds_and_drops_nodes():
    g = oval()
    plain, _ = R.redraw(g)
    top = max((p for c in plain.contours for p in c.points if p.type), key=lambda p: p.y)
    more, rep = R.redraw(g, spec={"extra": [[500 - 283 + 86, 430 + 318]]})
    assert rep["count"]["extra"] == 1 and rep["extras"] == ["spec"]
    fewer, rep = R.redraw(g, spec={"drop": [[top.x, top.y]], "tol": 50})
    assert rep["count"]["extreme"] == 3 and rep["tol"] == 50
    with pytest.raises(ValueError):
        R.redraw(g, spec={"drop": [[5000, 5000]]})


def test_spec_extra_on_a_node_of_the_structure_is_refused():
    """an extra where the structure has a node already made a span of no
    length, and fit_cubic's early return crashed the fit (Italic beta at
    192,-531, the place its gate named; 2026-11-14): refused by name"""
    g = oval()
    plain, _ = R.redraw(g)
    top = max((p for c in plain.contours for p in c.points if p.type), key=lambda p: p.y)
    with pytest.raises(ValueError, match="has a node there already"):
        R.redraw(g, spec={"extra": [[top.x, top.y]]})
    ctrl = R.fit_cubic(np.array([[10.0, 10.0], [10.0, 10.0]]), np.array([10.0, 10.0]), np.array([1.0, 0.0]),
                       np.array([10.0, 10.0]), np.array([1.0, 0.0]))
    assert ctrl.shape == (4, 2)


def test_refuses_what_it_cannot_redraw():
    g = oval()
    g.components.append(ufoLib2.objects.Component("o"))
    with pytest.raises(ValueError):
        R.redraw(g)


def test_gate_names_the_failures():
    rep = {"dev": 5.2, "dev_at": [1, 2], "findings": [["kink", "3,4", "5.0 degrees"]], "nodes_after": 9,
           "nodes_before": 8, "bounds_moved": 0, "area": 0.1, "extras": [], "jump": 0.1, "jump_at": [0, 0],
           "jump_before": 0.2}
    rep["tol"] = 2.0
    fail, look = R.gate(rep, counterpart=4)
    assert len(fail) == 2 and "5.2 units" in fail[0] and "kink" in fail[1]
    assert "more nodes" in look[0] and look[1] == "9 nodes against the Regular's 4"


def test_gate_names_a_step_the_letter_had_before():
    """a step at the place of one in the target is the shape's (the
    Italic's Euro, 2026-11-15): it fails all the same, named so that it
    is handed back and not tried with spec entries; a step the redraw
    made is not"""
    rep = {"dev": 1.0, "dev_at": [1, 2], "findings": [["step", "98,616", "58 units aside"],
                                                      ["step", "400,20", "30 units aside"]],
           "own_steps": ["99,615"], "nodes_after": 8, "nodes_before": 8, "bounds_moved": 0, "area": 0.1,
           "extras": [], "jump": 0.1, "jump_at": [0, 0], "jump_before": 0.2, "tol": 2.0}
    fail, _look = R.gate(rep)
    assert len(fail) == 2
    assert "the letter's own" in fail[0] and "hand back" in fail[0]
    assert "the letter's own" not in fail[1]


def test_install_marks_the_italic_glyph_drawn(tmp_path):
    from drawn import is_drawn

    font = ufoLib2.Font()
    font.info.italicAngle, font.info.openTypeOS2WeightClass = -15.2, 400
    g = oval()
    g.lib[R.ITALIC_SOURCE_KEY] = "Old Standard"
    font.layers.defaultLayer.insertGlyph(g, "o")
    new, rep = R.redraw(font["o"])
    R.install(font, "o", new, "2026-11-10", "proofs/sheet.pdf", rep)
    assert R.node_count(font["o"]) == 4 and font["o"].width == 1000
    assert font["o"].lib[R.ITALIC_SOURCE_KEY] == "drawn" and is_drawn(font["o"])
    assert font["o"].lib["org.myiadidot.drawn"]["why"] == "redrawn onto clean nodes, proofs/sheet.pdf"
    assert font["o"].lib[R.KEY]["source"] == "Old Standard" and font["o"].lib[R.KEY]["review"] == "proofs/sheet.pdf"
    font.save(tmp_path / "x.ufo")
    assert R.node_count(ufoLib2.Font.open(tmp_path / "x.ufo")["o"]) == 4


def test_the_italic_o_passes_the_gate():
    font = ufoLib2.Font.open(SOURCES / "MyiaDidot-Italic.ufo")
    new, rep = R.redraw(font["o"])
    assert R.gate(rep)[0] == [] and rep["nodes_after"] <= rep["nodes_before"]
    assert new.width == font["o"].width and [a.name for a in new.anchors] == [a.name for a in font["o"].anchors]


def test_a_curve_bent_back_at_one_end_is_found_and_mended():
    import numpy as np

    # the Italic n's 809,649 as first fitted: its second handle a unit and
    # a half past the point where the stem's line and the upright meet
    bent = np.array([[809, 649], [829, 694], [843, 724], [843, 764]], float)
    end, degrees = R.wrong_turn(bent)
    assert end == 0 and 0.5 < degrees < 2
    mended = R.one_bend(bent, R.unit(bent[1] - bent[0]), R.unit(bent[3] - bent[2]))
    assert R.wrong_turn(mended) is None
    assert (mended[[0, 1, 3]] == bent[[0, 1, 3]]).all() and 724 < mended[2][1] <= 727 and mended[2][0] == 843
    # an S meant as one is left alone, a plain bend too
    assert R.wrong_turn(np.array([[0, 0], [100, 0], [100, 200], [200, 200]], float)) is None
    assert R.wrong_turn(np.array([[0, 0], [0, 55], [45, 100], [100, 100]], float)) is None


def test_gate_fails_a_curve_bent_back():
    g = oval()
    new, rep = R.redraw(g)
    assert rep["bent_back"] == []
    rep["bent_back"] = [[809.0, 649.0, 1.05]]
    assert "809,649 bends 1.05 degrees the other way" in R.gate(rep)[0][0]


def test_no_redrawn_letter_bends_back():
    """the letters redrawn so far (their record in the lib), all styles'"""
    for style in ("Italic",):
        font = ufoLib2.Font.open(SOURCES / f"MyiaDidot-{style}.ufo")
        found = {g.name: R.bent_back(g) for g in font if R.KEY in g.lib and g.contours}
        assert not {n: f for n, f in found.items() if f}


def test_a_second_install_keeps_the_first_source_mark():
    font = ufoLib2.Font()
    g = oval()
    g.lib[R.ITALIC_SOURCE_KEY] = "Old Standard"
    font.layers.defaultLayer.insertGlyph(g, "o")
    for date in ("2026-11-10", "2026-11-12"):
        new, rep = R.redraw(font["o"])
        R.install(font, "o", new, date, "proofs/sheet.pdf", rep)
    assert font["o"].lib[R.KEY]["source"] == "Old Standard" and font["o"].lib[R.KEY]["date"] == "2026-11-12"


def test_sweep_tells_the_redrawn_its_composites_and_the_rest():
    import redraw_sweep as S

    def font(shift=0, wide=0, redrawn=False):
        f = ufoLib2.Font()
        o = oval()
        if redrawn:
            o, rep = R.redraw(o)
            o.lib[R.KEY] = {"date": "2026-11-10"}
        f.layers.defaultLayer.insertGlyph(o, "o")
        acc = f.newGlyph("oacute")
        acc.width = 1000
        acc.components.append(ufoLib2.objects.Component("o"))
        other = oval("c")
        for p in (p for c in other.contours for p in c.points):
            p.x += shift
        other.width += wide
        f.layers.defaultLayer.insertGlyph(other, "c")
        same = oval("e")
        f.layers.defaultLayer.insertGlyph(same, "e")
        return f

    rows, kerning = S.sweep(font(), font(shift=9, redrawn=True), limit=4, advance=5)
    by = {r["glyph"]: r for r in rows}
    assert set(by) == {"o", "oacute", "c"} and not kerning
    assert by["o"]["kind"] == "redrawn" and 0 < by["o"]["distance"] < 2 and not by["o"]["flag"]
    assert by["oacute"]["kind"] == "composite" and by["oacute"]["distance"] == by["o"]["distance"]
    assert by["c"]["kind"] == "other" and 8.5 < by["c"]["distance"] <= 9 and by["c"]["flag"]
    rows, _ = S.sweep(font(), font(wide=6), limit=4, advance=5)
    assert [(r["glyph"], r["advance"], r["flag"]) for r in rows] == [("c", [1000, 1006], True)]
    rows, _ = S.sweep(font(), font(wide=3), limit=4, advance=5)
    assert [r["flag"] for r in rows] == [False]


def test_make_italic_reads_a_redrawn_letters_former_source():
    import make_italic as M
    from fontTools.pens.recordingPen import RecordingPen

    g = oval()
    g.lib[M.SOURCE_KEY] = "drawn"
    assert M.origin(g) == "drawn"  # drawn by hand: no weight of Old Standard's to take off
    g.lib[M.REDRAWN_KEY] = {"source": "Old Standard"}
    assert M.origin(g) == "Old Standard"
    g.lib[M.SOURCE_KEY] = "derived"
    assert M.origin(g) == "derived"
    rec = RecordingPen()
    oval(arcs=4).draw(rec)
    assert sum(op == "curveTo" for op, _ in M.halved(rec).value) == 8


def test_spec_keeps_a_crotch_line():
    g = stem_and_arch()
    _, closed = R.redraw(g)
    kept, rep = R.redraw(g, spec={"keep": [[242, 603]]})
    assert any("closed" in n for n in closed["notes"]) and not any("closed" in n for n in rep["notes"])
    assert {(242, 603), (240, 600)} <= {(x, y) for _, x, y, *_ in kinds(kept)}


def test_spec_points_go_to_their_own_contour():
    """a spec's point names a place on one contour of the glyph; the others
    do not look for it (q's extra was refused by its counter, 57 units off)"""
    g = oval()
    inner = oval(rx=200, ry=250)
    g.contours.append(inner.contours[0])
    _, rep = R.redraw(g, spec={"extra": [[500 - 283 + 86, 430 + 318]]})
    assert rep["extras"].count("spec") == 1


def test_spec_takes_a_straight_curve_as_a_line():
    """a stem's edge drawn as a curve within the tolerance of its chord
    becomes a line by the spec (the Italic's q); a real curve is refused"""
    g = stem_and_arch()
    lined, rep = R.redraw(g, spec={"line": [[240, 600]]})
    assert any("taken as a line" in n for n in rep["notes"])
    foot = next(p for c in lined.contours for p in c.points if (p.x, p.y) == (240, 0))
    assert foot.type == "line"
    with pytest.raises(ValueError):
        R.redraw(g, spec={"line": [[560, 600]]})


# ---- the gaps of the Greek batch (β η φ χ ψ μ, 2026-11-15)

def test_handles_stay_inside_the_triangle_of_their_directions():
    """handle_bounds' second length had the wrong sign, so the triangle
    never held, whichever way the curve turned: every curve bent back
    after rounding came from there"""
    for sign in (1.0, -1.0):
        lo, amax, bmax = R.handle_bounds(np.array([0.0, 0.0]), np.array([1.0, 0.0]),
                                         np.array([100.0, sign * 60.0]), np.array([0.0, sign]))
        assert (round(amax), round(bmax)) == (100, 60)
    # directions that meet behind an end: an S, no triangle
    lo, amax, bmax = R.handle_bounds(np.array([0.0, 0.0]), np.array([1.0, 0.0]),
                                     np.array([100.0, 60.0]), np.array([1.0, 0.0]))
    assert amax == bmax == 2 * math.hypot(100, 60)


def test_a_hook_of_one_long_and_one_short_handle_is_found():
    """the Italic chi's 554,142: handles of 392 and 94 units. Begun from
    equal handles the least squares stayed 6 units off, or the span was
    split by a node it did not need"""
    hook = np.array([[554, 142], [570, -250], [623, -384], [717, -384]], float)
    pts = R.bezier(hook, np.linspace(0, 1, 300))
    t0, t3 = R.unit(hook[1] - hook[0]), R.unit(hook[3] - hook[2])
    best = R.fit_best(pts, hook[0], t0, hook[3], t3)
    assert R.deviation(best, pts)[0] < 0.5
    assert abs(np.linalg.norm(best[1] - best[0]) - 392) < 15


def test_a_quarter_turn_is_not_fitted_square():
    """x.sc's inner bracket in the Italic's raw small-cap drafts: up the
    stem, a tight turn at the top, out along the serif. Fitted from the
    stem's extreme, the plain fit was a handle of 6 units and one of 99,
    1.6 units off and square at its start (longtail.md, family 3)"""
    a = np.array([[785, 865], [785, 885], [783, 895], [775, 909]], float)
    b = np.array([[775, 909], [762, 954], [727, 972], [684, 972]], float)
    pts = np.vstack([R.bezier(a, np.linspace(0, 1, 60)), R.bezier(b, np.linspace(0, 1, 120))[1:]])
    best = R.fit_best(pts, a[0], np.array([0.0, 1.0]), b[3], np.array([-1.0, 0.0]))
    h1, h2 = np.linalg.norm(best[1] - best[0]), np.linalg.norm(best[3] - best[2])
    assert min(h1, h2) >= R.SHARE * max(h1, h2) - 1e-6
    assert R.deviation(best, pts)[0] < 2.0


def test_a_near_straight_span_keeps_its_handles_apart():
    """the Italic's д.sc draft, its inner stem from 395,876 down to 401,760
    (both directions straight down): fitted with handles of 58 and 116,
    faired to 85 and 128 on a chord of 116, crossed, the curve stalling
    halfway; the Bold Italic's stroke made a 20x join of it (2026-12-02)"""
    p0, p3 = np.array([395.0, 876.0]), np.array([401.0, 760.0])
    down = np.array([0.0, -1.0])
    pts = np.column_stack([np.linspace(395, 401, 80), np.linspace(876, 760, 80)])
    along, chord = R.unit(p3 - p0), np.linalg.norm(p3 - p0)
    cut = R.uncrossed(np.array([85.0, 128.0]), p0, down, p3, down)
    assert abs(cut[0] / cut[1] - 85 / 128) < 1e-9
    assert abs((cut[0] + cut[1]) * np.dot(down, along) - chord) < 1e-6
    best = R.fit_best(pts, p0, down, p3, down)
    reach = np.dot(best[1] - best[0], along) + np.dot(best[3] - best[2], along)
    assert reach <= chord + 1e-6
    assert R.deviation(best, pts)[0] < 2.0


def test_one_bend_draws_back_as_far_as_it_takes():
    """psi's 778,576 to 668,198, straight but for a degree: the far handle
    had to come back 40 units, and one_bend gave up after 16"""
    bent = np.array([[778, 576], [754, 494], [686, 265], [668, 198]], float)
    assert R.wrong_turn(bent) is not None
    mended = R.one_bend(bent, R.unit(bent[1] - bent[0]), R.unit(bent[3] - bent[2]))
    assert R.wrong_turn(mended) is None
    was, now = np.linalg.norm(bent[3] - bent[2]), np.linalg.norm(mended[3] - mended[2])
    assert R.SHORTEST * was <= now < was and (mended[[0, 1, 3]] == bent[[0, 1, 3]]).all()


def test_gate_names_the_bent_curve_by_its_ends():
    g = oval()
    _, rep = R.redraw(g)
    rep["bent_back"] = [[192.0, -531.0, 0.03, [227.0, 109.0], [192.0, -531.0]]]
    assert "(the curve from 227,109 to 192,-531)" in R.gate(rep)[0][0]


def bulging_side():
    """a box whose right side is one curve standing 3 units out"""
    g = Glyph("box")
    pen = g.getPen()
    pen.moveTo((100, 0))
    pen.lineTo((500, 0))
    pen.curveTo((504, 200), (504, 400), (500, 600))
    pen.lineTo((100, 600))
    pen.closePath()
    g.width = 600
    return g


def test_an_extreme_under_the_bulge_keeps_its_node_by_the_spec():
    g = bulging_side()
    _, plain = R.redraw(g)
    assert plain["count"]["extreme"] == 0 and len(plain["dropped"]) == 1
    _, kept = R.redraw(g, spec={"bulge": [[503, 300]]})
    assert kept["count"]["extreme"] == 1


def test_an_extreme_the_fit_bulges_past_gets_its_node_back(monkeypatch):
    """mugreek's 731,-23: the target's extreme stood 4 units out and got no
    node, the fitted curve 5 and failed the gate's `extreme`"""
    import quality.checks as checks

    real = checks.construction

    def strict(glyph):
        noded = any(p.type and p.y == 300 for c in glyph.contours for p in c.points)
        return real(glyph) + ([] if noded else [("extreme", "500,0", "6 units past")])

    monkeypatch.setattr(checks, "construction", strict)
    new, rep = R.redraw(bulging_side())
    assert rep["count"]["extreme"] == 1 and R.gate(rep)[0] == []
    assert any("keeps its node" in n for n in rep["notes"])
