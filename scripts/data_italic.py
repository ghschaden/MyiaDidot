"""The Italic's tables and numbers (make_italic.py): its recipes, small
caps, joins, kerning, side bearings and anchors, the weights and cuts
it is made with, and the two constructors its recipes are written with.

Data only: make_italic imports every name from here and re-exports it,
so that make_italic.NAME goes on working. This module imports only
other data modules, italic_geometry and the standard library
(tests/test_data_modules.py).
"""

import math
from functools import partial

from data_regular import BIG, lari, topbar_beak
from hyphen_pairs import beside_case_hyphen, beside_hyphen
from italic_geometry import SLANT
from recipe_bands import (
    ESH_CURL,
    Graft,
    Lezh,
    Lines,
    Run,
    Stroke,
    Tail,
    Twice,
    c_curl,
    didot_esh_curl_stroke,
    didot_foot_curl_stroke,
    didot_omega_cap,
    didot_palatal_poly,
    didot_retroflex_poly,
    fishhook_leg,
    foot_curl,
    hook_swash_recipes,
    hooked_q,
    hwair_recipes,
    last_b_recipes,
    latin_ext_g_recipes,
    mark_recipes,
    modifier_tone_geometric,
    modifier_tone_mark_recipes,
    old_letter_recipes,
    palatal_tail,
    palatal_tail_stroke,
    q_tail,
    rams_horn,
    retroflex_tail,
    retroflex_tail_stroke,
    ring_curl,
    spacing_mod_geometric,
    spacing_mod_mark_recipes,
    swash_cap_recipes,
    tail_on_stem,
    welsh_recipes,
)

KX = 1.98  # across: between the x-height (1.939) and cap-height (2.014) scales

# Old Standard's strokes as they are, scaled (AX, AY across and up: none),
# their thick upright strokes made WEIGHT heavier as they are taken
# (weight_thick: hairlines and thin strokes as they are), the capitals
# CAP_WEIGHT. All made of them (derived letters, small caps, figures) is
# built from those weighted letters, as the Bold's are from the Bold's: a
# letter weighted on its own thickens at its junctions unlike its base. Thinned hairlines (-16, -10) and stems at the
# Regular's (+44) gave a contrast of 4.6 where italics have 3.1-4.2 and a
# colour twice as uneven as Old Standard's (letters of thick strokes, a b g q,
# and the capitals dark, hairline ones light), hard to read on a full page;
# chosen from full pages of variants (2026-10-21)
AX, AY = 0, 0
WEIGHT = 10
CAP_WEIGHT = 0
# what the recipes' drawn strokes (ITALIC_RECIPES' lines and curls, by
# number) were tuned at: Old Standard's strokes thinned by (-16, -10). They
# are drawn scaled to the strokes as they are now (recipe_scale), so a
# descender stays as heavy as the stem it continues
TUNED_AX, TUNED_AY = -16, -10

# off each side of a letter: Old Standard's spacing, scaled, is loose for
# its narrow letters (side space 0.180 of the x-height at a cut of 3, Bodoni
# Moda's and Libre Bodoni's italics 0.172 and 0.162); 13 more chosen
# from full pages cut 10, 13 and 16 more (2026-10-21)
ITALIC_CUT = 16
# the Greek lowercase tighter: Old Standard's Greek, so cut, stood 0.07 of an
# n n gap looser than the Italic's Latin against Greek references
# (scripts/quality/greek_pairs.py)
ITALIC_CUT_GREEK = ITALIC_CUT + 11
# ʔ (make_italic.glottal, derive.glottal_stem), in the upright frame: the ?
# lifted to O's top (1462, its round top overshooting as O's; its own top
# 1395), cut at 967 (900 on the ?), the stem's straight edges from 600,
# centred at 440, no foot serif, 164 wide (the Regular's ı; was 112). The
# designer, 2026-11-24:
# the Regular's ʔ on ı's serif, the Italic's plain at that weight
ITALIC_GLOTTAL = (967, 600, 440, None, 164, 1462)
# ɂ: the Italic's ʔ scaled to the x-height (as o from O; derive.build's
# glottal with enlarge), then on a plain stem as heavy as ʔ's (164, no
# serif, as the Regular seats both on ı): the head lifted to o's top (884;
# scaled about the baseline it stood at 868, 16 short), cut 584 between
# its neck nodes (565, 571 scaled, lifted), the stem straight from 348
# (ʔ's 600 scaled), centred at 340 (ʔ's 440 scaled). Until 2026-11-25 make_italic.build_own read the
# Regular's ɂ recipe as ʔ's and failed ("uni0294 crosses 967 4 times")
ITALIC_GLOTTAL_SMALL = (584, 348, 340, None, 164, 884, ("O", "o"))

MADE_WITH = {"weight": [AX, AY, WEIGHT, CAP_WEIGHT], "cut": [ITALIC_CUT, ITALIC_CUT_GREEK]}

# signs Old Standard draws for mathematics, far larger than Myia's (+ is
# 1861 wide to the Regular's 1152), and its raised and lowered + − =: the
# Regular's are taken instead, upright
MATH_SIGNS = set(map(ord, "+<=>±×÷¬−≈≠≤≥⁺⁻⁼₊₋₌⊗"))
# Myia's own, sloped, though Old Standard has them: the guillemets
# (draft_symbols.py's chevrons; Old Standard's are small crescents)
# θ closed, not the cursive form Old Standard shares with ϑ: IPA needs the
# two apart; æ ɐ ᵃ the roman's, sloped, keeping the two-storey a apart from
# ɑ as in the roman (Old Standard's æ, of the one-storey a, read as œ; ɐ
# turned from it read as ɒ)
ROMAN_SIGNS = set(map(ord, "‹›θæɐᵃ"))
# unencoded glyphs taken the same way: a in IPA text (locl IPPH)
ROMAN_GLYPHS = {"a.ipa"}
# signs already sloped in the Regular, taken as they are (after spacing,
# with the upright signs) and given this share of the italic's slant on
# top: ℓ, a script letter, leaned twice the Regular's when sloped again
# (24.4 degrees to the Regular's 10.3; the references' italic ℓ 1.9 to 15.8,
# Charis and Noto Serif the same as their roman's; 2026-12-03)
# 𝑙 (U+1D459, 10.2 degrees in the Regular) takes a third of the slant on top:
# 15.2 degrees in all, level with l (it measured 24.3, 2026-12-09)
# ℓ upright in the Regular since 2026-12-15 (regular_ell_didot.py) takes
# the whole slant, as the rest of the italic (the designer, 2026-12-15)
SLOPED_IN_ROMAN = {0x2113: 1, 0x1D459: 0.33}

LETTERS = {"₨": "Rs"}  # signs that are letters side by side
# ... closer by this much, joined: R's leg runs out into the ball of s
LETTER_JOIN = {"₨": 240}
NO_TRANSPLANT = {"ɤ", "ⱨ", "ⱪ", "ⱬ", "ɞ", "ʝ", "ɕ", "ʂ", "ʑ", "ɚ", "ɝ", "ɮ", "Ɓ", "Ɗ", "Ƥ", "ɺ", "ɰ",
                 "Ƙ", "Ʋ", "Ƴ", "ƴ", "Ƭ", "Ɲ", "Ʈ", "ƥ", "ɓ", "ɖ", "ɗ", "ɭ", "Ɽ",
                 "ң", "ҷ", "қ", "җ", "Қ", "Җ", "ҳ", "ɧ", "ɱ", "ɲ", "ɳ", "ɽ", "ɻ", "Ƒ", "Ꞵ", "Ʝ", "ʄ", "ʋ", "ʈ", "Ɦ", "Ⱳ", "ⱳ.sc", "Ɠ", "ɠ.sc", "𐞔", "ƈ", "ƃ", "ƌ", "ƛ", "ɹ", "Ƈ", "ⱳ", "ʐ", "г.loclSRB",
                 "ɽ.sc", "ʈ.sc", "ƭ.sc", "ь.loclBGR", "ю.loclBGR", "ж.loclBGR", "ъ.loclBGR", "в.loclBGR",
                 "₾", "Ƀ", "ƀ", "ƀ.sc", "Ð", "Ħ", "Ŧ", "ħ", "đ",
                 "ᶐ", "ᶑ", "ᶒ", "ᶓ", "ᶔ", "ᶕ", "ᶖ", "ᶗ", "ᶘ", "ᶙ", "ᶚ",
                 "ƫ", "ᶀ", "ᶁ", "ᶂ", "ᶃ", "ᶄ", "ᶅ", "ᶆ", "ᶇ", "ᶈ", "ᶉ", "ᶊ", "ᶋ", "ᶌ", "ᶍ", "ᶎ", "Ᶎ", "ᶎ.sc",
                 "ʠ", "ɼ", "ɿ", "ʅ", "ʗ", "ɷ", "ʆ", "ʓ", "ȡ", "ȴ", "ȵ", "ȶ", "Ȥ", "ȥ", "ȥ.sc", "ȿ", "ɀ", "Ɋ", "ɋ", "ɋ.sc", "Ȿ", "ȿ.sc", "Ɀ", "ɀ.sc", "Ɱ", "ɱ.sc", "ƞ", "Ƞ", "ƞ.sc", "ẜ", "ẝ", "ẚ", "ⱺ", "ⱴ", "ȸ", "ȹ", "ƕ", "Ƕ", "Ⱶ", "ⱶ", "Ɒ", "ƕ.sc", "ⱶ.sc", "ɒ.sc", "Ȝ", "ȝ", "Ƿ", "ƿ", "ⱷ", "ⱸ", "ⱹ", "ȝ.sc", "ƿ.sc", "Ƅ", "ƅ", "Ƣ", "ƣ", "ƪ", "ƺ", "ƾ", "ƅ.sc", "ƣ.sc", "Ỻ", "ỻ", "Ỽ", "ỽ", "Ỿ", "ỿ", "ỻ.sc", "ỽ.sc", "ỿ.sc", "ʮ", "ʯ", "ʬ", "ʭ",
                 "ʣ", "ʤ", "ʥ", "ʦ", "ʧ", "ʨ", "ʩ", "ʪ", "ʫ", "ᵫ", "ᵺ",
                 "ʾ", "ʿ", "˂", "˃", "˄", "˅", "ˍ", "ˎ", "ˏ", "˒", "˓", "˔", "˕", "˖", "˟",
                 "˪", "˫", "ˬ", "˭", "˯", "˰", "˱", "˲", "˴", "˵", "˶", "˷", "˸", "˹", "˺", "˻", "˼", "˽", "˾", "˿",
                 "𝼀", "𝼄", "𝼅", "𝼆", "𝼈", "𝼉", "𝼊", "𝼋", "𝼌", "𝼍", "𝼎", "𝼏", "𝼑",
                 "𝼒", "𝼓", "𝼔", "𝼕", "𝼖", "𝼗", "𝼘", "𝼙", "𝼚", "𝼛", "𝼜", "𝼝", "𝼞"}  # its own recipe fits the Italic better (₾: on the Italic's C and L, as the Bold Italic's)
TRANSPLANT = set()  # other recipes better transplanted

# small caps left to FontForge's drafts of the Italic's capitals (as the
# others), not derive.py's recipes: a capital scaled down (ʛ from Ɠ) is
# heavier than the small caps beside it (ⱳ.sc not: drafted from the
# uncrossed Ⱳ, its narrow diagonals came out light, as w.sc's)
# (not ƭ.sc ɲ.sc since 2026-11-30, the designer: FontForge closed ɲ.sc's
# hook, and ran ƭ.sc's arm 38 longer when Ƭ's changed; ƭ.sc is built on
# t.sc, ɲ.sc is Ɲ enlarged as the Regular's)
# where as_capitals' weighting fades out (reweight.KEEP's (x, y, r0, r1), in
# the slanted draft's frame as as_capitals reads it): x.sc's left foot, where
# the hairline's right edge runs into the serif's bracket (339,119): measured
# across there the bracket's flare (about 120) took the full weight, the
# hairline above it (335,158) almost none, and the edge came out an S
# (368,119 in the Italic, the designer, 2026-12-01)
SC_WEIGHT_KEEP = {"x.sc": [(339, 119, 25, 75)]}
SC_DRAFTED = {"ɑ.sc", "ɂ.sc", "ʒ.sc", "ʊ.sc", "ʋ.sc", "ꞵ.sc", "ƙ.sc",
              "ʝ.sc", "ϗ.sc", "ƴ.sc", "ƈ.sc", "ƥ.sc",
              # ƒ.sc: the Regular's hook recipe takes ȷ's tail, a swash here,
              # scaled to f.sc's stem a crescent under the letter before
              "ƒ.sc"}
# small caps the Italic makes from its own capitals where FontForge's
# draft was faulty, before derive.py's recipes (those made of them follow:
# ɔ.sc, ȼ.sc, ǥ.sc, ɢ): c.sc's inner curve flattened and kinked at the
# bottom (C's is round; 2026-12-04, proofs/2026-12/sc-cg-2026-12-04.pdf);
# g.sc's counter ran straight down its left side into a corner (G's is
# round); ɦ.sc (ITALIC_RECIPES) notched where its hook met the stem
# s.sc n.sc є.sc ϟ.sc: as_capitals could not bring the draft's main stroke
# to its capital's weight (s.sc's spine 0.65 of h.sc against S's 0.99,
# n.sc's diagonal 0.63 against N's 0.84, є.sc 0.83 against Є's 1.07, ϟ.sc's
# bar 0.91; the weighting thickened their bowls and serifs, not that
# stroke): made from the capital, which has it, at the draft's side bearings
ITALIC_SC_RECIPES = [
                     # first, while the drawn s.sc still stands there: "s.sc" below makes another
                     # in its place, 15 % heavier, for this pass (2026-12-22)
                     ("ȿ.sc", *swash_cap_recipes("Italic")["ȿ.sc"]),
                     ("ƨ.sc", "mirror", "s.sc", None),  # (the designer, 2026-12-22)
                     ("c.sc", "enlarge", "C", ("O", "o.sc")),
                     ("g.sc", "enlarge", "G", ("O", "o.sc")),
                     ("s.sc", "enlarge", "S", ("O", "o.sc")),
                     ("n.sc", "enlarge", "N", ("O", "o.sc")),
                     ("є.sc", "enlarge", "Є", ("O", "o.sc")),
                     ("ϟ.sc", "enlarge", "Ϟ", ("O", "o.sc")),
                     # ѳ.sc: the draft's counters ran lumpy beside the bar
                     # (the Regular's wave bar's ends, 2026-11-09); Ѳ's are
                     # Old Standard's, round
                     ("ѳ.sc", "enlarge", "Ѳ", ("O", "o.sc"))]

# made from their capitals, s.sc's spine and n.sc's diagonal still stood
# light (0.81 and 0.69 of h.sc): enlarge's emboldening thickens strokes by
# their lean (a level stroke by the hairlines' amount), so their thick
# strokes are made heavier (level_gain) until the main stroke stands to
# h.sc's as the capital's to H's: s.sc's up and down (its spine near
# level), n.sc's sideways (its diagonal steep; up and down its top serif
# grew heavy and its vertex dropped)
SC_LEVEL_GAIN = {"s.sc": ("S", True), "n.sc": ("N", False)}
# of those, drafted all the same and remade at the draft's side bearings
# (its spacing and kerning kept), its anchors moved with its ink
SC_DRAFT_SIDES = {"s.sc", "n.sc", "uni0454.sc", "uni03DF.sc", "uni0473.sc"}
# the Italic's own letters already have the shape: Old Standard's g is ɡ,
# its h turned is ɥ (the Regular's is u and a descender, its h's serifs
# would turn)
def retroflex(x0, x1, y, w, r, ball, th, turn=0, start=-150, sweep=170):
    """attach pieces: a stem w thick from (x0, y) down to (x1, start), curling
    to the right there through sweep degrees on radii r, ending in a ball."""
    return [("line", ((x0, y), (x1, start), w), (0, 0), (1, 1, 0, 0)),
            ("curl", {"at": ("pt", x1, start, w), "dir": 270 + turn, "turn": "ccw", "r": r,
                      "sweep": sweep, "ball": ball, "t": (w, th)}, (0, 0), (1, 1, 0, 0))]

# the retroflex tails read their stems (recipe_bands.Tail, 2026-11-29; TODO.md,
# "Recipes that read their bases"): the stem measured in derive_stage's
# upright frame, its centre and width, the cut boxes from its centre; the ball
# half the tail's stroke (the family's rule). The Italic's curls all start at
# -150; their radii and hairline by size, not scaled from one reference (the
# capitals', the lowercase's, the small caps'; ɻ its own). ɖ ɳ keep
# retroflex(): their tail is a taper's foot, placed, not read off a stem
TAIL_START = -150
CAP_TAIL = {"r": (150, 125), "th": 50, "start": TAIL_START}
LOWER_TAIL = {"r": (110, 100), "th": 40, "start": TAIL_START}
SC_TAIL = {"r": (125, 105), "th": 45, "start": TAIL_START}
# the Cyrillic descenders (ң ҷ қ җ Қ Җ: Tail turning left, 2026-11-29): as
# descender() draws them, the ball 0.48 of the stroke (at least 36), on the
# curl's parametric angle, the line run on into the curl (descender's `on`)
DESC = {"turn": "cw", "start": TAIL_START, "run_on": "auto", "ball_of": 0.5, "ball_min": 36, "normal": False}
LOWER_DESC = {**DESC, "r": (105, 95), "th": 40}
CAP_DESC = {**DESC, "r": (130, 115), "th": 45}


def descender(x0, y0, x1, y1, w, d, r, th, on=None):
    """attach pieces: a stroke w thick from (x0, y0) to (x1, y1) (running on
    a little into the curl), curling to the left there through 170
    degrees on radii r, the ball as heavy as the stroke."""
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    # the run-on covers the stroke's square end where it meets the curl at
    # an angle; a stroke already heading as the curl starts needs none: its
    # straight edge, run 12 past the start, crossed the ring's edge where
    # that had begun to bend (ң ҷ: a 7.7-degree kink at y1 - 12)
    # (on: ҳ, 2026-11-26: heading as its curl, its stroke's square end and
    # the ring's start met a fraction of a unit apart, a crack across it)
    if on is None:
        on = 0 if abs(math.degrees(math.atan2(dy, dx)) % 360 - d) < 0.5 else 12
    return [("line", ((x0, y0), (x1 + dx / n * on, y1 + dy / n * on), w), (0, 0), (1, 1, 0, 0)),
            ("curl", {"at": ("pt", x1, y1, w), "dir": d, "turn": "cw", "r": r, "sweep": 170,
                      "ball": max(36, round(w * 0.48)), "t": (w, th), "normal": False}, (0, 0), (1, 1, 0, 0))]


# family 4 of the recipes that read their bases (recipe_bands.Run,
# 2026-11-30): a stem run on past a cut, every x counted from the base
# stem's edges l, r as read (t: the stem as a curl's stroke). Each says
# what it copied before, measured in derive_stage's frame.
def run_b_bar(l, r, t, beak):
    """ƃ: b's stem without its flag serif, the bar its top run on 570 to
    the right (150 copied, b's left edge since step C), ending in the
    Regular's beak (2026-12-21)"""
    return ([(-10000, 1300, l, 10000)], [("rect", (l, 1439, l + 570, 1495), (0, 0), (1, 1, 0, 0)),
                                         beak(l + 570, 1495, 56, -1)])


def run_d_bar(l, r, t, beak):
    """ƌ: d whole, its top serif run on into a bar 516 left of the stem, as
    the Regular's, with its beak (the Regular's slanted stood out right of
    the italic stem)"""
    return ([], [("rect", (l - 516, 1439, r, 1495), (0, 0), (1, 1, 0, 0)), beak(l - 516, 1495, 56, 1)])


def run_b_serif(l, r, t):
    """Ꞵ: B's stem running on down (its foot serif cut away), its left
    edge 21 in at the foot, to a serif of its own standing 133 out on
    either side (copied 290-476 on a stem of 303-483: 13 out at the cut,
    7 in below)"""
    return ([(-10000, -10000, l + 6, 110)],
            [("poly", [(l, 110), (r, 110), (r, -480), (l + 21, -480)], (0, 0), (1, 1, 0, 0)),
             ("rect", (l - 133, -480, r + 133, -428), (0, 0), (1, 1, 0, 0))])


def run_j_loop(l, r, t):
    """Ʝ: J's stem at its full width into the loop, the stroke across it
    placed from the stem (copied 607-787 on a stem of 624-804)"""
    return ([(-10000, -10000, 10000, 420)],
            [("rect", (l, 139, r, 450), (0, 0), (1, 1, 0, 0)),  # from the curl's start up (lower, its corner a crumb in the counter; from 140, a 1-unit one)
             ("curl", {"at": ("pt", (l + r) / 2, 139, t), "dir": 270, "turn": "cw",
                       "r": (163, 144), "sweep": 320, "ball": "end", "t": (t, 36)}, (0, 0), (1, 1, 0, 0)),
             ("poly", [(l + 11, 193), (l + 93, 271), (l + 268, 44), (l + 228, 6)], (0, 0), (1, 1, 0, 0))])


