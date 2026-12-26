"""What the Bold Italic's stroke repairs (Strokes.blend) must keep.

embolden_by_strokes takes a blended candidate only if it keeps the outline
away from the blend, its contours, bounds, the strokes' widths and the
white between them (stroke_bold.guarded), and its bends (bends, each
matched to its own). Checked here on constructed outlines; then the
finished letters against what they were before the repair (dc373511),
their changes declared.
"""

import math
import sys

import light_italic
import numpy as np
import pytest
import ufoLib2
from conftest import DATA, ROOT, SOURCES
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ufoLib.glifLib import readGlyphFromString

sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "quality"))
from checks import construction, reversals
from fair_arcs import segments
from marks_below import MARKS
from respace import sides_off
from stroke_bold import bends, compared, dbez, ddbez, guarded, pieces
from test_stroke_steps import FIXED

BLENDED = ["y", "uni028E", "sevenoldstyle", "uni02B2", "uni040F", "uni043C", "uni01B4", "uni019C"]
# what the repair changed in the finished letters, reviewed and accepted
# (10ddbcdc): y's DotBelow 5 units right, and 10 left with the italics'
# smaller dot (2026-11-09: y_dot.py keeps the dot's left edge at its gap),
# 3 more left with the Bold Italic's round dot (bold_dots.py, 2026-11-09);
# Ɯ, U twinned, 36 narrower, a 1.9 degree joint under its middle serif
# their Italic letters redrawn onto clean nodes (2026-11-11): y and what is
# made of it (ʎ ƴ) a unit narrower, y's anchors a unit left (its dot below
# 6 more, y_dot on the new outline), u's too; ƴ, derived from the redrawn
# y, takes y's dot below beside the descender (436 -> 957); the capitals
# redrawn (2026-11-11): Ɯ 4 wider with U, which it twins (U 1603 -> 1607)
# и ц ш щ redrawn in the Italic with u's knee (2026-11-12; their knees
# named, data_bold_italic.ITALIC_BOLD_KNEES): ц ш a unit narrower, щ 3 wider, и's
# anchors a unit left; ц 2 right and its right side 3 nearer, щ 2 right;
# ц's tail past its extreme 13 units (11 before the redraw), щ's 12, and
# two wobbles of ц's, 7 degrees (on the sheet of 2026-11-12)
# 2026-12-13: the drawn Latin and Cyrillic lowercase 6 a side looser (scripts/bi_loosen.py): +12 on the
# Bold Italic side of each pair in WIDTHS, +6 on both side bearings (BEARINGS) and on the anchors,
# for the letters of LOOSENED_GLYPHS (the drawn ones here; ц щ ƴ and the others are not drawn)
LOOSENED = 6
LOOSENED_GLYPHS = {"u", "y", "uogonek", "uni043C", "uni0438", "uni0448", "uni045F"}
WIDTHS = {"uni019C": (2446, 2414), "y": (1070, 1115), "uni028E": (1070, 1069), "uni01B4": (1442, 1542),
          "uni0446": (1188, 1187), "uni0448": (1670, 1687), "uni0449": (1666, 1669),
          # џ: 6 wider once its Italic letter was redrawn (2026-11-16); naming
          # its knee (ITALIC_BOLD_KNEES, as ц's) was tried and changed nothing
          "uni045F": (1188, 1206),
          # ų widened with u (step D, 2026-11-19: 34 in the Italic, 40 stroked)
          "uogonek": (1192, 1244),
          # phase 6's step B (2026-11-18): the drawn u 3 right and 5 wider, where
          # the run spaces it on the Italic's wider u (so ú ʉ Q_u built on it
          # agree); sevenoldstyle a unit narrower then (n's stem 1.5 thinner, not
          # traced), its width again once stroked from the Italic 7 wound
          # clockwise (2026-11-24, winding.orient)
          "u": (1188, 1235),
          # step C (2026-11-19): the drawn u a unit narrower where the run spaces
          # it on the Italic (its x, k, т moved the same way); м a unit narrower;
          # и 5 wider and ш 6 wider than before, as the Italic's и ш (made whole
          # by the generator, not drawn)
          "uni043C": (1393, 1404), "uni0438": (1188, 1205),
          # the Bold Italic's lowercase redrawn onto clean nodes (2026-12-10):
          # n and o, the style's measures, moved a few tenths, 7 a unit narrower
          "sevenoldstyle": (900, 899)}
