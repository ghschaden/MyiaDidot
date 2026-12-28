"""The Regular's derived letters: recipes, their spacing and the numbers
they are written in (derive.py). Every style takes them unless it
replaces an entry.

Data only: derive imports every name from here and re-exports it, so
that derive.NAME goes on working. This module imports only other data
modules, italic_geometry and the standard library
(tests/test_data_modules.py).
"""


from recipe_bands import (
    ESH_CURL,
    didot_c_hook,
    didot_double_bar_pieces,
    didot_esh_curl_pieces,
    didot_feng_trill_pieces,
    didot_fishhook_top,
    didot_foot_curl_pieces,
    didot_omega_cap,
    didot_palatal_poly,
    didot_retroflex_poly,
    didot_ring_curl_pieces,
    didot_s_cross_curl_pieces,
    didot_s_curl_pieces,
    didot_smooth_curl_pieces,
    didot_turned_y_belt_pieces,
    foot_curl,
    hook_swash,
    hooked_q,
    hwair_recipes,
    last_b_recipes,
    latin_gamma,
    mark_recipes,
    modifier_tone_geometric,
    old_letter_recipes,
    open_eight_pieces,
    palatal_tail,
    q_tail,
    rams_horn,
    retroflex_tail,
    spacing_mod_geometric,
    swash_cap_recipes,
    welsh_recipes,
)

BIG = 10000
# parts of f and ȷ used as hooks by "attach"
F_TOP = (-BIG, 1000, BIG, BIG)
F_HOOK = (-BIG, 1100, BIG, BIG)
J_TAIL = (-BIG, -BIG, BIG, 100)


def topbar_beak(end, top, t, inward, k=1.0):
    """ƃ ƌ Ƽ: the serif hanging from the free end of a top bar (Charis and
    Libertinus have one), б.sc's beak: from the bar's top corner at x end
    down to a tip 153 below and 79 in, back into the bar's underside (top
    - t) 286 in; inward -1 when the bar ends on the right, 1 on the left;
    k scales it (1.34: Б's, 206 deep, 380 long) (the designer, 2026-12-21)"""
    s = inward * k
    return ("poly", [(end, top),
                     ((end + 30 * s, top - 143 * k), (end + 56 * s, top - 194 * k), (end + 79 * s, top - 153 * k)),
                     ((end + 110 * s, top - 96 * k), (end + 161 * s, top - t), (end + 286 * s, top - t)),
                     (end + 286 * s, top)], (0, 0), (1, 1, 0, 0))


def lari(bar, width=1446, cut=834):
    """₾ (2026-12-03, to the references' form: Charis, Noto Serif and Noto
    Serif Georgian agree): C, its top arm curling over to the right, its
    bowl's bottom run on at its extreme into L's foot (the hairline flat on
    the baseline, the serif rising at its end), two uprights bar thick
    crossing the arm; the foot also runs left under the bowl to 330 (B,
    chosen 2026-12-03 over A, the foot from the bowl's extreme only: as the
    references run it), the flat of L's foot (650-820, flat in every
    style's L) drawn out. C and L brought down onto the baseline (no
    overshoot under a flat foot) and set as C is spaced (20 in from the
    undo frame). The Bold and the Bold Italic make it again on their own C
    and L, their bars at their weight (data_bold.py, data_bold_italic.py):
    emboldened whole, a bar thickened where it left the arm (the Bold's 76
    below, 95 above) and the Bold Italic's stood 10 off its line. width: the
    advance (C's 1446 here; the others' set so the sign stands as their C:
    their own C's width, or where their ₾ reaches further than C, enough to
    keep C's side bearings in sum). cut: C's lowest point, where its bowl
    runs into L's foot (the Bold's C is wider: there the Regular's 834 fell
    on the bowl's rise, a 3.5-degree kink)."""
    big = 10000
    sy = 1462 / 1490  # C (-28 to 1462) and L's foot scaled about the top onto the baseline
    return ("c", [], [("C", [(-big, -big, big, big), (cut, -big, big, 712)], (cut, 1462), (1, sy, cut - 20, 1462)),
                      ("L", (820, -big, big, 712), (820, 0), (1, sy, cut - 20, 0)),
                      ("line", ((726, 760), (726, 1560), bar), (0, 0), (1, 1, 0, 0)),
                      ("line", ((902, 760), (902, 1560), bar), (0, 0), (1, 1, 0, 0)),
                      ("L", (650, -big, 820, 300), (650, 0), ((cut - 344) / 170, sy, 330, 0))], width)

# (character, operation, source, band) -- band only for turn/flip
SHEKEL_ARCH = [(100, 0), (100, 895), ((100, 1206), (273, 1450), (494, 1450)), ((715, 1450), (888, 1206), (888, 895)),
               (888, 350), (724, 350), (724, 895), ((724, 1179), (623, 1402), (494, 1402)),
               ((365, 1402), (264, 1179), (264, 895)), (264, 0)]

