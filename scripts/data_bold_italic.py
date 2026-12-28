"""The Bold Italic's tables and numbers (make_bold.py).

Data only, re-exported by make_bold as data_bold's; built on data_bold's
where a table extends the Bold's. Imports only other data modules,
italic_geometry and the standard library (tests/test_data_modules.py).
"""

import math
from functools import partial

from data_bold import AY, BOLD_CUT, BOLD_CUT_GREEK, OVALS, belt_bold_L, belt_bold_l
from data_italic import E_BEFORE_S, hook_n_stem, hung_tail, run_j_loop_low
from data_regular import lari
from hyphen_pairs import beside_case_hyphen, beside_hyphen
from italic_geometry import SLANT, XH
from recipe_bands import (
    BIG,
    ESH_CURL,
    Graft,
    Lines,
    Run,
    RunOn,
    Stroke,
    Tail,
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
    retroflex_tail,
    retroflex_tail_stroke,
    ring_curl,
    spacing_mod_geometric,
    spacing_mod_mark_recipes,
    swash_cap_recipes,
    tail_on_stem,
    welsh_recipes,
)

# the Bold Italic's, from the Italic's lighter stems (data_italic.WEIGHT 10):
# its stems 0.96 of the Bold's, as the Italic's of the Regular's (reference
# bold italics 0.95-0.98; AX gave 0.92, the heavier Italic of before 1.01)
ITALIC_AX = 102

ITALIC_THIN, ITALIC_THICK = 60, 160
# the Bold Italic is emboldened by its strokes (stroke_bold), its hairlines
# gaining this across (both sides), fading into ITALIC_AX as a stroke
# thickens: Libre Bodoni's quarter, hairlines 23 -> 30 per 1000
# (chosen 2026-10-28; Bodoni Moda's gain nothing)
ITALIC_HAIR = 12

# Bold Italic letters gaining more than their strokes give (ITALIC_AX and
# ITALIC_HAIR times this): z, its top and bottom waves shallow, gains little
# across and near the zones nothing up and down; still light beside n
# (2026-10-28)
ITALIC_BOLD_HEAVIER = {"z": 1.15,
                       # the small caps the Italic's drafts leave light against h.sc,
                       # o.sc 0.86 and x.sc 0.75 where the Bold's are 1.07 and 0.87
                       # (samples.pdf, 2026-11-01); n.sc's 1.32 dropped
                       # once the Italic made it from N at weight (2026-11-05: its
                       # diagonal stood 1.28 of h.sc, N's 0.77); o.sc and q.sc
                       # lowered 1.15 -> 1.04 once widened from redrawn O/Q
                       # (2026-12-04: holds BI o.sc stem at 312.2 ~ 312.9 so
                       # derived small caps stay steady); c.sc and g.sc dropped
                       # (2026-12-04, proofs/2026-12/sc-cg-2026-12-04.pdf: built
                       # from redrawn C/G, plain stroking lands at 315/319
                       # beside o.sc 313 and d.sc 311, removing g.sc's darker
                       # stroke finding)
                       "o.sc": 1.04, "q.sc": 1.04,
                       "O": 1.0842, "Q": 1.0842, "C": 1.24, "S": 1.12,
                       "x.sc": 1.0, "z.sc": 1.32,
                       # i.sc lighter: one stem, read dark in text beside the
                       # others (the designer, 2026-12-14): stem 254 -> ~245
                       "i.sc": 0.9,
                       # ʙ ʀ stroked whole from the Italic at the small caps' gain (no .sc in the name), 2026-12-15
                       "uni0299": 0.8, "uni0280": 0.8}
# Bold Italic derived letters by strokes not joined to their base after
# (follow_bases): the same Italic strokes give the same base, the join
# tangles where they part
ITALIC_BOLD_UNJOINED = {"uni2C72": "Ⱳ: the curl's join tangled (53 nodes)"}

# the Italic's joins faired (data_italic.ITALIC_JOINS) in the bands of the
# Bold Italic's own recipes: ɰ's seam where ɥ's descender meets ɯ's last
# stem (the cut's top, 300); the Italic's band (250-350) also took ɯ's own
# nodes there, the first stroke's at 310 and the last hairline's at 256
# and where it meets the descender (276), each refitted in one curve to
# the next node: the hairline 41-45 against ɯ's 62-64 (2026-11-10).
# Ƈ Ɠ: their stroke moved onto the terminal's right edge (2026-11-22), the
# terminal's top ran on into its left side up to 1450 and a short line
# above it met the curl at 1500 at 6.5 degrees; Ɠ's band from 1440 joined
# the wrong nodes and cut the curl off its stroke (seen, not caught by the
# checks or the lint)
# ɽ.sc ʈ.sc: the curl's start (-102 since their tails took the Italic's
# depth, 2026-11-26) 2.1-2.8 degrees off the tail's straight edges, split-faired;
# ɽ.sc's band up through 120, where the shorter tail met r.sc's stem 1.1
# degrees off its slant (the edge from stem to curl one curve)
# Җ (2026-11-29): its descender begun at the cut on Ж's leg, which narrows
# on the left above it: a 6-degree corner there, faired; split since Ж's
# leg is one cubic from 495 to 109 (the stroker's input cut at 285 joined,
# 2026-12-03): unsplit, the faired curve ran on to the line's far end and
# bent the whole descender (122x at the curl)
# ⱪ ⱬ: only right of their bases' own nodes in the band (k's 655,79, z's
# 664,35 in the font, 772 793 in the recipe frame the band is read in):
# faired away, a 126x curvature jump
ITALIC_BOLD_JOINS = {"ⱪ": (-10, 90, 40, 16, 1, False, 820), "ⱬ": (-10, 90, 40, 16, 1, False, 800),
                     "ⱳ.sc": (900, 990, 25, 16, 1, True, 1150), "Җ": (170, 240, 25, 16, 1, True), "ɰ": (290, 305), "Ƈ": (1440, 1520), "Ɠ": (1470, 1520), "ү": (-130, -30, 25, 16, 1, True),
                     # T12 (2026-11-29): the Italic's new ʂ (s's stroke turning
                     # down into the stem, 4-5 degree corners at 29 and -70) and
                     # Ʝ (a smooth node at 380 2.8 degrees off where the stem
                     # runs on: through it, min_turn 0; down to 150 with tiny 24
                     # the 16-unit stub in the loop's closed counter went but
                     # the loop's foot ran 14 units past its extreme)
                     "ʂ": (-110, 60, 25, 16, 1, True), "Ʝ": (340, 520, 25, 16, 0, True),
                     # g.sc / ǥ.sc (2026-12-04): plain stroking leaves a 12-unit
                     # stub on the spur's left edge (848,84->96), and pathops.UNION
                     # splits ǥ.sc's upright top-right terminal x-extreme; refit
                     # right of x=800/850 only so the bowl and left arch stay untouched
                     "g.sc": (75, 105, 25, 10, 1, False, 800),
                     "ǥ.sc": ((965, 1055, 25, 10, 0, False, 850), (75, 105, 25, 10, 1, False, 800)),
                     "ɠ.sc": (75, 105, 25, 10, 1, False, 800),
                     "ʛ": (60, 90, 25, 10, 1, False, 650),
                     # ɲ (2026-12-13): ɧ's hook on n's first stem, cut on at
                     # 260: a 3.3-degree corner at the join (454,260), faired
                     "ɲ": (200, 330)}
# (ɳ's, run through its leg to the top (T12, 2026-12-12), gone 2026-12-13:
# with the hook cut on at 400 as ɧ's, the run bowed the straight leg)
# Bold Italic letters still emboldened by weight: empty after trademark
# (drawn 2026-12-08) and uni2135 (drawn 2026-12-12) retired their BI repairs.
ITALIC_BOLD_BY_POINTS = {}
# heavier by ITALIC_BOLD_HEAVIER in their thick strokes only: x.sc's hairlines
# as much heavier swelled, a knee where each runs into its serif
# the small caps' (.sc) stroke gain against the lowercase's (ITALIC_AX and
# ITALIC_HAIR times this, with ITALIC_BOLD_HEAVIER): the Bold Italic's
# small caps read dark beside its lowercase (the designer, 2026-12-14): 0.8
# chosen of 0.8/0.65/0.5 on proofs/2026-12/bi-sc-gain-trial-2026-12-14.pdf,
# stems 275 -> 254, small caps/lowercase 0.96 -> 0.93 (the Bold 0.87)
ITALIC_BOLD_SC_GAIN = 0.8
ITALIC_BOLD_HAIR_KEPT = {"x.sc", "O", "Q", "S"}  # O Q: the stem gain of ITALIC_BOLD_HEAVIER without its hairline gain (the capital rounds narrowed, 2026-12-10)

# Bold Italic recipes made again whole from the Bold Italic's final bases,
# every letter they make: the modifier letters (ʰ ʷ ʸ ᵘ ⁿ ⁱ ᶤ ᶶ ...),
# its w y u n i at the superior figures' size and weight, as the Italic
# makes them of its own. Stroked at their scale from the Italic's, the
# entry hook's inner curl was squeezed into a corner (32 degrees: the
# strokes gain 34 across, 4 up and down; 2026-11-02). Set with
# the side bearings their optical fit gave them; only those the Italic
# derived so, and only where the gate takes them (ᵘ ⁿ: the arch's crotch a
# notch at that size, kept as stroked)
ITALIC_BOLD_REBUILD_OPS = {"superior": "a modifier letter: the Bold Italic's letter made small"}
ITALIC_BOLD_REBUILD = {
    **{n: f"{ch}: its own recipe on the Bold Italic's {b} and small-cap ц (ITALIC_BOLD_RECIPES, 2026-12-21)"
       for n, ch, b in (("uni2C68", "ⱨ", "h"), ("uni2C6A", "ⱪ", "k"), ("uni2C6C", "ⱬ", "z"))},
    "uni1D7A": "ᵺ: its own recipe on the Bold Italic's t and h (ITALIC_BOLD_RECIPES, 2026-12-21)",
    "uni1D6B": "ᵫ: its own recipe on the Bold Italic's u and e (ITALIC_BOLD_RECIPES, 2026-12-20); emboldened whole the cut stem thickened",
    "u10794": "𐞔: keep superior of Bold Italic ʛ (which already has the rising spur_terminal_c_sc hook)",
    "u107B7": "𐞷: two bars separated by 52 u (ITALIC_BOLD_RECIPES); emboldened whole the bars fused into one contour",
    # phase 11 Uralic & phonetic small capitals (2026-12-18): built from Bold
    # Italic's own final bases (excl. ᴧ, kept emboldened from Italic ᴧ with 0 lint)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 small capital made from Bold Italic's own final base"
       for c in "ᴀᴁᴃᴄᴕᴆᴇᴊᴋᴌᴍᴎᴏᴐᴘᴙᴚᴛᴜᴠᴡᴢᴣᴦᴨᴩᴪᴫᶸᴻꜰꜱꞯꟺꭥ"},
    # phase 11 Phonetic Extensions derived singles (2026-12-18): built from
    # Bold Italic's own final bases (excl. ᵷ, kept emboldened from Italic's
    # double-storey KEPT_SLOPED ᵷ)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 phonetic single made from Bold Italic's own final base"
       for c in "ᴂᴈᴉᴑᴒᴓᴔᴖᴗᴝᴞᴟᵆᵎᵔᵕᵙᵸᵼᵿⱻᴤᵹꝽᴥᵜ"},
    "uni1D79.sc": "ᵹ.sc: ᵹ enlarged to the small caps, made from Bold Italic's own ᵹ",
    # phase 11 retroflex hooks (2026-12-18): built from Bold Italic's own final
    # bases (excl. ᶏ, kept emboldened from Italic's two-storey KEPT_SLOPED ᶏ)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 retroflex hook made from Bold Italic's own final base"
       for c in "ᶐᶑᶒᶓᶔᶕᶖᶗᶘᶙᶚ"},
    # phase 11 palatal hooks (2026-12-18): built from Bold Italic's own final bases
    **{f"uni{ord(c):04X}": f"{c}: phase 11 palatal hook made from Bold Italic's own final base"
       for c in "ƫᶀᶁᶂᶃᶄᶅᶆᶇᶈᶉᶊᶋᶌᶍᶎᶪᶵꟆ"},
    "uni1D8E.sc": "ᶎ.sc: phase 11 palatal hook small cap made from Bold Italic's own z.sc",
    # Ȥ ȥ ȿ ɀ Ɋ ɋ (2026-12-22): the tails on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: its tail on Bold Italic's own final base" for c in ("Ȥ", "ȥ", "ȥ.sc", "ȿ", "ɀ", "Ɋ", "ɋ", "ɋ.sc")},
    # Ȿ Ɀ Ɱ ƞ Ƞ, small caps ȿ ɀ ɱ ƞ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold Italic's own final base" for c in swash_cap_recipes("BoldItalic")},
    # ẜ ẝ ẚ ⱺ ⱴ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c):04X}": f"{c}: made on Bold Italic's own final base" for c in mark_recipes("BoldItalic")},
    # ȸ ȹ ƕ Ƕ Ⱶ ⱶ Ɒ, small caps ƕ ⱶ ɒ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold Italic's own final base" for c in (*hwair_recipes("BoldItalic"), "Ɒ")},
    # Ȝ ȝ Ƿ ƿ ⱷ ⱸ ⱹ, small caps ȝ ƿ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold Italic's own final base" for c in (*old_letter_recipes("BoldItalic"), "ⱹ")},
    # Ƅ ƅ Ƣ ƣ ƪ ƺ ƾ, small caps ƅ ƣ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold Italic's own final base" for c in last_b_recipes("BoldItalic")},
    # Ỻ ỻ Ỽ ỽ Ỿ ỿ, small caps ỻ ỽ ỿ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold Italic's own final base" for c in welsh_recipes("BoldItalic")},
    "uni01A8.sc": "ƨ.sc: the Bold Italic's own s.sc mirrored (the designer, 2026-12-22)",
    # the letters with curl (2026-12-22)
    **{f"uni{ord(c):04X}": f"{c}: the curl on Bold Italic's own final base" for c in "ȡȴȵȶ"},
    **{f"uni{ord(c):04X}": f"{c}: Bold Italic's own ɕ or ʑ, its ring open (2026-12-22)" for c in "ʥʨᶝᶽ"},
    "uni2C6C.sc": "ⱬ.sc: the tail on the Bold Italic's own z.sc (emboldened whole it kept 0% of it, 2026-12-21)",
    # phase 11 Spacing Modifier Letters (2026-12-19): built from Bold Italic's
    # own unslanted marks and uniform Bold geometric strokes
    **{f"uni{ord(c):04X}": f"{c}: phase 11 spacing modifier made at Bold Italic's weight (ITALIC_BOLD_RECIPES)"
       for c in "ʾʿ˂˃˄˅ˍˎˏ˒˓˔˕˖˟˪˫ˬ˭˯˰˱˲˴˵˶˷˸˹˺˻˼˽˾˿"},
    # phase 11 Modifier Tone Letters (2026-12-19): built at Bold Italic's weight
    **{f"uni{ord(c):04X}": f"{c}: phase 11 modifier tone made at Bold Italic's weight (ITALIC_BOLD_RECIPES)"
       for c in "꜀꜁꜂꜃꜄꜅꜆꜇꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖ꜗꜘꜙꜚꜝꜞꜟ"},
    "uni0432.loclBGR": "Bulgarian в: the loop and the junction hairline at the Bold Italic's weights (2026-12-17); emboldened whole the junction thickened",
    "uni20BE": "₾: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the bars stood 10 off their line across the arm",
    "uni029D.sc": "ʝ.sc: its tail run on past the emboldened stem (ITALIC_BOLD_RECIPES, 2026-11-30)",
    # the slashed letters: the slash drawn on the stroked base at the Bold
    # Italic's weight (emboldened whole, it left a slit by the diagonal it
    # crosses and redrew the brackets beside it: Ⱥ; 2026-10-28)
    "uni023A": "Ⱥ: the slash on the Bold Italic's A", "uni2C65": "ⱥ: the slash on the Bold Italic's a",
    "uni023B": "Ȼ: the slash on the Bold Italic's C", "uni023C": "ȼ: the slash on the Bold Italic's c",
    "uni023E": "Ⱦ: the slash on the Bold Italic's T", "uni2C65.sc": "ⱥ.sc: the slash on a.sc",
    "uni023C.sc": "ȼ.sc: the slash on c.sc", "uni2C66.sc": "ⱦ.sc: the slash on t.sc",
    # the barred and stroked letters (2026-12-21): emboldened whole, a notch and stubs at the joins
    **{name: f"{ch}: the {op} on the Bold Italic's {base}" for name, ch, op, base in (
        ("uni2C60", "Ⱡ", "bars", "L"), ("uni2C61", "ⱡ", "bars", "l"), ("uni2C61.sc", "ⱡ.sc", "bars", "l.sc"),
        ("uni024E", "Ɏ", "bar", "Y"), ("uni024F", "ɏ", "bar", "y"), ("uni024F.sc", "ɏ.sc", "bar", "y.sc"),
        ("uni0246", "Ɇ", "slash", "E"), ("uni0247", "ɇ", "slash", "e"), ("uni0247.sc", "ɇ.sc", "slash", "e.sc"))},
    # Ƶ ƶ ƻ (2026-12-21): as the barred letters
    **{name: f"{ch}: its own bar (ITALIC_BOLD_RECIPES) on the Bold Italic's {base}" for name, ch, base in (
        ("uni01B5", "Ƶ", "Z"), ("uni01B6", "ƶ", "z"), ("uni01B6.sc", "ƶ.sc", "z.sc"), ("uni01BB", "ƻ", "two"))},
    "uni2C66": "ⱦ: the slash on the Bold Italic's t (ITALIC_BOLD_RECIPES)",
    "uni01AD": "ƭ: the hook on the Bold Italic's t (ITALIC_BOLD_RECIPES)",
    # ɉ: emboldened whole its dot came out larger than j's (2026-11-09); the
    # bar on the Bold Italic's j, its arms then lengthened by j_bar.py
    "uni0249": "ɉ: the bar on the Bold Italic's j (ITALIC_BOLD_RECIPES)",
    # ɟ: the bar centred on the Bold Italic's dotless j (2026-12-04: stroked
    # whole from the Italic, the bar stepped at the stem and wobbled)
    "uni025F": "ɟ: the bar centred on the Bold Italic's dotless j (ITALIC_BOLD_RECIPES)",
    # ɍ: stroked whole from the Italic's, an 11-degree wobble on a run of
    # 3-10-unit curves at the bar's left end (2026-11-26)
    "uni024D": "ɍ: the bar on the Bold Italic's r",
    "uni01E4": "Ǥ: the bar on the Bold Italic's G",
    "uni01E5": "ǥ: the bar on the Bold Italic's g (ITALIC_BOLD_RECIPES)",
    "uni0493": "ғ: the bar on the Bold Italic's г",
    "uni04E9": "ө: the bar on the Bold Italic's o",
    "uniA7C8": "ꟈ: the bar on the Bold Italic's d",
    "uni0243": "Ƀ: the bar on the Bold Italic's B",
    "uni0180": "ƀ: the bar on the Bold Italic's b (emboldened from the Italic's, it wobbled at b's redrawn foot)",
    "uni0180.sc": "ƀ.sc: the bar on b.sc (emboldened from the Italic's, a stub at 344,85)",
    # ħ đ Ŧ Ð: the Regular's bars on the Italic's letters since 2026-12-20;
    # emboldened whole they came out with stubs, ħ's stem 295 to h's 273
    "hbar": "ħ: the bar on the Bold Italic's h",
    "dcroat": "đ: the bar on the Bold Italic's d",
    "Tbar": "Ŧ: the bar on the Bold Italic's T",
    "Eth": "Ð: the bar on the Bold Italic's D",
    "Hbar": "Ħ: the bar on the Bold Italic's H",
    # ү: stroked from the Italic's ү after v's thin stroke was thinned (phase
    # 6 step A, 2026-11-26), a 10-degree wobble at the ball's neck that the
    # Bold Italic's own v does not have; descended from that v
    "uni04AF": "ү: the Bold Italic's v run down (ITALIC_BOLD_RECIPES)",
    "uni04B1": "ұ: the bar on the Bold Italic's ү (ITALIC_BOLD_RECIPES)",
    "uni1D7D": "ᵽ: the bar on the Bold Italic's p (ITALIC_BOLD_RECIPES)",
    # ʡ ʢ: the bar on the Bold Italic's ʔ ʕ (2026-11-24: stroked whole, ʢ's
    # neck, the new ʔ's mirrored, came out with a 5.8-degree kink and five
    # wobbles where the Bold Italic's ʕ is clean)
    "uni02A1": "ʡ: the bar on the Bold Italic's ʔ",
    "uni02A2": "ʢ: the bar on the Bold Italic's ʕ",
    # ʝ ʲ: made on the Bold Italic's own j whatever the Italic's (its dot
    # set as j's, 2026-11-09, the rebuild was no longer taken and the
    # emboldened Italic letter came back, its spacing 19 and 11 wider)
    "uni029D": "ʝ: the crossed tail on the Bold Italic's j",
    "uni02B2": "ʲ: the Bold Italic's j made small",
    # ʊ: Ʊ made small, emboldened whole from the Italic's: its top-left
    # flag ran into the bowl and closed the counter (2026-11-09); made
    # small from the Bold Italic's Ʊ, which keeps the gap
    "uni028A": "ʊ: the Bold Italic's Ʊ made small",
    # and the middle tildes, at the slashes' weight (2026-10-28:
    # emboldened whole the tilde was heavier than the slashes, and ᵭ's upper
    # counter, small and tight, came out a triangle)
    **{name: f"{ch}: the tilde on the Bold Italic's {base}" for name, ch, base in (
        ("uni026B", "ɫ", "l"), ("uni2C62", "Ɫ", "L"), ("uni1D6C", "ᵬ", "b"), ("uni1D6D", "ᵭ", "d"),
        ("uni1D6E", "ᵮ", "f"), ("uni1D6F", "ᵯ", "m"), ("uni1D70", "ᵰ", "n"), ("uni1D71", "ᵱ", "p"),
        ("uni1D72", "ᵲ", "r"), ("uni1D73", "ᵳ", "ɾ"), ("uni1D74", "ᵴ", "s"), ("uni1D75", "ᵵ", "t"),
        ("uni1D76", "ᵶ", "z"), ("uni026B.sc", "ɫ.sc", "l.sc"))},
    # Ɯ, U twinned: its stems the Bold Italic U's (by strokes its own, its
    # third stem's edge unioned with U's crossed it in a step;
    # 2026-10-29)
    "uni019C": "Ɯ: the twin of the Bold Italic's U",
    # ǥ.sc: the bar on the Bold Italic's g.sc (emboldened whole and joined
    # to g.sc again, the two outlines nearly one, the union left 3 short
    # wobbles in the bowl by the bar and 27 nodes more: 2026-11-05)
    "uni01E5.sc": "ǥ.sc: the bar on the Bold Italic's g.sc",
    # n.sc: made from the Bold Italic's N as the Italic's from its N
    # (make_italic ITALIC_SC_RECIPES); stroked from the Italic's, the
    # diagonal stood 1.21 of h.sc (N's 0.77), the left foot lost its
    # bracket and the right stem's top bracket wobbled (2026-11-05)
    "n.sc": "n.sc: the Bold Italic's N enlarged",
    # ɴ, n.sc enlarged (data_regular.RECIPES): stroked from the Italic's, its
    # diagonal and feet came out as n.sc's did
    "uni0274": "ɴ: the Bold Italic's n.sc enlarged",
    # ʉ, the bar on u: u's knees drawn as the Italic turns (stroke_bold
    # KNEE_QUARTER); by strokes its own, the bar cutting the stem, its knee
    # stayed and its union with u left scraps (2026-10-29); its own recipe
    # (ITALIC_BOLD_RECIPES: the bar's weight)
    "uni0289": "ʉ: the bar on the Bold Italic's u (ITALIC_BOLD_RECIPES)",
    "uni0284": "ʄ: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, it lost its ɟ base and stayed light",
    "uni0290": "ʐ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the hook's counter closed",
    "uni0291": "ʑ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the loop's counter closed",
    "uni0255": "ɕ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the loop's counter closed",
    "uni04B2": "Ҳ: the tail on the Bold Italic's X; the Italic's tail emboldened, a kink where it meets the serif",
    "uni0273": "ɳ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the descender too light, the leg pinched",
    # ɻ: kept whole until 2026-11-26 (a step on the stem's right side at the
    # cut); emboldened whole, the hook's inside closed to a slit (the designer:
    # "should be rounder in the hook")
    "uni027B": "ɻ: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the hook's inside pinched",
    "uni0271": "ɱ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the hook too light, the leg notched",
    "uni0272": "ɲ: its own recipe (ITALIC_BOLD_RECIPES), ɧ's hook on n's first stem (2026-12-13)",
    "uni0267": "ɧ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the leg pinched above the hook",
    "uni0188": "ƈ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the hook a hairline pinched where it leaves c",
    "uni0187": "Ƈ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni0193": "Ɠ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni019D": "Ɲ: rebuilt cleanly on Bold Italic N (hook_n_stem cut widened to r + 320, T12 2026-12-12)",
    "uni0198": "Ƙ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni01B2": "Ʋ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni01B3": "Ƴ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni01B4": "ƴ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni028B": "ʋ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni2C73": "ⱳ: its own recipe (ITALIC_BOLD_RECIPES); emboldened or scaled from the Italic's, its curl closed on the ball",
    "uni01AC": "Ƭ: its own recipe (ITALIC_BOLD_RECIPES); the Italic's ball scaled up closed the curl",
    "uni0188.sc": "ƈ.sc: its own stroke and curl on the Bold Italic c.sc (ITALIC_BOLD_RECIPES); emboldened from the Italic's draft, its curl closed on the ball",
    "uni0199.sc": "ƙ.sc: made again from the Bold Italic's capital (derive.py's recipe); emboldened from the Italic's draft, its curl closed on the ball",
    "uni01A5.sc": "ƥ.sc: made again from the Bold Italic's capital (derive.py's recipe); emboldened from the Italic's draft, its curl closed on the ball",
    "uni01AD.sc": "ƭ.sc: made again from the Bold Italic's capital (derive.py's recipe); emboldened from the Italic's draft, its curl closed on the ball",
    "uni01B4.sc": "ƴ.sc: made again from the Bold Italic's capital (derive.py's recipe); emboldened from the Italic's draft, its curl closed on the ball",
    "uni0260.sc": "ɠ.sc: its own rising spur and curl on the Bold Italic g.sc (ITALIC_BOLD_RECIPES, matching ƈ.sc)",
    "uni029B": "ʛ: enlarged from the Bold Italic's ɠ.sc (matches ɢ from g.sc)",
    "uni0266.sc": "ɦ.sc: its own curl on the Bold Italic h.sc (ITALIC_BOLD_RECIPES); emboldened from the Italic's draft, its curl closed on the ball",
    "uni028B.sc": "ʋ.sc: made again from the Bold Italic's capital (derive.py's recipe); emboldened from the Italic's draft, its curl closed on the ball",
    "uni049A": "Қ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the curl notched",
    "uni0496": "Җ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the ball ran into the descender",
    "uni0497": "җ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, a stub at the descender",
    "uni049B": "қ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, crumbs of the cut at the descender",
    "uni04A3": "ң: its own recipe (ITALIC_BOLD_RECIPES); emboldened, a pinhole where the descender's curl meets its stroke",
    "uni0270": "ɰ: its own recipe (ITALIC_BOLD_RECIPES): ɯ, ɥ's descender",
    "uni2C64": "Ɽ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the tail left of the stem and heavier",
    "uni01AE": "Ʈ: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the tail left of the stem and heavier",
    "uni027D.sc": "ɽ.sc: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the tail left of the stem and heavier",
    "uni0288.sc": "ʈ.sc: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the tail left of the stem and heavier",
    # the currency bars on the Bold Italic's own letters (
    # 2026-11-08): emboldened whole, the stem and the S grew over the bars'
    # left ends, which no longer showed
    "uni20AE": "₮: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the bars hidden left of the stem",
    "uni0436.loclBGR": "ж.loclBGR: its own recipe (ITALIC_BOLD_RECIPES); the Italic's left a notch where l meets the stem",
    "uni20B4": "₴: its own recipe (ITALIC_BOLD_RECIPES); emboldened, the bars hidden left of the S",
    # ₵ ₿ (2026-11-12, on the sheet after the capitals' redraw): emboldened
    # whole (₵ the rounder way), ₵'s line bent 15 units and C's back got a
    # bump; ₿'s stubs grew into the stem's bracket and the bars
    "uni20B5": "₵: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the line bent and C's back bumped",
    "uni20A1": "₡: its own recipe (ITALIC_BOLD_RECIPES), its slashes on the Bold Italic's C (2026-12-10: emboldened whole it kept the old, wider C once C was narrowed)",
    "uni20BF": "₿: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the stubs ran into the stem and the bars",
    # ₲ (2026-12-02): emboldened whole, the Italic's gap of 40 closed and
    # the line ran into G's crossbar
    "uni20B2": "₲: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the line ran into the crossbar",
    # ₸ ₫ (family 8, 2026-12-01): emboldened whole the Italic's line grew less
    # than the letter: ₸'s 6-7 past T's arm (the rule 14), ₫'s 34 inside
    # đ's bowl (the rule: from its back)
    "uni20B8": "₸: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the line short of the arm's 14",
    "uni20AD": "₭: its own recipe (ITALIC_BOLD_RECIPES); follow_bases union against redrawn K split K's serif brackets",
    "uni20AB": "₫: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the line inside the bowl",
    # ɭ ʈ (2026-11-26): the stem on l's and t's since step C, the curl ɽ's at
    # that weight; it strays from the Italic's small curl emboldened, so the
    # closeness test took ʈ whole again
    "uni026D": "ɭ: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the ball ran into the stem",
    "uni0288": "ʈ: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the stem narrowed to the foot",
    "uni0256": "ɖ: its own recipe (ITALIC_BOLD_RECIPES); emboldened whole, the tail thin where it met the stem",
    "uni026C": "ɬ: its own recipe (ITALIC_BOLD_RECIPES), larger belt loop proportioned for Bold Italic l's stem",
    "uniA7AD": "Ɬ: its own recipe (ITALIC_BOLD_RECIPES), larger belt loop proportioned for Bold Italic L's stem",
    # Phase 11 Latin Extended-G (2026-12-19): no-cut attach recipes rebuilt on BI bases
    "u1DF04": "𝼄: BI ʟ with BI belt loop (ITALIC_BOLD_RECIPES)",
    "u1DF06": "𝼆: BI ʎ with continued right-leg belt loop (ITALIC_BOLD_RECIPES)",
    "u1DF0A": "𝼊: BI exclam keeping native dot + BI retroflex hook (ITALIC_BOLD_RECIPES)",
    "u1DF0B": "𝼋: BI ʃ with BI double bar (ITALIC_BOLD_RECIPES)",
    "u1DF0C": "𝼌: BI ʆ with BI double bar (ITALIC_BOLD_RECIPES)",
    "u1DF11": "𝼑: BI l with BI r fishhook shoulder (ITALIC_BOLD_RECIPES)",
    "u1DF12": "𝼒: BI ʤ with BI palatal hook (ITALIC_BOLD_RECIPES)",
    "uni02A4": "ʤ: BI d and BI ʒ by its recipe (ITALIC_BOLD_RECIPES), ʒ on d's exit hook; emboldened whole from the Italic's it stood 43 u off it (2026-12-20)",
    "u1DF13": "𝼓: BI ɬ with BI palatal hook along its rising exit stroke (ITALIC_BOLD_RECIPES)",
    "u1DF14": "𝼔: BI ŋ with BI palatal hook (ITALIC_BOLD_RECIPES)",
    "u1DF15": "𝼕: BI ɹ with BI palatal hook along its rising exit stroke (ITALIC_BOLD_RECIPES)",
    "u1DF16": "𝼖: BI ɾ (keeping drawn bottom foot serif) with BI palatal hook on right serif (ITALIC_BOLD_RECIPES)",
    "u1DF17": "𝼗: BI ʧ with BI palatal hook (ITALIC_BOLD_RECIPES)",
    "u1DF18": "𝼘: BI ʒ with BI palatal hook (ITALIC_BOLD_RECIPES)",
    "u1DF19": "𝼙: BI ʤ with BI retroflex hook (ITALIC_BOLD_RECIPES)",
    "u1DF1D": "𝼝: BI c running on over a low arch into the BI retroflex hook (ITALIC_BOLD_RECIPES)",
    "u1DF1A": "𝼚: BI ɨ with BI retroflex hook along its rising exit stroke (ITALIC_BOLD_RECIPES)",
    "u1DF1B": "𝼛: BI o with BI retroflex hook (ITALIC_BOLD_RECIPES)",
    "u1DF1E": "𝼞: BI s with BI crossing curl (ITALIC_BOLD_RECIPES)",
}

