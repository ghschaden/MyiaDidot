"""Tighten the spacing of the letters: take CUT units off each side.

    python scripts/respace.py UFO --cut 20 --greek-lower 10

Measured against other Didots and text faces (white beside the letters,
x-height-relative), Myia's letters were spaced loosely; the Regular took
20 off each side, its Greek lowercase (already ~10 % tighter than its
Latin) 10. Letters are what Unicode calls letters (Lu Ll Lt Lo; not the
modifier letters, which are mostly accents), and the glyphs made from them:
small caps, alternates, ligatures (by glyph name: "a.sc", "f_i"). Greek
small caps are capitals in form and take the full cut. Figures, punctuation,
signs, spaces and marks keep their spacing.

A cut glyph's outline and anchors move CUT left and its advance shrinks by
2 CUT. A component moves by the difference between its own cut and the
glyph's (a mark in a letter moves left with it, a letter in a letter not
at all), so composites stay where their anchors put them. Kerning is
unchanged. The cuts applied are recorded in the font's lib (CUT_KEY), and a
second run on the same font refuses. make_bold.py and make_italic.py call
respace() on what they make; make_italic.py, tuned on the Regular as it was,
first undoes the Regular's cut (undo()).
"""

import argparse
import sys
import unicodedata

import ufoLib2
from fontTools import agl

CUT_KEY = "org.myiadidot.respaced"
# letters side by side in one glyph (Ĳ, the capital digraphs, Ⅰ-Ⅿ): under LOWER_SIDES each
# letter stands by the advance of the one before (sidebearings, rows)
ROWS = {0x132, 0x1C4, 0x1C5, 0x1C7, 0x1C8, 0x1CA, 0x1CB, 0x1F1, 0x1F2, *range(0x2160, 0x2170)}
SIDES_KEY = "org.myiadidot.sides"  # {glyph: [left, right]}: LOWER_SIDES as applied (sides_on)
CAPITALS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LETTERS = {"Lu", "Ll", "Lt", "Lo"}
NAMES = {"idotaccent": "i"}  # base names neither the font nor the AGL knows (i̇ is a letter)


def is_greek(ch):
    return 0x0370 <= ord(ch) <= 0x03FF or 0x1F00 <= ord(ch) <= 0x1FFF


def classifier(font, cut, greek_lower):
    """The cut for each glyph name: cut for letters, greek_lower for Greek
    lowercase (not their small caps), 0 for the rest."""
    named = {g.name: chr(g.unicode) for g in font if g.unicode is not None}

    def text(part):
        return named.get(part) or NAMES.get(part) or agl.toUnicode(part)

    def cut_for(name):
        g = font[name]
        if g.width == 0:
            return 0
        base, _, suffix = name.partition(".")
        chars = "".join(text(p) for p in base.split("_")) if base else ""
        if g.unicode is not None and "_" not in base and not suffix:
            chars = chr(g.unicode)
        if not chars or any(unicodedata.category(c) not in LETTERS for c in chars):
            return 0
        sc = suffix.split(".")[0] in ("sc", "c2sc")
        if not sc and all(is_greek(c) and unicodedata.category(c) == "Ll" for c in chars):
            return greek_lower
        return cut

    return cut_for


def respace(font, cut_for, names=None):
    """Apply the cuts (cut_for(name) -> units per side) to the glyphs named
    (all by default); returns how many glyphs changed."""
    cuts = {g.name: cut_for(g.name) for g in font}
    names = list(cuts) if names is None else names
    changed = 0
    for name in names:
        g = font[name]
        n = cuts[name]
        moved = False
        if n:
            for c in g.contours:
                for p in c.points:
                    p.x -= n
            for a in g.anchors:
                a.x -= n
            g.width -= 2 * n
            moved = True
        for c in g.components:
            d = cuts.get(c.baseGlyph, 0) - n
            if d:
                xx, xy, yx, yy, dx, dy = c.transformation
                c.transformation = (xx, xy, yx, yy, dx + d, dy)
                moved = True
        changed += moved
    return changed


