"""Common Latin pairs kerned per style, on top of what the style has.

    python scripts/common_kerning.py UFO [--dry-run]

Each style's table (COMMON_PAIRS in data_regular.py, ITALIC_, BOLD_ and
BOLD_ITALIC_COMMON_PAIRS) says by how many units a pair of letters is moved,
"Vs": -70. The change goes to the letters' kerning groups; a letter in no
group brings the letters composed on it along (s: ś š), and the groups of
the accented a and c e o follow the plain ones (docs/claude/spacing.md: an
accented group gets its base pair's change).

moved: letters whose right side was changed after their pairs were chosen
({"R": 45}): what is already kerned after them, and after the Cyrillic and Greek
letters drawn as they are, stays where it stood.

An accented letter in a table ("ĽT", "Fĩ") is itself alone, on top of what its
group has, and so are the few of ITSELF.

accented(): what is kerned by a plain letter's own glyph is given to the
letters composed on it.

on() records what was there (lib KEY) and off() puts it back, as
respace.sides_on and sides_off do: a style is made from its source without
the source's own common pairs, so none reaches another style by itself.
Before kern_twins.py and kern_clear.py; kern_clear.undo() comes before off().
The pairs held: tests/data/common-pairs.txt (tests/test_latin_pairs.py).
"""

import argparse
import sys
import unicodedata
from pathlib import Path
from string import ascii_letters

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern_clear  # noqa: E402
from kern_twins import TWINS  # noqa: E402

KEY = "org.myiadidot.commonPairs"  # {"left right": the kerning before, or "none"}
ITSELF = "\u00e6\u0404\u044d"  # æ Є э: in a group with a, С and з, whose shapes meet a neighbour otherwise
FOLLOW = {"public.kern2.a": "public.kern2.agrave", "public.kern2.c": "public.kern2.egrave"}


def tables():
    """{style: (pairs, moved)}"""
    from data_bold import BOLD_COMMON_MOVED, BOLD_COMMON_PAIRS
    from data_bold_italic import BOLD_ITALIC_COMMON_PAIRS
    from data_italic import ITALIC_COMMON_MOVED, ITALIC_COMMON_PAIRS
    from data_regular import COMMON_PAIRS

    return {"Regular": (COMMON_PAIRS, {}), "Italic": (ITALIC_COMMON_PAIRS, ITALIC_COMMON_MOVED),
            "Bold": (BOLD_COMMON_PAIRS, BOLD_COMMON_MOVED), "BoldItalic": (BOLD_ITALIC_COMMON_PAIRS, {})}


def itself(letter):
    """Whether the letter named in a table is itself alone, not its group: an accented one (Ľ, ĩ), and ITSELF."""
    return letter in ITSELF or unicodedata.normalize("NFD", letter) != letter


def keys(font, letter, side):
    """The kerning keys the letter's pairs are written to."""
    groups = {m: g for g, members in font.groups.items() if g.startswith(f"public.kern{side}.") for m in members}
    names = {g.unicode: g.name for g in font if g.unicode is not None}
    name = names[ord(letter)]
    if itself(letter):
        return [name]
    if name in groups:
        group = groups[name]
        return [group] + ([FOLLOW[group]] if FOLLOW.get(group) in font.groups else [])
    accented = [n for u, n in sorted(names.items())
                if n != name and n not in groups and unicodedata.normalize("NFD", chr(u))[0] == letter]
    return [name, *accented]


def side_groups(font):
    """{side: {glyph: its kerning group}}"""
    return {s: {m: g for g, members in font.groups.items() if g.startswith(f"public.kern{s}.") for m in members}
            for s in (1, 2)}


def composed(font, letter):
    """The letter's glyph and those of the Latin letters composed on it (a: à ą ạ)."""
    names = {g.unicode: g.name for g in font if g.unicode is not None}
    return [n for u, n in sorted(names.items()) if (u < 0x250 or 0x1E00 <= u < 0x1F00)
            and unicodedata.normalize("NFD", chr(u))[0] == letter]


