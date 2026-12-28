"""The families of recipes that read their bases (scripts/recipe_bands.py),
each against its rule (TODO.md, "Recipes that read their bases").

Tail: the stem runs straight on from above the cut into the curl. Its
edges, in the upright frame, stay within TOL of where they stand at the
line's top, down to -40 (above every curl's start). When a band copied
numbers that had gone stale, the build pulled the stem onto the stale
line: the Bold Italic's Ʈ Ɽ ʈ.sc leaned 8-10 units, ɽ.sc's left edge 40-60
(2026-11-27); measured, all are within 2. The Italic's (2026-11-29): its
small caps' tails stood 4-8 units wider than t.sc's and r.sc's stems; read,
within 1.

The Cyrillic descenders (family 2, Tail turning left, 2026-11-29) lean on as
their legs do: their edges are followed along the line's lean (җ's, "leg",
read off ж's leg as the band reads it). Their stroke below the cut is as
wide as the leg at the cut: copied, the Italic's Қ Җ stood 7-9 units
narrower, җ's 4 and 3 units off its leg, and pinched 6-8 at its cut.

Graft (family 3, 2026-11-30): the stem set on below the cut stands on the
base's stem there, its centre and width each within TOL, read GRAFT_BELOW
under the cut (below the faired join; ȷ's own taper is under 4 units
there). Copied, the Italic's ɧ stood 34 left of ɦ's leg, ɰ's descender 11
units wider than ɯ's stem in the Italic and 24 in the Bold Italic.
ɺ's (2026-11-30) is set on above the cut, l's stem trimmed to ɹ's: read
GRAFT_BELOW over it. Copied, its ascender widened from 153 at 800 to 167
(the Italic), 40 out on the left in the Bold Italic, which emboldens the
Italic's ɺ (EMBOLDENED_GRAFTS) and is held to the same rule. The
Bulgarian ю and ж (2026-11-30) likewise, l's ascender on the first and the
middle stem: copied, it widened from 139-141 at the cut to 165 (the
Italic), 227 to 267 (the Bold Italic's ж, its own recipe; its ю is
emboldened from the Italic's).

Run (family 4, 2026-11-30): the stem run on past the cut with a box or a
polygon stands on the glyph's own stem, read in the same glyph where it is
still the base's (so the spacing does not count), each edge within TOL
(Ꞵ's Italic left edge tapering in as its recipe draws it). Copied, the
Italic's Ꞵ stood 7-8 units off B's stem below the cut, Ʝ's stem leaned 5 over
its loop (17 left of J's, faired), and the Bold Italic's ƃ, rebuilt from
the Italic's recipe, narrowed 6 to its bar (the copied cut 16 into its
stem).
"""

import math
from pathlib import Path

import derive
import pytest
import ufoLib2
from italic_geometry import shear
from recipe_bands import LEG_RISE, Graft, Run, Tail
from respace import SIDES_KEY

ROOT = Path(__file__).resolve().parent.parent
TOL = 3
STEP = 20
DESC_BELOW = 30  # where a descender's stroke is measured, below its cut
GRAFT_BELOW = 250  # where a graft's stem is measured, below its cut
MERGED = 0.15  # a row this much wider than at the top: the stem met a bowl or serif there
# stems with one edge free, the other meeting a bowl through its crotch
ONE_EDGE = {"ɖ": "right"}  # (d's bowl runs into the stem's left edge from 300 down to 0)
# stems that are not straight in their base either, with why
# the Italic's, with why (both its tests)
ONE_CURVE = ("the stem goes over into the tail in one curve below the leg, drawn by hand in both italics (the "
        "designer, 2026-12-27, proofs/2026-12/answers-drawn-trial-2026-12-27.pdf)")
ITALIC_NOT_STRAIGHT = {**dict.fromkeys("ҖҚ", ONE_CURVE),
                       "ҷ": "drawn: ч whole, a curl hung under its foot (2026-12-28, leftovers-trial-2026-12-28.pdf)"}
