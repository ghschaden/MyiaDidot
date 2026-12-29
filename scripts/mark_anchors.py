"""The anchors a letter lacks for the marks typed after it.

    python scripts/mark_anchors.py UFO          # what it would set, nothing written

ʃ́ θ̃ β̂ ʔ̃ had no anchor for a mark above, ä ĩ none for a second one, and no
letter the one the tie bars ask for (t͡ʃ d͡ʒ): the mark stood where its zero
width put it, through the letter or on the first accent (2026-12-25). Every
letter and small cap gets what it lacks:

    TopMark, BottomMark   an accented letter's: its accent's own, so that the
                          next mark stands on the accent as mark on mark does
    Top (Acute, Grave, Dotaccent), TopCap
                          over the ink's middle, at the height of the font's
                          own letters of that height (a, t, b); a Greek letter
                          with GreekTop: there
    Bottom, DotBelow      under the ink's middle; under a tail as marks_below
                          hangs a mark there
    BottomWide            for the wide marks below (WIDE), whose anchor it is
                          instead of Bottom: Bottom's place, but under the
                          tail or the serif where a wide mark would meet it
                          and the ring beside it does not (ɳ̰ ʐ̤ ɖ̬)
    Through               for the tilde and the bar through a letter: one height
                          for all lowercase letters, the middle of the x-height
                          (d̴ as n̴), as Charis, Gentium and Libertinus have it
    Over                  for the overline, which joins its neighbours: one height
                          on letters, capitals and digits; Top's on small caps
                          (capitals: the middle of their own height)
    Upper                 a capital's TopCap once more, for the marks above that
                          have no capital form (E̍ O̍ in Taiwanese, the contour
                          tones), which lay in the letter; as far over it as
                          the capital accents
    Horn, Cedilla, Ogonek on the letters without a tail that lack them (rarer):
                          the horn on the shoulder as on o or the serif as on u,
                          the cedilla at Bottom's place as on ȩ ḩ, the ogonek on
                          the last foot as on ą ų, or past a single one's middle
    Double, DoubleBelow   for the tie bars, where the next letter begins:
                          above, one height over the ascenders whatever the
                          letters (as Charis and Libertinus have it); below,
                          under the letter's own tail

Digits, and the letters and digits set small above or below the line (ʰ̃ ⁿ̥ 1̅ ₙ̃),
get all of these too (signs, on_signs): the marks at their full size, near the small
letter's own ink, as Charis and Gentium have them, and to the side where the letter
it is made from carries them.

The marks below get BottomMark and _BottomMark, as those above have TopMark.
An anchor that is there is left alone, but one whose mark would run through the
letter (ɸ above, a small cap's tail below), where no letter is built on it,
and one above whose marks meet the letter's own top (t and Ґ in the italics,
Ȼ̂, an o with a horn): moved by the least that clears them, up or to a side.
The dotless letters and the tie bars' other heights: mark_forms.py. The room for an accent after a hook (ʃɪ̃): mark_kerning.py.

Made at build time, on the compiler's copy of the UFO (font_builds.py,
build_font.py), as the kerning and mark tables are: nothing of it is in the
sources, where an anchor counts as part of an accepted glyph and is read by
the generators. fontmake run on sources/ by hand leaves it out.
tests/test_mark_anchors.py.
"""

import math
import re
import sys
import unicodedata
from pathlib import Path

import pathops
import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mark_forms  # noqa: E402
import mark_kerning  # noqa: E402
import private_letters  # noqa: E402
from marks_below import RAISE, path_of  # noqa: E402

