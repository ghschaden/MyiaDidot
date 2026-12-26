"""The forms a letter or a tie bar takes beside a mark, made at build time.

ɨ́ ʝ̃ ị́ і́ and í̥ (a mark below between the letter and its accent) kept their
dot under the accent, and a tie bar ran through the tail or the marks of the
second letter (k͜p u͜ɪ̯ t͡ɬ̃; 2026-12-25). mark_anchors.finish calls this first,
on the compiler's copy of the UFO:

    X.nodot              the same of the small letters over and under the line (ⁱ̃ ʲ̃ ᵢ̃)
    X.dotless            the letter as finished in its style, without its dot
                         (і and ј take i's and j's own dotless forms)
    uni035C.low .lower   the tie bars under a tail, under a mark below
    uni0361.high         the tie bar over an accent on a tall letter
    uni0305.small        the overline over them, narrower (x₁̅)
    uni0334.a uni0335.s  the tilde and the bar through a letter whose own
                         strokes hid them (LOST), wider than its ink there

with the rules that choose them, before the features' own dotless rule, and
the small caps of the dotless forms (į́ too, which stayed a lowercase letter).
Nothing here is drawn: a changed letter changes its form with it.
"""

import math
import re

import pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from marks_below import path_of

DOTLESS = ("uni0268", "uni029D", "uni0249", "uni1ECB", "uni1E2D")
SMALL_DOTTED = ("uni2071", "uni02B2", "uni1DA4", "uni1DA8", "uni1D62", "uni2C7C")  # ⁱ ʲ ᶤ ᶨ ᵢ ⱼ
KNOWN = {"i": "dotlessi", "j": "uni0237", "uni0456": "dotlessi", "uni0458": "uni0237", "iogonek": "iogonek.dotless"}
NOT_ABOVE = {"uni0334", "uni0335", "uni0315"}  # through or beside the letter
AT = "lookup ccmpDotlessVariants {"
ROOM = 50
LOFTY = 1800  # a letter with its accent from here up: its own anchor sets the tie bar at the high form's height

LOST = "a\u0250\u00e6\u0153\u0276s\u0282z\u0290\u0291x\u03c7\u025b\u025c\u025d\u0292\u0293"  # aɐæœɶ sʂ zʐʑ xχ ɛɜɝ ʒʓ
PAST = 120  # a wide mark's ends past the letter's ink at its height
APART = 30  # and from an n beside the letter


def contours(font, name):
    """The glyph's contours decomposed: [[(operator, points)]]."""
    pen = DecomposingRecordingPen(font)
    font[name].draw(pen)
    out = []
    for op, args in pen.value:
        if op == "moveTo":
            out.append([])
        out[-1].append((op, args))
    return out


def box(contour):
    pts = [p for _, args in contour for p in args if p]
    return min(x for x, _ in pts), min(y for _, y in pts), max(x for x, _ in pts), max(y for _, y in pts)


def dot_of(font, name):
    """The contours above the x-height, and the middle of their ink."""
    dots = [c for c in contours(font, name) if box(c)[1] > font.info.xHeight + 60]
    if not dots:
        return [], None
    b = [box(c) for c in dots]
    return dots, ((min(v[0] for v in b) + max(v[2] for v in b)) / 2, (min(v[1] for v in b) + max(v[3] for v in b)) / 2)


def small_dot(font, name):
    """The contours over the body of a small dotted letter, and their middle."""
    all_ = contours(font, name)
    body = max(all_, key=lambda c: box(c)[3] - box(c)[1])
    dots = [c for c in all_ if box(c)[1] > box(body)[3]]
    if not dots:
        return [], None
    b = [box(c) for c in dots]
    return dots, ((min(v[0] for v in b) + max(v[2] for v in b)) / 2, (min(v[1] for v in b) + max(v[3] for v in b)) / 2)


def soft_dot(font, name):
    """Where the dot stood of a small letter's form without it; None for others."""
    base, _, form = name.partition(".")
    return small_dot(font, base)[1] if form == "nodot" else None