RECIPES = [
    # same shape as an existing letter
    # ɑ: d's bowl and stem, the ascender cut at the x-height (the bowl's
    # overshoot kept), as in Charis; an alias of α was the same letter
    # a in IPA text (locl, language IPPH): the two-storey a, which the
    # italics' own a is not (make_italic.py: the roman's, sloped)
    ("a.ipa", "alias", "a", None),
    ("ɑ", "attach", "d", ("x", [(600, 884, BIG, BIG), (-BIG, 1000, BIG, BIG)], [])),
    # (ɛ drawn by hand 2026-12-06, scripts/regular_open_e_lc.py: on c, as Ɛ
    # on C; an alias of ε kept ε's horizontal stress)
    ("ɣ", *latin_gamma(((28, 464, 836, 884), (650, 932, 836, 884)),
                       (((145, 836), (477, -18)), ((322, 836), (559, 226))), (((779, 836), (559, 226)), ((830, 836), (521, -18))),
                       980, (676, -262), (506, -500), (348, -290), (110, 48, 48), dx=12)),
    # ɸ: not the open Greek φ of this font, but o with a stem through it
    # (as in Charis): the top serif of l, the foot of q's descender
    # 2026-12-08: the serifs the same on both sides of the stem: l's top flag
    # (142 long) mirrored onto the right, q's foot arms (206 and 142 long)
    # both made 174, the left arm scaled and mirrored (stem centres 302, 848)
    ("ɸ", "attach", "o", ("x", [], [("rect", (438, -560, 602, 1400), (0, 0), (1, 1, 0, 0)),
                                     ("l", (-BIG, 1300, BIG, BIG), (0, 0), (1, 1, 218, 0)),
                                     ("l", (-BIG, 1300, BIG, BIG), (302, 0), (-1, 1, 520, 0)),
                                     ("q", (-BIG, -BIG, 848, -540), (848, 0), (0.8447, 1, 520, 0)),
                                     ("q", (-BIG, -BIG, 848, -540), (848, 0), (-0.8447, 1, 520, 0))])),
    ("ɩ", "alias", "iota", None),
    ("ꞵ", "alias", "beta", None),
    ("ꭓ", "alias", "chi", None),
    ("ꞷ", "alias", "omega", None),
    ("һ", "alias", "h", None),
    ("Ү", "alias", "Y", None),
    ("Ɪ", "alias", "I", None),
    # IPA small capitals at the x-height, weighted as the lowercase beside them
    # (Charis 0.98-1.00 of it); the small caps' height stood above the line.
    # Their weight goes by straight stems, i.sc to n: the italics' small caps
    # have heavier stems for their rounds than the lowercase has
    ("ɢ", "enlarge", "g.sc", ("o.sc", "o", -20, 884, "o.sc", "o")),  # round, the foot on the line
    ("ɪ", "enlarge", "i.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ʟ", "enlarge", "l.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ɴ", "enlarge", "n.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ʀ", "enlarge", "r.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ʏ", "enlarge", "y.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ʙ", "enlarge", "b.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ʜ", "enlarge", "h.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    # ᴅ ɶ: as aliases of d.sc oe.sc they stood at the small caps' height
    # (1040), a size above ɪ ʙ ʀ (2026-11-09); ɶ's round side overshoots as o
    ("ᴅ", "enlarge", "d.sc", ("o.sc", "o", 0, 884, "i.sc", "n")),
    ("ɶ", "enlarge", "oe.sc", ("o.sc", "o", -20, 904, "i.sc", "n")),
    ("ʁ", "flip", "r.sc", "s"),
    # turned
    ("ɐ", "turn", "a", "x"),
    ("ǝ", "turn", "e", "x"),
    ("ə", "alias", "ǝ", None),
    ("ә", "alias", "ǝ", None),
    # u with q's descender (and its foot serif) under the last stem
    ("ɥ", "attach", "u", ("x", [(946, -BIG, BIG, 60)],
                          [("q", (-BIG, -BIG, BIG, -100), (0, 0), (1, 1, 16, 0)),
                           ("rect", (782, -120, 946, 100), (0, 0), (1, 1, 0, 0))])),
    ("ɯ", "twin", "u", 600),
    # ɹ: r turned, as in the italics, Charis and Libertinus (
    # 2026-11-05: the Didot terminal drawn here before looked very unlike r's)
    ("ɹ", "turn", "r", "x"),
    ("ʌ", "turn", "v", "x"),
    ("ʍ", "turn", "w", "x"),
    ("ʎ", "turn", "y", "x"),
    ("ɒ", "turn", "ɑ", "x"),  # turned alpha
    ("Ʌ", "turn", "V", "c"),
    ("Ɐ", "turn", "A", "c"),
    ("Ɯ", "twin", "U", 1000),
    ("⅄", "turn", "Y", "c"),
    ("ɔ", "turn", "c", "x"),  # not mirrored: the ball low, as Charis and Libertinus
    ("ʞ", "turn", "k", "x"),
    ("Ʞ", "turn", "K", "c"),
    # mirrored
    ("Ɔ", "mirror", "C", None),
    ("Ǝ", "mirror", "E", None),
    ("ɘ", "mirror", "e", None),
    ("Ƨ", "mirror", "S", None),  # tone two (2026-12-21)
    ("ƨ", "mirror", "s", None),
    ("ɜ", "mirror", "ɛ", None),
    # glottal stops and clicks
    # ʔ: the ?'s head on ı's stem and foot serif (derive.glottal_stem;
    # was the ? without its dot, 2026-11-24, on Old Standard's ?): the
    # head lifted to O's top (its round top overshooting the cap height as
    # O's: Old Standard's ? stops 36 under the cap height), cut at 904 (840
    # on the ?), the stem straight from 560, centred at 500
    ("ʔ", "glottal", "question", (904, 560, 500, "dotlessi", None, 1462)),
    ("Ɂ", "alias", "ʔ", None),
    ("ʕ", "mirror", "ʔ", None),
    # the clicks stand on the baseline (| itself descends); ǁ's bars closer than two |
    ("ǀ", "attach", "bar", ("x", [(-BIG, -BIG, BIG, 0)], [])),
    ("ǁ", "attach", "bar", ("x", [(-BIG, -BIG, BIG, 0)],
                            [("bar", (-BIG, 0, BIG, BIG), (0, 0), (1, 1, 230, 0))])),
    ("ǃ", "alias", "exclam", None),
    # with a bar (band, y or None for the band's bar height, which stems)
    ("Ɨ", "bar", "I", ("c",)),
    ("ɨ", "bar", "i", ("x",)),
    ("Ʉ", "bar", "U", ("c",)),
    ("ʉ", "bar", "u", ("x",)),
    ("Ƚ", "bar", "L", ("c",)),
    ("ƚ", "bar", "l", ("x",)),
    # Ⱡ: two bars astride Ƚ's one; ⱡ: the lower at ƚ's, as Charis and Libertinus
    ("Ⱡ", "bar", "L", ("c", (636, 856))),
    ("ⱡ", "bar", "l", ("x", (442, 642))),
    # Ɏ across both arms above the fork, ɏ across both arms at the bar height
    ("Ɏ", "bar", "Y", ("c", 860, "all")),
    ("ɏ", "bar", "y", ("x", None, "all")),
    # Ƶ ƶ ƻ: a bar across the diagonal, as Charis and Libertinus (2026-12-21)
    ("Ƶ", "bar", "Z", ("c",)),
    ("ƶ", "bar", "z", ("x",)),
    ("ƻ", "bar", "two", ("c", 624)),  # 0.43 of the figure, as Charis and Libertinus
    ("Ɉ", "bar", "J", ("c",)),
    ("ɉ", "bar", "j", ("x", None, "all", (190, 190))),
    # (the bar op stops at the ink, which for ȷ ends at the stem: drawn across)
    ("ɟ", "lines", "uni0237", ("x", 56, [(70, 414, 570, 470)])),
    ("Ɍ", "bar", "R", ("c", 360, "first")),
    ("ɍ", "bar", "r", ("x", None, "first")),
    ("Ᵽ", "bar", "P", ("c", 360)),
    # the drawn bars as recipes (2026-12-20, the designer: one construction
    # for the italics, where Old Standard's stood 70-78 thick): the
    # Regular's own are kept as drawn; these numbers reproduce them
    # (overhangs past the stems as drawn), for the styles that make them
    ("Ð", "bar", "D", ("c", 745, "first", (210, 287))),
    ("Ħ", "bar", "H", ("c", 1063, "all", (218, 218))),
    ("Ŧ", "bar", "T", ("c", 745, "all", (276, 276))),
    ("ħ", "bar", "h", ("x", 1132, "first", (166, 468))),
    ("đ", "bar", "d", ("x", 1132, "last", (466, 168))),
    # Ƀ across the stem below the bowls' waist, as Ɍ (Libertinus 375);
    # ƀ across the ascender at ħ's bar (1132)
    ("Ƀ", "bar", "B", ("c", 360, "first")),
    ("ƀ", "bar", "b", ("x", 1132, "first")),
    # Ȣ ȣ (2026-12-20, the designer's A4): 8 and the old-style 8, the top cut
    # open, round-ended drops hanging into the gap (recipe_bands.OU); measured
    # on them as recipe_bands.open_eight_measure reads them (undo frame):
    # measure again if they change. The other styles measure their own
    ("Ȣ", "attach", "eight", ("x", *open_eight_pieces([
        (1, (791.2, 1398.1, -0.4977), (752.9, 1320.0, -0.9016)),
        (-1, (319.8, 1388.9, 0.5761), (347.3, 1340.5, 0.7338))],
        66.6, "eight", 1450, 1.0082))),
    ("ȣ", "attach", "eightoldstyle", ("x", *open_eight_pieces([
        (1, (655.4, 1203.0, -0.6633), (612.1, 1138.5, -1.203)),
        (-1, (250.6, 1202.3, 0.6621), (278.6, 1160.6, 0.9521))],
        58.2, "eightoldstyle", 1260, 0.9945))),
    # ᵽ: across the bowl at the bar height, as Charis and Noto (2026-11-27,
    # T12; it crossed the descender at -290)
    ("ᵽ", "bar", "p", ("x", None, "all", (120, 100))),
    ("Ǥ", "bar", "G", ("c", 260, "last")),
    # ǥ: the bar across the whole lower loop at its middle, standing out on
    # both sides, as in Charis, EB Garamond, Noto and Libertinus (across
    # its right side only, it was easy to miss)
    ("ǥ", "bar", "g", ("x", -340, "all", (45, 55))),
    ("Ғ", "bar", "uni0413", ("c", None, "first")),
    ("ғ", "bar", "uni0433", ("x", None, "first")),
    ("Ұ", "bar", "uni04AE", ("c", 360)),
    ("Ө", "bar", "O", ("c", 717, "inside")),
    ("ө", "bar", "o", ("x", None, "inside")),
    ("Ɵ", "alias", "Ө", None),
    ("ɵ", "alias", "ө", None),
    ("Ꟈ", "bar", "D", ("c", None, "first")),
    ("ꟈ", "bar", "d", ("x", None, "last")),
    ("ʡ", "bar", "ʔ", ("x", 300)),
    ("ʢ", "bar", "ʕ", ("x", 300)),
    # with a slash (band, 'box', x and y of both ends) or ('short', ...)
    ("Ⱥ", "slash", "A", ("c", "box", 0.2, -80, 0.85, 1542)),
    ("ⱥ", "slash", "a", ("x", "box", 0.1, -80, 0.9, 980)),
    ("Ȼ", "slash", "C", ("c", "box", 0.25, -120, 0.8, 1580)),
    ("ȼ", "slash", "c", ("x", "box", 0.2, -100, 0.8, 1000)),
    # Ɇ ɇ: from under the baseline on the left up through the arms, as Charis and Libertinus
    ("Ɇ", "slash", "E", ("c", "box", -0.03, -120, 0.75, 1580)),
    ("ɇ", "slash", "e", ("x", "box", 0.1, -100, 0.9, 1000)),
    # ¢: c and a vertical bar (60, as $'s; at 0.58 of the ink, as Charis and
    # Libertinus, 0.53-0.63), on $'s advance
    # (2026-12-06; drawn whole until then, the Bold's ¢ kept the old
    # emboldened c when the Bold c was drawn)
    ("¢", "slash", "c", ("x", "level", 0.58, -200, 0.58, 1100, 60, {"advance": "dollar"})),  # the bar heavier in the Bold by its hairlines
    ("Ⱦ", "slash", "T", ("c", "box", 0.25, -80, 0.791, 1560)),
    ("ⱦ", "slash", "t", ("x", "box", 0.05, -80, 0.95, 960)),
    ("ƛ", "slash", "lambda", ("x", "short", 1150, 560, 30, "first")),
    # with a middle tilde
    ("ɫ", "midtilde", "l", ("x",)),
    ("Ɫ", "midtilde", "L", ("c", 717, "first")),
    ("ᵬ", "midtilde", "b", ("x", "asc")),
    ("ᵭ", "midtilde", "d", ("x", "asc")),
    ("ᵮ", "midtilde", "f", ("x",)),
    ("ᵯ", "midtilde", "m", ("x",)),
    ("ᵰ", "midtilde", "n", ("x",)),
    ("ᵱ", "midtilde", "p", ("x", "desc")),
    ("ᵲ", "midtilde", "r", ("x",)),
    ("ᵴ", "midtilde", "s", ("x",)),
    ("ᵵ", "midtilde", "t", ("x", None, None, None, 40)),
    ("ᵶ", "midtilde", "z", ("x",)),
    # Cyrillic with a descender: the tail of Ц under the right stem
    ("Ң", "tail", "uni041D", ("c", "stem")),
    ("ң", "tail", "uni043D", ("x", "stem")),
    ("Ҷ", "tail", "uni0427", ("c", "stem")),
    ("ҷ", "tail", "uni0447", ("x", "stem")),
    ("Қ", "tail", "uni041A", ("c", "foot")),
    ("қ", "tail", "uni043A", ("x", "foot")),
    ("Җ", "tail", "uni0416", ("c", "foot")),
    ("җ", "tail", "uni0436", ("x", "foot")),
    ("Ҳ", "tail", "uni0425", ("c", "foot")),
    ("ҳ", "tail", "uni0445", ("x", "foot")),
    # the Latin letters with a descender (Latin Extended-C, Uyghur, Abkhaz), as Ң Қ
    ("Ⱨ", "tail", "H", ("c", "stem")),
    ("ⱨ", "tail", "h", ("x", "stem")),
    ("Ⱪ", "tail", "K", ("c", "foot")),
    ("ⱪ", "tail", "k", ("x", "foot")),
    ("Ⱬ", "tail", "Z", ("c", "foot")),
    ("ⱬ", "tail", "z", ("x", "foot")),
    # z with hook, s and z with swash tail, q with hook tail (2026-12-22): recipe_bands.HOOK_SWASH,
    # set on the saved letters, which stand 20 left of the recipes' (respace)
    *((ch, "attach", base, hook_swash("Regular", ch, 20, 40)) for ch, base in (("Ȥ", "Z"), ("ȥ", "z"), ("ȿ", "s"), ("ɀ", "z"))),
    ("ɋ", "attach", "q", ("x", *q_tail(766, 930, None, 48, 420, rsb=-105))),
    ("Ɋ", "hookcap", "q", hooked_q("Regular", "O", 100, -107)),
    # S and Z with swash tail, M with hook, n with long right leg, Latin delta (2026-12-22)
    *((ch, *recipe) for ch, recipe in swash_cap_recipes("Regular").items() if not ch.endswith(".sc")),
    ("ẟ", "alias", "δ", None),
    ("Һ", "turn", "uni0427", "c"),
    ("ү", "descend", "v", ("x", "p")),
    ("ұ", "bar", "ү", ("x", -200)),
    # capital schwa: the turned e at capital size and weight
    ("Ә", "enlarge", "ǝ", ("o", "O", {"earlier": True})),
    ("Ə", "alias", "Ә", None),
    # Serbian and Macedonian (locl SRB, MKD): б with its ascender leaning
    # back, ∂ set upright; the others differ only in the italic
    # (data_italic.ITALIC_RECIPES) and are the plain letters here
    ("б.loclSRB", "upright", "partialdiff", (13, "uni0431")),
    ("г.loclSRB", "alias", "uni0433", None),
    ("д.loclSRB", "alias", "uni0434", None),
    ("п.loclSRB", "alias", "uni043F", None),
    ("т.loclSRB", "alias", "uni0442", None),
    ("ѓ.loclSRB", "alias", "uni0453", None),
    # Bulgarian (locl BGR): the lowercase that follows handwriting, letters
    # of Latin shape: д ɡ, и u, к k, л ʌ, п n, т m, ш ɯ, ц щ with Ц's tail
    # (з stays: Bulgarian typographers differ on it)
    # (й ѝ are и with their mark, in the features); the italic keeps its
    # own (data_italic.ITALIC_RECIPES)
    ("д.loclBGR", "alias", "uni0261", None),
    ("и.loclBGR", "alias", "u", None),
    ("к.loclBGR", "alias", "k", None),
    ("л.loclBGR", "alias", "uni028C", None),
    ("п.loclBGR", "alias", "n", None),
    ("т.loclBGR", "alias", "m", None),
    ("ц.loclBGR", "tail", "u", ("x", "stem")),
    ("ш.loclBGR", "alias", "uni026F", None),
    ("щ.loclBGR", "tail", "uni026F", ("x", "stem")),
    # ... and with Theano's swash under them, for hist (scripts/tse_spur.py)
    ("ц.loclBGR.hist", "tail", "u", ("xh", "stem")),
    ("щ.loclBGR.hist", "tail", "uni026F", ("xh", "stem")),
    # ... with ascenders: the stem (ж's middle one) up to l's top, its
    # serif cut; ъ's arm raised with it to the top, as b's serif runs out
    ("ь.loclBGR", "attach", "uni044C", ("x", [(-BIG, 760, BIG, BIG)],
                                         [("l", (-BIG, 700, BIG, BIG), (0, 0), (1, 1, 6, 0))])),
    ("ю.loclBGR", "attach", "uni044E", ("x", [(-BIG, 760, 560, BIG)],
                                         [("l", (-BIG, 700, BIG, BIG), (0, 0), (1, 1, 6, 0))])),
    ("ж.loclBGR", "attach", "uni0436", ("x", [(430, 760, 960, BIG)],
                                         [("l", (-BIG, 700, BIG, BIG), (0, 0), (1, 1, 415, 0))])),
    ("ъ.loclBGR", "attach", "uni044A", ("x", [(-BIG, 540, 394, BIG), (-BIG, 760, BIG, BIG)],
                                         [("l", (-BIG, 500, BIG, 1170), (0, 0), (1, 1, 194, 0)),
                                          ("uni044A", (-BIG, 540, 558, BIG), (0, 0), (1, 1, 0, 612))])),
    # в: b with a round loop above (2026-12-17, the designer: variant C of
    # proofs/2026-12/bulgarian-ve-variants-2026-12-17.pdf; was β's loop
    # grafted on: a heavy shoulder, a notch at the waist). The loop one
    # stroke: rising from the stem's middle (302) at 1171, turned clockwise
    # on an ellipse (270, 299), thick as the stem up and down, hairline
    # across, all the way round to its floor at 868 (top 1494, b's
    # ascender). The loop's floor and the bowl's top leave the stem at one
    # point, as B's bowls do: one hairline 840-896 from the stem to the
    # top of the bowl's inner curve (630, 840), its underside running on
    # into that curve level, its top the loop's inner floor (896): both
    # meet it tangent, without a kink; b's arch and its root cut away (from
    # 440, where the stem's edge is straight, to 630), the lower counter's
    # left wall the stem.
    ("в.loclBGR", "attach", "b", ("x", [(-BIG, 1171, BIG, BIG), (384, 440, 630, 1171)],
                                  [("curl", {"at": ("pt", 302, 1171, 164), "dir": 90, "turn": "cw",
                                             "r": (270, 299), "sweep": 270, "ball": "end", "t": (164, 48)},
                                    (0, 0), (1, 1, 0, 0)),
                                   ("line", ((300, 868), (630, 868), 56), (0, 0), (1, 1, 0, 0))])),
    # г: the cursive г, set upright, is s mirrored (ƨ)
    ("г.loclBGR", "mirror", "s", None),
    # hooks from the font: (band, kind, stem, cut, removed left/right of it)
    ("ɓ", "hook", "b", ("x", "up-right", "first", 1000, 300, 0)),
    ("ɗ", "hook", "d", ("x", "up-right", "last", 1000, 300, 0)),
    ("ƙ", "hook", "k", ("x", "up-right", "first", 1000, 300, 0)),
    ("ɦ", "hook", "h", ("x", "up-right", "first", 1000, 300, 0)),
    ("ƭ", "hook", "t", ("x", "up-right", "first", 900, 300, 0)),
    # Ɓ Ɗ keep their stem (the top bar meets it); only the serif goes
    ("Ɓ", "hook", "B", ("c", "up-left", "first", 1100, 300, -208)),
    ("Ɗ", "hook", "D", ("c", "up-left", "first", 1100, 300, -208)),
    ("ɲ", "hook", "n", ("x", "down-left", "first", 48, 160, 160)),
    ("ɱ", "hook", "m", ("x", "down-left", "last", 48, 160, 160)),
    ("Ƒ", "hook", "F", ("c", "down-left", "first", 52, 200, 200)),
    ("ʈ", "hook", "t", ("x", "down-right", "first", 290, 20, 400)),
    # Ʈ (2026-12-12): unified with Ɽ on the Didot retroflex hook
    ("Ʈ", "hook", "T", ("c", "down-right", "first", 52, 200, 200)),
    ("ɖ", "hook", "d", ("x", "down-right", "last", 48, 0, 200)),
    ("Ɖ", "alias", "Eth", None),
    ("ɭ", "hook", "l", ("x", "down-right", "first", 48, 160, 160)),
    ("ɳ", "hook", "n", ("x", "down-right", "last", 48, 160, 160)),
    ("ɽ", "hook", "r", ("x", "down-right", "first", 48, 160, 160)),
    ("Ɽ", "hook", "R", ("c", "down-right", "first", 52, 200, 200)),
    # capitals of lowercase-only shapes: enlarged to capital weight
    # (Ɛ drawn by hand 2026-12-06, scripts/regular_open_e.py: enlarged from
    # ε it kept ε's horizontal stress, a 9-unit side)
    # Ɑ: the bowl of O against the right stem of H, as in Charis
    # Ɑ: the bowl of O, a little lower than the cap height so its hairlines
    # run into the side of H's right stem below the serifs, as in Charis
    ("Ɑ", "attach", "space", ("c", [],
                              [("O", (-BIG, -BIG, 1110, BIG), (0, -28), (1, 0.93, 0, 10)),
                               ("H", (1098, -BIG, BIG, BIG), (1098, 0), (1, 1, 1060, 0))], 1542)),
    # db and qp digraphs, hwair, half h, turned capital alpha (2026-12-22)
    *((ch, *recipe) for ch, recipe in hwair_recipes("Regular").items() if not ch.endswith(".sc")),
    ("Ɒ", "turn", "Ɑ", "c"),
    # yogh, wynn, tailless phi, e with notch, turned r with tail (2026-12-22)
    *((ch, *recipe) for ch, recipe in old_letter_recipes("Regular").items() if not ch.endswith(".sc")),
    ("ⱹ", "turn", "ɽ", "x"),
    # Ɩ (and ɩ.sc below) drawn in the uprights since 2026-12-27, an even stem for the club
    ("Ɩ", "enlarge", "ɩ", ("o", "O", {"earlier": True, "thick": 37, "top": 1462})),
    ("Ꞷ", "stretch", "ꞷ", ("o", "O")),
    # ɂ: ʔ scaled to the x-height (as o from O), seated on ı's stem and
    # serif (derive.glottal_stem: cut on the ?'s stroke above ʔ's own neck,
    # whose nodes scaled lie at 540; ʔ's stem top and centre scaled)
    ("ɂ", "glottal", "ʔ", (550, 328, 323, "dotlessi", None, None, ("O", "o"))),
    ("Ʃ", "alias", "Sigma", None),
    # esh, ezh
    ("ʃ", "esh", "f", ("x", "uni0237")),
    # (band, end of the diagonal, bottom of the bowl, its right edge): the
    # bowl below the baseline and as wide as the bar, as in Charis
    ("Ʒ", "ezh", "Z", ("c", 680, -270, 1290)),
    ("ʒ", "ezh", "z", ("x", 450, -438, 860)),
    ("ƹ", "mirror", "ʒ", None),
    ("Ƹ", "mirror", "Ʒ", None),
    # script g, upsilon, gamma, turned m with long leg
    # ɡ: q's descender (and its foot) replaced by a tail sweeping down and
    # round to the left as wide as the bowl, into a ball under its left side
    ("ɡ", "curl", "q", ("x", [(500, -BIG, BIG, -90)],
                        {"at": ("y", -100, "last"), "dir": 270, "turn": "cw", "r": (290, 440),
                         "sweep": 165, "ball": None, "t": (164, 52)})),
    ("ɠ", "hook", "ɡ", ("x", "up-right", "last", 800, 0, 200)),
    ("Ʊ", "turn", "Omega", "c"),
    ("ʊ", "enlarge", "Ʊ", ("O", "o")),
    ("Ɣ", "enlarge", "ɣ", ("o", "O", -500, 1434, {"top": 1434})),  # the loop below the baseline, as in Charis
    ("ɰ", "twin", "u", (600, "uni0265")),  # u and ɥ: the last stem descends
    # modifier letters: the letters at the size of the superior figures
    ("ʰ", "superior", "h", None),
    ("ʲ", "superior", "j", None),
    ("ʷ", "superior", "w", None),
    ("ʸ", "superior", "y", None),
    ("ˡ", "superior", "l", None),
    ("ˠ", "superior", "ɣ", None),
    ("ᵃ", "superior", "a", None),
    ("ᵉ", "superior", "e", None),
    ("ᵒ", "superior", "o", None),
    ("ᵘ", "superior", "u", None),
    ("ⁱ", "superior", "i", None),
    ("ⁿ", "superior", "n", None),
    ("ᵍ", "superior", "ɡ", None),
    ("ᶻ", "superior", "z", None),
    ("ᶿ", "superior", "theta", None),
    # ˀ from ʔ, as ˁ from ʕ (from ɂ until 2026-11-24 it stood at the
    # x-height superiors' 1149 where ˁ reaches 1469; Charis has them alike)
    ("ˀ", "superior", "ʔ", None),
    ("ˁ", "superior", "ʕ", None),
    ("ᵋ", "superior", "ɛ", None),
    ("ᵓ", "superior", "ɔ", None),
    ("ᶤ", "superior", "ɨ", None),
    ("ᶶ", "superior", "ʉ", None),
    # Phase 11 (2026-12-17): the rest of Charis's modifier letters on Myia's own letters
    ("ʱ", "superior", "ɦ", None),
    ("ʳ", "superior", "r", None),
    ("ʴ", "superior", "ɹ", None),
    ("ʵ", "superior", "ɻ", None),
    ("ʶ", "superior", "ʁ", None),
    ("ˢ", "superior", "s", None),
    ("ˣ", "superior", "x", None),
    ("ˤ", "superior", "ʕ", None),
    ("ᵄ", "superior", "ɐ", None),
    ("ᵅ", "superior", "ɑ", None),
    ("ᵇ", "superior", "b", None),
    ("ᵈ", "superior", "d", None),
    ("ᵊ", "superior", "ə", None),
    ("ᵌ", "superior", "ɜ", None),
    ("ᵏ", "superior", "k", None),
    ("ᵐ", "superior", "m", None),
    ("ᵑ", "superior", "ŋ", None),
    ("ᵖ", "superior", "p", None),
    ("ᵗ", "superior", "t", None),
    ("ᵚ", "superior", "ɯ", None),
    ("ᵛ", "superior", "v", None),
    ("ᵝ", "superior", "β", None),
    ("ᵞ", "superior", "γ", None),
    ("ᵟ", "superior", "δ", None),
    ("ᵠ", "superior", "φ", None),
    ("ᵡ", "superior", "χ", None),
    ("ᶛ", "superior", "ɒ", None),
    ("ᶜ", "superior", "c", None),
    ("ᶞ", "superior", "ð", None),
    ("ᶟ", "alias", "ᵌ", None),  # both <super> ɜ
    ("ᶠ", "superior", "f", None),
    ("ᶡ", "superior", "ɟ", None),
    ("ᶢ", "superior", "ɡ", None),
    ("ᶣ", "superior", "ɥ", None),
    ("ᶥ", "superior", "ɩ", None),
    ("ᶦ", "superior", "ɪ", None),
    ("ᶧ", "superior", "ᵻ", None),
    ("ᶨ", "superior", "ʝ", None),
    ("ᶩ", "superior", "ɭ", None),
    ("ᶫ", "superior", "ʟ", None),
    ("ᶬ", "superior", "ɱ", None),
    ("ᶭ", "superior", "ɰ", None),
    ("ᶮ", "superior", "ɲ", None),
    ("ᶯ", "superior", "ɳ", None),
    ("ᶰ", "superior", "ɴ", None),
    ("ᶱ", "superior", "ɵ", None),
    ("ᶲ", "superior", "ɸ", None),
    ("ᶳ", "superior", "ʂ", None),
    ("ᶴ", "superior", "ʃ", None),
    ("ᶷ", "superior", "ʊ", None),
    ("ᶹ", "superior", "ʋ", None),
    ("ᶺ", "superior", "ʌ", None),
    ("ᶼ", "superior", "ʐ", None),
    ("ᶾ", "superior", "ʒ", None),
    ("ꟹ", "superior", "œ", None),
    ("ꭞ", "superior", "ɫ", None),
    ("ꭩ", "superior", "ʍ", None),
    # hooks placed by hand: (band, cut boxes, pieces, [width]); F_TOP is the
    # top of f from its straight stem (centre 312 at y 1000), J_TAIL the
    # descender of ȷ (stem centre 320 at y 100)
    # hooks drawn on (band, cuts, curl arguments): part of an elliptical ring
    # leaving the stroke at its own weight, ending in a ball
    # ʋ: its own ball (as drawn before 2026-10-27): at its stem's size it merges into u's first stem in the Bold
    ("ʋ", "curl", "u", ("x", [(940, -BIG, BIG, 60), (620, 600, BIG, BIG)],
                        {"at": ("y", 600, "last"), "dir": 90, "turn": "ccw", "r": (190, 262),
                         "sweep": 150, "ball": 78, "t": (164, 56)})),
    ("Ʋ", "curl", "U", ("c", [(1000, 1000, BIG, BIG)],
                        {"at": ("y", 1000, "last"), "dir": 90, "turn": "ccw", "r": (240, 400),
                         "sweep": 160, "ball": None, "t": (64, 64)})),
    # T12 (2026-12-12): coordinates in derive's undo(font) frame (+20 x vs saved UFO).
    # ƴ rises above x-height along y's right arm (70.9 deg) into a circular curl
    # (zero tangent shift); Ƴ runs along Y's arm (63.55 deg) into an outward curl;
    # Ɲ widens its left hook; Ɠ rises flush with G's upper-right spur (x=1317)
    # and curls CW outward right; ƈ widens and raises its curl.
    ("ƴ", "attach", "y", ("x", [(670, 810, 1020, BIG)],
                          [("line", ((800.7, 750), (857.85, 915), 53.8), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 857.85, 915, 53.8), "dir": 70.9, "turn": "cw",
                                     "r": 170, "sweep": 175, "ball": None, "t": (53.8, 53.8), "lead": 0},
                            (0, 0), (1, 1, 0, 0))], 1150)),
    ("Ƴ", "attach", "Y", ("c", [(980, 1340, 1480, BIG)],
                          [("line", ((1196.2, 1320), (1221.1, 1370), 59.1), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 1221.1, 1370, 59.1), "dir": 63.55, "turn": "cw",
                                     "r": 210, "sweep": 165, "ball": None, "t": (59.1, 59.1), "lead": 0},
                            (0, 0), (1, 1, 0, 0))])),
    # ȷ's tail at the width of N's thin left stem (64 of ȷ's 164), centred on it
    ("Ɲ", "curl", "N", ("c", [(90, -BIG, 590, 60)],
                        {"at": ("y", 60, "first"), "dir": 270, "turn": "cw", "r": (215, 355),
                         "sweep": 165, "ball": None, "t": (64, 64)})),
    ("Ƈ", "curl", "C", ("c", [(1100, 900, BIG, BIG)],
                        {"at": ("x", 1080), "dir": 70, "turn": "cw", "r": 170,
                         "sweep": 145, "ball": None})),
    ("Ɠ", "attach", "G", ("c", [(1270, 1460, BIG, BIG)],
                          [("line", ((1299, 1440), (1299, 1545), 36), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 1299, 1545, 36), "dir": 90, "turn": "cw",
                                     "r": (205, 165), "sweep": 185, "ball": None, "t": (36, 36), "lead": 0},
                            (0, 0), (1, 1, 0, 0))])),
    ("ƈ", "attach", "c", ("x", [(642, 500, BIG, BIG)],
                          [("line", ((620, 860), (620, 1000), 44), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 620, 1000, 44), "dir": 90, "turn": "cw",
                                     "r": (165, 135), "sweep": 190, "ball": None, "t": (44, 44), "lead": 0},
                            (0, 0), (1, 1, 0, 0))])),
    # more hooks, curls and loops drawn on
    # ʂ: s's bottom stroke turns down at the left into an upright stem below
    # the baseline, which hooks to the right, as ʈ's (and Charis's ʂ). The
    # turn leaves s where its bottom stroke runs level (x 420: -16..32) at
    # its weight, the stem starting where the turn stands upright
    # (2026-11-05: the turn into the hook "still not great"; from
    # x 320 it stood 44 units above s's stroke, a bump and a notch)
    ("ʂ", "attach", "s", ("x", [(-BIG, -BIG, 420, 360)],
                          [("curl", {"at": ("pt", 420, 8, 48), "dir": 180, "turn": "ccw",
                                     "r": (200, 100), "sweep": 90, "ball": 40, "t": (140, 48)},
                            (0, 0), (1, 1, 0, 0)),
                           ("line", ((220, -92), (220, -300), 140), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 220, -300, 140), "dir": 270, "turn": "ccw",
                                     "r": (140, 120), "sweep": 150, "ball": None, "t": (140, 52)},
                            (0, 0), (1, 1, 0, 0))])),
    # ʐ: the bar's right end turns down into an upright stem below the
    # baseline that hooks to the right, as ʂ (and Charis's ʐ); z's beak taken
    # off, so the hook leaves the bar's flat top (48) without a step
    ("ʐ", "attach", "z", ("x", [(700, -BIG, BIG, 500), (520, 48, 700, 200)],
                          [("curl", {"at": ("pt", 690, 24, 48), "dir": 0, "turn": "cw",
                                     "r": (100, 100), "sweep": 90, "ball": 40, "t": (140, 48)},
                            (0, 0), (1, 1, 0, 0)),
                           ("line", ((790, -60), (790, -330), 140), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 790, -330, 140), "dir": 270, "turn": "ccw",
                                     "r": (150, 120), "sweep": 150, "ball": None, "t": (140, 52)},
                            (0, 0), (1, 1, 0, 0))])),
    # ʑ: the bar turns up into a small loop and comes down through itself
    # into an upright tail below the baseline, as in Charis
    ("ʑ", "attach", "z", ("x", [(525, -BIG, BIG, 300), (700, -BIG, BIG, 500)],
                          didot_ring_curl_pieces(525, 0, 48, 465, 110, 840, 352, 180, -330, 52, 84), 1000)),
    # ɕ: like ʑ, the bottom stroke runs on into a loop and comes down
    # through itself into an upright tail below the baseline, as in Charis
    ("ɕ", "attach", "c", ("x", [(556, -BIG, BIG, 400)],
                          didot_ring_curl_pieces(556, -16, 42, 425, 110, 800, 336, 165, -330, 52, 84))),
    # after ɕ ʑ: made of each style's own (2026-12-22)
    ("ᶝ", "superior", "ɕ", None),
    ("ᶽ", "superior", "ʑ", None),
    # Ƭ: the bar cut where the curl leaves it (cut at 420, the curl from 440
    # had the bar's corner stand 1.6 units under the ring's inner edge, a
    # 30-degree kink once faired: "the right transition uneven")
    ("Ƭ", "curl", "T", ("c", [(-BIG, 600, 420, BIG), (420, 1250, 560, 1382)],
                        {"at": ("pt", 420, 1408, 52), "dir": 180, "turn": "ccw", "r": (150, 150),
                         "sweep": 150, "ball": None, "t": (100, 52), "lead": 0})),
    ("ⱳ", "curl", "w", ("x", [(1150, 752, BIG, BIG)],
                        {"at": ("y", 752, "last"), "dir": 71, "turn": "cw", "r": 160,
                         "sweep": 140, "ball": None})),
    # ⱱ: ⱳ's curl on v's right arm (w's right arm 518 to the right of v's);
    # both curls leave at 752, their tops level with the serifs' 884 (the
    # designer, 2026-12-21: from 700 they stood at 832)
    ("ⱱ", "curl", "v", ("x", [(632, 752, BIG, BIG)],
                        {"at": ("y", 752, "last"), "dir": 71, "turn": "cw", "r": 160,
                         "sweep": 140, "ball": None})),
    # Ⱳ: the curl leaving the arm at 1260, its top level with the serifs'
    # (1432, 2 under 1434: the Bold's, emboldened, stood 3 over; from 1120
    # it stood at 1292: the designer, 2026-11-30), begun 10
    # degrees back in the arm (lead: without, a stub of the level cut stood
    # on its right edge)
    ("Ⱳ", "curl", "W", ("c", [(1800, 1260, BIG, BIG), (1600, 1300, BIG, BIG)],
                        {"at": ("y", 1260, "last"), "dir": 73.8, "turn": "cw", "r": 200,
                         "sweep": 140, "ball": None, "lead": 10})),
    ("ɧ", "hook", "ɦ", ("x", "down-left", "last", 48, 160, 160)),
    # Ƙ: the hook on the thin arm, as on Ƴ; Ϗ: the leg run on below the
    # baseline and turned back; ʝ Ʝ: the stem's tail looped back across it
    ("Ƙ", "curl", "K", ("c", [(900, 1250, BIG, BIG), (800, 1360, BIG, BIG)],
                        {"at": ("y", 1250, "last"), "dir": 50.8, "turn": "cw", "r": 170,
                         "sweep": 150, "ball": None})),
    # Ϗ: the leg (and its foot serif) cut above the baseline, run on in its
    # own direction and weight below it, turning back left into a ball
    # (the tail is ȷ's descender, its stem scaled to the leg's width and
    # turned to the leg's angle: its straight part overlaps the leg exactly)
    ("Ϗ", "attach", "K", ("c", [(850, -BIG, BIG, 200)],
                          [("uni0237", (-BIG, -BIG, BIG, 300), (320, -150),
                            (216 / 164, 216 / 164, 1159.5, 200, 35.6))], 1598)),
    # ʝ (2026-12-09, the designer: as the capital): Ʝ's loop drawn on j's stem
    # (238-402 in this frame), 600 lower (its bottom where j's hook ended,
    # -28 -> -628): the stem at its full width into the loop, the stroke
    # across it
    ("ʝ", "attach", "j", ("c", [(-BIG, -BIG, BIG, -180)],
                          [("rect", (238, -450, 402, -120), (0, 0), (1, 1, 0, 0)),
                           ("curl", {"at": ("pt", 320, -439, 164), "dir": 270, "turn": "cw", "r": (189, 167),
                                     "sweep": 320, "ball": "end", "t": (164, 44)}, (0, 0), (1, 1, 0, 0)),
                           ("poly", [(229, -377), (323, -287), (526, -549), (480, -593)], (0, 0), (1, 1, 0, 0))])),
    # Ʝ (2026-11-27, T12, the designer, as Charis and Noto): one stroke, J's
    # stem running down into a loop on its left (curling down, up the left,
    # over the top) and on down to the right as a straight stroke crossing
    # the stem, ending on the baseline. It was J run into ȷ's descender,
    # crossed by a line.
    ("Ʝ", "attach", "J", ("c", [(-BIG, -BIG, BIG, 420)],
                          [("rect", (458, 150, 666, 440), (0, 0), (1, 1, 0, 0)),
                           # the loop about the size of J's own hook (the designer: as a
                           # J, the stroke run on over the stem), the stem running into
                           # it at its full width (its edges the loop's: 2026-11-29, a
                           # thinner loop set under the stem looked narrower than it),
                           # its left side where J's ball is
                           ("curl", {"at": ("pt", 562, 161, 208), "dir": 270, "turn": "cw", "r": (189, 167),
                                     "sweep": 320, "ball": "end", "t": (208, 44)}, (0, 0), (1, 1, 0, 0)),
                           # on along the curl's tangent where it ends (40 degrees on the
                           # ring), tapering from 130 to 64 (the designer: its end finer)
                           ("poly", [(471, 223), (565, 313), (768, 51), (722, 7)], (0, 0), (1, 1, 0, 0))])),
    # the rhotic hook, and ɚ ɝ with it
    # ˞ rises from the letter and curls over to the right, like the ear of r
    ("˞", "curl", "space", ("x", [], {"at": ("pt", 60, 560, 56), "dir": 75, "turn": "cw",
                                      "r": (120, 140), "sweep": 170, "ball": 50}, 360)),
    # the hook joins the letter where its right side is upright
    ("ɚ", "attach", "ə", ("x", [], [("uni02DE", (-BIG, -BIG, BIG, BIG), (60, 560),
                                      (1, 1, 840, 600))], 962 + 300)),
    ("ɝ", "attach", "ɜ", ("x", [], [("uni02DE", (-BIG, -BIG, BIG, BIG), (60, 560),
                                      (1, 1, 660, 640))], 812 + 300)),
    # ɬ (T12, 2026-12-12): direct curl belt loop + crossing bar (replaces scaled
    # degree which was lighter than the bar and bumped past the stem's right edge).
    # Horizontal stroke matches the 56 u crossing bar, outer left curve swells to
    # 86 u; loop ends cleanly inside l's stem (x=220..384 in undo frame).
    ("ɬ", "attach", "l", ("x", [], [
        ("curl", {"at": ("pt", 260, 616, 56), "dir": 180, "turn": "cw",
                  "r": (165, 128), "sweep": 195, "ball": 28, "t": (86, 56), "lead": 0}, (0, 0), (1, 1, 0, 0)),
        ("rect", (250, 588, 635, 644), (0, 0), (1, 1, 0, 0)),
    ], 680)),
    # Ɬ (T12, 2026-12-12): capital L belt loop matching ɬ at capital bar weight
    # (64 u bar, 102 u outer left curve); ends cleanly inside L's stem (314..522).
    ("Ɬ", "attach", "L", ("c", [], [
        ("curl", {"at": ("pt", 365, 580, 64), "dir": 180, "turn": "cw",
                  "r": (205, 155), "sweep": 195, "ball": 32, "t": (102, 64), "lead": 0}, (0, 0), (1, 1, 0, 0)),
        ("rect", (355, 548, 790, 612), (0, 0), (1, 1, 0, 0)),
    ])),
    # the Greek yot and Latin chi capitals are J and X (as Libertinus's)
    ("Ϳ", "alias", "J", None),
    ("Ꭓ", "alias", "X", None),
    # Ʀ (yr): R's bowl and leg lowered on its full stem, the leg ending
    # below the baseline (as Charis and Libertinus draw it)
    ("Ʀ", "lower", "R", ("c", 200)),
    # ɞ: ɜ without its terminals (its arm kept), closed on the left by the
    # left half of o, as wide as the designer chose (2026-12-08: o's half
    # stretched 1.12, ɞ 1.02 of o; the references draw it 0.90 to 0.98 of
    # their o), but moved, not stretched (a stretch made the stem 12 per
    # cent darker): o's apexes (x 520) at 349, flat strips of the hairlines'
    # own height to ɜ's apexes (top 372, bottom 360: between its outer and
    # inner extremes, 368 and 376, 368 and 353), no kink at the joins
    ("ɞ", "attach", "ɜ", ("x", [(-BIG, 520, 372, BIG), (-BIG, -BIG, 360, 400)],
                          [("o", (-BIG, -BIG, 520, BIG), (520, 0), (1, 1, 349, 0)),
                           ("rect", (348, 852, 373, 900), (0, 0), (1, 1, 0, 0)),
                           ("rect", (348, -16, 361, 32), (0, 0), (1, 1, 0, 0))])),
    ("Ꞵ", "descend", "B", ("c", "p", "first")),
    ("ɤ", *rams_horn([((375, 550), (359, 609), (298, 702)), ((266, 752), (254, 771), (203, 771)), ((190, 771), (174, 758), (148, 734)),
                      ((103, 746), (76, 768), (76, 810)), ((76, 868), (135, 919), (207, 919)), ((335, 919), (406, 787), (445, 636)),
                      ((484, 775), (542, 919), (632, 919)), ((684, 919), (721, 885), (721, 850)), ((721, 810), (688, 781), (652, 761)),
                      ((601, 733), (515, 626), (495, 410))],
                     (495, 410), (390, 410), (443, 322), (0.2, -0.2), 837, (592, 158), (444, -16), (296, 158), (98, 46, 46), dx=20)),
    ("Ɤ", "enlarge", "ɤ", ("o", "O")),
    # spacing modifiers made of existing glyphs
    # ˮ: the two as near as before ʼ took more room (respace.sidebearings 50, 90)
    ("ˮ", "double", "uni02BC", -140),
    ("꞉", "alias", "colon", None),
    # the Unicode hyphen and non-breaking hyphen: the hyphen-minus's shape
    # (babel hyphenates with U+2010 in several languages)
    ("‐", "alias", "hyphen", None),
    ("‑", "alias", "hyphen", None),
    ("ʹ", "alias", "uni0374", None),  # U+0374 decomposes to U+02B9: same glyph
    ("″", "double", "uni2032", None),
    # currency signs: letters with strokes (band, thickness, strokes)
    ("₦", "lines", "N", ("c", 64, [(40, 528, 1540, 592), (40, 842, 1540, 906)])),
    ("₩", "lines", "W", ("c", 64, [(20, 528, 2140, 592), (20, 842, 2140, 906)])),
    ("₭", "lines", "K", ("c", 64, [(40, 685, 1100, 749)])),
    ("₱", "lines", "P", ("c", 64, [(30, 1046, 1350, 1110), (30, 1220, 1350, 1284)])),
    ("₽", "lines", "P", ("c", 64, [(30, 300, 960, 364)])),
    ("₮", "lines", "T", ("c", 64, [((560, 380), (1060, 620)), ((560, 700), (1060, 940))])),
    ("₸", "lines", "T", ("c", 64, [(144, 1498, 1480, 1562)])),  # the second line above the T (Charis, Libertinus)
    ("₲", "lines", "G", ("c", 64, [(708, -180, 772, 1640)])),  # centred on the bowl (146-1334), not the spur
    # ₵: centred on the C as ₲ on its bowl (146-1334 in this frame, respace's
    # undo; 126-1314 once spaced: at 688-752 it stood 20 left, 2026-12-01)
    ("₵", "lines", "C", ("c", 64, [(708, -180, 772, 1640)])),
    ("฿", "lines", "B", ("c", 64, [(668, -200, 732, 1634)])),
    ("₿", "lines", "B", ("c", 64, [(538, 1300, 602, 1634), (778, 1300, 842, 1634),
                                    (538, -200, 602, 120), (778, -200, 842, 120)])),
    ("₡", "lines", "C", ("c", 64, [((540, -150), (880, 1610)), ((840, -150), (1180, 1610))])),
    ("₫", "lines", "dcroat", ("x", 64, [(96, -330, 1098, -266)])),
    ("₨", "attach", "R", ("c", [], [("s", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 1490, 0))],
                          1490 + 840)),
    ("∅", "slash", "zero", ("c", "box", -0.08, -140, 1.08, 1580)),
    # more hooks, turned and barred letters
    ("Ƥ", "hook", "P", ("c", "up-left", "first", 1100, 300, -208)),
    ("ƥ", "hook", "p", ("x", "up-right", "first", 800, 300, 0)),  # below p's top serif
    ("Ɦ", "hook", "H", ("c", "up-left", "first", 1100, 300, -208)),  # Ɗ's hook (2026-11-24)
    ("Ɥ", "alias", "uni0427", None),  # a turned h at cap height is Ч, serifs and all
    ("ʄ", "hook", "ɟ", ("x", "up-right", "first", 830, 300, 0)),
    ("Ƃ", "alias", "uni0411", None),  # B with topbar is Б
    ("ƃ", "attach", "b", ("x", [], [("rect", (222, 1440, 720, 1496), (0, 0), (1, 1, 0, 0)),
                                     topbar_beak(720, 1496, 56, -1)])),
    # D with topbar (2026-12-21): Ƃ mirrored, as Charis and Libertinus; ƌ d's top serif
    # run on into a bar to the left, 516 past the stem (at ƃ's 336 it read as a long serif),
    # ending in ƃ's beak
    ("Ƌ", "mirror", "Б", None),
    ("ƌ", "attach", "d", ("x", [], [("rect", (250, 1440, 928, 1496), (0, 0), (1, 1, 0, 0)),
                                     topbar_beak(250, 1496, 56, 1)])),
    ("ƍ", "turn", "δ", "x"),  # turned delta (2026-12-21)
    # tone five (2026-12-21): the figure's body with a flat top, as Charis and
    # Libertinus (the designer, 2026-12-21: not the figure's swash flag): the flag
    # cleared along the stroke's right edge, the stroke cut at the cap height,
    # Б's bar (52) across to 930 and Б's beak; ƽ ƽ.sc that scaled
    ("Ƽ", "attach", "five", ("c", [(-BIG, 1434, BIG, BIG)],
                             [("clear", [(255, 1000), (304, 1500), (BIG, 1500), (BIG, 1000)], (0, 0), (1, 1, 0, 0)),
                              ("rect", (102, 1382, 930, 1434), (0, 0), (1, 1, 0, 0)),  # 140 out left of the stroke (the designer: 70, then twice that)
                              topbar_beak(930, 1434, 52, -1, 1.34)])),
    ("ƽ", "enlarge", "Ƽ", ("O", "o", -16, 868)),  # flat on 884 (the hairlines brought to weight lift it 16)
    ("ǂ", "attach", "bar", ("x", [(-BIG, -BIG, BIG, 0)],
                            [("rect", (56, 560, 456, 624), (0, 0), (1, 1, 0, 0)),
                             ("rect", (56, 820, 456, 884), (0, 0), (1, 1, 0, 0))], 512)),
    ("ʘ", "attach", "O", ("c", [], [("period", (-BIG, -BIG, BIG, BIG), (264, 104), (1, 1, 834, 613))])),
    ("ɮ", "attach", "l", ("x", [(384, -BIG, BIG, 48)],
                          [("uni0292", (-BIG, -BIG, BIG, BIG), (223, 884), (1, 1, 330, 884))], 1218)),
    ("ɺ", "attach", "uni0279", ("x", [(330, 700, 820, BIG)],
                                [("rect", (494, 650, 658, 1400), (0, 0), (1, 1, 0, 0)),
                                 ("r", (-BIG, 700, 390, BIG), (0, 0), (1, 1, 268, 628))])),
    # ɻ (2026-12-12): unified with ɖ ɳ ɭ ʈ ɽ on the Didot retroflex hook
    ("ɻ", "hook", "uni0279", ("x", "down-right", "last", 48, 0, 200)),
    # ɾ: r's stem and foot slab under f's hook brought down onto the
    # x-height, f taken from above its crossbar (884) where its stem still
    # runs straight (its curve begins at 954; f's stem 4 right of r's): no
    # stem above the hook, the turn thinning as f's (2026-11-04:
    # r without its entry serif was too like r)
    ("ɾ", "attach", "r", ("x", [(-BIG, 308, BIG, BIG)], [("f", (-BIG, 920, BIG, BIG), (0, 0), (1, 1, -4, -612))])),
    ("ᵳ", "midtilde", "ɾ", ("x",)),
    # raised arrows, superscript and subscript signs
    ("ꜛ", "superior", "uni2191", None),
    ("ꜜ", "superior", "uni2193", None),
    ("⁺", "superior", "plus", None),
    ("⁻", "superior", "minus", None),
    ("⁼", "superior", "equal", None),
    ("⁽", "superior", "parenleft", None),  # phase 11, 2026-12-17, with ₍ ₎
    ("⁾", "superior", "parenright", None),
    ("₊", "superior", "plus", "zeroinferior"),
    ("₋", "superior", "minus", "zeroinferior"),
    ("₌", "superior", "equal", "zeroinferior"),
    # Phase 11 (2026-12-17): the subscript letters, Myia's own letters at the inferiors
    ("₍", "superior", "parenleft", "zeroinferior"),
    ("₎", "superior", "parenright", "zeroinferior"),
    ("ₐ", "superior", "a", "zeroinferior"),
    ("ₑ", "superior", "e", "zeroinferior"),
    ("ₒ", "superior", "o", "zeroinferior"),
    ("ₓ", "superior", "x", "zeroinferior"),
    ("ₔ", "superior", "ə", "zeroinferior"),
    ("ₕ", "superior", "h", "zeroinferior"),
    ("ₖ", "superior", "k", "zeroinferior"),
    ("ₗ", "superior", "l", "zeroinferior"),
    ("ₘ", "superior", "m", "zeroinferior"),
    ("ₙ", "superior", "n", "zeroinferior"),
    ("ₚ", "superior", "p", "zeroinferior"),
    ("ₛ", "superior", "s", "zeroinferior"),
    ("ₜ", "superior", "t", "zeroinferior"),
    ("ᵢ", "superior", "i", "zeroinferior"),
    ("ᵣ", "superior", "r", "zeroinferior"),
    ("ᵤ", "superior", "u", "zeroinferior"),
    ("ᵥ", "superior", "v", "zeroinferior"),
    ("ⱼ", "superior", "j", "zeroinferior"),
    ("ᵦ", "superior", "β", "zeroinferior"),
    ("ᵧ", "superior", "γ", "zeroinferior"),
    ("ᵨ", "superior", "ρ", "zeroinferior"),
    ("ᵩ", "superior", "φ", "zeroinferior"),
    ("ᵪ", "superior", "χ", "zeroinferior"),
    # punctuation and signs from existing glyphs
    ("⋮", "attach", "period", ("x", [], [("period", (-BIG, -BIG, BIG, BIG), (264, 104), (1, 1, 264, 504)),
                                         ("period", (-BIG, -BIG, BIG, BIG), (264, 104), (1, 1, 264, 904))])),
    ("⁂", "attach", "space", ("x", [], [("asterisk", (-BIG, -BIG, BIG, BIG), (552, 1067), (0.55, 0.55, 552, 1180)),
                                        ("asterisk", (-BIG, -BIG, BIG, BIG), (552, 1067), (0.55, 0.55, 302, 720)),
                                        ("asterisk", (-BIG, -BIG, BIG, BIG), (552, 1067), (0.55, 0.55, 802, 720))],
                              1104)),
    ("⫽", "attach", "slash", ("x", [], [("slash", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 300, 0))], 1022)),
    ("⊗", "attach", "uni25CB", ("x", [], [("multiply", (-BIG, -BIG, BIG, BIG), (576, 513), (0.79, 0.79, 614, 514))])),
    ("「", "attach", "space", ("x", [], [("rect", (300, 1362, 760, 1434), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (300, 560, 372, 1434), (0, 0), (1, 1, 0, 0))], 1000)),
    ("」", "attach", "space", ("x", [], [("rect", (240, -100, 700, -28), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (628, -100, 700, 774), (0, 0), (1, 1, 0, 0))], 1000)),
    # metrical symbols: the breve below and a macron-weight bar
    ("⏑", "attach", "space", ("x", [], [("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (1.3, 1.3, 550, 120))], 1100)),
    ("⏒", "attach", "space", ("x", [], [("rect", (200, 760, 900, 848), (0, 0), (1, 1, 0, 0)),
                                        ("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (1.1, 1.1, 550, 100))], 1100)),
    ("⏓", "attach", "space", ("x", [], [("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (1.1, 1.1, 550, 480)),
                                        ("rect", (200, 100, 900, 188), (0, 0), (1, 1, 0, 0))], 1100)),
    ("⏔", "attach", "space", ("x", [], [("rect", (200, 760, 1100, 848), (0, 0), (1, 1, 0, 0)),
                                        ("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 420, 120)),
                                        ("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 880, 120))], 1300)),
    ("⏕", "attach", "space", ("x", [], [("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 420, 500)),
                                        ("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 880, 500)),
                                        ("rect", (200, 100, 1100, 188), (0, 0), (1, 1, 0, 0))], 1300)),
    ("⏖", "attach", "space", ("x", [], [("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 425, 120)),
                                        ("uni032E", (-BIG, -BIG, BIG, BIG), (-440, -434), (0.8, 1.0, 875, 120))], 1300)),
    # triseme, tetraseme, pentaseme: a bar with an upright at the end(s), in the middle
    ("⏗", "attach", "space", ("x", [], [("rect", (200, 100, 1100, 188), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (1012, 100, 1100, 848), (0, 0), (1, 1, 0, 0))], 1300)),
    ("⏘", "attach", "space", ("x", [], [("rect", (200, 100, 1100, 188), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (200, 100, 288, 848), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (1012, 100, 1100, 848), (0, 0), (1, 1, 0, 0))], 1300)),
    ("⏙", "attach", "space", ("x", [], [("rect", (200, 100, 1100, 188), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (200, 100, 288, 848), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (606, 100, 694, 848), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (1012, 100, 1100, 848), (0, 0), (1, 1, 0, 0))], 1300)),
    # currency signs from parts of letters, with bars (64) across
    ("₴", "attach", "space", ("c", [], [("S", (-BIG, -BIG, BIG, BIG), (0, 0), (-1, 1, 1272, 0)),
                                        # the bars stand out on both sides (2026-12-13, the designer):
                                        # 56 to 1130, a little higher than before (528, 860), clear
                                        # of the S's lower left belly; 56 so the bar stands out more than 70 (checks: step)
                                        ("rect", (56, 588, 1130, 652), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (56, 888, 1130, 952), (0, 0), (1, 1, 0, 0))], 1186)),
    # ₺: a stem, the lower right quarter of O as its foot, two rising bars
    ("₺", "attach", "space", ("c", [], [("rect", (300, -28, 508, 1434), (0, 0), (1, 1, 0, 0)),
                                        ("O", (834, -BIG, BIG, 717), (834, 0), (1, 1, 508, 0)),
                                        ("line", ((140, 560), (720, 780), 64), (0, 0), (1, 1, 0, 0)),
                                        ("line", ((140, 840), (720, 1060), 64), (0, 0), (1, 1, 0, 0))], 1300)),
    # ₼: the top half of O on straight legs, a stem through the middle
    ("₼", "attach", "space", ("c", [], [("O", (-BIG, 717, BIG, BIG), (146, 717), (0.8, 1, 100, 717)),
                                        ("rect", (100, 0, 287, 720), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (1014, 0, 1201, 720), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (590, 0, 710, 1600), (0, 0), (1, 1, 0, 0))], 1300)),
    # ₾: lari() above
    ("₾", "attach", "space", lari(64)),
    # ₹: two bars, the bowl of P above the lower one, below it the bowl run on
    # into a leg with R's stem and tail (2026-12-15)
    ("₹", "attach", "space", ("c", [], [("P", (522, 980, BIG, BIG), (522, 0), (1, 1, 350, 0)),
                                        ("rect", (150, 1370, 1180, 1434), (0, 0), (1, 1, 0, 0)),
                                        ("rect", (150, 980, 1180, 1044), (0, 0), (1, 1, 0, 0)),
                                        ("poly", [(150, 640), (666, 640), ((841, 640), (886, 782), (886, 980)),
                                                  (1110, 980), (1110, 966), ((1110, 718), (870, 576), (600, 576)),
                                                  ((760, 548), (900, 440), (900, 300)), (900, 236),
                                                  ((900, 96), (942, 44), (1051, 44)), ((1092, 44), (1135, 54), (1170, 67)),
                                                  (1182, 17), ((1112, -6), (1054, -16), (973, -16)),
                                                  ((856, -16), (692, 32), (692, 235)), (692, 330),
                                                  ((692, 470), (560, 576), (400, 576)), (150, 576)],
                                         (0, 0), (1, 1, 0, 0))], 1250)),
    # ₪: an arch on n's stems, thin at t's hairline, and the same turned, interlocked (2026-12-15)
    ("₪", "attach", "space", ("c", [], [("poly", SHEKEL_ARCH, (0, 0), (1, 1, 0, 0)),
                                        ("poly", SHEKEL_ARCH, (1300, 1434), (-1, -1, 0, 0))], 1300)),
    # Ư's base: the horn grows out of the stem, where the serif's outer arm
    # was (EB Garamond, Old Standard); on it, it stood like a thing put there
    ("U.horn", "unserif", "U", None),
    # small caps for the new case pairs, derived like their capitals
    ("ɔ.sc", "mirror", "c.sc", None),
    ("ǝ.sc", "mirror", "e.sc", None),
    ("ɐ.sc", "turn", "a.sc", "s"),
    ("ʌ.sc", "turn", "v.sc", "s"),
    ("ʞ.sc", "turn", "k.sc", "s"),
    ("ɯ.sc", "twin", "u.sc", 500),
    ("ɪ.sc", "alias", "i.sc", None),
    ("ɨ.sc", "bar", "i.sc", ("s",)),
    ("ʉ.sc", "bar", "u.sc", ("s",)),
    ("u.sc.horn", "unserif", "u.sc", None),
    ("ƚ.sc", "bar", "l.sc", ("s",)),
    ("ⱡ.sc", "bar", "l.sc", ("s", (462, 622))),
    ("ɏ.sc", "bar", "y.sc", ("s", 620, "all")),
    ("ƶ.sc", "bar", "z.sc", ("s",)),
    ("ƨ.sc", "mirror", "s.sc", None),
    ("ƌ.sc", "mirror", "uni0431.sc", None),  # Ƌ's small cap: ƃ.sc (б.sc) mirrored
    ("ƽ.sc", "enlarge", "Ƽ", ("O", "o.sc", -16, 1036)),  # flat on 1040
    ("ɇ.sc", "slash", "e.sc", ("s", "box", 0.08, -90, 0.75, 1130)),  # 0.08: at 0.05 it caught the serif's corner (a step)
    ("ɉ.sc", "bar", "j.sc", ("s",)),
    ("ɍ.sc", "bar", "r.sc", ("s", 260, "first")),
    ("ᵽ.sc", "bar", "p.sc", ("s", 260)),
    ("ƀ.sc", "bar", "b.sc", ("s", 260, "first")),
    ("ǥ.sc", "bar", "g.sc", ("s", 190, "last")),
    ("ғ.sc", "bar", "uni0433.sc", ("s", None, "first")),
    ("ө.sc", "bar", "o.sc", ("s", None, "inside")),
    ("ɵ.sc", "alias", "ө.sc", None),
    ("ꟈ.sc", "bar", "d.sc", ("s", None, "first")),
    ("ⱥ.sc", "slash", "a.sc", ("s", "box", 0.2, -60, 0.85, 1100)),
    ("ȼ.sc", "slash", "c.sc", ("s", "box", 0.25, -90, 0.8, 1130)),
    ("ⱦ.sc", "slash", "t.sc", ("s", "box", 0.25, -60, 0.75, 1110, 66)),
    ("ɫ.sc", "midtilde", "l.sc", ("s", None, "first")),
    # ʀ.sc: the small-cap Ʀ (c2sc), r.sc lowered as Ʀ is R, in proportion
    ("ʀ.sc", "lower", "r.sc", ("s", 145)),
    # ɬ.sc: the loop's own outline (it was the degree sign's ring until 2026-12-23,
    # when ° became the italics' oval)
    ("ɬ.sc", "attach", "l.sc", ("s", [], [("poly", [(247, 679.6), (227, 679.6),
                                                    ((140.6, 679.6), (76.6, 616.4), (76.6, 530)),
                                                    ((76.6, 443.6), (140.6, 380.4), (227, 380.4)),
                                                    (247, 380.4), (247, 412.4), (227, 412.4),
                                                    ((159.8, 412.4), (108.6, 462.8), (108.6, 530)),
                                                    ((108.6, 597.2), (159.8, 647.6), (227, 647.6)),
                                                    (247, 647.6)], (0, 0), (1, 1, 0, 0)),
                                          ("rect", (227, 380, 553, 436), (0, 0), (1, 1, 0, 0))])),
    ("ң.sc", "tail", "h.sc", ("s", "stem")),
    ("ҷ.sc", "tail", "uni0447.sc", ("s", "stem")),
    ("қ.sc", "tail", "k.sc", ("s", "foot")),
    ("җ.sc", "tail", "uni0436.sc", ("s", "foot")),
    ("ҳ.sc", "tail", "uni0445.sc", ("s", "foot")),
    ("ⱨ.sc", "tail", "h.sc", ("s", "stem")),
    ("ⱪ.sc", "tail", "k.sc", ("s", "foot")),
    ("ⱬ.sc", "tail", "z.sc", ("s", "foot")),
    ("ȥ.sc", "attach", "z.sc", hook_swash("Regular", "ȥ.sc", 20, 40)),
    ("ɋ.sc", "hookcap", "q", hooked_q("Regular", "o.sc", 60, -107)),
    *((ch, *recipe) for ch, recipe in swash_cap_recipes("Regular").items() if ch.endswith(".sc")),
    ("һ.sc", "turn", "uni0447.sc", "s"),
    ("ү.sc", "alias", "y.sc", None),
    ("ұ.sc", "bar", "y.sc", ("s", 260)),
    ("ә.sc", "enlarge", "ǝ", ("o", "o.sc", {"earlier": True})),
    ("ə.sc", "alias", "ә.sc", None),
    ("ɓ.sc", "hook", "b.sc", ("s", "up-left", "first", 760, 260, -176)),
    ("ɗ.sc", "hook", "d.sc", ("s", "up-left", "first", 760, 260, -176)),
    ("ɖ.sc", "alias", "dcroat.sc", None),
    # ɲ.sc: no small cap until Ɲ is drawn (the thin left stem of N needs its own hook)
    ("ƒ.sc", "hook", "f.sc", ("s", "down-left", "first", 48, 160, 160)),
    ("ʈ.sc", "hook", "t.sc", ("s", "down-right", "first", 48, 160, 160)),
    ("ɽ.sc", "hook", "r.sc", ("s", "down-right", "first", 48, 160, 160)),
    ("ɛ.sc", "enlarge", "ɛ", ("o", "o.sc")),
    ("ɑ.sc", "enlarge", "Ɑ", ("O", "o.sc")),
    *((ch, *recipe) for ch, recipe in hwair_recipes("Regular").items() if ch.endswith(".sc")),
    *((ch, *recipe) for ch, recipe in old_letter_recipes("Regular").items() if ch.endswith(".sc")),
    ("ɩ.sc", "enlarge", "ɩ", ("o", "o.sc")),
    ("ꞷ.sc", "stretch", "ꞷ", ("o", "o.sc")),
    # ɂ.sc: ʔ scaled to the small caps, seated on ɪ's stem and serif (cut
    # above ʔ's neck, at 655 scaled)
    ("ɂ.sc", "glottal", "ʔ", (665, 406, 371, "uni026A", None, None, ("O", "o.sc"))),
    ("ʃ.sc", "alias", "sigma.sc", None),
    ("ʒ.sc", "enlarge", "Ʒ", ("O", "o.sc")),
    ("ƹ.sc", "mirror", "ʒ.sc", None),
    ("ʊ.sc", "enlarge", "Ʊ", ("O", "o.sc")),
    # a small Ɣ, its loop below the baseline as the capital's (as the italics' since 2026-12):
    # the whole letter on the baseline closed the loop in the bolds (2026-12-26)
    ("ɣ.sc", "enlarge", "Ɣ", ("O", "o.sc", -363, 1040, {"top": 1040})),
    # small caps of hand-placed hooks: the capital at small-cap size
    ("ʋ.sc", "enlarge", "Ʋ", ("O", "o.sc")),
    ("ⱳ.sc", "enlarge", "Ⱳ", ("O", "o.sc")),
    ("ɤ.sc", "enlarge", "Ɤ", ("O", "o.sc")),
    ("ꞵ.sc", "enlarge", "Ꞵ", ("O", "o.sc")),
    ("ƭ.sc", "enlarge", "Ƭ", ("O", "o.sc")),
    ("ƙ.sc", "enlarge", "Ƙ", ("O", "o.sc")),
    ("ɲ.sc", "enlarge", "Ɲ", ("O", "o.sc")),
    # ʝ.sc (2026-11-29, T12): Ʝ's one stroke drawn on j.sc (stem 354-530 in
    # the build frame, its ball's left at 70), the stem running into the
    # loop at its full width; enlarged from Ʝ the strokes stayed heavy as
    # the shape shrank and the counter closed to a slit
    ("ʝ.sc", "attach", "j.sc", ("s", [(-BIG, -BIG, BIG, 300)],
                                [("rect", (354, 100, 530, 320), (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 442, 115, 176), "dir": 270, "turn": "cw",
                                           "r": (153, 115), "sweep": 320, "ball": "end", "t": (176, 40)},
                                  (0, 0), (1, 1, 0, 0)),
                                 ("poly", [(371, 150), (441, 228), (609, 41), (575, 3)], (0, 0), (1, 1, 0, 0))])),
    ("ϗ.sc", "enlarge", "Ϗ", ("O", "o.sc")),
    # saltillo: the straight quote with its top at the small-cap height, as
    # ꞌ has it at the x-height and Ꞌ at the cap height
    ("ꞌ.sc", "attach", "space", ("s", [], [("quotesingle", (-BIG, -BIG, BIG, BIG), (0, 0),
                                              (1, 1, 40, 1040 - 1518))], 528)),
    ("ƴ.sc", "enlarge", "Ƴ", ("O", "o.sc")),
    # ƈ.sc ɠ.sc: Ƈ Ɠ's curl drawn on c.sc g.sc (its place scaled as o.sc
    # from O, 0.73), at radius 150 (Ƈ 170, ƈ 130): enlarged from the
    # capitals their hooks stood smaller than ƈ's (2026-11-06).
    # The cut from 530: the italics' c.sc g.sc hang their ball to 575 (cut
    # from 657, its foot stood alone in the Bold Italic's rebuild); the
    # uprights have no ink right of 797 between 500 and 700
    ("ƈ.sc", "curl", "c.sc", ("s", [(797, 530, BIG, BIG)],
                              {"at": ("x", 782), "dir": 70, "turn": "cw", "r": 150,
                               "sweep": 145, "ball": None})),
    ("ɠ.sc", "curl", "g.sc", ("s", [(797, 530, BIG, BIG)],
                              {"at": ("x", 782), "dir": 70, "turn": "cw", "r": 150,
                               "sweep": 145, "ball": None})),
    # ʛ: ɠ.sc scaled and placed as ɢ from g.sc (ENLARGE_LIKE), its curl
    # above; as ɠ.sc's alias it stood at the small caps' height (1060), a
    # size above ɢ ɪ ʙ (2026-11-08)
    ("ʛ", "enlarge", "ɠ.sc", ("o.sc", "o", -20, 884, "o.sc", "o")),
    ("ƥ.sc", "enlarge", "Ƥ", ("O", "o.sc")),
    ("ɦ.sc", "enlarge", "Ɦ", ("O", "o.sc")),
    ("ɥ.sc", "alias", "uni0447.sc", None),
    ("ƃ.sc", "alias", "uni0431.sc", None),
    # the IPA small capitals with a stroke are those small caps
    ("ᵻ", "alias", "ɨ.sc", None),
    ("ᵾ", "alias", "ʉ.sc", None),
    # Phase 11 (2026-12-18): capital modifiers whose base Myia has (at the
    # superior figures' scale and baseline, matching Charis SIL and Myia_Modifiers;
    # ᴻ has no base letter in Myia; ᴯ ᴽ since Ƀ Ȣ, 2026-12-20)
    ("ᴬ", "superior", "A", None),
    ("ᴭ", "superior", "AE", None),
    ("ᴮ", "superior", "B", None),
    ("ᴯ", "superior", "Ƀ", None),
    ("ᴽ", "superior", "Ȣ", None),
    ("ᴰ", "superior", "D", None),
    ("ᴱ", "superior", "E", None),
    ("ᴲ", "superior", "Ǝ", None),
    ("ᴳ", "superior", "G", None),
    ("ᴴ", "superior", "H", None),
    ("ᴵ", "superior", "I", None),
    ("ᴶ", "superior", "J", None),
    ("ᴷ", "superior", "K", None),
    ("ᴸ", "superior", "L", None),
    ("ᴹ", "superior", "M", None),
    ("ᴺ", "superior", "N", None),
    ("ᴼ", "superior", "O", None),
    ("ᴾ", "superior", "P", None),
    ("ᴿ", "superior", "R", None),
    ("ᵀ", "superior", "T", None),
    ("ᵁ", "superior", "U", None),
    ("ᵂ", "superior", "W", None),
    ("ⱽ", "superior", "V", None),
    ("ꟲ", "superior", "C", None),
    ("ꟳ", "superior", "F", None),
    ("ꟴ", "superior", "Q", None),
    ("ꟸ", "superior", "Hbar", None),
    # Phase 11 (2026-12-18): extIPA modifiers U+10781-107B8 whose base Myia has
    # (placed after ʛ so every derived base is already built)
    ("𐞁", "superior", "uni02D0", None),
    ("𐞂", "superior", "uni02D1", None),
    ("𐞃", "superior", "ae", None),
    ("𐞄", "superior", "ʙ", None),
    ("𐞅", "superior", "ɓ", None),
    ("𐞋", "superior", "ɖ", None),
    ("𐞌", "superior", "ɗ", None),
    ("𐞎", "superior", "ɘ", None),
    ("𐞏", "superior", "ɞ", None),
    ("𐞑", "superior", "ɤ", None),
    ("𐞒", "superior", "ɢ", None),
    ("𐞓", "superior", "ɠ", None),
    # 𐞔 (2026-12-18, designer): rising hook with concave bridge on 𐞒 (u10792),
    # matching Bold and Bold Italic instead of the low sideways curl on ʛ
    ("𐞔", "attach", "u10792", ("x", [(432, 1115, BIG, BIG)], [
        ("poly", [(414, 1085), (503, 1085), (503, 1160), (471, 1160),
                  ((471, 1128), (446, 1126), (414, 1131))],
         (0, 0), (1, 1, 0, 0)),
        ("curl", {"at": ("pt", 487, 1160, 32), "dir": 90, "turn": "cw",
                  "r": (70, 62), "sweep": 205, "ball": 38, "t": (32, 26), "lead": 4},
         (0, 0), (1, 1, 0, 0)),
    ], 700)),
    ("𐞕", "superior", "hbar", None),
    ("𐞖", "superior", "ʜ", None),
    ("𐞗", "superior", "ɧ", None),
    ("𐞘", "superior", "ʄ", None),
    ("𐞛", "superior", "ɬ", None),
    ("𐞞", "superior", "ɮ", None),
    ("𐞠", "superior", "ʎ", None),
    ("𐞢", "superior", "oslash", None),
    ("𐞣", "superior", "ɶ", None),
    ("𐞥", "superior", "q", None),
    ("𐞦", "superior", "ɺ", None),
    ("𐞨", "superior", "ɽ", None),
    ("𐞩", "superior", "ɾ", None),
    ("𐞪", "superior", "ʀ", None),
    ("𐞯", "superior", "ʈ", None),
    ("𐞲", "superior", "ʏ", None),
    ("𐞳", "superior", "ʡ", None),
    ("𐞴", "superior", "ʢ", None),
    ("𐞵", "superior", "ʘ", None),
    ("𐞶", "superior", "ǀ", None),
    ("𐞷", "superior", "ǁ", None),
    ("𐞸", "superior", "ǂ", None),
    # Phase 11 (2026-12-18): Uralic & phonetic small capitals at x-height
    # (scaled about the baseline from each style's own .sc glyph, keeping flat
    # edges on 0/884 and proportional overshoots/descenders; ᴕ on ȣ.sc 2026-12-20)
    ("ᴀ", "enlarge", "a.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴁ", "enlarge", "ae.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴃ", "bar", "ʙ", ("x", 480, "all", (150, 260))),
    ("ᴄ", "enlarge", "c.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᴕ", "enlarge", "uni0223.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᴆ", "enlarge", "eth.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴇ", "enlarge", "e.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴊ", "enlarge", "j.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴋ", "enlarge", "k.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴌ", "enlarge", "lslash.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴍ", "stretch", "m.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴎ", "enlarge", "uni0438.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴏ", "enlarge", "o.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᴐ", "enlarge", "uni0254.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᴘ", "enlarge", "p.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴙ", "mirror", "ʀ", None),
    ("ᴚ", "turn", "ʀ", "x"),
    ("ᴛ", "enlarge", "t.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴜ", "enlarge", "u.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴠ", "enlarge", "v.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴡ", "enlarge", "w.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴢ", "enlarge", "z.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴣ", "enlarge", "uni0292.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᴦ", "enlarge", "gamma.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴧ", "enlarge", "lambda.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴨ", "enlarge", "pi.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴩ", "enlarge", "rho.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴪ", "enlarge", "psi.sc", ("o.sc", "o", "i.sc", "n")),
    ("ᴫ", "enlarge", "uni043B.sc", ("o.sc", "o", "i.sc", "n")),
    ("ꜰ", "enlarge", "f.sc", ("o.sc", "o", "i.sc", "n")),
    ("ꜱ", "enlarge", "s.sc", ("o.sc", "o", "o.sc", "o")),
    ("ꞯ", "enlarge", "q.sc", ("o.sc", "o", "o.sc", "o")),
    ("ꟺ", "turn", "ᴍ", "x"),
    ("ꭥ", "enlarge", "omega.sc", ("o.sc", "o", "o.sc", "o")),
    ("ᶸ", "superior", "ᴜ", None),
    ("ᴻ", "superior", "uni0418", None),
    # Phase 11 (2026-12-18): Phonetic Extensions derived singles (U+1D00-1D7F,
    # plus ⱻ U+2C7B; 5 deferred (ᴕ ᴯ ᴽ since added on Ȣ Ƀ, ᵫ below, ᴤ 2026-12-20):
    # ᵹ ᴥ ᵜ ᵺ 2026-12-21)
    ("ᴂ", "turn", "ae", "x"),
    ("ᴈ", "turn", "ɛ", "x"),
    ("ᴉ", "turn", "i", "x"),
    ("ᴔ", "turn", "oe", "x"),
    ("ᵷ", "turn", "g", "x"),
    ("ⱻ", "turn", "ᴇ", "x"),
    # ᴤ (2026-12-20): two of ʔ's heads joined by a short stem, the lower turned 180° (Charis, Noto Serif)
    ("ᴤ", "head_turned", "ʔ", (904, 40)),
    # ᵹ (2026-12-21): ʒ without its ball, the bowl closed in a loop arching under ʒ's point (Noto Serif)
    ("ᵹ", "insular", "ʒ", None),
    # ᵺ (2026-12-21): t_h with one slash through t's stem and h's, level at h's top line (the
    # designer, 2026-12-20: the ligature with a slash; as the Bold's, build/pending/th_slash.py)
    ("ᵺ", "slash", "t_h", ("x", "box", 0.084, -80, 0.66, 1496, 55)),
    # ᴥ (2026-12-21): a solid egg on two arms crossing under it, curling up into balls (Charis,
    # Noto Serif; proofs/2026-12/p11-ain-trial-2026-12-21.pdf, A); ᵜ its modifier
    ("ᴥ", "ain", "o", None),
    # (at 0.4 of the superiors' stroke gain, as the Bold's: the full gain closed the X's notch to a slit)
    ("ᵜ", "superior", "ᴥ", ("zerosuperior", 0.4)),
    # Ᵹ (2026-12-21): ᵹ enlarged to O's weights, its loop on the baseline and its bar at the cap
    # height, as Charis and Noto Serif (not Ʒ's descent; fontbakery case_mapping)
    ("Ᵹ", "enlarge", "ᵹ", ("o", "O", -16, 1434)),
    # ᵹ.sc: as Ᵹ at the small caps' height and o.sc's weights (the Italic drafted one from Ᵹ)
    ("ᵹ.sc", "enlarge", "ᵹ", ("o", "o.sc", -20, 1040)),
    ("ᴑ", "sideways", "o", "x"),
    ("ᴒ", "sideways", "ɔ", "x"),
    ("ᴓ", "sideways", "oslash", "x"),
    ("ᴝ", "sideways", "u", "x"),
    ("ᴞ", "sideways", "udieresis", "x"),
    ("ᴟ", "sideways", "ɯ", "x"),
    ("ᴖ", "attach", "o", ("x", [(-BIG, -BIG, BIG, 442)], [])),
    ("ᴗ", "turn", "ᴖ", "x"),
    ("ᵼ", "bar", "ɩ", ("x", None, "all", (80, 110))),
    ("ᵿ", "bar", "ʊ", ("x", None, "all", (85, 85))),
    ("ᵆ", "superior", "ᴂ", None),
    ("ᵎ", "superior", "ᴉ", None),
    ("ᵔ", "superior", "ᴖ", None),
    ("ᵕ", "superior", "ᴗ", None),
    ("ᵙ", "superior", "ᴝ", None),
    ("ᵸ", "superior", "uni043D", None),
    # ᵫ (2026-12-20, after Charis; the designer: the whole u seen,
    # unbroken): e's left bowl against u's right stem, only the foot
    # serif's right arm cut
    ("ᵫ", "attach", "u", ("x", [(926, -BIG, BIG, 49)],
                          [("e", (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, 804, 0))], 804 + 922)),
    # Phase 11 (2026-12-18): Phonetic Extensions Supplement retroflex hooks
    # (U+1D8F-1D9A): ᶏ ᶐ ᶑ prolong the right stem via hook (as ɖ ɭ ɳ); ᶖ ᶙ keep
    # their full bottom serif and drop retroflex_tail from its right end; ᶕ
    # exits the right end of ə's crossing stroke; ᶗ keeps ɔ's lower-left curve
    # and drops the hook from the left; ᶒ ᶓ ᶔ ᶘ ᶚ turn down via retroflex_tail.
    ("ᶏ", "attach", "a", retroflex_tail(835, 14, 62, "right", w_stem=105, rx_in=65, ry_in=68, y_bot=-420, hook_depth=260, sx=0.70, cuts=[(840, -BIG, BIG, 120)])),
    ("ᶐ", "attach", "ɑ", retroflex_tail(918, 24, 48, "right", w_stem=105, rx_in=65, ry_in=68, y_bot=-420, hook_depth=260, sx=0.70, cuts=[(923, -BIG, BIG, 100)])),
    ("ᶑ", "hook", "ɗ", ("x", "down-right", "last", 48, 0, 200)),
    ("ᶒ", "attach", "e", retroflex_tail(530, 16, 60, "right", w_stem=105, rx_in=80, ry_in=76, y_bot=-420, sx=0.70, cuts=[(530, -BIG, BIG, 280)])),
    ("ᶓ", "attach", "ɛ", retroflex_tail(520, 8, 48, "right", w_stem=105, rx_in=80, ry_in=76, y_bot=-420, sx=0.70, cuts=[(520, -BIG, BIG, 300)])),
    ("ᶔ", "attach", "ɜ", retroflex_tail(360, 8, 48, "left", w_stem=105, rx_in=85, ry_in=76, y_bot=-420, sx=0.70, cuts=[(-BIG, -BIG, 360, 300)])),
    ("ᶕ", "attach", "ə", retroflex_tail(810, 380, 48, "right", w_stem=105, rx_in=115, ry_in=85, y_bot=-420, hook_depth=280, sx=0.70, cuts=[])),
    ("ᶖ", "attach", "i", retroflex_tail(425, 24, 48, "right", w_stem=105, rx_in=65, ry_in=68, y_bot=-420, sx=0.70, cuts=[(430, -BIG, BIG, 100)])),
    ("ᶗ", "attach", "ɔ", ("x", [], [("poly", didot_retroflex_poly(125, 230, 200, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("ᶘ", "attach", "uni0283", retroflex_tail(120, -604.5, 47, "left", w_stem=105, rx_in=85, ry_in=74, y_bot=-920, hook_depth=220, sx=0.68, cuts=[(-BIG, -BIG, 120, -200)])),
    ("ᶙ", "attach", "u", retroflex_tail(980, 24, 48, "right", w_stem=105, rx_in=65, ry_in=68, y_bot=-420, sx=0.70, cuts=[(985, -BIG, BIG, 100)])),
    ("ᶚ", "attach", "uni0292", retroflex_tail(600, -410.5, 47, "left", w_stem=105, rx_in=90, ry_in=74, y_bot=-840, hook_depth=260, sx=0.70, cuts=[(-BIG, -BIG, 600, 200)])),
    # Phase 11 palatal hooks (U+01AB ƫ, U+1D80-1D8E ᶀ-ᶎ, U+1DAA ᶪ, U+1DB5 ᶵ;
    # 2026-12-18): left-curling Didot teardrop harmonized with retroflex hooks
    # (w_stem=105, sx=0.70, y_bot=-420). ᶀ ᶈ ᶊ drop straight from the lower-
    # right bowl; ᶃ ᶋ bridge right from the stem/link to clear descenders; the
    # rest turn down from the bottom-right serif/exit foot; ᶪ ᶵ are superiors.
    ("ᶀ", "attach", "b", ("x", [], [("poly", didot_palatal_poly(878, 983, 210, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("ᶁ", "attach", "d", palatal_tail(945, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(950, -BIG, BIG, 100)])),
    ("ᶂ", "attach", "f", palatal_tail(415, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(420, -BIG, BIG, 100)])),
    ("ᶃ", "attach", "g", palatal_tail(1235, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=790)),
    ("ᶄ", "attach", "k", palatal_tail(985, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(990, -BIG, BIG, 100)])),
    ("ᶅ", "attach", "l", palatal_tail(410, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(415, -BIG, BIG, 100)])),
    ("ᶆ", "attach", "m", palatal_tail(1525, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(1530, -BIG, BIG, 100)])),
    ("ᶇ", "attach", "n", palatal_tail(995, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(1000, -BIG, BIG, 100)])),
    ("ᶈ", "attach", "p", ("x", [], [("poly", didot_palatal_poly(868, 973, 210, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("ᶉ", "attach", "r", palatal_tail(415, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(420, -BIG, BIG, 100)])),
    ("ᶊ", "attach", "s", ("x", [], [("poly", didot_palatal_poly(623, 728, 210, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("ᶋ", "attach", "uni0283", palatal_tail(720, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=350)),
    ("ƫ", "attach", "t", palatal_tail(460, 27.5, 83, w_stem=105, rx_in=80, ry_in=76, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(460, -BIG, BIG, 280)])),
    ("ᶌ", "attach", "v", palatal_tail(515, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=475)),
    ("ᶍ", "attach", "x", palatal_tail(960, 28, 56, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(965, -BIG, BIG, 100)])),
    ("ᶎ", "attach", "z", ("x", [], [("poly", didot_palatal_poly(715, 820, 100, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("Ᶎ", "attach", "Z", ("c", [], [("poly", didot_palatal_poly(1135, 1260, 120, 0, 420, sx=0.78), (0, 0), (1, 1, 0, 0))])),
    ("ᶎ.sc", "attach", "z.sc", ("s", [], [("poly", didot_palatal_poly(808, 918, 100, 0, 420, sx=0.72), (0, 0), (1, 1, 0, 0))])),
    ("ᶪ", "superior", "ᶅ", None),
    ("ᶵ", "superior", "ƫ", None),
    # Phase 11 IPA Extensions (U+0250-02AF remaining 24 + Ʇ U+A7B1 + ʇ.sc; 2026-12-18)
    ("ʇ", "turn", "t", "x"),
    ("Ʇ", "turn", "T", "c"),
    ("ʇ.sc", "turn", "t.sc", "s"),
    ("ʖ", "turn", "ʕ", "c"),
    ("ʚ", "mirror", "ɞ", None),
    ("ʠ", "hook", "q", ("x", "up-right", "last", 800, 0, 200)),
    ("ɼ", "attach", "r", ("x", [(-BIG, -BIG, BIG, 150)],
                          [("p", (-BIG, -BIG, 600, -100), (210, 0), (1, 1, 226, 0)),
                           ("rect", (226, -150, 390, 200), (0, 0), (1, 1, 0, 0))])),
    ("ɿ", "attach", "p", ("x", [(-BIG, -100, BIG, BIG)],
                          [("rect", (210, -150, 374, 318), (0, 0), (1, 1, 0, 0)),
                           ("f", (-BIG, 920, BIG, BIG), (394, 1512), (-1, 1, 210, 900))], 660)),
    ("ʅ", "attach", "uni0283", ("x", [(-BIG, -BIG, BIG, BIG)],
                                [("uni0283", (-BIG, 884, BIG, BIG), (411, 1512), (-1, 1, 490, 900)),
                                 ("uni0283", (-BIG, -BIG, BIG, 280), (411, 0), (-1, 1, 490, 0))], 1060)),
    ("ʗ", "attach", "c", ("x", [(-BIG, -BIG, BIG, 430)],
                          [("c", (-BIG, -BIG, BIG, 432), (0, 0), (1, 1, 0, -596)),
                           ("rect", (96, -168, 280.5, 434), (0, 0), (1, 1, 0, 0))])),
    ("ɷ", "attach", "omega", ("x", [(-BIG, 440, 460, BIG), (643, -BIG, BIG, BIG), (-BIG, 680, BIG, BIG)],
                              [("omega", (-BIG, -BIG, 645, 445), (643, 0), (-1, 1, 643, 0)),
                               ("omega", (460, 440, 645, 680), (643, 0), (-1, 1, 643, 0)),
                               ("poly", didot_omega_cap(92.3, 242.9, 1043.1, 1193.7, 440, 900, 48),
                                (0, 0), (1, 1, 0, 0))], 1286)),
    ("ʆ", "attach", "uni0283", ("x", [(-BIG, -BIG, BIG, -80)],
                                didot_esh_curl_pieces(247, 411, -80, **ESH_CURL["Regular"]), 800)),
    # tone six, OI, reversed esh loop, ezh with tail, inverted glottal stop with stroke (2026-12-22)
    *((ch, *recipe) for ch, recipe in last_b_recipes("Regular").items()),
    # middle-Welsh LL and V, Y with loop (2026-12-22)
    *((ch, *recipe) for ch, recipe in welsh_recipes("Regular").items()),
    # ȡ ȴ ȵ ȶ (2026-12-22): ʆ's curl mirrored, standing
    # on the baseline (the designer), the serif or t's exit cut away
    *((ch, "attach", base, ("x", cuts, didot_foot_curl_pieces(l, r, overlap=26, **foot_curl("Regular", ch))
        # the slit between ȡ's bowl and its tail, closed at its top
        + [("poly", [(716, 105), (746, 105), (780, 200), (752, 200)], (0, 0), (1, 1, 0, 0))] * (ch == "ȡ"), r + 310))
      for ch, base, l, r, cuts in (
          ("ȡ", "d", 766, 930, [(766, -BIG, BIG, 200)]),
          ("ȴ", "l", 220, 384, [(-BIG, -BIG, BIG, 200)]),
          ("ȵ", "n", 806, 970, [(650, -BIG, BIG, 200)]),
          ("ȶ", "t", 230, 392, [(-BIG, -BIG, BIG, 200), (392, -BIG, BIG, 500)]))),
    ("ʓ", "attach", "uni0292", ("x", [(-BIG, -450, 580, 120)],
                                [("curl", {"at": ("pt", 580, -396, 76), "dir": 180, "turn": "cw",
                                           "r": (175, 145), "sweep": 185, "ball": 0, "t": (110, 56)},
                                  (0, 0), (1, 1, 0, 0)),
                                 ("curl", {"at": ("pt", 580, -106, 56), "dir": 0, "turn": "cw",
                                           "r": (350, 430), "sweep": 88, "ball": 0, "t": (110, 56), "lead": 10},
                                  (0, 0), (1, 1, 0, 0))])),
    ("ʮ", "attach", "uni0265", ("x", [(-BIG, 560, 540, BIG)],
                                [("poly", didot_fishhook_top(202, 366, 560, 900, sx=0.80),
                                  (0, 0), (1, 1, 0, 0))])),
    ("ʯ", "attach", "ʮ", ("x", [(640, -BIG, BIG, -210)],
                          [("poly", didot_retroflex_poly(882, 1046, -50, -220, 392, sx=0.92),
                            (0, 0), (1, 1, 0, 0))], 1400)),
    ("ʬ", "attach", "w", ("x", [(-BIG, -BIG, BIG, BIG)],
                          [("uni02B7", (-BIG, -BIG, BIG, BIG), (22, 641), (1.20, 1.20, 80, 0)),
                           ("uni02B7", (-BIG, -BIG, BIG, BIG), (22, 1149), (1.20, 1.20, 80, 1434))], 1134)),
    ("ʭ", "attach", "H", ("c", [(-BIG, -BIG, BIG, BIG)],
                          [("rect", (90, 338, 950, 434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (90, 0, 206, 342), (0, 0), (1, 1, 0, 0)),
                           ("rect", (834, 0, 950, 342), (0, 0), (1, 1, 0, 0)),
                           ("rect", (90, 1338, 950, 1434), (0, 0), (1, 1, 0, 0)),
                           ("rect", (90, 1000, 206, 1342), (0, 0), (1, 1, 0, 0)),
                           ("rect", (834, 1000, 950, 1342), (0, 0), (1, 1, 0, 0))], 1040)),
    ("ʣ", "attach", "d", ("x", [(930, -BIG, BIG, 100)],
                          [("z", (-BIG, -BIG, BIG, BIG), (104, 0), (1, 1, 895, 0))], 895 + 830)),
    ("ʤ", "attach", "d", ("x", [(930, -BIG, BIG, 100)],
                          [("uni0292", (-BIG, -BIG, BIG, BIG), (248, 0), (1, 1, 875, 0))], 875 + 862)),
    ("ʥ", "attach", "d", ("x", [(930, -BIG, BIG, 100)],
                          [("uni0291", (-BIG, -BIG, BIG, BIG), (104, 0), (1, 1, 895, 0))], 895 + 771)),
    ("ʦ", "attach", "t", ("x", [(600, -BIG, BIG, 300)],
                          [("s", (-BIG, -BIG, BIG, BIG), (126, 0), (1, 1, 588, 0))], 588 + 714)),
    ("ʧ", "attach", "t", ("x", [],
                          [("uni0283", (-BIG, -BIG, BIG, BIG), (247, 0), (1, 1, 625, 0)),
                           ("rect", (540, 836, 660, 884), (0, 0), (1, 1, 0, 0))], 625 + 504)),
    ("ʨ", "attach", "t", ("x", [],
                          [("uni0255", (-BIG, -BIG, BIG, BIG), (96, 0), (1, 1, 625, 0))], 625 + 773)),
    ("ʩ", "attach", "f", ("x", [(394, -BIG, BIG, 100)],
                          [("eng", (-BIG, -BIG, BIG, BIG), (226, 0), (1, 1, 730, 0)),
                           ("rect", (540, 836, 750, 884), (0, 0), (1, 1, 0, 0))], 730 + 868)),
    ("ʪ", "attach", "l", ("x", [(475, -BIG, BIG, 100)],
                          [("s", (-BIG, -BIG, BIG, BIG), (126, 0), (1, 1, 455, 0))], 455 + 714)),
    ("ʫ", "attach", "l", ("x", [(384, -BIG, BIG, 100)],
                          [("z", (-BIG, -BIG, BIG, BIG), (104, 0), (1, 1, 355, 0))], 355 + 830)),
    # Phase 11 Spacing Modifier Letters (U+02B0-02FF, 36 glyphs; 2026-12-19)
    ("ʺ", "double", "uni0374", -60),
    ("ʾ", "attach", "space", ("x", [], [("ring", (440, -BIG, BIG, BIG), (555, 1028), (1.14, 1.14, 220, 920))], 440)),
    # long s with diagonal and high stroke, a with half ring, o with low ring, v with curl (2026-12-22)
    *((ch, *recipe) for ch, recipe in mark_recipes("Regular").items()),
    ("ʿ", "attach", "space", ("x", [], [("ring", (-BIG, -BIG, 440, BIG), (325, 1028), (1.14, 1.14, 220, 920))], 440)),
    ("˒", "attach", "space", ("x", [], [("ring", (440, -BIG, BIG, BIG), (555, 1258), (1.10, 1.10, 220, 442))], 440)),
    ("˓", "attach", "space", ("x", [], [("ring", (-BIG, -BIG, 440, BIG), (325, 1258), (1.10, 1.10, 220, 442))], 440)),
    ("ˍ", "attach", "space", ("x", [], [("macron", (-BIG, -BIG, BIG, BIG), (440, 1178), (1.0, 1.0, 370, -216))], 740)),
    ("ˎ", "attach", "space", ("x", [], [("grave", (-BIG, -BIG, BIG, BIG), (399, 1054), (0.90, 0.90, 230, -440))], 460)),
    ("ˏ", "attach", "space", ("x", [], [("acute", (-BIG, -BIG, BIG, BIG), (481, 1054), (0.90, 0.90, 230, -440))], 460)),
    ("˴", "attach", "space", ("x", [], [("grave", (-BIG, -BIG, BIG, BIG), (399, 1054), (0.90, 0.90, 230, 550))], 460)),
    ("˵", "attach", "space", ("x", [], [("grave", (-BIG, -BIG, BIG, BIG), (399, 1054), (0.90, 0.90, 221.3, 550)),
                                        ("grave", (-BIG, -BIG, BIG, BIG), (399, 1054), (0.90, 0.90, 478.7, 550))], 700)),
    ("˶", "attach", "space", ("x", [], [("hungarumlaut", (-BIG, -BIG, BIG, BIG), (550, 1056), (0.90, 0.90, 350, 550))], 700)),
    ("˷", "attach", "space", ("x", [], [("tilde", (-BIG, -BIG, BIG, BIG), (440, 1181), (0.90, 0.90, 360, -188))], 720)),
    ("ˬ", "attach", "space", ("x", [], [("caron", (-BIG, -BIG, BIG, BIG), (439, 1060), (0.90, 0.90, 340, -440))], 680)),
    ("˸", "attach", "space", ("x", [], [("period", (-BIG, -BIG, BIG, BIG), (264, -24), (1, 1, 264, 480)),
                                        ("period", (-BIG, -BIG, BIG, BIG), (264, 232), (1, 1, 264, 1434))], 528)),
    *((ch, op, src, band) for ch, (op, src, band) in spacing_mod_geometric(bold=False).items()),
    # Phase 11 Modifier Tone Letters (U+A700-A71F excl. ꜛ ꜜ, 30 glyphs; 2026-12-19)
    ("ꜝ", "attach", "space", ("x", [], [("exclam", (-BIG, -BIG, BIG, BIG), (282, -24), (0.58, 0.58, 220, 650))], 440)),
    ("ꜞ", "attach", "space", ("x", [], [("exclamdown", (-BIG, -BIG, BIG, BIG), (282, -479), (0.58, 0.58, 220, 535))], 440)),
    ("ꜟ", "attach", "space", ("x", [], [("exclamdown", (-BIG, -BIG, BIG, BIG), (282, 943), (0.58, 0.58, 220, 180))], 440)),
    *((ch, op, src, band) for ch, (op, src, band) in modifier_tone_geometric(bold=False).items()),
    # Phase 11 Latin Extended-G (U+1DF00-1DF1E, 31 glyphs; 2026-12-19..20)
    # Pure transforms: mirror / turn
    ("𝼁", "mirror", "ɡ", None),
    ("𝼂", "turn", "ɢ", "x"),
    ("𝼃", "mirror", "k", None),
    ("𝼇", "mirror", "ŋ", None),
    ("𝼐", "turn", "ᴋ", "x"),
    # Feng digraph with trill (U+1DF00): native f top-right arch+ball at wave 3
    ("𝼀", "attach", "ʩ", ("x", [(594, 1150, BIG, BIG)],
                          didot_feng_trill_pieces(595, 810, 1020, 1226,
                                                  y_top=1512, y_dip=1375, hair=48,
                                                  t_cusp=72, base="uni02A9"))),
    # Belt additions: 𝼄 (ʟ with belt), 𝼆 (turned y with continued right-leg belt)
    ("𝼄", "attach", "ʟ", ("x", [], [
        ("curl", {"at": ("pt", 250, 440, 52), "dir": 180, "turn": "cw",
                  "r": (155, 122), "sweep": 195, "ball": 26, "t": (82, 52), "lead": 0}, (0, 0), (1, 1, 0, 0)),
        ("rect", (240, 414, 620, 466), (0, 0), (1, 1, 0, 0)),
    ])),
    ("𝼆", "attach", "ʎ", ("x", [], didot_turned_y_belt_pieces(646.9, 824.8, 484.3, 661.9, bold=False))),
    # Double bars on esh (U+1DF0B-1DF0C)
    ("𝼋", "attach", "uni0283", ("x", [], didot_double_bar_pieces(227, 391, 350, 560, over=168, t=56))),
    ("𝼌", "attach", "uni0286", ("x", [], didot_double_bar_pieces(287, 451, 350, 560, over=168, t=56))),
    # Curls: 𝼍 (ʇ), 𝼎 (ʖ), 𝼏 (ʗ), 𝼞 (s with curl)
    ("𝼍", "attach", "uni0287", ("x", [(-BIG, -BIG, BIG, -90)],
                                didot_smooth_curl_pieces(358, 520, -90, y_bot=-385, y_top=-55, rx_left=225,
                                                         x_exit_dx=160, y_exit=-385, hair=52, t_left=105, t_exit=96))),
    ("𝼎", "attach", "uni0296", ("x", [(-BIG, -100, 480, 460)],
                                didot_s_curl_pieces(480, 3, 61, x_lo=133, x_exit_out=850,
                                                    y_top=290, y_exit=-30, t_left=102, t_hair=52, t_exit=96))),
    ("𝼏", "attach", "uni0297", ("x", [(556, -BIG, BIG, -196)],
                                didot_ring_curl_pieces(556, -612, -554, 425, 110, 800, -260, -431, -830, 52, 84))),
    ("𝼞", "attach", "s", ("x", [(-BIG, -100, 408.0, 345.0)],
                          didot_s_cross_curl_pieces(408.0, -16.0, 32.0, 96.0, 315.0, 680.6,
                                                    -45.0, 94.0, 48.0, 66.0, peak_ratio=0.51))),
    # L with fishhook (U+1DF11)
    ("𝼑", "attach", "l", ("x", [],
                          [("r", (350, 500, BIG, BIG), (370, 0), (1, 1, 364, 0))], 830)),
    # Retroflex hooks (9 glyphs)
    ("𝼅", "attach", "uni026E", retroflex_tail(707, -410.5, 47, "left", w_stem=105, rx_in=90, ry_in=74, y_bot=-840, hook_depth=260, sx=0.70, cuts=[(364, -BIG, 707, 160), (320, -BIG, 366, 0)])),
    ("𝼈", "hook", "ɺ", ("x", "down-right", "last", 48, 0, 200)),
    ("𝼉", "hook", "ƭ", ("x", "down-right", "first", 290, 20, 400)),
    ("𝼊", "attach", "exclam", ("x", [],
                               [("poly", didot_retroflex_poly(229.5, 334.5, 115, 0, 420, sx=0.72), (0, 0), (1, 1, 0, 0))], 540)),
    ("𝼙", "attach", "uni02A4", retroflex_tail(1227, -410.5, 47, "left", w_stem=105, rx_in=90, ry_in=74, y_bot=-840, hook_depth=260, sx=0.70, cuts=[(910, -BIG, 1227, 160), (840, -BIG, 912, 0)])),
    ("𝼚", "attach", "uni0268", retroflex_tail(425, 24, 48, "right", w_stem=105, rx_in=65, ry_in=68, y_bot=-420, sx=0.70, cuts=[(430, -BIG, BIG, 100)])),
    ("𝼛", "attach", "o", ("x", [], [("poly", didot_retroflex_poly(120, 225, 220, 0, 420, sx=0.70), (0, 0), (1, 1, 0, 0))])),
    ("𝼜", "attach", "uni02A7", retroflex_tail(498, -604.6, 45.4, "left", w_stem=105, rx_in=85, ry_in=74, y_bot=-925, hook_depth=215, sx=0.68, cuts=[(-BIG, -BIG, 498, -200)])),
    # 𝼝: c's lower stroke turning down into a retroflex stem straight below
    # c's ball (2026-12-20); c measured as recipe_bands.c_hook_measure reads it
    # (undo frame): measure again if c changes
    ("𝼝", "attach", "c", didot_c_hook(641.0, (-0.6, 0.299), (56.5, 0.374), (-4.0, 52.4), 830, 105, -420, 0.70)),
    # Palatal hooks (7 glyphs)
    ("𝼒", "attach", "uni02A4", palatal_tail(1930, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=1560)),
    ("𝼓", "attach", "uni026C", palatal_tail(410, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(415, -BIG, BIG, 100)])),
    ("𝼔", "attach", "eng", palatal_tail(1275, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=900)),
    ("𝼕", "attach", "uni0279", palatal_tail(685, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(690, -BIG, BIG, 100)])),
    ("𝼖", "attach", "uni027E", palatal_tail(415, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, cuts=[(420, -BIG, BIG, 100)])),
    ("𝼗", "attach", "uni02A7", palatal_tail(1098, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=728, width=1240)),
    ("𝼘", "attach", "uni0292", palatal_tail(1303, 24, 48, w_stem=105, rx_in=65, ry_in=64, y_bot=-420, hook_depth=320, sx=0.70, x_from=933)),
]

# sidebearing changes (left, right) after the recipe, where what it added
# (a hook, tail, curl) left the letter set otherwise beside its neighbours
# than the references set it against its base: scripts/quality/
# derived_spacing.py, each side moved to the references' median (2026-10-21).
# The Regular's only (main): the Bold fits its sides to the Regular's, the
# italics are measured on their own (their ITALIC_SIDEBEARINGS).
# Most hooks were counted into the advance (ɗ ɖ ɳ ʐ); ƴ's curl and the
# hooks of Ɓ Ɗ Ƥ ran into their neighbours. ƴ: not to the median (+355 left
# a hole in ƴaƴa) but +160, its ball clear of the a (chosen from renders).
# ɾ: none since it keeps r's foot slab (2026-11-04; -120 for the cut foot).
SPACING = {
    "ɗ": (0, -270), "ɖ": (0, -175), "ɭ": (0, -205), "ɳ": (0, -195), "ɻ": (0, -180), "ɠ": (0, -305), "ʐ": (0, -440),
    "ʈ": (0, -130), "ƭ": (0, -140), "ʄ": (0, -195), "ʝ": (0, -110), "ʑ": (0, -100), "ɕ": (0, -75),
    "ɚ": (0, -110), "ʂ": (-55, 0), "ʃ": (-145, -140), "ʒ": (145, 0), "ƴ": (0, 125),
    "Ɓ": (340, 0), "Ɗ": (340, 0), "Ƥ": (340, 0), "Ɦ": (340, 0), "Ƭ": (-235, 0), "Ƈ": (0, -125), "ƈ.sc": (0, -85), "Ƙ": (0, -105),
    "Ʀ": (0, -85), "Ʋ": (0, -80),
    # ɞ: o's half out left of ɜ's advance, room made for it (lsb -95 -> 76)
    "ɞ": (171, 0),
    # ɉ's bar out right as in Charis and Libertinus, ᵽ's across the bowl
    # standing out right as in Charis and Noto, Ɲ's hook grown left
    # (the designer, 2026-11-27, T12): room for both
    "ɉ": (0, 60), "ᵽ": (0, 60), "Ɲ": (110, 0), "ɫ": (45, 45),
    "ᵿ": (15, 15),
    # Phase 11 retroflex hooks (2026-12-18): restore base advance widths so the
    # right-hanging hook overhangs like ɖ/ɭ/ɳ (and matches Charis SIL)
    "ᶏ": (0, -260), "ᶐ": (0, -255), "ᶒ": (0, -40), "ᶓ": (0, -100),
    "ᶕ": (0, -260), "ᶖ": (0, -255), "ᶙ": (0, -255),
    # Phase 11 palatal hooks (2026-12-18): tighten ƫ after cutting t's exit tail
    "ƫ": (0, -80), "ᶃ": (0, -50),
    # Phase 11 IPA Extensions (2026-12-18)
    "ʆ": (60, 0), "ʠ": (0, -250), "ɿ": (290, 0), "ʮ": (100, 0), "ʯ": (0, -140),
    # Phase 11 Latin Extended-G (2026-12-19)
    "𝼈": (0, -120), "𝼚": (0, -255), "𝼝": (0, -60),
}

# Small caps with f's hook mirrored on their stem (up-left): the hook ran
# into the letter before (huɗu), and room enough for it whole broke the word
# in two. Per style how much nearer the stem the hook's arch and ball stand,
# and the room made for them on the left (derive.short_hook). The designer,
# 2026-12-28, on proofs/2026-12/touching-pairs-2026-12-28.pdf: the shorter
# hook (A), not the hook as drawn with 238 of room.
SHORT_HOOK = {"Regular": (100, 130), "Bold": (110, 160)}
SHORT_HOOKED = ("ɓ.sc", "ɗ.sc")

# letters made from a wider base whose bowl, left of the last stem, is
# narrowed by the factor towards it (the stem and its serifs unchanged,
# the left side bearing kept, the advance shortened by as much), and the
# letter whose marks above they take (the base's are over its ascender).
# ɑ from d: 1.18 times a's ink width, Charis and Libertinus 1.10-1.13;
# at 0.93 1.12 (2026-11-02).
NARROW = {"ɑ": (0.93, "q")}

# the derived letters whose curves are made smooth between these heights
# after they are built (smooth_curves)
SMOOTH_CURVES = {"Ƭ": (1300, 1400), "ⱳ.sc": (900, 960)}
# attach recipes rounded smoothly (derive.draw_path's smooth): ₾'s C is
# scaled onto the baseline, and rounded point by point the Bold Italic's
# 15-unit handle after the arm's inner line turned 2.1 degrees off it
# and the modifier letters whose smooth nodes the scaling turned 2-3
# degrees off (phase 11, 2026-12-17), their subscripts ᵣ ᵩ ᵪ and extIPA
# modifiers 𐞑 𐞒 𐞞 𐞣 𐞦 𐞨 (2026-12-18) with them
ROUND_SMOOTHLY = {"₾", "ᵜ", "ʳ", "ʴ", "ʵ", "ᵟ", "ᵠ", "ᵡ", "ᶾ", "ᵣ", "ᵩ", "ᵪ", "𐞑", "𐞒", "𐞞", "𐞣", "𐞦", "𐞨",
                  "ʾ", "ʿ", "˒", "˓", "ꜝ", "ꜞ", "ꜟ",
                  "ɀ",  # its ball's short handles in the italics (5 degrees off rounded, 2026-12-22)
                  "Ȣ", "ȣ", "ᴽ"}  # Ȣ ȣ ᴽ: the 8 stretched, the line into the ball 15 units (2.2 degrees off rounded)
# drawn whole, nothing of their source kept but its anchors, scaled to their width
DRAWN_WHOLE = {"ɣ", "ɤ"}
# the letters enlarged with an open loop at the foot (derive.open_loop)
OPEN_LOOPS = {"Ɣ", "Ɤ", "ɣ.sc", "ɤ.sc"}
# and those whose counter the bolds' weighting flattened, drawn after their source's (make_bold)
SOURCE_LOOPS = ("uni0263.sc", "uni02E0", "u10791")
# an enlarged letter with a part beyond its body (ʛ's curl over ɢ's top):
# scaled into the fit band as the plain letter would be, not by its own ink
ENLARGE_LIKE = {"ʛ": "g.sc"}

# the lining figures' sides (space_figures.py): each side's optical space
# over the figure height, as units beyond a base, the 0's sides less its
# own amounts here (a fixed point: a rerun finds the same base; the 0 was
# set once to its approved sides, 91 and 1172, from which it holds).
# Equal sides (the rule until 2026-11-14) set the figures 0.2 H-gaps tighter
# than any of seven references (pair gap over H H: Myia 0.90, references
# 1.02-1.41, median 1.10) and gave the open and diagonal sides too little
# against the round ones (4 left, 7 both); measured on proportional pairs
# (scripts/quality/figure_pairs.py: least squares over the 100 pairs, each side
# to the references' median), rounded to 5. The foot floor still holds.
# Chosen on proofs/2026-11/figures-sides-2026-11-14.pdf.
FIGURE_SIDES = {
    "zero": (-5, 25), "one": (150, 155), "two": (60, 55), "three": (75, 55), "four": (125, 105),
    "five": (25, 60), "six": (20, 60), "seven": (85, 75), "eight": (0, 40), "nine": (30, 35),
}

# The lowercase's sides, (left, right) in units added by letter (the designer,
# 2026-12-23, form B of proofs/2026-12/lowercase-sides-trial-2026-12-23.pdf): the straight
# letters stood loose on the left, the rounds and the open right sides tight, against the five
# references. respace.side_table gives them to the letters shaped alike, and undo() takes them off
# for the recipes
LOWER_SIDES = {
    "a": (20, -23), "b": (-9, 7), "c": (20, 28), "d": (20, -11), "e": (20, 17), "h": (-9, -11),
    "i": (-1, -11), "j": (12, 0), "k": (-9, -18), "l": (-9, -11), "m": (-9, -11), "n": (-9, -11), "o": (20, 7),
    "p": (-9, 7), "q": (20, 0), "r": (-9, 42), "s": (12, 10), "t": (-18, 0), "u": (-9, -11),
    "v": (8, 24), "w": (5, 12), "x": (0, -14), "æ": (20, 17), "œ": (20, 17), "ð": (20, 7), "ŧ": (-18, 0),
    "ę": (20, 17),
    "ỽ": (8, 24),
    # shaped on the right as j or a by chance only (2026-12-23)
    "đ": (20, -11), **{c: (20, 0) for c in "ɖɗᶑɋ"}, "ɉ": (12, 0), "ⱨ": (-9, -11), "ᶏ": (20, -11),
    # the capitals (the designer, 2026-12-23, form A of
    # proofs/2026-12/capitals-sides-trial-2026-12-23.pdf): the straight ones stood looser
    # than in any reference, the rounds in range
    **{c: (-14, 0) for c in "BDEFKLPR"}, "H": (-14, -14), "I": (-14, -14), "M": (-14, -14),
    "N": (-14, 0), "S": (-20, -10), "T": (-14, -10), "U": (-8, -2), "Z": (-14, -5),
    # the old-style figures (the designer, 2026-12-25,
    # proofs/2026-12/oldstyle-figures-regular-trial-2026-12-25.pdf, the 4's right from
    # oldstyle-four-five-2026-12-25.pdf, step C; the pair 4 5 is kerned in the UFO, 70
    # at most: more reads as a space in a PDF); the
    # tabular forms stay as they are
    "zerooldstyle": (-10, -10), "oneoldstyle": (27, 40), "twooldstyle": (16, 6), "threeoldstyle": (76, -10),
    "fouroldstyle": (23, 80), "fiveoldstyle": (10, 53), "sixoldstyle": (-4, 42), "sevenoldstyle": (35, 30),
    "eightoldstyle": (35, 10), "nineoldstyle": (-10, -10), "zerooldstyle.zero": (-10, -10),
    # kinds of character that stood outside the references' range (the designer, 2026-12-26,
    # proofs/2026-12/kinds-sides-trial-2026-12-26.pdf); each value holds what the letter's
    # shape gave it before
    # Cyrillic: the straight sides as n's
    "и": (-9, -11), "н": (-9, -11), "п": (-9, -11), "ш": (-9, -11), "џ": (-9, -11), "м": (-9, -11),
    "ы": (-9, -11), "в": (-9, 0), "г": (-9, 0), "ь": (-9, 0), "ю": (-9, 0), "ґ": (-9, 0), "ц": (-9, 0),
    "щ": (-9, 0), "њ": (-9, 0), "л": (0, -11), "я": (0, -11), "ч": (0, -11), "ғ": (-9, 0), "ң": (-9, 0),
    # phonetic letters and modifiers
    "ɤ": (-31, 0), "ɥ": (-9, -13), "ɬ": (0, -55), "ɹ": (10, -9), "ɻ": (18, 0), "ɽ": (-9, 27),
    "ʀ": (-9, -50), "ʁ": (-9, -42), "ʋ": (-9, -45), "ʏ": (-33, -30), "ʒ": (-59, 0), "ʘ": (-22, 0),
    "ʡ": (-15, 0), "ʢ": (0, -35), "uni02E4": (0, -22), "uni02BC": (-45, -60),
    # signs
    "uni2116": (0, -260), "endash": (0, 26), "emdash": (0, 26),
}

# Common pairs of letters outside the references' range, moved to its nearer edge, no pair
# opened past 90 (a PDF reader takes more for a space): units on top of the kerning the pair has
# (common_kerning.py; the designer, 2026-12-26,
# proofs/2026-12/common-pairs-trial-2026-12-26.pdf). T O, O T, L O, L G, T G and D T stay as they
# stood: by the measure too tight, by eye right
COMMON_PAIRS = {
    # ɔ ə after x k: further than in any reference (A, the designer, 2026-12-28, loose-trial-2026-12-28.pdf)
    "xɔ=": -55, "kɔ=": -33, "kə=": -33,
    # ɔ after a round or r, and after ŋ: nearer than in any reference (A, the designer, 2026-12-28, audit-trial-2026-12-28.pdf)
    "pɔ=": 42, "bɔ=": 42, "rɔ=": 42, "ŋɔ=": 28,
    "DZ": 26, "FU": 37, "HJ": 34, "IJ": 33, "KT": -73,
    "Lo": 25, "Oz": 38, "PT": 47, "RJ": 41, "TU": 40, "Tf": 38, "Tw": -28, "Vs": -70,
    "cy": -29, "gg": -61, "ks": -20, "rh": -30, "tx": -57, "xa": -21,
    "xt": -26, "yg": -35,
    # judged again with the references' composites at their size, 2026-12-26
    # (common-pairs-trial-2-2026-12-26.pdf); Ľ its own glyph alone
    "71": 50, "ĽT": 53,
    # letters beside signs, 2026-12-26 (sign-pairs-trial-2026-12-26.pdf)
    "r”": -74, "t”": -70, "K“": -61, "c”": -53, "K”": -49, "-g": -47, "g)": -46, "0-": -45, "g.": -26,
    "r-": -22, "Ľ’": 78,
    # Cyrillic с and Greek Κ as c and K (the Regular does not run kern_twins.py itself)
    "с”": -53, "Κ“": -61, "Κ”": -49,
    # all but touching (scripts/quality/nearest.py), quotes, accents, African letters, 2026-12-26
    # (near-touches-, quotes-accents-, opening-quotes- and opening-quotes-bold-italic-trial-2026-12-26.pdf)
    "Tv": 15, "gt": 22, "h’": -30, "ky": -28, "kɔ": -45, "k’": -98, "m’": -30, "n’": -30, "q»": 15, "q›": 15,
    "tɔ": -20, "x’": -30, "z’": -60, "Ƒo": -45, "Аж": 12, "Дж": 35, "Ду": 37, "Дя": 22, "Жж": 25, "Хж": 27,
    "Цж": 27, "Цу": 42, "Шж": 12, "Щж": 25, "Щу": 42, "аж": 20, "жж": 37, "кж": 37, "хж": 37, "цж": 15,
    "щж": 25, "іж": 15, "Fĭ": 12, "Fǐ": 15, "Pȋ": 12, "Væ": -33, "Yắ": 20, "ίζ": 22,
    "ίλ": 30,
    "х’": -30,
    # the last quotes beside letters, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
    "e’": -24, "g’": -41, "v’": -23, "е’": -24,
    # brackets beside Cyrillic and Greek, the small yi beside itself, quotes beside the Latin letters
    # Cyrillic and Greek ones are drawn as, with those, 2026-12-27 (brackets-yi-latin-twins-trial-2026-12-27.pdf)
    "(д=": -48, "(ђ=": -77, "(ћ=": -74, "[д=": -79, "[ц=": -41, "[щ=": -41, "[ґ=": -41, "[џ=": -41, "д)=": -33,
    "д]=": -79, "и]=": -39, "й]=": -39, "л]=": -38, "м]=": -39, "н]=": -39, "п]=": -39, "ц]=": -43, "ч]=": -39,
    "ш]=": -37, "ы]=": -39, "я]=": -35, "џ]=": -39, "(Д=": -38, "(Ч=": -44,
    "(α=": -33, "(β=": -35, "(ε=": -54, "(ι=": -40, "(ς=": -52, "(υ=": -25, "[α=": -52, "[β=": -47, "[ε=": -68,
    "[ι=": -81, "[κ=": -32, "[ν=": -40, "[ο=": -37, "[ς=": -95, "[υ=": -55, "[φ=": -41, "[ψ=": -33, "[ω=": -52,
    "α)=": -46, "ε)=": -42, "η)=": -26, "ι)=": -34, "μ)=": -25, "ξ)=": -71, "ς)=": -141, "τ)=": -36,
    "α]=": -49, "δ]=": 77, "ε]=": -44, "ι]=": -83, "λ]=": -27, "μ]=": -59, "ν]=": -48, "ξ]=": -64, "ρ]=": -41,
    "ς]=": -178, "τ]=": -55, "φ]=": -33, "ω]=": -52, "(Δ=": -72, "(Ξ=": -53, "(Ψ=": -51, "[Δ=": -146,
    "[Ξ=": -56, "[Σ=": -32, "[Φ=": -70, "[Ψ=": -45, "[Ω=": -44, "Ξ)=": -59, "Δ]=": -73, "Ξ]=": -40, "Ω]=": -30,
    "її=": 68, "ïï=": 68, "ïї=": 68, "їï=": 68, "e”=": -34, "e’=": -34, "o”=": -55, "o’=": -55, "p”=": -47,
    "p’=": -47, "c”=": -48, "c’=": -48, "H”=": 38, "H’=": 38, "X”=": -51, "X’=": -51, "“A=": 53, "‘A=": 53,
    "“B=": -73, "‘B=": -73, "“M=": -43, "‘M=": -43, "“T=": -21, "‘T=": -21, "“X=": -78, "‘X=": -78, "„Z=": -43,
    "‚Z=": -43, "„X=": -20, "‚X=": -20, "«T=": 76, "‹T=": 76, "O”=": -43, "O’=": -43, "K”=": -33, "K’=": -33,
    "P”=": -88, "P’=": -88, "T”=": -35, "T’=": -35, "B»=": 38, "B›=": 38, "E»=": 42, "E›=": 42, "Z»=": 23,
    "Z›=": 23, "H»=": 50, "H›=": 50, "O»=": 47, "O›=": 47, "T»=": 136, "T›=": 136, "X»=": 21, "X›=": 21,
    # quotes beside capitals, Cyrillic and Greek, "=" a letter's shape alone, 2026-12-27
    # (quotes-capitals-greek-cyrillic-trial-2026-12-26.pdf)
    "“д=": -155, "‘д=": -155, "“л=": -86, "‘л=": -86, "“я=": -28, "‘я=": -28, "“љ=": -86, "‘љ=": -86,
    "б”=": 49, "б’=": 49, "в”=": -45, "в’=": -45, "д”=": -157, "д’=": -157, "з”=": -39, "з’=": -39, "к”=": -20,
    "к’=": -20, "л”=": -146, "л’=": -146, "ф”=": -51, "ф’=": -51, "ю”=": -75,
    # Э э Є є in the capital C's build, 2026-12-27 (ie-iota-trial-3-2026-12-27.pdf)
    "э”=": -49, "Э-": -45, "э’=": -49, "Э”=": -66, "Э’=": -66, "Э)=": -26, "Э]=": -39,
    "ю’=": -75, "“Ч=": -30, "‘Ч=": -30, "„У=": -77, "‚У=": -77,
    "Д”=": -100, "Д’=": -100, "Л”=": -128, "Л’=": -128, "Ф”=": -31, "Ф’=": -31,
    "Ђ”=": -42, "Ђ’=": -42, "“δ=": -44, "‘δ=": -44, "“ζ=": -29, "‘ζ=": -29, "“λ=": -30, "‘λ=": -30, "“μ=": -27,
    "‘μ=": -27, "“ξ=": -21, "‘ξ=": -21, "„λ=": -28, "‚λ=": -28, "„ρ=": -23, "‚ρ=": -23, "«η=": 42, "‹η=": 42,
    "«ι=": 27, "‹ι=": 27, "«κ=": 22, "‹κ=": 22, "α”=": -102, "α’=": -102, "γ”=": -90, "γ’=": -90, "ε”=": -93,
    "ε’=": -93, "ζ”=": -73, "ζ’=": -73, "η”=": -66, "η’=": -66, "θ”=": -51, "θ’=": -51, "κ”=": -163,
    "κ’=": -163, "μ”=": -109, "μ’=": -109, "ν”=": -103, "ν’=": -103, "ξ”=": -57, "ξ’=": -57, "ο”=": -71,
    "ο’=": -71, "ρ”=": -52, "ρ’=": -52, "σ”=": -55, "σ’=": -55, "ς”=": -85, "ς’=": -85, "τ”=": -92, "τ’=": -92,
    "υ”=": -47, "υ’=": -47, "φ”=": -70, "φ’=": -70, "χ”=": -378, "χ’=": -378, "ω”=": -57, "ω’=": -57,
    "η»=": 21, "η›=": 21, "ι»=": 20, "ι›=": 20, "ο»=": 28, "ο›=": 28, "υ»=": 27, "υ›=": 27, "“Δ=": -44,
    "‘Δ=": -44, "“Ξ=": -60, "‘Ξ=": -60, "“Σ=": -87, "‘Σ=": -87, "“Υ=": -81, "‘Υ=": -81, "“Ψ=": -67, "‘Ψ=": -67,
    "„Δ=": -33, "‚Δ=": -33, "„Φ=": -33, "‚Φ=": -33, "„Ψ=": -54, "‚Ψ=": -54, "«Ψ=": -44, "‹Ψ=": -44, "Δ”=": 44,
    "Δ’=": 44, "Ξ”=": -49, "Ξ’=": -49, "Φ”=": -42, "Φ’=": -42, "Ω”=": -41, "Ω’=": -41, "Σ»=": 45, "Σ›=": 45,
    "Φ»=": 51, "Φ›=": 51, "„T=": -43, "‚T=": -43, "„Т=": -43, "‚Т=": -43, "„Τ=": -43, "‚Τ=": -43,
    # figures side by side, 2026-12-27 (figure-pairs-trial-2026-12-27.pdf)
    "34": 20, "40": 30, "43": 30, "44": 70, "46": 10, "48": 25, "54": 35, "77": 30, "84": 15,
    # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
    # recheck-trial, 2026-12-27 (the designer): Ƙ, ł
    "ƘA": 105, "ƘI": 53, "ƘÆ": 113, "łn": 23, "łp": 39, "łu": 47, "ły": 58,
    # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
    "Ƙf": 86, "Ƙg": 67, "Ƙi": 94, "Ƙm": 86, "Ƙr": 92, "Ƙs": 46, "Ƙx": 101, "Ƙz": 59,
    # ł's stroke near L's serif, to the references' nearest edge, as in the Bold (the designer, 2026-12-28)
    "Łł": 55,
}