TALL, TOP, CAP, SMALL, OVER_T = 1400, 1528, 1580, 1156, 57  # b d h: ink from TALL up, Top at TOP; A O: TopCap; small caps: Top at SMALL over 1040; t: Top over its head
GAP = 60  # between two marks below
TIE_FOOT = 1580  # the tie bar's lowest ink, over the ascenders (1512) and β θ (1548)
TIES_BELOW = ("uni035C", "uni035F")
TAIL = -80
TOUCH = 400
WIDE = tuple(f"uni{u:04X}" for u in (0x324, 0x32C, 0x32D, 0x32E, 0x32F, 0x330, 0x331, 0x332, 0x33C))
ABOVE = {"Acute": ("acutecomb",), "Grave": ("gravecomb",), "Dotaccent": ("uni0307",),
         "Top": ("circumflexcmb", "tildecomb", "macroncmb", "uni0308")}
THROUGH = ("uni0334", "uni0335")  # the tilde and the bar through a letter: on Top as drawn,
THROUGH_AT = 1000  # but no higher than on a letter of the x-height: through its middle
SLASH = "uni0338"  # through a letter too, with no wider form
OVERLINE = "uni0305"
SMALL_SIGN = re.compile(r"MODIFIER LETTER (SMALL|CAPITAL|CYRILLIC|(REVERSED )?GLOTTAL|.*CLICK)"
                        r"|SUPERSCRIPT|((LATIN|GREEK) )?SUBSCRIPT")
LINING = 1350  # the lining digits reach higher, the old-style 6 and 8 less
OVER_SMALL = 60  # Top over a low superscript (ⁿ); a tall one (ʰ ¹ ᴺ) has it with b d h, at TOP
BAND = 6000  # wider than any glyph
WHITE = 30  # between a mark above and the letter it was moved from
FARTHEST, ASIDE = 150, 100  # that move, up and to a side


def letters(font):
    """Encoded letters (no modifiers), and the forms of letters without a code
    point (small caps, local forms): name, whether a capital."""
    code = {g.name: chr(g.unicode) for g in font if g.unicode}
    marks = {n for n, c in font.lib.get("public.openTypeCategories", {}).items() if c in ("mark", "ligature")}
    for g in font:
        c = code.get(g.name) or code.get(g.name.split(".")[0], "")
        if g.name in marks or not g.width or not c or private_letters.category(c) not in ("Lu", "Ll", "Lo", "Lt"):
            continue
        yield g, private_letters.category(c) == "Lu" and ".sc" not in g.name


def signs(font):
    """The digits in their forms, and the letters and digits set small above or
    below the line: glyph, its character, whether small."""
    code = {g.name: chr(g.unicode) for g in font if g.unicode}
    for g in font:
        c = code.get(g.name) or code.get(re.sub(r"oldstyle|\..*", "", g.name), "")
        if not c or not g.width or g.name.endswith((".dnom", ".numr")):
            continue
        if unicodedata.category(c) == "Nd" and c.isascii():
            yield g, c, False
        elif unicodedata.category(c) in ("Lm", "No") and SMALL_SIGN.match(unicodedata.name(c, "")):
            yield g, c, True