def like(font, new, of, category):
    font.lib["public.openTypeCategories"][new] = category
    order = font.lib.get("public.glyphOrder")
    if order is not None and new not in order:
        order.append(new)
    if category == "base":  # kerned as the letter
        for members in font.groups.values():
            if of in members and new not in members:
                members.append(new)
        for (a, b), v in list(font.kerning.items()):
            if of in (a, b):
                font.kerning[new if a == of else a, new if b == of else b] = v


def dotless(font):
    """{letter: its dotless form}"""
    out = {a: b for a, b in KNOWN.items() if a in font and b in font}
    if "i" not in font or "dotlessi" not in font:
        return out
    _, at = dot_of(font, "i")
    tops = {a.name: (a.x - at[0], a.y - at[1]) for a in font["dotlessi"].anchors
            if a.name in ("Top", "Acute", "Grave", "Dotaccent")}
    for name in DOTLESS:
        new = name + ".dotless"
        if name not in font or new in font:
            continue
        dots, at = dot_of(font, name)
        if not dots:
            continue
        g = font.newGlyph(new)
        g.width = font[name].width
        pen = g.getPen()
        for c in contours(font, name):
            if c not in dots:
                for op, args in c:
                    getattr(pen, op)(*args)
        for a in font[name].anchors:
            if a.name in ("Bottom", "DotBelow", "BottomMark"):
                g.appendAnchor({"name": a.name, "x": a.x, "y": a.y})
        for n, (dx, dy) in tops.items():
            g.appendAnchor({"name": n, "x": round(at[0] + dx), "y": round(at[1] + dy)})
        like(font, new, name, "base")
        out[name] = new
    for name in SMALL_DOTTED:  # their anchors: mark_anchors.on_signs
        new = name + ".nodot"
        dots, _ = small_dot(font, name) if name in font and new not in font else ([], None)
        if not dots:
            continue
        g = font.newGlyph(new)
        g.width = font[name].width
        pen = g.getPen()
        for c in contours(font, name):
            if c not in dots:
                for op, args in c:
                    getattr(pen, op)(*args)
        like(font, new, name, "base")
        out[name] = new
    return out


def tie_forms(font, low, lower, high, foot):
    """The tie bars moved: low (the depth of a tail), lower (of a mark below),
    high (the top of an accent on a tall letter), from
    foot, where the anchors set the bar's lowest ink over the letters."""
    made = {}
    for base, suffix, to in (("uni035C", "low", low), ("uni035F", "low", low), ("uni035C", "lower", lower),
                             ("uni035F", "lower", lower), ("uni0361", "high", high)):
        if base not in font:
            continue
        b, new = font[base].getBounds(font), f"{base}.{suffix}"
        dy = round(to + ROOM - foot if suffix == "high" else to - ROOM - b.yMax)
        if new not in font:
            g = font.newGlyph(new)
            g.getPen().addComponent(base, (1, 0, 0, 1, 0, dy))
            for a in font[base].anchors:
                g.appendAnchor({"name": a.name, "x": a.x, "y": a.y})
            like(font, new, base, "mark")
        made[new] = base
    return made


