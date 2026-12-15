"""The Regular's ₪ (U+20AA, new shekel sign) redrawn in the Didot manner (the
designer, 2026-12-15; proofs/2026-12/ell-checks-shekel-trial-2026-12-15.pdf).
The drafted ₪ was a sans sign: four 129-unit stems and 39-unit arches
thinning slowly. Now, in the frame as drawn (100-1200, 0-1450, advance 1300):

- four stems at n's 164, three gaps alike between them;
- each arch two half-ellipses, the outer over both legs and the inner
  between them, so the stroke is the stems' weight at the sides and t's
  hairline (48) at the top, as ₼'s;
- the upper hook (an arch, its left leg to the baseline, its right leg
  from 350) and the lower one the same turned through 180 degrees about
  the frame's centre, as the sign is drawn.

Run once, then make normalize; the other styles follow in make generate.

    python scripts/regular_shekel_didot.py UFO
"""
import sys

import pathops
import ufoLib2
from fontTools.pens.transformPen import TransformPen

K = 0.56  # the half-ellipses' handles
STEM, HAIR = 164, 48  # n's stem, t's bar
L, R, TOP, CY = 100, 1200, 1450, 895  # the frame as drawn; the arch's centre height
GAP = (R - L - 4 * STEM) / 3
A1, A2 = L, L + 2 * (STEM + GAP)  # the upper hook's legs (the lower's are these turned)

font = ufoLib2.Font.open(sys.argv[1])
assert (font["n"].width, font["uni20AA"].width) == (1132, 1300), "n or ₪ is not as measured"
n_pts = {(p.x, p.y) for c in font["n"].contours for p in c.points}
assert {(206, 48), (370, 48)} <= n_pts, "n's stem is not as measured"


def half_ellipse(p, x0, x1, top):
    cx, rx, ry = (x0 + x1) / 2, (x1 - x0) / 2, top - CY
    p.moveTo((x0, CY))
    p.curveTo((x0, CY + K * ry), (cx - K * rx, top), (cx, top))
    p.curveTo((cx + K * rx, top), (x1, CY + K * ry), (x1, CY))
    p.closePath()


def rect(p, x0, y0, x1, y1):
    p.moveTo((x0, y0))
    p.lineTo((x1, y0))
    p.lineTo((x1, y1))
    p.lineTo((x0, y1))
    p.closePath()


def path(draw, *a):
    q = pathops.Path()
    draw(q.getPen(), *a)
    return q


U = pathops.PathOp.UNION
hook = pathops.op(path(half_ellipse, A1, A2 + STEM, TOP), path(half_ellipse, A1 + STEM, A2, TOP - HAIR),
                  pathops.PathOp.DIFFERENCE)
hook = pathops.op(hook, path(rect, A1, 0, A1 + STEM, CY), U)
hook = pathops.op(hook, path(rect, A2, 350, A2 + STEM, CY), U)
turned = pathops.Path()
hook.draw(TransformPen(turned.getPen(), (-1, 0, 0, -1, L + R, TOP - 16)))  # about the frame's centre
shape = pathops.op(hook, turned, U)

g = font["uni20AA"]
g.clearContours()
shape.draw(g.getPen())
for c in g.contours:
    for q in c.points:  # plain ints (numpy floats would empty the outline)
        q.x, q.y = int(round(q.x)), int(round(q.y))
        if q.type == "curve":
            q.smooth = True
font.save()
print(sys.argv[1], "uni20AA:", sum(1 for c in g.contours for p in c.points if p.type), "nodes")