def on_signs(font, slope, put, above, below):
    """Every anchor of the signs; after the letters', whose places they take."""
    names = {g.unicode: g.name for g in font if g.unicode}

    def upright(g):
        pen = BoundsPen(font)
        g.draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        return pen.bounds

    def side(g, c, anchors):
        """x on the baseline: as far along the ink as on the letter it is made from."""
        left, _, right, _ = upright(g)
        kind, _, of = unicodedata.decomposition(c).partition(" ")
        base = names.get(int(of, 16)) if kind in ("<super>", "<sub>") and " " not in of else None
        at = next((a for n in anchors for a in font[base].anchors if a.name == n), None) if base else None
        if at is None:
            return (left + right) / 2
        b = upright(font[base])
        return left + (right - left) * min(max((at.x - at.y * slope - b[0]) / (b[2] - b[0]), 0), 1)

    # all is reckoned as for a superscript, and as much lower for a subscript
    high = font["uni207F"].getBounds(font) if "uni207F" in font else None
    low = font["uni2099"].getBounds(font) if "uni2099" in font else None
    for g, c, small in list(signs(font)):
        b = g.getBounds(font)
        if b is None or small and not (high and low):
            continue
        down = low.yMax - high.yMax if small and "<sub>" in unicodedata.decomposition(c) else 0
        top, foot, dot = b.yMax - down, b.yMin - down, mark_forms.soft_dot(font, g.name)
        if small:
            y = max(TOP, top + 16) if top >= TALL else (high.yMax if abs(top - high.yMax) < 25 else top) + OVER_SMALL
            line = foot + RAISE["Bottom"] if foot < high.yMin - 40 else foot if foot > high.yMin + 40 else high.yMin
            over = 1000 if top >= TALL else 1000 - TOP + y
            tie = foot - 50 - below.yMax if below and foot < high.yMin - 40 else high.yMin
            waist = (max(foot, high.yMin) + min(top, high.yMax)) / 2
        else:
            y = SMALL if ".sc" in g.name else 1000 if top <= font.info.xHeight + 36 else \
                max(TOP, top + 16) if top > LINING else top + OVER_T
            line = tie = 0 if foot > TAIL else foot + RAISE["Bottom"]
            tie = tie and foot - 50 - below.yMax if below else 0
            over, waist = 1000, (max(foot, 0) + top) / 2
        x = dot[0] - dot[1] * slope if dot else side(g, c, ("Top", "TopCap"))
        under = side(g, c, ("Bottom",))
        have = {a.name for a in g.anchors}
        for name, at, height in (
                ("Top", x, y), ("Acute", x, y - 20), ("Grave", x, y - 20), ("Dotaccent", x, y + 20), ("Over", x, over),
                ("TopCap", x, y + 30 if ".sc" in g.name else None), ("Bottom", under, line), ("DotBelow", under, line - 20),
                ("Through", side(g, c, ()), THROUGH_AT + waist - font.info.xHeight / 2),
                ("Double", None, max(TIE_FOOT, top + 50) - above.yMin if above else None),
                ("DoubleBelow", None, tie if below else None)):
            if height is not None and name not in have:
                put(g, name, g.width if at is None else at, height + down)


def overline(font, slope):
    """The overline on an anchor of its own. A capital had none for it (X̅), and
    a tall letter's stood 700 units above it (b̅)."""
    marks = [own for m in (OVERLINE, OVERLINE + ".small") if (own := own_anchor(font, m, "Top"))]
    if not marks:
        return
    for g in font:
        have = {a.name: a for a in g.anchors}
        if "Over" in have:
            continue
        if at := have.get("Top"):
            y = at.y
            if ".sc" not in g.name and y > 1000 and (b := g.getBounds(font)):  # b̅ as n̅ and X̅
                y = min(y, 1000 + max(0, b.yMax - CAP))
            g.appendAnchor({"name": "Over", "x": round(at.x + (y - at.y) * slope), "y": round(y)})
        elif at := have.get("TopCap"):
            y = 1000 + max(0, at.y - CAP)
            g.appendAnchor({"name": "Over", "x": round(at.x + (y - at.y) * slope), "y": y})
    for own in marks:
        own.name = "_Over"


def greek_letter(g):
    return bool(g.unicode) and unicodedata.name(chr(g.unicode), "").startswith("GREEK")


def stacked(font):
    """{glyph a mark is made of: [(anchor, x, y)]}: the mark's own anchors for
    the next mark, from the origin of that glyph."""
    out = {}
    for g in sorted(font, key=lambda g: (len(g.name), g.name)):
        own = [a for a in g.anchors if a.name in ("TopMark", "BottomMark")]
        if not own:
            continue
        out.setdefault(g.name, [(a.name, a.x, a.y) for a in own])
        if len(g.components) == 1:
            c = g.components[0]
            if tuple(c.transformation)[:4] == (1, 0, 0, 1):
                dx, dy = c.transformation[4:]
                out.setdefault(c.baseGlyph, [(a.name, a.x - dx, a.y - dy) for a in own])
    return out