def run_j_loop_low(l, r, t, radii=(163, 144)):
    """ʝ: Ʝ's loop under j's stem, the whole of run_j_loop's drawing 454 lower
    (its bottom where j's hook ends, -27 -> -481): the stem at its full
    width into the loop, the stroke across it ending where the hook did"""
    dy = -454
    return ([(-10000, -10000, 10000, 450 + dy)],
            [("rect", (l, 139 + dy, r, 450 + dy), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", (l + r) / 2, 139 + dy, t), "dir": 270, "turn": "cw",
                       "r": radii, "sweep": 324, "ball": "end", "t": (t, 36), "lead": 0}, (0, 0), (1, 1, 0, 0)),
             ("poly", [(l + 11, 193 + dy), (l + 93, 271 + dy), (l + 268, 44 + dy), (l + 228, 6 + dy)],
              (0, 0), (1, 1, 0, 0))])


def run_dotless_j_hook(l, r, t):
    """ʄ: ɟ's stem (its entry stroke cut away) rising and curling over
    like f's, its bar centred on the stem (the stem's edges as copied)"""
    c = (l + r) / 2
    return ([(-10000, 600, 10000, 10000), (-10000, 475, l - 21, 10000), (-10000, 410, l - 6, 474), (r + 5, 410, 10000, 474)],
            [("rect", (l, 550, r, 1150), (0, 0), (1, 1, 0, 0)),
             ("rect", (c - 250, 414, c + 250, 470), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", c, 1150, t), "dir": 90, "turn": "cw",
                       "r": (150, 130), "sweep": 210, "ball": None, "t": (t, 45)}, (0, 0), (1, 1, 0, 0))],
            760)


# family 5 (recipe_bands.Stroke, 2026-11-30): hooks on a terminal, an arm
# or a bar, every number of the base's counted from the stroke's edges l, r
# as read (t: its width as a line's). Each says what it copied before.
def spur_terminal(l, r, t, back=30):
    """Ƈ Ɠ: the spur rising from the terminal (read at 1330) into a hook to
    the right, its stroke `back` left of the terminal's right edge (copied:
    Ƈ's 1230, Ɠ's 1279 on edges of 1260 and 1308: 30 and 29, at every
    height read; one offset moved Ɠ's spur 1 unit, FontForge redrafted ɠ.sc
    from it and ʛ, built from ɠ.sc, kinked), the cut 50 left of it"""
    x = round(r - back)
    return ([(x - 50, 1330, 10000, 10000)],
            [("line", ((x, 1320), (x, 1500), 36), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 1500, 36), "dir": 90, "turn": "cw", "r": (105, 95), "sweep": 210,
                       "ball": None, "t": (36, 30), "lead": 10}, (0, 0), (1, 1, 0, 0))])


def spur_terminal_g(l, r, t):
    """Ɠ: spur_terminal's, 29 in; T12 (2026-12-12) widened curl r=(165, 130)
    with matched stroke (36, 36) to swing outward right cleanly."""
    x = round(r - 29)
    return ([(x - 50, 1330, 10000, 10000)],
            [("line", ((x, 1320), (x, 1500), 36), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 1500, 36), "dir": 90, "turn": "cw", "r": (165, 130), "sweep": 200,
                       "ball": None, "t": (36, 36), "lead": 0}, (0, 0), (1, 1, 0, 0))])


def spur_terminal_g_sc(l, r, t):
    """ɠ.sc (2026-12-12): rising spur, concave terminal bridge, and outward curl on
    g.sc's 14.8 deg terminal (matching Ɠ and Bold Italic ɠ.sc), so ɠ.sc and ʛ
    build cleanly as single contours from g.sc."""
    r935 = r + (1000 - 935) * 0.0080
    r1105 = r - (1105 - 1000) * 0.0080
    cx0 = round(r935 - 17)
    cx1 = round(r1105 - 17)
    rx = round(r1105)
    lx = round(l)
    return ([(round(r - 20), 955, 10000, 10000), (lx, 950, cx1, 10000)],
            [("line", ((cx0, 935), (cx1, 1105), 34), (0, 0), (1, 1, 0, 0)),
             ("poly", [(lx, 900), (rx, 900), (rx, 1085), (cx1 - 17, 1085),
                       ((cx1 - 17, 1030), (round((lx + cx1 - 17) / 2), 960), (lx, 950))],
              (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", cx1, 1105, 34), "dir": 90, "turn": "cw", "r": (120, 96), "sweep": 200,
                       "ball": None, "t": (34, 34), "lead": 0}, (0, 0), (1, 1, 0, 0))])


def hook_c_top(l, r, t):
    """ƈ: c's top hairline (read upward at x 515) rising from 6 above its
    centre into the hook (copied 858 on a hairline of 827-877)"""
    y = round((l + r) / 2 + 6)
    return ([(540, 450, 10000, 10000), (470, 450, 545, 800)],
            [("line", ((515, y), (560, y + 242), 44), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 560, y + 242, 44), "dir": 75, "turn": "cw", "r": (110, 100), "sweep": 200,
                       "ball": None, "t": (44, 34), "lead": 10}, (0, 0), (1, 1, 0, 0))])


def bar_t_left(l, r, t):
    """Ƭ: T's bar (read upward at x 460) run on left from its centre at its
    own thickness, as the Bold Italic's (copied 1398 on a bar of 1365-1434,
    at the curl's hairline, 62: drawn 79 on the bar's 69, a step under it,
    the designer 2026-11-30)"""
    y = round(l + r) / 2
    return ([(-10000, 800, 420, 10000)],
            [("line", ((440, y), (200, y), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 200, y, t), "dir": 180, "turn": "ccw", "r": (135, 125), "sweep": 200,
                       "ball": 65, "t": (90, t), "lead": 10, "cuts": [(200, 1300, 10000, 10000)]},
              (0, 0), (1, 1, 0, 0))])


def bar_t_left_sc(l, r, t):
    """ƭ.sc (the designer, 2026-11-30: built on t.sc, not drafted from Ƭ:
    FontForge's draft ran the arm 38 units longer when Ƭ's run-on was
    thinned): t.sc's bar (read upward at x 350) run on left at its own
    thickness, Ƭ's recipe at the small caps' height (1040 / 1434): cut 112
    left of the stem (424), the curl at 150, its radii, ball and stroke
    0.725 of Ƭ's; t.sc's left serif, hanging to about 600, cut from 500"""
    y = round(l + r) / 2
    return ([(-10000, 500, 312, 10000)],
            [("line", ((327, y), (150, y), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 150, y, t), "dir": 180, "turn": "ccw", "r": (98, 91), "sweep": 200,
                       "ball": 47, "t": (65, t), "lead": 10, "cuts": [(150, y - 72, 10000, 10000)]},
              (0, 0), (1, 1, 0, 0))])


def hook_w_arm_sc(l, r, l2, r2, t):
    """ⱳ.sc as Ⱳ (the designer, 2026-11-30: "I want it to match"): w.sc's
    last arm (read at 600 and 650, cut from 720 below its flare into the
    serif) run on along its own slant to where the curl leaves it, the
    curl's top on its serifs (1047), Ⱳ's radii at the small
    caps' 0.725, its ball and hairline in Ⱳ's proportion to the stroke (a
    curl from 834 on radii 87/80 stood 144 below the serifs)"""
    at = 951  # (its top on the serifs' 1047, as w.sc draws them: 7 over the small caps' 1040)
    c, k = round(l + r) / 2, ((l2 + r2) - (l + r)) / 2 / 50
    d = round(math.degrees(math.atan2(1, k)), 1)
    w = round(t * math.sin(math.radians(d)) * 2) / 2  # (the arm's width across it, not level)
    return ([(950, 720, 10000, 10000)],
            [("line", ((c, 600), (round(c + (at + 9 - 600) * k, 1), at + 9), w), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", round(c + (at - 600) * k, 1), at, w), "dir": d, "turn": "cw",
                       "r": (116, 109), "sweep": 210, "ball": round(w * 75 / 59), "t": (w, round(w * 52 / 59)),
                       "lead": 10}, (0, 0), (1, 1, 0, 0))])


def hook_y_arm(l, r, l2, r2, t):
    """Ƴ (T12, 2026-12-12): Y's right arm (read at 1000 and 1100, below its
    serif flare) run on along its own slope to y=1310 and curled CW outward
    right on a circular ring (zero tangent shift at join)."""
    at = 1310
    c, k = round(l + r) / 2, ((l2 + r2) - (l + r)) / 2 / 100
    d = round(math.degrees(math.atan2(1, k)), 1)
    w = round(t * math.sin(math.radians(d)) * 2) / 2
    return ([(780, 1140, 10000, 10000)],
            [("line", ((c, 1000), (round(c + (at - 1000) * k, 1), at), w), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", round(c + (at - 1000) * k, 1), at, w), "dir": d, "turn": "cw",
                       "r": 180, "sweep": 190, "ball": None, "t": (w, w), "lead": 0},
              (0, 0), (1, 1, 0, 0))])


def retroflex_didot_italic(l, r, t, y_cut=260, cut_l=-100, cut_r=130, depth=402,
                           sx=1.0, y_exit_lo=-10000, y_exit_hi=450, cut_right=10000, mirror=False,
                           top=None, entry=False):
    """Retroflex family (2026-12-12): Regular's exact continuous one-way Didot
    retroflex hook scaled to `depth` (straight stem down to y=+48*sy, then one
    strictly convex cubic slimming continuously to its slimmest right at the
    bottom turning point y=-depth, ending in a Didot teardrop ball).

    With `top` (ƥ ɓ ɗ, 2026-12-13, the designer: the retroflex hook's gradual
    thinning on the outside into the turn): the outline turned upside down,
    the stem rising straight from y_cut and curling over to the right, its
    top at `top` (ƥ: 1309, its height before; ɓ ɗ: 1512), the ball hanging
    on the right; with `entry`, p's entry stroke cut away: everything left of
    the stem from 400 up (the old recipe's fixed x 270 shaved the Bold
    Italic's wider stem, its edge leaning 0.244 against p's 0.267)."""
    h = None if top is None else top - depth
    y_top = y_cut + 10 if top is None else h - y_cut + 10
    sy = depth / 420
    x_bot = round(r + 127 * sx, 1)
    x_h1 = round(l + (x_bot - l) * 0.40, 1)
    poly = [
        (l, y_top),
        (r, y_top),
        (r, round(-119 * sy, 1)),
        ((r, round(-268 * sy, 1)), (round(r + 20 * sx, 1), round(-374 * sy, 1)), (round(r + 110 * sx, 1), round(-374 * sy, 1))),
        ((round(r + 172 * sx, 1), round(-374 * sy, 1)), (round(r + 196 * sx, 1), round(-333 * sy, 1)), (round(r + 196 * sx, 1), round(-279 * sy, 1))),
        ((round(r + 196 * sx, 1), round(-262 * sy, 1)), (round(r + 191 * sx, 1), round(-230 * sy, 1)), (round(r + 186 * sx, 1), round(-208 * sy, 1))),
        ((round(r + 181 * sx, 1), round(-187 * sy, 1)), (round(r + 177 * sx, 1), round(-160 * sy, 1)), (round(r + 177 * sx, 1), round(-144 * sy, 1))),
        ((round(r + 177 * sx, 1), round(-92 * sy, 1)), (round(r + 210 * sx, 1), round(-69 * sy, 1)), (round(r + 253 * sx, 1), round(-69 * sy, 1))),
        ((round(r + 305 * sx, 1), round(-69 * sy, 1)), (round(r + 352 * sx, 1), round(-108 * sy, 1)), (round(r + 352 * sx, 1), round(-195 * sy, 1))),
        ((round(r + 352 * sx, 1), round(-332 * sy, 1)), (round(r + 245 * sx, 1), round(-420 * sy, 1)), (x_bot, round(-420 * sy, 1))),
        ((x_h1, round(-420 * sy, 1)), (l, round(-246 * sy, 1)), (l, round(48 * sy, 1))),
    ]
    if top is not None:
        # turned upside down (y -> h - y), and run the other way round so
        # the contour keeps its direction
        poly = [tuple((q[0], round(h - q[1], 1)) for q in pt) if isinstance(pt[0], tuple)
                else (pt[0], round(h - pt[1], 1)) for pt in poly]
        nodes = [poly[0]] + [pt[2] if isinstance(pt[0], tuple) else pt for pt in poly[1:]]
        rev = [nodes[-1]]
        for i in range(len(poly) - 1, 0, -1):
            pt = poly[i]
            rev.append((pt[1], pt[0], nodes[i - 1]) if isinstance(pt[0], tuple) else nodes[i - 1])
        cuts = [(-10000, y_cut, r, 10000)]
        if entry:
            cuts += [(-10000, 700, 400, 10000), (-10000, 400, round(l - 2, 1), 10000)]
        return (cuts, [("poly", rev, (0, 0), (1, 1, 0, 0))])
    c_stem = (l + r) / 2
    x0 = -10000 if cut_l <= -10000 else c_stem + cut_l
    x1 = 10000 if cut_right >= 10000 else c_stem + cut_right
    cuts = [(x0, -10000, x1, y_cut)]
    if cut_r < 10000:
        cuts.append((c_stem + cut_r, y_exit_lo, 10000, y_exit_hi))
    if mirror:  # ɧ ɱ ɲ (2026-12-13): curling left, mirrored about the stem's centre
        poly = [tuple((round(l + r - q[0], 1), q[1]) for q in pt) if isinstance(pt[0], tuple)
                else (round(l + r - pt[0], 1), pt[1]) for pt in poly]
    return (cuts, [("poly", poly, (0, 0), (1, 1, 0, 0))])


def hook_n_stem(l, r, t):
    """Ɲ: N's thin left stem (read at 300; its foot serif cut away) run
    down at its own width into the curl, widened to match Regular T12 (215, 355)."""
    x = round(l + r) / 2
    return ([(-10000, -10000, round(r) + 320, 250)],
            [("line", ((x, 300), (x, 60), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 60, t), "dir": 270, "turn": "cw", "r": (215, 355), "sweep": 165,
                       "ball": None, "t": (t, t)}, (0, 0), (1, 1, 0, 0))])


def hook_stem_top(l, r, t):
    """Ɓ Ɗ Ƥ (recipe_bands.Stroke, family 6, 2026-12-01): the base's left
    stem (read at 1280, under its top serif's bracket) rising to 1300 and
    curling over to the left at its own width, the ring on the stem; the
    stem kept through the top serif, its left side cut from a unit inside
    the stem's left edge (copied: the point 365 and 166 across, B's stem as
    it stood before phase 6's step C, now 298-478: the ring 16 out on the
    left, the stem leaning out into it from 400 up)"""
    w = round(r - l, 1)
    return ([(-10000, 1300, round(l) + 1, 10000)],
            {"at": ("pt", round((l + r) / 2, 1), 1300, w), "dir": 90, "turn": "ccw", "r": (200, 150),
             "sweep": 200, "ball": None, "t": (w, 60)})


def hook_stem_top_whole(l, r, t):
    """Ɦ: hook_stem_top's, the whole stem curled over, its top cut to the
    gap between the stems (700) (copied: 164 across on H's stem of 180, the
    stem narrowing into it)"""
    w = round(r - l, 1)
    return ([(-10000, 1300, 700, 10000)],
            {"at": ("pt", round((l + r) / 2, 1), 1300, w), "dir": 90, "turn": "ccw", "r": (200, 150),
             "sweep": 200, "ball": None, "t": (w, 60)})


def hook_w_arm(l, r, l2, r2, t):
    """Ⱳ: W's last arm (read at 900 and 1000, cut below its flare into the
    serif) run on along its own slant to 1342, where the curl leaves it at
    that slant, its top level with the serifs' (1434: the designer,
    2026-11-30; from 1150 it stood 180 lower) (copied: centre 1386.5 at 900, 1414.5 at 1000, 77 across,
    drawn at 98 on an arm of 1363-1441: 16 left of it and 20 wider)"""
    c, k = round(l + r) / 2, ((l2 + r2) - (l + r)) / 2 / 100
    # where the curl leaves the arm: its top on the serifs' 1434 (the curl
    # fuller, as the Regular's, the designer 2026-11-30: 160/150 with a ball
    # of 75 for 120/110 and 50, so it starts lower than the 1330 it had then)
    at = 1294
    d = round(math.degrees(math.atan2(1, k)), 1)
    w = round(t * math.sin(math.radians(d)) * 2) / 2  # (the arm's width across it, not level)
    return ([(1255, 990, 10000, 10000)],
            [("line", ((c, 900), (round(c + (at + 12 - 900) * k, 1), at + 12), w), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", round(c + (at - 900) * k, 1), at, w), "dir": d, "turn": "cw",
                       "r": (160, 150), "sweep": 210, "ball": 75, "t": (w, 52), "lead": 10}, (0, 0), (1, 1, 0, 0))])


# Family 7 (2026-12-01): the hooks at the baseline of z s, the base's
# bottom stroke read upward at the x where the hook leaves it (Stroke's
# across, pick 0); what is the hook's own stays a number (ɕ ʑ:
# recipe_bands.ring_curl)

def hook_z(l, r, t):
    """ʐ: z's bottom stroke (read at the cut, 600) turning down from its
    centre at its own thickness into a stem that hooks right (copied: 35
    and 117, z's width unscaled, drawn 138: the turn's inner edge 20 under
    z's, a nub at the corner)"""
    y = round((l + r) / 2, 1)
    return ([(600, -10000, 10000, 400)],
            [("curl", {"at": ("pt", 600, y, t), "dir": 0, "turn": "cw",
                       "r": (90, 90), "sweep": 90, "ball": 30, "t": (110, t)},
              (0, 0), (1, 1, 0, 0)),
             ("line", ((690, -20), (690, -330), 110), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 690, -330, 110), "dir": 270, "turn": "ccw",
                       "r": (135, 95), "sweep": 150, "ball": 60, "t": (110, 40)},
              (0, 0), (1, 1, 0, 0))])



def hung_tail(xb, yb, x, w, d):
    """ⱨ ⱪ (the designer, 2026-12-21): a straight tail hung under the exit
    stroke, as the small-cap ц's (right edge upright, tapering to w at
    depth d): its left edge leaves the curve's bottom (xb, yb) level, as
    the curve runs there, and bends down into the tail (ц's bracket, cut
    from it, reached past the bottom and stood out as a horn); its right
    edge x runs up into the rising stroke (the knee faired: ITALIC_JOINS)"""
    ex, ey = x - w - 8, yb - 150
    return [("poly", [(xb, yb), ((xb + 0.55 * (ex - xb), yb), (ex - 4, ey + 75), (ex, ey)),
                      (x - w, d), (x, d), (x, 70), (xb + 20, 20)], (0, 0), (1, 1, 0, 0))]


def hook_s(l, r, t):
    """ʂ: s's bottom stroke (read at the cut, 435, where it runs level)
    turning down at the left from its centre at its own thickness into an
    upright stem that hooks right, as ʐ's (copied 4 and 30 on -15..23:
    pure). The stem from 6 above where the turn ends (its 80 below the
    start): the Bold Italic rebuilds this on its own s, 7 higher, and a
    fixed -70 left a sliver between them"""
    y = round((l + r) / 2, 1)
    return ([(-10000, -10000, 435, 360)],
            [("curl", {"at": ("pt", 435, y, t), "dir": 180, "turn": "ccw",
                       "r": (145, 80), "sweep": 90, "ball": 30, "t": (110, t)},
              (0, 0), (1, 1, 0, 0)),
             ("line", ((290, round(y - 74)), (290, -330), 110), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 290, -330, 110), "dir": 270, "turn": "ccw",
                       "r": (135, 95), "sweep": 150, "ball": 60, "t": (110, 40)},
              (0, 0), (1, 1, 0, 0))])