# the Bold Italic's curls over the top (ITALIC_BOLD_RECIPES): radii, turn and ball
CURL_CAP = {"r": (205, 185), "sweep": 190, "ball": 105}
CURL_ARM = {"r": (215, 195), "sweep": 190, "ball": 122}
CURL_LOW = {"r": (185, 165), "sweep": 190, "ball": 90}
# the Cyrillic descenders' Tail (Қ Җ җ ң, below): turning left from -150,
# the ball half the stroke, on the curl's parametric angle
BI_J_LOOP = (190, 165)
BI_DESC = {"turn": "cw", "start": -150, "ball_of": 0.5, "normal": False}


def run_b_serif(l, r, t):
    """Ꞵ (recipe_bands.Run, family 4, 2026-11-30): B's stem run on down
    straight (its foot serif cut away) to a serif standing 167 out on
    either side (the edges as copied, 294-582)"""
    return ([(-10000, -10000, l + 1, 120)],
            [("rect", (l, -413, r, 130), (0, 0), (1, 1, 0, 0)),
             ("rect", (l - 167, -480, r + 167, -413), (0, 0), (1, 1, 0, 0))])


# ₵ (cent_line): its line as far right of the C's middle (the back at 700
# to the top terminal's end) as ₲'s comes out, the Italic's emboldened;
# they stood 133 and 110 (2026-12-01)


def tugrik_bars(l, r):
    """₮: the bars centred on T's stem, standing out 150 a side at their
    middles, rising as the Regular's (0.48), as heavy as emboldened (104
    across) (copied: 685, the stem's middle as it stood, 541-828; now
    566-853, the bars 24 left)"""
    c = round((l + r) / 2)
    return 104, [((c - 305, 354), (c + 305, 646)), ((c - 305, 674), (c + 305, 966))]


def cent_line(l, r):
    """₵: the line 98 across as ₲'s comes out, straight, 112
    right of the C's middle (copied: 817-915, 133 right of C's middle)"""
    m = round((l + r) / 2) + 112
    return 98, [(m - 49, -180, m + 49, 1640)]


def guarani_line(l, r, bar):
    """₲: the line 98 across as ₵'s, its right edge 40 short of G's
    crossbar's left end (read at 620): the Italic's ₲ emboldened whole
    closed the Italic's gap of 40, its line running into the bar between
    590 and 650 (the designer, 2026-12-02). l, r as cent_line's, read for
    the line's height only."""
    right = round(bar) - 40
    return 98, [(right - 98, -180, right, 1640)]


def colon_slashes(l, r):
    """₡: the Italic's slashes as they stand to its C, 98 across as ₵'s,
    their feet 47 left and 253 right of the C's middle (copied: 686 and 986
    on a middle of 733; made of the Italic's numbers on this wider C they
    strayed from the ₡ emboldened whole, step B, 2026-11-18)"""
    m = round((l + r) / 2)
    return 98, [((m - 185, -150), (m + 155, 1610)), ((m + 80, -150), (m + 420, 1610))]


def tenge_line(l, r):
    """₸: the line over T's arm (read at 1425), 14 past each end as the
    Regular's and the Italic's, 72 thick as it came out emboldened"""
    return 72, [(round(l) - 14, 1490, round(r) + 14, 1562)]


def dong_line(l, r):
    """₫: the line from the bowl's back (đ's ink) to 7 past the foot's end
    at the baseline, as the Italic's, 76 thick as it came out emboldened
    (emboldened whole it stood 34 inside the bowl and 19 past the foot)"""
    return 76, [(round(l), -332, round(r) + 7, -256)]


def kip_bar(l, r):
    """₭: the horizontal bar across K (read at 714), 75 thick as it came out
    emboldened, 200 past the left stem and 265 past the right diagonal (matching
    HEAD's bar endpoints 68..1210 in the unslanted frame; built from Bold Italic
    K directly so K's redrawn serif brackets are not cut by follow_bases' union)"""
    return 75, [(round(l) - 200, 677, round(r) + 265, 752)]


def bitcoin_stubs(r):
    """₿: the stubs 96 across as emboldened, 104 apart (were 154: "closer")
    and 59 clear of the stem (read at 1300), clear of its bracket; only
    outside the B, 34 into its bars ("not impact the thickness of the
    outline of the B", 2026-11-12) (copied: 636 on a stem ending at 577)"""
    s = round(r) + 59
    return 96, [(s, 1400, s + 96, 1634), (s + 200, 1400, s + 296, 1634),
                (s, -200, s + 96, 34), (s + 200, -200, s + 296, 34)]


def hook_stem_top(l, r, t):
    """Ɓ Ɗ Ƥ (recipe_bands.Stroke, family 6, 2026-12-01): the stem rising
    to its top at its own weight, the curl (found on the stem at 1300,
    lighter than the stem: at the stem's 287 it closed its eye) leaving it
    on the left; only the top serif cut, from 1290 (under the bracket) and
    from a unit inside the stem's left edge (copied: 291 on stems of
    290-577)"""
    return ([(-10000, 1290, round(l) + 1, 10000)],
            {"at": ("y", 1300, "first"), "dir": 90, "turn": "ccw", "r": (200, 150),
             "sweep": 200, "ball": None, "t": (166, 60)})


def hook_h_stem_top(l, r, t):
    """Ɦ: hook_stem_top's, the serif cut right of the stem too, from a
    unit inside its right edge (whole units) to 880 (copied: 576)"""
    return ([(-10000, 1290, round(l) + 1, 10000), (math.floor(r) - 1, 1290, 880, 10000)],
            {"at": ("y", 1300, "first"), "dir": 90, "turn": "ccw", "r": (200, 150),
             "sweep": 200, "ball": None, "t": (166, 60)})


def hook_h_stem_top_sc(l, r, t):
    """ɦ.sc: Ɦ's on h.sc at the small caps' size, cut from 915 (the curl's
    radii a little larger than Ɦ's scaled, 0.725: Ɦ enlarged, its eye
    closed to a pinhole, as ƥ.sc's) (copied: 200 and 493 on h.sc's stem of
    199-494; whole units inside its right edge, 494.7)"""
    return ([(-10000, 915, round(l) + 1, 10000), (math.floor(r) - 1, 915, 684, 10000)],
            {"at": ("y", 940, "first"), "dir": 90, "turn": "ccw", "r": (165, 125),
             "sweep": 200, "ball": None, "t": (120, 48)})


def spur_terminal(l, r, t):
    """Ƈ (Ɠ: spur_terminal_right; recipe_bands.Stroke, family 5, 2026-11-30): the stroke rising
    from the terminal (read at 1320), 5 right of its centre, from 1290,
    within the terminal's ink, the cut 70 left of it from 1305 (the beak's remnant
    beside the neck; copied: 1305 and 1347 on terminals of 1244-1356 and 1278-1406)"""
    x = round((l + r) / 2 + 5)
    # (since 2026-12-12 C's beak runs at 14.9 deg, vertical in upright frame)
    return ([(x - 70, 1305, 10000, 10000)],
            [("line", ((x, 1290), (x, 1500), 66), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 1500, 66), "dir": 90, "turn": "cw", "r": (165, 150),
                       "sweep": 200, "ball": 85, "t": (66, 54), "lead": 10}, (0, 0), (1, 1, 0, 0))])


def hook_y_taper_bi(l, r, t):
    """ƴ (T12, 2026-12-12): smoothly taper Bold Italic y's right stem (measured
    at y=490, where the inner stem edge is vertical) down to 175 u at y=820 via
    vertical-tangent cubics (no bend thickening), then curl CW into a Didot hook."""
    cx = round((l + r) / 2, 1)
    w = 175
    x0, x1 = cx - w / 2, cx + w / 2
    poly = [
        (l, 490),
        (r, 490),
        ((r, 600), (x1, 710), (x1, 820)),
        (x0, 820),
        ((x0, 710), (l, 600), (l, 490)),
    ]
    return ([(round(l) - 20, 490, 10000, 10000)],
            [("poly", poly, (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", cx, 820, w), "dir": 90, "turn": "cw", "r": (205, 165),
                       "sweep": 190, "ball": 92, "t": (w, 58), "lead": 0}, (0, 0), (1, 1, 0, 0))])


def retroflex_taper_bi(l, r, t, y_cut=260, cut_l=-127, cut_r=163, depth=402,
                       sx=1.0, y_exit_lo=-10000, y_exit_hi=450, cut_right=10000, mirror=False, squash=1.0):
    """Retroflex family (2026-12-12): Bold's exact continuous one-way Didot
    retroflex hook (straight stem down to y=+56*sy, then one strictly convex
    cubic along the outer left edge slimming continuously to its slimmest right
    at the bottom turning point y=-depth, with Bold's teardrop ball)."""
    y_top = y_cut + 10
    sy = depth / 420
    x_bot = round(r + 87 * sx, 1)
    x_h1 = round(l + (x_bot - l) * 0.50, 1)
    # Straight stem from y_top down to y=56*sy (left) / y=-115*sy (right), then Bold's hook
    poly = [
        (l, y_top),
        (r, y_top),
        (r, round(-115 * sy, 1)),
        ((r, round(-265 * sy, 1)), (r, round(-366 * sy, 1)), (round(r + 69 * sx, 1), round(-366 * sy, 1))),
        ((round(r + 136 * sx, 1), round(-366 * sy, 1)), (round(r + 162 * sx, 1), round(-330 * sy, 1)), (round(r + 162 * sx, 1), round(-283 * sy, 1))),
        ((round(r + 162 * sx, 1), round(-264 * sy, 1)), (round(r + 159 * sx, 1), round(-240 * sy, 1)), (round(r + 149 * sx, 1), round(-203 * sy, 1))),
        ((round(r + 139 * sx, 1), round(-166 * sy, 1)), (round(r + 137 * sx, 1), round(-148 * sy, 1)), (round(r + 137 * sx, 1), round(-130 * sy, 1))),
        ((round(r + 137 * sx, 1), round(-72 * sy, 1)), (round(r + 180 * sx, 1), round(-46 * sy, 1)), (round(r + 236 * sx, 1), round(-46 * sy, 1))),
        ((round(r + 305 * sx, 1), round(-46 * sy, 1)), (round(r + 366 * sx, 1), round(-90 * sy, 1)), (round(r + 366 * sx, 1), round(-188 * sy, 1))),
        ((round(r + 366 * sx, 1), round(-329 * sy, 1)), (round(r + 195 * sx, 1), round(-420 * sy, 1)), (x_bot, round(-420 * sy, 1))),
        ((x_h1, round(-420 * sy, 1)), (l, round(-242 * sy, 1)), (l, round(56 * sy, 1))),
    ]
    c_stem = (l + r) / 2
    x0 = -10000 if cut_l <= -10000 else c_stem + cut_l
    x1 = 10000 if cut_right >= 10000 else c_stem + cut_right
    cuts = [(x0, -10000, x1, y_cut)]
    if cut_r < 10000:
        cuts.append((c_stem + cut_r, y_exit_lo, 10000, y_exit_hi))
    if mirror:  # ɧ ɱ ɲ (2026-12-13): curling left, mirrored about the stem's
        # centre; `squash` draws what lies below the baseline towards the
        # hook's bottom (ɧ: the ball 73 under the left stem's foot, was 44)
        poly = [tuple((round(l + r - q[0], 1), q[1] if q[1] >= 0 else round(-depth + (q[1] + depth) * squash, 1))
                      for q in pt) if isinstance(pt[0], tuple)
                else (round(l + r - pt[0], 1), pt[1] if pt[1] >= 0 else round(-depth + (pt[1] + depth) * squash, 1))
                for pt in poly]
    return (cuts, [("poly", poly, (0, 0), (1, 1, 0, 0))])


def spur_terminal_right(l, r, t):
    """Ɠ: spur_terminal's stroke and cut, placed from the terminal's right
    edge, 58 inside it (where spur_terminal's centre + 5 put it on G's
    terminal of 1186.5-1313.4 at 1320). At 1320 G's spur is 7 units above
    its foot, where its inner edge moves with the foot's rounding (the
    foot's curvature joined evenly, 2026-12-02: the inner edge 11 units
    right at 1320, the stroke 6 with it, a crumb at the spur's top); its
    right edge holds."""
    x = round(r - 58)
    return ([(x - 10, 1320, 10000, 10000)],
            [("line", ((x, 1290), (x, 1500), 53), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", x, 1500, 53), "dir": 90, "turn": "cw", "r": (215, 165),
                       "sweep": 200, "ball": 85, "t": (53, 45), "lead": 10}, (0, 0), (1, 1, 0, 0))])


