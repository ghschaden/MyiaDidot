"""One letterform, one distance: a Cyrillic or Greek letter drawn as a Latin
one takes the Latin letter's kerning beside the signs.

    python scripts/kern_twins.py UFO [--dry-run]

The signs' kerns were fitted script by script, the Latin against six
references and the Greek against two, so the same outline stood at two
distances (the Bold's C. and С. 55 units apart). Run on the Regular;
make_italic.py and make_bold.py apply it to the styles they make, after their
own tables and sides and before kern_clear.py, which opens what would touch.
A side counts as the same where the two outlines, sidebearing included, are
within TOLERANCE on every row (an italic's т is no Latin t). The value goes
to the letter's kerning group, where it has one.
Test: tests/test_kern_twins.py.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
from italic_kerning import Profiles  # noqa: E402

TWINS = (("уоахесріјѕ", "yoaxecpijs"), ("АВЕКМНОРСТХІЈЅ", "ABEKMHOPCTXIJS"), ("ΑΒΕΖΗΙΚΜΝΟΡΤΧ", "ABEZHIKMNOPTX"))
AFTER = ("period", "comma", "ellipsis", "colon", "semicolon", "quoteright", "quotedblright", "quoteleft",
         "quotedblleft", "parenright", "bracketright", "braceright", "endash", "emdash", "hyphen")
BEFORE = ("quoteleft", "quotedblleft", "quotesinglbase", "quotedblbase", "parenleft", "bracketleft",
          "braceleft", "hyphen", "endash", "emdash")
LOW = ("quotesinglbase", "quotedblbase")
DESCENDS = -200  # p and р meet a low quote with their descender, the и н of р's group do not
EXCEPT = {("uni0421", "hyphen")}  # Є stands in С's group and wants that value
TOLERANCE = 4


def group(font, name, side):
    """name's kerning group on that side (1: first of a pair), or name"""
    return next((k for k, v in font.groups.items() if k.startswith(f"public.kern{side}.") and name in v), name)


def value(font, a, b):
    """The kerning a b takes: the letters' own before their groups'."""
    for x in dict.fromkeys((a, group(font, a, 1))):
        for y in dict.fromkeys((b, group(font, b, 2))):
            if (x, y) in font.kerning:
                return font.kerning[x, y]
    return 0


def put(font, a, b, v):
    """v for a b, on their groups, the two letters' own exceptions gone; after a
    low quote a letter with a descender has it alone"""
    ga, gb = group(font, a, 1), group(font, b, 2)
    if a in LOW and (box := font[b].getBounds(font)) and box.yMin < DESCENDS:
        font.kerning[a, b] = v
        return
    for pair in ((a, b), (a, gb), (ga, b)):
        font.kerning.pop(pair, None)
    font.kerning[ga, gb] = v


def one_edge(font, prof, a, b, right):
    """Whether two letters have one outline on that side, sidebearing included."""
    def edge(name):
        left, end, *_ = prof[name]
        return font[name].width - end if right else left

    x, y = edge(a), edge(b)
    both = np.isfinite(x) & np.isfinite(y)
    return bool((np.isfinite(x) != np.isfinite(y)).sum() <= 3 and both.any() and np.abs(x[both] - y[both]).max() <= TOLERANCE)


def alike(font):
    """[(twin, latin, right side?)] of the letters with one outline on that side"""
    cmap = {u: g.name for g in font for u in g.unicodes}
    prof = Profiles(font)

    out = []
    for theirs, latin in TWINS:
        for t, m in zip(theirs, latin, strict=True):
            t, m = cmap.get(ord(t)), cmap.get(ord(m))
            if not t or not m:
                continue
            out += [(t, m, right) for right in (True, False) if one_edge(font, prof, t, m, right)]
    return out


def differing(font):
    """[(pair, its kerning, the Latin letter's)] where a twin is kerned unlike it"""
    out = []
    for t, m, right in alike(font):
        for sign in AFTER if right else BEFORE:
            pair, model = ((t, sign), (m, sign)) if right else ((sign, t), (sign, m))
            if sign in font and pair not in EXCEPT and (v := value(font, *pair)) != (w := value(font, *model)):
                out.append((pair, v, w))
    return out


def apply(font):
    """Every twin kerned as its Latin letter; what changed, as differing()."""
    done = differing(font)
    for pair, _, w in done:
        put(font, *pair, w)
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    font = ufoLib2.Font.open(a.ufo)
    for (x, y), v, w in apply(font):
        print(f"kern_twins: {x} {y} {v} -> {w}")
    if not a.dry_run:
        font.save()


if __name__ == "__main__":
    main()