def parts(font, g, dx=0, dy=0):
    """The glyphs g is composed of, at every depth, with their offsets."""
    for c in g.components:
        t = tuple(c.transformation)
        yield c.baseGlyph, dx + t[4], dy + t[5]
        if t[:4] == (1, 0, 0, 1):
            yield from parts(font, font[c.baseGlyph], dx + t[4], dy + t[5])


def own_anchor(font, mark, name):
    return next((a for a in font[mark].anchors if a.name == "_" + name), None) if mark in font else None


def meets(font, name, at, marks, anchor, dx=0, dy=0, white=0):
    """Whether a mark on the anchor at, moved, meets the letter (white: comes nearer than that)."""
    ink = path_of(font, name)
    for mark in marks:
        own = own_anchor(font, mark, anchor)
        if own is None:
            continue
        for ex, ey in ((white, 0), (-white, 0), (0, white), (0, -white)) if white else ((0, 0),):
            hit = pathops.op(ink, path_of(font, mark, at.x - own.x + dx + ex, at.y - own.y + dy + ey),
                             pathops.PathOp.INTERSECTION)
            if abs(hit.area) > (0 if white else TOUCH):
                return True
    return False


def lower_turned(font, slope):
    """A letter of the x-height with the anchors of the tall one it is turned
    from (ʇ, from t): over its own ink's middle, at the x-height's 1000."""
    moved = []
    for g, capital in letters(font):
        have = {a.name: a for a in g.anchors}
        if capital or ".sc" in g.name or "Top" not in have or have["Top"].y <= 1150:
            continue
        pen = BoundsPen(font)
        g.draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        if pen.bounds is None or pen.bounds[3] > font.info.xHeight + 36:
            continue
        for n, y in (("Top", 1000), ("Acute", 980), ("Grave", 980), ("Dotaccent", 1020)):
            if n in have:
                have[n].x, have[n].y = round((pen.bounds[0] + pen.bounds[2]) / 2 + y * slope), y
        moved.append(f"{g.name} turned")
    return moved


def clear_above(font, slope):
    """Anchors above moved by the least that takes the marks off the letter's
    own top; the names moved. The circumflex, the lowest and widest, is given
    up where only the others can be cleared (Ґ̂)."""
    moved = []
    for g, _ in letters(font):
        have = {a.name: a for a in g.anchors}
        if "Horn" in have or any("horn" in n.lower() for n, *_ in parts(font, g)):
            continue  # no second mark beside a horn in any language; it would stand off the middle
        if "TopCap" in have:
            groups = [{"TopCap": tuple(m + ".cap" for marks in ABOVE.values() for m in marks)}]
        else:
            groups = [{n: ABOVE[n] for n in ("Top", "Acute", "Grave") if n in have},
                      {n: ABOVE[n] for n in ("Dotaccent",) if n in have}]
        for group in groups:
            if not any(meets(font, g.name, have[n], marks, n) for n, marks in group.items() if n in have):
                continue
            steps = sorted(((d * slope if up else d * side, d if up else 0) for d in range(10, FARTHEST + 1, 10)
                            for up, side in ((True, 0), (False, 1), (False, -1)) if up or d <= ASIDE),
                           key=lambda s: max(abs(s[0]), s[1]))
            for drop in ("", "circumflexcmb"):
                sets = {n: [m for m in marks if not drop or not m.startswith(drop)]
                        for n, marks in group.items() if n in have}
                if drop and not any(meets(font, g.name, have[n], m, n) for n, m in sets.items()):
                    break
                step = next(((dx, dy) for dx, dy in steps
                             if not any(meets(font, g.name, have[n], m, n, dx, dy, WHITE) for n, m in sets.items())), None)
                if step:
                    for n in sets:
                        have[n].x, have[n].y = round(have[n].x + step[0]), round(have[n].y + step[1])
                    moved.append(f"{g.name} {' '.join(sets)} {step[0]:+.0f} {step[1]:+.0f}")
                    break
    return moved


