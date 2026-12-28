"""The Bold's tables and numbers, and those both bolds read (make_bold.py).

Data only: make_bold imports every name from here and re-exports it, so
that make_bold.NAME goes on working; KX, AX, THIN and THICK are rebound
there at run time (the Bold Italic's values, the pilots), so read them
through make_bold. This module imports only other data modules,
italic_geometry and the standard library (tests/test_data_modules.py).
"""

from functools import partial

from data_regular import RECIPES as _REG_RECIPES
from data_regular import lari, topbar_beak
from hyphen_pairs import beside_hyphen
from recipe_bands import (
    BIG,
    ESH_CURL,
    Stroke,
    c_curl,
    didot_esh_curl_stroke,
    didot_fishhook_top,
    didot_foot_curl_stroke,
    didot_omega_cap,
    didot_palatal_poly,
    didot_retroflex_poly,
    didot_ring_curl_pieces,
    foot_curl,
    hook_swash_recipes,
    hooked_q,
    hwair_recipes,
    last_b_recipes,
    latin_ext_g_recipes,
    latin_gamma,
    mark_recipes,
    modifier_tone_geometric,
    modifier_tone_mark_recipes,
    old_letter_recipes,
    open_eight_recipes,
    palatal_tail,
    palatal_tail_stroke,
    q_tail,
    rams_horn,
    retroflex_tail,
    retroflex_tail_stroke,
    spacing_mod_geometric,
    spacing_mod_mark_recipes,
    swash_cap_recipes,
    welsh_recipes,
)

KX = 1.04  # widening, so the counters keep their light
AX, AY = 90, 8  # stems 164 -> 254 (lowercase), 208 -> 298 (capitals); hairlines +8

# strokes this thick and thinner gain no weight across, from there the more
# the thicker, all of it from THICK on (derive.embolden_by_weight)
THIN, THICK = 60, 160

# letters whose thin main stroke reads too light in the Bold (the designer,
# 2026-12-08, on proofs/2026-12/bold-parent-letter-stroke-2026-12-07.pdf:
# ς ϲ τ ϛ ϝ ϟ ϡ ℶ ζ ϱ): the range THIN..THICK of their own, so a stroke
# of 60-100 units gains weight across too (upright Bold only; 0..90 gives
# them 0.5-0.7 of the lowercase stem against 0.3-0.5 before)
BOLD_WEIGHT_RANGE = {
    **{n: (0, 60) for n in ("sigma1", "sigmalunatesymbolgreek", "tau", "uni03DB", "uni03DD", "uni2136", "zeta", "rhosymbolgreek")},
    "florin": (50, 100),
}

# Ʌ: V turned, but for its thin leg's inner edge by the foot, drawn straight
# as Λ's in both italics (turned_v.py, 2026-11-12: up to 60 units over 230
# of its height)
MOVED_EXACT_FOR = {"uni0281": 0.97, "uni0245": 0.85}

MARK_AX, MARK_AY = 30, 8  # accents a little heavier

LINING_FIGURES = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
SMALL_SUFFIXES = ("superior", "inferior", ".numr", ".dnom", ".sups", ".subs")