def spur_terminal_c_sc(l, r, t):
    """ƈ.sc and ɠ.sc (updated 2026-12-12): rising stroke and concave terminal taper read from
    c.sc/g.sc's upper-right terminal at y=1000 (upright frame), running along its
    14.82 deg right-edge slope (-0.0071) into the curl at y=1110."""
    r935 = r + (1000 - 935) * 0.0071
    r1110 = r - (1110 - 1000) * 0.0071
    cx0 = round(r935 - 26.5)
    cx1 = round(r1110 - 26.5)
    rx = round(r1110)
    lx = round(l - 20)
    return ([(round(r - 22), 955, 10000, 10000), (lx, 950, cx1, 10000)],
            [("line", ((cx0, 935), (cx1, 1110), 53), (0, 0), (1, 1, 0, 0)),
             ("poly", [(lx, 900), (rx, 900), (rx, 1085), (cx1 - 26, 1085),
                       ((cx1 - 26, 1030), (round((lx + cx1 - 26) / 2), 960), (lx, 950))],
              (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", cx1, 1110, 53), "dir": 90, "turn": "cw", "r": (130, 115),
                       "sweep": 200, "ball": 66, "t": (53, 45), "lead": 10},
              (0, 0), (1, 1, 0, 0))])


def bar_t_left(l, r, t):
    """Ƭ (family 5): T's bar (read upward at x 500) run on left at its own
    weight from its centre, the stub of its top-left serif cut away up to
    the bar's underside (copied: 1393 and 82 on a bar of 1352-1434)"""
    y = round(l + r) / 2
    return ([(-10000, 800, 420, 10000), (420, 1150, 495, round(l))],
            [("line", ((680, y), (200, y), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 200, y, t), "dir": 180, "turn": "ccw", "r": (135, 125), "sweep": 190,
                       "ball": 90, "t": (133, t), "lead": 10, "cuts": [(200, 1300, 10000, 10000)]},
              (0, 0), (1, 1, 0, 0))])


def bar_t_left_sc(l, r, t):
    """ƭ.sc (the designer, 2026-11-30: built on t.sc; rebuilt from the
    Italic's recipe, placed on the Italic's lighter t.sc, it notched above
    the bar and stepped under it): Ƭ's recipe above at the small caps'
    height (1040 / 1434 = 0.725), counted from t.sc's stem (406 at 900):
    t.sc's bar (read upward at x 720, right of the stem where it runs
    level: at 400, in the bracket, it read 93 for 81) run on left at its own weight, its
    left serif (hanging to about 610) cut from 550, the stub of it under
    the bar cut up to the stem (400; to 356, a knob of its bracket stood
    under the thinner run-on)"""
    y = round(l + r) / 2
    return ([(-10000, 550, 302, 10000), (302, round(l) - 146, 400, round(l))],
            [("line", ((490, y), (142, y), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 142, y, t), "dir": 180, "turn": "ccw", "r": (98, 91), "sweep": 190,
                       "ball": 65, "t": (96, t), "lead": 10, "cuts": [(142, y - 68, 10000, 10000)]},
              (0, 0), (1, 1, 0, 0))])


def hook_w_arm_sc(l, r, l2, r2, t):
    """ⱳ.sc (the designer, 2026-11-30: as Ⱳ, its hook up to the serifs):
    the Italic's recipe at this weight, on the Bold Italic's w.sc. Its last
    arm (read at 600 and 650, cut from 720 below its flare, between the
    middle serif and the arm) run on along its slant to where the curl
    leaves it, the curl's top on the serifs (1040). Rebuilt from the
    Italic's recipe its ring and ball, sized for the Italic's thinner arm,
    shut into a blob on this one"""
    at = 930
    c, k = round(l + r) / 2, ((l2 + r2) - (l + r)) / 2 / 50
    d = round(math.degrees(math.atan2(1, k)), 1)
    w = round(t * math.sin(math.radians(d)) * 2) / 2  # (the arm's width across it, not level)
    return ([(1060, 720, 10000, 10000)],
            [("line", ((c, 600), (round(c + (at + 9 - 600) * k, 1), at + 9), w), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", round(c + (at - 600) * k, 1), at, w), "dir": d, "turn": "cw",
                       "r": (135, 125), "sweep": 210, "ball": 58, "t": (w, 42), "lead": 10}, (0, 0), (1, 1, 0, 0))])


# Family 7 (2026-12-01): the hook at the baseline of z, as the
# Italic's (data_italic.hook_z): the base's bottom stroke read upward
# where the hook leaves it; drawn at (1, 1), so t is its width

def hook_z(l, r, t):
    """ʐ: z's bottom stroke (read at the cut, 660) turning down from its
    centre at its own thickness into the stem (copied: 40 and 125 on a
    stroke of -15..137, 151: the turn's lower edge 11 under z's from
    the cut back, a sag)"""
    y = round((l + r) / 2, 1)
    return ([(660, -10000, 10000, 400)],
            [("curl", {"at": ("pt", 660, y, t), "dir": 0, "turn": "cw",
                       "r": (150, 120), "sweep": 90, "ball": 30, "t": (225, t)},
              (0, 0), (1, 1, 0, 0)),
             ("line", ((810, -60), (810, -300), 225), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 810, -300, 225), "dir": 270, "turn": "ccw",
                       "r": (180, 140), "sweep": 150, "ball": 95, "t": (225, 60)},
              (0, 0), (1, 1, 0, 0))])