def wide_below(font, slope):
    """BottomWide on every glyph with Bottom, and the wide marks on it; the
    letters where it stands lower than Bottom."""
    wide = [m for m in WIDE if own_anchor(font, m, "Bottom")]
    meeting = [m for m in wide if m != "uni0332"]  # joins its neighbours: set as the others are
    names = {g.name for g, _ in letters(font)}
    lowered = []
    for g in font:
        at = next((a for a in g.anchors if a.name == "Bottom"), None)
        b = g.getBounds(font) if at else None
        if at is None:
            continue
        x, y = at.x, at.y
        if b and wide and g.name in names and b.yMin + RAISE["Bottom"] < y and meets(font, g.name, at, meeting, "Bottom"):
            y = round(b.yMin + RAISE["Bottom"])
            x = round(at.x + (y - at.y) * slope)
            lowered.append(g.name)
        g.appendAnchor({"name": "BottomWide", "x": x, "y": y})
    for m in wide:
        own_anchor(font, m, "Bottom").name = "_BottomWide"
    return lowered


def through(font, slope):
    """The marks through a letter on an anchor of their own, Through: Top's
    place, but on a tall lowercase letter as low as on the others. No accent
    stands on them, but on the letter (ɛ̴́ had its acute through the letter)."""
    set_ = [m for m in (*THROUGH, SLASH) if own_anchor(font, m, "Top")]
    lower = {g.name for g, capital in letters(font) if not capital and ".sc" not in g.name}
    upper = {g.name for g, capital in letters(font) if capital}
    for g in font:
        at = next((a for a in g.anchors if a.name == "Top"), None)
        if at and set_ and not any(a.name == "Through" for a in g.anchors):
            y = min(at.y, THROUGH_AT) if g.name in lower else at.y
            g.appendAnchor({"name": "Through", "x": round(at.x + (y - at.y) * slope), "y": y})
        elif set_ and g.name in lower | upper and not any(a.name == "Through" for a in g.anchors):
            # a capital: through the middle of its height; i, whose dot has no Top: as n
            have = {a.name: a for a in g.anchors}
            if at := have.get("TopCap") or have.get("Bottom"):
                y = THROUGH_AT + (font.info.capHeight - font.info.xHeight) / 2 * (g.name in upper)
                g.appendAnchor({"name": "Through", "x": round(at.x + (y - at.y) * slope), "y": round(y)})
    for m in set_:
        own_anchor(font, m, "Top").name = "_Through"
        font[m].anchors = [a for a in font[m].anchors if a.name not in ("TopMark", "_TopMark")]


def spans(font, name, y, slope):
    """[[left, right]] of the ink in a band of 30 units around y, from the left,
    each moved back along the slant to the baseline."""
    band = pathops.Path()
    pen = band.getPen()
    pen.moveTo((-BAND, y - 15))
    for point in ((BAND, y - 15), (BAND, y + 15), (-BAND, y + 15)):
        pen.lineTo(point)
    pen.closePath()
    ink = pathops.op(path_of(font, name), band, pathops.PathOp.INTERSECTION)
    out = []
    for left, _, right, _ in sorted(c.bounds for c in ink.contours):
        if out and left - y * slope <= out[-1][1] + 2:
            out[-1][1] = max(out[-1][1], right - y * slope)
        else:
            out.append([left - y * slope, right - y * slope])
    return out