def wide_through(font, marks):
    """[(letter, mark, its wide form)]: the marks through the letters of LOST
    as wide as the letter's ink at their height and PAST on both sides, less
    where they would meet the next letter. The italics' a shows them as they are."""
    names = {g.unicode: g.name for g in font if g.unicode}
    out = []
    for c in LOST:
        name = names.get(ord(c))
        at = next((a for a in font[name].anchors if a.name == "Through"), None) if name else None
        if at is None or "n" not in font or (c == "a" and font.info.italicAngle):
            continue
        ink = path_of(font, name)
        before, after = path_of(font, "n", -font["n"].width), path_of(font, "n", font[name].width)
        for mark in marks:
            own = next((a for a in font[mark].anchors if a.name == "_Through"), None) if mark in font else None
            if own is None:
                continue
            dx, dy = at.x - own.x, at.y - own.y
            plain = path_of(font, mark, dx, dy).bounds
            band = pathops.Path()
            pen = band.getPen()
            pen.moveTo((-2000, plain[1]))
            for p in ((4000, plain[1]), (4000, plain[3]), (-2000, plain[3])):
                pen.lineTo(p)
            pen.closePath()
            there = pathops.op(ink, band, pathops.PathOp.INTERSECTION).bounds
            b = font[mark].getBounds(font)

            def scaled(left, right, more=0, there=there, plain=plain, b=b, dx=dx):
                """The scale and shift, in the mark's own place, with these ends past
                the ink: (units, whether at least as far as the plain mark)."""
                x0 = there[0] - left[0] if not left[1] else min(plain[0], there[0] - left[0])
                x1 = there[2] + right[0] if not right[1] else max(plain[2], there[2] + right[0])
                x0, x1 = x0 - more, x1 + more
                k = (x1 - x0) / (b.xMax - b.xMin)
                return k, 0, 0, 1, x0 - dx - b.xMin * k, 0

            def meets(beside, t, mark=mark, dx=dx, dy=dy):
                p = pathops.Path()
                font[mark].draw(TransformPen(p.getPen(glyphSet=font), (*t[:4], t[4] + dx, dy)))
                return abs(pathops.op(p, beside, pathops.PathOp.INTERSECTION).area) > 0

            ends = [(v, full) for full in (True, False) for v in range(PAST, -1, -10)]
            left = next((e for e in ends if not meets(before, scaled(e, (0, False), APART))), ends[-1])
            right = next((e for e in ends if not meets(after, scaled((0, False), e, APART))), ends[-1])
            new = f"{mark}.{name}"
            g = font.newGlyph(new)
            recorded = DecomposingRecordingPen(font)
            font[mark].draw(recorded)
            recorded.replay(TransformPen(g.getPen(), scaled(left, right)))
            for contour in g.contours:
                for p in contour.points:
                    p.x, p.y = round(p.x), round(p.y)
            for a in font[mark].anchors:
                g.appendAnchor({"name": a.name, "x": a.x, "y": a.y})
            like(font, new, mark, "mark")
            out.append((name, mark, new))
    return out


def small_overline(font, mark, letters):
    """The overline of the small letters and digits, as wide as a small digit:
    at its full width it ran into the letter before (x₁̅). Those of neighbours join."""
    text, new = font.features.text or "", mark + ".small"
    if mark not in font or new in font or not letters or "onesuperior" not in font:
        return
    own = next(a for a in font[mark].anchors if a.name in ("_Top", "_Over"))
    b = font[mark].getBounds(font)
    middle = own.x + ((b.yMin + b.yMax) / 2 - own.y) * math.tan(math.radians(-(font.info.italicAngle or 0)))
    k = (font["onesuperior"].width + 20) / (b.xMax - b.xMin)
    g, recorded = font.newGlyph(new), DecomposingRecordingPen(font)
    font[mark].draw(recorded)
    recorded.replay(TransformPen(g.getPen(), (k, 0, 0, 1, middle * (1 - k), 0)))
    for contour in g.contours:
        for p in contour.points:
            p.x, p.y = round(p.x), round(p.y)
    for a in font[mark].anchors:
        g.appendAnchor({"name": a.name, "x": a.x, "y": a.y})
    like(font, new, mark, "mark")
    font.features.text = "\n".join([
        text, "lookup OverlineSmall {", "    lookupflag 0;", f"    sub {cls(letters)} \\{mark}' by \\{new};",
        "} OverlineSmall;", "feature rlig {\n    lookup OverlineSmall;\n} rlig;", ""])


def write_through(font, forms):
    """The rule for the wide marks, after the small caps' (which keep the
    plain ones), in a feature that programs do not switch off."""
    text = font.features.text or ""
    if not forms or "lookup ThroughWide" in text:
        return
    font.features.text = "\n".join([
        text, "lookup ThroughWide {", "    lookupflag 0;",
        *(f"    sub \\{letter} \\{mark}' by \\{new};" for letter, mark, new in forms),
        "} ThroughWide;", "feature rlig {\n    lookup ThroughWide;\n} rlig;", ""])


