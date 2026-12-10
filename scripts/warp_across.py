"""Open a letter's counter: shift what lies right of X1 by D, stretching smoothly between X0 and X1.

    python scripts/warp_across.py UFO GLYPH D X0 X1

X0 and X1 are in the deslanted frame (x - y * tan(slant)); a point there moves
by D * smoothstep((x - X0) / (X1 - X0)), points and handles alike, anchors too,
and the advance grows by D. Stems keep their thickness; only the white between
them (and the bowl's curves across it) is stretched. Hand mend of a drawn glyph:
mark it again with scripts/drawn.py. Used for the Bold Italic's u (2026-12-10).
"""

import math
import sys

import ufoLib2


def warp(font, name, d, x0, x1):
    g = font[name]
    slope = math.tan(math.radians(-font.info.italicAngle))

    def shift(x, y):
        t = min(1.0, max(0.0, ((x - y * slope) - x0) / (x1 - x0)))
        return d * t * t * (3 - 2 * t)

    for c in g.contours:
        for p in c.points:
            p.x = round(p.x + shift(p.x, p.y))
    for a in g.anchors:
        a.x = round(a.x + shift(a.x, a.y))
    g.width = g.width + round(d)
    return g.width


if __name__ == "__main__":
    path, name = sys.argv[1], sys.argv[2]
    d, x0, x1 = (float(v) for v in sys.argv[3:6])
    ufo = ufoLib2.Font.open(path)
    print(name, "advance", warp(ufo, name, d, x0, x1))
    ufo.save()