NOT_STRAIGHT = {"ɳ": "n's leg tapers in the italics, and the faired tail goes on with it (1006 -> 981 at the right "
                     "edge from 300 to -30, the same before and after the band read it, 2026-11-27)", **ITALIC_NOT_STRAIGHT}


def tails(style="BoldItalic"):
    if style == "Italic":  # (made in make_italic.derive_stage, 2026-11-29)
        from data_italic import ITALIC_RECIPES as recipes
    else:
        from data_bold_italic import ITALIC_BOLD_RECIPES as recipes

    return {ch: band for ch, (_, _, band) in recipes.items() if isinstance(band, Tail)}


# the Bold Italic's letters emboldened from the Italic's graft, with no
# recipe of their own: held to the Italic's band, against their own stem at
# the cut (the Bold Italic's ɺ stands 10 left of its ɹ, as before the band)
EMBOLDENED_GRAFTS = {"ɺ", "ю.loclBGR"}
# spaced apart from their base, read on their own stem at the cut too: the
# Bold Italic's ж.loclBGR stands 5 right of ж (its side bearings, 1650 wide
# against 1645)
OWN_STEM = {("BoldItalic", "ж.loclBGR")}


def grafts(style="BoldItalic"):
    from data_italic import ITALIC_RECIPES

    if style == "Italic":
        recipes = ITALIC_RECIPES
    else:
        from data_bold_italic import ITALIC_BOLD_RECIPES as recipes

        recipes = {**{ch: ITALIC_RECIPES[ch] for ch in EMBOLDENED_GRAFTS}, **recipes}
    return {ch: band for ch, (_, _, band) in recipes.items() if isinstance(band, Graft)}


@pytest.fixture(scope="module")
def bold_italic():
    return ufoLib2.Font.open(ROOT / "sources/MyiaDidot-BoldItalic.ufo")


@pytest.fixture(scope="module")
def italic():
    return ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Italic.ufo")


def lean(font, ch, band, bottom=-40):
    """(y, left, right): the row where the stem's edges stray furthest from
    where they stand at the line's top, in units"""
    cmap = {u: g.name for g in font for u in g.unicodes}
    name = derive.resolve(cmap, ch)
    up = ufoLib2.Font()
    up[name] = font[name].copy()
    shear(up[name], -math.tan(math.radians(-font.info.italicAngle)))
    lean = band.lean
    if lean == "leg":  # (read as the band reads it: the base's leg, its slope carried on)
        base = ufoLib2.Font()
        base[band.base] = font[band.base].copy()
        shear(base[band.base], -math.tan(math.radians(-font.info.italicAngle)))
        lo = derive.stems_at(base, band.base, band.stem_y)[band.pick]
        hi = min(derive.stems_at(base, band.base, band.stem_y + LEG_RISE), key=lambda r: abs(r[0] + r[1] - lo[0] - lo[1]))
        lean = (lo[0] + lo[1] - hi[0] - hi[1]) / 2 / LEG_RISE * (band.top - band.start)
    worst, prev = (0, 0, 0), None
    # a descender followed from where the band reads its leg (җ's line runs on
    # up into ж's bar, 430, where the run is the whole bar)
    first = min(band.top, band.stem_y) if band.turn == "cw" else band.top
    for y in range(int(first), bottom - 1, -STEP):
        # (a leaning descender's line, followed along its lean)
        drift = lean * (first - y) / (band.top - band.start) if lean else 0
        runs = derive.stems_at(up, name, y)
        if prev is None:  # the line's top: the run nearest the one the band picks where it reads
            # (ҷ: at 260 ч's arm is a run of its own, at the line's top 250 not)
            at = derive.stems_at(up, name, band.stem_y)[band.pick] if band.turn == "cw" else runs[band.pick]
            prev = min(runs, key=lambda r: abs(r[0] + r[1] - at[0] - at[1]))
            x0, x1 = prev
        # followed down: the run that overlaps the one above
        prev = min(runs, key=lambda r: abs(r[0] + r[1] - prev[0] - prev[1]))
        if prev[1] - prev[0] > (1 + MERGED) * (x1 - x0):
            continue
        row = (y, 0 if ONE_EDGE.get(ch) == "right" else prev[0] - x0 - drift, prev[1] - x1 - drift)
        worst = max(worst, row, key=lambda r: max(abs(r[1]), abs(r[2])))
    return worst