# side bearings moved (left, right): Ɯ's right 4 wider, as U's in the Bold
# Italic's optical fit after the capitals' redraw (U -224 -> -219)
BEARINGS = {"u": (3, 2), "uni019C": (0, 4), "uni0446": (2, -3), "uni0449": (2, 0), "uni045F": (2, 4),
            "sevenoldstyle": (-1, 0), "uni0448": (2, 3), "uni0438": (2, 3), "uogonek": (2, 2),
            # Phase 8 step 4 spacing pass (2026-12-12): y (+22L, +12R), ƴ (+22L, +80R);
            # T12 (2026-12-12): ƴ hook_y_taper_bi right sidebearing +63R (w=1542)
            "y": (21, 12), "uni01B4": (22, 63)}
# phase 6 step C (2026-11-19): the Italic's overshoots set to the Regular's
# (lowercase -23 -> -15, capitals -35 -> -27), the Bold Italic's letters made
# from it follow: how much higher the bottom stands now
OVERSHOOT = {"u": 8, "uni043C": 8, "uni019C": 8, "uni0448": 8, "uni0438": 8}
_ANCHOR_NAMES = ("Top", "Bottom", "DotBelow", "Grave", "Acute", "Horn", "Dotaccent", "Ogonek", "Hook")
ANCHORS = {"y": {**{a: (21, 0) for a in _ANCHOR_NAMES}, "DotBelow": (8, 0)},
           # -1 (2026-11-11), +3 (step B); 2026-12-10 its counter opened 31
           # (warp_across.py u 31 400 572): the anchors over the ramp 5 further
           # right than before, those at the bottom (under the whole letter) and
           # the horn's with the stem
           "u": {**{a: (7, 0) for a in _ANCHOR_NAMES}, "Bottom": (31, 0), "DotBelow": (31, 0), "Horn": (33, 0)},
           # ų widened with u (step D, 2026-11-19): its anchors 7 or 8 right
           "uogonek": {"Top": (8, 0), "Dotaccent": (7, 0), "Grave": (7, 0), "Acute": (7, 0)},
           "uni01B4": {**{a: (22, 0) for a in _ANCHOR_NAMES}, "DotBelow": (543, 0)}, "uni0438": {**{a: (2, 0) for a in _ANCHOR_NAMES}, "DotBelow": (4, 0)}}
# (ų: its wobble here is gone since step D, 2026-11-19.) Was: its stem's foot, a crotch drawn as a short line, now meets as one
# point (stroke_bold Strokes.crossing, 2026-11-03): the knee repair above it
# draws the stem's inside a little bowed, a wobble the size of a unit, not
# seen in text (proofed with γ & ξ q.sc)
# (ц щ џ: their tails merged into one cubic again since rejoined's guard
# measures densely, 2026-11-26, as before REJOIN_ERR, 2026-11-25: the
# tails' bends the coarse guard kept are gone, ц's extreme and wobble at
# the stem's foot back)
FINDINGS = {"uni019C": [("kink", 1212, 1355)],
            "uni0446": [("extreme", 995, 63), ("wobble", 346, 704)],  # (843,-44 gone with the input cuts joined, 2026-12-03)
            "uni0449": [("extreme", 1478, 63)],
            # џ: the counter's bottom past its ends as ц's and щ's, since its redraw (2026-11-16)
            "uni045F": [("extreme", 660, 66)],
            # stroked from the Italic 7 wound clockwise (2026-11-24, winding.orient):
            # the diagonal's outside bent 5-7 degrees, not seen at 1:1; accepted with
            # proofs/2026-11/bi-restroked-2026-11-24.pdf (the wobble check reads a
            # contour in its direction: HEAD's 7 read backwards had two of its own;
            # a unit left with 7 a unit narrower, 2026-12-10, WIDTHS)
            "sevenoldstyle": [("wobble", 919, 529), ("wobble", 894, 501)]}


