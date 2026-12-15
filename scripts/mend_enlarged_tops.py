"""TODO 4, the Regular's enlarged capitals Ɣ Ɩ (2026-12-15): tops onto O's overshoot.

    python scripts/mend_enlarged_tops.py [UFO]

A RECORD once run: each glyph's ink must still span what it did, or it is refused.
Both kept derived glyphs (derive enlarge from ɣ ɩ) stopped short of the round
capital top: Ɣ's horns at 1425 (γ's sit on the lowercase overshoot, 900), Ɩ's
flag at 1455; O reaches 1462. Each is stretched upright about its own bottom
so its top lands there; nothing else moves more than its 2% (Ɣ) or 0.5% (Ɩ).
"""
import sys

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen

TOP = 1462  # O's overshoot in the Regular and the Bold
WAS = {"uni0194": (-500, 1425), "uni0196": (-28, 1455)}
# the Bold's Ɩ is drawn (kept 2026-12-13) and follows by the same stretch,
# then is re-marked drawn; its Ɣ is generated and follows by itself
BOLD = {"uni0196": (-28, 1455)}


def ink(font, name):
    pen = BoundsPen(font)
    font[name].draw(pen)
    return pen.bounds


def main(path="sources/MyiaDidot-Regular.ufo"):
    font = ufoLib2.Font.open(path)
    assert round(ink(font, "O")[3]) == TOP
    was = BOLD if "Bold" in path else WAS
    for name, (y0, y1) in was.items():
        b = ink(font, name)
        assert (round(b[1]), round(b[3])) == (y0, y1), (name, b)
        k = (TOP - b[1]) / (b[3] - b[1])
        for c in font[name]:
            for p in c:
                p.y = int(round(b[1] + (p.y - b[1]) * k))  # plain ints: ufoLib2 drops numpy floats
        b2 = ink(font, name)
        assert abs(b2[3] - TOP) <= 1 and abs(b2[1] - b[1]) <= 1, (name, b2)
        print(name, [round(v) for v in b], "->", [round(v) for v in b2])
    font.save()


if __name__ == "__main__":
    main(*sys.argv[1:])