ITALIC_BOLD_RECIPES = {
    # ᵹ (the designer, 2026-12-21, proofs/2026-12/p11-insular-g-bold-2026-12-21.pdf): as the
    # Bold's, lighter and its loop's top left rounder than the Regular's construction
    # the counter's arch started further right and leaving its side along it (the designer,
    # 2026-12-21, proofs/2026-12/p11-insular-g-bold-counter-2026-12-21.pdf t1, the join smoothed):
    # its top left was a square turn (handles 9 and 160 in ᵹ.sc), a bump at the join
    "ᵹ": ("insular", "ʒ", {"thick": 0.78, "hair": 1.05, "side": 0.5, "iside": 0.55,
                           "ishift": 70, "apex": 120, "ireach": 150, "tangent": 60}),
    # в (Bulgarian): the Italic's construction (data_italic, 2026-12-17) on the Bold Italic's b, in
    # the unslanted frame at its weights: the loop rising from the stem's middle (269.75, 269.6 wide)
    # at 1149.5 on an ellipse (272.4, 293.01; as wide in the bowl as the Italic's), 54.98 across (b's
    # bowl top at the junction), top 1470; the junction hairline 829-883.98 from the stem to the top
    # of b's inner bowl curve (623, 829), tangent to it and to the loop's floor; b's arch cut away, the
    # counter's wall on the stem's inner line (404.59 at 1149.5, leaning as b's: 406.5 at 900) down to
    # 264.5, then one arc (r 340) into b's inner curve at (465.84, 80), tangent where it turns 32.9
    # degrees (a straight wall run on into b's long curve drifts: stem_lines' bend)
    "в.loclBGR": ("attach", "b", ("x", [(-BIG, 1149.5, BIG, BIG), (400, 80, 623, 1149.5)],
                                  [("curl", {"at": ("pt", 269.75, 1149.5, 269.6), "dir": 90, "turn": "cw",
                                             "r": (272.4, 293.01), "sweep": 270, "ball": "end",
                                             "t": (269.6, 54.98)}, (0, 0), (1, 1, 0, 0)),
                                   ("line", ((300, 856.49), (623, 856.49), 54.98), (0, 0), (1, 1, 0, 0)),
                                   ("poly", [(380, 1149.5), (404.59, 1149.5), (411.37, 264.5),
                                             ((411.37, 199.0), (430.29, 134.95), (465.84, 80)),
                                             (465.84, 70), (420, 70), (380, 300)], (0, 0), (1, 1, 0, 0))])),
    # ₾: the Regular's (data_regular.lari) on the Bold Italic's C and L, the
    # bars 75, as ₴'s; the advance 1600, C's side bearings in sum (145 and 0
    # to C's 187 and -42: its ink stands 42 left of C's)
    "₾": ("attach", "space", lari(75, 1600)),
    # ʉ: the bar on the Bold Italic's u (ITALIC_BOLD_REBUILD) as heavy and
    # long as emboldened, as ɨ's: the Italic's 56 and AY, its overhang
    # less by about half of AX (the stems are wider)
    "ʉ": ("bar", "u", ("x", None, None, 143, 56 + AY)),
    # ᴃ: sit on Bold Italic ʙ's crossbar at y=465 (at 480 it straddled the bowl
    # gap and failed union), at Bold Italic's x-bar thickness
    "ᴃ": ("bar", "ʙ", ("x", 465, "all", (150, 260), 56 + AY)),
    "ᵼ": ("bar", "ɩ", ("x", None, "all", (80, 110), 56 + AY)),
    "ᵿ": ("bar", "ʊ", ("x", None, "all", (85, 85), 56 + AY)),
    # ǥ.sc: the bar on the Bold Italic's g.sc (ITALIC_BOLD_REBUILD) at the
    # Italic's 60 and AY, as heavy as emboldened (69; at 60 it stood lighter
    # than g.sc's own bar, 64, as Ǥ's does not: 76 against G's 73)
    "ǥ.sc": ("bar", "g.sc", ("s", 190, "last", None, 60 + AY)),
    # Ⱦ ⱦ.sc: the slash hid in the T's arm and stem, only its ends showing
    # ("the bar is not very visible", 2026-11-09): wider (0.15 of the ink's
    # width further out each side) and 60 lower, flatter, so it crosses the
    # white under the arm and beside the stem, a quarter heavier than the
    # Regular's (chosen 2026-11-09 from heavier x1.5, x2); its top at the
    # top line as before (40 higher, its square end stood a peak on it).
    # T12 (2026-11-29, the designer): out above the top as the Regular's
    # and the Italic's (1560), as Charis and Libertinus; it ended on it
    "Ⱦ": ("slash", "T", ("c", "box", 0.10, -140, 0.90, 1560, 96)),
    # ⱦ.sc's right end 0.90 -> 0.95, ȼ.sc's (the Italic's recipe) 0.78 ->
    # 0.82 (2026-11-23): on the small caps fitted from their drafts the
    # ends crossed t.sc's bracket and c.sc's terminal where they bend, a
    # sliver and a knot of nodes; further out they pass through clean
    # (ⱦ.sc at 0.80/0.85 a pinhole under the bar, at 1.0 the bar's corner cut)
    "ⱦ.sc": ("slash", "t.sc", ("s", "box", 0.10, -120, 0.95, 1110, 83)),
    "ȼ.sc": ("slash", "c.sc", ("s", "box", 0.25, -90, 0.82, 1130)),
    # ⱦ: emboldened whole its slash kept the Regular's thickness, too light
    # (55): a quarter heavier, as Ⱦ ⱦ.sc's, where the Italic's runs (chosen
    # 2026-11-09 from 69 / 83, each also lower and longer)
    # right end 0.95 -> 0.80 (2026-11-20): at 0.95 the slash's right edge ran
    # into the bar's corner (a 55-unit step: the same at 0.88-0.92) and the
    # counter it makes with the stem was a pinhole (2400, MIN_PIECE 3000); at
    # 0.80 the tip leaves the bar's top clear of its end; the top stays 960
    # top end longer (the designer, 2026-12-10): 0.84, 1030, the same angle,
    # about 70 units further past the bar
    "ⱦ": ("slash", "t", ("x", "box", 0.05, -80, 0.84, 1030, 69)),
    # ƭ: the hook cut at 1100, not the Regular's 900: at 900 the Bold Italic t's
    # cut leaves a notch (394,1218) and a pinhole, at 1000 it takes the crossbar
    "ƭ": ("hook", "t", ("x", "up-right", "first", 1100, 300, 0)),
    # ɉ: the bar on the Bold Italic's j (ITALIC_BOLD_REBUILD), centred as
    # the Italic's, widened to match T12 Regular/Bold (2026-12-11);
    # j_bar.py then sets its arms to RATIO * thickness (150 a side)
    "ɉ": ("bar", "j", ("x", None, "all", (150, 150), 56 + AY)),
    # ɟ: the bar centred on the Bold Italic's dotless j (ITALIC_BOLD_REBUILD,
    # 2026-12-04: 158 each side, 64 thick as ᵽ's; proofs/2026-12/bi-drawn-audit-2026-12-04.pdf)
    "ɟ": ("bar", "uni0237", ("x", 442, "all", (158, 158), 64)),
    # ʝ: the Italic's crossed tail, its line run on 90 to the right: on the
    # Bold Italic's wider stem the Italic's end (580,-110) stood out only a
    # few units past the stem ("it kind of sticks out, but not very
    # saliently", 2026-11-26); as heavy as emboldened
    # (2026-12-09, the designer: as the capital) the Italic's new ʝ: j's stem at
    # its full width into Ʝ's loop below the baseline, the stroke across it
    "ʝ": ("attach", "j", Run("j", -4, lambda l, r, t: run_j_loop_low(l, r, t, BI_J_LOOP), frame="c")),
    # ʝ.sc: likewise (the designer, 2026-11-30: "the final stroke after
    # the hook should be longer"): emboldened from the Italic's draft, the
    # widened stem left its tail 10 units out (Ʝ's 58); its square end run
    # on 50 along the stroke, below the baseline (chosen over a flatter
    # stroke ending on it)
    "ʝ.sc": ("attach", "uni029D.sc", RunOn("uni029D.sc", 60, 50)),
    # ұ: the bar on the Bold Italic's ү (ITALIC_BOLD_REBUILD) where and as
    # heavy and long as emboldened (centre -196, 66, 143 | 144 out): stroked
    # whole its stem below the bar came out 4 units thinner than ү's, a step
    # at the bar, and lost ү's left foot bracket (2026-11-26, the designer)
    # ү: the Italic's recipe on the Bold Italic's v and p, p's foot serif
    # 40 shorter on the right (288 past the stem against 146 on the left,
    # twice; the Italic's 1.7 times: "much longer than the one on the
    # left", the designer 2026-11-26); ұ follows
    "ү": ("descend", "v", ("x", "p", None, 40)),
    "ұ": ("bar", "uni04AF", ("x", -196, "all", (144, 144), 66)),
    # ɏ: the bar standing out on both sides, as the Italic's (the designer, 2026-12-21)
    "ɏ": ("bar", "y", ("x", None, "all", (190, 190), 56 + AY)),
    # Ƶ ƶ ƻ: the bars a quarter heavier than the Bold Italic's other bars (72/64/68 looked thin;
    # the designer, 2026-12-21)
    "Ƶ": ("bar", "Z", ("c", None, None, None, 90)),
    "ƶ": ("bar", "z", ("x", None, None, None, 80)),
    "ƶ.sc": ("bar", "z.sc", ("s", None, None, None, 84)),
    "ƻ": ("bar", "two", ("c", 624, None, None, 90)),
    # ᵽ: the bar on the Bold Italic's p (ITALIC_BOLD_REBUILD) where and as
    # heavy and long as emboldened from the Italic's (centre -286, 64, 125 |
    # 171 out: over the foot serif's centre, as the Italic's recipe sets
    # it); joined to p, the emboldened bowl crossed p's and the union split
    # its curve at 419,40 with a 2.5-degree kink (2026-11-26)
    # T12 (2026-11-29, the designer): across the bowl at the bar height,
    # as the Regular's and the Italic's (their overhang), as Charis and
    # Noto; it crossed the stem under the baseline
    "ᵽ": ("bar", "p", ("x", None, "all", (120, 100), 64)),
    "ɫ": ("midtilde", "l", ("x", None, None, 60)),
    "ᵱ": ("midtilde", "p", ("x", "desc", None, 16, 44)),  # the T12 60 split 44|16, the tilde centred on the heavier stem (designer 2026-12-15)
    # ᵵ: on the heavier stem the Italic's 20|20 still stood 42 left; all 40 on the right
    "ᵵ": ("midtilde", "t", ("x", None, None, 40, 0)),
    # ǥ: the Italic's bar on the Bold Italic's g, its right end 40 further
    # out (110, the Italic's 70: "extend a bit to the right", the designer
    # 2026-11-26); 56 thick, as the Italic's recipe scaled gave it
    "ǥ": ("bar", "g", ("x", -130, "all", (200, 110), 56)),
    # ʄ: keep ɟ's descender and stem at this weight. Its entry stroke and
    # bar ends are cut away; the new bar is centred on the extended stem.
    # At y=600 the upright ɟ stem spans about 335..586. The light recipe's
    # 351..495 extension and 500-unit cut no longer fit that stem.
    # The hook follows the old open counter and rounded terminal, with a
    # continuous inner return. A narrow elliptical curl pinches the counter
    # and leaves a lump where its terminal overlaps. These upright curves
    # join the retained stem gradually and keep the old right edge.
    # 848 minus the inherited 130-unit left adjustment and the 38-unit
    # Bold cut keeps the 680-unit advance.
    "ʄ": ("attach", "uni025F", ("x", [(-10000, 600, 10000, 10000), (-10000, 475, 300, 10000),
                                       (-10000, 410, 330, 474), (590, 410, 10000, 474)],
                                 [("poly", [
                                      (335, 550),
                                      (335, 900),
                                      ((335, 1000), (339.45, 1055), (339.73, 1146)),
                                      ((340.0, 1237), (508.44, 1309), (617.44, 1309)),
                                      ((710.44, 1309), (867.57, 1257), (889.03, 1178)),
                                      ((910.23, 1100), (845.52, 1029), (756.52, 1029)),
                                      ((706.52, 1029), (649.54, 1051), (641.12, 1082)),
                                      ((631.88, 1116), (667.57, 1165), (652.62, 1220)),
                                      ((648.82, 1234), (641.37, 1243), (617.37, 1243)),
                                      ((565.37, 1243), (581.78, 1201), (581.73, 1146)),
                                      ((581.91, 1057), (586, 1000), (586, 900)),
                                      (586, 550),
                                  ], (0, 0), (1, 1, 0, 0)),
                                  ("rect", (201, 414, 721, 470), (0, 0), (1, 1, 0, 0))], 848)),
    # the curls over the top (Ƈ Ɠ ƈ Ƙ Ʋ Ƴ ƴ ʋ ⱳ): the Italic's, at this
    # weight; the Italic's balls (its case's, derive.ball_for) closed the
    # Italic's small curls once their strokes were this heavy (2026-10-27):
    # the curls wider and turned less, the balls as large as leaves their
    # counters open (CURL_CAP, CURL_LOW; the drawn c's is 121, J's 143)
    # ƈ: the Italic's (c's top hairline rising from where its ball was into
    # a hook), its stroke as heavy as the Bold Italic's arch there (55):
    # emboldened whole, the hook stayed a hairline, pinched where it left c
    "ƈ": ("attach", "c", ("x", [(552, 450, 10000, 10000), (490, 450, 565, 818)],
                          [("line", ((532, 855), (580, 1100), 60), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 580, 1100, 60), "dir": 75, "turn": "cw", "r": (150, 135),
                                     "sweep": 200, "ball": 80, "t": (60, 46), "lead": 10}, (0, 0), (1, 1, 0, 0))])),
    # Ƈ Ɠ: the Italic's, the stroke and hook at this weight; the stroke from
    # y0, within the terminal's ink (Ɠ's from 1320 left a notch on the faired
    # G, fair_arcs, 2026-10-28)
       # (C and G moved 145 and 148 in phase 6's step B, 2026-11-17; the
       # stroke's x with them, step D; the cut and the stroke's foot found
       # again on the wider terminals, a notch and a step at the old ones:
       # cut from x - 10 above 1320, the stroke from 1290; Ƈ's 70 and Ɠ's
       # 60 further right, their right edge running on from the terminal's
       # as in the Italic: before, the terminal's top stood out beside the
       # stroke as a shelf (Ƈ at 60 still 31 units of it), Ɠ's left edge
       # stepped at 75 and more, 2026-11-22)
    "Ƈ": ("attach", "C", Stroke("C", 1320, spur_terminal)),
    "Ɠ": ("attach", "G", Stroke("G", 1320, spur_terminal_right)),
    # Ƭ: the Italic's, its strokes at this weight (as rederive scales them)
    # and its ball as large as the curl takes with no notch (80-90 at 180-200
    # degrees; the case's, 96, notched it): the Italic's smaller one (65)
    # scaled up would close the curl
    # The bar run on 220 units left before it curls, as the Italic's
    # (2026-11-06: the left arm short against the right, 196 against
    # 641; at 0.8 too long, now about 0.65): the T's own bar (1352-1434, 82)
    # from the stem, the stub of its top-left serif under it cut away (to
    # 495, where the underside runs level; these numbers are the recipe's
    # frame, the T as rederive meets it, 172 units left of the saved T's):
    # left there, the edge sank along the bar and climbed the stub again, a
    # wobble. Cut to 662 it took the stem's left side, a step
    "Ƭ": ("attach", "T", Stroke("T", 500, bar_t_left, across=True)),
    "ƭ.sc": ("attach", "t.sc", Stroke("t.sc", 720, bar_t_left_sc, across=True, frame="s")),
    "ⱳ.sc": ("attach", "w.sc", Stroke("w.sc", 600, hook_w_arm_sc, at2=650, frame="s")),
    # ƈ.sc ɠ.sc: derive's curl on c.sc g.sc, its ring at this weight as Ƈ's
    # (thin, 45 across its top) with a smaller ball (75): at the scaled
    # stroke and the case's ball the hook's inside closed to a straight
    # slant (2026-11-06: "not very round"). It leaves the top
    # stroke further left (720) and flatter (35 degrees), turning further:
    # from 782 at 70 degrees it rose off the stroke with a dip outside and
    # a cusp inside ("badly attached")
    # ɠ.sc: rising spur and curl on g.sc's 14.82 deg terminal, matching ƈ.sc and Ɠ (2026-12-12)
    "ɠ.sc": ("attach", "g.sc", Stroke("g.sc", 1000, spur_terminal_c_sc, frame="s")),
    # ƈ.sc: as Ƈ, a stroke straight up from the terminal into the curl
    # (2026-11-23, "it should go up, and not sideways", as ɠ.sc's): the
    # curl on c.sc's top, as ɠ.sc's recipe (shifted 116 with c.sc's
    # terminal), ran out sideways, since c.sc's top dips into its terminal where
    # g.sc's does not. The stroke's right edge runs on from the terminal's
    # (1110), the terminal's top cut away left of it and drawn again as a
    # concave taper from its left edge (980) into the stroke: left standing,
    # its flat top was a shelf beside the stroke. The stroke's foot 14 to
    # the right, along the terminal's edge (upright, it leans 4.5 degrees):
    # plumb, the edges met at a 3.1-degree kink
    "ƈ.sc": ("attach", "c.sc", Stroke("c.sc", 1000, spur_terminal_c_sc, frame="s")),
    # Ƙ Ƴ: the arm cut below its flare into the serif (its own width there),
    # running on in its own direction; Ʋ: U's right stem.
    # 2026-11-12 ("the arm leading to the hook is not good"; version C of
    # proofs/2026-11/bold-italic-hook-arms-2026-11-12.pdf, for Ʋ version D): Ƙ Ƴ's
    # hook at the arm's own thickness all round, as the Italic's ⱳ (it was
    # 132 and 103 on the sides, 67 and 59 on top, on an arm of about 98);
    # the curl begun 14 degrees back in the arm ("lead"): the arm is cut
    # level, the curl starts square to its direction, and the wedge between
    # was missing on the upper side (a ledge of 24 units, 72 at the arm's
    # thickness); a larger curl and ball (CURL_ARM). Ʋ: 100 on the sides
    # for 139 where the curl leaves the thin stem (a thickening there), 80
    # on top: at the stem's own thickness its top stood too tight and
    # closed the eye; no lead (on an upright stem a jog of 7 units)
    "Ƙ": ("curl", "K", ("c", [(870, 1145, 10000, 10000)],
                        {"at": ("y", 1145, "last"), "dir": 43.0, "turn": "cw", **CURL_ARM, "lead": 14})),
    # Ɓ Ɗ Ƥ: the Italic's recipe (the stem rising through the top serif and
    # curling over to the left), the serif cut from 1290 a unit inside the
    # stem's left edge, 290 here (266 once spaced): the Italic's cut at 300
    # took 11 units off the stem, a step where the curl begins (
    # 2026-11-05, on ɦ). The stem's edges read (recipe_bands.Stroke, family 6)
    **{ch: ("curl", base, Stroke(base, 1280, hook_stem_top, pick=0))
       for ch, base in (("Ɓ", "B"), ("Ɗ", "D"), ("Ƥ", "P"))},
    # Ɦ: as the Bold Italic's Ɓ (the Italic's recipe for Ɓ Ɗ Ƥ): the stem
    # rising to its top at its own weight, the curl leaving it on the left;
    # only the serif cut, left of the stem and right of it: from 1290 (the
    # bracket begins at 1297) a unit inside the stem's edges, 290 and 577 in
    # the frame the recipes are drawn in here (553 once the Bold Italic is
    # spaced; cut at 553, the step left in the stem was cleaned into an
    # edge leaning 5 degrees in). The Italic's Ɦ curls the whole stem over: at
    # the Italic's 164 it stepped 45 units in on both sides of the Bold
    # Italic's 287 stem (ɦ.sc alike), at 287 it closed its eye
    # (2026-11-05)
    # Ꞵ: B's stem running on down at its own weight (the Italic's 166-unit
    # descender stood 120 units lighter than the Bold Italic's 288 stem,
    # 2026-11-08): the stem's edges 294 and 582 in the recipe
    # frame (150-438 upright), cut a unit inside below the foot's bracket;
    # the foot serif as B's own, 67 tall, overhanging the stem 167 a side
    # Bulgarian ж: the Bold Italic ж's stem (715-949 where this runs,
    # before the letters are spaced; the mirrored ж, make_italic.mirror_zhe)
    # run up into l's (144-380: centred on it, 570 right) by a piece
    # widening from the one to the other, l's top above it (the Italic's
    # cut and place left a notch at the stem's right edge;
    # 2026-11-08). Since 2026-11-30 as the Italic's (recipe_bands.Graft, as
    # ɺ): l at its own size on the stem's left edge, trimmed to its width at
    # the cut, the stem straight up (the piece made it a wedge, 227 to 267)
    "ж.loclBGR": ("attach", "uni0436", Graft("uni0436", "l", 800, 1000, clip=790, pick=2, above=True, scale="trim",
                                             cuts=((-230, 800, 230, BIG),))),
    # ₮ ₵ ₡ ₿ ₸ ₫ read their letters (recipe_bands.Lines, family 8, 2026-12-01:
    # proofs/2026-12/currency-measured-2026-12-01.pdf); ₩ is the
    # Italic's emboldened whole (₲ was too, until its line ran into the
    # bar, 2026-12-02), ₸ ₫ (their lines then grew less than the letter)
    # their own. ₮ is marked drawn (2026-11-08) and kept: its
    # bars stand 25 left of the stem; its recipe reads T for when it is not
    "₮": ("lines", "T", Lines("T", ((600, 0, 0), (600, 0, 1)), tugrik_bars)),
    "₵": ("lines", "C", Lines("C", ((700, 0, 0), (1380, -1, 1)), cent_line)),
    "₲": ("lines", "G", Lines("G", ((700, 0, 0), (1380, -1, 1), (620, -1, 0)), guarani_line)),
    "₡": ("lines", "C", Lines("C", ((700, 0, 0), (1380, -1, 1)), colon_slashes)),
    "₿": ("lines", "B", Lines("B", ((1300, 0, 1),), bitcoin_stubs)),
    "₸": ("lines", "T", Lines("T", ((1425, 0, 0), (1425, -1, 1)), tenge_line)),
    "₭": ("lines", "K", Lines("K", ((714, 0, 0), (714, -1, 1)), kip_bar)),
    "₫": ("lines", "dcroat", Lines("dcroat", ((None, 0, 0), (20, -1, 1)), dong_line, frame="x")),
    # ₴: Ƨ (the Bold Italic's S mirrored) with its bars standing out on
    # both sides: the S's outer edges at the bars are 158 and 210 on the
    # left here, the bars stand out about 140-150 on both sides, 75 thick as
    # emboldened; all moved 57 right and the advance set (1467) for side
    # bearings of about 45 by the bar's thin end and the old 54 on the right
    "₴": ("attach", "space", ("c", [], [("S", (-10000, -10000, 10000, 10000), (0, 0), (-1, 1, 1309, 0)),
                                        ("rect", (77, 536, 1297, 611), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (117, 851, 1262, 926), (0, 0), (1, 1, 0, 0))], 1447)),
    "Ꞵ": ("attach", "B", Run("B", 200, run_b_serif, frame="c")),
    "Ɦ": ("curl", "H", Stroke("H", 1280, hook_h_stem_top, pick=0)),
    # ɦ.sc: as Ɦ, drawn on h.sc at the small caps' size (its stem's edges
    # read under the bracket, 880; 199 and 494 here, 175 and 470 once spaced)
    "ɦ.sc": ("curl", "h.sc", Stroke("h.sc", 880, hook_h_stem_top_sc, pick=0)),
    "Ʋ": ("curl", "U", ("c", [(950, 1200, 10000, 10000)],
                        {"at": ("y", 1200, "last"), "dir": 90, "turn": "ccw", **CURL_ARM, "t": (100, 80)})),
    "Ƴ": ("curl", "Y", ("c", [(800, 1240, 10000, 10000)],
                        {"at": ("y", 1240, "last"), "dir": 58.9, "turn": "cw", "r": (235, 195),
                         "sweep": 185, "ball": 122, "lead": 10})),
    # ƴ (T12, 2026-12-12): smooth cubic taper of y's right arm into a 175 u hook
    # (avoids the thickening shoulder where full 246 u stem curled over)
    "ƴ": ("attach", "y", Stroke("y", 490, hook_y_taper_bi, pick=-1, frame="x")),
    "ɬ": ("attach", "l", Stroke("l", 740, belt_bold_l, pick=0, frame="x")),
    "Ɬ": ("attach", "L", Stroke("L", 740, belt_bold_L, pick=0, frame="c")),
    # Ɲ (T12, 2026-12-12): own recipe so STROKE_KEY=(1,1) keeps N's 118 u thin
    # left stem exact instead of hitting derive.scaled's 100-unit stem threshold
    "Ɲ": ("attach", "N", Stroke("N", 300, hook_n_stem, pick=0, frame="c")),
    # ᵰ (T12, 2026-12-12): shifted -10 u off n's (1048,498) curve node so the
    # wider midtilde does not leave a 2 u stub at the union
    "ᵰ": ("midtilde", "n", ("x", 430)),
    # ʋ: a short hook over the stem, ending in a ball hanging from its outer
    # edge, as on r (2026-10-29: curling on, 190 degrees, the
    # ring lay on the left stem's hook and closed the top; narrower, its
    # eye closed to a slit). The stem thins into it so the hook stands
    # apart (the designer, 2026-12-02; it ran in at its full 251): u's stem
    # cut at 399, a "taper" run upward (over -30) from 400 to the ring's
    # 175 at 700, its outer edge on the stem's (993 in the frame), the
    # inner one coming in over the 300 units (from 450 it stood in a
    # shoulder; from 340 it ran into the crotch). Rings of 160 170 180-205
    # left a 2-unit crumb where the ball meets the ring's top (stub).
    # Sheet: proofs/2026-12/bi-v-hook-taper-2026-12-02.pdf
    "ʋ": ("attach", "u", ("x", [(700, 395, BIG, BIG)],
                          [("taper", (396, 860, (936.5, 175, 700), "both", (0, -1), -30), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 936.5, 700, 175), "dir": 90, "turn": "ccw", **CURL_LOW,
                                     "sweep": 105, "ball": 95, "t": (175, 62), "normal": "parametric"},
                            (0, 0), (1, 1, 0, 0))])),
    # ⱳ: the Italic's, on the Bold Italic's arm, cut below where it flares
    # (1312-1404 at 600) and narrowing to the curl's stroke (a straight
    # stroke at the curl's width stepped 36 units aside of the arm at 645);
    # the ball 95, as the other x-height curl (80 stood thin:
    # 2026-11-08). The finished ⱳ is drawn (its arm evened by hand, kept)
    "ⱳ": ("attach", "w", ("x", [(1000, 600, 10000, 10000)],
                          [("poly", [(1314, 595), (1405, 595), (1378, 770), (1298, 770)], (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 1338, 770, 80), "dir": 92, "turn": "cw", "r": (165, 150),
                                     "sweep": 200, "ball": 95, "t": (80, 53), "lead": 6}, (0, 0), (1, 1, 0, 0))])),
    # Қ Җ җ ң: the Italic's descenders (data_italic, Tail turning left) on
    # the Bold Italic's legs, read where they run straight (recipe_bands,
    # family 2, 2026-11-29; the copied centres stood 4-24 units off them in
    # the frame rederive meets), the exit stroke cut away, the ball half the
    # stroke (the family's rule: it touches both the ring's edges), on the
    # parametric angle (normal False, derive.curl: tangent to the outer
    # edge); emboldened whole, the curls closed on their strokes.
    # Җ: its ball smaller and its sweep shorter (the ball ran into the
    # descender, 2026-11-19; half the stroke closed the eye), so the ball
    # on the parametric angle as before (tangent, a ball under half the
    # stroke touches the outer edge alone: a sliver, wobbles of 58-70
    # degrees once merged), its joins put in line by smooth_joins; read and
    # begun at the cut (Ж's leg narrows on the left above it). ң: н's leg
    # turns into its exit stroke below 250, so cut and read there, as the
    # Italic's, upright (the copied lean 3 on an upright leg); its ring
    # starts where the line ends (lead 0: their edges touched, a sliver)
    "Қ": ("attach", "uni041A", Tail("uni041A", 250, 250, ((-157, -BIG, BIG, 200), (213, -BIG, BIG, 450)),
                                    pick=1, frame="c", lean=5, r=(195, 170), th=60,
                                    # the ball's top 58 under the serif as the Italic's (2026-12-08,
                                    # the designer: it touched the stem's serif): start lower
                                    **{**BI_DESC, "start": -205})),
    "Җ": ("attach", "uni0416", Tail("uni0416", 200, 200, ((-169, -BIG, BIG, 200), (236, -BIG, BIG, 450)),
                                    pick=3, frame="c", lean=5, r=(205, 175), th=60, sweep=155,
                                    **{**BI_DESC, "ball": 134, "normal": "parametric"})),
    "җ": ("attach", "uni0436", Tail("uni0436", 320, 320, ((-115, -BIG, BIG, 320), (300, -BIG, BIG, 450)),
                                    pick=2, lean="leg", dir="line", r=(150, 130), th=55, **BI_DESC)),
    # (қ is drawn, kept: its recipe as it was)
    "қ": ("attach", "uni043A", ("x", [(630, -10000, 10000, 200), (960, -10000, 10000, 450)],
                                [("line", ((765, 210), (771, -150), 255), (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 771, -150, 255), "dir": 270, "turn": "cw", "r": (170, 145),
                                           "sweep": 170, "ball": 122, "t": (255, 55), "normal": False}, (0, 0), (1, 1, 0, 0))])),
    "ң": ("attach", "uni043D", Tail("uni043D", 260, 250, ((-180, -BIG, BIG, 250), (160, -BIG, BIG, 450)),
                                    pick=1, r=(162, 139), th=55, lead=0, **BI_DESC)),
    # ɰ: the Bold Italic's ɯ, its last stem running down into ɥ's descender,
    # narrowed to that stem: emboldened from the Italic's ɰ, it was notched
    # at the knees where ɯ is whole (recipe_bands.Graft, 2026-11-30: both
    # stems read, 213.5 and 268; the copied 0.92 had gone stale with step
    # B, the descender widening 214 -> 242 below the cut; the second cut 10
    # clear of the stem's right edge: at 1445, copied, it trimmed 2-5 units)
    "ɰ": ("attach", "uni026F", Graft("uni026F", "uni0265", 300, -100, clip=300, pick=-2, edge=True,
                                     cuts=((-135.5, -BIG, BIG, 300), (120, -BIG, BIG, 600)), advance=279.5)),
    # The retroflex tails' depth is the Italic's (2026-11-26, the designer:
    # option A on proofs/2026-11/bolditalic-tail-depths-2026-11-26.pdf), as the Bold
    # keeps the Regular's: lowercase 275, ɻ 291, Ɽ Ʈ 307, ɽ.sc ʈ.sc 284 (ɽ
    # apart, r_hook.finish). The curls stay scaled to the stroke; each
    # starts higher instead (the line's end and the curl's `at`, which were
    # -150 for all, at 312-350 deep): ɳ -113, ɖ -82, ɭ ʈ -86, ɻ -119, Ɽ Ʈ
    # -107, the small caps -102.
    # ɳ ɖ (2026-11-26, the retroflex family as ɭ ʈ): the tail run straight
    # on from the stem at the cut and curled as ɽ's at that weight (r 195/170
    # and ball 145 on 290, scaled), the ball as heavy as the tail. ɳ on n's
    # leg (888, 234 thick at the cut since step B widened n; drawn on the old
    # leg, 836 and 229, it stood 52 left), the exit's cut at 1070 (at 1000 it
    # took a slice off the leg at 300-450: the pinch); ɖ on d's stem (827,
    # 280; emboldened whole its tail was thin where it met the stem)
    # (Since 2026-11-27 each is a recipe_bands.Tail that measures its stem
    # in the frame; the numbers in these notes are the stems it measured
    # then. The cut boxes count from the stem's centre.)
    "ɳ": ("attach", "n", Stroke("n", 400, partial(retroflex_taper_bi, y_cut=400, cut_l=-188, cut_r=182), pick=1, frame="x")),
    # (260 kept d's foot; at 200 it curved in: a notch of 8)
    "ɖ": ("attach", "d", Stroke("d", 260, partial(retroflex_taper_bi, y_cut=260, cut_l=-127, cut_r=163), pick=1, frame="x")),
    # Phase 11 retroflex hooks (2026-12-18): ᶏ stays emboldened from Italic's
    # two-storey KEPT_SLOPED ᶏ; ᶐ ᶑ reuse retroflex_taper_bi; ᶖ ᶙ attach to
    # their curved foot; ᶕ exits ə's crossing stroke; ᶗ drops from ɔ's left;
    # all tails use the smooth Didot teardrop polygon (bold=True, y_bot=-402).
    "ᶑ": ("attach", "uni0257", Stroke("uni0257", 260, partial(retroflex_taper_bi, y_cut=260, cut_l=-127, cut_r=163), pick=1, frame="x")),
    "ᶒ": ("attach", "e", Stroke("e", 530, retroflex_tail_stroke("right", 530, 280, w_stem=150, rx_in=102, ry_in=90, y_bot=-402, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶓ": ("attach", "uni025B", Stroke("uni025B", 560, retroflex_tail_stroke("right", 560, 280, w_stem=150, rx_in=102, ry_in=90, y_bot=-402, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶔ": ("attach", "uni025C", Stroke("uni025C", 340, retroflex_tail_stroke("left", 340, 280, w_stem=150, rx_in=105, ry_in=90, y_bot=-402, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶕ": ("attach", "uni0259", retroflex_tail(755, 393.5, 61, "right", w_stem=150, rx_in=172, ry_in=108, y_bot=-402, hook_depth=275, sx=0.72, bold=True)),
    "ᶖ": ("attach", "i", Stroke("i", 505, retroflex_tail_stroke("right", 505, 380, w_stem=150, rx_in=90, ry_in=86, y_bot=-402, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶗ": ("attach", "uni0254", ("x", [], [("poly", didot_retroflex_poly(152, 302, 190, 0, 402, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶘ": ("attach", "uni0283", Stroke("uni0283", 85, retroflex_tail_stroke("left", 85, -140, w_stem=150, rx_in=130, ry_in=96, y_bot=-885, hook_depth=255, sx=0.70, bold=True), across=True, pick=0, frame="x")),
    "ᶙ": ("attach", "u", Stroke("u", 1040, retroflex_tail_stroke("right", 1040, 380, w_stem=150, rx_in=90, ry_in=86, y_bot=-402, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶚ": ("attach", "uni0292", Stroke("uni0292", 480, retroflex_tail_stroke("left", 480, 0, w_stem=150, rx_in=115, ry_in=94, y_bot=-870, hook_depth=260, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    # Phase 11 palatal hooks (2026-12-18): left-curling Didot teardrop (bold=True,
    # w_stem=150, sx=0.72, y_bot=-402) harmonized with retroflex hooks.
    "ᶀ": ("attach", "b", ("x", [], [("poly", didot_palatal_poly(784, 934, 200, 0, 402, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶁ": ("attach", "d", Stroke("d", 975, palatal_tail_stroke(975, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶂ": ("attach", "f", palatal_tail(775, 30, 60, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True, x_from=360)),
    "ᶃ": ("attach", "g", palatal_tail(1245, 30, 60, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True, x_from=860)),
    "ᶄ": ("attach", "k", Stroke("k", 805, palatal_tail_stroke(805, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶅ": ("attach", "l", Stroke("l", 415, palatal_tail_stroke(415, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶆ": ("attach", "m", Stroke("m", 1575, palatal_tail_stroke(1575, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶇ": ("attach", "n", Stroke("n", 1055, palatal_tail_stroke(1055, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶈ": ("attach", "p", ("x", [], [("poly", didot_palatal_poly(960, 1110, 330, 0, 325, sx=0.62, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶉ": ("attach", "r", palatal_tail(495, 30, 60, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True, x_from=400)),
    "ᶊ": ("attach", "s", ("x", [], [("poly", didot_palatal_poly(679, 829, 200, 0, 402, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶋ": ("attach", "uni0283", palatal_tail(755, 30, 60, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True, x_from=340)),
    "ƫ": ("attach", "t", Stroke("t", 443, palatal_tail_stroke(443, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶌ": ("attach", "v", palatal_tail(575, 16, 56, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True, x_from=500)),
    "ᶍ": ("attach", "x", Stroke("x", 920, palatal_tail_stroke(920, 380, w_stem=150, rx_in=80, ry_in=78, y_bot=-402, hook_depth=320, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶎ": ("attach", "z", ("x", [], [("poly", didot_palatal_poly(644, 794, 120, 0, 402, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "Ᶎ": ("attach", "Z", ("c", [], [("poly", didot_palatal_poly(1128, 1300, 120, 0, 402, sx=0.80, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶎ.sc": ("attach", "z.sc", ("s", [], [("poly", didot_palatal_poly(803, 959, 100, 0, 402, sx=0.74, bold=True), (0, 0), (1, 1, 0, 0))])),
    # Phase 11 IPA Extensions (2026-12-18): built on Bold Italic's own bases
    "ʠ": ("attach", "q", ("x", [],
                          [("uni0257", (670, 840, BIG, BIG), (937, 0), (1, 1, 936, 0)),
                           ("rect", (685, 600, 936, 860), (0, 0), (1, 1, 0, 0))], 1232)),
    "ɼ": ("attach", "r", ("x", [(-BIG, -BIG, BIG, 350)],
                          [("p", (-BIG, -BIG, BIG, -50), (237.4, 0), (1, 1, 253.9, 0)),
                           ("poly", [(254.2, -100), (510.8, -100), (514.6, 355), (255.0, 355)],
                            (0, 0), (1, 1, 0, 0))])),
    "ɿ": ("attach", "p", ("x", [(-BIG, -100, BIG, BIG)],
                          [("rect", (237, -150, 492, 318), (0, 0), (1, 1, 0, 0)),
                           ("f", (-BIG, 920, BIG, BIG), (434, 1512), (-1, 1, 237, 884))], 680)),
    "ʅ": ("attach", "uni0283", ("x", [(-BIG, -BIG, BIG, BIG)],
                                [("uni0283", (-BIG, 884, BIG, BIG), (416, 1512), (-1, 1, 470, 884)),
                                 ("uni0283", (-BIG, -BIG, BIG, 280), (404, 0), (-1, 1, 470, 0))], 1080)),
    "ʗ": ("attach", "c", ("x", [(-BIG, -BIG, BIG, 455)],
                          [("c", (-BIG, -BIG, BIG, 457), (0, 0), (1, 1, 0, -447)),
                           ("rect", (79.0, 5, 359.4, 459), (0, 0), (1, 1, 0, 0))])),
    "ɷ": ("attach", "omega", ("x", [(-BIG, 440, 500, BIG), (940, 440, BIG, BIG), (-BIG, 600, BIG, BIG)],
                              [("poly", didot_omega_cap(83.6, 335.2, 1150.6, 1404.3, 440, 884, 56),
                                (0, 0), (1, 1, 0, 0))], 1441)),
    "ʆ": ("attach", "uni0283", Stroke("uni0283", 80, didot_esh_curl_stroke(y_join=80, **ESH_CURL["BoldItalic"]), pick=0, frame="x")),
    # Ȥ ȥ ȿ ɀ Ɋ ɋ (2026-12-22)
    **hook_swash_recipes("BoldItalic"),
    "ɋ": ("attach", "q", Stroke("q", 20, partial(q_tail, y_cut=50, depth=402, bold=True, rsb=-65), frame="x")),
    "Ɋ": ("hookcap", "q", hooked_q("BoldItalic", "O", 50, -58)),
    "ɋ.sc": ("hookcap", "q", hooked_q("BoldItalic", "o.sc", 50, -59)),
    **swash_cap_recipes("BoldItalic"),
    **mark_recipes("BoldItalic"),
    **hwair_recipes("BoldItalic"),
    **old_letter_recipes("BoldItalic"),
    **last_b_recipes("BoldItalic"),
    **welsh_recipes("BoldItalic"),
    "ƨ.sc": ("mirror", "s.sc", None),
    # ȡ ȴ ȵ ȶ (2026-12-22): the Regular's loop on the style's own stems
    **{ch: ("attach", base, Stroke(base, y, didot_foot_curl_stroke(
        y_cut=y, y_left=yl, foot=0, **foot_curl("BoldItalic", ch)),
        pick=-2, at2=yl, frame="x"))
       for ch, base, y, yl in (("ȡ", "d", 300, None), ("ȴ", "l", 290, None), ("ȵ", "n", 135, 290), ("ȶ", "t", 300, None))},
    "ʓ": ("attach", "uni0292", ("x", [(-BIG, -470, 465, 80)],
                                [("curl", {"at": ("pt", 465, -422, 84), "dir": 180, "turn": "cw",
                                           "r": (175, 145), "sweep": 185, "ball": 0, "t": (145, 62)},
                                  (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 465, -132, 62), "dir": 0, "turn": "cw",
                                           "r": (350, 420), "sweep": 88, "ball": 0, "t": (145, 62), "lead": 10},
                                  (0, 0), (1, 1, 0, 0))])),
    "ʮ": ("attach", "uni0265", Stroke("uni0265", 470, fishhook_leg(412, 470, 884, sx=0.80, bold=True), pick=0, at2=390, frame="x")),
    "ʯ": ("attach", "ʮ", Stroke("uni02AE", -200, tail_on_stem(-166, -50, -220, 391, 1350, sx=0.90, bold=True), frame="x")),
    "ʬ": ("attach", "w", ("x", [(-BIG, -BIG, BIG, BIG)],
                          [("uni02B7", (-BIG, -BIG, BIG, BIG), (61, 637), (1.17, 1.17, 70, 0)),
                           ("uni02B7", (-BIG, -BIG, BIG, BIG), (61, 1160), (1.17, 1.17, 70, 1434))], 1082)),
    "ʭ": ("attach", "H", ("c", [(-BIG, -BIG, BIG, BIG)],
                          [("rect", (70, 318, 950, 434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 0, 230, 322), (0, 0), (1, 1, 0, 0)),
                           ("rect", (790, 0, 950, 322), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 1318, 950, 1434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 1000, 230, 1322), (0, 0), (1, 1, 0, 0)),
                           ("rect", (790, 1000, 950, 1322), (0, 0), (1, 1, 0, 0))], 1020)),
    "ʣ": ("attach", "d", ("x", [(1045, 185, BIG, 360)],
                          [("z", (355, -BIG, BIG, BIG), (116, 0), (1, 1, 1004, 0)),
                           ("z", (-BIG, 120, 360, BIG), (116, 0), (1, 1, 1004, 0))], 1805)),
    # ʤ: ʒ 60 u left onto d's exit hook (at 1085 it stood 43 u off it), d cut
    # at 1045 (approved Option B, 2026-12-20; carries to 𝼒 𝼙); the box fills
    # the 0-3 u slit left between d's stem (right edge 937) and ʒ's top serif
    "ʤ": ("attach", "d", ("x", [(1045, 200, BIG, 360)],
                          [("uni0292", (-BIG, -BIG, BIG, BIG), (231, 0), (1, 1, 1025, 0)),
                           ("rect", (907, 800, 985, 882), (0, 0), (1, 1, 0, 0))], 1825)),
    "ʥ": ("attach", "d", ("x", [(1045, 185, BIG, 360)],
                          [("uni0291", (355, -BIG, BIG, BIG), (116, 0), (1, 1, 1004, 0)),
                           ("uni0291", (-BIG, 120, 360, BIG), (116, 0), (1, 1, 1004, 0))], 1840)),
    "ʦ": ("attach", "t", ("x", [(505, 185, BIG, 360)],
                          [("s", (-BIG, -BIG, BIG, BIG), (106, 0), (1, 1, 505, 0))], 1320)),
    "ʧ": ("attach", "t", ("x", [(540, 185, BIG, 360)],
                          [("uni0283", (-BIG, -BIG, BIG, BIG), (139, 0), (1, 1, 515, 0)),
                           ("rect", (400, 810, 620, 860), (0, 0), (1, 1, 0, 0))], 1110)),
    "ʨ": ("attach", "t", ("x", [(555, 220, BIG, 360)],
                          [("uni0255", (-BIG, -BIG, BIG, BIG), (144, 0), (1, 1, 525, 0))], 1260)),
    "ʩ": ("attach", "f", ("x", [],
                          [("eng", (256, -BIG, BIG, BIG), (256, 0), (1, 1, 690, 0)),
                           ("eng", (-BIG, -BIG, 260, 500), (256, 0), (1, 1, 690, 0)),
                           ("rect", (500, 810, 740, 860), (0, 0), (1, 1, 0, 0))], 1465)),
    "ʪ": ("attach", "l", ("x", [(475, 185, BIG, 360)],
                          [("s", (-BIG, -BIG, BIG, BIG), (106, 0), (1, 1, 475, 0))], 1290)),
    "ʫ": ("attach", "l", ("x", [(475, 185, BIG, 360)],
                          [("z", (355, -BIG, BIG, BIG), (116, 0), (1, 1, 439, 0)),
                           ("z", (-BIG, 120, 360, BIG), (116, 0), (1, 1, 439, 0))], 1245)),
    # ᵫ as the Italic's, on the Bold Italic's own letters (2026-12-20)
    "ᵫ": ("attach", "u", ("x", [(811, -BIG, BIG, 400), (781, -BIG, BIG, 240)],
                          [("e", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 665, 0))], 665 + 934)),
    # ᵺ as the Italic's, on the Bold Italic's own t and h (2026-12-21)
    "ᵺ": ("attach", "t", ("x", [],
                          [("h", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 607, 0)),
                           ("rect", (400, 799, 635, 861), (0, 0), (1, 1, 0, 0)),
                           ("poly", [(-31, -80), (1009, 1495), (1091, 1495), (51, -80)], (0, 0), (1, 1, 0, 0))],
                          607 + 1117)),
    # Phase 11 Spacing Modifier Letters (2026-12-19): built on Bold Italic's own marks & weight
    **spacing_mod_mark_recipes(bold=True),
    **spacing_mod_geometric(bold=True),
    # Phase 11 Modifier Tone Letters (2026-12-19): built on Bold Italic's own marks & weight;
    # tone_bar_dx aligns ꜈-꜖ onto the y=0 slant of ˥-˩
    **modifier_tone_mark_recipes(bold=True, italic=True),
    **modifier_tone_geometric(bold=True, tone_bar_dx=round(SLANT * XH / 2, 1)),
    **latin_ext_g_recipes(bold=True, italic=True),
    "𝼉": ("attach", "uni01AD", Stroke("uni01AD", 350, partial(retroflex_taper_bi, y_cut=310, cut_l=-10000, cut_r=138, y_exit_hi=600), pick=0, frame="x")),
    # ɻ Ɽ Ʈ ʈ ɭ ɽ.sc ʈ.sc (2026-12-12): unified with ɖ / ɳ on Bold's
    # continuous left-tapering Didot retroflex hook
    "ɻ": ("attach", "uni0279", Stroke("uni0279", 250, partial(retroflex_taper_bi, y_cut=250, cut_l=-108, cut_r=118, y_exit_lo=200, y_exit_hi=450), pick=1, frame="x")),
    "Ɽ": ("attach", "R", Stroke("R", 200, partial(retroflex_taper_bi, y_cut=150, cut_l=-10000, cut_r=10000, cut_right=480, depth=402, sx=1.0), pick=0, frame="c")),
    "Ʈ": ("attach", "T", Stroke("T", 200, partial(retroflex_taper_bi, y_cut=150, cut_l=-10000, cut_r=10000, depth=402, sx=1.0), pick=0, frame="c")),
    "ɽ.sc": ("attach", "r.sc", Stroke("r.sc", 150, partial(retroflex_taper_bi, y_cut=120, cut_l=-10000, cut_r=10000, cut_right=365, depth=360, sx=0.86), pick=0, frame="s")),
    "ʈ": ("attach", "t", Stroke("t", 350, partial(retroflex_taper_bi, y_cut=310, cut_l=-10000, cut_r=138, y_exit_hi=600), pick=0, frame="x")),
    "ɭ": ("attach", "l", Stroke("l", 350, partial(retroflex_taper_bi, y_cut=310, cut_l=-10000, cut_r=137, y_exit_hi=600), pick=0, frame="x")),
    "ʈ.sc": ("attach", "t.sc", Stroke("t.sc", 150, partial(retroflex_taper_bi, y_cut=120, cut_l=-10000, cut_r=10000, depth=360, sx=0.86), pick=0, frame="s")),
    # ɧ (2026-12-13): as the Italic's, the Bold Italic's retroflex hook
    # mirrored on ɦ's leg, cut at 400 (the leg parallel to the left stem
    # below it: 0.28-0.30 against 0.27)
    "ɧ": ("attach", "uni0266", Stroke("uni0266", 400, partial(retroflex_taper_bi, mirror=True, y_cut=400, cut_l=-188, cut_r=182, squash=0.92), pick=1, frame="x")),
    # ɱ ɲ (2026-12-13): ɧ's hook on m's last leg and on n's first stem
    "ɱ": ("attach", "m", Stroke("m", 400, partial(retroflex_taper_bi, mirror=True, y_cut=400, cut_l=-188, cut_r=182, squash=0.92), pick=-1, frame="x")),
    "ɲ": ("attach", "n", Stroke("n", 260, partial(retroflex_taper_bi, mirror=True, y_cut=260, cut_l=-188, cut_r=10000, cut_right=182, squash=0.92), pick=0, frame="x")),
    # ʐ: the Italic's, its stem 225 (0.85 of n) and the turns opened to suit
    # (z's bottom stroke read: recipe_bands.Stroke, family 7)
    "ʐ": ("attach", "z", Stroke("z", 660, hook_z, across=True, pick=0, frame="x")),
    # ⱨ ⱪ ⱬ (2026-12-21): the Italic's on its own h k z: ⱨ ⱪ hung_tail from
    # the curves' bottoms (750 630 in the font; the recipe frame 138 right
    # of its unslanted one), the tip as its small-cap ц's; ⱬ its small-cap
    # ц's tail where z's stroke turns up (675), the right edge run up into
    # the stroke as a box; the knees faired by the Italic's ITALIC_JOINS band
    "ⱨ": ("attach", "h", ("x", [], hung_tail(888, -15, 1019, 81, -318))),
    "ⱪ": ("attach", "k", ("x", [], hung_tail(768, -15, 877, 81, -318))),
    "ⱬ": ("attach", "z", ("x", [], [("uni0446.sc", (-BIG, -BIG, BIG, -3), (1148, 0), (1, 1, 675, 0)),
                                    ("rect", (733, -10, 813, 70), (0, 0), (1, 1, 0, 0))])),
    # ʑ: the Italic's: the bottom stroke run on (its rising end cut away),
    # thinning into a small loop at its end, an upright tail down through
    # the loop's left side
    "ʑ": ("attach", "z", ring_curl("z", -8, 152, 380, 330, 165, -200, 58, 112, [(0, 220), (112, 400)])),
    # ɕ: the Italic's, its loop and tail at the Bold Italic's weight, c cut
    # at the tail, the loop alone the bottom (as ʑ)
    "ɕ": ("attach", "c", c_curl("BoldItalic")),
    # phase 11's modifier letters (the designer, 2026-12-17): ᶷ, the Bold
    # Italic's ʊ made small without the superiors' stroke gain
    # (derive.superior's gain): with it the top bar's halves fused; the gap
    # then widened by hand (scripts/p11_modifier_fixes.py, drawn), as ᶹ was
    # made again there (rederived its left stem broke)
    "ᶷ": ("superior", "ʊ", ("zerosuperior", 0.0)),
    # 𐞔 (2026-12-18): keep superior of BI ʛ (already carries the rising hook)
    "𐞔": ("superior", "ʛ", None),
    # 𐞁 𐞂 (2026-12-18): BI's base ː/ˑ barely grew over Italic (224x235 vs Bold
    # 350x345), so draw the superscript triangles at Bold weight (200x188) in
    # the unslanted frame; make_bold shears them to SLANT
    "𐞁": ("attach", "space", ("x", [], [
        ("poly", [(70, 645), (270, 645), (170, 833)], (0, 0), (1, 1, 0, 0)),
        ("poly", [(70, 1149), (170, 961), (270, 1149)], (0, 0), (1, 1, 0, 0)),
    ], 340)),
    "𐞂": ("attach", "space", ("x", [], [
        ("poly", [(70, 1149), (170, 961), (270, 1149)], (0, 0), (1, 1, 0, 0)),
    ], 340)),
    # 𐞷 (2026-12-18): two bars matching BI 𐞶 (121 u wide) with a 52 u gap in
    # the unslanted frame (make_bold shears them to SLANT)
    "𐞷": ("attach", "space", ("x", [], [
        ("rect", (123, 645, 244, 1477), (0, 0), (1, 1, 0, 0)),
        ("rect", (296, 645, 417, 1477), (0, 0), (1, 1, 0, 0)),
    ], 550)),
}
ITALIC_BOLD_KEEP_WHOLE = {
    "uni1D90": "ᶐ: the Italic's (the Regular's sloped) as it is: on its recipe the tail stood off the stem",
    "uni0264": "ɤ: the Italic's looped one emboldened whole: its recipe's numbers are the Italic's weight",
    "uni0222": "Ȣ: the Italic's (the Regular's sloped) emboldened whole: on the Bold Italic's own 8 it looked odd (the designer, 2026-12-20)",
    "uni0223": "ȣ: as Ȣ",
    "uni0191": "Ƒ: the tail far lighter than the stem",
    "uni027E": "ɾ: the Italic's fishhook (r's stem under f's hook) emboldened whole, as the Italic built it",
    "uni044E.loclBGR": "Bulgarian ю: a spur of ю's entry stroke left under the cut",
    "uni026E": "ɮ: a notch where l's stem meets ʒ",
    "uni0294": "ʔ: the Italic's cut, placed by number, notches the heavier stroke and leaves a sliver",
    "uni0242": "ɂ: the Italic's ʔ made small, kept whole as ʔ (its band's stem, 164, is the Italic's)",
    "uni0268": "ɨ: Old Standard's own ɨ (its dot set as i's by i_bar_dot.py); the recipe's i with a bar is another letter",
    "uni04B7": "ҷ: a notch at the tail, the stem shifted below the cut",
    "uniA7B2": "Ʝ: steps on both sides of the stem at the cut",
}

# the Bold Italic's bends kept too (2026-10-27): empty after uni2135 drawn 2026-12-12
ITALIC_BOLD_FIT_AS_IS = {}
ITALIC_BOLD_BY_WEIGHT = {
    "uni044B": "ы: the rounder way light, its bowl dented where it meets the stem",
    "uni044C": "ь: the rounder way light (0.82 of its kind), its hook a hairline",
    # Keep the established stem construction after rounding r's shoulder:
    # the local return must not switch these to a heavier/dented body.
    "uni024D": "ɍ: keep the weighted r body after its shoulder is rounded",
    "uni027A": "ɺ: keep the weighted turned-r body after its shoulder is rounded",
    "uni027B": "ɻ: keep the weighted turned-r body after its shoulder is rounded",
    "uni027E": "ɾ: keep the weighted r body after its shoulder is rounded",
}

# Bold Italic letters whose hairline leaves its crotch heavier, the
# weight there (0..1, a stem's 1) fading over stroke_bold.ROOT units (k's
# arm a thin wedge where it left the stem; chosen: 0.7 of 0.3, 0.5,
# 0.7, k only, 2026-10-28); &'s bowl tail at its stem, where the crotch,
# moved by the hairline only, drew the stem's foot into a knee (19 units
# aside, 29 without; 1.0 bracketed the diagonal's crotch, 2026-11-02)
ITALIC_BOLD_ROOTS = {"k": 0.7, "ampersand": 0.7}
# Bold Italic letters whose curves running into a crotch are fitted with
# more cubics where one strays from the stroked points (stroke_bold.SPLIT_ERR):
# ξ's bowl, run on to its hairline, drew in a waist above its middle crotch
# (2026-11-03; for every letter it bent ɱ's hook and щ's stems)
ITALIC_BOLD_SPLIT = {"xi"}
# Bold Italic letters whose sides near a crotch are not held back by the
# white in front (stroke_bold.CLEAR), within this many units of it: q.sc's
# bowl, its counter narrowing into the crotch over the tail's loop, bent in
# above it (2026-11-03; for every letter it broke the oldstyle 2 and filled q)
ITALIC_BOLD_CAP_FREE = {"q.sc": 300}
# Bold Italic knees the blend's gate cannot find, by their curves' keys
# (contour, segment) in the Italic's outline: the stem's line running into
# the counter's bottom as u's (stroke_bold.knee_turned). Since и ц ш щ took
# u's knee in the Italic's redraw (2026-11-12), the stroked outline leaves
# there not a step but a curve with both handles on its end, a bend (u's
# was mended by hand, drawn 2026-11-11); ш щ's middle stem too (not м's
# right stem into its foot: turned as a knee, its foot's inner edge came
# out a straight diagonal, 2026-11-12)
ITALIC_BOLD_KNEES = {"uni0438": ((0, 4),), "uni0446": ((0, 4),), "uni0448": ((0, 4), (0, 11)),
                     "uni0449": ((0, 4), (0, 11))}
# Bold Italic letters whose smallest counter is refitted smooth over this
# many units after stroking (stroke_bold.smooth_counter), its one corner
# kept: q.sc's loop, the tail's weight changing fast along it, left with a
# flat slanted side and a double kink (2026-11-03)
ITALIC_BOLD_SMOOTH_COUNTER = {"q.sc": 16}
# letters made again on the Bold Italic's own base whose curves are made
# smooth between these heights afterwards (derive.smooth_curves: a curve
# under 16 units merged into the next, shallow kinks smoothed): ұ, the bar
# on the rebuilt ү, left a 1-unit curve at the left arm's top and a 7-unit
# one in v's crotch, wobbles of 22 and 11 degrees (2026-11-26; the
# Italic's ұ has none, so not data_regular.SMOOTH_CURVES, which every
# style's would take); ғ the same where its bar meets г's stem (a 3-unit
# curve, 27 degrees, once rebuilt on г)
# ɳ: n's smooth node at 887,787 a unit off after fair_joins (2.0 degrees)
# (ʈ ɭ, 2026-11-27: on their measured stems the curl's inner edge kept a
# 13-unit curve between two corner nodes where the ball's ring leaves the line)
ITALIC_BOLD_SMOOTH_CURVES = {"uni04B1": (480, 720), "uni0493": (395, 420), "uni0273": (770, 800)}
ITALIC_BOLD_ROUNDER = {
    "uni044B.sc": "ы.sc: by weight its bowl closes up on the stem (5 units apart, the rounder way 18)",
    "uni027D": "ɽ: keep its established spacing reference; its final body and hook are rebuilt from r",
    # kept the rounder way when by weight came to keep its bends (2026-10-27):
    # by weight heavier and wider (§ +21, 1 +63)
    "section": "§: kept the rounder way",
    "oneoldstyle": "oldstyle 1: kept the rounder way",
    "uni02B0": "ʰ: kept the rounder way",
}
# The reviewed body choices above must retain their previous rounder
# optical-spacing reference; body weighting and spacing are independent.
ITALIC_REFERENCE_ROUNDER = {"uni024D", "uni027A", "uni027B", "uni027E"}

# the Bold Italic's Greek lowercase tighter still: emboldened from the
# Italic's (Old Standard's) it stood 0.10 of an n n gap looser than its Latin
# against Greek references (scripts/quality/greek_pairs.py)
# 2026-12-13: Greek lowercase 14 a side looser (ν θ, θ ρ touched); the drawn letters by
# scripts/bi_loosen.py greek (22 = Bold's 15 + 2 + ITALIC_LOOSER's 5, was 36)
BOLD_ITALIC_CUT_GREEK = BOLD_CUT_GREEK + 2
# the Bold Italic's letters by strokes a little looser than the Bold's
# ("a bit narrow", 2026-10-28): ITALIC_LOOSER units less cut a
# side, its Greek lowercase alike (the Greek pairs are judged against n n);
# tighter than the Bold's since 2026-11-01: lowercase +8.6 % of the Italic,
# as the Bold of the Regular (the name stays: a negative looseness)
ITALIC_LOOSER = -5
# 2026-12-13: Latin and Cyrillic lowercase 6 a side looser (106 of 631 pairs tight against the
# references); not the capitals and small caps (their stems and joins moved unevenly); the drawn
# letters by scripts/bi_loosen.py latin|cyrillic
BOLD_ITALIC_LOWER_LOOSER = 6
BOLD_ITALIC_CUT = BOLD_CUT - ITALIC_LOOSER

# the Bold Italic's capital rounds and bowls: stroke_out gave them back
# part of the white the strokes took (O O 0.75 of H H to 0.80), the
# Italic's 0.89 and the references' 0.87-0.95 not reached; each side
# brought to the Italic's ratio against H (scripts/quality/sc_sides.py
# Italic|BoldItalic --caps: the difference times H H's 456 units). R's
# right side (9) left; C's open right and G's spur side as measured.
# Added to the strokes' own and passed on to what is made of them (Ö Ç С)
ITALIC_CAPITAL_ROUNDS = {"O": (41, 41), "Q": (41, 41), "C": (41, 23), "G": (41, 32),
                         "D": (0, 41), "B": (0, 36), "P": (0, 46), "S": (36, 32)}
ITALIC_BOLD_NARROWER = {"G": 0.96, "C": 0.95, "S": 0.97, "O": 0.96, "Q": 0.958, "uni04E8": 0.965, "uni0298": 0.965, "Oslash": 0.965}
# the Bold Italic's own (from the Italic)
ITALIC_SIDEBEARINGS = {
    # ¼ ½ ¾ ⅐-⅞: the room before . and , comes with the Italic's widths
    # (its ITALIC_SIDEBEARINGS; B, the designer, 2026-12-28); these three with less
    "onequarter": (0, -22), "onehalf": (0, -27), "threequarters": (0, -21),
    # ħ stood 22 nearer the letter before than h, for its bar: set as h (A, the designer, 2026-12-28, audit-trial-2026-12-28.pdf)
    "hbar": (22, 0),
                       # tight before every small cap (2026-12-26, sc_sides.py; smallcaps.SMALLCAP_PAIRS)
                       "b.sc": (0, 45),  # (c.sc is drawn: its 42 are in its width)
                       # 𝼚 rebuilt (2026-12-20): its hook's right bearing 145 u
                       # from the recipe's width; to ᶖ's (32)
                       "u1DF1A": (0, -115),
                       # Ж/ж contour finishing moves the optical fit's rounded
                       # Bulgarian ж origin one unit left; retain its reviewed
                       # ink/anchor position and advance.
                       "uni0436.loclBGR": (1, 0),
                       # ₵ ₿ on the Bold Italic's C and B (ITALIC_BOLD_RECIPES, 2026-11-12):
                       # the side bearings they had emboldened whole (10 and 261, 9 and 200)
                       "uni20B5": (16, 3), "uni20BF": (16, 14),
                       # ₲ on its own recipe (2026-12-02): the sides it had emboldened whole (175 and 56)
                       "uni20B2": (17, 19),
                       # ₸ ₫ on their own recipes (family 8, 2026-12-01): the
                       # advances and the letters' places they had emboldened whole
                       "uni20B8": (17, 17), "uni20AB": (24, 22),
                       # derived letters still set otherwise against their base than the
                       # references (derived_spacing.py BoldItalic, to the median; Ƴ Ƈ again for their own curls, 2026-10-27;
                       # updated 2026-12-12 in Phase 8 step 4 spacing pass): ɖ Ƴ ƈ Ƈ ɚ ҳ Қ Ƙ Җ ƥ җ Ҷ ƴ Ʀ Ʒ
                       "uni0256": (0, -105), "uni01B3": (0, 131), "uni0188": (0, -85), "uni0187": (50, 85), "uni025A": (0, -65),
                       "uni04B3": (0, -65), "uni049A": (0, -60), "uni0198": (0, 15), "uni0496": (0, -55),
                       "uni01A5": (-60, 0), "uni0497": (0, -50), "uni04B6": (0, -45),
                       "uni01B4": (22, 80), "uni01A6": (0, 100), "uni01B7": (-45, -60),
                       # Phase 11 retroflex hooks (2026-12-18): restore base advance widths
                       "uni1D91": (0, 105),
                       "uni1D92": (0, -44), "uni1D93": (0, -74),
                       "uni1D95": (0, 49), "uni1D96": (0, -106),
                       "uni1D98": (215, 135), "uni1D99": (0, -47),
                       # Phase 11 palatal hooks (2026-12-18): cancel Italic's uni0283 offset on ᶋ
                       "uni1D8B": (215, 135),
                       # Phase 11 Latin Extended-G (2026-12-19): cancel Italic's uni0283/uni0286 offsets on 𝼋/𝼌
                       "u1DF0B": (215, 135), "u1DF0C": (139, 40),
                       # ȡ ȴ ȵ ȶ (2026-12-22): the loops as far from what follows as the Italic's
                       # Ȿ ȿ.sc Ƞ ƞ.sc on S's, s.sc's, H's, h.sc's final sides (2026-12-22)
                       "uni02AF": (-80, 86),  # ʯ on ʮ's final left side, its own right side as before (2026-12-23)
                       "uni0195": (22, 6),  # ƕ on h's final left side (2026-12-22)
                       "uni2C7E": (41, 39), "uni023F.sc": (0, 32), "uni0220": (-28, 0), "uni019E.sc": (-13, 0),
                       "uni024A": (41, 0),  # Ɋ as far from what precedes it as O
                       "uni0221": (0, -38), "uni0234": (0, -36), "uni0255": (0, -12), "uni0291": (0, -29), "u1DF0F": (0, -12), "uni0236": (0, -62),
                       # punctuation sidebearings (Phase 8 step 4, 2026-12-12; period (-35, -25) keeps
                       # period/ellipsis within 0.05 of comma inside public.kern2.comma at the same width;
                       # quotedblbase/quotesinglbase follow comma's -18L per ITALIC_STANDS_AS)
                       "period": (-35, -25), "questiondown": (35, -30), "paragraph": (-55, 55),
                       "dagger": (25, 35), "daggerdbl": (45, 20),
                       "quotedblbase": (-18, 0), "quotesinglbase": (-9, 0),
                       # small caps sidebearings (sc_sides.py 8 -> 0, Phase 8 step 4, 2026-12-12)
                       "a.sc": (16, 0), "e.sc": (0, 34), "j.sc": (0, 32), "s.sc": (0, 32),
                       # ɦ.sc (its own curl on h.sc): the least white before its hook as
                       # h.sc h.sc's (119); on h.sc's advance the hook came within 8
                       "uni0266.sc": (149, 0),  # (with the Italic's -38, taken in as it is rebuilt)
                       # ʝ: its tail's bar run on 90 to the right (ITALIC_BOLD_RECIPES,
                       # 2026-11-26) hangs into the side bearing, the advance 630 as before
                       "uni029D": (0, -81),
                       # ɻ on its own recipe (2026-11-26): the hook as far past the
                       # advance as it was emboldened whole (right side bearing -32; with
                       # the Italic's -194, which it takes first)
                       "uni027B": (0, -47)}
# Joining the light belts changes the temporary weighted shape's optical
# fit. Keep their established advances/anchors before rebuilding the belts
# on this style's final base letters. Lowering o.sc/q.sc gain 1.15 -> 1.04
# (2026-12-04) also dropped stroke_out below STROKE_OUT_MIN; keep their
# established round small-cap sidebearings (lsb ~68, rsb ~75) across o.sc,
# q.sc, oslash.sc, oogonek.sc, and uni04E9.sc for sc_sides, composites, and
# derived small caps.
ITALIC_FIT_CORRECTIONS = {
    "uni026C": (-3, 0),
    "uniA7AD": (-2, 0),
    "o.sc": (11, 10),
    "q.sc": (11, 10),
    "oslash.sc": (11, 10),
    "oogonek.sc": (11, 10),
    "uni04E9.sc": (11, 10),
}

# the horn on u right, so that its outer edge runs on from the stem's as in
# the Italic (the stem top 840-981, the horn there 883-984): the heavier
# stem's top reached 1089, the horn's edge 1044, a shelf beside it
# ė ż: the Italic's dot 90 further left (make_italic ANCHOR_NUDGE); the
# Bold Italic's stays where it was ("ok as is", 2026-11-09): 90 * KX back
ITALIC_ANCHOR_NUDGE = {("u", "Horn"): 45, ("e", "Dotaccent"): 93, ("z", "Dotaccent"): 94,
                       # and the letters made of e and z, which took the
                       # Italic's anchor with them (ɘ turned: the other way)
                       ("uni0258", "Dotaccent"): -94, ("uni0291", "Dotaccent"): 94,
                       ("uni0435", "Dotaccent"): 93, ("uni1D76", "Dotaccent"): 94,
                       # ḩ.sc: the cedilla's top centred in the gap between
                       # h.sc's foot serifs (446-572) as in the other styles;
                       # at 521 it met the right serif (a ledge, 2026-12-15)
                       ("h.sc", "Bottom"): -11,
                       # u1DF16 rebuilt on BI uni027E (which has Italic's -90 shift, unlike
                       # Italic u1DF16): align anchors onto BI uni027E's ink position
                       ("u1DF16", "Top"): -91, ("u1DF16", "Dotaccent"): -92,
                       ("u1DF16", "Grave"): -92, ("u1DF16", "Acute"): -92,
                       ("u1DF16", "DotBelow"): -91, ("u1DF16", "Bottom"): -91}
# Bold Italic optical-pair corrections from the pinned-reference spacing
# comparison (scripts/quality/pairs.py). Values are final Bold Italic kern
# values in font units; they are applied after the source kerning is scaled
# and the Latin pairs computed (italic_kerning.py), over both.
# Most pairs had no source pair adjustment. va overrides its inherited class
# pair; fr is made 33 units looser relative to the references' range.
ITALIC_BOLD_KERNING = {
    # ɣ has v's straight arms, not the italic v's round ones it is grouped with: its own
    # pairs, just inside the references' range (italic_kerning.outside, 2026-12-26)
    ("uni0263", "public.kern2.c"): -57,
    ("uni0263", "public.kern2.egrave"): -57,
    ("uni0263", "public.kern2.a"): -20,
    ("uni0263", "public.kern2.comma"): -23,
    ("public.kern1.A", "uni0263"): 23,
    ("public.kern1.Y", "uni0263"): -83,
    # 4 5 (the designer, 2026-12-25, proofs/2026-12/oldstyle-four-five-2026-12-25.pdf): the
    # 4's bar all but touched the 5. No more than 70: from about 100 on a PDF reader takes the
    # gap for a space (14 50, tests/test_text_extraction.py); the rest is in the figures' sides
    ("fouroldstyle", "fiveoldstyle"): 85,
    # old-style figures side by side (the designer, 2026-12-27, proofs/2026-12/figure-pairs-trial-2026-12-27.pdf)
    ("zerooldstyle", "zerooldstyle"): 25, ("zerooldstyle", "nineoldstyle"): 25,
    ("oneoldstyle", "fouroldstyle"): 20, ("oneoldstyle", "fiveoldstyle"): 35,
    ("twooldstyle", "nineoldstyle"): 15, ("threeoldstyle", "threeoldstyle"): 10,
    ("threeoldstyle", "fouroldstyle"): 35, ("threeoldstyle", "fiveoldstyle"): 60,
    ("fouroldstyle", "threeoldstyle"): 55, ("fouroldstyle", "fouroldstyle"): 70,
    ("fiveoldstyle", "threeoldstyle"): 30, ("fiveoldstyle", "fouroldstyle"): 50,
    ("fiveoldstyle", "fiveoldstyle"): 70, ("nineoldstyle", "fouroldstyle"): 20,
    ("nineoldstyle", "fiveoldstyle"): 25,
    # the Regular's own, not needed here
    ("fouroldstyle", "nineoldstyle"): 0, ("nineoldstyle", "oneoldstyle"): 0,
    ("oneoldstyle", "oneoldstyle"): 0, ("oneoldstyle", "twooldstyle"): 0,
    ("threeoldstyle", "oneoldstyle"): 0, ("threeoldstyle", "twooldstyle"): 0,
    ("zerooldstyle", "oneoldstyle"): 0,
    # beside the signs' new sides (2026-12-25, proofs/2026-12/signs-spacing-trial-2026-12-25.pdf):
    # the pairs the shift would set tighter than any reference (spacing_audit.py) keep their room
    # (the colon alone, not its group: the Greek raised dot in it has not moved)
    ("public.kern1.zeta", "colon"): 60,
    ("public.kern1.Sigma", "endash"): 90,
    ("public.kern1.Sigma", "emdash"): 90,
    ("public.kern1.kappa", "endash"): 60,
    ("public.kern1.kappa", "emdash"): 65,
    ("public.kern1.eta", "endash"): 55,
    ("public.kern1.eta", "emdash"): 60,
    ("public.kern1.kappa", "public.kern2.hyphen"): 35,
    ("public.kern1.eta", "public.kern2.hyphen"): 35,
    ("public.kern1.eta", "colon"): 75,
    ("public.kern1.eta", "semicolon"): 75,
    ("public.kern1.kappa", "colon"): 70,
    ("public.kern1.kappa", "semicolon"): 70,
    ("public.kern1.zeta", "semicolon"): 60,
    ("public.kern1.Gamma", "colon"): 95,
    ("public.kern1.Gamma", "semicolon"): 95,
    ("public.kern1.kappa", "public.kern2.comma"): 60,
    ("nine", "public.kern2.comma"): 60,
    ("public.kern1.Phi", "public.kern2.comma"): -96,
    ("public.kern1.Upsilon", "public.kern2.comma"): -99,
    ("public.kern1.v", "public.kern2.comma"): 0,  # as computed; in BOLD_KERNING, so no longer computed here
    ("questiondown", "nineoldstyle"): 60,
    ("backslash", "fiveoldstyle"): 40,
    # the Italic's, not wanted here
    ("public.kern1.C", "endash"): 0,
    ("public.kern1.C", "emdash"): 0,
    ("public.kern1.hyphen", "sevenoldstyle"): 0,
    ("questiondown", "sixoldstyle"): 0,
    # the slash all but touched the hook; no more than 90 (a PDF reader takes a kern from about 100 on for a space)
    ("slash", "uni0283"): 90,
    ("slash", "uni0282"): 90,
    ("slash", "uni0284"): 90,
    # what the lowercase's sides leave outside (2026-12-23, proofs/2026-12/lowercase-pairs-trial-2026-12-23.pdf)
    ("l", "s"): 28, ("public.kern1.b", "i"): 22, ("t", "i"): -12,
    ("n", "t"): None, ("u", "s"): None,  # the Italic's, scaled: not wanted here
    **E_BEFORE_S,  # as the Italic's, unscaled (2026-12-25, proofs/2026-12/bolditalic-es-2026-12-25.pdf)
    ("public.kern1.V", "public.kern2.i"): -28,  # Vi, just inside
    # as they were before the uprights' capitals got new sides (2026-12-23), which this one has not
    ("public.kern1.A", "public.kern2.T"): 0, ("public.kern1.T", "public.kern2.A"): -108,
    ("public.kern1.B", "public.kern2.AE"): -34, ("public.kern1.D", "public.kern2.AE"): -174,
    ("public.kern1.O", "public.kern2.AE"): -135, ("public.kern1.W", "public.kern2.AE"): -383,
    ("public.kern1.W", "public.kern2.comma"): -178, ("public.kern1.Y", "public.kern2.J"): -146,
    ("public.kern1.B", "public.kern2.A"): 0, ("public.kern1.S", "public.kern2.V"): 0,
    ("public.kern1.S", "public.kern2.Y"): 0, ("public.kern1.V", "public.kern2.v"): 0,
    ("public.kern1.V", "public.kern2.agrave"): -92, ("two", "public.kern2.comma"): -36,
    ("public.kern1.A", "public.kern2.hyphen"): None, ("public.kern1.uni041A", "public.kern2.hyphen"): None,
    ("public.kern1.hyphen", "public.kern2.uni0424"): None,
    ("public.kern1.uni042A", "public.kern2.hyphen"): None,
    ("public.kern1.hyphen", "public.kern2.Deltagreek"): None,
    # as they were before the other styles' LOWER_SIDES (2026-12-23), which this one has not
    ("public.kern1.V", "ae"): None, ("public.kern1.F", "uni018C"): None,
    ("public.kern1.A", "public.kern2.c"): -14, ("public.kern1.uni0430", "public.kern2.uni0442"): -71,
    # capitals beside a hyphen (2026-12-23): just inside the references' range (sign_pairs.py); 0: not the Italic's
    **beside_hyphen({
        "-J": -37, "-S": -49, "-X": -39, "-Z": -27, "-Σ": -35, "-Ω": 23,
        "-Ж": -74, "-Ч": -92, "-Э": -41, "-Я": -99, "B-": 0, "J-": 46, "N-": 45, "Q-": -38,
        "U-": 24, "Z-": -49, "Δ-": -169, "Λ-": -25, "Σ-": 18, "Φ-": -31, "Ψ-": 101, "Ђ-": -83,
        "Ћ-": 0, "Б-": 5, "Ф-": -35, "Ц-": 0, "Щ-": 0, "Ґ-": 0,
    }),
    # the case hyphen (2026-12-25) is kerned as the hyphen, but before Υ it meets
    # the curl the plain one passes under: unkerned
    **beside_case_hyphen({"-Υ": 0}),
    # quotes and hyphens (2026-12-22): the median of the reference italics, the
    # Italic's and the Bold Italic's together (a hyphen after a capital: the
    # Italic's, scaled); the rule sets A” and a hyphen before one plain by their sign
    # (the flat hyphen, 2026-12-23: looser before T V W Y, its bar fills the width the wave only reached at its ends)
    ("public.kern1.T", "public.kern2.hyphen"): -126,  # as its twins below; the rule gave -76
    ("public.kern1.hyphen", "public.kern2.T"): -46, ("public.kern1.hyphen", "public.kern2.V"): -36,
    ("public.kern1.hyphen", "public.kern2.Y"): -113,
    # Cyrillic and Greek capitals beside a hyphen, as their Latin twins T Y V
    # (Ъ Ћ Ђ, in Т's group, as before: their bars overhang less)
    ("public.kern1.hyphen", "uni0402"): -43, ("public.kern1.hyphen", "uni040B"): -39, ("public.kern1.hyphen", "uni042A"): 0,
    ("public.kern1.hyphen", "public.kern2.uni040E"): -70, ("public.kern1.hyphen", "public.kern2.Upsilon"): -70,
    ("public.kern1.hyphen", "public.kern2.uni0474"): -36,
    # (before a hyphen its own T Y V's too: the Italic's scaled are tighter; Г Γ into the range)
    ("public.kern1.uni0423", "public.kern2.hyphen"): -73, ("public.kern1.Upsilon", "public.kern2.hyphen"): -73,
    ("public.kern1.uni0474", "public.kern2.hyphen"): -129, ("public.kern1.uni0413", "public.kern2.hyphen"): -56,
    ("public.kern1.Gamma", "public.kern2.hyphen"): -25,
    ("public.kern1.quoteleft", "public.kern2.A"): -104, ("public.kern1.A", "public.kern2.quoteright"): -123,
    # ƒ a/c/g/q/s: the Bold Italic's cursive ƒ keeps its hanging tail and needs
    # its own kerning after the upright ƒ was loosened for its new upright tail
    # (2026-12-08 / 2026-12-12)
    ("florin", "public.kern2.a"): -229,
    ("florin", "public.kern2.c"): -229,
    ("florin", "public.kern2.g"): -208,
    ("florin", "q"): -229,
    ("florin", "s"): -229,
    # ſ ſſ before the round letters tighter than the Regular's -60
    # (from a proof at 0 to -80, 2026-11-05: ſc too wide); the
    # accented ones kept clear by kern_clear.GUARDED_AGAINST
    **{(left, right): -80 for left in ("longs", "longs_longs")
       for right in ("public.kern2.c", "public.kern2.egrave", "public.kern2.g", "q")},
    # NJ: set plain at 0 (Phase 8 step 4, 2026-12-12; overrides italic_kerning's -40)
    ("public.kern1.N", "public.kern2.J"): 0,
    # Ƙ and Ƴ before T: top-right hooks droop into T's hanging left serif (Phase 8 step 4, 2026-12-12)
    ("uni0198", "public.kern2.T"): 90,
    ("uni01B3", "public.kern2.T"): 90,
    # Greek against Greek references, as the Bold Italic's Latin sets them
    # (scripts/quality/greek_pairs.py; updated Phase 8 step 4, 2026-12-12)
    ("public.kern1.delta", "public.kern2.iota"): 78,  # δι
    ("public.kern1.omicron", "public.kern2.upsilon"): 69,  # ου
    ("public.kern1.tau", "public.kern2.iota"): -35,  # τι (-70 -> -35, 2026-12-12)
    ("public.kern1.tau", "public.kern2.etatonos"): -150,  # τη (-95 -> -150, after the Greek +14 a side, 2026-12-13)
    ("public.kern1.nu", "public.kern2.delta"): 20,  # νθ (-76 -> 20, 2026-12-12)
    ("public.kern1.tau", "public.kern2.omega"): -45,  # τω (after the Greek +14 a side, 2026-12-13)
    ("public.kern1.tau", "public.kern2.omicron"): -45,  # το (same)
    ("public.kern1.theta", "public.kern2.nu"): 0,  # θν (74 -> 0, same)
    ("uni0447", "public.kern2.uni0433"): -50,  # чн (-55 after the Cyrillic +6 a side, 2026-12-13; чи out of range by a hair, 2026-12-23)
    ("public.kern1.epsilon", "public.kern2.lambda"): -75,  # ελ (2026-12-12)
    ("public.kern1.upsilon", "public.kern2.sigma1"): -80,  # υς
    ("public.kern1.tau", "public.kern2.epsilontonos"): -90,  # τε
    ("public.kern1.mugreek", "public.kern2.pi"): -100,  # μπ
    # where Charis and Libertinus agree against the Bold Italic (tests/test_greek_pairs.py)
    ("public.kern1.mugreek", "public.kern2.alphatonos"): 50,  # μα
    ("public.kern1.lambda", "public.kern2.alphatonos"): 31,  # λα
    ("public.kern1.alpha", "delta"): 63,  # αδ (0 before strokes)
    ("public.kern1.alpha", "theta"): 10,  # αθ, the θ closed (δ ϐ in its class stay)
    # after emboldening by weight σ's thin arm is spaced in: σα σω σφ tight;
    # ση συ σκ loosened/tightened on the redrawn Greek lowercase (2026-12-12)
    ("public.kern1.sigma", "public.kern2.alphatonos"): 58,  # σα
    ("public.kern1.sigma", "public.kern2.omega"): 66,  # σω
    ("public.kern1.sigma", "phi"): 60,  # σφ (σο, in the same group, is in range)
    ("public.kern1.sigma", "public.kern2.etatonos"): -75,  # σή (2026-12-12)
    ("public.kern1.sigma", "public.kern2.upsilon"): -75,  # συ (2026-12-12)
    ("public.kern1.sigma", "public.kern2.kappa"): -105,  # σκ (2026-12-12)
    # Greek ζ optically spaced after redrawn curl (Phase 8 step 4, 2026-12-12)
    ("public.kern1.zeta", "public.kern2.Phi"): -90,
    ("public.kern1.zeta", "public.kern2.Theta"): -70,
    ("public.kern1.zeta", "public.kern2.Omicron"): -90,
    ("public.kern1.zeta", "public.kern2.uni03F9"): -80,
    ("public.kern1.zeta", "public.kern2.Deltagreek"): 210,
    ("public.kern1.zeta", "public.kern2.Alpha"): 190,
    ("public.kern1.zeta", "public.kern2.Lambda"): 190,
    ("public.kern1.zeta", "public.kern2.Sigma"): 110,
    ("public.kern1.zeta", "public.kern2.Omegagreek"): 60,
    ("public.kern1.zeta", "public.kern2.colon"): 0,
    ("zeta", "colon"): None,
    # Greek χ cleared of all overlaps after redrawn curl (Phase 8 step 4, 2026-12-12)
    ("public.kern1.chi", "public.kern2.Tau"): -50,
    ("chi", "Psi"): None,
    ("public.kern1.chi", "public.kern2.Psi"): -110,
    ("public.kern1.chi", "public.kern2.Upsilon"): -40,
    ("public.kern1.chi", "public.kern2.Sigma"): -120,
    ("public.kern1.chi", "public.kern2.Alpha"): -80,
    ("public.kern1.chi", "public.kern2.Lambda"): -80,
    ("public.kern1.chi", "public.kern2.Chi"): -90,
    ("public.kern1.chi", "public.kern2.Deltagreek"): -70,
    ("public.kern1.chi", "public.kern2.comma"): -50,  # (-125 before the comma came nearer, 2026-12-25)
    # tight against the references after the spacing of 2026-10-20
    ("public.kern1.delta", "public.kern2.etatonos"): 62,  # δη
    ("public.kern1.rho", "public.kern2.etatonos"): 60,  # ρη
    ("public.kern1.rho", "public.kern2.upsilon"): 56,  # ρυ
    ("public.kern1.eta", "public.kern2.mugreek"): 66,  # ημ
    # tight against the references after emboldening by strokes (2026-10-28):
    # the rounds' ink sits otherwise in the same advances
    ("public.kern1.omega", "public.kern2.rho"): 81,  # ωρ
    ("public.kern1.omega", "public.kern2.mugreek"): 50,  # ωμ
    ("public.kern1.rho", "public.kern2.omega"): 50,  # ρω
    ("public.kern1.gamma", "public.kern2.alphatonos"): 53,  # γα
    # wide after G2 refit λ's legs (2026-10-28; Charis and Libertinus agree)
    ("public.kern1.lambda", "public.kern2.lambda"): -72,  # λλ
    # Cyrillic against Cyrillic references, as the Bold Italic's Latin sets
    # them (greek_pairs.py --script cyrillic): а a little wide before the
    # letters with a stem (аг ак ан ап ар ащ) and з э
    ("public.kern1.uni0430", "public.kern2.uni0433"): -56,  # ан
    ("public.kern1.uni0430", "public.kern2.uni0437"): -60,  # аз
    ("uni043A", "public.kern2.uni043B"): -76,  # кл
    ("uni0427", "public.kern2.uni043B"): -110,  # Чл
    ("public.kern1.uni0413", "public.kern2.uni0434"): -100,  # Гд (the Italic's -196, scaled)
    # loose after emboldening by strokes (2026-10-28): the entries and exits
    # shorter in the same advances
    ("uni0448", "public.kern2.uni0442"): -69,  # шт
    ("uni0456", "public.kern2.uni0433"): -68,  # ін
    ("public.kern1.uni0413", "public.kern2.uni0431"): 68,  # Гб (-46)
    ("public.kern1.uni0422", "public.kern2.uni0431"): 34,  # Тб (-42)
    ("public.kern1.uni0430", "public.kern2.uni043B"): -55,  # ал (loose after emboldening by weight)
    # re-proofed on the stroked letters 2026-11-14; retuned after Phase 8 step 4
    # lowercase sidebearing pass (2026-12-12)
    ("u", "t"): 30,  # 60 -> 30 (t +24L, 2026-12-12)
    ("w", "a"): 57,
    ("g", "h"): 30,  # 43 -> 30 (g +42R, h +22L, 2026-12-12)
    ("f", "r"): -45,  # -95 -> -45 (f +15R, 2026-12-12)
    ("f", "public.kern2.i"): -35,  # 2026-12-12
    ("g", "a"): 35,  # 89 -> 35 (g +42R, 2026-12-12)
    ("i", "f"): 10,  # 75 -> 10 (f +62L, 2026-12-12)
    ("G", "r"): 90,  # 121 -> 90: loose against the references on both measures (Größe), 2026-11-14
    ("a", "f"): 10,  # 66 -> 10 (f +62L, 2026-12-12)
    ("v", "a"): 55,  # 50 -> 55, 2026-12-06: the a's bowl on o, fuller at its upper left (share 0.855 -> 0.87, refs 0.865-1.152)
    ("u", "f"): 35,  # 92 -> 35 (f +62L, 2026-12-12)
    ("R", "e"): 39,
    ("f", "t"): 25,  # -30 -> 25 (2026-12-12)
    # small caps close against their neighbours in a word (ZWÖLF
    # BOXKÄMPFER, 2026-11-01): the white of B O 232 and E R 291 against the
    # 350-375 around them; the Bold's 282 and 317
    ("public.kern1.B.sc", "public.kern2.O.sc"): 40,
    ("e.sc", "r.sc"): 20,
    # a little wide at the tighter spacing of 2026-11-01 (ин лн, 0.16 past the
    # references, greek_pairs.py --script cyrillic); уч pulled 15u (2026-12-12)
    ("uni0438", "public.kern2.uni0433"): -20,
    ("uni043B", "public.kern2.uni0433"): -20,
    ("public.kern1.uni0443", "public.kern2.uni0447"): -15,
    ("public.kern1.X.sc", "k.sc"): -30,
    # after the capitals' new sides (2026-12-23): back inside the references' range;
    # those the Italic changed for itself stay as they were here
    ("public.kern1.F", "public.kern2.comma"): -205,  # F,
    ("public.kern1.F", "public.kern2.A"): -148,  # FA
    ("public.kern1.F", "public.kern2.j"): -45,  # Fj
    ("public.kern1.P", "public.kern2.egrave"): -78,  # Pè
    ("public.kern1.V", "public.kern2.a"): -165,  # Væ
    ("public.kern1.V", "public.kern2.egrave"): -148,  # Vè
    ("public.kern1.D", "public.kern2.hyphen"): -29,  # D-
    ("public.kern1.F", "public.kern2.hyphen"): -27,  # F-
    ("public.kern1.O", "public.kern2.hyphen"): -27,  # O-
    ("public.kern1.hyphen", "public.kern2.O"): -25,  # -O
    ("public.kern1.hyphen", "public.kern2.uni0409"): -49,  # -Л
    ("public.kern1.hyphen", "public.kern2.C"): None,  # -C
    ("public.kern1.hyphen", "public.kern2.U"): None,  # -U
    ("uni0414", "public.kern2.hyphen"): None,  # Д-
    ("public.kern1.hyphen", "public.kern2.uni0417"): None,  # -З
    ("public.kern1.hyphen", "public.kern2.uni0404"): None,  # -С
    ("public.kern1.uni042D", "public.kern2.hyphen"): None,  # Э-
    ("public.kern1.uni0404", "public.kern2.hyphen"): None,  # Є-
    ("public.kern1.Theta", "public.kern2.hyphen"): None,  # Θ-
    ("public.kern1.hyphen", "public.kern2.Theta"): None,  # -Θ
    ("public.kern1.hyphen", "public.kern2.Lambda"): None,  # -Λ
    ("public.kern1.hyphen", "public.kern2.Phi"): None,  # -Φ
    ("public.kern1.hyphen", "public.kern2.Psi"): None,  # -Ψ
    # beside the brackets' and quotes' new sides (2026-12-25, proofs/2026-12/brackets-quotes-bolds-trial-2026-12-25.pdf):
    # what the shift would set tighter than any reference (spacing_audit.py) keeps its room
    ("quotedblleft", "uni0414"): -217,  # “Д
    ("public.kern1.quoteleft", "public.kern2.uni0414"): -217,  # ‘Д
    ("public.kern1.quoteleft", "oslash"): 55,  # “ø
    ("public.kern1.quoteleft", "public.kern2.omicron"): 55,  # “φ
    ("public.kern1.quoteleft", "oslash.sc"): 55,  # “ø
    ("public.kern1.Psi", "public.kern2.quoteright"): 40,  # Ψ”
    ("public.kern1.rho", "parenright"): 70,  # ρ)
    ("fiveoldstyle", "public.kern2.quoteright"): 40,  # 5’
    ("public.kern1.Psi", "parenright"): 69,  # Ψ)
    ("public.kern1.quoteleft", "public.kern2.psi"): 55,  # “ψ
    ("public.kern1.quoteleft", "public.kern2.O.sc"): 55,  # “q
    ("public.kern1.Upsilon", "public.kern2.quoteright"): 40,  # Υ’
    ("oneoldstyle", "public.kern2.quoteright"): 40,  # 1’
    ("public.kern1.quoteleft", "fiveoldstyle"): 53,  # ‘5
    ("public.kern1.quoteleft", "public.kern2.delta"): 50,  # “θ
    ("public.kern1.quoteleft", "public.kern2.alphatonos"): 47,  # “α
    ("public.kern1.quoteleft", "public.kern2.zeta"): 47,  # “ζ
    ("quoteleft", "sevenoldstyle"): 46,  # ‘7
    ("public.kern1.xi", "parenright"): 45,  # ξ)
    ("public.kern1.quoteleft", "q"): 45,  # “q
    ("quotedblbase", "public.kern2.nu"): 20,  # „ν
    ("public.kern1.iota", "public.kern2.quoteright"): 40,  # ι’
    ("public.kern1.zeta", "parenright"): 43,  # ζ)
    ("public.kern1.quoteleft", "uni0276"): 42,  # “ɶ
    ("public.kern1.quoteleft", "public.kern2.C.sc"): 41,  # “g
    ("public.kern1.quoteleft", "public.kern2.Upsilon"): 40,  # ‘Υ
    ("public.kern1.quoteleft", "s.sc"): 36,  # “s
    ("quotedblbase", "uni0292"): 20,  # „ʒ
    ("quotedblbase", "public.kern2.iota"): 20,  # „ι
    ("quotedblleft", "fiveoldstyle"): 30,  # “5
    ("fouroldstyle", "parenright"): 28,  # 4)
    ("public.kern1.quoteleft", "public.kern2.a"): 27,  # “a
    ("public.kern1.quoteleft", "public.kern2.agrave"): 27,  # no nearer than a
    ("public.kern1.quoteleft", "public.kern2.Phi"): 24,  # “Φ
    ("public.kern1.quoteleft", "public.kern2.uni0424"): 24,  # “Ф
    ("quotedblleft", "sevenoldstyle"): 22,  # “7
    ("public.kern1.quoteleft", "uni0266"): 21,  # “ɦ
    ("public.kern1.N", "public.kern2.quoteright"): 20,  # N’
    ("public.kern1.quoteleft", "six"): 15,  # ‘6
    ("public.kern1.U", "parenright"): 14,  # U)
    ("public.kern1.quoteleft", "public.kern2.gamma"): 14,  # “γ
    # kerned in the Bold, so no longer computed here: as they were
    ("public.kern1.delta", "public.kern2.quoteright"): 0,  # δ”
    ("public.kern1.quoteleft", "m.sc"): 0,  # ‘m
    ("uni0268", "public.kern2.quoteright"): 0,  # ɨ”
    ("public.kern1.quoteleft", "public.kern2.uni0437"): 0,  # ‘э
    ("public.kern1.Upsilon", "bracketright"): 0,  # Υ]
    ("public.kern1.delta", "parenright"): 0,  # δ)
    ("public.kern1.uni0413", "public.kern2.quoteright"): 0,  # Г”
    ("public.kern1.Psi", "bracketright"): 0,  # Ψ]
    ("public.kern1.Deltagreek", "public.kern2.quoteright"): -196,  # Δ”
    ("public.kern1.quoteleft", "public.kern2.y"): 0,  # ‘y
    ("quotedblbase", "threeoldstyle"): 0,  # „3
    ("quoteleft", "x.sc"): 0,  # ‘x
    ("public.kern1.quoteleft", "oneoldstyle"): 0,  # ‘1
    ("braceleft", "uni026C"): 0,  # {ɬ
    ("threeoldstyle", "public.kern2.quoteright"): 0,  # 3”
    ("g.sc", "parenright"): 0,  # g)
    ("quotedblleft", "x.sc"): 2,  # “x
    ("public.kern1.lambda", "public.kern2.quoteright"): 0,  # λ”
    ("public.kern1.quoteleft", "z.sc"): 0,  # ‘z
    ("public.kern1.Lambda", "public.kern2.quoteright"): -187,  # Λ”
    ("public.kern1.x", "public.kern2.quoteright"): 0,  # x”
    ("public.kern1.L", "public.kern2.quoteright"): -161, ("uni0245", "public.kern2.quoteright"): -123,  # L” Ʌ”
    ("public.kern1.F", "public.kern2.quoteright"): 0,  # F”
    ("public.kern1.quoteleft", "public.kern2.pi"): 0,  # ‘π
    # the German closing quote after A and L stood wide in every style (the designer,
    # 2026-12-26, proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); А Α take A's (kern_twins.py)
    ("public.kern1.A", "public.kern2.quoteleft"): -245, ("public.kern1.L", "public.kern2.quoteleft"): -260,
    ("Lcaron", "public.kern2.quoteleft"): 0,  # its top reaches the quote
    # Greek after χ and ζ: every kern stood tighter than the references set it, ζ's round and straight
    # neighbours alike (the designer, 2026-12-27, proofs/2026-12/reading-pairs-trial-2026-12-27.pdf)
    ("public.kern1.chi", "public.kern2.alphatonos"): 0, ("public.kern1.chi", "public.kern2.delta"): -20,
    ("public.kern1.chi", "public.kern2.epsilontonos"): -28, ("public.kern1.chi", "public.kern2.gamma"): -16,
    ("public.kern1.chi", "public.kern2.lambda"): 0, ("public.kern1.chi", "public.kern2.nu"): -32,
    ("public.kern1.chi", "public.kern2.omega"): 0, ("public.kern1.chi", "public.kern2.omicron"): -5,
    ("public.kern1.chi", "public.kern2.psi"): -64, ("public.kern1.zeta", "public.kern2.alphatonos"): -15,
    ("public.kern1.zeta", "public.kern2.chi"): 0, ("public.kern1.zeta", "public.kern2.delta"): 0,
    ("public.kern1.zeta", "public.kern2.etatonos"): 0, ("public.kern1.zeta", "public.kern2.gamma"): 0,
    ("public.kern1.zeta", "public.kern2.nu"): 0, ("public.kern1.zeta", "public.kern2.omega"): 0,
    ("public.kern1.zeta", "public.kern2.omicron"): 0, ("public.kern1.zeta", "public.kern2.psi"): 0,
    # Bulgarian л, whose serifs met or all but met the letter before it (Кл хл overlapped in the Bold)
    ("uni043B.loclBGR", "uni043B.loclBGR"): None, ("uni0410", "uni043B.loclBGR"): 8,
    ("uni0425", "uni043B.loclBGR"): 8, ("uni0427", "uni043B.loclBGR"): 8,
}

# the Bold Italic's closed rounds: the stroked counter ran nearly straight
# with tight turns (o, top right and bottom left), o.sc's a rounded
# rectangle (2026-11-05: "very unround"); the Italic's counter
# put in its place (italic_counter); their slashed forms through their ring.
# g's bowl too: stroked it came to a point at the bottom left, where the
# Italic's is round (2026-11-06: c g C G unround inside); the
# open rounds' insides from the Italic's run (italic_inside)
ITALIC_OVALS = OVALS | {"o.sc", "g"}

# the lining figures' sides (space_figures.py), as data_italic's
# ITALIC_FIGURE_SIDES: over the H's, side by side, no foot floor. With the
# Regular's table the figures stood right of the letters as the Italic's
# did (0 o 0.11 of the cap height, references 0.19-0.23). Over H H they
# read tighter than every reference (0.85, references 1.04-1.32), but that
# is the Bold Italic's loose capitals (H H 0.32 of the cap height,
# references 0.22-0.25): over the cap height the figure pairs were within
# the references' range. Fitted 2026-11-14 by figure_pairs.py's absolute
# fit (over the cap height), rounded to 5; chosen without the foot floor on
# proofs/2026-11/figures-italics-2026-11-14.pdf.
BOLD_ITALIC_FIGURE_SIDES = {
    "zero": (-55, -85), "one": (25, 15), "two": (-15, -75), "three": (5, -60), "four": (25, -25),
    "five": (-35, -30), "six": (-65, -45), "seven": (35, -10), "eight": (-60, -75), "nine": (-15, -85),
}

# the tabular figures narrower than the 0 by this (the designer, 2026-12-25,
# proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): in columns they stood looser than in any reference
BOLD_ITALIC_TABULAR_NARROWER = 50

# the caron of ť ľ had run into the stem: its offset from the right edge of the letter's
# ink, the width kept (composites.place_carons) (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
BOLD_ITALIC_CARON_CLEAR = {"tcaron": ("t", -129), "lcaron": ("l", -147)}

# The capitals' sides, (left, right) in units added by letter (the designer, 2026-12-23, form B
# of proofs/2026-12/capitals-sides-italics-trial-2026-12-23.pdf): the straight ones stood looser
# than in any reference, the rounds too. The lowercase below
BOLD_ITALIC_LOWER_SIDES = {
    **{c: (-40, 0) for c in "BEFKLPR"}, **{c: (-30, 0) for c in "CG"}, **{c: (-30, -20) for c in "OQ"},
    "D": (-40, -20), "H": (-40, -40), "I": (-40, -40), "M": (-30, -40), "N": (-30, -20),
    "S": (-56, -10), "T": (-14, -30), "U": (-24, -14), "V": (0, -14), "W": (0, -14),
    "X": (-20, -34), "Y": (36, -14), "Z": (-24, 0),
    # shaped as one of these, drawn too differently for side_table to see
    **{c: (-40, 0) for c in "КҚБꞭ"}, **{c: (-40, -20) for c in "ÐƉƊЮ"},
    **{c: (-30, -20) for c in "ØƟΘϴӨѲɊ"}, **{c: (-30, 0) for c in "ŒƓǤȻЄϹ"}, **{c: (0, -30) for c in "ƆЭϽ"},
    "T_h": (-14, 0), "Q_u": (-30, 0),
    # the lowercase (the designer, 2026-12-23, proofs/2026-12/lowercase-pairs-trial-2026-12-23.pdf):
    # v w stood tight on the right, t f i k on the left
    "b": (0, 16), "e": (0, 14), "f": (30, 0), "g": (0, 18), "i": (18, 0), "k": (16, 0), "p": (8, 0),
    "q": (0, 18), "t": (32, 0), "v": (0, 40), "w": (0, 34), "y": (14, 0),
    "æ": (0, 14), "œ": (0, 14), "ę": (0, 14), "ŧ": (32, 0), "ỽ": (0, 40),
    # small capitals of the IPA, h's and l's kin, ɽ: f's, k's or p's side only by chance
    **{c: (0, 0) for c in "ɪɴʜᴆᴇᴋᴎᴘⱻꜰꟺħɦɧⱨȴɭɮɽ"},
    # as their letter, drawn too differently for side_table to see
    **{c: (32, 0) for c in "ʈȶ𝼉"}, **{c: (30, 0) for c in "ᵮᶂ"}, **{c: (14, 0) for c in "ɏỿ"}, "ƥ": (8, 0),
    "f.short": (30, 0), "ff.short": (30, 0),  # (f and ff at an offset)
    # the old-style figures (the designer, 2026-12-25,
    # proofs/2026-12/oldstyle-figures-spacing-2026-12-25.pdf): tighter than in any reference,
    # 1 3 7 most; the tabular forms stay as they are
    # then all 80 to the left in their width (the designer, 2026-12-25,
    # proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): they stood tight before letters and
    # signs, loose after them; figure to figure is as before
    "zerooldstyle": (-90, 74), "oneoldstyle": (-6, 146), "twooldstyle": (-52, 93), "threeoldstyle": (-6, 109),
    "fouroldstyle": (-18, 146), "fiveoldstyle": (-45, 114), "sixoldstyle": (-90, 102), "sevenoldstyle": (-48, 153),
    "eightoldstyle": (-45, 116), "nineoldstyle": (-90, 70), "zerooldstyle.zero": (-90, 74),
    # the stops, the hyphen and the dashes (the designer, 2026-12-25,
    # proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): they stood further from the letter before than in any
    # reference. Here, not in the glyphs, so that no computed kerning takes it back
    "period": (-75, 0), "ellipsis": (-75, 0), "comma": (-60, 0),
    "colon": (-100, 0), "semicolon": (-90, 0), "uni037E": (-90, 0),
    "quotesinglbase": (-60, -20), "quotedblbase": (-60, -20),  # where the comma stands (ITALIC_STANDS_AS)
    "hyphen": (-35, 0), "hyphen.case": (-35, 0),
    "uni2010.case": (-35, 0), "uni2011.case": (-35, 0),
    "endash": (-100, -15), "endash.case": (-100, -15),
    "emdash": (-140, -20), "emdash.case": (-140, -20), "uni2015.case": (-140, -20),
    # the brackets and quotes (the designer, 2026-12-25, form A of
    # proofs/2026-12/brackets-quotes-bolds-trial-2026-12-25.pdf): further from the letters inside
    # them than in any reference. The low quotes are made of the comma's kin and have their own
    "parenleft": (0, -60), "parenleft.case": (0, -60),
    "parenright": (-70, -60), "parenright.case": (-70, -60),
    "bracketright": (0, -60), "bracketright.case": (0, -60),
    "quoteleft": (0, -55), "quotedblleft": (0, -55), "quoteright": (-40, 0), "quotedblright": (-40, 0),
    # the signs (the designer, 2026-12-26, form A of
    # proofs/2026-12/signs-sides-trial-2026-12-26.pdf): they stood further from letters and
    # figures than in any reference
    # (&: 58, not 55: its small cap, scaled and rounded, has a ripple or an uneven turn at 52-57)
    "ampersand": (-58, -20), "asterisk": (-85, -140), "percent": (-70, -70), "perthousand": (-70, -70),
    "section": (-105, -155), "dagger": (-55, -110), "daggerdbl": (-25, -65), "paragraph": (-120, -65),
    "numbersign": (-70, -110), "degree": (-100, -210),
    "trademark": (-190, 170),  # it ran into what follows, as in the Italic
    # kinds of character that stood outside the references' range (the designer, 2026-12-26,
    # proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); each value holds what the letter's
    # shape gave it before
    # Cyrillic
    "л": (-35, 0), "м": (-35, 0), "љ": (-35, 0),
    # Greek
    "Γ": (-40, -25), "Δ": (0, -41), "Λ": (-9, -25), "Ξ": (-60, -17), "Σ": (-36, 0), "Ω": (-27, -22),
    # phonetic letters and modifiers
    "ɐ": (-19, 0), "ɑ": (0, -41), "ɒ": (-24, 0), "ɖ": (0, -60), "ɚ": (0, -60), "ɜ": (0, -31), "ɞ": (0, -11),
    "ɤ": (0, -60), "ɥ": (0, -25), "ɪ": (-26, 0), "ɫ": (0, -17), "ɬ": (0, -60), "ɭ": (0, -60), "ɳ": (0, -52),
    "ɴ": (-39, 0), "ɹ": (-60, 0), "ɺ": (0, -26), "ɽ": (-14, 0), "ʀ": (-17, -31), "ʁ": (-26, -10),
    "ʃ": (0, -11), "ʈ": (32, -44), "ʌ": (0, -49), "ʍ": (0, -42), "ʏ": (-60, -15), "ʘ": (-16, -11),
    "ʙ": (-26, 0), "ʛ": (0, -60), "ʜ": (-19, -11), "ʟ": (-24, 0), "ʡ": (0, -18), "ʢ": (0, -60),
    "uni02B2": (-42, 0), "uni02E0": (-60, 0), "uni02E4": (0, -34), "uni207F": (-51, 0),
    "uni02BC": (-25, -60), "uni02D0": (-60, -60),
}

# Common pairs of letters outside the references' range, moved to its nearer edge, no pair
# opened past 90 (a PDF reader takes more for a space): units on top of the kerning the pair has
# (common_kerning.py; the designer, 2026-12-26,
# proofs/2026-12/common-pairs-trial-2026-12-26.pdf).
BOLD_ITALIC_COMMON_PAIRS = {
    # room after the caron of ť ľ, moved clear of its stem (BOLD_ITALIC_CARON_CLEAR) (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
    "ťb": 10, "ťl": 10, "ťħ=": 30, "ťł=": 15, "ť”": 10,
    "ľb": 70, "ľh": 30, "ľk": 55, "ľl": 75, "ľħ=": 70, "ľł=": 80, "ľ*=": 20,
    "ťȉ=": 60, "ľï=": 35, "ľī=": 15, "ľĩ=": 20, "ľĭ=": 20,
    # ħ kerned as h; the hyphen before a tall letter, nearer to it than to the letter before (A, the designer, 2026-12-28, audit-trial-2026-12-28.pdf)
    "għ": 30, "dħ": 35, "lħ": 20, "uħ": 24, "’ħ": -44, "“ħ": 80,
    "-b": 50, "-f": 50, "-h": 50, "-k": 50, "-l": 50, "-t": 50, "-ħ": 50, "-ł": 50,
    # ď as near a round or low letter as ľ stands (2026-12-28, the designer: A of leftovers-trial-2026-12-28.pdf);
    # ď before u n m stands no wider than ľ and keeps its place
    "ďa": -105, "ďc": -105, "ďg": -105, "ďq": -105, "ďs": -105,
    "By": 87, "Cy": 90, "EC": 22, "EO": 26, "EU": 24, "Ey": 24, "Fi": -56,
    "Ft": 31, "Fy": -24, "Gr": -38, "Gy": 90, "IZ": 29, "Ly": 90, "Py": -57, "RE": 36, "RH": 28,
    "RJ": 60, "RK": 30, "RM": 40, "RZ": 27, "Rz": 90, "SJ": 28, "TG": 44, "TO": 44, "Tf": 36,
    "Vj": -39, "Vz": -37, "ZG": 24, "Zg": 54, "Zj": -21, "Zo": 23, "df": 26, "dh": 35, "gf": -46,
    "lh": 20, "py": 27, "uh": 24, "uv": 27, "yf": 59, "yg": 24,
    # judged again with the references' composites at their size, 2026-12-26
    # (common-pairs-trial-2-2026-12-26.pdf); Ľ its own glyph alone
    "gj": -61, "tj": -53, "jf": 30, "iq": 26, "iv": 26, "jv": 26, "ja": 24, "jg": 24, "uj": -20,
    # letters beside signs, 2026-12-26 (sign-pairs-trial-2026-12-26.pdf; i‘ ’i ’j again in
    # leftover-pairs-word-space-trial-2026-12-26.pdf)
    "’A": -106, "i‘": -98, "Z‘": -79, "’j": -96, "’i": -93, "’Y": -81, "’W": -67, "-J": 71, "’B": -40,
    "’D": -40, "’S": -58, "j“": -57, "g]": -53, "’5": -53, "’3": -49, "’h": -44, "’T": -47, "’X": -45,
    "’k": -44, "’L": -40, "g)": -41, "’N": -40, "’7": -41, "’E": -40, "’F": -40, "’H": -40, "’I": -40,
    "’K": -40, "’M": -40, "’P": -40, "’R": -40, "’b": -44, "’l": -44,
    # the slash before capitals (slash-capitals-trial-2026-12-26.pdf); W has V's
    "/B": -45, "/D": -45, "/E": -45, "/F": -45, "/H": -45, "/I": -45, "/K": -45, "/L": -45, "/M": -45,
    "/N": -45, "/P": -45, "/R": -45, "/T": -85, "/V": -85, "/X": -85, "/Y": -85, "/U": -32,
    # all but touching (scripts/quality/nearest.py), quotes, accents, African letters, 2026-12-26
    # (near-touches-, quotes-accents-, opening-quotes- and opening-quotes-bold-italic-trial-2026-12-26.pdf)
    "Vø": -110, "a’": -45, "fɔ": -50, "g’": -65, "o»": 22, "o›": 22, "rɔ": -50, "tɔ": -50, "t’": -65,
    "u’": -35, "ξλ": 25, "Чл": 57, "аґ": 13, "чґ": 12, "іґ": 30, "‘b": 80, "‘h": 80, "‘k": 80, "‘l": 80,
    "’?": -38, "’m": -60, "’n": -36, "’r": -60, "’s": -55, "’u": -36, "’x": -55, "’y": -60, "”?": -38,
    "Fỡ": 41, "Rè": 39, "Rê": 39, "Rë": 39, "Rē": 39, "Rě": 39, "Væ": -37, "Vǡ": 15, "Vȭ": 44, "Vȱ": 49,
    "Wȭ": 26, "Wȱ": 31, "Yǒ": 23, "Yǡ": 51, "Yȭ": 107, "Yȱ": 107, "gà": 35, "gâ": 35, "gã": 35, "gä": 35,
    "gå": 35, "gā": 35, "gă": 35, "và": 57, "vâ": 57, "vã": 57, "vä": 57, "vå": 57, "vā": 57, "vă": 57,
    "Ĝr": 90, "Ğr": 90, "Ġr": 90, "ťa": -93, "ťe": -93, "ťá": -93,
    # the last quotes beside letters, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
    "f’": 92, "‚i": -89, "‚m": -54, "‚r": -51, "„i": -89, "„m": -54, "„r": -51, "‚n": 24, "„n": 24,
    # brackets beside Cyrillic and Greek, the small yi beside itself, quotes beside the Latin letters
    # Cyrillic and Greek ones are drawn as, with those, 2026-12-27 (brackets-yi-latin-twins-trial-2026-12-27.pdf)
    "(г=": -121, "(д=": -38, "(ж=": -43, "(з=": -104, "(л=": -121, "(м=": -98, "(ц=": -92, "(ч=": -102,
    "(щ=": -94, "(ъ=": -65, "(э=": -96, "(я=": -121, "[д=": -39, "[ч=": -26, "щ)=": 50, "щ]=": 30, "(Л=": -103,
    "(У=": -43, "(Љ=": -103, "[Л=": -46, "[Ъ=": -35, "[Є=": 30, "[Љ=": -49, "Б)=": 26, "Д)=": 38, "Ф)=": -45,
    "Ц)=": 43, "Щ)=": 37, "Џ)=": 34, "(β=": -70, "(θ=": 31, "(μ=": -40, "(π=": -27, "(ρ=": -113, "(χ=": -59,
    "[θ=": 31, "[ρ=": -152, "[χ=": -76, "θ)=": 27, "μ)=": -32, "ρ)=": 74, "σ)=": -34, "ρ]=": 109, "Θ)=": -26,
    "Φ)=": -37, "Ψ)=": 30, "Ψ]=": 123, "“a=": 60, "‘a=": 60, "“c=": 22, "‘c=": 22, "„r=": -55, "‚r=": -55,
    "«y=": -26, "‹y=": -26, "a”=": -61, "a’=": -61, "e”=": -81, "e’=": -81, "o”=": -63, "o’=": -63, "m”=": -88,
    "m’=": -88, "p”=": -44, "p’=": -44, "c”=": -77, "c’=": -77, "y”=": -24, "y’=": -24, "x”=": -79, "x’=": -79,
    "i”=": -35, "i’=": -35, "s”=": -66, "s’=": -66, "«O=": -39, "‹O=": -39, "«C=": -36, "‹C=": -36, "«X=": -46,
    "‹X=": -46, "H”=": 32, "H’=": 32, "P»=": -45, "P›=": -45, "C»=": -28, "C›=": -28,
    # quotes beside capitals, Cyrillic and Greek, "=" a letter's shape alone, 2026-12-27
    # (quotes-capitals-greek-cyrillic-trial-2026-12-26.pdf)
    "“б=": 31, "‘б=": 31, "“в=": 63, "‘в=": 63, "“ж=": 70, "‘ж=": 70, "“я=": 27, "‘я=": 27, "“ї=": -39,
    "‘ї=": -39, "“ґ=": -44, "‘ґ=": -44, "“љ=": -33, "‘љ=": -33, "„г=": -29, "‚г=": -29, "„з=": -37, "‚з=": -37,
    "„к=": -56, "‚к=": -56, "„н=": -68, "‚н=": -68, "„ц=": -58, "‚ц=": -58, "„ш=": -54, "‚ш=": -54, "„щ=": -80,
    "‚щ=": -80, "„ы=": -59, "‚ы=": -59, "„ь=": -59, "‚ь=": -59, "„ю=": -69, "‚ю=": -69, "«ђ=": 45, "‹ђ=": 45,
    "«ћ=": 45, "‹ћ=": 45, "«љ=": 27, "‹љ=": 27, "в”=": -75, "в’=": -75, "г”=": -91, "г’=": -91, "ж”=": -47,
    "ж’=": -47, "з”=": -66, "з’=": -66, "и”=": -86, "и’=": -86, "й”=": -86, "й’=": -86, "к”=": -71, "к’=": -71,
    "л”=": -93, "л’=": -93, "м”=": -98, "м’=": -98, "н”=": -92, "н’=": -92, "ф”=": -26, "ф’=": -26,
    "ц”=": -106, "ц’=": -106, "ч”=": -115, "ч’=": -115, "ш”=": -132, "ш’=": -132, "щ”=": -72, "щ’=": -72,
    "ы”=": -99, "ы’=": -99, "э”=": -61, "э’=": -61, "ю”=": -62, "ю’=": -62, "я”=": -135, "я’=": -135,
    "љ”=": -69, "љ’=": -69, "њ”=": -68, "њ’=": -68, "э»=": 22, "э›=": 22, "“Д=": 61, "‘Д=": 61, "“Ж=": -58,
    "‘Ж=": -58, "“Й=": -31, "‘Й=": -31, "“К=": -21, "‘К=": -21, "“У=": -73, "‘У=": -73, "“Ц=": -45, "‘Ц=": -45,
    "“Ч=": -37, "‘Ч=": -37, "“Ш=": -36, "‘Ш=": -36, "“Щ=": -38, "‘Щ=": -38, "“Ы=": -43, "‘Ы=": -43, "“Ь=": -43,
    "‘Ь=": -43, "“Ю=": -43, "‘Ю=": -43, "“Ї=": -61, "‘Ї=": -61, "“Є=": 34, "‘Є=": 34, "“Џ=": -46, "‘Џ=": -46,
    "„Ж=": -62, "‚Ж=": -62, "„У=": -65, "‚У=": -65, "„Ф=": -63, "‚Ф=": -63, "„Ч=": -114, "‚Ч=": -114,
    "„Ъ=": -244, "‚Ъ=": -244, "„Э=": -39, "‚Э=": -39, "„Я=": -69, "‚Я=": -69, "«Л=": -31, "‹Л=": -31,
    "«У=": -106, "‹У=": -106, "«Ч=": -116, "‹Ч=": -116, "«Э=": -38, "‹Э=": -38, "«Љ=": -31, "‹Љ=": -31,
    "З”=": -38, "З’=": -38, "Й”=": 21, "Й’=": 21, "Л”=": 22, "Л’=": 22, "Ф”=": -51, "Ф’=": -51, "Ч”=": 25,
    "Ч’=": 25, "Ъ”=": -45, "Ъ’=": -45, "Ь”=": -64, "Ь’=": -64, "Э”=": -30, "Э’=": -30, "Ю”=": -33, "Ю’=": -33,
    "Ї”=": 37, "Ї’=": 37, "Љ”=": -46, "Љ’=": -46, "Њ”=": -43, "Њ’=": -43, "Џ”=": 20, "Џ’=": 20, "Б»=": 52,
    "Б›=": 52, "“α=": 33, "‘α=": 33, "“θ=": 48, "‘θ=": 48, "“λ=": -21, "‘λ=": -21, "“ρ=": 38, "‘ρ=": 38,
    "“φ=": 29, "‘φ=": 29, "“χ=": 21, "‘χ=": 21, "“ω=": 54, "‘ω=": 54, "„γ=": 29, "‚γ=": 29, "„ν=": -42,
    "‚ν=": -42, "„τ=": -109, "‚τ=": -109, "„ψ=": -41, "‚ψ=": -41, "«δ=": 25, "‹δ=": 25, "«ζ=": -24, "‹ζ=": -24,
    "«λ=": -42, "‹λ=": -42, "«τ=": 34, "‹τ=": 34, "α”=": -36, "α’=": -36, "μ”=": -56, "μ’=": -56, "σ”=": -185,
    "σ’=": -185, "χ”=": -373, "χ’=": -373, "β»=": 31, "β›=": 31, "γ»=": 22, "γ›=": 22, "ζ»=": 46, "ζ›=": 46,
    "κ»=": 26, "κ›=": 26, "ξ»=": 49, "ξ›=": 49, "ω»=": 22, "ω›=": 22, "“Θ=": 48, "‘Θ=": 48, "“Λ=": -64,
    "‘Λ=": -64, "“Ξ=": -50, "‘Ξ=": -50, "Π”=": 21, "Π’=": 21, "Ψ”=": 55, "Ψ’=": 55, "Θ»=": 24, "Θ›=": 24,
    "“B=": -54, "‘B=": -54, "“D=": -43, "‘D=": -43, "“E=": -61, "‘E=": -61, "“F=": -63, "‘F=": -63, "“H=": -35,
    "‘H=": -35, "“I=": -41, "‘I=": -41, "“K=": -35, "‘K=": -35, "“L=": -33, "‘L=": -33, "“N=": -31, "‘N=": -31,
    "“P=": -43, "‘P=": -43, "“R=": -42, "‘R=": -42, "“U=": -28, "‘U=": -28, "“V=": -31, "‘V=": -31, "“W=": -27,
    "‘W=": -27, "„C=": -27, "‚C=": -27, "„G=": -24, "‚G=": -24, "„O=": -27, "‚O=": -27,
    "„Q=": -26, "‚Q=": -26, "„X=": -22, "‚X=": -22, "«V=": -121, "‹V=": -121, "«W=": -28, "‹W=": -28,
    "«Y=": -86, "‹Y=": -86, "«Z=": -23, "‹Z=": -23, "B”=": -23, "B’=": -23, "D”=": -52, "D’=": -52, "I”=": 24,
    "I’=": 24, "J”=": 27, "J’=": 27, "L”=": 55, "L’=": 55, "O”=": -65, "O’=": -65, "P”=": -67, "P’=": -67,
    "Q”=": -61, "Q’=": -61, "R”=": -57, "R’=": -57, "Z”=": -23, "Z’=": -23, "V»=": -158, "V›=": -158,
    "W»=": -91, "W›=": -91, "Y»=": -207, "Y›=": -207, "“Г=": -61, "‘Г=": -61, "“И=": -35, "‘И=": -35,
    "“П=": -61, "‘П=": -61, "“Њ=": -35, "‘Њ=": -35, "“Γ=": -61, "‘Γ=": -61, "“Π=": -61, "‘Π=": -61,
    # figures side by side, 2026-12-27 (figure-pairs-trial-2026-12-27.pdf)
    "04": 55, "11": 40, "24": 15, "34": 45, "40": 50, "41": 40, "43": 70, "44": 70, "45": 70, "46": 70,
    "48": 70, "54": 45, "64": 45, "71": 15, "84": 10, "94": 45,
    # the háček all but touched the ascender after it (2026-12-27)
    "ěb": 28, "ěk": 10, "ěl": 30, "čb": 24, "čl": 24,
    # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
    # recheck-trial, 2026-12-27 (the designer): Ƙ, Ľ, Ɓ Ɗ after U, У Д, a capital before a Greek one with tonos
    "ƘA": 145, "ƘI": 106, "ƘÆ": 145, "ΑΆ": 246, "ΑᾺ": 4, "ΒΈ": 93, "ΒΉ": 93, "ΒΊ": 93, "ΒΌ": 50, "ΓΈ": 142,
    "ΓΉ": 142, "ΓΊ": 142, "ΓΌ": 99, "ΓῈ": 175, "ΓῊ": 175, "ΓῚ": 175, "ΓῸ": 128, "ΔΆ": 181, "ΕΆ": 164, "ΕΈ": 87,
    "ΕΉ": 87, "ΕΊ": 87, "ΕΌ": 44, "ΕᾺ": 88, "ΕῈ": 119, "ΕῊ": 119, "ΕῚ": 119, "ΕῸ": 72, "ΖΆ": 170, "ΖῈ": 28,
    "ΖῊ": 28, "ΖῚ": 28, "ΗΆ": 198, "ΗΈ": 56, "ΗΉ": 56, "ΗΊ": 56, "ΗΌ": 14, "ΗᾺ": 169, "ΗῈ": 200, "ΗῊ": 200,
    "ΗῚ": 200, "ΗῸ": 153, "ΗῺ": 23, "ΘΈ": 72, "ΘΉ": 72, "ΘΊ": 72, "ΘΌ": 29, "ΙΆ": 190, "ΙΈ": 49, "ΙΉ": 49, "ΙΊ": 49,
    "ΙΌ": 6, "ΙᾺ": 164, "ΙῈ": 195, "ΙῊ": 195, "ΙῚ": 195, "ΙῸ": 148, "ΙῺ": 18, "ΚΆ": 222, "ΚΈ": 45, "ΚΉ": 45,
    "ΚΊ": 45, "ΚᾺ": 157, "ΚῈ": 188, "ΚῊ": 188, "ΚῚ": 188, "ΚῺ": 11, "ΛΆ": 233, "ΜΆ": 202, "ΜΈ": 57, "ΜΉ": 57,
    "ΜΊ": 57, "ΜΌ": 15, "ΜᾺ": 172, "ΜῈ": 203, "ΜῊ": 203, "ΜῚ": 203, "ΜῸ": 156, "ΜῺ": 26, "ΝΈ": 100, "ΝΉ": 100,
    "ΝΊ": 100, "ΝῈ": 245, "ΝῊ": 245, "ΝῚ": 245, "ΝῪ": 33, "ΝῺ": 68, "ΞΆ": 151, "ΞΈ": 99, "ΞΉ": 99, "ΞΊ": 99,
    "ΞΌ": 56, "ΞᾺ": 93, "ΞῈ": 124, "ΞῊ": 124, "ΞῚ": 124, "ΞῸ": 77, "ΟΈ": 46, "ΟΉ": 46, "ΟΊ": 46, "ΟΌ": 4, "ΠΆ": 198,
    "ΠΈ": 51, "ΠΉ": 51, "ΠΊ": 51, "ΠΌ": 8, "ΠᾺ": 166, "ΠῈ": 197, "ΠῊ": 197, "ΠῚ": 197, "ΠῸ": 150, "ΠῺ": 20, "ΡΆ": 4,
    "ΡΈ": 132, "ΡΉ": 132, "ΡΊ": 132, "ΡΌ": 89, "ΣΆ": 161, "ΣΈ": 87, "ΣΉ": 87, "ΣΊ": 87, "ΣΌ": 44, "ΣᾺ": 88,
    "ΣῈ": 119, "ΣῊ": 119, "ΣῚ": 119, "ΣῸ": 72, "ΤΈ": 149, "ΤΉ": 149, "ΤΊ": 149, "ΤΌ": 106, "ΤῈ": 181, "ΤῊ": 181,
    "ΤῚ": 181, "ΤῸ": 134, "ΤῺ": 4, "ΥΈ": 172, "ΥΉ": 172, "ΥΊ": 172, "ΥῈ": 183, "ΥῊ": 183, "ΥῚ": 183, "ΥῺ": 5,
    "ΦΈ": 13, "ΦΉ": 13, "ΦΊ": 13, "ΧΆ": 246, "ΧᾺ": 100, "ΧῈ": 131, "ΧῊ": 131, "ΧῚ": 131, "ΨΈ": 197, "ΨΉ": 197,
    "ΨΊ": 197, "ΨΌ": 154, "ΨΏ": 24, "ΨῈ": 173, "ΨῊ": 173, "ΨῚ": 173, "ΨῸ": 126, "ΩΆ": 146, "ΩΈ": 88, "ΩΉ": 88,
    "ΩΊ": 88, "ΩΌ": 45, "ĽH": 23, "ĽK": 43, "ĽL": 25, "ĽM": 87, "ĽN": 33, "ĽU": 42, "ĽX": 46, "ĽÞ": 34,
    "ĽĦ": 22, "ĽĽ": 25, "ĽŁ": 25, "ĽŊ": 33, "ĽƁ": 185, "ĽƊ": 185, "ĽƘ": 60, "UƁ": 118, "UƊ": 118, "УД": 143,
    # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
    "ХБ": 12, "ЧБ": 50, "ЧД": 9, "ЧМ": 23, "ҐД": 144, "ΑΔ": 78, "ΗΨ": 43, "ΙΨ": 48, "ΛΔ": 46, "ΜΨ": 61, "ΝΨ": 83,
    "ΠΨ": 40, "ΥΔ": 45, "ΧΔ": 44, "ΨΨ": 70, "ĽI": 25, "ĽZ": 7, "Ƙf": 75, "Ƙh": 39, "Ƙk": 36, "Ƙt": 86, "Ƙx": 59,
    "Ƙz": 62, "ΎΔ": 19, "ΎΛ": 51,
}
# the Vietnamese tone beside its circumflex, as the Italic's
# (data_italic.ITALIC_SLANT_COMPOSITES), 50 from this style's heavier one
ITALIC_BOLD_TONES = {
    "circumflex_acute": ("tone", -70, 318), "circumflex_grave": ("tone", -70, 228),
    "circumflex_hook": ("tone", -70, 351), "Circumflex_Acute": ("tone", 0, 502),
    "Circumflex_Grave": ("tone", 0, 442), "Circumflex_Hook": ("tone", 0, 456),
}
