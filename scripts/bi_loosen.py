"""Bold Italic lowercase: add SIDE units of white on each side of the drawn base letters of a script.

    python scripts/bi_loosen.py UFO greek|latin|cyrillic [--side N]

The Bold Italic's core letters were redrawn (2026-12-11) and are kept as
saved, so BOLD_ITALIC_CUT and BOLD_ITALIC_CUT_GREEK no longer reach them
(ν θ and θ ρ touched, 2026-12-13). Outline and anchors of every lowercase
drawn letter of SCRIPT that has contours and no components (and is not a small
cap or other suffixed form) move SIDE right and the advance grows by
2 SIDE; the other lowercase letters, composites and derived letters are made
again from them by `make generate`. Recorded in the font's lib (KEYS); a second run on
the same script refuses.
"""

import argparse
import sys
import unicodedata

import ufoLib2

KEYS = {"greek": "org.myiadidot.greekLoosened", "latin": "org.myiadidot.latinLoosened",
        "cyrillic": "org.myiadidot.cyrillicLoosened"}
DEFAULT = {"greek": 14, "latin": 6, "cyrillic": 6}


def in_script(ch, script):
    if unicodedata.category(ch) != "Ll":
        return False
    return script in unicodedata.name(ch, "").split()[0].lower() if unicodedata.name(ch, "") else False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ufo")
    ap.add_argument("script", choices=KEYS)
    ap.add_argument("--side", type=int)
    a = ap.parse_args()
    side = a.side if a.side is not None else DEFAULT[a.script]
    f = ufoLib2.Font.open(a.ufo)
    key = KEYS[a.script]
    if key in f.lib:
        sys.exit(f"{a.ufo}: {a.script} was loosened already ({f.lib[key]})")
    n = 0
    for g in f:
        if g.unicode is None or "." in g.name or not g.contours or g.components or "org.myiadidot.drawn" not in g.lib:
            continue
        ch = chr(g.unicode)
        if a.script == "greek":
            ok = g.unicode in set(range(0x3B1, 0x3CA)) | {0x3D1, 0x3D5, 0x3D6, 0x3F0, 0x3F1, 0x3F5}
        else:
            ok = in_script(ch, a.script)
        if not ok:
            continue
        for c in g.contours:
            for p in c.points:
                p.x = int(p.x + side)
        for an in g.anchors:
            an.x = int(an.x + side)
        g.width = int(g.width + 2 * side)
        n += 1
    f.lib[key] = {"side": side, "glyphs": n, "date": "2026-12-13"}
    f.save()
    print(f"{a.script}: {n} glyphs, {side} a side")


if __name__ == "__main__":
    main()
