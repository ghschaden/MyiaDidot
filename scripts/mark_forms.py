"""The forms a letter or a tie bar takes beside a mark, made at build time.

ɨ́ ʝ̃ ị́ і́ and í̥ (a mark below between the letter and its accent) kept their
dot under the accent, and a tie bar ran through the tail or the marks of the
second letter (k͜p u͜ɪ̯ t͡ɬ̃; 2026-12-25). mark_anchors.finish calls this first,
on the compiler's copy of the UFO:

    X.dotless            the letter as finished in its style, without its dot
                         (і and ј take i's and j's own dotless forms)
    uni035C.low .lower   the tie bars under a tail, under a mark below
    uni0361.high         the tie bar over an accent on a tall letter

with the rules that choose them, before the features' own dotless rule, and
the small caps of the dotless forms (į́ too, which stayed a lowercase letter).
Nothing here is drawn: a changed letter changes its form with it.
"""

import re

from fontTools.pens.recordingPen import DecomposingRecordingPen

DOTLESS = ("uni0268", "uni029D", "uni0249", "uni1ECB", "uni1E2D")
KNOWN = {"i": "dotlessi", "j": "uni0237", "uni0456": "dotlessi", "uni0458": "uni0237", "iogonek": "iogonek.dotless"}
NOT_ABOVE = {"uni0334", "uni0335", "uni0315"}  # through or beside the letter
AT = "lookup ccmpDotlessVariants {"
ROOM = 50
LOFTY = 1800  # a letter with its accent from here up: its own anchor sets the tie bar at the high form's height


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
