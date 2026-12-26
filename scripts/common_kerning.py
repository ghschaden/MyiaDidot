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

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern_clear  # noqa: E402
from kern_twins import TWINS  # noqa: E402

KEY = "org.myiadidot.commonPairs"  # {"left right": the kerning before, or "none"}
FOLLOW = {"public.kern2.a": "public.kern2.agrave", "public.kern2.c": "public.kern2.egrave"}


def tables():
    """{style: (pairs, moved)}"""
    from data_bold import BOLD_COMMON_MOVED, BOLD_COMMON_PAIRS
    from data_bold_italic import BOLD_ITALIC_COMMON_PAIRS
    from data_italic import ITALIC_COMMON_MOVED, ITALIC_COMMON_PAIRS
    from data_regular import COMMON_PAIRS

    return {"Regular": (COMMON_PAIRS, {}), "Italic": (ITALIC_COMMON_PAIRS, ITALIC_COMMON_MOVED),
            "Bold": (BOLD_COMMON_PAIRS, BOLD_COMMON_MOVED), "BoldItalic": (BOLD_ITALIC_COMMON_PAIRS, {})}


def keys(font, letter, side):
    """The kerning keys the letter's pairs are written to."""
    groups = {m: g for g, members in font.groups.items() if g.startswith(f"public.kern{side}.") for m in members}
    names = {g.unicode: g.name for g in font if g.unicode is not None}
    name = names[ord(letter)]
    if name in groups:
        group = groups[name]
        return [group] + ([FOLLOW[group]] if FOLLOW.get(group) in font.groups else [])
    accented = [n for u, n in sorted(names.items())
                if n != name and n not in groups and unicodedata.normalize("NFD", chr(u))[0] == letter]
    return [name, *accented]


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
    for (a, b), d in pairs.items():
        for left in keys(font, a, 1):
            for right in keys(font, b, 2):
                changes[left, right] = changes.get((left, right), 0) + d
    font.lib[KEY] = {" ".join(p): font.kerning.get(p, "none") for p in sorted(changes)}
    for pair, d in changes.items():
        font.kerning[pair] = font.kerning.get(pair, 0) + d
    return changes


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