@pytest.mark.parametrize("ch", sorted(set(tails()) - set(NOT_STRAIGHT)))
def test_tail_stem_runs_straight(bold_italic, ch):
    y, left, right = lean(bold_italic, ch, tails()[ch])
    assert max(abs(left), abs(right)) <= TOL, (
        f"{ch}: at y {y} the stem's edges {left:+.0f} / {right:+.0f} off where they stand at the line's top")


@pytest.mark.parametrize("ch", sorted(set(tails("Italic")) - set(ITALIC_NOT_STRAIGHT)))
def test_italic_tail_stem_runs_straight(italic, ch):
    y, left, right = lean(italic, ch, tails("Italic")[ch])
    assert max(abs(left), abs(right)) <= TOL, (
        f"{ch}: at y {y} the stem's edges {left:+.0f} / {right:+.0f} off where they stand at the line's top")


@pytest.mark.parametrize("ch", sorted(set(tails("Italic")) - set(ITALIC_NOT_STRAIGHT)))
def test_italic_tail_as_its_base(italic, ch):
    """the tail's stem as wide as its base's where the base runs straight
    (the copied widths had gone stale: ʈ.sc 16 over t.sc's, 2026-11-29)"""
    band = tails("Italic")[ch]
    cmap = {u: g.name for g in italic for u in g.unicodes}
    name = derive.resolve(cmap, ch)
    slant = math.tan(math.radians(-italic.info.italicAngle))
    up = ufoLib2.Font()
    for n in (name, band.base):
        up[n] = italic[n].copy()
        shear(up[n], -slant)
    y = max(band.top, band.stem_y) if ch != "ɽ" else band.top
    at = y
    if band.turn == "cw":  # a descender: its stroke just below the cut, the leg at the cut
        y, at = band.stem_y - DESC_BELOW, band.stem_y
    base = derive.stems_at(up, band.base, at)[band.pick]
    mine = min(derive.stems_at(up, name, y), key=lambda r: abs(r[0] - base[0]))
    assert abs((mine[1] - mine[0]) - (base[1] - base[0])) <= TOL, (
        f"{ch}: at y {y} the stem {mine[1] - mine[0]:.0f} wide, {band.base}'s {base[1] - base[0]:.0f}")