def p(x, y):
    return np.array([x, y], float)


def stem(right=((100, 250), (100, 283), (100, 317), (100, 350)), left=0):
    """a stem 100 wide, 600 high, its right edge a curve from y 250 to 350"""
    a, b, c, d = (p(*q) for q in right)
    return [[np.array([p(left, 0), p(100, 0)]), np.array([p(100, 0), a]), np.array([a, b, c, d]),
             np.array([d, p(100, 600)]), np.array([p(100, 600), p(left, 600)]), np.array([p(left, 600), p(left, 0)])]]


REGION, R = [(100, 300)], 60


def test_guarded_keeps_an_unchanged_candidate():
    assert guarded(stem(), stem(), REGION, R) == []


def test_guarded_refuses_a_pinch():
    pinched = stem(((100, 250), (80, 283), (80, 317), (100, 350)))
    assert any(f.startswith("pinched") for f in guarded(stem(), pinched, REGION, R))


def test_guarded_refuses_a_move_away_from_the_blend():
    found = guarded(stem(), stem(left=-3), REGION, R)
    assert any(f.startswith("moved 3.0") for f in found), found


def test_guarded_refuses_a_crossing_and_another_contour():
    crossed = [[np.array([p(0, 0), p(100, 600)]), np.array([p(100, 600), p(100, 0)]),
                np.array([p(100, 0), p(0, 600)]), np.array([p(0, 600), p(0, 0)])]]
    assert "a contour crosses itself or another" in guarded(stem(), crossed, REGION, R)
    dot = [np.array([p(300, 0), p(350, 0)]), np.array([p(350, 0), p(350, 50)]),
           np.array([p(350, 50), p(300, 50)]), np.array([p(300, 50), p(300, 0)])]
    assert "contours, their turn or nesting changed" in guarded(stem(), stem() + [dot], REGION, R)


def test_guarded_refuses_what_it_cannot_measure():
    """no section across the strokes where the blend is: unresolved, the
    original kept"""
    assert guarded(stem(), stem(), [(2000, 2000)], R) == ["unresolved: no sections"]