# where a recipe's straight piece meets an italic stroke that leans or
# curves (ɰ ɱ ɳ: a leg running on into a descender; ⱳ: the arm into its
# curl), the join faired between these heights (derive.fair_joins): the
# piece is straight in the upright frame, the stroke is not, and the edges
# broke there by 5-20 degrees (seen in print)
# (ɱ's band up to 520, 2026-11-11: the outer edge's node where the m's
# shoulder runs into the descender stands at 500 and kept a corner of 4
# degrees, "a kind of kink" in the downstroke on the sheet)
# (ⱨ ⱪ ⱬ: the tail's right edge meeting the rising exit stroke, a knee of
# 30-36 degrees, the designer 2026-12-21: "a clear knee")
ITALIC_JOINS = {"ⱨ": (-10, 90, 40), "ⱪ": (-10, 90, 40), "ⱬ": (-10, 90, 40), "ɰ": (250, 650), "ɭ": (340, 610), "ʈ": (340, 610), "ɧ": (340, 590), "ɱ": (340, 590), "ɳ": (340, 590), "ⱳ": (590, 700)}
# those whose join runs on through the letter's own smooth node in the band
# (fair_joins' min_turn 0), up the stem's straight edge to its top: ɳ's
# did only because n had a kink of 1.3 degrees at that node (682,361);
# with n redrawn smooth there (2026-11-10) the curve ended at it, the
# whole turn of 10 degrees in its last 40 units
# ɱ's too (2026-11-11, with its band to 520): its inner edge bent at
# 1146,361 where m's leg ran into the descender ("a kind of kink" on the
# sheet); run through, one curve from 1094,153 to the leg's top at 1272,649,
# turning one way. (The spike of two nodes on one point at 1069,45, first
# blamed on this, is ȷ's, there with or without it: smooth_joins.ITALIC_JOINS.)
ITALIC_JOINS_THROUGH = {"ɳ"}
# an upright piece on a stroke that leans or bends by a few degrees in the
# upright frame (ƃ: b's stem above the cut; Ƈ Ɠ: the spur on C's and G's
# terminal), faired in the band with fair_joins' split: the lines crossing
# the band's edges get a node there, so the long stem below stays straight
# (without it the curve ran from the stem's foot). The Italic's only: the
# Bold Italic's Ƈ Ɠ are its own recipes (data_bold_italic), its ƃ is
# stroked from this one.
# ɓ ƙ ɦ (2026-11-22): f's top as the hook on the stem, a corner of 2.4-2.9
# degrees on the outer edge at about 950; with the plain fair_joins the
# curve ran from the stem's foot (the stem 13 thinner at 362, ɦ's slant
# 23.6 degrees), split keeps it straight.
# ɗ: ɓ's top on the italic d (make_italic.build_own, DHOOK_CUT 1000),
# its join faired again on d's stem; ɠ: the same hook at its cut of 800,
# the band above ɡ's bowl; ƴ: where the curl leaves the diagonal (at 760);
# ʃ: f's top on the stem, as ɓ (its left edge keeps 1.5 degrees)
# (2026-11-22, sheets approved by the designer)
ITALIC_JOINS_SPLIT = {"ɠ": (770, 840), "ƭ": (870, 945), "ƴ": (770, 870), "ʃ": ((860, 960), (-110, -80)), "ƙ": (880, 1020), "ɦ": (880, 1020), "ƃ": (1250, 1350), "Ƈ": (1280, 1380), "Ɠ": (1280, 1380), "Ⱳ": ((940, 1040), (1270, 1360)), "ɲ.sc": (20, 90), "ⱳ.sc": ((700, 760), (880, 990)), "ү": (-130, -30), "ʔ": (540, 720),
                      # T12 (2026-11-29): the new recipes' joins (Ʝ's two
                      # gone 2026-11-30 with its stem read from J, recipe_bands.Run:
                      # they faired the copied stem, 17 left of J's, into a lean;
                      # on the straight stem the lower one pinched the loop's counter)
                      "Ɲ": ((200, 350), (20, 100)), "ʂ": (-110, 0)}
# corners rounded off where a recipe's straight edge meets a curve of the
# letter (round_corner: at that height, a curve tangent to both reaching
# that far either way; җ's, 2026-11-08, gone 2026-11-29: its descender now
# carries on ж's leg). ƴ: y's arm into the curl's thinner lead, a 3.5-degree corner at y's node
# at 628 below the split band (reach 40: the taper is 82 long; a fatter
# lead closed the curl, 2026-11-22)
# ɺ (2026-11-30): l's ascender on ɹ's stem at the cut, 850, ɹ's left
# edge leaning 2.4 degrees more than the slant (ITALIC_JOINS faired it from
# far below, the stem 25 fuller at 500; under round_corner's 3 degrees:
# its turns given)
ITALIC_CORNERS = {"ƴ": (628, 40), "ɺ": (850, 40, (1.5, 30))}
# short curves merged into the next, kinks under 10 degrees smoothed
# between two heights (derive.smooth_curves, as the Bold Italic's
# ITALIC_BOLD_SMOOTH_CURVES). Ʝ (2026-11-30): on J's stem read
# (recipe_bands.Run), the loop's inner edge leaves the stem in a 13-unit
# curve between two corners (161-174, a lint stub)
ITALIC_SMOOTH_CURVES = {"Ʝ": (150, 190), "ɲ.sc": (80, 130)}  # (ɲ.sc: the redrawn ball's join, 3.4 degrees; not up to the right stem's top, 2.6 there: smoothed, the Bold Italic's wobbled 7)


def rehook_n_sc(l, r, t):
    """ɲ.sc's hook drawn again (the designer, 2026-11-30): Ɲ enlarged
    (derive.enlarge) brings every stroke to the small caps' weight by one
    amount, the curl and its end too, and its hook swelled into a
    misshapen ball (shut in the Bold Italic). Cut below 181 left of the
    diagonal and drawn again from the thin stem as read (its own width,
    111: thickened from Ɲ's 77 x 0.725), from 218 to 44 (Ɲ's 300 and 60 x
    0.725), a round curl tapering to a hairline with a ball, so the inside
    stays open: the designer's choice (D) of four on
    proofs/2026-11/hooks-measured-2026-11-30.pdf"""
    x = round(l + r) / 2
    return ([(-10000, -10000, 600, 181)],
            [("line", ((x, 218), (x, 30), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 44, t), "dir": 270, "turn": "cw", "r": (150, 160), "sweep": 200,
                       "ball": 60, "t": (t, 45), "lead": 10}, (0, 0), (1, 1, 0, 0))])


# a letter's hook cut away after its recipe and drawn again (make_italic
# derive_stage: derive.attach on the glyph as built)
ITALIC_REHOOK = {"ɲ.sc": Stroke("uni0272.sc", 300, rehook_n_sc, pick=0, frame="s")}

# an edge run straight between two heights: from the rightmost on-curve
# point at the first (within 6 units) going down, to the second on the
# line below, one curve tangent at both ends (straighten_run). Was җ's
# (2026-11-08, its inner edge dropping upright down the c's lower inside);
# none since its descender carries on ж's leg (2026-11-29)
ITALIC_RUNS = {}
# where a hook's straight stem meets the base's stem (retroflex_didot_italic's top):
# between these heights the nodes within a unit of one line are dropped and
# a curve of a few units on that line made a line (make_italic.
# _drop_collinear): ƥ the start of p's entry bracket at 622-640, ɓ a node
# 0.3 off b's stem line at 996; the Bold Italic stroked them into corners of
# 1.0-1.7 degrees (2026-12-13)
ITALIC_ONE_LINE = {"ƥ": (560, 700), "ɓ": (940, 1060), "ɗ": (940, 1060)}

# the curls over the top end in a ball as the case draws them ("ball":
# None, derive.ball_for, 2026-10-27; the Bold Italic draws its own at its
# weight, data_bold_italic.ITALIC_BOLD_RECIPES); tails off a stem (retroflex,
# descender) keep a ball half their stroke, flush with the curl's end;
# Ⱳ keeps its number (its ball 50, the curl run on straight from W's arm)
# ɮ: ʒ set this much left of l's stem's right edge (its spur cut, its top
# bar run on to the stem: ITALIC_RECIPES, recipe_bands.Lezh); 163 on l's 317 since
# step C (2026-11-26), the copy read from l since 2026-11-30
ZH_BACK = 154
# ǁ: the white between its two bars (the bar's width read: recipe_bands.Twice)
CLICK_GAP = 120

# the roman's own, sloped, not remade on the italic letter: ʌ turned from the
# italic v rounds its apex and reads as a (2026-11-01)
# Old Standard has it, but derive.py's recipe matches the IPA small capitals
# around it (Old Standard's ʀ stood lower and lighter); Ƀ ƀ on the italic B b (Old Standard's ƀ is 61 short of b's ascender, 40 narrower); Ð Ħ Ŧ ħ đ the Regular's bars on the italic letters (Old Standard's 70-78 thick, 2026-12-20)
# ɑ is not Old Standard's (its α) but sloped, below; ɒ that turned;
# ᵹ Ᵹ on the italic ʒ Ʒ as the Regular's on its own (Old Standard's loop a hairline;
# the designer, 2026-12-21, proofs/2026-12/p11-insular-g-styles-2026-12-21.pdf)
OWN_RECIPE = {"ʀ", "ɑ", "Ƀ", "ƀ", "Ð", "Ħ", "Ŧ", "ħ", "đ", "ᵹ", "Ᵹ", "Ȥ", "ȥ", "ȿ", "ɀ", "Ɋ", "ɋ", "Ȿ", "Ɀ", "Ɱ", "ƞ", "Ƞ", "ẜ", "ẝ", "ẚ", "ⱺ", "ⱴ",
              "ȸ", "ȹ", "ƕ", "Ƕ", "Ⱶ", "ⱶ", "Ɒ",
              "Ȝ", "ȝ", "Ƿ", "ƿ", "ⱷ", "ⱸ", "ⱹ",
              "Ƅ", "ƅ", "Ƣ", "ƣ", "ƪ", "ƺ", "ƾ",
              "Ỻ", "ỻ", "Ỽ", "ỽ", "Ỿ", "ỿ",
              *"ʾʿ˂˃˄˅ˍˎˏ˒˓˔˕˖˟˪˫ˬ˭˯˰˱˲˴˵˶˷˸˹˺˻˼˽˾˿",
              *"꜀꜁꜂꜃꜄꜅꜆꜇ꜗꜘꜙꜚꜝꜞꜟ"}
# Ȣ ȣ the Regular's sloped: built on the Italic's own 8s they looked odd (the designer, 2026-12-20)
# Ƽ ƽ ƽ.sc the Regular's sloped: its recipe on the italic's swash 5 cut it to pieces (2026-12-21)
# ɣ ɑ and ᶐ the Regular's sloped: v's arms with a loop, and an ɑ apart from the italic's
# own a without the text being tagged as IPA (the designer, 2026-12-26, proofs/2026-12/ipa-forms-trial-2026-12-26.pdf)
KEPT_SLOPED = {"ɣ", "ɑ", "ᶐ", "ʌ", "ɐ", "ᵃ", "a.ipa", "ʍ", "ʎ", "ᵷ", "ᶏ", "Ȣ", "ȣ", "Ƽ", "ƽ", "ƽ.sc"}
# The currency signs' strokes (recipe_bands.Lines, family 8, 2026-12-01:
# proofs/2026-12/currency-measured-2026-12-01.pdf), each placed on the edges
# it reads. ₵ and ₲ share one offset (cent_line) right of the letter's middle
# (the back at 700 to the top terminal's end): they had drifted to 94 and 89


def tugrik_bars(l, r):
    """₮: the Regular's bars (500 long, the same slope and heights) centred
    on T's stem as the Regular's (copied: 650, the stem's middle on
    2026-11-22; T's stem now 576-756, the bars stood 16 left)"""
    c = round((l + r) / 2)
    return 64, [((c - 250, 380), (c + 250, 620)), ((c - 250, 700), (c + 250, 940))]


def tenge_line(l, r):
    """₸: the line over T's arm (read at 1425), 14 past each end as the
    Regular's (the designer, 2026-12-01; copied: flush, 118-1205)"""
    return 64, [(round(l) - 14, 1498, round(r) + 14, 1562)]


def cent_line(l, r):
    """₵ ₲: the line 91 right of the middle of the back
    (at 700) and the top terminal's end (at 1380) (copied: ₵ 758-822, 94
    right of C's; ₲ 778-842, 89 right of G's)"""
    m = round((l + r) / 2) + 91
    return 64, [(m - 32, -180, m + 32, 1640)]


def guarani_line(l, r, bar):
    """₲: cent_line's line, but clear of G's crossbar: its right edge
    40 short of the bar's left end (read at 620), where cent_line's
    offset ran it into the bar (the Italic's 660-724 on a bar from 681, the
    Bold Italic's 720-807 on one from 760; the designer, 2026-12-02). l, r
    as cent_line's, read for the line's height only."""
    right = round(bar) - 40
    return 64, [(right - 64, -180, right, 1640)]


def colon_slashes(l, r):
    """₡: the Regular's slashes, shifted -35 left so both slashes clear C's
    14.9 deg beak and bottom-left node cleanly (2026-12-12)"""
    m = round((l + r) / 2) - 35
    return 64, [((m - 86, -150), (m + 254, 1610)), ((m + 214, -150), (m + 554, 1610))]


def won_bars(l, r):
    """₩: the bars on W's ink, 24 past each side (the Regular's 48 past in
    all; the designer, 2026-12-01: "follow the ink"; copied: 20-1807, its
    advance's length set 4 past the ink on the left and 54 on the right)"""
    return 64, [(round(l) - 24, 528, round(r) + 24, 592), (round(l) - 24, 842, round(r) + 24, 906)]


def dong_line(l, r):
    """₫: the line from the bowl's back (đ's ink) to 7 past the foot's end
    at the baseline (copied: 120-940, 8 inside the bowl; the designer,
    2026-12-01: from the bowl's edge)"""
    return 64, [(round(l), -330, round(r) + 7, -266)]


def bitcoin_stubs(r):
    """₿: the Regular's stubs (64 across, 176 apart), 60 clear of B's stem
    (read at 1300) (the Regular's numbers, sloped: 538 on a stem ending at
    478; an own recipe of 2026-11-12, the stubs outside the B, was
    withdrawn on the review of 2026-11-14)"""
    s = round(r) + 60
    return 64, [(s, 1300, s + 64, 1634), (s + 240, 1300, s + 304, 1634),
                (s, -200, s + 64, 120), (s + 240, -200, s + 304, 120)]


