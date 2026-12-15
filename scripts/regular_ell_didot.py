"""The Regular's ℓ (U+2113) redrawn in the Didot manner (the designer,
2026-12-15; proofs/2026-12/ell-didot-trial{,2,3}-2026-12-15.pdf: version A2
with the crossing run on), from Myia's own parts:

- t's stem (x 210-372) and t's foot with its vertical cut, as t has them;
- a narrow loop, thick only where it is the stem, a hairline (48, t's
  bar) over the top (1512: the ascender 1496 and a round top's overshoot)
  and down the right (extreme at 590), back into the stem's right edge at
  640;
- the loop's hairline run on through the stem along the tangents its two
  edges arrive with, cut upright at 110 (a level stub read as a second
  stroke: "a smooth continuation of what is on the other side");
- side bearings 60.

Replaces the calligraphic ℓ of regular_ell.py (2026-12-03). Run once, then
make normalize; the italics slant it with the rest (data_italic.
SLOPED_IN_ROMAN), the Bold follows in make generate.

    python scripts/regular_ell_didot.py UFO
"""
import math
import sys

import pathops
import ufoLib2

J, R = 640, 590  # the loop's join into the stem, its right extreme
H = 48  # t's bar, the Regular's hairline
TOP = 1512
SIDE = 60

font = ufoLib2.Font.open(sys.argv[1])
t = {(p.x, p.y) for c in font["t"].contours for p in c.points}
assert {(372, 190), (486, 68), (622, 272), (670, 272), (427, -16), (210, 196)} <= t, "t's stem and foot are not as measured"
assert (font["t"].width, H) == (730, 884 - 836), "t's bar is not as measured"


def stem_foot(p):  # t's
    p.moveTo((372, J + 300))
    p.lineTo((372, 190))
    p.curveTo((372, 94), (413, 68), (486, 68))
    p.curveTo((576, 68), (616, 180), (622, 272))
    p.lineTo((670, 272))
    p.curveTo((659, 130), (591, -16), (427, -16))
    p.curveTo((317, -16), (210, 37), (210, 196))
    p.lineTo((210, J + 300))
    p.closePath()


MID = (TOP + J) / 2 + 40


def loop_outer(p):
    """up the stem's left edge, over the top, down the right, into the stem's right edge at J"""
    p.moveTo((210, J + 300))
    p.curveTo((210, 1370), (300, TOP), (420, TOP))
    p.curveTo((R - 60, TOP), (R, TOP - 120), (R, MID))
    p.curveTo((R, MID - 0.45 * (MID - J)), (480, J + 70), (372, J))
    p.lineTo((210, J))
    p.closePath()


def counter(p):
    """the stem's right edge, then the hairline's inside, 48 at the top and right"""
    p.moveTo((372, J + 68))
    p.lineTo((372, 1150))
    p.curveTo((372, 1340), (392, TOP - H), (425, TOP - H))
    p.curveTo((R - H - 50, TOP - H), (R - H, TOP - 150), (R - H, MID))
    p.curveTo((R - H, MID - 0.45 * (MID - J)), (470, J + 133), (372, J + 68))
    p.closePath()


def crossing(p):
    """the hairline run on through the stem along its edges' tangents
    (outer from 480,J+70, inner from 470,J+133), cut upright at x0"""
    x0 = 110
    p.moveTo((372, J))
    p.lineTo((372, J + 68))
    p.lineTo((x0, J + 68 - (372 - x0) * 65 / 98))
    p.lineTo((x0, J - (372 - x0) * 70 / 108))
    p.closePath()


def path(draw):
    q = pathops.Path()
    draw(q.getPen())
    return q


shape = pathops.op(path(stem_foot), path(loop_outer), pathops.PathOp.UNION)
shape = pathops.op(shape, path(counter), pathops.PathOp.DIFFERENCE)
shape = pathops.op(shape, path(crossing), pathops.PathOp.UNION)
g = font["uni2113"]
g.clearContours()
shape.draw(g.getPen())
xs = [p.x for c in g.contours for p in c.points]
dx = SIDE - min(xs)
for c in g.contours:
    for p in c.points:  # plain ints (numpy floats would empty the outline)
        p.x, p.y = int(round(p.x + dx)), int(round(p.y))
# smooth where the two sides leave a node along one line (pens draw corners)
for c in g.contours:
    for i, p in enumerate(c.points):
        a, b = c.points[i - 1], c.points[(i + 1) % len(c.points)]
        if p.type and (a.type is None or b.type is None):
            turn = math.degrees(math.atan2(b.y - p.y, b.x - p.x) - math.atan2(p.y - a.y, p.x - a.x))
            p.smooth = abs((turn + 180) % 360 - 180) < 2
g.width = int(max(xs) + dx + SIDE)
font.save()
print(sys.argv[1], "uni2113:", g.width, "advance,", sum(1 for c in g.contours for p in c.points if p.type), "nodes")