def blob(lobes, start=0, n=16):
    """a closed contour of smooth cubics around r = 300 + 120 cos(lobes θ)
    (Catmull-Rom through n points), its first node the start-th"""
    q = [np.array([(300 + 120 * math.cos(lobes * t)) * math.cos(t), (300 + 120 * math.cos(lobes * t)) * math.sin(t)])
         for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    q = q[start:] + q[:start]
    return [[np.array([q[k], q[k] + (q[(k + 1) % n] - q[k - 1]) / 6,
                       q[(k + 1) % n] - (q[(k + 2) % n] - q[k]) / 6, q[(k + 1) % n]]) for k in range(n)]]


def cut(contour, t=0.4):
    out = []
    for sg in contour:
        a, b, c, d = sg
        ab, bc, cd = a + (b - a) * t, b + (c - b) * t, c + (d - c) * t
        abc, bcd = ab + (bc - ab) * t, bc + (cd - bc) * t
        m = abc + (bcd - abc) * t
        out += [np.array([a, ab, abc, m]), np.array([m, bcd, cd, d])]
    return out


def sampled(contour):
    """the times the curvature of a contour of smooth curves changes sign,
    sampled densely all around (an oracle independent of bends)"""
    ks = []
    for sg in contour:
        t = np.linspace(0, 1, 2001)
        d, dd = dbez(sg, t), ddbez(sg, t)
        ks += list((d[:, 0] * dd[:, 1] - d[:, 1] * dd[:, 0]) / np.linalg.norm(d, axis=1) ** 3)
    signs = [np.sign(k) for k in ks if abs(k) > 1e-4]
    return sum(a != b for a, b in zip(signs, signs[1:] + signs[:1]))


def test_bends_found_exactly_and_around_the_start():
    """one S cubic bends once (at t 0.5); a round never; a peanut (its
    curves through 16 or 32 points, wavy at its waists) as often as its
    curvature changes sign, however its curves are cut and wherever its
    contour starts"""
    s = [np.array([p(0, 0), p(100, 100), p(200, -100), p(300, 0)]), np.array([p(300, 0), p(0, 0)])]
    assert [f[1:3] for f in bends([s])] == [(150, 0)]
    assert bends(blob(0)) == []
    for n in (16, 32):
        expected = sampled(blob(2, 0, n)[0])
        assert expected >= 4
        for start in range(0, n, 5):
            assert len(bends(blob(2, start, n))) == expected
            assert len(bends([cut(blob(2, start, n)[0])])) == expected


def test_bends_matched_by_place():
    """an inflection sliding along a nearly straight stretch is the same
    one (BEND_NEAR); one elsewhere is new"""
    old = [("bend", 798, -270, 0.0)]
    assert compared(old, [("bend", 797, -296, 0.0)], 40)[1] == []
    assert compared(old, [("bend", 797, -296, 0.0), ("bend", 500, 100, 0.0)], 40)[1] == [("bend", 500, 100, 0.0)]


def verdict(name):
    """the blend's verdict on the Italic's name stroked (MYIA_BLEND_LOG's
    line, [] where the blend does not start)"""
    import make_bold as mb
    from stroke_bold import embolden_by_strokes

    italic = light_italic.opened(SOURCES / "MyiaDidot-Italic.ufo", "MyiaDidot-BoldItalic.ufo")
    slant = math.tan(math.radians(-italic.info.italicAngle))
    wide = RecordingPen()
    mb.contours_only(italic[name]).replay(TransformPen(TransformPen(wide, (mb.KX, 0, 0, 1, 0, 0)), (1, 0, -slant, 1, 0, 0)))
    log = []
    embolden_by_strokes(wide, mb.ITALIC_AX, mb.AY, mb.ITALIC_THIN, mb.ITALIC_THICK, mb.ITALIC_HAIR, slant, log=log)
    return log


@pytest.mark.parametrize("name", ["n", "h", "o"])
def test_controls_not_blended(name):
    """the repair leaves the letters without a curve split short before
    its line, nor a knee, as they were: the blend does not even start on
    them"""
    assert verdict(name) == []


def test_redrawn_v_w_judged_by_the_gate():
    """v and w, controls until their Italic letters were redrawn onto clean
    nodes (2026-11-11): the blend starts on both now. v's takes two steps
    away (121,650 and 313,204) and adds nothing, w's removes none and w is
    as drawn; both approved so on the Bold Italic's sheet of 2026-11-11.
    Phase 6 step C (2026-11-19) set their overshoots and ascent to the
    Regular's and moved v's nodes there (121,650 and 313,204 among them): the
    two steps are gone from the Italic's v, the blend does not start on v nor
    w (nothing left to take away)"""
    assert verdict("v") == verdict("w") == []


def test_refused_where_it_adds_a_fault():
    """љ's knee blended brings in a step and wobbles and takes nothing
    away: refused, љ as drawn (until its Italic letter was redrawn,
    2026-11-16, the blend took one step away and was refused for a wobble,
    an extreme and a smooth node elsewhere)"""
    [line] = verdict("uni0459")
    assert line.startswith("as drawn") and "steps new or worse [('step'" in line, line
    assert "'wobble'" in line, line


@pytest.fixture(scope="module")
def bold_italic():
    font = ufoLib2.Font.open(SOURCES / "MyiaDidot-BoldItalic.ufo")
    sides_off(font)  # the letters before are without the capitals' sides (2026-12-23)
    return font


def before(name, fixture="steps-before"):
    glyph = ufoLib2.objects.Glyph(name)
    readGlyphFromString((DATA / f"{fixture}-BoldItalic-{name}.glif").read_text(),
                        glyphObject=glyph, pointPen=glyph.getPointPen())
    return glyph


def as_spaced(glyph):
    """A fixture, recorded at ITALIC_LOOSER 10, as the letters are spaced now
    (make_bold.ITALIC_LOOSER): outline and anchors left, its advance narrower."""
    from make_bold import ITALIC_LOOSER

    d = 10 - ITALIC_LOOSER
    for c in glyph.contours:
        for p in c.points:
            p.x -= d
    for a in glyph.anchors:
        a.x -= d
    glyph.width -= 2 * d
    return glyph


def found(glyph):
    return ([(k, *(map(int, w.split(",")) if w else (0, 0)), float(d.split()[0])) for k, w, d in construction(glyph)]
            + [("wobble", x, y, d) for x, y, d in reversals(glyph)])


# ʋ redrawn since (a short hook and a ball, its top open: one contour, not
# two; 2026-10-29), ʲ made small from the Bold Italic's j
# (data_bold_italic.ITALIC_BOLD_REBUILD_OPS, 2026-11-02: 11 narrower),
# ʎ the Regular's turned y sloped, not the italic y turned (T12, the
# designer 2026-11-29: KEPT_SLOPED, 15 wider), sevenoldstyle (phase 8
# batch 3, 2026-12-11) and uni0446/uni0449 (ц/щ, phase 8 batch 4,
# 2026-12-11) redrawn onto clean nodes and marked drawn, and uni01B4 (ƴ,
# T12 2026-12-12: replaced by hook_y_taper_bi in ITALIC_BOLD_RECIPES,
# curl raised above x-height 956 -> 1014): not held to what they were
REDRAWN = {"uni028B", "uni02B2", "uni028E", "sevenoldstyle", "uni0446", "uni0449", "uni01B4"}


@pytest.mark.parametrize("name", [n for n in BLENDED + list(FIXED) if n not in REDRAWN])
def test_finished_letter_keeps_what_it_was(bold_italic, name):
    """the repaired letter as finished (slanted, rounded, spaced): its
    advance, anchors, side bearings (within a unit), contours and quality
    findings as before the repair (the knees and dents too, before theirs:
    test_stroke_steps.FIXED), but for the changes declared"""
    old = before(name, *FIXED.get(name, ())[:1])
    if name != "uni02B2":  # a modifier letter, not respaced
        old = as_spaced(old)
    new = bold_italic[name]
    assert (old.width, new.width) == WIDTHS.get(name, (old.width, old.width))
    moved = ANCHORS.get(name, {})
    loose = LOOSENED if name in LOOSENED_GLYPHS else 0
    was = {a.name: (a.x + moved.get(a.name, (0, 0))[0] + loose, a.y + moved.get(a.name, (0, 0))[1]) for a in old.anchors}
    # the marks below hang under a tail since 2026-12-22 (test_marks_below)
    assert ({k: v for k, v in was.items() if k not in MARKS}
            == {a.name: (a.x, a.y) for a in new.anchors if a.name not in MARKS})
    bo, bn = old.getBounds(), new.getBounds()
    left, right = BEARINGS.get(name, (0, 0))
    if name in LOOSENED_GLYPHS:
        left, right = left + LOOSENED, right + LOOSENED
    assert abs(bn.xMin - bo.xMin - left) <= 1 and abs((new.width - bn.xMax) - (old.width - bo.xMax) - right) <= 1
    assert (bo.yMin + OVERSHOOT.get(name, 0), bo.yMax) == pytest.approx((bn.yMin, bn.yMax), abs=1)
    rec = RecordingPen()
    new.draw(rec)
    assert len(new.contours) == len(old.contours) == len(pieces(segments(rec.value)))
    added = [f[:3] for f in compared(found(old), found(new))[1]]
    assert sorted(added) == sorted(FINDINGS.get(name, [])), added