@pytest.mark.parametrize("style,ch", [(s, ch) for s in ("Italic", "BoldItalic") for ch in sorted(grafts(s))])
def test_graft_on_its_stem(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    band = grafts(style)[ch]
    name = derive.resolve({u: g.name for g in font for u in g.unicodes}, ch)
    slant = math.tan(math.radians(-font.info.italicAngle))
    up = ufoLib2.Font()
    for n in (name, band.base):
        up[n] = font[n].copy()
        # without the sides each letter was given since (respace.sides_on): one stem, two places
        side = font.lib.get(SIDES_KEY, {}).get(n, (0, 0))[0]
        for p in (p for c in up[n].contours for p in c.points):
            p.x -= side
        shear(up[n], -slant)
    own = (style == "BoldItalic" and ch in EMBOLDENED_GRAFTS) or (style, ch) in OWN_STEM
    x0, x1 = derive.stems_at(up, band.base, band.y)[band.pick]
    if own:  # its own stem, the run nearest the base's (ю's entry curl is cut away)
        x0, x1 = min(derive.stems_at(up, name, band.y), key=lambda r: abs(r[0] + r[1] - x0 - x1))
    y = band.y + GRAFT_BELOW if band.above else band.y - GRAFT_BELOW
    a, b = min(derive.stems_at(up, name, y), key=lambda r: abs(r[0] + r[1] - x0 - x1))
    off, wider = (a + b - x0 - x1) / 2, (b - a) - (x1 - x0)
    assert max(abs(off), abs(wider)) <= TOL, (
        f"{ch}: at y {y} the stem {b - a:.0f} wide, centred {off:+.0f} off {name if own else band.base}'s at {band.y} "
        f"({x1 - x0:.0f})")


# (style, glyph): the height where the stem is the base's, the height in
# the run-on, the left edge's expected move in (its recipe's taper there)
RUNS = {("Italic", "Ꞵ"): (400, -100, 21 * 210 / 590), ("Italic", "Ʝ"): (800, 380, 0),
        ("Italic", "ƃ"): (1100, 1430, 0), ("Italic", "ƌ"): (1300, 1380, 0), ("Italic", "ʄ"): (300, 900, 0),
        ("Italic", "ʝ"): (300, -74, 0), ("BoldItalic", "ʝ"): (300, -74, 0),  # (Ʝ's loop 454 lower; 2026-12-09)
        ("BoldItalic", "Ꞵ"): (400, -100, 0), ("BoldItalic", "Ʝ"): (800, 380, 0),  # (Ʝ emboldened whole)
        ("BoldItalic", "ƃ"): (1200, 1430, 0)}  # (ƃ from the Italic's recipe; its ʄ is drawn)


def test_runs_listed():
    """every Run recipe has its heights here"""
    from data_bold_italic import ITALIC_BOLD_RECIPES
    from data_italic import ITALIC_RECIPES

    found = {("Italic", ch) for ch, (_, _, b) in ITALIC_RECIPES.items() if isinstance(b, Run)}
    found |= {("BoldItalic", ch) for ch, (_, _, b) in ITALIC_BOLD_RECIPES.items() if isinstance(b, Run)}
    assert found <= set(RUNS), sorted(found - set(RUNS))


@pytest.mark.parametrize("style,ch", sorted(RUNS))
def test_run_on_its_stem(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    name = derive.resolve({u: g.name for g in font for u in g.unicodes}, ch)
    up = ufoLib2.Font()
    up[name] = font[name].copy()
    shear(up[name], -math.tan(math.radians(-font.info.italicAngle)))
    stem_y, run_y, taper = RUNS[style, ch]
    x0, x1 = next(r for r in derive.stems_at(up, name, stem_y) if r[1] - r[0] > 100)  # (the leftmost stroke)
    a, b = min(derive.stems_at(up, name, run_y), key=lambda r: abs(r[0] + r[1] - x0 - x1))
    assert abs(a - x0 - taper) <= TOL and abs(b - x1) <= TOL, (
        f"{ch}: at y {run_y} {a:.0f}-{b:.0f}, its stem at {stem_y} {x0:.0f}-{x1:.0f}"
        + (f" (the left edge {taper:.1f} in by its taper)" if taper else ""))


# Stroke (family 5, 2026-11-30): the hook's stroke runs on from its base's
# stroke, read in the glyph itself (upright) where it is still the base's
# and again in the run-on, each edge within TOL. "stem": a stem at y0, again
# at y1 below the cut (Ɲ ɲ.sc); "arm": a leaning arm read at y0 and y0 + 50
# (below where the run-on begins, 900),
# carried on along its slant to y1 (Ⱳ); "bar": the bar read upward at x0
# and x1, each counted from the stem's left edge at mid height (Ƭ ƭ.sc).
# Copied: the Italic's Ɲ stood 10-16 left of N's stem below the cut, Ⱳ's
# stroke 16 left of W's arm and 20 wider, Ƭ's run-on 5 below the bar's
# underside (a step); FontForge's ƭ.sc and enlarge's ɲ.sc are replaced.
# Ƈ Ɠ (and ƈ in the Italic) read their bases with identical outlines.
HOOKS = {("Italic", "Ɲ"): ("stem", 400, 150), ("BoldItalic", "Ɲ"): ("stem", 400, 150),
         ("Italic", "ɲ.sc"): ("stem", 290, 110), ("BoldItalic", "ɲ.sc"): ("stem", 290, 110),
         ("Italic", "Ⱳ"): ("arm", 800, 1100), ("BoldItalic", "Ⱳ"): ("arm", 800, 1100),
         ("Italic", "Ƭ"): ("bar", -115, -275), ("BoldItalic", "Ƭ"): ("bar", -64, -214),
         ("Italic", "ƭ.sc"): ("bar", -74, -204), ("BoldItalic", "ƭ.sc"): ("bar", 314, -156)}


def hook_rows(font, style, ch):
    """the two rows of HOOKS' rule for ch in font (style's): (expected,
    found), each an edge pair"""
    name = derive.resolve({u: g.name for g in font for u in g.unicodes}, ch)
    up = ufoLib2.Font()
    up[name] = font[name].copy()
    shear(up[name], -math.tan(math.radians(-font.info.italicAngle)))
    kind, a, b = HOOKS[style, ch]
    if kind == "stem":
        want = derive.stems_at(up, name, a)[0]
        return want, min(derive.stems_at(up, name, b), key=lambda r: abs(r[0] + r[1] - sum(want)))
    if kind == "arm":
        r0, r1 = (derive.stems_at(up, name, y)[-1] for y in (a, a + 50))
        k = (b - a) / 50
        want = (r0[0] + (r1[0] - r0[0]) * k, r0[1] + (r1[1] - r0[1]) * k)
        return want, min(derive.stems_at(up, name, b), key=lambda r: abs(r[0] + r[1] - sum(want)))
    bounds = derive.ink_bounds(up, name)
    left = derive.stems_at(up, name, (bounds[1] + bounds[3]) / 2)[0][0]
    return derive.vertical_runs(up, name, left + a)[-1], derive.vertical_runs(up, name, left + b)[-1]


@pytest.mark.parametrize("style,ch", sorted(HOOKS))
def test_hook_on_its_stroke(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    (x0, x1), (a, b) = hook_rows(font, style, ch)
    assert abs(a - x0) <= TOL and abs(b - x1) <= TOL, (
        f"{ch}: the run-on {a:.0f}-{b:.0f}, its base's stroke {x0:.0f}-{x1:.0f} ({HOOKS[style, ch][0]})")


# Stroke on a capital's stem (family 6, 2026-12-01): the stem under the top
# hook runs as its base's does, each edge's change from y0 up to y1 (under
# where the curl leaves it, 1300) the same as in the base within TOL; the
# leftmost stroke at y0, the run nearest it at y1, read upright. Copied, the Italic's Ɓ Ɗ Ƥ
# set their ring 23 left of B's stem and 14 narrower (B's before phase 6's
# step C), the stem leaning out 5 into it; Ɦ's 164 on H's 180, the stem
# narrowing 4 a side into it. The Bold Italic's read only their cuts (pure).
TOP_HOOKS = {("Italic", ch): (base, 400, 1280) for ch, base in (("Ɓ", "B"), ("Ɗ", "D"), ("Ƥ", "P"), ("Ɦ", "H"))}
TOP_HOOKS |= {("BoldItalic", ch): (base, 400, 1280) for ch, base in (("Ɓ", "B"), ("Ɗ", "D"), ("Ƥ", "P"), ("Ɦ", "H"))}
TOP_HOOKS[("BoldItalic", "ɦ.sc")] = ("h.sc", 290, 880)


@pytest.mark.parametrize("style,ch", sorted(TOP_HOOKS))
def test_top_hook_on_its_stem(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    base, y0, y1 = TOP_HOOKS[style, ch]
    cmap = {u: g.name for g in font for u in g.unicodes}
    rows = []
    for c in (ch, base):
        name = derive.resolve(cmap, c)
        up = ufoLib2.Font()
        up[name] = font[name].copy()
        shear(up[name], -math.tan(math.radians(-font.info.italicAngle)))
        a0, b0 = next(r for r in derive.stems_at(up, name, y0) if r[1] - r[0] > 100)
        a1, b1 = min(derive.stems_at(up, name, y1), key=lambda r: abs(r[0] + r[1] - a0 - b0))  # (not the hook's end)
        rows.append((a1 - a0, b1 - b0))
    (ga, gb), (ba, bb) = rows
    assert abs(ga - ba) <= TOL and abs(gb - bb) <= TOL, (
        f"{ch}: its stem's edges move {ga:.1f}, {gb:.1f} from {y0} to {y1}, {base}'s {ba:.1f}, {bb:.1f}")


# Stroke on a bottom stroke (family 7, 2026-12-01): the curls at the
# baseline of c z s leave the base's bottom stroke where it lies, its
# bottom edge within TOL of the base's at the curl's start, read upright
# this far right of both letters' left edge at 450. Copied, the Italic's
# ʐ began 138 thick on z's 117 (z's width taken unscaled), its turn's
# inner edge 21 under z's, a nub at the corner; the Bold Italic's ɕ loop
# 7 under c's (its ring since 2026-12-22: measured left of the tail). ʑ's start lies under its tail; the Bold Italic's ʐ is drawn.
CURLS = {("Italic", "ɕ"): ("c", 330), ("Italic", "ʐ"): ("z", 240), ("Italic", "ʂ"): ("s", 140),
         ("BoldItalic", "ɕ"): ("c", 250), ("BoldItalic", "ʂ"): ("s", 220)}


@pytest.mark.parametrize("style,ch", sorted(CURLS))
def test_curl_on_its_bottom_stroke(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    base, off = CURLS[style, ch]
    cmap = {u: g.name for g in font for u in g.unicodes}
    rows = []
    for c in (ch, base):
        name = derive.resolve(cmap, c)
        up = ufoLib2.Font()
        up[name] = font[name].copy()
        shear(up[name], -math.tan(math.radians(-font.info.italicAngle)))
        x = derive.stems_at(up, name, 450)[0][0] + off
        rows.append(next(r for r in derive.vertical_runs(up, name, x) if r[1] > -60 and r[0] < 60))
    (g0, _), (b0, _) = rows
    assert abs(g0 - b0) <= TOL, f"{ch}: its bottom edge {g0:.0f} at the curl's start, {base}'s {b0:.0f}"


# Lines (family 8, 2026-12-01): the currency signs' strokes on what they
# cross, measured upright, the sign aligned on its base's ink at a height its
# strokes do not reach. Copied, the italics' ₮ bars stood 16 and 25 left of
# T's stem, ₵ and ₲ 94 and 89 right of their letters' middles (the Bold
# Italic 133 and 109), ₩'s bars 4 and 54 past W's ink, ₫'s line 8 inside
# đ's bowl, ₸'s flush with T's arm (the Regular's 14 past it).
def sign_and_base(font, ch, base, y):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen

    slant = math.tan(math.radians(-(font.info.italicAngle or 0)))
    cmap = {u: g.name for g in font for u in g.unicodes}
    up = ufoLib2.Font()
    names = []
    for c in (ch, base):
        name = derive.resolve(cmap, c)
        g = up.newGlyph(name)
        rec = DecomposingRecordingPen(font)
        font[name].draw(rec)
        rec.replay(TransformPen(g.getPen(), (1, 0, -slant, 1, 0, 0)))
        names.append(name)
    n, b = names
    dx = derive.stems_at(up, b, y)[0][0] - derive.stems_at(up, n, y)[0][0]
    return up, n, b, dx


def ink_x(up, name, lo, hi, dx=0):
    xs = [x + dx for y in range(lo, hi, 4) for run in derive.stems_at(up, name, y) for x in run]
    return min(xs), max(xs)


def letter_middle(up, b):
    return (derive.stems_at(up, b, 700)[0][0] + derive.stems_at(up, b, 1380)[-1][1]) / 2


def cent_offset(font, ch, base):
    up, n, b, dx = sign_and_base(font, ch, base, 700)
    l, r = derive.stems_at(up, n, -120)[0]
    return (l + r) / 2 + dx - letter_middle(up, b)


CURRENCY = {("Italic", "₮"), ("Italic", "₸"), ("Italic", "₩"), ("Italic", "₫")}


@pytest.mark.parametrize("style,ch", sorted(CURRENCY))
def test_currency_strokes_on_their_base(italic, bold_italic, style, ch):
    font = italic if style == "Italic" else bold_italic
    if ch == "₮":  # the bars centred on T's stem
        up, n, b, dx = sign_and_base(font, ch, "T", 200)
        l, r = derive.stems_at(up, b, 600)[0]
        bl, br = ink_x(up, n, 340, 660, dx)
        assert abs((bl + br) / 2 - (l + r) / 2) <= TOL, f"₮: bars {bl:.0f}..{br:.0f} on T's stem {l:.0f}-{r:.0f}"
    elif ch == "₸":  # the line 14 past each end of T's arm
        up, n, b, dx = sign_and_base(font, ch, "T", 700)
        al, ar = derive.stems_at(up, b, 1425)[0][0], derive.stems_at(up, b, 1425)[-1][1]
        ll, lr = derive.stems_at(up, n, 1530)[0]
        assert abs(al - (ll + dx) - 14) <= TOL and abs((lr + dx) - ar - 14) <= TOL, \
            f"₸: line {ll + dx:.0f}..{lr + dx:.0f} over T's arm {al:.0f}..{ar:.0f}"
    elif ch == "₩":  # the bars 24 past W's ink on each side
        up, n, b, dx = sign_and_base(font, ch, "W", 300)
        box = up[b].getBounds(up)
        ll, lr = ink_x(up, n, 540, 580, dx)
        assert abs(box.xMin - ll - 24) <= TOL and abs(lr - box.xMax - 24) <= TOL, \
            f"₩: bars {ll:.0f}..{lr:.0f} on W's ink {box.xMin:.0f}..{box.xMax:.0f}"
    elif ch == "₫":  # the line from đ's bowl's back
        up, n, b, dx = sign_and_base(font, ch, "đ", 700)
        ll = derive.stems_at(up, n, -298)[0][0] + dx
        back = up[b].getBounds(up).xMin
        assert abs(ll - back) <= TOL, f"₫: line from {ll:.0f}, đ's back at {back:.0f}"


@pytest.mark.parametrize("style", ["Italic", "BoldItalic"])
def test_guarani_line_clear_of_the_bar(italic, bold_italic, style):
    """₲'s line stops 40 short of G's crossbar (guarani_line; the designer,
    2026-12-02): on ₵'s offset it ran into the bar, in the Bold Italic
    between 590 and 650 once emboldened. (₵ and ₲ shared one offset from
    2026-12-01 to then.)"""
    font = italic if style == "Italic" else bold_italic
    up, n, _, _ = sign_and_base(font, "₲", "G", 700)
    runs = derive.stems_at(up, n, 620)
    assert len(runs) == 3, f"₲ at 620: {[(round(a), round(b)) for a, b in runs]}: the line meets the bar"
    gap = runs[2][0] - runs[1][1]
    assert abs(gap - 40) <= TOL, f"₲: the line {gap:.0f} short of the bar, not 40"