def cls(names):
    return "[" + " ".join("\\" + n for n in sorted(names)) + "]"


def rules(font, forms, letters):
    """The block of rules; letters: (glyph, bounds) of every letter."""
    marks = {n for n, c in font.lib["public.openTypeCategories"].items() if c == "mark" and n in font}
    kinds = {n: {a.name for a in font[n].anchors} for n in marks}
    above = {n for n, k in kinds.items() if k & {"_Top", "_Acute", "_Grave", "_Dotaccent"}} - NOT_ABOVE
    below = {n for n, k in kinds.items() if k & {"_Bottom", "_DotBelow"}}
    over = above | {n + s for n in above for s in (".i", ".cap") if n + s in font}
    lines = []
    if forms:
        lines += ["lookup SoftDotForms {", *(f"    sub \\{a} by \\{b};" for a, b in sorted(forms.items())),
                  "} SoftDotForms;", "lookup ccmpSoftDots {",
                  f"    lookupflag UseMarkFilteringSet {cls(above)};",
                  f"    sub {cls(forms)}' lookup SoftDotForms {cls(above)}' lookup NarrowAccentsfori;",
                  "} ccmpSoftDots;"]
        lines.append("feature ccmp {\n    lookup ccmpSoftDots;\n} ccmp;")
    ties = [n for n in ("uni035C", "uni035F") if n in font]
    if ties and "uni0361" in font and above and below:
        any_ = {g.name for g, _ in letters}
        level = {g.name for g, b in letters if b.yMin > -80}
        tailed = any_ - level
        tall = {g.name for g, b in letters if 1400 <= b.yMax <= 1600}
        accented = {g.name for g, b in letters if b.yMax > 1600 and ".sc" not in g.name}
        lofty = {g.name for g, b in letters if b.yMax > LOFTY and ".sc" not in g.name}
        for lookup, suffix, of in (("TieLow", "low", ties), ("TieLower", "lower", ties), ("TieHigh", "high", ["uni0361"])):
            lines += [f"lookup {lookup} {{", *(f"    sub \\{n} by \\{n}.{suffix};" for n in of), f"}} {lookup};"]
        t = cls(ties)
        lines += ["lookup ccmpTieForms {", "    lookupflag 0;",
                  f"    sub {cls(any_)} {t}' lookup TieLower {cls(any_)} {cls(below)};",
                  f"    sub {cls(below)} {t}' lookup TieLower;",
                  *([f"    sub {cls(level)} {t}' lookup TieLow {cls(tailed)};"] if tailed else []),
                  # after Á the anchor has raised the bar (mark_anchors.py): not a second time
                  *([f"    ignore sub {cls(lofty)} \\uni0361';"] if lofty else []),
                  f"    sub \\uni0361' lookup TieHigh {cls(tall)} {cls(over)};",
                  f"    sub \\uni0361' lookup TieHigh {cls(tall)} {cls(below)} {cls(over)};",
                  f"    sub {cls(tall)} {cls(over)} \\uni0361' lookup TieHigh;",
                  *([f"    sub \\uni0361' lookup TieHigh {cls(accented)};"] if accented else []),
                  "} ccmpTieForms;", "feature ccmp {\n    lookup ccmpTieForms;\n} ccmp;"]
    return "\n".join(lines)


def write(font, forms, letters):
    text = font.features.text or ""
    if AT not in text or "lookup ccmpSoftDots" in text:
        return
    text = text.replace(AT, rules(font, forms, letters) + "\n\n" + AT, 1)
    # the dotless forms' small caps: the letter's own
    m = re.search(r"lookup SmallCapsLower \{\n(.*?)\} SmallCapsLower;", text, re.S)
    if m:
        small = dict(re.findall(r"sub \\(\S+) by \\(\S+);", m.group(1)))
        more = "".join(f"    sub \\{b} by \\{small[a]};\n" for a, b in sorted(forms.items())
                       if a in small and b not in small and a + ".dotless" == b)
        text = text[: m.end(1)] + more + text[m.end(1):]
    font.features.text = text