# derived letters their recipe does not make well from the Bold's glyphs
# (rederive): its cuts, placed for the Regular, leave a stub of the Bold's
# wider serif or step into the stem; left emboldened whole (reviewed)
# Gone through again on the final Bold bases (2026-12-06, the designer, on
# the trial sheet): Ʋ Ɲ made by the Regular's recipe now (their balls round,
# clean); ʄ ɻ Ƴ by their own (BOLD_RECIPES); ʋ Ʈ drawn. The rest kept whole:
# by the Regular's recipe ɡ's stem broke, ɥ's notched, ǂ's bars stood off
# centre, ъ's stem stepped, в's upper loop notched; ƴ ɺ as they are approved.
# в made by its recipe again since 2026-12-17 (a stroke loop, no graft).
BOLD_KEEP_WHOLE = {
    "uni044A.loclBGR": "Bulgarian ъ: a step where the raised arm's stem meets l's",
    "uni0265": "ɥ: a stub of the foot serif at the cut",
    # (ɡ: bottom teardrop stub cleaned by hand, drawn 2026-12-11)
    # (Ʝ: its own recipe since 2026-11-29, BOLD_RECIPES)
    "uni01C2": "ǂ: the bars at the Regular's length, 0.85 of its advance",
    "uni01B4": "ƴ: y's arms thinner than the Bold y's under the curl's cut",
    "uni027A": "ɺ: l's stem at the Regular's width, a step where it meets ɹ's",
}
# ... and those made again though they differ from the emboldened letter
# more than rederive allows: the difference is the point (reviewed)
BOLD_REBUILD = {
    "uni1D6B": "ᵫ: its own recipe on the Bold's u and e (BOLD_RECIPES, 2026-12-20); emboldened whole the overlap of e on u's stem thickened",
    "uni0432.loclBGR": "Bulgarian в: the loop and the junction hairline at the Bold's weights (2026-12-17); emboldened whole the junction thickened",
    "cent": "¢: the hairline on the drawn Bold c (2026-12-06); emboldened whole it kept the old c",
    "uni20BF": "₿: its own recipe (BOLD_RECIPES); emboldened whole, the left ticks ran through the counter",
    "uni20A1": "₡: its own recipe (BOLD_RECIPES), straight slashes on the Bold C (emboldened whole left stubs, kinks, and wobbles)",
    "uni20BE": "₾: its own recipe (BOLD_RECIPES); emboldened whole, the bars thickened where they left the arm",
    "uni0290": "ʐ: the foot at the Bold's weight; emboldened whole it was much too fat",
    # phase 11's modifier letters (the designer, 2026-12-17): emboldened whole
    # at their size, their small whites closed; made small from the Bold's letter
    "uni1DB7": "ᶷ: the Bold's ʊ made small; emboldened whole its top bar's two halves fused",
    "uni1DBD": "ᶽ: the Bold's ʑ made small; emboldened whole its loop filled",
    "uni1DBC": "ᶼ: the Bold's ʐ made small; emboldened whole its hook too fat (as ʐ)",
    "uni1DB9": "ᶹ: the Bold's ʋ made small; emboldened whole the white inside its hook closed at the top",
    "uni1DB2": "ᶲ: the Bold's ɸ made small at a tenth of the gain; emboldened whole its counters filled",
    # phase 11 cap & extIPA modifiers (2026-12-18): built from Bold's own final
    # letter at reduced gain instead of emboldening the tiny Regular outline
    # (which bloated ʛ's hook, bit ɢ/ʛ stems, ate ɬ's belt, indented ø, fused ʏ, fattened ɶ)
    **{(f"u{ord(c):04X}" if ord(c) > 0xFFFF else f"uni{ord(c):04X}"):
       f"{c}: phase 11 modifier made from Bold's own letter (BOLD_RECIPES)"
       for c in (
           "ᴬᴭᴮᴽᴰᴱᴲᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁᵂⱽꟲꟳꟴꟸ"
           "𐞁𐞂𐞃𐞄𐞅𐞋𐞌𐞎𐞏𐞑𐞒𐞓𐞔𐞕𐞖𐞗𐞘𐞛𐞞𐞠𐞢𐞣𐞥𐞦𐞨𐞩𐞪𐞯𐞲𐞳𐞴𐞵𐞶𐞷𐞸"
       )},
    # phase 11 Uralic & phonetic small capitals (2026-12-18): built from Bold's
    # own final bases (excl. ᴄ ᴐ ꜱ ᴕ, whose flag and ball terminals are kept
    # by the main stroker + bold_flags rather than uniform enlarge thickening)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 small capital made from Bold's own final base"
       for c in "ᴀᴁᴃᴆᴇᴊᴋᴌᴍᴎᴏᴘᴙᴚᴛᴜᴠᴡᴢᴣᴦᴧᴨᴩᴪᴫᶸᴻꜰꞯꟺꭥ"},
    # phase 11 Phonetic Extensions derived singles (2026-12-18): built from
    # Bold's own final bases
    **{f"uni{ord(c):04X}": f"{c}: phase 11 phonetic single made from Bold's own final base"
       for c in "ᴂᴈᴉᴑᴒᴓᴔᴖᴗᴝᴞᴟᵆᵎᵔᵕᵙᵷᵸᵼᵿⱻᴤᵹꝽᴥᵜ"},
    "uni1D79.sc": "ᵹ.sc: ᵹ enlarged to the small caps, made from Bold's own ᵹ",
    # phase 11 retroflex hooks (2026-12-18): built from Bold's own final bases
    # at Bold's weight (curved bases match ʂ; right-stem hooks keep drawn bases)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 retroflex hook made from Bold's own final base"
       for c in "ᶏᶐᶑᶒᶓᶔᶕᶖᶗᶘᶙᶚ"},
    # phase 11 palatal hooks (2026-12-18): built from Bold's own final bases
    **{f"uni{ord(c):04X}": f"{c}: phase 11 palatal hook made from Bold's own final base"
       for c in "ƫᶀᶁᶂᶃᶄᶅᶆᶇᶈᶉᶊᶋᶌᶍᶎᶪᶵꟆ"},
    "uni1D8E.sc": "ᶎ.sc: phase 11 palatal hook small cap made from Bold's own z.sc",
    # Ȥ ȥ ȿ ɀ Ɋ ɋ (2026-12-22): the tails on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: its tail on Bold's own final base" for c in ("Ȥ", "ȥ", "ȥ.sc", "ȿ", "ɀ", "Ɋ", "ɋ", "ɋ.sc")},
    # Ȿ Ɀ Ɱ ƞ Ƞ, small caps ȿ ɀ ɱ ƞ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold's own final base" for c in swash_cap_recipes("Bold")},
    # ẜ ẝ ẚ ⱺ ⱴ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c):04X}": f"{c}: made on Bold's own final base" for c in mark_recipes("Bold")},
    # ȸ ȹ ƕ Ƕ Ⱶ ⱶ Ɒ, small caps ƕ ⱶ ɒ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold's own final base" for c in (*hwair_recipes("Bold"), "Ɒ")},
    # Ȝ ȝ Ƿ ƿ ⱷ ⱸ ⱹ, small caps ȝ ƿ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold's own final base" for c in (*old_letter_recipes("Bold"), "ⱹ")},
    # Ƅ ƅ Ƣ ƣ ƪ ƺ ƾ, small caps ƅ ƣ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold's own final base" for c in last_b_recipes("Bold")},
    # Ỻ ỻ Ỽ ỽ Ỿ ỿ, small caps ỻ ỽ ỿ (2026-12-22): on the style's own final bases
    **{f"uni{ord(c[0]):04X}{c[1:]}": f"{c}: made on Bold's own final base" for c in welsh_recipes("Bold")},
    # the letters with curl (2026-12-22)
    **{f"uni{ord(c):04X}": f"{c}: the curl on Bold's own final base" for c in "ȡȴȵȶ"},
    **{f"{"uni" if ord(c) < 0x10000 else "u"}{ord(c):04X}": f"{c}: Bold's own ɕ or ʑ, its ring open (2026-12-22)" for c in "ʥʨᶝ𝼏"},
    # phase 11 Spacing Modifier Letters (2026-12-19): built from Bold's own
    # marks and uniform Bold geometric strokes (emboldening whole thins bars)
    **{f"uni{ord(c):04X}": f"{c}: phase 11 spacing modifier made at Bold's weight (BOLD_RECIPES)"
       for c in "ʾʿ˂˃˄˅ˍˎˏ˒˓˔˕˖˟˪˫ˬ˭˯˰˱˲˴˵˶˷˸˹˺˻˼˽˾˿"},
    # phase 11 Modifier Tone Letters (2026-12-19): built at Bold's uniform weight
    **{f"uni{ord(c):04X}": f"{c}: phase 11 modifier tone made at Bold's weight (BOLD_RECIPES)"
       for c in "꜀꜁꜂꜃꜄꜅꜆꜇꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖ꜗꜘꜙꜚꜝꜞꜟ"},
    "uni026E": "ɮ: its own recipe (BOLD_RECIPES); by the Regular's numbers the ʒ's spur stood inside the stem",
    "uni0260": "ɠ: the hook at the Bold's weight overhangs 5 % further than emboldened (derive.SPACING)",
    "uni0291": "ʑ: its own recipe (BOLD_RECIPES); emboldened, the loop's counter closed",
    "uni0255": "ɕ: its own recipe (BOLD_RECIPES); emboldened, the loop's counter closed",
    "uni025E": "ɞ: its own recipe (BOLD_RECIPES); emboldened, the junction swelled and the counters closed",
    "uni027E": "ɾ: its own recipe (BOLD_RECIPES), the Bold r's stem and foot slab under the Bold f's hook",
    # enlarged from the Bold's Ƥ Ɦ (their neck mended, stem straight:
    # 2026-11-24); emboldened from the Regular's, the f-neck fault came
    # back (ɦ.sc 360,1004 13 past) and the stem leaned from 638
    "uni01A5.sc": "ƥ.sc: enlarged from the Bold's Ƥ",
    "uni0266.sc": "ɦ.sc: enlarged from the Bold's Ɦ",
    # (T12, 2026-11-29) emboldened from the Regular's, the loop's counter
    # closed to a slit (ʝ.sc) and the hook's nearly (ɲ.sc)
    # (enlarged from the Bold's Ʝ Ɲ the strokes stay heavy as the shape
    # shrinks: the same slit; drawn on the Bold's small caps instead)
    "uni029D.sc": "ʝ.sc: its own recipe (BOLD_RECIPES), on the Bold's j.sc",
    "uni0272.sc": "ɲ.sc: its own recipe (BOLD_RECIPES), on the Bold's n.sc",
    "uni019D": "Ɲ: T12 (2026-12-12) widened curl r=(215, 355) rebuilt directly on Bold N",
    # ʔ is the ?'s head on ı's stem and serif (derive.glottal_stem,
    # 2026-11-24): a combined shape, made of the Bold's ? and ı, not
    # emboldened whole
    "uni0294": "ʔ: the Bold's ? on the Bold's ı",
    "uni1D7D": "ᵽ: its own recipe (BOLD_RECIPES), the bar across the Bold p's bowl; joined from the Regular's, it stood 58 past the bowl, a step",
    # and what is made of it, from the Bold's ʔ (emboldened from the
    # Regular's they kept 51-55 % of it: checks.base)
    "uni0295": "ʕ: the Bold's ʔ mirrored",
    "uni02A1": "ʡ: the Bold's ʔ barred",
    "uni02A2": "ʢ: the Bold's ʕ barred",
    "uni0242": "ɂ: the Bold's ʔ made small, on the Bold's ı",
    "uni0242.sc": "ɂ.sc: the Bold's ʔ made small, on the Bold's ɪ",
    # the middle tildes on the Bold's own base, as the Bold Italic's
    # (ITALIC_BOLD_REBUILD): emboldened whole and joined to the base, the
    # foot serif's left end was cut at a slant, the stem's left edge swelled
    # about 8 units at the tilde, and ᵲ ᵳ kept the inward bump at the
    # shoulder that fair_bold_stem takes out of r (2026-11-04)
    **{name: f"{ch}: the tilde on the Bold's {base}" for name, ch, base in (
        ("uni1D6C", "ᵬ", "b"), ("uni1D6D", "ᵭ", "d"), ("uni1D6E", "ᵮ", "f"), ("uni1D6F", "ᵯ", "m"),
        ("uni1D70", "ᵰ", "n"), ("uni1D71", "ᵱ", "p"), ("uni1D72", "ᵲ", "r"), ("uni1D73", "ᵳ", "ɾ"),
        # and the rest (2026-11-09): emboldened whole, the tapered tilde
        # moved ᵶ's node at the foot's right edge up to 24 (a 2-degree kink)
        ("uni1D74", "ᵴ", "s"), ("uni1D75", "ᵵ", "t"), ("uni1D76", "ᵶ", "z"),
        ("uni026B", "ɫ", "l"), ("uni2C62", "Ɫ", "L"), ("uni026B.sc", "ɫ.sc", "l.sc"))},
    # rebuilt on hand-drawn Bold pilot bases (2026-12-04, proofs/2026-12/bold-pilot-2026-12-04.pdf):
    # follow_bases would union old emboldened base with the drawn base (ǥ, ⱥ), and ʂ strays from emboldened s
    "uni01E5": "ǥ: its own recipe (BOLD_RECIPES) on drawn Bold g with full Bold bar overhang",
    "uni0282": "ʂ: rebuilt on drawn Bold s; emboldened whole strays from drawn s",
    "uni2C65": "ⱥ: rebuilt on drawn Bold a; follow_bases unioned old emboldened a",
    # rebuilt on Bold ball & vaulted-arch family bases (2026-12-04,
    # proofs/2026-12/bold-family-rules-2026-12-04.pdf): follow_bases would
    # union old emboldened outlines with the rounded balls / lifted stem
    "uni023C": "ȼ: slash on Bold c with rounded ball",
    "uni0198": "Ƙ: its own recipe (BOLD_RECIPES); emboldened whole, the ring stood a step out of the arm's top side",
    "uni023B": "Ȼ: its own recipe (BOLD_RECIPES): one straight slash over the Bold C (the designer, 2026-12-08)",
    "uni023C.sc": "ȼ.sc: its own recipe (BOLD_RECIPES): one straight slash over the Bold c.sc (the designer, 2026-12-08)",
    "uni2C66.sc": "ⱦ.sc: its own recipe (BOLD_RECIPES); emboldened whole, the slash kinked at the foot serif's tip",
    # Ц's tail under the Bold's own foot serif (derive.tail_path, 2026-12-17):
    # emboldened whole, serif and tail thickened apart (Қ's spur end 34 under
    # the leg, ҳ's serif 34 past the tail, Җ an extreme at the foot; Ң Ҷ қ җ
    # 2026-12-17: their tails too wide, leaning, Ң Ҷ's corner cut, the designer)
    **{name: f"{ch}: Ц's tail on the Bold's {base}" for name, ch, base in (
        ("uni049A", "Қ", "К"), ("uni04B3", "ҳ", "х"), ("uni0496", "Җ", "Ж"),
        ("uni04A2", "Ң", "Н"), ("uni04B6", "Ҷ", "Ч"), ("uni049B", "қ", "к"), ("uni0497", "җ", "ж"),
        ("uni0497.sc", "җ.sc", "ж.sc"),
        # (2026-12-17) emboldened whole, a 13-unit ledge at the tail's top and the tail leaning 13
        ("uni04B2", "Ҳ", "Х"), ("uni04B3.sc", "ҳ.sc", "х.sc"), ("uni049B.sc", "қ.sc", "к.sc"))},
    # the barred and stroked letters (2026-12-21): bar or slash on the Bold's own base;
    # emboldened whole the slash kinked along its edges and the stems thickened (ɏ 236 against y's 215)
    **{name: f"{ch}: {op} on the Bold's {base}" for name, ch, op, base in (
        ("uni2C60", "Ⱡ", "bars", "L"), ("uni2C61", "ⱡ", "bars", "l"), ("uni2C61.sc", "ⱡ.sc", "bars", "l.sc"),
        ("uni024E", "Ɏ", "bar", "Y"), ("uni024F", "ɏ", "bar", "y"), ("uni024F.sc", "ɏ.sc", "its own bar (BOLD_RECIPES)", "y.sc"),
        ("uni0246", "Ɇ", "its own slash (BOLD_RECIPES)", "E"), ("uni0247", "ɇ", "slash", "e"),
        ("uni0247.sc", "ɇ.sc", "its own slash (BOLD_RECIPES)", "e.sc"))},
    # Ƶ ƶ ƻ (2026-12-21): the bar on the Bold's own base, as the barred letters
    **{name: f"{ch}: its own bar (BOLD_RECIPES) on the Bold's {base}" for name, ch, base in (
        ("uni01B5", "Ƶ", "Z"), ("uni01B6", "ƶ", "z"), ("uni01B6.sc", "ƶ.sc", "z.sc"), ("uni01BB", "ƻ", "two"))},
    "uni0248": "Ɉ: bar on Bold J with rounded ball",
    "uni0249": "ɉ: bar on Bold j with rounded ball",
    "uni024D": "ɍ: bar on Bold r with rounded ball and vaulted G2 arch",
    "uni025F": "ɟ: bar on Bold dotlessj with rounded ball",
    "uni0289": "ʉ: bar on Bold u with vaulted G2 arch (keeps upper/lower inner stem aligned)",
    "uni029D": "ʝ: its own recipe (BOLD_RECIPES) on Bold j with rounded ball (Regular line clips ball and stops short)",
    # out of BOLD_KEEP_WHOLE (2026-12-06): their own recipes at the Bold's weight
    "uni0284": "ʄ: its own recipe (BOLD_RECIPES), the hook on the Bold's ɟ",
    "uni01B3": "Ƴ: its own recipe (BOLD_RECIPES), the curl leaving the Bold Y's arm in line",
    "uni0193": "Ɠ: its own recipe (BOLD_RECIPES), rising flush off Bold G's upper-right spur",
    "uni0188": "ƈ: its own recipe (BOLD_RECIPES), rising off Bold c's top arch to match Ɠ",
    "uni026C": "ɬ: its own recipe (BOLD_RECIPES), larger belt loop proportioned for Bold l's stem",
    "uniA7AD": "Ɬ: its own recipe (BOLD_RECIPES), larger belt loop proportioned for Bold L's stem",
    # Phase 11 Latin Extended-G (2026-12-19): no-cut attach recipes rebuilt on Bold bases
    "u1DF04": "𝼄: Bold ʟ with Bold belt loop (BOLD_RECIPES)",
    "u1DF06": "𝼆: Bold ʎ with continued right-leg belt loop (BOLD_RECIPES)",
    "u1DF0A": "𝼊: Bold exclam keeping native dot + Bold retroflex hook (BOLD_RECIPES)",
    "u1DF0B": "𝼋: Bold ʃ with Bold double bar (BOLD_RECIPES)",
    "u1DF0C": "𝼌: Bold ʆ with Bold double bar (BOLD_RECIPES)",
    "u1DF11": "𝼑: Bold l with Bold r fishhook shoulder (BOLD_RECIPES)",
    "u1DF12": "𝼒: Bold ʤ with Bold palatal hook (BOLD_RECIPES)",
    "u1DF13": "𝼓: Bold ɬ with Bold palatal hook on its right foot serif (BOLD_RECIPES)",
    "u1DF14": "𝼔: Bold ŋ with Bold palatal hook (BOLD_RECIPES)",
    "u1DF15": "𝼕: Bold ɹ with Bold palatal hook on its right foot serif (BOLD_RECIPES)",
    "u1DF16": "𝼖: Bold ɾ with Bold palatal hook attached to right foot serif (BOLD_RECIPES)",
    "u1DF17": "𝼗: Bold ʧ with Bold palatal hook (BOLD_RECIPES)",
    "u1DF18": "𝼘: Bold ʒ with Bold palatal hook (BOLD_RECIPES)",
    "u1DF1D": "𝼝: Bold c running on over a low arch into the Bold retroflex hook (BOLD_RECIPES)",
    "u1DF1A": "𝼚: Bold ɨ with Bold retroflex hook on its right foot serif (BOLD_RECIPES)",
    "u1DF1B": "𝼛: Bold o with Bold retroflex hook (BOLD_RECIPES)",
    "u1DF1E": "𝼞: Bold s with Bold crossing curl (BOLD_RECIPES)",
}


def belt_bold_l(l, r, t):
    """ɬ (T12, 2026-12-12): larger belt loop and crossing bar scaled for Bold /
    Bold Italic l's heavier stem (252-261 u), ending cleanly inside the stem."""
    return ([],
            [("curl", {"at": ("pt", round(l + 55, 1), 616, 68), "dir": 180, "turn": "cw",
                       "r": (210, 155), "sweep": 195, "ball": 34, "t": (106, 68), "lead": 0},
              (0, 0), (1, 1, 0, 0)),
             ("rect", (round(l + 45, 1), 582, round(r + 295, 1), 650), (0, 0), (1, 1, 0, 0))],
            770)


def belt_bold_L(l, r, t):
    """Ɬ (T12, 2026-12-12): larger capital belt loop and crossing bar scaled for
    Bold / Bold Italic L's heavier stem (287-306 u), ending cleanly inside the stem."""
    return ([],
            [("curl", {"at": ("pt", round(l + 65, 1), 580, 76), "dir": 180, "turn": "cw",
                       "r": (255, 185), "sweep": 195, "ball": 38, "t": (124, 76), "lead": 0},
              (0, 0), (1, 1, 0, 0)),
             ("rect", (round(l + 55, 1), 542, round(r + 320, 1), 618), (0, 0), (1, 1, 0, 0))])


def spur_bold_g(l, r, t):
    """Ɠ (T12, 2026-12-12): rise flush off Bold G's upper-right spur (read at
    y=1460) and curl CW outward right, matching Regular Ɠ."""
    c = round((l + r) / 2, 1)
    return ([(round(l) - 10, 1460, 10000, 10000)],
            [("line", ((c, 1440), (c, 1545), t), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", c, 1545, t), "dir": 90, "turn": "cw",
                       "r": (205, 165), "sweep": 185, "ball": None, "t": (t, t), "lead": 0},
              (0, 0), (1, 1, 0, 0))])


def spur_bold_c(l, r, t):
    """ƈ (T12, 2026-12-12): rise vertically off Bold c's top arch (read upward
    at x=680) and curl CW outward right, matching Bold Ɠ."""
    y0 = round((l + r) / 2, 1)
    w = 50
    return ([(680 + w / 2, 500, 10000, 10000)],
            [("line", ((680, y0), (680, 1005), w), (0, 0), (1, 1, 0, 0)),
             ("curl", {"at": ("pt", 680, 1005, w), "dir": 90, "turn": "cw",
                       "r": (175, 140), "sweep": 190, "ball": None, "t": (w, w), "lead": 0},
              (0, 0), (1, 1, 0, 0))])