def rarer(font, slope, put):
    """The anchors for marks few languages set on these letters: Upper, Horn,
    Cedilla, Ogonek. Last of all: what stands before them reads a Horn as ơ's."""
    if "acutecomb.cap" in font:
        over = CAP - font["acutecomb.cap"].getBounds(font).yMin  # of the capital accents' ink under their anchor
        for g in font:
            own = own_anchor(font, g.name, "Top")
            if own and f"{g.name}.cap" not in font and not g.name.endswith((".cap", ".i", ".cyrl", ".cyrcap")):
                put(g, "_Upper", own.x - own.y * slope, g.getBounds(font).yMin + over)
    for mark in ("uni0328", "uni0328.cap"):
        if mark in font and not own_anchor(font, mark, "Ogonek"):
            left, right = spans(font, mark, 0, slope)[-1]
            put(font[mark], "_Ogonek", (left + right) / 2, 0)
    for g, capital in list(letters(font)):
        have, b = {a.name: a for a in g.anchors}, g.getBounds(font)
        if b is None:
            continue
        if capital and "TopCap" in have:
            put(g, "Upper", have["TopCap"].x - have["TopCap"].y * slope, have["TopCap"].y)
        made_of = {n.lower() for n, *_ in parts(font, g)}
        if "Horn" not in have and not any("horn" in n for n in made_of) and "HORN" not in unicodedata.name(chr(g.unicode or 32), ""):
            like = "O" if capital else "o.sc" if ".sc" in g.name else "o"
            flat = "U" if capital else "u.sc" if ".sc" in g.name else "u"
            if like in font and flat in font:
                drawn = next(a for a in font[like].anchors if a.name == "Horn")
                on_serif = next(a for a in font[flat].anchors if a.name == "Horn")
                serif = on_serif.y
                shoulder, top = spans(font, g.name, drawn.y, slope), spans(font, g.name, serif, slope)
                if top and (not shoulder or top[-1][1] > shoulder[-1][1] - 10):
                    inside = spans(font, flat, serif, slope)[-1][1] - (on_serif.x - serif * slope)
                    put(g, "Horn", top[-1][1] - inside, serif)
                elif shoulder:
                    left, right = shoulder[-1]
                    put(g, "Horn", right - min(0.28 * (right - left), 60), drawn.y)
        if b.yMin <= TAIL:
            continue  # what hangs from a tail would need drawing
        if "Cedilla" not in have and "Bottom" in have:
            put(g, "Cedilla", have["Bottom"].x - have["Bottom"].y * slope, 0)
        if "Ogonek" not in have and (feet := spans(font, g.name, 15, slope)):
            left, right = feet[-1]
            put(g, "Ogonek", left + (right - left) * (0.5 if len(feet) > 1 else 0.66), 0)