def sidebearings(font, deltas, rows=()):
    """Change sidebearings: deltas {glyph: (left, right)} in units (positive:
    more space). The glyphs built on one (accented letters, aliases: one of
    their components, at no offset) change with it; their marks move with
    the letter. Glyphs that use one otherwise keep their ink where it was.
    rows: code points of letters side by side in one glyph, each moved by what
    those before it gained. Returns the names changed."""
    d = dict(deltas)
    grown = True
    while grown:  # composites on composites
        grown = False
        for g in font:
            if g.name in d or not g.components or g.contours:
                continue
            base = next((c.baseGlyph for c in g.components if c.baseGlyph in d
                         and abs(c.transformation[4]) < 1 and abs(c.transformation[5]) < 1), None)
            if base:
                d[g.name] = d[base]
                grown = True
    inline = {g.name for g in font if g.unicode in rows and any(c.baseGlyph in d for c in g.components)}
    for name in inline:
        g, gained = font[name], 0
        for c in sorted(g.components, key=lambda c: c.transformation[4]):
            xx, xy, yx, yy, dx, dy = c.transformation
            c.transformation = (xx, xy, yx, yy, dx + gained, dy)
            gained += sum(d.get(c.baseGlyph, (0, 0)))
        g.width += gained
    for name, (dl, dr) in d.items():
        if name in inline:
            continue
        g = font[name]
        for c in g.contours:
            for p in c.points:
                p.x += dl
        for a in g.anchors:
            a.x += dl
        for c in g.components:
            shift = dl - d.get(c.baseGlyph, (0, 0))[0]
            if shift:
                xx, xy, yx, yy, dx, dy = c.transformation
                c.transformation = (xx, xy, yx, yy, dx + shift, dy)
        g.width += dl + dr
    # glyphs that use one elsewhere (ʼ as Ľ's caron, in ŉ) keep their ink
    for g in font:
        if g.name in d or g.name in inline:
            continue
        # Ή Ἰ: the sign before the letter keeps its place, the right side is the letter's
        if rows and g.unicode and is_greek(chr(g.unicode)) and unicodedata.category(chr(g.unicode)) in ("Lu", "Lt"):
            g.width += sum(d[c.baseGlyph][1] for c in g.components if c.baseGlyph in d)
        for c in g.components:
            if d.get(c.baseGlyph, (0, 0))[0]:
                xx, xy, yx, yy, dx, dy = c.transformation
                c.transformation = (xx, xy, yx, yy, dx - d[c.baseGlyph][0], dy)
    return list(d | dict.fromkeys(inline))


def side_table(font, sides):
    """LOWER_SIDES (a style's table by letter) for every glyph that has such a
    side: the letter itself, the Latin lowercase and ligatures whose side has
    the outline of one of a-z as far in (ł ŋ fi), or of one turned or mirrored
    (ɔ on the left as c on the right). Not the Greek, which is measured
    against its own references. The capitals, where the table has any, by A-Z in
    the same way, but in all three scripts (Π И as H: they stand in one line
    with Η Н, which are made of it). {glyph: (left, right)}; what is composed
    on one follows in sidebearings()."""
    out = _sides_alike(font, sides, "abcdefghijklmnopqrstuvwxyz", font.info.xHeight)
    if any(c in sides for c in CAPITALS):
        out |= _sides_alike(font, sides, CAPITALS, font.info.capHeight)
    return out | {n: v for n, v in sides.items() if len(n) > 1 and n in font}  # by glyph name: T_h