def accented(font):
    """{pair: value}: a kern written to a plain letter's own glyph (the Bold's
    a g) for the letters composed on it too, which stand in its group and had
    none (âg). Not where they have a value, nor for the groups of the accented a
    and c e o after a letter, whose marks have theirs."""
    names = {g.name: chr(g.unicode) for g in font if g.unicode is not None}
    groups = side_groups(font)
    kerning, out = dict(font.kerning), {}

    def forms(key):
        ch = names.get(key, "")
        return [key] + ([n for n in composed(font, ch) if n != key] if ch in ascii_letters and ch else [])

    for (a, b), value in kerning.items():
        if any(x in names and names[x] not in ascii_letters or x.endswith(".sc") for x in (a, b)):
            continue
        for left in forms(a):
            for right in forms(b):
                lg, rg = groups[1].get(left, left), groups[2].get(right, right)
                if right != b and rg in FOLLOW.values() or any(p in kerning for p in ((left, right), (lg, right), (left, rg))):
                    continue
                out[left, right] = value
    return out


def on(font, pairs, moved=None):
    """The table given to the font, recorded in its lib; the pairs changed."""
    changes = {}
    for letter, d in (moved or {}).items():
        same = set()
        for ch in (letter, *(t for theirs, latin in TWINS for t, m in zip(theirs, latin, strict=True) if m == letter)):
            name = next((g.name for g in font if ord(ch) in g.unicodes), None)
            own = f"public.kern1.{name}"  # (В stands in Б's group, which has not moved: its own pairs alone)
            same |= {name, own, *font.groups.get(own, ())}
        for pair in font.kerning:
            if pair[0] in same:
                changes[pair] = changes.get(pair, 0) - d
    groups = side_groups(font)
    marked = [p for p in pairs if itself(p[0]) or itself(p[1])]
    for a, b in pairs:
        if (a + b) not in marked:
            for left in keys(font, a, 1):
                for right in keys(font, b, 2):
                    changes[left, right] = changes.get((left, right), 0) + pairs[a + b]
    plain = {p: font.kerning.get(p, 0) + d for p, d in changes.items()}
    for a, b in marked:  # on top of what its group has, the plain letters' change with it
        for left in keys(font, a, 1):
            for right in keys(font, b, 2):
                lg, rg = groups[1].get(left, left), groups[2].get(right, right)
                has = next((k[p] for p in ((left, right), (left, rg), (lg, right), (lg, rg))
                            for k in (plain, font.kerning) if p in k), 0)
                changes[left, right] = has - font.kerning.get((left, right), 0) + pairs[a + b]
    font.lib[KEY] = {" ".join(p): font.kerning.get(p, "none") for p in sorted(changes)}
    for pair, d in changes.items():
        font.kerning[pair] = font.kerning.get(pair, 0) + d
    marked = accented(font)
    font.lib[KEY].update({" ".join(p): "none" for p in sorted(marked)})
    font.kerning.update(marked)
    return {**changes, **marked}


def before(font):
    """The kerning without the common pairs, the font left as it is (smallcaps.py
    reads the capitals' so: these were measured on the capitals alone)."""
    was = {tuple(k.split(" ")): v for k, v in font.lib.get(KEY, {}).items()}
    return {p: was.get(p, v) for p, v in font.kerning.items() if was.get(p, v) != "none"}


def off(font):
    """The kerning as it was before on() (kern_clear.undo() first)."""
    for key, was in font.lib.pop(KEY, {}).items():
        pair = tuple(key.split(" "))
        if was == "none":
            font.kerning.pop(pair, None)
        else:
            font.kerning[pair] = was


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    font = ufoLib2.Font.open(a.ufo)
    kern_clear.undo(font)  # (kern_clear.py runs after this one)
    off(font)
    done = on(font, *tables()[Path(a.ufo).stem.split("-", 1)[-1]])
    print(f"common_kerning: {len(done)} kerning entries")
    if not a.dry_run:
        font.save()


if __name__ == "__main__":
    sys.exit(main())