# recipes drawn at the Bold's weight (in the Bold Italic, in its upright
# frame), where the source's recipe scaled up does not fit (a hook's or a
# loop's counter closes, its turn too tight for a stroke twice as heavy):
# used as given, nothing scaled
GAIN = 0.4
BOLD_RECIPES = {
    # ɣ on the Bold's v, ɤ with the Bold's horns, their loops at the Bold's weight (2026-12-26)
    "ɣ": latin_gamma(((17, 530, 829, 883), (684, 1028, 829, 884)),
                     (((131, 829), (485, -17)), ((409, 829), (629, 289))), (((833, 829), (629, 289)), ((889, 829), (568, -18))),
                     1065, (786, -290), (575, -512), (368, -320), (168, 60, 58), dx=12),
    "ɤ": rams_horn([((390, 547), (374, 607), (312, 697)), ((277, 748), (273, 764), (237, 764)), ((222, 764), (210, 744), (190, 727)),
                    ((110, 737), (60, 762), (60, 802)), ((60, 862), (151, 919), (241, 919)), ((414, 919), (452, 779), (489, 642)),
                    ((528, 775), (573, 919), (683, 919)), ((750, 919), (821, 881), (821, 840)), ((821, 804), (762, 776), (726, 755)),
                    ((686, 732), (588, 617), (568, 415))],
                   (568, 415), (405, 415), (490, 320), (0.2, -0.2), 918, (690, 162), (495, -16), (312, 162), (150, 54, 54), dx=19),
    # Ƽ (the designer, 2026-12-21: "a big step in the upper vertical stem"): the Regular's
    # construction on the Bold's 5, its flag cleared along the Bold's stroke (right edge
    # 245,820 - 308,1191, 3 clear of it; the Regular's line cut into it), Б's bar (60) from
    # the stroke's left edge to 57 inside the bowl's right, a beak nearer the Bold Б's (212 deep)
    "Ƽ": ("attach", "five", ("c", [(-BIG, 1434, BIG, BIG)],
                             [("clear", [(279, 1000), (364, 1500), (BIG, 1500), (BIG, 1000)], (0, 0), (1, 1, 0, 0)),
                              ("rect", (89, 1374, 1012, 1434), (0, 0), (1, 1, 0, 0)),  # 160 out left of the stroke, as the Regular's 140
                              topbar_beak(1012, 1434, 60, -1, 1.4)])),
    # ᵹ (the designer, 2026-12-21, proofs/2026-12/p11-insular-g-bold-2026-12-21.pdf, b: "a bit
    # lighter"): the Regular's construction on the Bold's ʒ, the loop's side 0.78 of o's stem, its arch 1.05 x hairline
    # (2026-12-21) its loop's top left rounder: the shoulder's handles shorter (Regular 0.58, 0.62)
    # the counter's arch started further right and leaving its side along it (the designer,
    # 2026-12-21, proofs/2026-12/p11-insular-g-bold-counter-2026-12-21.pdf t1, the join smoothed):
    # its top left was a square turn (handles 9 and 160 in ᵹ.sc), a bump at the join
    "ᵹ": ("insular", "ʒ", {"thick": 0.78, "hair": 1.05, "side": 0.5, "iside": 0.55,
                           "ishift": 70, "apex": 120, "ireach": 150, "tangent": 60}),
    # в (Bulgarian): the Regular's construction (data_regular, 2026-12-17) on the Bold's b at its
    # weights: the loop rising from the stem's middle (337.28, 260.56 wide) at 1163.23 on an ellipse
    # (297, 299.26; as wide in the bowl as the Regular's), 63.03 across (b's bowl top at the
    # junction), top 1494; the junction hairline 832.46-895.49 from the stem to the top of b's inner
    # bowl curve (679, 832.46), tangent to it and to the loop's floor; b's arch cut away right of its
    # stem's straight inner edge (467.56) from 440, where b's own bowl leaves it
    "в.loclBGR": ("attach", "b", ("x", [(-BIG, 1163.23, BIG, BIG), (467.56, 440, 679, 1163.23)],
                                  [("curl", {"at": ("pt", 337.28, 1163.23, 260.56), "dir": 90, "turn": "cw",
                                             "r": (297, 299.26), "sweep": 270, "ball": "end",
                                             "t": (260.56, 63.03)}, (0, 0), (1, 1, 0, 0)),
                                   ("line", ((300, 863.975), (679, 863.975), 63.03), (0, 0), (1, 1, 0, 0))])),
    # Ȼ ȼ.sc: the Regular's slash (data_regular) over the Bold's own C and c.sc, one straight stroke at the
    # Bold's weight (the follow-the-base and emboldened-whole builds left its edges in pieces of different
    # angles, 2026-12-08, the designer)
    "Ȼ": ("slash", "C", ("c", "box", 0.25, -120, 0.8, 1580, 82)),
    "ȼ.sc": ("slash", "c.sc", ("s", "box", 0.25, -90, 0.8, 1130, 79)),
    # Ɇ ɇ.sc: the Regular's slash at Ȼ ȼ.sc's Bold weight (2026-12-21)
    "Ɇ": ("slash", "E", ("c", "box", -0.03, -120, 0.75, 1580, 82)),
    "ɇ.sc": ("slash", "e.sc", ("s", "box", 0.08, -90, 0.75, 1130, 79)),
    # ɏ.sc: the bar higher, clear above the Bold y.sc's lower fork (620 -> 700; the designer, 2026-12-21)
    "ɏ.sc": ("bar", "y.sc", ("s", 700, "all", None, 60 + AY)),
    # Ƶ ƶ ƻ: the bars a quarter heavier than the Bold's other bars (72/64/68 looked thin;
    # the designer, 2026-12-21)
    "Ƶ": ("bar", "Z", ("c", None, None, None, 90)),
    "ƶ": ("bar", "z", ("x", None, None, None, 80)),
    "ƶ.sc": ("bar", "z.sc", ("s", None, None, None, 84)),
    "ƻ": ("bar", "two", ("c", 624, None, None, 90)),
    # ⱦ.sc: the Regular's slash (top 1110, beyond the T) 22 units further left, so the foot
    # serif's tip lies inside the slash's edge and does not kink it (the designer, 2026-12-08)
    "ⱦ.sc": ("slash", "t.sc", ("s", "box", 0.23, -60, 0.75, 1110, 79)),
    # ǥ: bar on drawn Bold g (2026-12-04) with Bold overhang (75, 85) clearing its step and short-bar review note
    "ǥ": ("bar", "g", ("x", -340, "all", (75, 85))),
    # ʝ: Bold hairline diagonal (59 u) on Bold j with rounded ball (2026-12-04), matching Bold overhang
    # (2026-12-09, the designer: as the capital) Ʝ's loop on the Bold j's stem
    # (226-486 in rederive's frame, 19 right of the saved font), 600 lower than the capital's: the stem at its
    # full width into the loop, the stroke across it
    "ʝ": ("attach", "j", ("c", [(-10000, -10000, 10000, -180)],
                          [("rect", (226, -429, 486, -160), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 356, -429, 260), "dir": 270, "turn": "cw", "r": (208, 169),
                                     "sweep": 312, "ball": "end", "t": (260, 60), "lead": 0}, (0, 0), (1, 1, 0, 0)),
                           ("poly", [(231, -380), (343, -226), (681, -532), (625, -610)], (0, 0), (1, 1, 0, 0))])),
    # ʂ: on drawn Bold s (2026-12-04), cut box top lowered 360 -> 330 below s's spine to avoid a corner stub
    "ʂ": ("attach", "s", ("x", [(-10000, -10000, 420, 330)], [
        ("curl", {"at": ("pt", 420, 8, 56), "dir": 180, "turn": "ccw", "r": (200, 100), "sweep": 90, "ball": 40, "t": (214, 56)}, (0, 0), (1, 1, 0, 0)),
        ("line", ((220, -92), (220, -300), 214), (0, 0), (1, 1, 0, 0)),
        ("curl", {"at": ("pt", 220, -300, 214), "dir": 270, "turn": "ccw", "r": (140, 120), "sweep": 150, "ball": None, "t": (214, 61)}, (0, 0), (1, 1, 0, 0)),
    ])),
    # ₾: the Regular's (data_regular.lari) on the Bold's C and L, the bars
    # 76 (as emboldened below the arm; whole, they thickened to 95 above it),
    # the join at the Bold C's lowest point (869 as saved, 889 in the
    # recipes' frame); the advance for C's side bearings (107 and 122: its
    # foot, joined there, reaches 31 past C's beak)
    "₾": ("attach", "space", lari(76, 1578, 889)),
    # ᵴ: on the Bold's s (2026-11-09) the tapered tilde's left tip hung
    # 5-8 units over the foot serif's top, a notch; 30 higher it stands clear
    # (from 487 its right end crowds the top serif)
    "ᵴ": ("midtilde", "s", ("x", 472)),
    # Ƭ: the Regular's curl, but leaving the bar at the bar's own weight (60)
    # with the bracket under it cut away (420-560): from the Regular's
    # recipe the ring took the stroke where the bracket swells (124 at 420),
    # so it thickened toward the ball (2026-11-06); the upright
    # part of the ring thick (110), as the Bold Italic's
    "Ƭ": ("curl", "T", ("c", [(-10000, 600, 420, 10000), (420, 1250, 560, 1374)],
                        {"at": ("pt", 420, 1404, 60), "dir": 180, "turn": "ccw", "r": (150, 150),
                         "sweep": 150, "ball": None, "t": (110, 60), "lead": 10})),
    # ʑ, ɕ: the Regular's, the loop 0.55 of o's stem (as there), wider and
    # rounder so its counter stays open; the base cut at the tail, the loop
    # alone the bottom (overshooting as o does), so no edge of the bar steps
    # into the counter; ʑ as much wider than z as its loop needs
    # (2026-12-22: the ring clear of the diagonal, the designer)
    "ʑ": ("attach", "z", ("x", [(544, -10000, 10000, 300), (730, -10000, 10000, 500)],
                          didot_ring_curl_pieces(544, 0, 55, 560, 140, 1015, 365, 185, -330, 60, 125), 1155)),
    "ɕ": ("attach", "c", c_curl("Bold")),
    # ɞ: the Regular's (2026-12-08), the Bold o's left half moved, not
    # stretched, its apexes (x 581) at 405 so that ɞ is 1.02 of o as the
    # Regular's, flat strips of the hairlines' height (56) to the Bold ɜ's
    # apexes (top 421, bottom 416: at its outer extreme 424 and a little before the inner 432, which leaves no kink; the bottom between its extremes,
    # 424 and 432, 424 and 408), no kink at the joins
    "ɞ": ("attach", "ɜ", ("x", [(-10000, 520, 421, 10000), (-10000, -10000, 416, 400)],
                          [("o", (-10000, -10000, 581, 10000), (581, 0), (1, 1, 405, 0)),
                           ("rect", (404, 844, 422, 900), (0, 0), (1, 1, 0, 0)),
                           ("rect", (404, -16, 417, 40), (0, 0), (1, 1, 0, 0))])),
    # ɾ: the Regular's, the Bold r's stem under the Bold f's hook, placed
    # by their own stems and tops (by the Regular's numbers f's stem stood
    # off r's; emboldened whole, its stem's right edge wobbled under r's
    # shoulder: 2026-11-04)
    "ɾ": ("attach", "r", "fishhook_band"),
    # ɮ: the Regular's, placed on the Bold's l and ʒ by their own stems
    # (by the Regular's numbers the ʒ's spur stood inside the heavier stem,
    # its leaning edge the stem's right edge, 2026-11-09)
    "ɮ": ("attach", "l", "lezh_band"),
    # ʝ.sc (2026-11-29, T12): Ʝ's one stroke on the Bold j.sc (in
    # rederive's frame, 19 right of the saved font: stem 347-619), the stem
    # running into the loop at its full width (a thinner loop set under it
    # looked narrower than the stem: the designer), the loop wide enough
    # for its counter, the stroke leaving it at 48 degrees on the ring (33
    # from level: steeper, it stayed inside the heavy stem; at 40 the tail
    # came out stubby, a dip beside the loop), tapering from 170 to 84
    "ʝ.sc": ("attach", "j.sc", ("s", [(-10000, -10000, 10000, 300)],
                                [("rect", (347, 140, 619, 320), (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 483, 140, 272), "dir": 270, "turn": "cw", "r": (186, 135),
                                           "sweep": 312, "ball": "end", "t": (272, 50), "lead": 0}, (0, 0), (1, 1, 0, 0)),
                                 ("poly", [(375, 169), (467, 311), (773, 60), (727, -10)], (0, 0), (1, 1, 0, 0))])),
    # ɲ.sc (2026-11-29, T12): Ɲ's hairline curl under the Bold n.sc's thin
    # left stem (253-309 in the frame), the foot serif (64-498) cut away
    "ɲ.sc": ("curl", "n.sc", ("s", [(40, -10000, 520, 55)],
                                {"at": ("y", 70, "first"), "dir": 270, "turn": "cw", "r": (135, 250),
                                 "sweep": 160, "ball": 60, "t": (56, 56)})),
    # ᵽ (2026-11-29, T12): the Regular's bar across the bowl, at the Bold's
    # bar weight (64); from the Regular's recipe its right end stood 58 past
    # the bowl, a step
    "ᵽ": ("bar", "p", ("x", None, "all", (120, 110), 64)),
    # ɟ (2026-12-06): the Regular's bar (70-570, in the Regular's frame
    # centred on ȷ's stem) stood 156 left and 84 right of the Bold ȷ's stem
    # (224-486 here); centred on it, as long as emboldened (520), 64 thick
    "ɟ": ("lines", "uni0237", ("x", 64, [(95, 410, 615, 474)])),
    # ₿ (2026-12-07, the designer: "funky strokes, should be straight"): the
    # four ticks as straight bars 64 wide on the Bold B, at the Regular's
    # offsets from its stem (504 -> 594 here: 34 and 274 past the edge), ending
    # where the Regular's do against the B's hairline bars; emboldened whole
    # the left ticks ran through the counter
    "₿": ("lines", "B", ("c", 64, [(628, 1300, 692, 1634), (868, 1300, 932, 1634),
                                   (628, -200, 692, 128), (868, -200, 932, 128)])),
    # ₡ (2026-12-11): two straight 90-unit slashes on the Bold C (matching Bold ₵/₲),
    # replacing the emboldened-whole glyph's stubs, kinks, and wobbles
    "₡": ("lines", "C", ("c", 90, [((560, -150), (900, 1610)), ((870, -150), (1210, 1610))])),
    # ʄ (2026-12-06): the Regular's hook on the Bold's ɟ, cut a little
    # lower: at 830 a one-unit sliver of ɟ's top serif stayed beside the stem
    "ʄ": ("hook", "ɟ", ("x", "up-right", "first", 828, 300, 0)),
    # Ƴ (T12, 2026-12-12): raised arm cut (y=1340) + circular outward right curl along exact Bold Y slope (62.6 deg)
    "Ƴ": ("curl", "Y", ("c", [(960, 1340, 1520, 10000)],
                        {"at": ("y", 1340, "last"), "dir": 62.6, "turn": "cw", "r": 210,
                         "sweep": 165, "ball": None, "lead": 0})),
    "Ɠ": ("attach", "G", Stroke("G", 1460, spur_bold_g)),
    "ƈ": ("attach", "c", Stroke("c", 680, spur_bold_c, across=True, frame="x")),
    "ɬ": ("attach", "l", Stroke("l", 740, belt_bold_l, pick=0, frame="x")),
    "Ɬ": ("attach", "L", Stroke("L", 740, belt_bold_L, pick=0, frame="c")),
    # Ƙ (2026-12-08): the Regular's curl on the Bold K's arm, leaving it at 46 degrees (the arm's edges run at
    # 49.7) and a lead of 15, found on the turns at the join (4 degrees at most); emboldened whole, the ring
    # stood a step out of the arm's top side (the designer) and Ƴ's, with a lead of 30, a knee on its lower
    # side: lead 6 at 60 degrees now (turns 3 degrees at most)
    "Ƙ": ("curl", "K", ("c", [(900, 1250, 10000, 10000), (800, 1360, 10000, 10000)],
                        {"at": ("y", 1250, "last"), "dir": 46, "turn": "cw", "r": 170,
                         "sweep": 150, "ball": None, "lead": 15})),
    # Ʝ (2026-11-29, T12): the Regular's one stroke on the Bold J (in
    # rederive's frame, 19 right of the saved font: stem 455-761):
    # emboldened whole, the loop's counter closed to a slit. The stem running
    # into the loop at its full width (306), the loop wide enough for its
    # counter, the stroke leaving it at 48 degrees (clear of the heavier
    # stem), tapering from 190 to 96 to the baseline
    "Ʝ": ("attach", "J", ("c", [(-10000, -10000, 10000, 420)],
                          [("rect", (455, 171, 761, 440), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 608, 171, 306), "dir": 270, "turn": "cw", "r": (208, 169),
                                     "sweep": 312, "ball": "end", "t": (306, 60), "lead": 0}, (0, 0), (1, 1, 0, 0)),
                           ("poly", [(483, 220), (595, 374), (933, 68), (877, -10)], (0, 0), (1, 1, 0, 0))])),
    # phase 11's modifier letters (2026-12-17): the Bold's letter made small at
    # part of the superiors' stroke gain (derive.superior's gain): at the full
    # gain (34 across at 0.56) their small whites closed
    "ᶷ": ("superior", "ʊ", ("zerosuperior", GAIN)),
    "ᶝ": ("superior", "ɕ", ("zerosuperior", GAIN)),
    "ᶽ": ("superior", "ʑ", ("zerosuperior", GAIN)),
    "ᶼ": ("superior", "ʐ", ("zerosuperior", GAIN)),
    "ᶹ": ("superior", "ʋ", ("zerosuperior", GAIN)),
    # ᶲ: its counters, beside the thick stem, open only up to a tenth of the gain
    "ᶲ": ("superior", "ɸ", ("zerosuperior", 0.1)),
    # phase 11 cap & extIPA modifiers (2026-12-18): Bold's own letter at GAIN
    **{ch: ("superior", src, ("zerosuperior", GAIN))
       for ch, op, src, _ in _REG_RECIPES
       if op == "superior" and ch in (
           "ᴬᴭᴮᴽᴰᴱᴲᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁᵂⱽꟲꟳꟴꟸ"
           "𐞁𐞂𐞃𐞄𐞅𐞋𐞌𐞎𐞏𐞑𐞒𐞓𐞕𐞖𐞗𐞘𐞛𐞞𐞠𐞢𐞣𐞥𐞦𐞨𐞩𐞪𐞯𐞲𐞳𐞴𐞵𐞶𐞸"
       )},
    "ᶸ": ("superior", "ᴜ", ("zerosuperior", GAIN)),
    "ᴻ": ("superior", "uni0418", ("zerosuperior", GAIN)),
    "ᵆ": ("superior", "ᴂ", ("zerosuperior", GAIN)),
    "ᵎ": ("superior", "ᴉ", ("zerosuperior", GAIN)),
    "ᵔ": ("superior", "ᴖ", ("zerosuperior", GAIN)),
    "ᵜ": ("superior", "ᴥ", ("zerosuperior", GAIN)),
    "ᵕ": ("superior", "ᴗ", ("zerosuperior", GAIN)),
    "ᵙ": ("superior", "ᴝ", ("zerosuperior", GAIN)),
    "ᵸ": ("superior", "uni043D", ("zerosuperior", GAIN)),
    "ᵼ": ("bar", "ɩ", ("x", None, "all", (90, 120), 64)),
    "ᵿ": ("bar", "ʊ", ("x", None, "all", (85, 85), 64)),
    # Phase 11 retroflex hooks (2026-12-18): ᶏ ᶐ ᶑ prolong the stem above Bold's
    # foot serif (cut=64); ᶖ ᶙ attach to the right end of their bottom serif; ᶕ
    # exits ə's crossing stroke; ᶗ drops from ɔ's left; all tails use the smooth
    # Didot teardrop polygon (bold=True, rx_in/ry_in > w_stem/2).
    "ᶏ": ("attach", "a", retroflex_tail(925, 18.5, 69, "right", w_stem=148, rx_in=88, ry_in=84, y_bot=-420, hook_depth=270, sx=0.72, bold=True, cuts=[(930, -BIG, BIG, 120)])),
    "ᶐ": ("attach", "uni0251", retroflex_tail(1020, 28, 54, "right", w_stem=148, rx_in=88, ry_in=84, y_bot=-420, hook_depth=270, sx=0.72, bold=True, cuts=[(1025, -BIG, BIG, 100)])),
    "ᶑ": ("hook", "ɗ", ("x", "down-right", "last", 64, 0, 200)),
    "ᶒ": ("attach", "e", Stroke("e", 570, retroflex_tail_stroke("right", 570, 280, w_stem=148, rx_in=100, ry_in=88, y_bot=-420, hook_depth=270, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶓ": ("attach", "uni025B", Stroke("uni025B", 555, retroflex_tail_stroke("right", 555, 300, w_stem=148, rx_in=100, ry_in=88, y_bot=-420, hook_depth=270, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶔ": ("attach", "uni025C", Stroke("uni025C", 400, retroflex_tail_stroke("left", 400, 300, w_stem=148, rx_in=105, ry_in=88, y_bot=-420, hook_depth=270, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶕ": ("attach", "uni0259", retroflex_tail(930, 380.5, 55, "right", w_stem=148, rx_in=148, ry_in=100, y_bot=-420, hook_depth=280, sx=0.72, bold=True)),
    "ᶖ": ("attach", "i", retroflex_tail(520, 28, 54, "right", w_stem=148, rx_in=88, ry_in=84, y_bot=-420, hook_depth=270, sx=0.72, bold=True, cuts=[(525, -BIG, BIG, 100)])),
    "ᶗ": ("attach", "uni0254", ("x", [], [("poly", didot_retroflex_poly(122, 270, 210, 0, 420, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶘ": ("attach", "uni0283", Stroke("uni0283", 160, retroflex_tail_stroke("left", 160, -200, w_stem=148, rx_in=125, ry_in=94, y_bot=-930, hook_depth=215, sx=0.70, bold=True), across=True, pick=0, frame="x")),
    "ᶙ": ("attach", "u", retroflex_tail(1090, 28, 54, "right", w_stem=148, rx_in=88, ry_in=84, y_bot=-420, hook_depth=270, sx=0.72, bold=True, cuts=[(1095, -BIG, BIG, 100)])),
    "ᶚ": ("attach", "uni0292", Stroke("uni0292", 640, retroflex_tail_stroke("left", 640, 200, w_stem=148, rx_in=115, ry_in=92, y_bot=-845, hook_depth=265, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    # Phase 11 palatal hooks (2026-12-18): left-curling Didot teardrop (bold=True,
    # w_stem=148, sx=0.72, y_bot=-420) harmonized with retroflex hooks.
    "ᶀ": ("attach", "b", ("x", [], [("poly", didot_palatal_poly(932, 1080, 210, 0, 420, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶁ": ("attach", "d", palatal_tail(1030, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(1035, -BIG, BIG, 100)])),
    "ᶂ": ("attach", "f", palatal_tail(470, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(475, -BIG, BIG, 100)])),
    "ᶃ": ("attach", "g", palatal_tail(1365, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, x_from=900)),
    "ᶄ": ("attach", "k", palatal_tail(1070, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(1075, -BIG, BIG, 100)])),
    "ᶅ": ("attach", "l", palatal_tail(465, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(470, -BIG, BIG, 100)])),
    "ᶆ": ("attach", "m", palatal_tail(1625, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(1630, -BIG, BIG, 100)])),
    "ᶇ": ("attach", "n", palatal_tail(1075, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(1080, -BIG, BIG, 100)])),
    "ᶈ": ("attach", "p", ("x", [], [("poly", didot_palatal_poly(922, 1070, 210, 0, 420, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶉ": ("attach", "r", palatal_tail(470, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(475, -BIG, BIG, 100)])),
    "ᶊ": ("attach", "s", ("x", [], [("poly", didot_palatal_poly(652, 800, 210, 0, 420, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶋ": ("attach", "uni0283", palatal_tail(825, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, x_from=420)),
    "ƫ": ("attach", "t", Stroke("t", 540, palatal_tail_stroke(540, 280, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True), across=True, pick=0, frame="x")),
    "ᶌ": ("attach", "v", palatal_tail(555, 28, 54, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, x_from=500)),
    "ᶍ": ("attach", "x", palatal_tail(1040, 31, 62, w_stem=148, rx_in=78, ry_in=76, y_bot=-420, hook_depth=330, sx=0.72, bold=True, cuts=[(1045, -BIG, BIG, 100)])),
    "ᶎ": ("attach", "z", ("x", [], [("poly", didot_palatal_poly(736, 884, 100, 0, 420, sx=0.72, bold=True), (0, 0), (1, 1, 0, 0))])),
    "Ᶎ": ("attach", "Z", ("c", [], [("poly", didot_palatal_poly(1189, 1359, 120, 0, 420, sx=0.80, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶎ.sc": ("attach", "z.sc", ("s", [], [("poly", didot_palatal_poly(829, 983, 100, 0, 420, sx=0.74, bold=True), (0, 0), (1, 1, 0, 0))])),
    "ᶪ": ("superior", "ᶅ", ("zerosuperior", GAIN)),
    "ᶵ": ("superior", "ƫ", ("zerosuperior", GAIN)),
    # Phase 11 IPA Extensions (2026-12-18): built on Bold's own bases
    "ʠ": ("hook", "q", ("x", "up-right", "last", 800, 0, 200)),
    "ɼ": ("attach", "r", ("x", [(-BIG, -BIG, BIG, 150)],
                          [("p", (-BIG, -BIG, BIG, -50), (178, 0), (1, 1, 194, 0)),
                           ("p", (-BIG, -350, 600, -50), (178, -350), (1, 1, 194, -50))])),
    "ɿ": ("attach", "p", ("x", [(-BIG, -100, BIG, BIG)],
                          [("rect", (178, -150, 439, 318), (0, 0), (1, 1, 0, 0)),
                           ("f", (-BIG, 920, BIG, BIG), (456, 1512), (-1, 1, 178, 900))], 700)),
    "ʅ": ("attach", "uni0283", ("x", [(-BIG, -BIG, BIG, BIG)],
                                [("uni0283", (-BIG, 884, BIG, BIG), (478, 1512), (-1, 1, 485, 900)),
                                 ("uni0283", (-BIG, -BIG, BIG, 280), (478, 0), (-1, 1, 485, 0))], 1120)),
    "ʗ": ("attach", "c", ("x", [(-BIG, -BIG, BIG, 430)],
                          [("c", (-BIG, -BIG, BIG, 432), (0, 0), (1, 1, 0, -595)),
                           ("rect", (55.1, -167, 354, 434), (0, 0), (1, 1, 0, 0))])),
    "ɷ": ("attach", "omega", ("x", [(-BIG, 440, 480, BIG), (695, -BIG, BIG, BIG), (-BIG, 680, BIG, BIG)],
                              [("omega", (-BIG, -BIG, 697, 445), (695, 0), (-1, 1, 695, 0)),
                               ("omega", (480, 440, 697, 680), (695, 0), (-1, 1, 695, 0)),
                               ("poly", didot_omega_cap(77.3, 319.0, 1071.0, 1312.7, 440, 900, 56),
                                (0, 0), (1, 1, 0, 0))], 1390)),
    "ʆ": ("attach", "uni0283", Stroke("uni0283", -60, didot_esh_curl_stroke(y_join=-80, **ESH_CURL["Bold"]), pick=0, frame="x")),
    # Ȥ ȥ ȿ ɀ Ɋ ɋ (2026-12-22)
    **hook_swash_recipes("Bold"),
    "ɋ": ("attach", "q", Stroke("q", 20, partial(q_tail, y_cut=48, depth=420, bold=True, rsb=-119), frame="x")),
    "Ɋ": ("hookcap", "q", hooked_q("Bold", "O", 145, -119)),
    "ɋ.sc": ("hookcap", "q", hooked_q("Bold", "o.sc", 100, -119)),
    **swash_cap_recipes("Bold"),
    **mark_recipes("Bold"),
    **hwair_recipes("Bold"),
    **old_letter_recipes("Bold"),
    **last_b_recipes("Bold"),
    **welsh_recipes("Bold"),
    # ȡ ȴ ȵ ȶ (2026-12-22): the Regular's loop on the style's own stems
    **{ch: ("attach", base, Stroke(base, 450, didot_foot_curl_stroke(
        foot=foot, **foot_curl("Bold", ch)),
        pick=-1 if base in "dn" else 0, frame="x"))
       for ch, base, foot in (("ȡ", "d", 0), ("ȴ", "l", 160), ("ȵ", "n", 160), ("ȶ", "t", 10))},
    "ʓ": ("attach", "uni0292", ("x", [(-BIG, -450, 610, 120)],
                                [("curl", {"at": ("pt", 610, -396, 86), "dir": 180, "turn": "cw",
                                           "r": (185, 150), "sweep": 185, "ball": 0, "t": (148, 64)},
                                  (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 610, -96, 64), "dir": 0, "turn": "cw",
                                           "r": (360, 430), "sweep": 88, "ball": 0, "t": (148, 64), "lead": 10},
                                  (0, 0), (1, 1, 0, 0))])),
    "ʮ": ("attach", "uni0265", ("x", [(-BIG, 560, 560, BIG)],
                                [("poly", didot_fishhook_top(169, 430, 560, 900, sx=0.80, bold=True),
                                  (0, 0), (1, 1, 0, 0))])),
    "ʯ": ("attach", "ʮ", ("x", [(560, -BIG, BIG, -210)],
                          [("poly", didot_retroflex_poly(772, 1033, -50, -220, 391, sx=0.92, bold=True),
                            (0, 0), (1, 1, 0, 0))], 1400)),
    "ʬ": ("attach", "w", ("x", [(-BIG, -BIG, BIG, BIG)],
                          [("uni02B7", (-BIG, -BIG, BIG, BIG), (38, 635), (1.19, 1.19, 70, 0)),
                           ("uni02B7", (-BIG, -BIG, BIG, BIG), (38, 1149), (1.19, 1.19, 70, 1434))], 1208)),
    "ʭ": ("attach", "H", ("c", [(-BIG, -BIG, BIG, BIG)],
                          [("rect", (70, 314, 990, 434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 0, 235, 318), (0, 0), (1, 1, 0, 0)),
                           ("rect", (825, 0, 990, 318), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 1314, 990, 1434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (70, 1000, 235, 1318), (0, 0), (1, 1, 0, 0)),
                           ("rect", (825, 1000, 990, 1318), (0, 0), (1, 1, 0, 0))], 1060)),
    "ʣ": ("attach", "d", ("x", [(1014, -BIG, BIG, 100)],
                          [("z", (-BIG, -BIG, BIG, BIG), (68, 0), (1, 1, 980, 0))], 980 + 889)),
    "ʤ": ("attach", "d", ("x", [(1014, -BIG, BIG, 100)],
                          [("uni0292", (-BIG, -BIG, BIG, BIG), (240, 0), (1, 1, 960, 0))], 960 + 913)),
    "ʥ": ("attach", "d", ("x", [(1014, -BIG, BIG, 100)],
                          [("uni0291", (-BIG, -BIG, BIG, BIG), (68, 0), (1, 1, 896, 0))], 896 + 988)),
    "ʦ": ("attach", "t", ("x", [(660, -BIG, BIG, 300)],
                          [("s", (-BIG, -BIG, BIG, BIG), (94, 0), (1, 1, 645, 0))], 645 + 765)),
    "ʧ": ("attach", "t", ("x", [],
                          [("uni0283", (-BIG, -BIG, BIG, BIG), (217, 0), (1, 1, 660, 0)),
                           ("rect", (570, 830, 700, 884), (0, 0), (1, 1, 0, 0))], 660 + 574)),
    "ʨ": ("attach", "t", ("x", [],
                          [("uni0255", (-BIG, -BIG, BIG, BIG), (55, 0), (1, 1, 670, 0))], 670 + 852)),
    "ʩ": ("attach", "f", ("x", [(456, -BIG, BIG, 100)],
                          [("eng", (-BIG, -BIG, BIG, BIG), (194, 0), (1, 1, 780, 0)),
                           ("rect", (580, 830, 800, 884), (0, 0), (1, 1, 0, 0))], 780 + 952)),
    "ʪ": ("attach", "l", ("x", [(535, -BIG, BIG, 100)],
                          [("s", (-BIG, -BIG, BIG, BIG), (94, 0), (1, 1, 515, 0))], 515 + 765)),
    "ʫ": ("attach", "l", ("x", [(449, -BIG, BIG, 100)],
                          [("z", (-BIG, -BIG, BIG, BIG), (68, 0), (1, 1, 420, 0))], 420 + 889)),
    # ᵫ as the Regular's, on the Bold's own letters (2026-12-20)
    "ᵫ": ("attach", "u", ("x", [(1033, -BIG, BIG, 56)],
                          [("e", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 928, 0))], 928 + 1001)),
    # Phase 11 Spacing Modifier Letters (2026-12-19): built on Bold's own marks & weight
    **spacing_mod_mark_recipes(bold=True),
    **spacing_mod_geometric(bold=True),
    # Phase 11 Modifier Tone Letters (2026-12-19): built on Bold's own marks & weight
    **modifier_tone_mark_recipes(bold=True),
    **modifier_tone_geometric(bold=True),
    **latin_ext_g_recipes(bold=True, italic=False),
    **open_eight_recipes(),  # Ȣ ȣ on the Bold's own 8s (2026-12-20)
    # ᴊ: stretch horizontally instead of uniform enlarge so the ball-to-stem gap
    # stays open (~32 u, matching Bold j.sc's 33 u, vs 0 u under enlarge)
    "ᴊ": ("stretch", "j.sc", ("o.sc", "o", "i.sc", "n")),
    # ꭥ: stretch horizontally so the bottom opening stays open (~86 u, matching
    # Bold omega.sc's 90 u, vs 29 u under uniform enlarge)
    "ꭥ": ("stretch", "omega.sc", ("o.sc", "o", "i.sc", "n")),
    # ᴃ: wider right overhang on Bold's wider ʙ so the bar protrudes equally (~36 u) past both sides
    "ᴃ": ("bar", "ʙ", ("x", 480, "all", (150, 320), 64)),
    # 𐞔 (2026-12-18, designer Option C): rising hook on Bold 𐞒 (u10792) with a
    # concave bridge, matching BI ɠ.sc's open hook instead of the low sideways curl
    "𐞔": ("attach", "u10792", ("x", [(455, 1105, BIG, BIG)], [
        ("poly", [(435, 1080), (539, 1080), (539, 1150), (501, 1150),
                  ((501, 1118), (470, 1118), (435, 1122))],
         (0, 0), (1, 1, 0, 0)),
        ("curl", {"at": ("pt", 520, 1150, 38), "dir": 90, "turn": "cw",
                  "r": (70, 62), "sweep": 205, "ball": 42, "t": (38, 30), "lead": 4},
         (0, 0), (1, 1, 0, 0)),
    ], 735)),
    # 𐞷 (2026-12-18): two bars matching Bold 𐞶 (103 u wide) with a 48 u gap
    # (from Bold ǁ scaled at GAIN=0.4 the gap narrowed to 25 u)
    "𐞷": ("attach", "space", ("x", [], [
        ("rect", (105, 645, 208, 1445), (0, 0), (1, 1, 0, 0)),
        ("rect", (256, 645, 359, 1445), (0, 0), (1, 1, 0, 0)),
    ], 464)),
}

# Capitals with f's hook mirrored on their stem (up-left): the stem's outer
# edge kept straight up to this height, where it turns into the hook (made
# again by rederive, the curve left the stem at 922 and leaned out under
# the hook: make_bold.straight_hook_stem). The designer, 2026-11-24, on
# proofs/2026-11/bold-hook-neck-stem-2026-11-24.pdf: 1100 of 1050-1150.
BOLD_STRAIGHT_HOOK = {"Ɓ": 1100, "Ɗ": 1100, "Ƥ": 1100, "Ɦ": 1100}

# Lowercase letters rebuilt from the Bold's stem and f's hook (ƙ ɓ ɗ ɦ): the
# hook's first handle sat 10 units off the stem's line (a 3-4 degree kink);
# set on the line, the join smooth (make_bold.smooth_hook_join).
BOLD_HOOK_JOIN = ("ƙ", "ɓ", "ɗ", "ɦ")

# Reviewed weight-aware choices: the rounder emboldening can lighten or
# dent a body, and a local contour repair must not switch its construction.
BOLD_BY_WEIGHT = {}  # Ɛ's entries here and below retired 2026-12-06 (Ɛ redrawn in the Regular)
# letters whose fitted curves keep their bends as they came (keep_bends
# off): there the guard thins a beak to a sliver
BOLD_FIT_AS_IS = {}

# and the other way: letters emboldened the rounder way though no slit is
# found, their parts a hair too far apart for it
BOLD_ROUNDER = {
    # kept as chosen before the rounder way kept smooth nodes smooth (2026-10-27)
    "uni02C0": "ˀ: kept the rounder way (accepted)",
    "psi": "ψ: by weight the right arm's terminal overshoots its curve, a shoulder under it",
    # the Regular's φ reweighted (2026-12-01): by weight its left loop's
    # terminal now meets the stem (no slit left to find), the gap closed
    "phi": "φ: by weight the left loop's terminal closes onto the stem",
    # kept the rounder way when by weight came to keep its bends (2026-10-27)
    "uni0255": "ɕ: kept the rounder way",
    "uni0266.sc": "ɦ.sc: kept the rounder way",
}

# and rounder bodies spaced on the reference by weight they had before
BOLD_REFERENCE_BY_WEIGHT = {"psi"}
# and bodies kept by weight spaced on the rounder reference they had
BOLD_REFERENCE_ROUNDER = set()

# the Bold's letters are spaced tighter than the Regular's (the Regular's
# sidebearings times KX), as a bold's are: 40 off each side in all of the
# Regular's 20 (times KX) and BOLD_CUT, Greek lowercase 25 of 10 and BOLD_CUT_GREEK
BOLD_CUT, BOLD_CUT_GREEK = 19, 15

# the figures, which respace.py leaves alone, are tighter too: emboldened
# they stand looser than the Bold's letters (1.08 of their side space, where
# bold text faces have 0.8-1.0); one cut for all keeps them tabular, and the
# figure space and dash keep their width
BOLD_FIGURE_CUT = 28

# t's right side tighter in the Bold: emboldened, it stood looser before
# straight letters than in bold text faces; г and є tight on the right, т on
# the left (measured, scripts/quality/pairs.py and colour.py); ж, emboldened
# into its neighbours, tight on both sides (greek_pairs.py --script cyrillic)
BOLD_SIDEBEARINGS = {"eng": (0, -31), "u1DF07": (-31, 0), "u1DF14": (0, -31),  # ŋ 𝼇 𝼔: the Regular's
                     # 30 more on ŋ's right (2026-12-28) are not for the Bold
                     "u1DF0C": (90, 0),  # 𝼌: room for its round loop (2026-12-22)
                     "uni2C77": (-28, -26),  # ⱷ: as near its neighbours as o, not on φ's wide sides (2026-12-22)
                     "t": (0, -40), "uni0433": (0, 34), "uni0442": (26, 0),  # t; г т
                     "uni0436": (40, 40), "uni0436.loclBGR": (40, 40), "uni0497": (40, 40),  # ж, Bulgarian ж, җ
                     # Greek sides that stood tight against the Greek references in
                     # most of their pairs, as the Bold's Latin sets them (greek_pairs.py)
                     "sigma": (0, 40), "tau": (0, 35), "eta": (0, 45), "kappa": (50, 0),
                     # derived letters still set otherwise against their base than the
                     # references (scripts/quality/derived_spacing.py Bold, to the
                     # median; ƴ just inside the tight end, as the Regular's): Ɗ ɽ Ⱳ Ƥ ʋ ɲ ү ƴ
                     # (ɞ and ʈ too, but their width then strays from the Regular's: to review)
                     "uni018A": (-80, 0), "uni027D": (-65, 0),
                     "uni2C72": (0, -85), "uni01A4": (-80, 0), "uni028B": (0, -45), "uni0272": (-50, 0),
                     "uni04AF": (-45, 0), "uni01B4": (0, 50),
                     # ᵽ's bar across the bowl (T12, 2026-11-29): room past its end
                     "uni1D7D": (0, 30),
                     # ɲ.sc on n.sc (T12): rederive set it within its ink (-66, -38);
                     # the hook clear on the left, n.sc's right side
                     "uni0272.sc": (136, 40),
                     # ɓ.sc with the shorter hook (derive.short_hook): the fit to the Regular's
                     # sides set it nearer than ɗ.sc; the same room before both, b.sc's right side
                     "uni0253.sc": (42, 27),
                     # ʄ on the Bold's ɟ (2026-12-06): the recipe's advance 56 wider
                     # than the emboldened letter's (its ball overhanging as before)
                     "uni0284": (0, -56),
                     # Ʝ ʝ.sc (T12): the loop wider than J's hook, the stem running into it;
                     # ʝ.sc's tail 4 from its advance (with 30 the letter stood 1.22 of
                     # the Regular's, over the width check's 1.19)
                     "uniA7B2": (40, 0), "uni029D.sc": (44, -50),
                     # N and n.sc: their hairline uprights, emboldened by AY, not
                     # AX, left them tight against H (H N 0.86 of H H, N H 0.83;
                     # h.sc n.sc 0.81, n.sc h.sc 0.79): brought back to the
                     # Regular's ratios (0.95 0.94; 0.95 0.93; sc_sides.py, 2026-11-08)
                     "N": (37, 45), "n.sc": (39, 40)}
# Pair-level corrections measured after the Bold's global kerning scale.
BOLD_KERNING = {
    # 4 5 (the designer, 2026-12-25, proofs/2026-12/oldstyle-four-five-2026-12-25.pdf): the
    # 4's bar all but touched the 5. No more than 70: from about 100 on a PDF reader takes the
    # gap for a space (14 50, tests/test_text_extraction.py); the rest is in the figures' sides
    ("fouroldstyle", "fiveoldstyle"): 70,
    # old-style figures side by side (the designer, 2026-12-27, proofs/2026-12/figure-pairs-trial-2026-12-27.pdf)
    ("zerooldstyle", "oneoldstyle"): 55, ("zerooldstyle", "sevenoldstyle"): 25,
    ("zerooldstyle", "nineoldstyle"): 10, ("oneoldstyle", "oneoldstyle"): 35,
    ("oneoldstyle", "twooldstyle"): 65, ("oneoldstyle", "threeoldstyle"): 15,
    ("twooldstyle", "oneoldstyle"): 15, ("threeoldstyle", "oneoldstyle"): 60,
    ("threeoldstyle", "twooldstyle"): 70, ("threeoldstyle", "threeoldstyle"): 45,
    ("threeoldstyle", "fouroldstyle"): 30, ("threeoldstyle", "fiveoldstyle"): 65,
    ("threeoldstyle", "nineoldstyle"): 15, ("fouroldstyle", "threeoldstyle"): 15,
    ("fiveoldstyle", "oneoldstyle"): 30, ("fiveoldstyle", "twooldstyle"): 60,
    ("fiveoldstyle", "threeoldstyle"): 20, ("fiveoldstyle", "fiveoldstyle"): 40,
    ("sixoldstyle", "oneoldstyle"): 20, ("eightoldstyle", "oneoldstyle"): 25,
    ("eightoldstyle", "nineoldstyle"): 15, ("nineoldstyle", "oneoldstyle"): 25,
    # the Regular's own, not needed here
    ("fouroldstyle", "fouroldstyle"): 0, ("fouroldstyle", "nineoldstyle"): 0,
    # beside the signs' new sides (2026-12-25, proofs/2026-12/signs-spacing-trial-2026-12-25.pdf):
    # the pairs the shift would set tighter than any reference (spacing_audit.py) keep their room
    # (the colon alone, not its group: the Greek raised dot in it has not moved)
    ("public.kern1.Y", "public.kern2.comma"): -197,
    ("public.kern1.v", "public.kern2.comma"): -107,
    ("public.kern1.y", "public.kern2.comma"): -100,
    ("public.kern1.Phi", "public.kern2.comma"): -100,
    ("public.kern1.Psi", "public.kern2.comma"): -141,
    ("public.kern1.chi", "public.kern2.comma"): -101,
    ("public.kern1.zeta", "colon"): -123, ("zeta", "colon"): -123,
    ("uni0452", "public.kern2.comma"): 50,
    ("public.kern1.Sigma", "public.kern2.comma"): 45,
    ("public.kern1.Sigma", "colon"): 65,
    ("public.kern1.Sigma", "semicolon"): 65,
    ("public.kern1.Gamma", "colon"): 65,
    ("public.kern1.Gamma", "semicolon"): 65,
    # after the capitals' new sides (2026-12-23): back inside the references' range, by the
    # share, sign_pairs.py (beside a hyphen) and greek_pairs.py (Cyrillic)
    ("public.kern1.A", "public.kern2.T"): -142, ("public.kern1.T", "public.kern2.A"): -102,
    ("public.kern1.B", "public.kern2.AE"): -127, ("public.kern1.D", "public.kern2.AE"): -180,
    ("public.kern1.O", "public.kern2.AE"): -196, ("public.kern1.W", "public.kern2.AE"): -347,
    ("public.kern1.W", "public.kern2.comma"): -97, ("public.kern1.Y", "public.kern2.J"): -112,
    ("public.kern1.B", "public.kern2.A"): -80, ("public.kern1.S", "public.kern2.V"): -75,
    ("public.kern1.S", "public.kern2.Y"): -107, ("public.kern1.V", "public.kern2.v"): -80,
    ("public.kern1.V", "public.kern2.agrave"): -107, ("two", "public.kern2.comma"): -63,
    ("public.kern1.uni0413", "public.kern2.hyphen"): -25, ("public.kern1.Gamma", "public.kern2.hyphen"): -20,
    ("public.kern1.A", "public.kern2.hyphen"): -33, ("public.kern1.uni041A", "public.kern2.hyphen"): -39,
    ("public.kern1.hyphen", "public.kern2.uni0416"): -39, ("public.kern1.hyphen", "public.kern2.uni0424"): -31,
    ("public.kern1.uni042A", "public.kern2.hyphen"): -33,
    ("public.kern1.hyphen", "public.kern2.Deltagreek"): -29, ("uni0427", "public.kern2.uni043B"): 12,
    # after the lowercase's new sides (BOLD_LOWER_SIDES, 2026-12-23): back inside the
    # references' range, by the share (Latin) and greek_pairs.py (Greek, Cyrillic)
    ("public.kern1.x", "public.kern2.c"): -79, ("uni028B", "public.kern2.c"): -54,
    ("public.kern1.P", "uni2C77"): -70, ("public.kern1.k", "uni2C77"): -89,
    ("public.kern1.x", "uni2C77"): -83, ("public.kern1.y", "uni2C77"): -64,
    ("public.kern1.uni0430", "uni043C"): 20, ("uni0438", "uni043C"): 10, ("uni0435", "public.kern2.uni0434"): -10,
    ("public.kern1.mugreek", "public.kern2.alphatonos"): 10,
    # capitals beside a hyphen (2026-12-23): just inside the references' range (sign_pairs.py)
    **beside_hyphen({
        "-E": -35, "-M": 22, "-Z": -29, "G-": 25, "U-": 32, "З-": 28, "Ґ-": -66,
    }),
    # ƴ: its hook sets its right side; the diagonal under it stood far
    # from a, o, e (kerned until the hook comes near a's terminal)
    ("uni01B4", "public.kern2.a"): -99,
    ("uni01B4", "public.kern2.agrave"): -99,
    ("uni01B4", "public.kern2.c"): -113,
    ("uni01B4", "public.kern2.egrave"): -113,
    ("public.kern1.X.sc", "k.sc"): -30,  # wide beside the pairs around it (BOXKÄMPFER, 2026-11-01)
    # Greek: σ's right side stood tight against the Greek references, as
    # the Bold's Latin sets them (scripts/quality/greek_pairs.py); what is
    # left of it after its sidebearing (BOLD_SIDEBEARINGS, 40)
    ("public.kern1.sigma", "public.kern2.etatonos"): 41,  # ση
    ("public.kern1.sigma", "public.kern2.tau"): 37,  # στ
    ("public.kern1.sigma", "public.kern2.omicron"): 22,  # σο
    ("public.kern1.sigma", "public.kern2.iota"): 15,  # σι
    ("public.kern1.tau", "public.kern2.omega"): 14,  # τω (τ's sidebearing 35)
    ("public.kern1.epsilon", "public.kern2.chi"): 49,  # εχ
    ("public.kern1.epsilon", "public.kern2.lambda"): -53,  # ελ
    # Cyrillic against Cyrillic references, as the Bold's Latin sets them
    # (greek_pairs.py --script cyrillic)
    ("public.kern1.uni0433", "public.kern2.uni0434"): -150,  # гд (the Regular's -40, scaled)
    ("public.kern1.uni0443", "public.kern2.uni0447"): 52,  # уч
    ("public.kern1.uni0443", "public.kern2.uni0433"): 6,  # ув, after y's right side came in (2026-12-23)
    ("public.kern1.uni044A", "public.kern2.uni0447"): -26,  # ъч (-75)
    # after emboldening by weight: ње tight (њ shares ъ's right side), уд loose
    ("public.kern1.uni044A", "public.kern2.uni0435"): 40,  # ње
    ("public.kern1.uni0443", "public.kern2.uni0434"): -210,  # уд (the -160 it had, 50 tighter)
    ("n", "t"): -26,
    ("a", "t"): -45,
    ("t", "public.kern2.c"): -22,  # te to, by far the most frequent pairs outside (2026-12-23,
    ("t", "public.kern2.egrave"): -22, ("t", "public.kern2.a"): 10, ("t", "public.kern2.agrave"): 10,  # proofs/2026-12/lowercase-pairs-trial-2026-12-23.pdf)
    ("a", "s"): -29,
    ("a", "u"): -24,
    ("k", "t"): -83,  # -113 before k's right side came in (2026-12-23)
    ("z", "t"): -25,
    ("f", "s"): -41,
    ("S", "m"): -28,
    ("t", "r"): -40,
    ("a", "g"): -56,
    ("x", "t"): -77,
    # beside the brackets' and quotes' new sides (2026-12-25, proofs/2026-12/brackets-quotes-bolds-trial-2026-12-25.pdf):
    # what the shift would set tighter than any reference (spacing_audit.py) keeps its room
    ("public.kern1.Psi", "public.kern2.quoteright"): 50,  # Ψ”
    ("public.kern1.delta", "public.kern2.quoteright"): 50,  # δ”
    ("public.kern1.quoteleft", "m.sc"): 50,  # ‘m
    ("public.kern1.Upsilon", "public.kern2.quoteright"): 50,  # Υ”
    ("uni0268", "public.kern2.quoteright"): 64,  # ɨ”
    ("public.kern1.quoteleft", "public.kern2.uni0437"): 50,  # ‘э
    ("public.kern1.Upsilon", "bracketright"): 20,  # Υ]
    ("public.kern1.delta", "parenright"): 45,  # δ)
    ("public.kern1.uni0413", "public.kern2.quoteright"): 49,  # Г”
    ("public.kern1.Psi", "bracketright"): 20,  # Ψ]
    ("public.kern1.Deltagreek", "public.kern2.quoteright"): -149,  # Δ”
    ("public.kern1.quoteleft", "fiveoldstyle"): 45,  # ‘5
    ("public.kern1.quoteleft", "public.kern2.y"): 44,  # ‘y
    ("public.kern1.Psi", "parenright"): 43,  # Ψ)
    ("quotedblbase", "threeoldstyle"): 30,  # „3
    ("quoteleft", "x.sc"): 44,  # ‘x
    ("public.kern1.quoteleft", "oneoldstyle"): 34,  # ‘1
    ("braceleft", "uni026C"): 80,  # {ɬ (stood tight before, unseen)
    ("threeoldstyle", "public.kern2.quoteright"): 29,  # 3”
    ("g.sc", "parenright"): 29,  # g)
    ("quotedblleft", "x.sc"): 36,  # “x
    ("public.kern1.lambda", "public.kern2.quoteright"): 28,  # λ”
    ("public.kern1.quoteleft", "z.sc"): 26,  # ‘z
    ("public.kern1.Lambda", "public.kern2.quoteright"): -165,  # Λ”
    ("public.kern1.x", "public.kern2.quoteright"): 18,  # x”
    ("public.kern1.L", "public.kern2.quoteright"): -135, ("uni0245", "public.kern2.quoteright"): -124,  # L” Ʌ” (test_latin_pairs)
    ("public.kern1.F", "public.kern2.quoteright"): 16,  # F”
    ("public.kern1.quoteleft", "public.kern2.pi"): 16,  # ‘π
    # the German closing quote after A and L stood wide in every style (the designer,
    # 2026-12-26, proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); А Α take A's (kern_twins.py)
    ("public.kern1.A", "public.kern2.quoteleft"): -230, ("public.kern1.L", "public.kern2.quoteleft"): -210,
    ("Lcaron", "public.kern2.quoteleft"): 0,  # its top reaches the quote
    ("uni0245", "public.kern2.quoteleft"): -160,  # its top reaches the quote
    # Greek after χ and ζ: every kern stood tighter than the references set it, ζ's round and straight
    # neighbours alike (the designer, 2026-12-27, proofs/2026-12/reading-pairs-trial-2026-12-27.pdf)
    ("public.kern1.chi", "public.kern2.alphatonos"): -102, ("public.kern1.chi", "public.kern2.delta"): -105,
    ("public.kern1.chi", "public.kern2.epsilontonos"): -149, ("public.kern1.chi", "public.kern2.gamma"): -135,
    ("public.kern1.chi", "public.kern2.lambda"): -126, ("public.kern1.chi", "public.kern2.nu"): -84,
    ("public.kern1.chi", "public.kern2.omega"): -112, ("public.kern1.chi", "public.kern2.omicron"): -123,
    ("public.kern1.chi", "public.kern2.psi"): -127, ("public.kern1.zeta", "public.kern2.alphatonos"): -110,
    ("public.kern1.zeta", "public.kern2.chi"): -148, ("public.kern1.zeta", "public.kern2.delta"): -147,
    ("public.kern1.zeta", "public.kern2.etatonos"): -112, ("public.kern1.zeta", "public.kern2.gamma"): -173,
    ("public.kern1.zeta", "public.kern2.nu"): -116, ("public.kern1.zeta", "public.kern2.omega"): -127,
    ("public.kern1.zeta", "public.kern2.omicron"): -126, ("public.kern1.zeta", "public.kern2.psi"): -79,
    # Bulgarian л, whose serifs met or all but met the letter before it (Кл хл overlapped in the Bold)
    ("uni0430", "uni043B.loclBGR"): 32, ("uni0438.loclBGR", "uni043B.loclBGR"): 28,
    ("uni043A.loclBGR", "uni043B.loclBGR"): 52, ("uni043B.loclBGR", "uni043B.loclBGR"): 38,
    ("uni043C", "uni043B.loclBGR"): 12, ("uni043D", "uni043B.loclBGR"): 12,
    ("uni043F.loclBGR", "uni043B.loclBGR"): 38, ("uni0442.loclBGR", "uni043B.loclBGR"): 36,
    ("uni0445", "uni043B.loclBGR"): 76, ("uni0446.loclBGR", "uni043B.loclBGR"): 14,
    ("uni0447", "uni043B.loclBGR"): 12, ("uni0448.loclBGR", "uni043B.loclBGR"): 28,
    ("uni0449.loclBGR", "uni043B.loclBGR"): 14, ("uni044F", "uni043B.loclBGR"): 12,
    ("uni0410", "uni043B.loclBGR"): 56, ("uni0414", "uni043B.loclBGR"): 52, ("uni0416", "uni043B.loclBGR"): 44,
    ("uni0418", "uni043B.loclBGR"): 34, ("uni0419", "uni043B.loclBGR"): 34, ("uni041A", "uni043B.loclBGR"): 78,
    ("uni041B", "uni043B.loclBGR"): 34, ("uni041C", "uni043B.loclBGR"): 34, ("uni041D", "uni043B.loclBGR"): 34,
    ("uni041F", "uni043B.loclBGR"): 28, ("uni0425", "uni043B.loclBGR"): 58, ("uni0426", "uni043B.loclBGR"): 12,
    ("uni0427", "uni043B.loclBGR"): 34, ("uni0428", "uni043B.loclBGR"): 26, ("uni0429", "uni043B.loclBGR"): 12,
    ("uni042F", "uni043B.loclBGR"): 34,
}

# the horn on u a little left: where the Regular's sits, the Bold's heavier
# foot leaves a ledge beside the stem (glyph_lint)
ANCHOR_NUDGE = {("u", "Horn"): -10}
# the share of a stem's gain (AX) that drawn pieces take, which have no scale
# to tell it by (make_bold.attached_small): ₪'s arches, a whole gain closes them
PIECE_GAIN = {"₪": 0.55}
# closed rounds, outer oval and counter: emboldened by the weight of the
# stroke at each node, the counter's shoulders come out boxy on one diagonal
# and flat on the other (the Bold Italic o, an egg); refitted from the
# lighter style's own curves (oval); in the Bold only: the Bold Italic's
# are drawn with the Italic's curves (stroke_bold), and refitted to its
# area the counter's handles overshoot into cusps; its counters instead
# take the Italic's whole (ITALIC_OVALS, italic_counter)
OVALS = {"o", "O", "zero"}

# slashed rounds, drawn whole in the lighter style: emboldened whole, the
# ring swelled where the slash crosses it (Ø not O with a stroke through);
# the ring is the round's own, the slash emboldened apart (slashed)
SLASHED = {"Oslash": "O", "oslash": "o", "oslash.sc": "o.sc"}

# the caron of ť ľ had run into the stem: its offset from the right edge of the letter's
# ink, the width kept (composites.place_carons) (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
BOLD_CARON_CLEAR = {"tcaron": ("t", -271), "lcaron": ("l", -128)}

# The lowercase's sides, (left, right) in units added by letter (the designer,
# 2026-12-23, form B of proofs/2026-12/lowercase-sides-trial-2026-12-23.pdf): the straight
# letters stood loose on the left, the rounds and the open right sides tight, against the five
# references. respace.side_table gives them to the letters shaped alike, after the recipes
BOLD_LOWER_SIDES = {
    "a": (22, -11), "b": (-9, 7), "c": (20, 24), "d": (20, -11), "e": (20, 12), "g": (-20, -14), "h": (-9, -11),
    "i": (-9, -11), "k": (-9, -18), "l": (-9, -11), "m": (-9, -11), "n": (-9, -11), "o": (20, 7),
    "p": (-9, 7), "q": (20, 0), "r": (-9, 31), "s": (11, 12), "t": (-11, 28), "u": (-9, -11),
    "v": (7, 5), "w": (5, 4), "x": (-16, -16), "y": (0, -28), "æ": (22, 12), "œ": (20, 12), "ð": (20, 7), "ŧ": (-11, 28),
    "ę": (20, 12),
    "ỽ": (7, 5),
    # the capitals (the designer, 2026-12-23, form B of
    # proofs/2026-12/capitals-sides-trial-2026-12-23.pdf): the straight ones stood looser
    # than in any reference, the rounds in range
    **{c: (-28, 0) for c in "BDEFKLPR"}, "H": (-28, -28), "I": (-28, -28), "M": (5, -28),
    "N": (-20, -22),  # (the right: 2026-12-26, common-pairs-trial-2026-12-26.pdf)
    "S": (-40, -20), "T": (-28, -20), "U": (0, 10), "Z": (-28, -10),
    # right sides U's only by chance: already as near as H's new one
    **{c: (-28, 0) for c in "ШЏǶ"}, "Ŋ": (0, -28),
    # not N's right side (2026-12-26)
    **{c: (-28, 0) for c in "ЦЩҢⱧ"}, "uni0426.hist": (-28, 0), "uni0429.hist": (-28, 0), "Ҷ": (0, 0),
    # the old-style figures (the designer, 2026-12-25,
    # proofs/2026-12/oldstyle-figures-spacing-2026-12-25.pdf): tighter than in any reference,
    # 1 3 7 most; the tabular forms stay as they are
    "zerooldstyle": (-10, -10), "oneoldstyle": (-7, 44), "twooldstyle": (-4, 2), "threeoldstyle": (85, -10),
    "fouroldstyle": (30, 35), "fiveoldstyle": (65, 20), "sixoldstyle": (-10, 22), "sevenoldstyle": (-8, 44),
    "eightoldstyle": (29, -3), "nineoldstyle": (-10, -7), "zerooldstyle.zero": (-10, -10),
    # the stops (the designer, 2026-12-25,
    # proofs/2026-12/signs-spacing-trial-2026-12-25.pdf): they stood further from the letter before than in any
    # reference. Here, not in the glyphs, so that no computed kerning takes it back
    "period": (-65, -35), "ellipsis": (-65, -35), "comma": (-65, -35),
    "colon": (-65, -35), "semicolon": (-65, -35),
    # the brackets and quotes (the designer, 2026-12-25, form A of
    # proofs/2026-12/brackets-quotes-bolds-trial-2026-12-25.pdf): further from the letters inside
    # them than in any reference. The low quotes are made of the comma's kin and have their own
    "parenleft": (0, -45), "parenleft.case": (0, -45),
    "parenright": (-45, -20), "parenright.case": (-45, -20),
    "bracketleft": (0, -25), "bracketleft.case": (0, -25),
    "bracketright": (-20, 0), "bracketright.case": (-20, 0),
    "braceleft": (0, -25), "braceleft.case": (0, -25),
    "braceright": (-25, 0), "braceright.case": (-25, 0),
    "quoteleft": (0, -50), "quotedblleft": (0, -50), "quoteright": (-50, 0), "quotedblright": (-50, 0),
    "quotesinglbase": (0, -30), "quotedblbase": (0, -30),
    # the signs (the designer, 2026-12-26, form A of
    # proofs/2026-12/signs-sides-trial-2026-12-26.pdf): they stood further from letters and
    # figures than in any reference
    "ampersand": (-40, 0), "asterisk": (-75, -65), "percent": (-60, -20), "perthousand": (-60, -20),
    "section": (-95, -85), "dagger": (-85, -75), "daggerdbl": (-85, -75), "paragraph": (-100, -50),
    "degree": (-60, -30),
    # kinds of character that stood outside the references' range (the designer, 2026-12-26,
    # proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); each value holds what the letter's
    # shape gave it before
    # Cyrillic: the straight sides as n's
    "и": (-9, -11), "н": (-9, -11), "п": (-9, -11), "ш": (-9, -11), "џ": (-9, -11), "м": (-9, -11),
    "ы": (-9, -11), "в": (-9, 0), "г": (-9, 0), "ь": (-9, 0), "ю": (-9, 0), "ґ": (-9, 0), "ц": (-9, 0),
    "щ": (-9, 0), "њ": (-9, 0), "л": (0, -11), "я": (0, -11), "ч": (0, -11), "ғ": (-9, 0), "ң": (-9, 0),
    # Greek
    "ε": (-19, 0), "η": (-9, 0), "κ": (-30, -9), "λ": (-30, 0), "ξ": (-30, 0), "ρ": (-24, -6),
    "σ": (-23, 0), "ς": (-30, -24), "τ": (0, -12), "υ": (0, -15), "φ": (0, -9), "ψ": (-9, 0),
    "Γ": (-28, -14), "Δ": (-29, 0), "Ξ": (-16, 0), "Σ": (-23, 0),
    # phonetic letters and modifiers
    "ɐ": (-29, 22), "ɕ": (6, 0), "ɖ": (20, -22), "ɘ": (12, -6), "ɞ": (20, -13), "ɤ": (-60, -26),
    "ɬ": (0, -38), "ɳ": (-9, -30), "ɹ": (10, -9), "ɺ": (21, -9), "ɽ": (0, 21), "ʀ": (-9, -20),
    "ʁ": (-21, 0), "ʃ": (0, -40), "ʄ": (-17, 0), "ʈ": (-9, -12), "ʏ": (-60, -59), "ʒ": (-60, 0),
    "ʕ": (-21, -13), "ʝ": (0, -36), "ʢ": (-21, -13), "uni02E4": (0, -60), "uni02BC": (0, -52),
    "uni02D0": (-38, -43),
    # signs
    "uni2116": (0, -270), "dollar": (-20, 0), "Euro": (-20, 0), "sterling": (-20, 0),
    "zerosuperior": (-9, -9), "onesuperior": (-9, -9), "twosuperior": (-9, -9), "threesuperior": (-9, -9),
    "foursuperior": (-9, -9), "fivesuperior": (-9, -9), "sixsuperior": (-9, -9), "sevensuperior": (-9, -9),
    "eightsuperior": (-9, -9), "ninesuperior": (-9, -9),
}

# Common pairs of letters outside the references' range, moved to its nearer edge, no pair
# opened past 90 (a PDF reader takes more for a space): units on top of the kerning the pair has
# (common_kerning.py; the designer, 2026-12-26,
# proofs/2026-12/common-pairs-trial-2026-12-26.pdf). T O, O T, L O, L G, T G and D T stay as they
# stood: by the measure too tight, by eye right
BOLD_COMMON_PAIRS = {
    # ɔ ə ɛ after x k: further than in any reference (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
    "xɔ=": -108, "kə": -26, "xɛ=": -55, "kɛ": -50,
    # room after the caron of ť ľ, moved clear of its stem (BOLD_CARON_CLEAR)
    "ťb": 75, "ťh": 75, "ťk": 75, "ťl": 75, "ťħ=": 75, "ťł=": 80, "ťþ=": 75, "ť)=": 20, "ť}=": 20, "ť*=": 45,
    "ťì=": 30, "ťï=": 115, "ťī=": 95, "ťĩ=": 80, "ťĭ=": 130,
    "ľb": 115, "ľh": 115, "ľk": 115, "ľl": 115, "ľħ=": 110, "ľł=": 115, "ľþ=": 115, "ľš=": 20, "ľ”": 100,
    "ľ)=": 60, "ľ]=": 35, "ľ}=": 60, "ľ*=": 80, "ľ!=": 10, "ľ'=": 35,
    "ľì=": 70, "ľî=": 45, "ľï=": 150, "ľī=": 130, "ľĩ=": 120, "ľĭ=": 165,
    "Aa": -30, "Aq": -32, "At": -39, "Au": -20, "EX": -26, "EY": -43, "GY": -47,
    "KT": -110, "KV": -72, "KY": -63, "Kt": -27, "Kv": -75, "Ky": -64, "Na": -24,
    "Oz": 28, "Tf": 36, "Tr": -17, "Ts": -87, "Tu": 7, "Tw": -62, "Ty": 15, "Us": -27, "VS": -48,
    "VZ": -25, "Vm": -23, "Vr": -23, "Vs": -132, "Vz": -105, "YS": -30, "Yf": -28, "Ys": -75,
    "Yt": -60, "ZT": -63, "ZV": -30, "ZY": -30, "tx": -50, "tz": -44, "xs": -33, "xx": -27,
    "yg": -55, "yt": -22, "zw": -33,
    # judged again with the references' composites at their size, 2026-12-26
    # (common-pairs-trial-2-2026-12-26.pdf); Ľ its own glyph alone
    "Vj": -63, "71": 52, "Pi": -39, "Pj": -39, "Vi": -27, "Ľ’": 124,
    # letters beside signs, 2026-12-26 (sign-pairs-trial-2026-12-26.pdf)
    "K“": -98, "h”": -89, "„T": -90, "t”": -86, "R“": -62, "S“": -66, "k”": -64, "K”": -62, "’A": -58,
    "’d": -56, "9“": -55, "K)": -53, "i“": -51, "t“": -41, "j“": -47, "’G": -40, "0“": -45, "’3": -45,
    "X“": -44, "R?": -43, "„Y": -43, "8“": -40, "’O": -35, "0-": -28, "-s": -20, "ť”": 156,
    # leftover-pairs-word-space-trial-2026-12-26.pdf
    "6-": -32, "’S": -28,
    # all but touching (scripts/quality/nearest.py), quotes, accents, African letters, 2026-12-26
    # (near-touches-, quotes-accents-, opening-quotes- and opening-quotes-bold-italic-trial-2026-12-26.pdf)
    ")’": -70, "Ab": 18, "NM": 22, "Tv": 72, "UM": 28, "Vø": -45, "a’": -60, "c’": -45, "e’": -35, "fɔ": -50,
    "g’": -60, "ky": -42, "kɔ": -100, "m’": -60, "n’": -60, "o’": -60, "rɔ": -50, "s’": -35, "tɔ": -50,
    "u’": -35, "vɔ": -50, "xi": 28, "x’": -87, "yɔ": -50, "z’": -45, "Ƒo": -50, "δζ": 20, "δλ": 70, "ζζ": 17,
    "ζξ": 52, "χβ": 51, "χμ": 37, "χρ": 90, "Іл": 27, "Ім": 12, "Гм": 15, "Гу": 25, "Дг": 32, "Дл": 45,
    "Ду": 77, "Дх": 15, "Ил": 27, "Им": 13, "Кв": 20, "Лл": 27, "Лм": 13, "Мл": 27, "Нл": 27, "Нм": 12,
    "Пл": 22, "Ту": 15, "Хв": 17, "Хл": 25, "Хі": 12, "Цу": 52, "Чл": 15, "Чм": 12, "Шл": 20, "Щу": 50,
    "Ыл": 20, "Ым": 12, "Ял": 27, "Ям": 13, "ум": 37, "ух": 13, "уі": 20, "хв": 35, "хл": 42, "хі": 32,
    "іл": 20, "’,": -45, "’-": -60, "’?": -45, "’a": -40, "’f": -60, "’i": -30,
    "’j": -30, "’m": -30, "’p": -30, "’r": -30, "’s": -40, "’t": -30, "’u": -40, "’v": -60, "’y": -60,
    "’z": -40, "”,": -45, "”-": -60, "”?": -45, "Fǐ": 21, "Fỡ": 15, "Væ": -80, "Yằ": 15, "wǔ": 22, "wǖ": 22,
    "wǘ": 22, "wǚ": 22, "wǜ": 22, "wṳ": 22, "wṵ": 22, "wṷ": 22, "wṹ": 22, "wṻ": 22, "yǐ": 20, "yǔ": 27,
    "yǖ": 27, "yǘ": 27, "yǚ": 27, "yǜ": 27, "yḭ": 20, "yḯ": 20, "yṳ": 27, "yṵ": 27, "yṷ": 27, "yṹ": 27,
    "yṻ": 27, "έλ": 42, "ίλ": 43, "ίξ": 48,
    # the last quotes beside letters, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
    "r’": -20, "w’": -24, "‚a": -29, "‚z": -21, "„a": -29, "„z": -21,
    # brackets beside Cyrillic and Greek, the small yi beside itself, quotes beside the Latin letters
    # Cyrillic and Greek ones are drawn as, with those, 2026-12-27 (brackets-yi-latin-twins-trial-2026-12-27.pdf)
    "(д=": -93, "(ђ=": -64, "(ћ=": -64, "[д=": -82, "[ж=": -30, "[ц=": -50, "[щ=": -50, "[ґ=": -53, "[џ=": -53,
    "д)=": -66, "ц)=": -38, "щ)=": -38, "ґ)=": -45, "д]=": -52, "ж]=": -35, "ћ]=": -37, "џ]=": -56, "(Д=": -32,
    "Ж)=": -25, "К)=": -55, "Ћ]=": -41, "[σ=": -27, "δ)=": 83, "μ)=": -29, "δ]=": 113,
    "(Δ=": -92, "(Ξ=": -54, "(Ψ=": -34, "[Δ=": -117, "[Ξ=": -85, "Ξ)=": -69, "Δ]=": -65, "Ξ]=": -54, "її=": 24,
    "ïï=": 24, "ïї=": 24, "їï=": 24, "a”=": -62, "a’=": -62, "e”=": -81, "e’=": -81, "o”=": -79, "o’=": -79,
    "p”=": -71, "p’=": -71, "c”=": -80, "c’=": -80, "s”=": -43, "s’=": -43, "O”=": -46, "O’=": -46, "“A=": -95,
    "‘A=": -95, "„F=": -36, "‚F=": -36,
    # quotes beside capitals, Cyrillic and Greek, "=" a letter's shape alone, 2026-12-27
    # (quotes-capitals-greek-cyrillic-trial-2026-12-26.pdf)
    "“д=": -110, "‘д=": -110, "“л=": -63, "‘л=": -63, "“м=": 22, "‘м=": 22, "“љ=": -63,
    "‘љ=": -63, "„б=": -27, "‚б=": -27, "„д=": -22, "‚д=": -22, "„т=": -46, "‚т=": -46, "„ч=": -48, "‚ч=": -48,
    "„ђ=": -50, "‚ђ=": -50, "„ћ=": -50, "‚ћ=": -50, "в”=": -94, "в’=": -94, "г”=": -82, "г’=": -82,
    "д”=": -155, "д’=": -155, "ж”=": -110, "ж’=": -110, "з”=": -107, "з’=": -107, "и”=": -27, "и’=": -27,
    "й”=": -27, "й’=": -27, "к”=": -103, "к’=": -103, "л”=": -165, "л’=": -165, "м”=": -27, "м’=": -27,
    "н”=": -28, "н’=": -28, "п”=": -61, "п’=": -61, "т”=": -73, "т’=": -73, "ф”=": -80, "ф’=": -80, "ч”=": -27,
    "ч’=": -27, "ш”=": -28, "ш’=": -28, "ъ”=": -98, "ъ’=": -98, "ы”=": -27, "ы’=": -27, "ь”=": -97, "ь’=": -97,
    # Э э Є є in the capital C's build, 2026-12-27 (ie-iota-trial-3-2026-12-27.pdf)
    "э”=": -74, "Э-": -59, "э’=": -74, "є”=": -25, "є’=": -25, "„Є=": -156, "‚Є=": -156, "Э”=": -101, "Э’=": -101,
    "Э)=": -50, "Э]=": -54,
    "ю”=": -79, "ю’=": -79, "ђ”=": -90, "ђ’=": -90,
    "ћ”=": -145, "ћ’=": -145, "љ”=": -97, "љ’=": -97, "њ”=": -103, "њ’=": -103, "џ”=": -27, "џ’=": -27,
    "“У=": -27, "‘У=": -27, "“Ч=": -36, "‘Ч=": -36, "„У=": -121, "‚У=": -121,
    "„Ф=": -22, "‚Ф=": -22, "„Ч=": -37, "‚Ч=": -37, "Б”=": 43,
    "Б’=": 43, "Д”=": -62, "Д’=": -62, "З”=": 23, "З’=": 23, "Й”=": 40, "Й’=": 40, "Л”=": -68, "Л’=": -68,
    "У”=": 33, "У’=": 33, "Ф”=": -49, "Ф’=": -49, "Ш”=": 35, "Ш’=": 35, "Щ”=": 28, "Щ’=": 28, "Ъ”=": -62,
    "Ъ’=": -62, "Ь”=": -62, "Ь’=": -62, "Ю”=": -45, "Ю’=": -45, "Ї”=": 42, "Ї’=": 42,
    "Ђ”=": -102, "Ђ’=": -102, "Ћ”=": -71, "Ћ’=": -71, "Љ”=": -62, "Љ’=": -62,
    "Њ”=": -63, "Њ’=": -63, "Џ”=": 37, "Џ’=": 37, "“ς=": -35, "‘ς=": -35, "„γ=": -74, "‚γ=": -74, "„δ=": -69,
    "‚δ=": -69, "„θ=": -79, "‚θ=": -79, "„λ=": -51, "‚λ=": -51, "„π=": -71, "‚π=": -71, "„ρ=": -26, "‚ρ=": -26,
    "„σ=": -27, "‚σ=": -27, "„φ=": -48, "‚φ=": -48, "„ω=": -52, "‚ω=": -52, "α”=": -71, "α’=": -71, "γ”=": -31,
    "γ’=": -31, "θ”=": -52, "θ’=": -52, "λ”=": -25, "λ’=": -25, "μ”=": -99, "μ’=": -99, "ρ”=": -105,
    "ρ’=": -105, "σ”=": -120, "σ’=": -120, "φ”=": -124, "φ’=": -124, "χ”=": -343, "χ’=": -343, "ω”=": -128,
    "ω’=": -128, "η»=": -47, "η›=": -47, "χ»=": -43, "χ›=": -43, "“Ξ=": -54, "‘Ξ=": -54, "„Δ=": -21,
    "‚Δ=": -21, "„Ψ=": -174, "‚Ψ=": -174, "«Ψ=": -87, "‹Ψ=": -87, "Θ”=": -45, "Θ’=": -45, "Ψ”=": 33, "Ψ’=": 33,
    "Ψ»=": -47, "Ψ›=": -47, "“E=": -40, "‘E=": -40, "“F=": -151, "‘F=": -151, "„C=": -156, "‚C=": -156, "„G=": -39,
    "‚G=": -39, "„O=": -24, "‚O=": -24, "„Q=": -25, "‚Q=": -25, "A”=": -21, "A’=": -21, "H”=": 48, "H’=": 48,
    "I”=": 42, "I’=": 42, "M”=": 48, "M’=": 48, "N”=": 47, "N’=": 47, "U”=": 56, "U’=": 56, "“Б=": -42,
    "‘Б=": -42, "“Г=": -42, "‘Г=": -42, "“П=": -42, "‘П=": -42, "И”=": 48, "И’=": 48, "Ч”=": 48, "Ч’=": 48,
    "Ы”=": 48, "Ы’=": 48, "Я”=": 48, "Я’=": 48,
    # figures side by side, 2026-12-27 (figure-pairs-trial-2026-12-27.pdf)
    "00": 30, "04": 20, "12": 30, "34": 30, "40": 15, "42": 20, "44": 70, "50": 30, "54": 55, "64": 25,
    "77": 40, "84": 35, "85": 20, "88": 15, "90": 10,
    # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
    # recheck-trial, 2026-12-27 (the designer): Ƙ, ł, Ŋ U
    "ƘA": 125, "ƘI": 94, "ƘÆ": 140, "łn": 30, "łp": 46, "łu": 55, "ły": 64, "Gł": 60, "ŊU=": 41,
    # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
    "ДД": 24, "ДМ": 46, "УМ": 30, "ΝΜ": 57, "ΝΧ": 24, "ΨΜ": 53, "ΨΧ": 51, "Sł": 36, "Ƙa": 60, "Ƙf": 103, "Ƙg": 92,
    "Ƙi": 113, "Ƙm": 113, "Ƙr": 113, "Ƙs": 70, "Ƙz": 85,
    # ł's stroke all but on L's serif, to the references' nearest edge (the designer, 2026-12-28)
    "Łł": 80,
}
# the right side BOLD_LOWER_SIDES closed with them: what was kerned after it stays
BOLD_COMMON_MOVED = {"N": -22}