def _sides_alike(font, sides, letters, top):
    """side_table for the glyphs of one case: letters a-z or A-Z, compared up to top."""
    import numpy as np
    from italic_kerning import YS, Profiles

    prof = Profiles(font)
    rows = np.flatnonzero((YS > 0) & (YS < top))
    upper = letters == CAPITALS
    cases = {"Lu", "Lt"} if upper else {"Ll"}
    named = {g.name: chr(g.unicode) for g in font if g.unicode is not None}

    def side(name, right):
        """how far in the ink begins, by row"""
        left, end, *_ = prof[name]
        return (font[name].width - end if right else left)[rows]

    def unlike(a, b):
        """how far apart the two sides are, in units; None: not one shape"""
        both = np.isfinite(a) & np.isfinite(b)
        if both.sum() <= 0.8 * max(np.isfinite(a).sum(), np.isfinite(b).sum(), 1):
            return None
        d = np.abs(a[both] - b[both])
        return float(np.minimum(d, 40).mean()) if np.mean(d <= 10) > 0.7 else None

    bases = {n: sides.get(c, (0, 0)) for n, c in
             [*((n, c) for n, c in named.items() if c in letters),
              *(() if upper else (("dotlessi", "i"), ("dotlessj", "j"), ("uni0237", "j")))] if n in font}
    known = {(n, r): side(n, r) for n in bases for r in (False, True)}
    # as they stand, then turned (upside down) and mirrored
    ways = [[(v, r, bases[n][r]) for (n, r), v in known.items()],
            [(v[::-1], not r, bases[n][r]) for (n, r), v in known.items()],
            [(v, not r, bases[n][r]) for (n, r), v in known.items()]]
    # Cyrillic drawings that are a Latin letter too (ө ә), or its shape in a locl form (Bulgarian ц as u)
    latin = {c.baseGlyph for g in font for c in g.components if len(g.components) == 1
             and "LATIN" in unicodedata.name(named.get(g.name, "\0"), "")}
    out = {n: v for n, v in bases.items() if v != (0, 0)}
    out.update({n: sides[c] for n, c in named.items()
                if c in sides and unicodedata.category(c) in cases})  # (æ œ, by hand)
    given = {n for n, c in named.items() if c in sides and is_greek(c)}

    def made_of(g):
        """the glyphs g is composed on, theirs too"""
        parts = {c.baseGlyph for c in g.components if c.baseGlyph in font}
        return parts.union(*(made_of(font[n]) for n in parts))

    for g in font:
        stem, _, suffix = g.name.partition(".")
        first = named.get(g.name) or named.get(stem.split("_")[0]) or ""
        if (suffix.split(".")[0] in ("sc", "c2sc") or g.name in bases or g.name in out or not first
                or unicodedata.category(first) not in cases or not g.width):
            continue
        if is_greek(first) and not upper:
            if not made_of(g) & given:  # (έ follows an ε the table names)
                out[g.name] = (0, 0)  # (ο made of o keeps its own)
            continue
        if not g.contours or not (upper or "LATIN" in unicodedata.name(first, "") or g.name in latin or suffix.startswith("locl")):
            continue
        mine = [side(g.name, right) for right in (False, True)]
        d = []
        for right in (False, True):
            for way in ways:
                alike = [(u, delta) for v, r, delta in way if r == right and (u := unlike(mine[right], v)) is not None]
                if alike:
                    d.append(min(alike)[1])
                    break
            else:
                d.append(0)
        d = tuple(d)
        if d != (0, 0):
            out[g.name] = d
    return out


def sides_on(font, sides, target=None):
    """The style's LOWER_SIDES given to the letters, recorded in the lib.
    target: the style's UFO as saved, under --only: the partial font lacks
    letters to compare with, so all but the table's own get what the whole run gave them."""
    before = {g.name: g.width for g in font}
    table = side_table(font, sides)
    if target:
        saved = ufoLib2.Font.open(target)
        whole = saved.lib.get(SIDES_KEY, {})
        table = {n: v for n, v in table.items() if n not in saved or any(chr(u) in sides for u in saved[n].unicodes)} | {
            n: tuple(v) for n, v in whole.items() if n in font and not any(chr(u) in sides for u in saved[n].unicodes)}
    names = sidebearings(font, table, ROWS)
    font.lib[SIDES_KEY] = {n: list(table[n]) for n in sorted(names) if n in table}
    return [n for n in names if font[n].width != before[n]]


def sides_off(font):
    """The letters as they stood before sides_on: the frame the recipes, the
    drawn glyphs' places and the finishing passes' coordinates are in.
    Returns what was taken off, for sides_again()."""
    done = font.lib.pop(SIDES_KEY, None)
    if done:
        sidebearings(font, {n: (-a, -b) for n, (a, b) in done.items() if n in font}, ROWS)
    return done


def sides_again(font, done):
    """What sides_off() took off, put back."""
    if done:
        sidebearings(font, {n: (a, b) for n, (a, b) in done.items() if n in font}, ROWS)
        font.lib[SIDES_KEY] = done


def undo(font):
    """Put back the spacing a font had before respace (its lib records the
    cuts), for scripts tuned on it (make_italic.py reads the Regular so)."""
    sides_off(font)
    done = font.lib.pop(CUT_KEY, None)
    if done:
        cut_for = classifier(font, done["cut"], done["greekLower"])
        respace(font, lambda n: -cut_for(n))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("--cut", type=int, required=True, help="units off each side of a letter")
    ap.add_argument("--greek-lower", type=int, help="units off each side of Greek lowercase (default: --cut)")
    args = ap.parse_args()
    font = ufoLib2.Font.open(args.ufo)
    if CUT_KEY in font.lib:
        sys.exit(f"{args.ufo} was respaced already ({font.lib[CUT_KEY]}); not cutting twice")
    greek = args.cut if args.greek_lower is None else args.greek_lower
    changed = respace(font, classifier(font, args.cut, greek))
    font.lib[CUT_KEY] = {"cut": args.cut, "greekLower": greek}
    font.save()
    print(f"{args.ufo}: {changed} glyphs respaced ({args.cut} per side, Greek lowercase {greek})")


if __name__ == "__main__":
    main()