def finish(font):
    """The anchors set: "glyph anchor"."""
    slope = math.tan(math.radians(-(font.info.italicAngle or 0)))
    done, xh = [], font.info.xHeight
    forms = mark_forms.dotless(font)

    def put(g, name, x, y):
        """x: on the baseline, where the slant carries it from"""
        g.appendAnchor({"name": name, "x": round(x + y * slope), "y": round(y)})
        done.append(f"{g.name} {name}")

    # marks below stand on each other as those above do
    for g in font:
        at = next((a for a in g.anchors if a.name == "_Bottom" or (a.name == "_DotBelow")), None)
        b = g.getBounds(font) if at else None
        if b and not any(a.name == "_BottomMark" for a in g.anchors):
            put(g, "_BottomMark", at.x - at.y * slope, b.yMax + GAP / 2)
            put(g, "BottomMark", at.x - at.y * slope, b.yMin - GAP / 2)
    high = TIE_FOOT  # the foot of the raised tie bar
    if {"uni0325", "p", "b", "acutecomb"} <= font.keys():
        def reach(letter, anchor, mark):
            """The ink of a mark on a letter: its lowest and highest."""
            at = next(a for a in font[letter].anchors if a.name == anchor)
            own = next(a for a in font[mark].anchors if a.name == "_" + anchor)
            b = font[mark].getBounds(font)
            return b.yMin + at.y - own.y, b.yMax + at.y - own.y

        accent = reach("b", "Acute", "acutecomb")[1]
        high = accent + mark_forms.ROOM
        mark_forms.tie_forms(font, font["p"].getBounds(font).yMin, reach("n", "Bottom", "uni0325")[0],
                             accent, TIE_FOOT)
    ties = [g for g in font if any(a.name in ("_Double", "_DoubleBelow") for a in g.anchors)]
    for g in ties:
        for a in g.anchors:
            if a.name == "_Double" and g.name.split(".")[0] in TIES_BELOW:
                a.name = "_DoubleBelow"
    above = font["uni0361"].getBounds(font) if "uni0361" in font else None
    below = font["uni035C"].getBounds(font) if "uni035C" in font else None
    on = stacked(font)
    built = {c.baseGlyph for g in font if len(g.components) > 1 for c in g.components}
    tilde = next((a for a in font["tildecomb"].anchors if a.name == "_Top"), None) if "tildecomb" in font else None
    shift = {}  # from a mark's _GreekTop to its _Top, _Acute ...
    for g in font:
        own = {a.name: a for a in g.anchors}
        if "_GreekTop" in own:
            for n in ("Top", "Acute", "Grave", "Dotaccent"):
                if "_" + n in own:
                    shift.setdefault(n, (own["_" + n].x - own["_GreekTop"].x, own["_" + n].y - own["_GreekTop"].y))
    lowest = {g.name: b.yMin for g in font if (b := g.getBounds(font))}
    under = {c.baseGlyph for g in font if len(g.components) > 1 for c in g.components  # built on with a mark below
             if lowest.get(g.name, 0) < lowest.get(c.baseGlyph, 0) - 5}
    if "uni25CC" in font:  # ◌͡◌ in the tables of diacritics
        for name, ink in (("Double", above), ("DoubleBelow", below)):
            if ink and not any(a.name == name for a in font["uni25CC"].anchors):
                put(font["uni25CC"], name, font["uni25CC"].width, TIE_FOOT - above.yMin if name == "Double" else 0)
    for g, capital in letters(font):
        b = g.getBounds(font)
        if b is None:
            continue
        have = {a.name: a for a in g.anchors}
        pen = BoundsPen(font)  # along the slant: a tall letter's upright box leans to the right
        g.draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        middle = (pen.bounds[0] + pen.bounds[2]) / 2
        accents = [(n, x + dx, y + dy) for name, dx, dy in parts(font, g) for n, x, y in on.get(name, ())]
        tops = [t for t in accents if t[0] == "TopMark" and t[2] > b.yMax - 5]
        feet = [t for t in accents if t[0] == "BottomMark" and t[2] < b.yMin + 5]
        if have.keys().isdisjoint(("Top", "TopMark") if not capital else ("Top", "TopCap", "TopMark")):
            if tops:
                _, x, y = max(tops, key=lambda t: t[2])
                put(g, "TopMark", x - y * slope, y)
            elif ".sc" in g.name:
                top = max(SMALL, b.yMax + SMALL - 1040)
                for n, dy in (("Top", 0), ("Acute", -20), ("Grave", -20), ("Dotaccent", 20)):
                    if n not in have:
                        put(g, n, middle, top + dy)
                put(g, "TopCap", middle, top + 30)
            elif capital:
                put(g, "TopCap", middle, max(CAP, b.yMax + 68))
            else:
                greek = have.get("GreekTop")
                x = greek.x - greek.y * slope if greek else have["Bottom"].x - have["Bottom"].y * slope \
                    if "Bottom" in have and b.yMax < TALL and b.yMin > TAIL else middle
                y = greek.y + 20 if greek else 1000 if b.yMax <= xh + 36 else \
                    max(TOP, b.yMax + 16) if b.yMax >= TALL else b.yMax + OVER_T
                for n, dy in (("Top", 0), ("Acute", -20), ("Grave", -20), ("Dotaccent", 20)):
                    if n not in have:
                        put(g, n, x, y + dy)
                        if greek and n in shift:  # the mark where GreekTop puts it, to the unit
                            g.anchors[-1].x, g.anchors[-1].y = greek.x + shift[n][0], greek.y + shift[n][1]
            if greek_letter(g) and not capital and not tops and "GreekTop" not in have:
                at = next(a for a in g.anchors if a.name == "Top")
                put(g, "GreekTop", at.x - at.y * slope, at.y - 20)
        elif "Top" in have and tilde and b.yMax > have["Top"].y and g.name not in built:
            a, dx, dy = have["Top"], have["Top"].x - tilde.x, have["Top"].y - tilde.y

            hit = pathops.op(path_of(font, g.name), path_of(font, "tildecomb", dx, dy), pathops.PathOp.INTERSECTION)
            if abs(hit.area) > TOUCH:
                y = max(TOP, b.yMax + 16)
                up = y - a.y
                for n in ("Top", "Acute", "Grave", "Dotaccent"):
                    if n in have:
                        have[n].x, have[n].y = round(have[n].x + up * slope), round(have[n].y + up)
        if ".sc" in g.name and "Top" in have and have.keys().isdisjoint(("TopCap", "TopMark")):
            put(g, "TopCap", have["Top"].x - have["Top"].y * slope, have["Top"].y + 30)
        for n, mark in (("Bottom", "uni0325"), ("DotBelow", "dotbelowcomb")):
            # a mark below that would run through a cedilla or a tail: under it
            foot = have.get(n)
            if not foot or mark not in font or b.yMin >= TAIL or foot.y <= b.yMin + RAISE[n] \
                    or not g.components and g.name in under:
                continue
            own = next(a for a in font[mark].anchors if a.name == "_" + n)
            hit = pathops.op(path_of(font, g.name), path_of(font, mark, foot.x - own.x, foot.y - own.y),
                             pathops.PathOp.INTERSECTION)
            if abs(hit.area) > TOUCH:
                y = b.yMin + RAISE[n]
                foot.x, foot.y = round(foot.x + (y - foot.y) * slope), round(y)
        if have.keys().isdisjoint(("Bottom", "BottomMark")):
            if feet:
                _, x, y = min(feet, key=lambda t: t[2])
                put(g, "BottomMark", x - y * slope, y)
            else:
                dot = have.get("DotBelow")
                x = dot.x - dot.y * slope if dot and b.yMin > TAIL else middle
                put(g, "Bottom", x, 0 if b.yMin > TAIL else b.yMin + RAISE["Bottom"])
        if not any(a.name in ("DotBelow", "BottomMark") for a in g.anchors):
            foot = next(a for a in g.anchors if a.name == "Bottom")
            put(g, "DotBelow", foot.x - foot.y * slope, foot.y - 20)
        tie = high if b.yMax > mark_forms.LOFTY and ".sc" not in g.name else TIE_FOOT
        for name, y in (("Double", above and max(tie, b.yMax + 50) - above.yMin),
                        ("DoubleBelow", below and (0 if b.yMin > TAIL else b.yMin - 50 - below.yMax))):
            if y is not None and name not in have:
                put(g, name, g.width, y)
    on_signs(font, slope, put, above, below)
    done += lower_turned(font, slope)
    through(font, slope)
    done += clear_above(font, slope)
    through_forms = mark_forms.wide_through(font, THROUGH)
    done += [f"{a} {b}" for a, _, b in through_forms]
    mark_forms.write(font, forms, [(g, b) for g, _ in letters(font) if (b := g.getBounds(font))])
    mark_forms.write_through(font, through_forms)
    mark_forms.small_overline(font, OVERLINE, [g.name for g, _, small in signs(font) if small])
    mark_kerning.finish(font)
    overline(font, slope)
    done += [f"{n} BottomWide" for n in wide_below(font, slope)]
    rarer(font, slope, put)
    return done


def main():
    done = finish(ufoLib2.Font.open(sys.argv[1]))
    print(*sorted(done), sep="\n")
    print(f"{Path(sys.argv[1]).name}: {len(done)} anchors for marks", file=sys.stderr)


if __name__ == "__main__":
    main()