# ₾: the Regular's (data_regular.lari) on the Italic's C and L
# (NO_TRANSPLANT), the advance C's: its ink is C's (167-1505, C 166-1509)
ITALIC_RECIPES = {# ɤ: the italic's own cursive horns, crossing into a loop (2026-12-26), upright here
                  "ɤ": rams_horn([((280, 460), (267, 533), (249, 601)), ((228, 677), (186, 796), (152, 796)), ((93, 796), (72, 687), (71, 579)),
                                    (-21, 595), ((-24, 694), (-38, 917), (139, 917)), ((267, 917), (306, 745), (332, 646)),
                                    ((353, 565), (360, 501), (366, 415)), ((407, 472), (457, 574), (460, 642)), ((460, 665), (458, 691), (448, 728)),
                                    ((433, 783), (419, 794), (410, 829)), ((398, 874), (408, 917), (480, 917)), ((557, 917), (588, 873), (596, 843)),
                                    ((650, 644), (479, 433), (378, 327))],
                                 (378, 327), (278, 330), (322, 255), (0.12, -0.35), 787, (424, 150), (285, -16), (160, 140), (94, 46, 46)),
                  "₾": ("attach", "space", lari(64, 1435)),
                  # enlarged plainly: the Regular's bands say how its own were finished
                  "Ә": ("enlarge", "ǝ", ("o", "O")),
                  "ә.sc": ("enlarge", "ǝ", ("o", "o.sc")),
                  "Ɩ": ("enlarge", "ɩ", ("o", "O")),
                  "Ɣ": ("enlarge", "ɣ", ("o", "O", -500, 1434, {"top": 1434})),
                  "₮": ("lines", "T", Lines("T", ((600, 0, 0), (600, 0, 1)), tugrik_bars)),
                  "₸": ("lines", "T", Lines("T", ((1425, 0, 0), (1425, -1, 1)), tenge_line)),
                  "₵": ("lines", "C", Lines("C", ((700, 0, 0), (1380, -1, 1)), cent_line)),
                  "₲": ("lines", "G", Lines("G", ((700, 0, 0), (1380, -1, 1), (620, -1, 0)), guarani_line)),
                  "₡": ("lines", "C", Lines("C", ((700, 0, 0), (1380, -1, 1)), colon_slashes)),
                  "₩": ("lines", "W", Lines("W", ((None, 0, 0), (None, 0, 1)), won_bars)),
                  "₫": ("lines", "dcroat", Lines("dcroat", ((None, 0, 0), (20, -1, 1)), dong_line, frame="x")),
                  "₿": ("lines", "B", Lines("B", ((1300, 0, 1),), bitcoin_stubs)),
                  "л.loclBGR": ("turn", "v", "x"),  # the rounded form ʌ had
                  # ɴ: n.sc's ink fitted from its vertex, 25 below the line
                  # (21 at ɴ's size), so its feet stand on it (from 0 they
                  # stood 23 above, 2026-11-05)
                  "ɴ": ("enlarge", "n.sc", ("o.sc", "o", -21, 884, "i.sc", "n")),
                  # ȼ.sc: c.sc at its capital's weight (as_capitals) is about
                  # 40 wider; at 0.8 of its box the slash's top met the
                  # terminal in a notch, at 0.78 it stands where it stood
                  "ȼ.sc": ("slash", "c.sc", ("s", "box", 0.25, -90, 0.78, 1130)),
                  # ɏ: the bar standing out on both sides, as on the left (the
                  # italic y's right arm is its ink's edge: the bar stopped there; the designer, 2026-12-21)
                  "ɏ": ("bar", "y", ("x", None, "all", (168, 168))),
                  # ᵶ: the tilde's right end, tapered (2026-11-09), stopped
                  # just short of the spine, a sliver of white between them
                  # (a notch once emboldened), and its left end touched the
                  # spine; both 60 longer they stand clear, visible, not in
                  # the stem (chosen 2026-11-09 from drafts at 0-80)
                  "ɫ": ("midtilde", "l", ("x", None, None, 60)),
                  "ᵱ": ("midtilde", "p", ("x", "desc", None, 30, 30)),  # the T12 60 split, the tilde centred on the stem (designer 2026-12-15)
                  # ᵵ: the Regular's 40 more on the left end only (T12) set the tilde
                  # left of the slanted stem; split (designer 2026-12-15)
                  "ᵵ": ("midtilde", "t", ("x", None, None, 20, 20)),
                  "ᵶ": ("midtilde", "z", ("x", None, None, 60, 60)),
                  "ɡ": ("alias", "g", None), "ɥ": ("turn", "h", "x"),
                  # ⱳ.sc: w.sc (made of v.sc as W of V) with Ⱳ's curl at
                  # the small caps' 0.725, the cut between the middle serif
                  # and the right one (all of it); enlarged from that Ⱳ, its
                  # narrow diagonals thinned by the stem's amount (0.84 of
                  # its kind)
                  "ⱳ.sc": ("attach", "w.sc", Stroke("w.sc", 600, hook_w_arm_sc, at2=650, frame="s")),
                  # ǥ: the single-storey g's bar across its stem below the
                  # baseline, above the hook, as in DejaVu (the roman's
                  # height crossed the tail, easy to miss)
                  "ǥ": ("bar", "g", ("x", -130, "all", (200, 70))),
                  # ɉ: the bar centred on the stem, widened to match T12 Regular/Bold
                  # (was 92 a side before T12 lengthened Regular ɉ to 190, 2026-12-11)
                  "ɉ": ("bar", "j", ("x", None, "all", (150, 150))),
                  # ɟ: the bar centred on dotless j's stem (the Regular's
                  # fixed-x lines stood 281 left and 75 right on the Italic's ȷ;
                  # centred here, 178 each side, 56 thick; 2026-12-04)
                  "ɟ": ("bar", "uni0237", ("x", 442, "all", (178, 178), 56)),
                  # ᵽ: the bar centred over the foot serif, not the stem
                  # (the serif stands out further right: centred on the
                  # stem, 167 | 168, the bar sat 17 units left of the
                  # serif's centre, "longer to the left", the designer
                  # 2026-11-26); the Bold Italic follows
                  # f's hook brought down onto the x-height, on a foot serif
                  # (fishhook; as the Regular's, 2026-11-04)
                  "ɾ": ("fishhook", "f", ("r", (213, 0, 493, 50))),
                  # ɦ.sc: Ɦ made small, H's stems brought to h.sc's (by o.sc's
                  # round alone they came out 152 against h.sc's 194)
                  "ɦ.sc": ("enlarge", "uniA7AA", ("O", "o.sc", "H", "h.sc")),
                  # ɲ.sc: Ɲ made small likewise (2026-11-30, no longer
                  # FontForge's draft, which closed its hook); by o.sc alone
                  # its right stem came out 106 against n.sc's 146. H, not N:
                  # derive.enlarge reads the first stem, N's thin one (77)
                  # against n.sc's heavy one (160)
                  "ɲ.sc": ("enlarge", "uni019D", ("O", "o.sc", "H", "h.sc")),
                  "ɸ": ("stem", "o", None),  # o with a stem as heavy as l's through it
                  "ɯ": ("turn", "m", "x"),  # the turned m it is named after
                  # ɯ with its last stem running down into ɥ's descender
                  # (recipe_bands.Graft, 2026-11-30: both stems read, ɥ's
                  # scaled to ɯ's, 149 at the cut; copied, unscaled, it
                  # widened 145 -> 156 downwards, its left edge 15 out; the
                  # second cut 10 clear of the stem's right edge: at 1368,
                  # copied, it trimmed the stem 11 units from 300 to 600)
                  "ɰ": ("attach", "uni026F", Graft("uni026F", "uni0265", 300, -100, clip=300, pick=-2, edge=True,
                                                   cuts=((-86, -BIG, BIG, 300), (88, -BIG, BIG, 600)), advance=264)),
                  # the italic r turned (as Charis's), not the roman's drawn ɹ:
                  # its stem as light as the other italic stems
                  "ɹ": ("turn", "r", "x"),
                  # ɹ's stem to ascender height, l's on it above the cut
                  # (recipe_bands.Graft, 2026-11-30: the designer chose l's
                  # stem as wide as ɹ's at the cut over l's own width; ɹ's
                  # stem is a wedge, 142 at the cut against l's 167; at the
                  # copied +253 the ascender stood 11 and 14 out, the Bold
                  # Italic's, emboldened from it, 40 out and 10 in). Trimmed
                  # on the right, not scaled: scaled, l's serif came 55
                  # shorter and r_hook's bracket no longer met its edge
                  "ɺ": ("attach", "uni0279", Graft("uni0279", "l", 850, 900, clip=850, above=True, scale="trim",
                                                   cuts=((-BIG, 850, BIG, BIG),))),
                  # the clicks are letters: a sloped bar (the Italic's | is upright)
                  "ǀ": ("attach", "_clickbar", ("x", [(-BIG, -BIG, BIG, 0)], [])),
                  "ǁ": ("attach", "_clickbar", Twice(CLICK_GAP)),
                  "ǂ": ("attach", "_clickbar", ("x", [(-BIG, -BIG, BIG, 0)],
                                                [("rect", (56, 560, 456, 612), (0, 0), (1, 1, 0, 0)),
                                                 ("rect", (56, 820, 456, 872), (0, 0), (1, 1, 0, 0))], 512)),
                  # the rhotic hook rising from the bowl's right side (at that height;
                  # ɝ lowered 690 -> 605 on 2026-12-11 so it emerges from the upper-right
                  # cheek instead of floating off the top)
                  "ɚ": ("rhotic", "ə", 500), "ɝ": ("rhotic", "ɜ", 605),
                  # the italic ? (its stroke curls at the foot) turning down
                  # into a stem (ITALIC_GLOTTAL): ʕ ʡ ʢ follow
                  "ʔ": ("glottal", "question", None),
                  # ʔ made small (ITALIC_GLOTTAL_SMALL)
                  "ɂ": ("glottal", "ʔ", ITALIC_GLOTTAL_SMALL),
                  # ɜ closed on the left by the left half of o
                  "ɞ": ("attach", "ɜ", ("x", [(-BIG, 600, 400, BIG), (-BIG, -BIG, 400, 300)],
                                        [("o", (-BIG, -BIG, 440, BIG), (0, 0), (1, 1, -20, 0))])),
                  # c's bottom stroke runs on into a loop, an upright tail
                  # through it; s's turns down at the left and hooks right
                  "ɕ": ("attach", "c", c_curl("Italic")),
                  # z's bottom stroke runs on (its rising end cut away), thinning
                  # into a small loop at its end, an upright tail down through
                  # the loop's left side (as the Regular's)
                  "ʑ": ("attach", "z", ring_curl("z", 81, 92, 375, 295, 150, -200, 48, 76, [(0, 220), (150, 400)])),
                  # z's bottom stroke, where it turns up, turns down instead into a
                  # stem that hooks to the right (as the Regular's and Charis's ʐ),
                  # the stem 110 as tuned (0.85 of the weighted n), run up
                  # into the stroke so the inner corner is the two edges meeting
                  "ʐ": ("attach", "z", Stroke("z", 600, hook_z, across=True, pick=0, frame="x")),
                  # ⱬ: the tail at the right end of z's bottom stroke (the designer,
                  # 2026-12-21), where it starts to turn up (its underside 66 at 600)
                  # (below the baseline with its bracket, as ⱨ's, cut 3 under it: the
                  # serif's flat underside it runs out into stood 8 out of z's, a
                  # crumb; above it a box on its right edge (the recipe frame 136
                  # right of the font's unslanted one), up into the rising stroke)
                  "ⱬ": ("attach", "z", ("x", [], [("uni0446.sc", (-BIG, -BIG, BIG, -3), (1048, 0), (1, 1, 600, 0)),
                                                  ("rect", (684, -10, 744, 70), (0, 0), (1, 1, 0, 0))])),
                  # ʂ (T12, 2026-11-29, as the Regular's and Charis's): s's bottom
                  # stroke, where it runs level, turns down at the left into an
                  # upright stem below the baseline that hooks to the right, as
                  # ʐ's (its stem and hook); it ran on to the left and hooked
                  # down and round, out past s on the left. Its start on s's
                  # stroke at the cut (-15..23): 30, the hairline scale making it 38
                  # (36 stood 46, a step on both edges, the designer)
                  "ʂ": ("attach", "s", Stroke("s", 435, hook_s, across=True, pick=0, frame="x")),
                  # the stroke across the tail higher, where the tail is
                  # ʝ (2026-12-09, the designer: as the capital): j's stem at its full
                  # width into Ʝ's loop below the baseline, the stroke across it
                  "ʝ": ("attach", "j", Run("j", -4, run_j_loop_low, frame="c")),
                  # l on a straight stem to the baseline, Old Standard's ʒ beside
                  # it (as the Regular's): its entry stroke cut, its top bar
                  # run on to the stem, its diagonal and bowl clear of it
                  # (the stem's box and the cut are l's stem edges, read by
                  # recipe_bands.Lezh since 2026-11-30: the copied 163-304 went stale
                  # when step C reweighted l, the stem 13 in below 600, a kink)
                  "ɮ": ("attach", "l", Lezh(ZH_BACK)),
                  # the stem rising through the top serif and curling over to the left
                  # (the stem read: recipe_bands.Stroke, family 6)
                  **{ch: ("curl", base, Stroke(base, 1280, hook_stem_top, pick=0))
                     for ch, base in (("Ɓ", "B"), ("Ɗ", "D"), ("Ƥ", "P"))},
                  # the arm or stem itself curling over at the top (its serif
                  # cut away), at its own weight
                  # Ƙ Ƴ Ʋ: curls 1.25 times what they were, as large as Ƈ Ɠ's
                  # (their balls growing with them; 2026-11-08)
                  # Ƙ's dir 48, not 51: the arm's own angle in the upright
                  # frame, it broke into the curl by 7.8 degrees (2026-11-22)
                  # 2026-12-08: cut at 1210, not 1250 (the arm's edge turns up into
                  # the serif from 1241: a step of 20 degrees where the curl began),
                  # (the Bold Italic cuts at 1130)
                  "Ƙ": ("curl", "K", ("c", [(850, 1210, BIG, BIG)],
                                      {"at": ("y", 1210, "last"), "dir": 48, "turn": "cw", "r": (140, 120),
                                       "sweep": 210, "ball": None, "t": (89, 45)})),
                  "Ʋ": ("curl", "U", ("c", [(930, 1200, BIG, BIG)],
                                      {"at": ("y", 1200, "last"), "dir": 90, "turn": "ccw", "r": (175, 150),
                                       "sweep": 200, "ball": None, "t": (64, 40)})),
                  "Ƴ": ("attach", "Y", Stroke("Y", 1000, hook_y_arm, at2=1100)),
                  "ƴ": ("curl", "y", ("x", [(700, 820, BIG, BIG)],
                                      {"at": ("y", 820, "last"), "dir": 89.2, "turn": "cw", "r": (135, 130),
                                       "sweep": 190, "ball": None, "t": (116, 40), "lead": 0})),
                  # p's stem (its entry stroke cut away) rising and curling over
                  "ƥ": ("attach", "p", Stroke("p", 450, partial(retroflex_didot_italic, y_cut=650, top=1309, entry=True), pick=0, frame="x")),
                  "ɓ": ("attach", "b", Stroke("b", 1000, partial(retroflex_didot_italic, y_cut=1000, top=1512), pick=0, frame="x")),
                  "ɗ": ("attach", "d", Stroke("d", 1000, partial(retroflex_didot_italic, y_cut=1000, top=1512), pick=0, frame="x")),
                  # the bar's left end (its serif cut away) curling down; the curl
                  # leaves the bar where it is as thin as the curl (it flares
                  # toward the serif), so they meet without a ledge
                  # (its ball less than the case's 86: that nearly filled the
                  # curl, its small cap's draft closed to a slit)
                  # the bar run on 220 units left at the curl's weight first: it
                  # stood 197 against the right arm's 648 (the T's own 377;
                  # 2026-11-06: short against the other styles'; at 0.8
                  # of it, as the Regular's 0.85, too long), now about 0.65
                  "Ƭ": ("attach", "T", Stroke("T", 460, bar_t_left, across=True)),
                  "ƭ.sc": ("attach", "t.sc", Stroke("t.sc", 350, bar_t_left_sc, across=True, frame="s")),
                  # the top hairline rising from where its ball was into a hook
                  # to the right (as Charis and Libertinus)
                  "ƈ": ("attach", "c", Stroke("c", 515, hook_c_top, across=True, frame="x")),
                  # b's stem without its flag serif, the bar its top run on to
                  # the right
                  # (150: b's stem's left edge since step C, 2026-11-26; at 173
                  # the cut shaved 23 off the stem, faired down to 750)
                  "ƃ": ("attach", "b", Run("b", 1300, partial(run_b_bar, beak=topbar_beak))),
                  "ƌ": ("attach", "d", Run("d", 1300, partial(run_d_bar, beak=topbar_beak))),
                  # λ whole, a bar drawn across its upper stroke (the Regular's,
                  # transplanted, cut the arch off the long stroke)
                  "ƛ": ("attach", "lambda", ("x", [], [("line", ((130, 1010), (610, 1285), 46), (0, 0), (1, 1, 0, 0))])),
                  # C's spur likewise (as Ɠ). Ƈ Ɠ: the cut and the spur 140 to
                  # the right with the terminals of C and G since phase 6's
                  # step B (2026-11-17); where they stood, the spur rose off
                  # the arc and left the wider terminal a stub beside it.
                  # ƈ.sc ɠ.sc are drafted from these (SC_DRAFTED)
                  "Ƈ": ("attach", "C", Stroke("C", 1330, spur_terminal)),
                  # G's spur rising above the cap height into a hook to the right
                  # (as Charis and Libertinus), not curling back over the bowl
                  "Ɠ": ("attach", "G", Stroke("G", 1330, spur_terminal_g)),
                  "ɠ.sc": ("attach", "g.sc", Stroke("g.sc", 1000, spur_terminal_g_sc, frame="s")),
                  # 𐞔 (2026-12-18, designer): rising hook on Italic 𐞒 (u10792) in
                  # the unslanted frame, matching Regular/Bold Option C and BI ɠ.sc
                  "𐞔": ("attach", "u10792", ("x", [(435, 1132, BIG, BIG)], [
                      ("poly", [(415, 1100), (504, 1100), (504, 1178), (472, 1178),
                                ((472, 1146), (448, 1144), (415, 1149))],
                       (0, 0), (1, 1, 0, 0)),
                      ("curl", {"at": ("pt", 488, 1178, 32), "dir": 90, "turn": "cw",
                                "r": (70, 62), "sweep": 205, "ball": 38, "t": (32, 26), "lead": 4},
                       (0, 0), (1, 1, 0, 0)),
                  ], 702)),
                  # Ɲ (T12, 2026-11-29, as the Regular's): the thin left stem
                  # (its foot serif cut away) running down into a curl at its
                  # own weight, the Regular's (170, 330) at the Italic's
                  # scale, no ball; it ran 200 below the line into a small hook
                  "Ɲ": ("attach", "N", Stroke("N", 300, hook_n_stem, pick=0)),
                  # (the ball half the stem, flush with the curl's end, as Ɽ's)
                  "Ʈ": ("attach", "T", Stroke("T", 200, partial(retroflex_didot_italic, y_cut=150, cut_l=-10000, cut_r=10000, depth=402, sx=1.0), pick=0, frame="c")),
                  # the stem (below its swell, without the exit stroke) going on
                  # below the baseline and curling right, as ɭ ɽ ʈ (the bowl kept
                  # joined)
                  # ɖ ɳ ɧ: the leg's outer edge tapered into the thinner tail
                  # (derive's "taper" piece, 2026-11-22), where the flat cuts
                  # left a 32-39 unit ledge; ɖ's cut raised to the taper's top
                  # (an even downstroke instead was tried: heavier than ɭ ɳ,
                  # a larger curl, 74 wider)
                  "ɖ": ("attach", "d", Stroke("d", 260, partial(retroflex_didot_italic, y_cut=260, cut_l=-100, cut_r=130), pick=1, frame="x")),
                  # ɭ ʈ ɻ Ʈ Ɽ ʈ.sc ɽ.sc (2026-12-12): unified with ɖ / ɳ on the
                  # continuous left-tapering Didot retroflex hook
                  "ɭ": ("attach", "l", Stroke("l", 350, partial(retroflex_didot_italic, y_cut=305, cut_l=-10000, cut_r=95, y_exit_hi=600), pick=0, frame="x")),
                  # the tail on the stem (its foot serif cut away), as ɽ's
                  "Ɽ": ("attach", "R", Stroke("R", 200, partial(retroflex_didot_italic, y_cut=150, cut_l=-10000, cut_r=10000, cut_right=407, depth=402, sx=1.0), pick=0, frame="c")),
                  "ɳ": ("attach", "n", Stroke("n", 440, partial(retroflex_didot_italic, y_cut=440, cut_l=-140, cut_r=140), pick=1, frame="x")),
                  # Phase 11 retroflex hooks (2026-12-18): ᶏ stays in KEPT_SLOPED
                  # (two-storey, distinct from ᶐ); ᶐ ᶑ prolong the right stem via
                  # retroflex_didot_italic; ᶖ ᶙ attach to the right end of their
                  # curved foot; ᶕ exits ə's crossing stroke; ᶗ drops from ɔ's left;
                  # all tails use the smooth Didot teardrop polygon (y_bot=-402).
                  "ᶑ": ("attach", "uni0257", Stroke("uni0257", 260, partial(retroflex_didot_italic, y_cut=260, cut_l=-100, cut_r=130), pick=1, frame="x")),
                  "ᶒ": ("attach", "e", Stroke("e", 435, retroflex_tail_stroke("right", 435, 280, w_stem=92, rx_in=72, ry_in=68, y_bot=-402, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶓ": ("attach", "uni025B", Stroke("uni025B", 505, retroflex_tail_stroke("right", 505, 280, w_stem=92, rx_in=72, ry_in=68, y_bot=-402, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶔ": ("attach", "uni025C", Stroke("uni025C", 310, retroflex_tail_stroke("left", 310, 280, w_stem=92, rx_in=78, ry_in=68, y_bot=-402, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶕ": ("attach", "uni0259", retroflex_tail(670, 401.5, 49, "right", w_stem=92, rx_in=112, ry_in=82, y_bot=-402, hook_depth=275, sx=0.68)),
                  "ᶖ": ("attach", "i", Stroke("i", 425, retroflex_tail_stroke("right", 425, 360, w_stem=92, rx_in=62, ry_in=64, y_bot=-402, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶗ": ("attach", "uni0254", ("x", [], [("poly", didot_retroflex_poly(148, 240, 180, 0, 402, sx=0.68), (0, 0), (1, 1, 0, 0))])),
                  "ᶘ": ("attach", "uni0283", Stroke("uni0283", 245, retroflex_tail_stroke("left", 245, -150, w_stem=92, rx_in=74, ry_in=66, y_bot=-820, hook_depth=240, sx=0.66), across=True, pick=0, frame="x")),
                  "ᶙ": ("attach", "u", Stroke("u", 945, retroflex_tail_stroke("right", 945, 360, w_stem=92, rx_in=62, ry_in=64, y_bot=-402, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶚ": ("attach", "uni0292", Stroke("uni0292", 440, retroflex_tail_stroke("left", 440, 0, w_stem=92, rx_in=78, ry_in=68, y_bot=-830, hook_depth=255, sx=0.68), across=True, pick=0, frame="x")),
                  # Phase 11 palatal hooks (2026-12-18): left-curling Didot
                  # teardrop harmonized with retroflex hooks (w_stem=92,
                  # sx=0.68, y_bot=-402). ᶪ ᶵ rebuild automatically as superiors.
                  "ᶀ": ("attach", "b", ("x", [], [("poly", didot_palatal_poly(737, 829, 200, 0, 402, sx=0.68), (0, 0), (1, 1, 0, 0))])),
                  "ᶁ": ("attach", "d", Stroke("d", 925, palatal_tail_stroke(925, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶂ": ("attach", "f", palatal_tail(605, 24, 48, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68, x_from=240)),
                  "ᶃ": ("attach", "g", palatal_tail(1085, 24, 48, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68, x_from=760)),
                  "ᶄ": ("attach", "k", Stroke("k", 780, palatal_tail_stroke(780, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶅ": ("attach", "l", Stroke("l", 395, palatal_tail_stroke(395, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶆ": ("attach", "m", Stroke("m", 1490, palatal_tail_stroke(1490, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶇ": ("attach", "n", Stroke("n", 995, palatal_tail_stroke(995, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶈ": ("attach", "p", ("x", [], [("poly", didot_palatal_poly(905, 997, 320, 0, 330, sx=0.62), (0, 0), (1, 1, 0, 0))])),
                  "ᶉ": ("attach", "r", palatal_tail(405, 24, 48, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68, x_from=330)),
                  "ᶊ": ("attach", "s", ("x", [], [("poly", didot_palatal_poly(641, 733, 200, 0, 402, sx=0.68), (0, 0), (1, 1, 0, 0))])),
                  "ᶋ": ("attach", "uni0283", palatal_tail(835, 24, 48, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68, x_from=470)),
                  "ƫ": ("attach", "t", Stroke("t", 410, palatal_tail_stroke(410, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶌ": ("attach", "v", palatal_tail(540, 12, 44, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68, x_from=470)),
                  "ᶍ": ("attach", "x", Stroke("x", 868, palatal_tail_stroke(868, 360, w_stem=92, rx_in=60, ry_in=60, y_bot=-402, hook_depth=310, sx=0.68), across=True, pick=0, frame="x")),
                  "ᶎ": ("attach", "z", ("x", [], [("poly", didot_palatal_poly(623, 715, 110, 0, 402, sx=0.68), (0, 0), (1, 1, 0, 0))])),
                  "Ᶎ": ("attach", "Z", ("c", [], [("poly", didot_palatal_poly(1101, 1213, 120, 0, 402, sx=0.76), (0, 0), (1, 1, 0, 0))])),
                  "ᶎ.sc": ("attach", "z.sc", ("s", [], [("poly", didot_palatal_poly(795, 893, 100, 0, 402, sx=0.70), (0, 0), (1, 1, 0, 0))])),
                  # Phase 11 IPA Extensions (2026-12-18): built on Italic's own bases
                  # in the unslanted frame; ʇ Ʇ ʇ.sc ʖ ʚ run directly via turn/mirror.
                  "ʠ": ("attach", "q", ("x", [],
                                        [("uni0257", (655, 840, BIG, BIG), (837, 0), (1, 1, 828, 0)),
                                         ("rect", (663, 600, 828, 860), (0, 0), (1, 1, 0, 0))], 1118)),
                  "ɼ": ("attach", "r", ("x", [(-BIG, -BIG, BIG, 350)],
                                        [("p", (-BIG, -BIG, BIG, -50), (252.5, 0), (1, 1, 265.5, 0)),
                                         ("poly", [(265.8, -100), (428.2, -100), (433.0, 355), (266.8, 355)],
                                          (0, 0), (1, 1, 0, 0))])),
                  "ɿ": ("attach", "p", ("x", [(-BIG, -100, BIG, BIG)],
                                        [("rect", (252, -150, 421, 318), (0, 0), (1, 1, 0, 0)),
                                         ("f", (-BIG, 920, BIG, BIG), (307, 1512), (-1, 1, 252, 884))], 620)),
                  "ʅ": ("attach", "uni0283", ("x", [(-BIG, -BIG, BIG, BIG)],
                                              [("uni0283", (-BIG, 884, BIG, BIG), (325, 1512), (-1, 1, 440, 884)),
                                               ("uni0283", (-BIG, -BIG, BIG, 280), (312, 0), (-1, 1, 440, 0))], 960)),
                  "ʗ": ("attach", "c", ("x", [(-BIG, -BIG, BIG, 470)],
                                        [("c", (-BIG, -BIG, BIG, 472), (0, 0), (1, 1, 0, -447)),
                                         ("rect", (98.2, 20, 269.5, 474), (0, 0), (1, 1, 0, 0))])),
                  "ɷ": ("attach", "omega", ("x", [(-BIG, 440, 500, BIG), (900, 440, BIG, BIG), (-BIG, 600, BIG, BIG)],
                                            [("poly", didot_omega_cap(107.8, 255.3, 1132.4, 1281.6, 440, 884, 48),
                                              (0, 0), (1, 1, 0, 0))], 1336)),
                  "ʆ": ("attach", "uni0283", Stroke("uni0283", 80, didot_esh_curl_stroke(y_join=80, **ESH_CURL["Italic"]), pick=0, frame="x")),
                  # Ȥ ȥ ȿ ɀ Ɋ ɋ (2026-12-22)
                  **hook_swash_recipes("Italic"),
                  "ɋ": ("attach", "q", Stroke("q", 20, partial(q_tail, y_cut=80, depth=402, rsb=14), frame="x")),
                  "Ɋ": ("hookcap", "q", hooked_q("Italic", "O", 50, 14)),
                  "ɋ.sc": ("hookcap", "q", hooked_q("Italic", "o.sc", 90, 14)),
                  **mark_recipes("Italic"),  # ẜ ẝ ẚ ⱺ ⱴ (2026-12-22)
                  **hwair_recipes("Italic"),  # ȸ ȹ ƕ Ƕ Ⱶ ⱶ Ɒ and small caps (2026-12-22)
                  **old_letter_recipes("Italic"),  # Ȝ ȝ Ƿ ƿ ⱷ ⱸ and small caps (2026-12-22)
                  **last_b_recipes("Italic"),  # Ƅ ƅ Ƣ ƣ ƪ ƺ ƾ and small caps (2026-12-22)
                  **welsh_recipes("Italic"),  # Ỻ ỻ Ỽ ỽ Ỿ ỿ and small caps (2026-12-22)
                  **swash_cap_recipes("Italic"),  # Ȿ Ɀ Ɱ ƞ Ƞ and small caps (2026-12-22)
                  # ȡ ȴ ȵ ȶ (2026-12-22): the Regular's loop on the style's own stems
                  **{ch: ("attach", base, Stroke(base, y, didot_foot_curl_stroke(
                      y_cut=y, y_left=yl, foot=0, **foot_curl("Italic", ch)),
                      pick=-2, at2=yl, frame="x"))
                     for ch, base, y, yl in (("ȡ", "d", 300, None), ("ȴ", "l", 291, None), ("ȵ", "n", 165, 285), ("ȶ", "t", 299, None))},
                  "ʓ": ("attach", "uni0292", ("x", [(-BIG, -470, 445, 80)],
                                              [("curl", {"at": ("pt", 445, -422, 74), "dir": 180, "turn": "cw",
                                                         "r": (165, 135), "sweep": 185, "ball": 0, "t": (105, 52)},
                                                (0, 0), (1, 1, 0, 0)),
                                               ("curl", {"at": ("pt", 445, -152, 52), "dir": 0, "turn": "cw",
                                                         "r": (330, 410), "sweep": 88, "ball": 0, "t": (105, 52), "lead": 10},
                                                (0, 0), (1, 1, 0, 0))])),
                  "ʮ": ("attach", "uni0265", Stroke("uni0265", 470, fishhook_leg(412, 470, 884, sx=0.80), pick=0, at2=390, frame="x")),
                  "ʯ": ("attach", "ʮ", Stroke("uni02AE", -200, tail_on_stem(-166, -50, -220, 391, 1260, sx=0.90), frame="x")),
                  "ʬ": ("attach", "w", ("x", [(-BIG, -BIG, BIG, BIG)],
                                        [("uni02B7", (-BIG, -BIG, BIG, BIG), (27, 651), (1.18, 1.18, 70, 0)),
                                         ("uni02B7", (-BIG, -BIG, BIG, BIG), (27, 1167), (1.18, 1.18, 70, 1434))], 1013)),
                  "ʭ": ("attach", "H", ("c", [(-BIG, -BIG, BIG, BIG)],
                                        [("rect", (70, 342, 890, 434), (0, 0), (1, 1, 0, 0)),
                                         ("rect", (70, 0, 180, 346), (0, 0), (1, 1, 0, 0)),
                                         ("rect", (780, 0, 890, 346), (0, 0), (1, 1, 0, 0)),
                                         ("rect", (70, 1342, 890, 1434), (0, 0), (1, 1, 0, 0)),
                                         ("rect", (70, 1000, 180, 1346), (0, 0), (1, 1, 0, 0)),
                                         ("rect", (780, 1000, 890, 1346), (0, 0), (1, 1, 0, 0))], 960)),
                  "ʣ": ("attach", "d", ("x", [(985, 185, BIG, 340)],
                                        [("z", (305, -BIG, BIG, BIG), (124, 0), (1, 1, 959, 0)),
                                         ("z", (-BIG, 110, 310, BIG), (124, 0), (1, 1, 959, 0))], 1685)),
                  "ʤ": ("attach", "d", ("x", [(1005, 210, BIG, 340)],
                                        [("uni0292", (-BIG, -BIG, BIG, BIG), (230, 0), (1, 1, 990, 0))], 1705)),
                  "ʥ": ("attach", "d", ("x", [(985, 185, BIG, 340)],
                                        [("uni0291", (305, -BIG, BIG, BIG), (124, 0), (1, 1, 959, 0)),
                                         ("uni0291", (-BIG, 110, 310, BIG), (124, 0), (1, 1, 959, 0))], 1725)),
                  "ʦ": ("attach", "t", ("x", [(465, 185, BIG, 340)],
                                        [("s", (-BIG, -BIG, BIG, BIG), (115, 0), (1, 1, 470, 0))], 1185)),
                  # uni0283 has not yet received ITALIC_SIDEBEARINGS (-215) here, so its stem is at 370
                  "ʧ": ("attach", "t", ("x", [(500, 180, BIG, 340)],
                                        [("uni0283", (-BIG, -BIG, BIG, BIG), (370, 0), (1, 1, 475, 0)),
                                         ("rect", (350, 810, 560, 860), (0, 0), (1, 1, 0, 0))], 960)),
                  "ʨ": ("attach", "t", ("x", [(505, 220, BIG, 340)],
                                        [("uni0255", (-BIG, -BIG, BIG, BIG), (160, 0), (1, 1, 485, 0))], 1135)),
                  "ʩ": ("attach", "f", ("x", [],
                                        [("eng", (268, -BIG, BIG, BIG), (268, 0), (1, 1, 610, 0)),
                                         ("eng", (-BIG, -BIG, 272, 500), (268, 0), (1, 1, 610, 0)),
                                         ("rect", (420, 810, 660, 860), (0, 0), (1, 1, 0, 0))], 1320)),
                  "ʪ": ("attach", "l", ("x", [(455, 185, BIG, 340)],
                                        [("s", (-BIG, -BIG, BIG, BIG), (115, 0), (1, 1, 460, 0))], 1175)),
                  "ʫ": ("attach", "l", ("x", [(455, 185, BIG, 340)],
                                        [("z", (305, -BIG, BIG, BIG), (124, 0), (1, 1, 425, 0)),
                                         ("z", (-BIG, 110, 310, BIG), (124, 0), (1, 1, 425, 0))], 1150)),
                  # ᵫ (2026-12-20; the designer: e meeting u's stem, no stray
                  # curve of u below it): the stem from the crotch rightwards cut
                  # below e's bar (heel and exit), every cut edge inside e's ink,
                  # u's bowl running into e's, e's left side on the stem's (nearer,
                  # it stood as a bump on the stem's left side)
                  "ᵫ": ("attach", "u", ("x", [(780, -BIG, BIG, 430), (750, -BIG, BIG, 265)],
                                        [("e", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 630, 0))], 630 + 780)),
                  # ᵺ (2026-12-21): t and h as t_h sets them, without its arch; t's
                  # crossbar run on into h's stem; one slash from left of t's foot
                  # through h's stem, cut level at h's top line
                  "ᵺ": ("attach", "t", ("x", [],
                                        [("h", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 532, 0)),
                                         ("rect", (340, 806, 560, 861), (0, 0), (1, 1, 0, 0)),
                                         ("poly", [(-32, -80), (944, 1495), (1008, 1495), (32, -80)], (0, 0), (1, 1, 0, 0))],
                                        532 + 1016)),
                  # Phase 11 Spacing Modifier Letters (2026-12-19): built on Italic's own unslanted marks
                  **spacing_mod_mark_recipes(bold=False),
                  **spacing_mod_geometric(bold=False),
                  # Phase 11 Modifier Tone Letters (2026-12-19): Chinese/Chinantec/exclam
                  # sheared about XH/2; dotted/left-stem tone bars ꜈-꜖ inherit sloped(0) like ˥-˩
                  **modifier_tone_mark_recipes(bold=False, italic=True),
                  **modifier_tone_geometric(bold=False, include_tone_bars=False),
                  **latin_ext_g_recipes(bold=False, italic=True),
                  "𝼉": ("attach", "uni01AD", Stroke("uni01AD", 350, partial(retroflex_didot_italic, y_cut=305, cut_l=-10000, cut_r=95, y_exit_hi=600), pick=0, frame="x")),
                  "ɽ": ("attach", "r", Tail("r", 100, 100, (), **LOWER_TAIL)),
                  # ɽ.sc ʈ.sc: the tail on the stem (its foot serif cut away),
                  # at the small caps' depth (-360, matching Regular & Bold)
                  "ɽ.sc": ("attach", "r.sc", Stroke("r.sc", 150, partial(retroflex_didot_italic, y_cut=120, cut_l=-10000, cut_r=10000, cut_right=350, depth=360, sx=0.86), pick=0, frame="s")),
                  "ʈ.sc": ("attach", "t.sc", Stroke("t.sc", 150, partial(retroflex_didot_italic, y_cut=120, cut_l=-10000, cut_r=10000, depth=360, sx=0.86), pick=0, frame="s")),
                  # ɻ: ɹ's stem run on below the baseline with the unified Didot retroflex hook
                  "ɻ": ("attach", "uni0279", Stroke("uni0279", 250, partial(retroflex_didot_italic, y_cut=250, cut_l=-80, cut_r=85, y_exit_lo=200, y_exit_hi=450), pick=1, frame="x")),
                  # the last stem or leg running on below the baseline (the
                  # exit stroke cut away) and curling to the left: Tail bands
                  # (recipe_bands, family 2, 2026-11-29), the leg's centre and
                  # width read where the line starts, above the cut (at the
                  # cut н's leg already turns into its exit stroke); the cut
                  # boxes from that centre; the line leaning on as the leg
                  # does (lean, per letter); the curls by size
                  "ң": ("attach", "uni043D", Tail("uni043D", 260, 250, ((-102.5, -BIG, BIG, 250), (147.5, -BIG, BIG, 450)),
                                                   pick=1, **LOWER_DESC)),
                  # (ҷ drawn since 2026-12-28: cut like this it read as у, тоҷик
                  # as тоуик; ч whole now, the curl hung under its foot)
                  "ҷ": ("attach", "uni0447", Tail("uni0447", 260, 250, ((-81.5, -BIG, BIG, 250), (188.5, -BIG, BIG, 450)),
                                                   pick=1, **LOWER_DESC)),
                  "қ": ("attach", "uni043A", Tail("uni043A", 250, 250, ((-90, -BIG, BIG, 200), (170, -BIG, BIG, 450)),
                                                   pick=1, lean=5, **LOWER_DESC)),
                  # ⱨ ⱪ (the designer, 2026-12-21: straight, as the Regular's, not
                  # palatal hooks): the letter whole, a straight tail as the
                  # small-cap ц's (ц's curls) hung under the leg's exit stroke
                  # (hung_tail: from the curve's bottom, h 695 k 600 in the font,
                  # its right edge 816 702 (the recipe frame 136 right of the
                  # font's unslanted one); tip width and depth the small cap's)
                  "ⱨ": ("attach", "h", ("x", [], hung_tail(831, -15, 952, 46, -318))),
                  "ⱪ": ("attach", "k", ("x", [], hung_tail(736, -15, 838, 46, -318))),
                  # (ж 41 left of Old Standard's: mirror_zhe)
                  # җ: ж's right leg is a diagonal that bends towards its foot;
                  # cut where it still runs straight (320) and carried on at its
                  # own slope (read 80 higher), the curl heading as the line.
                  # Cut at 200 on a straight line leaning 12, the bend met it
                  # with a corner of 11-17 degrees on the inner edge, rounded
                  # into a pinch of 6-8 units (ITALIC_CORNERS, ITALIC_RUNS,
                  # gone with it; the designer, 2026-11-29: "the kink on the
                  # cut needs to get better"). The line runs on up into the
                  # bar (430): begun at the cut, ж's leg above it, curving
                  # 3 units off the line, read to stem_joins as a stem
                  # retreating under a serif, and the bar's underside was
                  # redrawn as an 85-unit fillet (the designer: "the
                  # horizontal bar should not thicken towards the right end")
                  "җ": ("attach", "uni0436", Tail("uni0436", 320, 430, ((-88, -BIG, BIG, 320), (262, -BIG, BIG, 450)),
                                                   pick=2, lean="leg", **{**LOWER_DESC, "r": (100, 90), "dir": "line"})),
                  # the capitals as the lowercase: the leg's exit stroke cut
                  # away, a descender in its place (not Ц's tail under it)
                  "Қ": ("attach", "uni041A", Tail("uni041A", 250, 250, ((-107, -BIG, BIG, 200), (213, -BIG, BIG, 450)),
                                                   pick=1, frame="c", lean=7, **CAP_DESC)),
                  "Җ": ("attach", "uni0416", Tail("uni0416", 250, 250, ((-117, -BIG, BIG, 200), (223, -BIG, BIG, 450)),
                                                   pick=3, frame="c", lean=7, **CAP_DESC)),
                  # ҳ: x's thin diagonal run on, no stem to read (its numbers)
                  "ҳ": ("attach", "uni0445", ("x", [(560, -BIG, BIG, 150), (900, -BIG, BIG, 350)],
                                              descender(612, 155, 810, -150, 58, 303, (90, 80), 34, on=4))),
                  # ȷ's descender on the last stem, as ɲ has it on the first: it
                  # thins as the italic stems do (cut in where the stem is as
                  # wide as ɲ's, below its swell; the exit stroke cleared)
                  # ɧ (2026-12-13, the designer): ɦ's leg run on into the
                  # retroflex hook mirrored to curl left (ȷ's descender
                  # before); ɦ's hooked top, as Charis and Libertinus have it
                  # in every style. Cut at 440, where the leg has come down
                  # from its shoulder: below it the leg runs straight and parallel to
                  # the left stem (0.27-0.29 against 0.27), above it eases
                  # into the shoulder as h's (ITALIC_JOINS' band)
                  "ɧ": ("attach", "uni0266", Stroke("uni0266", 440, partial(retroflex_didot_italic, mirror=True, y_cut=440, cut_l=-140, cut_r=140), pick=1, frame="x")),
                  # ɱ ɲ (2026-12-13, the designer): ɧ's hook, the retroflex
                  # hook mirrored, on m's last leg (cut where ɧ's is) and on
                  # n's first stem (straight: cut lower, nothing on its right)
                  "ɱ": ("attach", "m", Stroke("m", 440, partial(retroflex_didot_italic, mirror=True, y_cut=440, cut_l=-140, cut_r=140), pick=-1, frame="x")),
                  "ɲ": ("attach", "n", Stroke("n", 300, partial(retroflex_didot_italic, mirror=True, y_cut=300, cut_l=-140, cut_r=10000, cut_right=140), pick=0, frame="x")),
                  # F's stem (its foot serif cut away) tapering into the hook
                  "Ƒ": ("attach", "F", ("c", [(-BIG, -BIG, BIG, 150)],
                                        [("poly", [(310, 150), (477, 150), (477, -150), (357, -150)], (0, 0), (1, 1, 0, 0)),
                                         ("curl", {"at": ("pt", 417, -150, 120), "dir": 270, "turn": "cw",
                                                   "r": (130, 110), "sweep": 170, "ball": 58, "t": (120, 45)},
                                          (0, 0), (1, 1, 0, 0))])),
                  # B's stem running on down (its foot serif cut away) to a serif of its own
                  "Ꞵ": ("attach", "B", Run("B", 200, run_b_serif, frame="c")),
                  # Ʝ (T12, 2026-11-29, the Regular's one stroke): J's stem at its
                  # full width into a loop on its left about the size of J's
                  # hook, on over and down across the stem as a straight
                  # stroke tapering to the baseline; the Regular's numbers at
                  # the Italic's stem (607-787 upright, 0.865 of the Regular's),
                  # the baseline kept. It was J run down into a curl, crossed
                  "Ʝ": ("attach", "J", Run("J", 450, run_j_loop, frame="c")),
                  # ɟ's stem (its entry stroke cut away) rising and curling over like f's
                  # (its bar centred on the stem)
                  "ʄ": ("attach", "uni025F", Run("uni025F", 400, run_dotless_j_hook)),
                  # u's last stem curling over to the left at the top
                  "ʋ": ("curl", "u", ("x", [(700, 700, BIG, BIG)],
                                      {"at": ("y", 700, "last"), "dir": 90, "turn": "ccw", "r": (120, 110),
                                       "sweep": 200, "ball": None, "t": (120, 42), "edges": True})),
                  "ʈ": ("attach", "t", Stroke("t", 350, partial(retroflex_didot_italic, y_cut=305, cut_l=-10000, cut_r=95, y_exit_hi=600), pick=0, frame="x")),
                  # the left stem curling over to the left, as on Ɓ; W's right arm to the right
                  "Ɦ": ("curl", "H", Stroke("H", 1280, hook_stem_top_whole, pick=0)),
                  # w's hairline arm (its ball cut away) rising straight to the
                  # x-height and curling over (the Regular's curl, carried
                  # across, left slivers beside the diagonal)
                  "ⱳ": ("attach", "w", ("x", [(1000, 645, BIG, BIG)],
                                        [("line", ((1289, 620), (1287, 770), 54), (0, 0), (1, 1, 0, 0)),
                                         ("curl", {"at": ("pt", 1287, 770, 54), "dir": 92, "turn": "cw",
                                                   "r": (105, 95), "sweep": 200, "ball": None, "t": (54, 36),
                                                   "lead": 6}, (0, 0), (1, 1, 0, 0))])),
                  # W's last arm cut below its flare into the serif
                  # (redraw_w) and run on straight (its centre 1386.5 at
                  # 900, 1414.5 at 1000; 77 across) to 1150, where the
                  # curl leaves it at its own slant: cut at 1150, the
                  # flare's upright bend stayed under the curl, a bump on
                  # its outer edge (2026-11-03)
                  "Ⱳ": ("attach", "W", Stroke("W", 900, hook_w_arm, at2=1000)),
                  # v on a stem under its round bottom
                  "ү": ("descend", "v", ("x", "p")),
                  # Serbian and Macedonian italic (locl SRB, MKD; the
                  # Regular's are its plain letters, ITALIC_LOCL): б leaning
                  # back is Old Standard's д, ∂; д is g; ѓ is ī with the
                  # acute over its bar, as Charis and Libertinus stack them
                  # (serbian_gje: the acute added once the letters are
                  # spaced; 2026-11-08)
                  "б.loclSRB": ("alias", "uni0434", None),
                  "д.loclSRB": ("alias", "g", None),
                  "ѓ.loclSRB": ("alias", "imacron", None),
                  # Bulgarian: the italic's own и п т ц ш щ have the shapes
                  # the upright takes from Latin (u n m)
                  "и.loclBGR": ("alias", "uni0438", None),
                  "п.loclBGR": ("alias", "uni043F", None),
                  "т.loclBGR": ("alias", "uni0442", None),
                  "ц.loclBGR": ("alias", "uni0446", None),
                  "ш.loclBGR": ("alias", "uni0448", None),
                  "щ.loclBGR": ("alias", "uni0449", None),
                  # hist: the upright's swash under Ц ц Щ щ (Theano's,
                  # scripts/tse_spur.py); the italic's own already drop
                  # straight, its hist forms are the plain letters
                  "Ц.hist": ("alias", "uni0426", None),
                  "Щ.hist": ("alias", "uni0429", None),
                  "ц.hist": ("alias", "uni0446", None),
                  "щ.hist": ("alias", "uni0449", None),
                  "ц.sc.hist": ("alias", "uni0446.sc", None),
                  "щ.sc.hist": ("alias", "uni0449.sc", None),
                  "ц.loclBGR.hist": ("alias", "uni0446", None),
                  "щ.loclBGR.hist": ("alias", "uni0449", None),
                  "г.loclBGR": ("alias", "uni0433", None),  # the cursive г is ƨ already
                  # ascenders: ь's entry curl and stem top cut where its stem
                  # is as wide as b's (600), b's stem and flag on it (b's
                  # bowl clipped; ь and ъ are redrawn whole after the recipes
                  # by cyrillic_signs.py, this one only their frame's); ю's
                  # first and ж's middle stem take l's ascender, as light as
                  # theirs (recipe_bands.Graft, 2026-11-30, as ɺ: l at its own
                  # size on the stem's left edge, trimmed to its width at the
                  # cut; the copied +122 and +553 set l's 167 on stems of 139
                  # and 141, the ascenders widening up from the cut)
                  "ь.loclBGR": ("attach", "uni044C", ("x", [(-BIG, 600, BIG, BIG), (-BIG, 520, 200, BIG)],
                                                       [("b", (-BIG, 595, 320, BIG), (0, 0), (1, 1, 107, 0))])),
                  "ю.loclBGR": ("attach", "uni044E", Graft("uni044E", "l", 650, 1000, clip=645, pick=1, above=True, scale="trim",
                                                             cuts=((-BIG, 650, 116, BIG), (-BIG, 540, -124, BIG)))),
                  # ж: l's ascender on the stem (ж's own left half is the
                  # right c mirrored, 41 left of Old Standard's: mirror_zhe;
                  # 2026-11-08)
                  "ж.loclBGR": ("attach", "uni0436", Graft("uni0436", "l", 800, 1000, clip=790, pick=2, above=True, scale="trim",
                                                             cuts=((-147, 800, 153, BIG),))),
                  # в: as the Regular's (2026-12-17, variant C), in the
                  # unslanted frame: a round loop of one stroke, rising from
                  # the stem's middle (235.5) at 1153.5 on an ellipse (242,
                  # 293), the Italic's stem weight up and down (144.2: 170
                  # at this glyph's scale, 1.18), hairline across (37: 47 at
                  # 1.27), all round to its floor (inner 884; top 1470); the
                  # loop's floor and the bowl's top leave the stem at one
                  # point: one hairline 837-884 (b's bowl top, 47) from the
                  # stem to the top of b's inner bowl curve (574, 837),
                  # tangent to it and to the loop's floor; b's arch and its
                  # root cut away, the counter's wall straight on the stem's
                  # line (320.5, just inside b's edge) down to 294.1, then one arc (r 337) into b's
                  # inner curve at (397.4, 80), tangent where it turns 39.5
                  # degrees: b's long gentle curve there drifted 23 off the
                  # straight wall (stem_lines' bend)
                  "в.loclBGR": ("attach", "b", ("x", [(-BIG, 1153.5, BIG, BIG), (320.5, 80, 574, 1153.5)],
                                                [("curl", {"at": ("pt", 235.5, 1153.5, 144.2), "dir": 90,
                                                           "turn": "cw", "r": (242, 293), "sweep": 270,
                                                           "ball": "end", "t": (144.2, 37)},
                                                  (0, 0), (1, 1, 0, 0)),
                                                 ("line", ((235.5, 860.5), (574, 860.5), 37),
                                                  (0, 0), (1, 1, 0, 0)),
                                                 ("poly", [(300, 294.1), (320.5, 294.1),
                                                           ((320.5, 216.0), (347.71, 140.28), (397.36, 80)),
                                                           (397.36, 70), (330, 70), (290, 200)],
                                                  (0, 0), (1, 1, 0, 0))])),
                  # ъ (its stem a cursive diagonal): the ь above with ъ's
                  # wave arm raised to the ascender, left of the stem
                  "ъ.loclBGR": ("attach", "ь.loclBGR", ("x", [], [("uni044A", (-BIG, 620, 300, BIG), (300, 884),
                                                                    (1, 1, 270, 1434))])),
                  # г is ī, the bar free above ı as Charis and Libertinus
                  # draw it (2026-11-08; ū's first stem with its
                  # bar, srb_ge, kept too little of the bar to read)
                  "г.loclSRB": ("alias", "imacron", None),
                  # п and т are и and ш with the bar free above them, as
                  # Charis and Libertinus draw them (serbian_bars; Old
                  # Standard's own, afii10831/2, had it fused onto the
                  # stems: 2026-11-08)
                  "п.loclSRB": ("alias", "uni0438", None),
                  "т.loclSRB": ("alias", "uni0448", None)}
# Old Standard's own localized forms taken as they are (none now)
OS_LOCL = {}
# Old Standard letters drawn off their base: {glyph: (base, dx)}, the outline
# moved by dx (Old Standard's units) and the anchors taken from the base's.
# Į stood 84 right of its I at the same advance (160 in the Italic: bounds
# 131..1097 against -29..923), the only precomposed letter so (swept
# 2026-11-13); kern_clear then gave it about +200 before every ascender
OS_SHIFT = {"Iogonek": ("I", -84)}

# the Regular's short fs (calt before a mark f's hook meets; draft_ligatures
# SHORT_F) are the italic f and ff: their hook clears the marks
# (2026-11-14). Made a component of the letter, which it then follows
# ɛ: the italics keep the alias of their ε (the Regular's and the Bold's are
# drawn on c, 2026-12-06, the designer; without it Old Standard's ɛ comes in)
ITALIC_ALIASES = {"f.short": "f", "ff.short": "ff", "uni025B": "epsilon"}

# aliases of a plain letter in the Regular that the Italic makes itself
ITALIC_LOCL = {"uni0433.loclSRB", "uni0434.loclSRB", "uni0453.loclSRB",
               "uni0438.loclBGR", "uni043F.loclBGR", "uni0442.loclBGR", "uni0448.loclBGR"}

# Old Standard leans Λ and Δ about 30 and 34 degrees (A 18.5): their right
# leg drawn as an upright stroke slanted, the left one flatter still, a
# right-angled triangle where the references' lean as their A (2026-11-08)
LEAN_AS = {"Lambda": "A", "Deltagreek": "A"}
# Old Standard's Ʒ stands on the baseline, the Regular's, Charis's and
# Libertinus's bowl hangs below it (T12, the designer 2026-11-29): the part
# under the diagonal moved down along it (make_italic.lower_along: cut
# height, depth, upright frame): Ƹ and ǯ's Ǯ follow
LOWER_ALONG = {"uni01B7": (850, 240)}

# e s looser than in any reference; the accented forms alike (the designer,
# 2026-12-25, proofs/2026-12/italic-en-nd-na-es-2026-12-25.pdf)
E_BEFORE_S = {(e, s): -20
              for e in ("e", "eacute", "ebreve", "ecaron", "ecircumflex", "edieresis", "edotaccent", "egrave", "emacron",
                        "eogonek", "uni0205", "uni0207", "uni0229", "uni1E15", "uni1E17", "uni1E19", "uni1E1B", "uni1E1D",
                        "uni1EB9", "uni1EBB", "uni1EBD", "uni1EBF", "uni1EC1", "uni1EC3", "uni1EC5", "uni1EC7")
              for s in ("s", "sacute", "scaron", "scedilla", "scircumflex", "scommaaccent", "uni1E61", "uni1E63",
                        "uni1E65", "uni1E67", "uni1E69")}
# the Italic's own kerning, over the Latin pairs computed from the Regular's
# (italic_kerning.py) and the Regular's others; the reviewed exceptions
# (docs/claude/spacing.md, "What stays a hand exception"): f, its top
# hanging over, closer to the letters with a stem
ITALIC_KERNING = {
    # ɣ has v's straight arms, not the italic v's round ones it is grouped with: its own
    # pairs, just inside the references' range (italic_kerning.outside, 2026-12-26)
    ("uni0263", "public.kern2.c"): -50,
    ("uni0263", "public.kern2.egrave"): -50,
    ("uni0263", "public.kern2.a"): -33,
    ("uni0263", "public.kern2.comma"): -58,
    ("public.kern1.k", "uni0263"): 31,
    ("public.kern1.A", "uni0263"): 8,
    ("public.kern1.Y", "uni0263"): -93,
    # 4 5 (the designer, 2026-12-25, proofs/2026-12/oldstyle-four-five-2026-12-25.pdf): the
    # 4's bar all but touched the 5. No more than 70: from about 100 on a PDF reader takes the
    # gap for a space (14 50, tests/test_text_extraction.py); the rest is in the figures' sides
    ("fouroldstyle", "fiveoldstyle"): 70,
    # old-style figures side by side (the designer, 2026-12-27, proofs/2026-12/figure-pairs-trial-2026-12-27.pdf)
    ("oneoldstyle", "fouroldstyle"): 60, ("oneoldstyle", "fiveoldstyle"): 20,
    ("twooldstyle", "fouroldstyle"): 25, ("threeoldstyle", "fouroldstyle"): 65,
    ("threeoldstyle", "fiveoldstyle"): 25, ("fouroldstyle", "oneoldstyle"): 20,
    ("fouroldstyle", "twooldstyle"): 10, ("fouroldstyle", "threeoldstyle"): 30,
    ("fouroldstyle", "fouroldstyle"): 70, ("fiveoldstyle", "fouroldstyle"): 50,
    ("fiveoldstyle", "fiveoldstyle"): 20, ("sixoldstyle", "zerooldstyle"): 20,
    ("sixoldstyle", "fouroldstyle"): 10, ("sixoldstyle", "eightoldstyle"): 10,
    ("nineoldstyle", "fouroldstyle"): 40,
    # the Regular's own, not needed here
    ("fouroldstyle", "nineoldstyle"): 0, ("nineoldstyle", "oneoldstyle"): 0,
    ("oneoldstyle", "oneoldstyle"): 0, ("oneoldstyle", "twooldstyle"): 0,
    ("threeoldstyle", "oneoldstyle"): 0, ("threeoldstyle", "twooldstyle"): 0,
    ("zerooldstyle", "oneoldstyle"): 0,
    # beside the signs' new sides (2026-12-25, proofs/2026-12/signs-spacing-trial-2026-12-25.pdf):
    # the pairs the shift would set tighter than any reference (spacing_audit.py) keep their room
    ("public.kern1.Sigma", "endash"): 60,
    ("public.kern1.Sigma", "emdash"): 75,
    ("public.kern1.kappa", "endash"): 60,
    ("public.kern1.kappa", "emdash"): 75,
    ("public.kern1.eta", "endash"): 60,
    ("public.kern1.eta", "emdash"): 75,
    ("public.kern1.C", "endash"): 60,
    ("public.kern1.C", "emdash"): 75,
    ("public.kern1.hyphen", "sevenoldstyle"): 80,
    ("quotedblleft", "sevenoldstyle"): 65,
    ("quoteleft", "sevenoldstyle"): 40,
    ("quotedblleft", "fiveoldstyle"): 30,
    ("questiondown", "nineoldstyle"): 45,
    ("questiondown", "sixoldstyle"): 25,
    ("backslash", "fiveoldstyle"): 65,
    # the slash all but touched the hook; no more than 90 (a PDF reader takes a kern from about 100 on for a space)
    ("slash", "uni0283"): 90,
    ("slash", "uni0282"): 90,
    ("slash", "uni0284"): 90,
    # what the lowercase's sides leave tight (2026-12-23, proofs/2026-12/lowercase-pairs-trial-2026-12-23.pdf)
    ("u", "s"): 26, ("l", "s"): 22, ("n", "t"): 20,
    **E_BEFORE_S,
    # as it was: the Regular's moved for its capitals' new sides (2026-12-23)
    ("public.kern1.S", "public.kern2.Y"): 0,
    # after the lowercase's new sides (2026-12-23): just inside the references' range
    ("public.kern1.V", "ae"): -166, ("public.kern1.F", "uni018C"): -118,
    # as they were: the Regular's moved for its own new sides
    ("public.kern1.A", "public.kern2.c"): -35, ("public.kern1.uni0430", "public.kern2.uni0442"): -68,
    # capitals beside a hyphen (2026-12-23): just inside the references' range (sign_pairs.py); 0: not the Regular's
    **beside_hyphen({
        "-J": -62, "-S": -23, "-X": -83, "-Z": -46, "-Σ": -99, "-Ђ": -106, "-Ћ": -106, "-Ч": -61,
        "-Э": -70, "-Я": -81, "B-": 31, "Z-": -94, "Δ-": -122, "Λ-": -66, "Φ-": -73, "Ђ-": -63,
        "Ћ-": -66, "Ф-": -73, "Ц-": -84, "Щ-": -86, "Ґ-": 0, "Q-": -47, "-Ж": -55,
    }),
    # the case hyphen (2026-12-25) is kerned as the hyphen, but before Υ it meets
    # the curl the plain one passes under: unkerned
    **beside_case_hyphen({"-Υ": 0}),
    # quotes and hyphens (2026-12-22): the median of the reference italics, the
    # Italic's and the Bold Italic's together; the rule sets A” plain by its sign
    ("public.kern1.quoteleft", "public.kern2.A"): -101, ("public.kern1.A", "public.kern2.quoteright"): -119,
    # (the flat hyphen, 2026-12-23: looser before T V W Y, its bar fills the width the wave only reached at its ends)
    ("public.kern1.T", "public.kern2.hyphen"): -126, ("public.kern1.V", "public.kern2.hyphen"): -112,
    ("public.kern1.W", "public.kern2.hyphen"): -70, ("public.kern1.Y", "public.kern2.hyphen"): -121,
    ("public.kern1.hyphen", "public.kern2.T"): 30, ("public.kern1.hyphen", "public.kern2.V"): 0,
    ("public.kern1.hyphen", "public.kern2.Y"): -93,
    # Cyrillic and Greek capitals beside a hyphen, as their Latin twins T Y V
    # (Ъ, in Т's group, as before: its bar overhangs less; Ћ Ђ above)
    ("public.kern1.hyphen", "uni042A"): -45,
    # (Г Γ have none: into the references' range)
    ("public.kern1.uni0423", "public.kern2.hyphen"): -121, ("public.kern1.Upsilon", "public.kern2.hyphen"): -121,
    ("public.kern1.hyphen", "public.kern2.uni040E"): -87, ("public.kern1.hyphen", "public.kern2.Upsilon"): -36,
    ("public.kern1.uni0474", "public.kern2.hyphen"): -112, ("public.kern1.hyphen", "public.kern2.uni0474"): 0,
    ("public.kern1.uni0413", "public.kern2.hyphen"): -84, ("public.kern1.Gamma", "public.kern2.hyphen"): -45,
    # W e, Y e 30 tighter than their group (the designer, 2026-12-20, after
    # e was slanted 3 degrees more: its top stands further from the arms);
    # kern_clear loosens any whose mark would meet
    # (the e's in the round group, public.kern2.c, then in egrave's: marks above)
    **{(left, n): v
       for names, values in ((("e", "eacute", "uni0229", "uni1E15", "uni1E17", "uni1E1B", "uni1EB9", "uni1EBB",
                               "uni1EBD", "uni1EBF", "uni1EC1", "uni1EC3", "uni1EC5", "uni1EC7", "uni0205",
                               "uni0207", "uni1E19", "uni1E1D"),
                              (("public.kern1.W", -170), ("public.kern1.Y", -234))),
                             (("egrave", "ecircumflex", "edieresis", "emacron", "ebreve", "edotaccent", "ecaron"),
                              (("public.kern1.W", -66), ("public.kern1.Y", -198))))
       for left, v in values for n in names},
    # ƒ a/c/g/q/s: the Italic's cursive ƒ keeps its hanging tail and needs its
    # own kerning after the upright ƒ was loosened for its new upright tail
    # (2026-12-08 / 2026-12-12); g stays at -186 (0.014 inside refs)
    ("florin", "public.kern2.a"): -220,
    ("florin", "public.kern2.c"): -220,
    ("florin", "public.kern2.g"): -186,
    ("florin", "q"): -220,
    ("florin", "s"): -220,
    # ƴ: its hook sets its right side; the diagonal under it stood far
    # from a, o, e (kerned until the hook comes near a's terminal)
    ("uni01B4", "public.kern2.a"): -120,
    ("uni01B4", "public.kern2.agrave"): -120,
    ("uni01B4", "public.kern2.c"): -120,
    ("uni01B4", "public.kern2.egrave"): -120,
    ("f", "public.kern2.i"): -60, ("f", "public.kern2.u"): -60, ("f", "m"): -60, ("f", "p"): -60, ("f", "r"): -60,
    # K y slightly tighter ("Kyoto", review of 2026-11-11): unkerned in the
    # Regular, so the rule cannot give it; to be set on a sheet with K v K w
    ("public.kern1.K", "public.kern2.y"): -30,
    # 7 1: the Regular's -50 (2026-11-14, figure kerns) came to -47 by the
    # rule, tighter than the five reference italics (share 1.10 against
    # 1.17-1.91; -10 still 0.006 tight); -5 sets it inside. 2 before . ,:
    # the rule stops at the Regular's -35 (no tightening), 0.002 looser
    # than the references' range
    ("seven", "one"): -5,
    ("two", "public.kern2.comma"): -85,
    # [j (j {j looser: j's ball tucks under the bracket's foot, near on
    # the diagonal though 56 units clear across, so kern_clear leaves it
    # (chosen +60 of +20..+80 on
    # proofs/2026-11/italic-bracket-j-candidates-2026-11-13.pdf, 2026-11-13;
    # the Bold Italic takes it scaled)
    **{(o, "public.kern2.j"): 60 for o in ("parenleft", "bracketleft", "braceleft")},
    # Greek (Old Standard's letters) against Greek references, as the
    # Italic's Latin sets them (scripts/quality/greek_pairs.py)
    ("public.kern1.eta", "public.kern2.nu"): 86,  # ην
    ("public.kern1.eta", "public.kern2.rho"): 82,  # ηρ
    ("public.kern1.theta", "public.kern2.nu"): 71,  # θν
    ("public.kern1.alpha", "public.kern2.delta"): -70,  # αθ
    ("public.kern1.alpha", "delta"): 0,  # αδ (tight at the cut of 2026-10-21, as in the Bold Italic)
    ("public.kern1.alpha", "public.kern2.xi"): -73,  # αξ
    ("public.kern1.alpha", "public.kern2.zeta"): -79,  # αζ
    ("public.kern1.alpha", "public.kern2.sigma1"): -91,  # ας
    ("public.kern1.tau", "public.kern2.etatonos"): -110,  # τη
    ("public.kern1.sigma", "public.kern2.upsilon"): -120,  # συ
    ("public.kern1.sigma", "public.kern2.etatonos"): -124,  # ση
    ("public.kern1.sigma", "public.kern2.kappa"): -127,  # σκ
    ("public.kern1.Kappa", "public.kern2.alphatonos"): -175,  # Κα
    ("public.kern1.lambda", "public.kern2.epsilontonos"): 15,  # λε (the Regular's -57)
    # where Charis and Libertinus agree against the Italic (tests/test_greek_pairs.py)
    ("public.kern1.sigma", "public.kern2.mugreek"): -22,  # σμ (-21 until 2026-11-20: t's bar centred moved the style's Latin offset, σμ stood 0.151 outside the references)
    ("public.kern1.rho", "public.kern2.gamma"): 32,  # ργ
    # Cyrillic against Cyrillic references, as the Italic's Latin sets them
    # (greek_pairs.py --script cyrillic): the Regular's pairs were made for
    # the upright д л ѵ, the italic's round д and hooked л stood crowded
    ("public.kern1.uni0420", "public.kern2.uni0434"): -94,  # Рд (the Regular's -192)
    ("public.kern1.uni0423", "public.kern2.uni0434"): -130,  # Уд (-352)
    ("public.kern1.uni0490", "public.kern2.uni0434"): -72,  # Ґд (-342)
    ("public.kern1.uni0490", "public.kern2.uni0443"): -168,  # Ґу (-348)
    ("public.kern1.uni0433", "public.kern2.uni043B"): -72,  # гл (-156)
    ("public.kern1.uni0430", "public.kern2.uni0475"): -32,  # аѵ (-124)
    # after the capitals' new sides (2026-12-23): back inside the references' range
    ("public.kern1.F", "public.kern2.comma"): -185,  # F,
    ("public.kern1.F", "public.kern2.A"): -138,  # FA
    ("public.kern1.P", "public.kern2.V"): 4,  # PW
    ("public.kern1.P", "public.kern2.a"): -52,  # Pæ
    ("public.kern1.V", "public.kern2.a"): -151,  # Va
    ("public.kern1.V", "public.kern2.v"): -28,  # Vv
    ("public.kern1.V", "public.kern2.y"): -58,  # Vy
    ("public.kern1.V", "public.kern2.agrave"): -109,  # Và
    ("public.kern1.V", "public.kern2.egrave"): -141,  # Vè
    ("public.kern1.W", "public.kern2.AE"): -365,  # WÆ
    ("public.kern1.A", "public.kern2.hyphen"): -25,  # A-
    ("public.kern1.hyphen", "public.kern2.C"): -37,  # -C
    ("public.kern1.F", "public.kern2.hyphen"): -45,  # F-
    ("public.kern1.O", "public.kern2.hyphen"): -47,  # O-
    ("public.kern1.hyphen", "public.kern2.O"): -41,  # -O
    ("public.kern1.hyphen", "public.kern2.U"): -39,  # -U
    ("uni0414", "public.kern2.hyphen"): -53,  # Д-
    ("public.kern1.hyphen", "public.kern2.uni0417"): -35,  # -З
    ("public.kern1.hyphen", "public.kern2.uni0409"): -39,  # -Л
    ("public.kern1.hyphen", "public.kern2.uni0404"): -37,  # -С
    ("public.kern1.hyphen", "public.kern2.uni0424"): -45,  # -Ф
    ("public.kern1.uni042D", "public.kern2.hyphen"): -53,  # Э-
    ("public.kern1.uni0404", "public.kern2.hyphen"): -39,  # Є-
    ("public.kern1.Theta", "public.kern2.hyphen"): -49,  # Θ-
    ("public.kern1.hyphen", "public.kern2.Theta"): -41,  # -Θ
    ("public.kern1.hyphen", "public.kern2.Lambda"): -31,  # -Λ
    ("public.kern1.hyphen", "public.kern2.Phi"): -45,  # -Φ
    ("public.kern1.hyphen", "public.kern2.Psi"): -51,  # -Ψ
    # the German closing quote after A and L stood wide in every style (the designer,
    # 2026-12-26, proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); А Α take A's (kern_twins.py)
    ("public.kern1.A", "public.kern2.quoteleft"): -236, ("public.kern1.L", "public.kern2.quoteleft"): -175,
    ("Lcaron", "public.kern2.quoteleft"): 205,  # its top reaches the quote
    # Greek after χ and ζ: every kern stood tighter than the references set it, ζ's round and straight
    # neighbours alike (the designer, 2026-12-27, proofs/2026-12/reading-pairs-trial-2026-12-27.pdf)
    ("public.kern1.chi", "public.kern2.alphatonos"): -16, ("public.kern1.chi", "public.kern2.delta"): 0,
    ("public.kern1.chi", "public.kern2.epsilontonos"): -29, ("public.kern1.chi", "public.kern2.gamma"): -120,
    ("public.kern1.chi", "public.kern2.lambda"): -21, ("public.kern1.chi", "public.kern2.nu"): -59,
    ("public.kern1.chi", "public.kern2.omega"): -23, ("public.kern1.chi", "public.kern2.omicron"): -31,
    ("public.kern1.chi", "public.kern2.psi"): -37, ("public.kern1.zeta", "public.kern2.alphatonos"): -10,
    ("public.kern1.zeta", "public.kern2.chi"): -42, ("public.kern1.zeta", "public.kern2.delta"): 0,
    ("public.kern1.zeta", "public.kern2.etatonos"): 0, ("public.kern1.zeta", "public.kern2.gamma"): -16,
    ("public.kern1.zeta", "public.kern2.nu"): 0, ("public.kern1.zeta", "public.kern2.omega"): -6,
    ("public.kern1.zeta", "public.kern2.omicron"): 0, ("public.kern1.zeta", "public.kern2.psi"): 0,
    # Bulgarian л, whose serifs met or all but met the letter before it (Кл хл overlapped in the Bold)
    ("uni043B.loclBGR", "uni043B.loclBGR"): 52, ("uni0410", "uni043B.loclBGR"): 22,
    ("uni0425", "uni043B.loclBGR"): 20, ("uni0427", "uni043B.loclBGR"): 22,
}
# the Regular's pairs the Italic does without (the Latin ones the rule
# drops itself): Cyrillic pairs made for upright forms, in range unkerned
# in the Italic (ду уд уе ул уѫ ъу ѫб оѵ; greek_pairs.py --script cyrillic)
ITALIC_UNKERNED = {("uni0434", "public.kern2.uni0443"), ("public.kern1.uni0443", "public.kern2.uni0434"),
                   ("public.kern1.uni0443", "public.kern2.uni0435"), ("public.kern1.uni0443", "public.kern2.uni043B"),
                   ("public.kern1.uni0443", "public.kern2.uni046B"), ("public.kern1.uni044A", "public.kern2.uni0443"),
                   ("public.kern1.uni046B", "public.kern2.uni0431"), ("public.kern1.uni043E", "public.kern2.uni0475"),
                   # од юд рд, гл, тл: 29-57 tighter than any reference (2026-12-27)
                   ("public.kern1.uni043E", "public.kern2.uni0434"), ("public.kern1.uni0433", "public.kern2.uni043B"),
                   ("public.kern1.uni0442", "public.kern2.uni043B"),
                   # ΔΥ ΟΥ (and their small caps, copied from them): the
                   # Regular's -206 and -148 made for the upright Δ's open
                   # upper right; the italic Δ's right side is a sloped
                   # stem, Δ ran into Υ (Δ.sc into Υ.sc, the Bold Italic's
                   # overlapping), below every Greek reference; unkerned in
                   # range (greek_pairs refs, capitals and small caps,
                   # samples.pdf review 2026-11-04)
                   ("public.kern1.Deltagreek", "public.kern2.Upsilon"), ("public.kern1.Omicron", "public.kern2.Upsilon"),
                   # ΦΥ: as ΟΥ, made for the upright Υ: its hairline met Φ (2026-12-27)
                   ("Phi", "Upsilon"), ("Phi", "Upsilondieresis"), ("public.kern1.Phi", "public.kern2.Upsilon")}
# ß's left side looser: with the heavier stems it stood tight against the
# letter before it (measured, scripts/quality/colour.py)
# ʼ ʻ: the Regular's, sloped about half the x-height, stood far right for
# glyphs this high (ʼl touched): as far from l and i as ’ ‘, upright
# the derived letters whose hook, tail or curl set them otherwise beside
# their neighbours than the references set them against their base
# (scripts/quality/derived_spacing.py Italic, to the references' median;
# the Regular's are data_regular.SPACING): ɠ ʂ ʐ ʃ Ƭ ɻ ҷ қ Ƈ ң Ƴ ƭ ɮ ʄ Ƙ ɳ Ʋ ɱ ɧ Ҳ ʝ ɾ
ITALIC_SIDEBEARINGS = {"germandbls": (25, 0),
                        # ¼ ½ ¾ ⅐-⅞ stood out past their advance: , and . ran into them. 165 units
                        # before the comma, the references' middle (B, the designer, 2026-12-28,
                        # italic-fractions-trial-2026-12-28.pdf); ⅐, whose 7 leans away from it, as ⅛;
                        # ¼ ½ ¾ are drawn: their 224, 135, 224 are in their widths
                        "uni2150": (0, 131), "uni2151": (0, 149), "uni2152": (0, 167),
                        "onethird": (0, 149), "twothirds": (0, 186), "uni2155": (0, 153),
                        "uni2156": (0, 190), "uni2157": (0, 190), "uni2158": (0, 190),
                        "uni2159": (0, 174), "uni215A": (0, 211), "oneeighth": (0, 131),
                        "threeeighths": (0, 131), "fiveeighths": (0, 131), "seveneighths": (0, 131),
                       # Ҳ ҳ.sc: the Regular's, sloped (no recipe of their
                       # own, as қ Қ Җ ҳ have); as wide as the Italic's Х
                       # х.sc, the tail ending under the foot serif as the
                       # Regular's since 2026-12-16 (derive.tail_path)
                       "uni04B2": (0, 97), "uni04B3.sc": (0, 97),
                       # ǃ: the Regular's ! in it shifted 31 further left
                       # (2026-11-24) for the Regular's narrower new ! (its
                       # sides kept at 106); the Italic's own ! did not change:
                       # its ǃ keeps its sides (90 / -112, advance 522)
                       "uni01C3": (31, 31),
                       # ᵋ: the Regular's ɛ drawn on c, wider (2026-12-06),
                       # widened the Regular's ᵋ by 42; the italics keep
                       # their ε-shaped ɛ, and so their ᵋ its sides (156 / -97)
                       "uni1D4B": (0, -46),
                       "uni02BC": (-145, 145), "uni02BB": (-130, 130),
                       "uni0260": (0, -380), "uni0282": (-265, 0), "uni0290": (0, -275), "uni0283": (-215, -135),
                       "uni01AC": (5, 0), "uni027B": (0, -194), "uni0288": (0, -128), "uni04B7": (0, -145), "uni049B": (0, -125),
                       "uni0187": (0, -165), "uni04A3": (0, -145), "uni01B3": (0, -40), "uni01AD": (0, -105),
                       "uni026B": (60, 60),
                       "uni026E": (0, -85), "uni0284": (-130, 0), "uni0198": (0, -180), "uni0273": (0, -130),
                       "uni01B2": (0, -80), "uni0271": (0, -100), "uni0267": (0, -100),
                       "uni029D": (0, -55), "uni027E": (-90, 0),
                       # ɗ: the hook overhangs, the advance 32 past d's as in the
                       # Regular (Charis 35); set by the hook, ɗa stood 150 looser than da
                       "uni0257": (0, -119),
                       # ɦ.sc (from Ɦ): the least white before its hook as h.sc h.sc's
                       # (107; Ɦ's advance kept, it stood 145, the draft's -19)
                       "uni0266.sc": (-38, 0),
                       # Phase 11 retroflex hooks (2026-12-18): restore base
                       # advance widths (and uni0283/uni0257's own offsets)
                       "uni1D91": (0, -120),
                       "uni1D92": (0, -30), "uni1D93": (0, -75),
                       "uni1D95": (0, -290), "uni1D96": (0, -80),
                       "uni1D98": (-215, -135), "uni1D99": (0, -140),
                       # Phase 11 palatal hooks (2026-12-18): carry uni0283's offset
                       # and tighten ᶃ's excess right bearing
                       "uni1D83": (0, -180), "uni1D8B": (-215, -135),
                       # Phase 11 IPA Extensions (2026-12-18)
                       "uni027F": (200, 0), "uni0286": (-40, -40), "uni02AD": (0, 140), "uni02AE": (80, 0), "uni02AF": (80, -140),
                       # Phase 11 Latin Extended-G (2026-12-19)
                       "u1DF0B": (-215, -135), "u1DF0C": (-40, -40),
                       # ȡ ȴ ȵ ȶ: the loop as far from what follows as the Regular's (2026-12-22)
                       "uni0221": (0, 30), "uni0234": (0, 31), "uni0235": (0, -82), "uni0236": (0, 33),
                       # ɕ ʑ 𝼏: the ring redrawn (2026-12-22), the white after them as before
                       "uni0255": (0, -57), "uni0291": (0, -66), "u1DF0F": (0, -57)}
# the low quotes are the high one moved straight down (the Regular's
# offsets), and the high one is placed for its height, leaning right of its
# advance: at the baseline they stood right of the comma's place and
# overhung what follows, which kern_clear mended letter by letter. Each
# stands as the sign named here: its parts moved together until its left
# bearing is that sign's, the advance kept (the Bold Italic follows:
# make_bold's tx_offset)
ITALIC_STANDS_AS = {"quotesinglbase": "comma", "quotedblbase": "comma"}
# vertically offset punctuation & inferior/denominator composites that kept the
# Regular's 0-degree offsets (approved 2026-12-11, Option B at 15.2 deg,
# proofs/2026-12/italic-vertical-composites-2026-12-11.pdf):
# - ("stack", shift_x, extra_w): bottom stays near baseline shifted shift_x,
#   upper component leans right by dy*SLANT, advance widens by extra_w;
# - ("mid", factor): centered dot shifted right by dy*SLANT*factor;
# - ("dots", w_factor): multi-dot signs sheared by dy*SLANT, advance widened by
#   max_dy*SLANT*w_factor;
# - ("lower", factor): lowered superior figures (inferiors, .dnom) shifted left
#   by dy*SLANT*factor (0.72 centers H₂O / x₁₂ cleanly);
# - ("place", base, offset, ...): that base's components at these offsets;
# - ("tone", x, tone_x): a circumflex and the tone mark beside it, at these x.
# Bold Italic follows automatically via make_bold.tx_offset (divide is
# drawn there); divide & plusminus stay upright (0.0 deg) to match upright plus & minus.
ITALIC_SLANT_COMPOSITES = {
    "colon": ("stack", -20, 45),
    "semicolon": ("stack", -20, 45),
    "uni037E": ("stack", -20, 45),
    "periodcentered": ("mid", 0.55),
    **{n: ("dots", 0.55) for n in (
        "uni2056", "uni2058", "uni2059", "uni205A", "uni205B", "uni205D", "uni205E"
    )},
    **{f"{d}{sfx}": ("lower", 0.72)
       for d in ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
       for sfx in ("inferior", ".dnom")},
    # Catalan punt volat: ldot's dotaccent sits at y=716 (between the two l's),
    # so attach() grabs l's DotBelow (y=-20) instead of dotaccent's own slant
    # at y=1206 (leaving it colliding with the second l); Ldot's period is
    # lifted by +720 without slant shear.
    "ldot": ("shift", "dotaccent", -258),
    "Ldot": ("shift", "period", 68),
    # the Vietnamese tone beside its circumflex (2026-12-27, the slant had
    # carried it far right, ể nearly on a following b h l): 50 from it; the
    # small letters' pair 70 to the left, halfway to where it stood clear of
    # them, the capitals' and small caps' circumflex in the letter's middle
    # (proofs/2026-12/vietnamese-centring-trial-2026-12-27.pdf, the designer)
    "circumflex_acute": ("tone", -70, 314), "circumflex_grave": ("tone", -70, 204),
    "circumflex_hook": ("tone", -70, 315), "Circumflex_Acute": ("tone", 0, 466),
    "Circumflex_Grave": ("tone", 0, 418), "Circumflex_Hook": ("tone", 0, 416),
    # both dots over the bar's middle, 139 from it (2026-12-26, proofs/2026-12/signs-sides-trial-2026-12-26.pdf)
    "divide": ("place", "period", (334, 724), (334, 110)),
}
# the vertical caron of a SPECIAL composite (no anchor, so the rules cannot
# follow its letter): letter, the caron's offset from the right edge of the
# letter's ink and the composite's advance beyond that edge, as Old Standard's
# d had them (ink to 1048: caron 938, advance 1234). The letter moved with
# steps B and C, so these are kept as distances, not as places
ITALIC_VERTICAL_CARON = {"dcaron": ("d", -110, 186)}
# the caron of ť ľ clear of the stem, at the letters' final sides, their width kept
# (composites.place_carons) (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
ITALIC_CARON_CLEAR = {"tcaron": ("t", -173), "lcaron": ("l", -163)}
# the horn's foot sunk into the top of u's stem: set on it, it leaves a
# ledge beside the stem (glyph_lint)
HORN_NUDGE = {"u": (-20, -30), "U": (-20, 0), "u.sc": (-20, 0)}
# the Regular's horn, sloped, was lighter and smaller than every reference
# italic's (ơ: 19 % of o's ink, EB Garamond 22, Libertinus 34, Charis 24):
# scaled about its tip (where it attaches), the Bold Italic's with it
ITALIC_HORN = {"horn": 1.2, "Horn": 1.2}
# the lowercase dot smaller than the Regular's, about its centre (the Bold
# Italic follows): 1.52 of the stem as the Regular's, Bodoni's italic 1.44,
# Old Standard's 1.32 (its roman 1.45); 0.948 (236 across) chosen
# 2026-11-09 from 0.948 and 0.867 ("a bit fat for the italics")
ITALIC_MARK_SCALE = {"dotaccent": 0.948}

# Myia's anchor names, and Old Standard's to take their place from
ANCHOR_SOURCES = {
    "Top": ["Top"], "Acute": ["Top"], "Grave": ["Top"], "Dotaccent": ["Dotaccent", "Top"],
    "TopCap": ["Top"], "Bottom": ["Bottom"], "DotBelow": ["Bottom"], "Cedilla": ["Bottom"],
    "GreekTop": ["GreekTop", "Top"], "GreekCap": ["GreekCap"], "IotaSubscript": ["Bottom"],
}
# anchors moved a little from there (dx, dy): the cedilla's top corner, from
# Old Standard's Bottom of c, would poke out into the counter
ANCHOR_NUDGE = {("c", "Cedilla"): (0, -4), ("e", "Cedilla"): (0, -10),
                # d's Cedilla sits at the bowl's bottom (320, -8) rather than
                # Old Standard's Bottom (443, between bowl and exit), keeping
                # cedilla's top buried inside the thin bowl.
                ("d", "Cedilla"): (-123, -8),
                # The Roman t dot rose 59 units after the italic family was
                # reviewed. Retain its recipe anchor for hooked/tailed t;
                # t_dot_anchor sets the plain italic t independently below.
                ("t", "Dotaccent"): (-59 * SLANT, -59),
                # ė ż: the dot 90 further left (it stood right of the
                # letter, 2026-11-09, chosen from 30 60 90); the Bold Italic
                # keeps its own (make_bold ITALIC_ANCHOR_NUDGE)
                ("e", "Dotaccent"): (-90, 0), ("z", "Dotaccent"): (-90, 0),
                # ɛ, the alias of the Italic's ε: the Regular's Latin anchors
                # (drawn on c, 2026-12-06; make_italic.missing_anchors)
                # brought over its ε's own, the top ones onto its GreekTop
                # (566 at 980), Bottom onto its DotBelow (396 at -20), along
                # the slant
                **{("uni025B", n): (-48, 0) for n in ("Top", "Acute", "Grave", "Dotaccent")},
                ("uni025B", "Bottom"): (34, 0)}

# the breathings and accents set before a Greek capital (Ἀ Ἔ Ὦ ...), and
# the composite measured for each capital
GREEK_CAP_SAMPLES = {"Alpha": "uni1F08", "Epsilon": "uni1F18", "Eta": "uni1F28", "Iota": "uni1F38",
                     "Omicron": "uni1F48", "Rho": "uni1FEC", "Upsilon": "uni1F59", "Omegagreek": "uni1F68"}

# smooth nodes that whole-unit rounding of a short handle (or a line seam
# flagged smooth) left 1-5 degrees off, put in line again (derive.relevel,
# at make_italic.put; ɬ Ɬ at the end of l_belt.finish): ɧ's tail, Ɯ's
# bracket, ʊ ˁ's seams, ɬ's ring once its extremes are split (2026-11-22,
# phase 6 step D; the pass over the whole Italic, smooth 67 -> 1 but 241
# glyphs and the Bold Italic moved, not taken). Not ƹ: its mirrored node
# put in line, the CFF hints took its top off the x-height zone at four
# sizes (tests/test_hinting.py), a screen fault for an invisible 2.2 degrees.
# Ƭ ɯ.sc ϟ.sc u.sc.horn added 2026-12-01: the whole-Italic pass run
# again, the letters it mended with no new finding in either italic (four
# smooth lines); handles 1-5 units, no node moved; the Bold Italic's changes
# approved by the designer on
# proofs/2026-12/relevel-trial-bolditalic-2026-12-01.pdf. Not ɲ.sc: the Bold
# Italic, stroked from it, bulged under the right stem's top serif (a 6-degree
# wobble at 1086,887); nor ɸ Ʝ, whose style lines it did not take away
# after all (ɸ's handles moved for nothing). The whole pass stays dropped (ʛ ʉ.sc ξ.sc ʉ ʋ ɮ ᶶ came
# out worse).
RELEVEL = {"uni0267", "uni019C", "uni028A", "uni02C1", "uni026C",
           "uni01AC", "uni026F.sc", "uni03DF.sc", "u.sc.horn"}

# their repairs match their exact points (aleph.py, retired 2026-12-13): slanted without
# splitting their curves at the extremes the slant moves (ɬ Ɬ taken out
# 2026-11-22: the ring's extremes, 6-7 units past, split at the shear;
# l_belt's bridges hold without the exact points)
POINT_REPAIRS = {"uni2135"}
# Rounded plainly, not smoothly (style_write.round_smoothly): the repairs of
# ℵ (aleph.py, retired) and of ɬ Ɬ's belts (l_belt.py) match their exact points;
# ȷ's descender is cut and attached for the Bold Italic ɱ and ɧ, where a
# unit moves the cut; ƹ's smoothed handle takes its top off the x-height
# zone once CFF-hinted (12-15 ppem); the rest gain little or nothing here
# and break joins or extremes in the Bold Italic (ϗ.sc: two findings fewer
# here, five more there).
ROUND_PLAIN = ("uni2135", "uni026C", "uniA7AD", "uni0237", "uni01B9", "eight", "k.sc", "section", "uni023B", "uni03D7.sc")

# the lining figures' sides (space_figures.py), this style's own: each
# side's optical space over the figure height as units beyond the H's on
# that side (the Regular's table is over the 0's), with no foot floor.
# The Regular's table left the Italic's figures about 95 units right of
# where its letters stand (judged upright, the letters stand left in their
# advance and the 0 did not): loose before a letter-figure pair, tight
# after (0 o 0.46 H-gaps, references' median 0.75; 1 H 0.78 against 1.21).
# Fitted 2026-11-14 by figure_pairs.py's absolute fit (each pair's gap over
# the cap height to the references' median, over the figure pairs and the
# figures beside H O n o), rounded to 5; chosen without the foot floor on
# proofs/2026-11/figures-italics-2026-11-14.pdf (with it the 1 and 4 kept 23-58
# units more than the fit).
ITALIC_FIGURE_SIDES = {
    "zero": (-55, -100), "one": (85, 40), "two": (5, -60), "three": (25, -75), "four": (45, -45),
    "five": (0, -25), "six": (-55, -50), "seven": (35, 0), "eight": (-40, -90), "nine": (-10, -90),
}

# the tabular figures narrower than the 0 by this (the designer, 2026-12-25,
# proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): in columns they stood looser than in any reference
ITALIC_TABULAR_NARROWER = 40

# The lowercase's sides, (left, right) in units added by letter (the designer,
# 2026-12-23, form B of proofs/2026-12/lowercase-sides-trial-2026-12-23.pdf): the straight
# letters stood loose on the left, the rounds and the open right sides tight, against the five
# references. respace.side_table gives them to the letters shaped alike, after the recipes.
# The Italic: f y g t v stood tight (the Bold Italic's were mended on 2026-12-12)
ITALIC_LOWER_SIDES = {
    "f": (73, 0), "g": (0, 62), "y": (30, 12), "v": (20, 32), "w": (6, 26), "t": (18, -15),
    "h": (22, 0), "e": (0, 36), "d": (12, 0), "i": (12, 0), "k": (6, 14), "n": (-10, 8), "m": (-10, 8), "æ": (0, 36),
    "œ": (0, 36), "ę": (0, 36), "ŧ": (18, -15),
    "ỽ": (20, 32), "𝼉": (10, 0),  # (on the left as h by chance)
    # the capitals (the designer, 2026-12-23, form B of
    # proofs/2026-12/capitals-sides-italics-trial-2026-12-23.pdf): the straight ones stood
    # looser than in any reference; Y's arm all but met U and V
    **{c: (-37, 0) for c in "DEFKLP"}, **{c: (-37, -37) for c in "HIM"},
    # B and R stood too near what follows (2026-12-26, common-pairs-trial-2026-12-26.pdf)
    "B": (-37, 25), "R": (-37, 45),
    "N": (-37, -20), "S": (-40, 0), "T": (-12, -24), "U": (-12, -12), "V": (0, -10),
    "W": (0, -10), "X": (-16, -30), "Y": (28, -10), "Z": (-24, 0),
    # shaped as one of these, drawn too differently for side_table to see
    **{c: (-37, 0) for c in "КҚБ"}, "Ҷ": (0, -37), "T_h": (-12, 0),
    # the old-style figures (the designer, 2026-12-25,
    # proofs/2026-12/oldstyle-figures-spacing-2026-12-25.pdf): tighter than in any reference,
    # 1 3 7 most; the tabular forms stay as they are
    # then all 80 to the left in their width (the designer, 2026-12-25,
    # proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): they stood tight before letters and
    # signs, loose after them; figure to figure is as before
    "zerooldstyle": (-90, 81), "oneoldstyle": (24, 166), "twooldstyle": (-60, 82), "threeoldstyle": (16, 106),
    "fouroldstyle": (-60, 122), "fiveoldstyle": (-76, 96), "sixoldstyle": (-90, 70), "sevenoldstyle": (-52, 151),
    "eightoldstyle": (-40, 136), "nineoldstyle": (-90, 76), "zerooldstyle.zero": (-90, 81),
    # the dashes (the designer, 2026-12-25,
    # proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): they stood further from the letter before than in any
    # reference. Here, not in the glyphs, so that no computed kerning takes it back
    "endash": (-60, 0), "endash.case": (-60, 0),
    "emdash": (-75, 0), "emdash.case": (-75, 0), "uni2015.case": (-75, 0),
    # the stops stood further from the letter before than in any reference (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf);
    # the low quotes go with the comma (ITALIC_STANDS_AS)
    "period": (-60, 0), "ellipsis": (-60, 0), "comma": (-60, 0),
    "colon": (-30, 0), "semicolon": (-30, 0), "uni037E": (-30, 0),
    "quotesinglbase": (-60, 0), "quotedblbase": (-60, 0),
    # it stood far from the word before it and ran into what follows (the designer,
    # 2026-12-26, proofs/2026-12/signs-sides-trial-2026-12-26.pdf)
    "trademark": (-190, 170),
    # kinds of character that stood outside the references' range (the designer, 2026-12-26,
    # proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); each value holds what the letter's
    # shape gave it before
    # Greek
    "Γ": (-37, -21), "Δ": (0, -42), "Ξ": (-52, 0), "Σ": (-30, 0), "Ω": (-14, 0),
    # phonetic letters and modifiers
    "ɐ": (-19, 0), "ɑ": (0, -41), "ɒ": (-24, 0), "ɖ": (12, -130), "ɚ": (0, -60), "ɜ": (0, -31),
    "ɞ": (0, -11), "ɤ": (0, -60), "ɥ": (0, 37), "ɪ": (-26, 0), "ɫ": (0, -17), "ɬ": (0, -60), "ɭ": (6, -60),
    "ɳ": (-10, -52), "ɴ": (-39, 0), "ɹ": (-60, -10), "ɺ": (0, -36), "ɽ": (-14, 0), "ʀ": (-17, -31),
    "ʁ": (-26, -10), "ʃ": (0, -11), "ʈ": (10, -44), "ʌ": (0, -49), "ʍ": (0, -42), "ʏ": (-60, -15),
    "ʘ": (-16, -11), "ʙ": (-26, 0), "ʛ": (0, -60), "ʜ": (-19, -11), "ʟ": (-24, 0), "ʡ": (0, -18),
    "ʢ": (0, -60), "uni02B2": (-10, 0), "uni02E0": (-21, 0), "uni207F": (-24, 0), "uni02BC": (0, -51),
    "uni02D0": (-13, -15),
}

# Common pairs of letters outside the references' range, moved to its nearer edge, no pair
# opened past 90 (a PDF reader takes more for a space): units on top of the kerning the pair has
# (common_kerning.py; the designer, 2026-12-26,
# proofs/2026-12/common-pairs-trial-2026-12-26.pdf).
ITALIC_COMMON_PAIRS = {
    # ť stood far from what follows (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
    "ťa": -80, "ťc": -80, "ťd": -80, "ťe": -80, "ťg": -80, "ťo": -80, "ťq": -80, "ťs": -80,
    "ťu": -115, "ťn": -115, "ťm": -115, "ťr": -115, "ť.": -75, "ť…": -75, "ť:": -75, "ť;": -75, "ť-": -130,
    # W held off the stops moved nearer; ɖ's tail off what hangs below the line
    "W,": 30, "ɖg=": 45, "ɖß=": 45, "ɖţ=": 45, "ɖ)=": 40, "ɖ]=": 40,
    # æ after n m h, and the hyphen before a tall letter, nearer to it than to the letter before (A, the designer, 2026-12-28, audit-trial-2026-12-28.pdf); -l below
    "næ=": 35, "mæ=": 35, "hæ=": 35, "-b": 65, "-f": 65, "-h": 65, "-k": 65, "-t": 65, "-ħ": 65, "-ł": 65,
    "ḟi": -32,  # 45 units from the dot, in place of f's -60 (proofs/2026-12/dotted-f-trial-2026-12-26.pdf)
    "yg": 0,  # the Regular's, held at 0: the accented ǧ keeps clear of ỵ (kern_clear's guard)
    "BK": 33, "BR": 31, "By": 43, "CC": 73, "CI": 24, "CO": 59, "CR": 40, "Cy": 90, "DT": 74,
    "Di": 28, "Dm": 50, "Dr": 42, "EC": 29, "ED": 29, "EO": 25, "ER": 37, "Eg": 45,
    "Fi": -33, "Gy": 90, "IZ": 37, "LG": 58, "LO": 29, "Ly": 90, "Om": 45, "On": 30, "Or": 35,
    "PT": 82, "Qr": 35, "RB": 39, "RF": 49, "RH": 31, "RI": 35, "RJ": 53, "RK": 60,
    "RM": 83, "RN": 54, "RR": 52, "RZ": 36, "Ra": 37, "Ry": 25, "Rz": 90, "SI": 25, "SJ": 52,
    "Sy": 46, "TG": 45, "TO": 90, "Vj": -47, "Vs": -24, "Vz": -45, "Xi": -44, "Xj": -74, "ZG": 75,
    "ZO": 28, "Zg": 45, "bn": 20, "dy": 32, "gy": -22, "ly": 33, "nd": 22, "nf": 23, "nq": 27,
    "pm": 32, "py": 39, "qi": 24,
    # judged again with the references' composites at their size, 2026-12-26
    # (common-pairs-trial-2-2026-12-26.pdf); Ľ its own glyph alone
    "gj": -60, "Zj": -46, "Ej": -36, "tj": -32, "aj": -25, "ti": -23, "ĽT": 90,
    # letters beside signs, 2026-12-26 (sign-pairs-trial-2026-12-26.pdf)
    "-J": 68, "Z-": 52, "-g": 45, "g,": -23, "-l": 86, "’A": -79, "Ľ’": 238,
    # all but touching (scripts/quality/nearest.py), quotes, accents, African letters, 2026-12-26
    # (near-touches-, quotes-accents-, opening-quotes- and opening-quotes-bold-italic-trial-2026-12-26.pdf)
    "fɔ": -60, "o»": 28, "o›": 28, "rɔ": -34, "Ƒo": -44,
    "ση": 40, "σκ": 30, "συ": 38, "‘b": 20, "‘h": 20, "‘k": 20, "‘l": 20, "‘t": 30, "Fỡ": 39,
    "Pỡ": 49, "Tỡ": 25, "Vǟ": 27, "Vǡ": 39, "Yǒ": 45, "Yǟ": 67, "Yǡ": 79, "Yȫ": 124, "Yȭ": 134, "Yȱ": 139,
    "Yḝ": 25,
    # the last quotes beside letters, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
    "g’": -28, "‘q": 22, "‚p": 31, "„p": 31,
    # brackets beside Cyrillic and Greek, the small yi beside itself, quotes beside the Latin letters
    # Cyrillic and Greek ones are drawn as, with those, 2026-12-27 (brackets-yi-latin-twins-trial-2026-12-27.pdf)
    "ц)=": 30, "щ)=": 30, "(Б=": 34, "(β=": -77, "(θ=": 43, "(μ=": -33, "(ρ=": -152, "(χ=": -105, "[β=": -76,
    "[θ=": 52, "[ι=": -35, "[μ=": -29, "[ρ=": -124, "[φ=": 37, "[χ=": -69, "γ)=": -73, "ν)=": -41, "ρ)=": 112,
    "σ)=": -36, "ρ]=": 148, "σ]=": -32, "Ξ)=": 35, "Φ)=": -37, "Ψ)=": 68, "Ψ]=": 36, "“a=": 22, "‘a=": 22,
    "o»=": 31, "o›=": 31, "p»=": 33, "p›=": 33, "„B=": 38, "‚B=": 38, "H”=": 22, "H’=": 22, "“B=": -20,
    "‘B=": -20,
    # quotes beside capitals, Cyrillic and Greek, "=" a letter's shape alone, 2026-12-27
    # (quotes-capitals-greek-cyrillic-trial-2026-12-26.pdf)
    "б»=": 48, "б›=": 48, "в»=": 20, "в›=": 20, "з»=": 27, "з›=": 27, "ф»=": 24, "ф›=": 24, "э»=": 35,
    "э›=": 35, "ю»=": 29, "ю›=": 29, "“Д=": 110, "‘Д=": 110, "„Щ=": 54, "‚Щ=": 38, "„Џ=": 54, "‚Џ=": 38,
    "Б»=": 44, "Б›=": 44, "Ъ»=": 23, "Ъ›=": 23, "Љ»=": 24, "Љ›=": 24, "Њ»=": 22, "Њ›=": 22, "“α=": 26,
    "‘α=": 26, "“β=": -24, "‘β=": -24, "“λ=": -33, "‘λ=": -33, "“μ=": -25, "‘μ=": -25, "“φ=": 37, "‘φ=": 37,
    "“ω=": 32, "‘ω=": 32, "„γ=": 81, "‚γ=": 81, "„τ=": -95, "‚τ=": -95, "„ψ=": -34, "‚ψ=": -34, "„ω=": -21,
    "‚ω=": -21, "«β=": -21, "‹β=": -21, "«γ=": -24, "‹γ=": -24, "«δ=": 31, "‹δ=": 31, "«χ=": -42, "‹χ=": -42,
    "β”=": -43, "β’=": -43, "θ”=": -29, "θ’=": -29, "σ”=": -86, "σ’=": -86, "χ”=": -348, "χ’=": -348,
    "β»=": 41, "β›=": 41, "δ»=": 67, "δ›=": 67, "ζ»=": 34, "ζ›=": 34, "κ»=": 37, "κ›=": 37, "ξ»=": 38,
    "ξ›=": 38, "φ»=": 23, "φ›=": 23, "ω»=": 39, "ω›=": 39, "“Λ=": -72, "‘Λ=": -72, "“Ξ=": -49, "‘Ξ=": -49,
    "“Υ=": 22, "‘Υ=": 22, "«Δ=": 37, "‹Δ=": 37, "Θ”=": -30, "Θ’=": -30, "Ψ”=": 40, "Ψ’=": 40, "L”=": 21,
    "L’=": 21, "S»=": 23, "S›=": 23,
    # figures side by side, 2026-12-27 (figure-pairs-trial-2026-12-27.pdf)
    "04": 40, "24": 10, "34": 35, "40": 60, "41": 20, "42": 15, "43": 70, "44": 70, "45": 60, "46": 70,
    "48": 70, "64": 20, "94": 20,
    # the háček all but touched the ascender after it (2026-12-27)
    "ěb": 64, "ěh": 48, "ěk": 64, "ěl": 70, "čb": 46, "čh": 30, "čk": 46, "čl": 52,
    # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
    # recheck-trial, 2026-12-27 (the designer): Ƙ, Ľ, Ɓ Ɗ after U, У Д, a capital before a Greek one with tonos
    "ƘA": 179, "ƘI": 142, "ƘÆ": 179, "ΑΆ": 221, "ΑᾺ": -12, "ΒΈ": 106, "ΒΉ": 106, "ΒΊ": 106, "ΒΌ": 106, "ΓΈ": 145,
    "ΓΉ": 145, "ΓΊ": 145, "ΓΌ": 145, "ΓῈ": 178, "ΓῊ": 178, "ΓῚ": 178, "ΓῸ": 178, "ΓῺ": 7, "ΔΆ": 156, "ΕΆ": 149,
    "ΕΈ": 90, "ΕΉ": 90, "ΕΊ": 90, "ΕΌ": 90, "ΕᾺ": 103, "ΕῈ": 123, "ΕῊ": 123, "ΕῚ": 123, "ΕῸ": 123, "ΖΆ": 161,
    "ΖῈ": 20, "ΖῊ": 20, "ΖῚ": 20, "ΖῸ": 20, "ΗΆ": 204, "ΗΈ": 79, "ΗΉ": 79, "ΗΊ": 79, "ΗΌ": 79, "ΗᾺ": 206, "ΗῈ": 226,
    "ΗῊ": 226, "ΗῚ": 226, "ΗῪ": 18, "ΗῸ": 226, "ΗῺ": 55, "ΘΆ": 3, "ΘΈ": 58, "ΘΉ": 58, "ΘΊ": 58, "ΘΌ": 58, "ΙΆ": 196,
    "ΙΈ": 71, "ΙΉ": 71, "ΙΊ": 71, "ΙΌ": 71, "ΙᾺ": 199, "ΙῈ": 219, "ΙῊ": 219, "ΙῚ": 219, "ΙῪ": 11, "ΙῸ": 219,
    "ΙῺ": 48, "ΚΆ": 232, "ΚΈ": 61, "ΚΉ": 61, "ΚΊ": 61, "ΚᾺ": 189, "ΚῈ": 209, "ΚῊ": 209, "ΚῚ": 209, "ΚῺ": 38,
    "ΛΆ": 224, "ΜΆ": 208, "ΜΈ": 79, "ΜΉ": 79, "ΜΊ": 79, "ΜΌ": 79, "ΜᾺ": 207, "ΜῈ": 227, "ΜῊ": 227, "ΜῚ": 227,
    "ΜῪ": 19, "ΜῸ": 227, "ΜῺ": 56, "ΝΈ": 93, "ΝΉ": 93, "ΝΊ": 93, "ΝῈ": 241, "ΝῊ": 241, "ΝῚ": 241, "ΝῪ": 33,
    "ΝῺ": 70, "ΞΆ": 139, "ΞΈ": 101, "ΞΉ": 101, "ΞΊ": 101, "ΞΌ": 101, "ΞᾺ": 109, "ΞῈ": 129, "ΞῊ": 129, "ΞῚ": 129,
    "ΞῸ": 129, "ΟΆ": 2, "ΟΈ": 58, "ΟΉ": 58, "ΟΊ": 58, "ΟΌ": 58, "ΠΆ": 206, "ΠΈ": 79, "ΠΉ": 79, "ΠΊ": 79, "ΠΌ": 79,
    "ΠᾺ": 207, "ΠῈ": 227, "ΠῊ": 227, "ΠῚ": 227, "ΠῪ": 19, "ΠῸ": 227, "ΠῺ": 56, "ΡΆ": 3, "ΡΈ": 175, "ΡΉ": 175,
    "ΡΊ": 175, "ΡΌ": 175, "ΡΏ": 4, "ΡῈ": 17, "ΡῊ": 17, "ΡῚ": 17, "ΡῸ": 17, "ΣΆ": 148, "ΣΈ": 90, "ΣΉ": 90, "ΣΊ": 90,
    "ΣΌ": 90, "ΣᾺ": 103, "ΣῈ": 123, "ΣῊ": 123, "ΣῚ": 123, "ΣῸ": 123, "ΤΈ": 148, "ΤΉ": 148, "ΤΊ": 148, "ΤΌ": 148,
    "ΤῈ": 181, "ΤῊ": 181, "ΤῚ": 181, "ΤῸ": 181, "ΤῺ": 10, "ΥΈ": 154, "ΥΉ": 154, "ΥΊ": 154, "ΥῈ": 175, "ΥῊ": 175,
    "ΥῚ": 175, "ΥῺ": 4, "ΦΈ": 21, "ΦΉ": 21, "ΦΊ": 21, "ΦΌ": 21, "ΧΆ": 249, "ΧΈ": 8, "ΧΉ": 8, "ΧΊ": 8, "ΧᾺ": 136,
    "ΧῈ": 156, "ΧῊ": 156, "ΧῚ": 156, "ΨΈ": 193, "ΨΉ": 193, "ΨΊ": 193, "ΨΌ": 193, "ΨΏ": 22, "ΨῈ": 177, "ΨῊ": 177,
    "ΨῚ": 177, "ΨῸ": 177, "ΨῺ": 5, "ΩΆ": 125, "ΩΈ": 65, "ΩΉ": 65, "ΩΊ": 65, "ΩΌ": 65, "ĽB": 85, "ĽD": 103,
    "ĽE": 68, "ĽF": 85, "ĽH": 94, "ĽI": 87, "ĽK": 94, "ĽL": 85, "ĽM": 86, "ĽN": 104, "ĽP": 82, "ĽR": 94,
    "ĽU": 125, "ĽX": 88, "ĽZ": 41, "ĽÐ": 103, "ĽÞ": 77, "ĽĐ": 103, "ĽĦ": 94, "ĽĽ": 85, "ĽŁ": 68, "ĽŊ": 68,
    "ĽƁ": 269, "ĽƊ": 269, "ĽƘ": 109, "UƁ": 137, "UƊ": 137, "УД": 157,
    # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
    "АБ": 29, "АК": 11, "УБ": 17, "ХБ": 27, "ЧА": 18, "ЧБ": 55, "ЧД": 21, "ЧК": 37, "ҐД": 150, "ΑΑ": 30, "ΑΔ": 82,
    "ΑΛ": 29, "ΚΔ": 55, "ΛΔ": 45, "ΥΔ": 44, "ΧΔ": 37, "ĽV": 142, "ĽW": 118, "Ƙh": 57, "Ƙk": 65, "Ƙs": 11,
    "Ƙx": 68, "Ƙz": 79, "ΎΑ": 50, "ΎΔ": 18, "ΎΛ": 60,
}
# the right sides ITALIC_LOWER_SIDES opened with them: what was kerned after these stays
ITALIC_COMMON_MOVED = {"R": 45, "B": 25}
