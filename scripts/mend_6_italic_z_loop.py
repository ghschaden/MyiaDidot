"""The Italic's ʑ: the loop's counter rounder where it comes down into the
baseline stroke (the designer, 2026-12-15, TODO 6; the lint sheet). Its
lower left was a straight line (537,133 -> 521,79, the upright tail's edge)
meeting the bottom curve in a corner, so the counter ran into the baseline
in a point; the curve recipes left it wherever the tail and the loop were
put (trials: loop radii, the tail moved 33 left, the curl turned 300-325).
Redrawn: the left side carried round in one curve from 538,135 (along its
tangent there) into the bottom at 563,54, a node on the extreme with a
level tangent; the degenerate node beside 538,135 taken out.

    python scripts/mend_6_italic_z_loop.py ITALIC_UFO
Then mark it drawn (scripts/drawn.py) and make normalize.
"""
import sys

import ufoLib2
from ufoLib2.objects import Point

font = ufoLib2.Font.open(sys.argv[1])
g = font["uni0291"]
c = g.contours[1]
want = [(563, 54), (582, 63), (604, 95), (614, 135), (618, 151), (620, 165), (620, 177), (620, 202),
        (612, 218), (598, 218), (577, 218), (550, 181), (538, 135), (537, 134), (537, 134), (537, 133),
        (521, 79), (535, 69), (548, 60)]
assert [(p.x, p.y) for p in c.points] == want, "ʑ's counter is not as measured"
new = [(563, 54, "curve", True), (585, 54, None, False), (604, 95, None, False), (614, 135, "curve", True),
       (618, 151, None, False), (620, 165, None, False), (620, 177, "curve", True), (620, 202, None, False),
       (612, 218, None, False), (598, 218, "curve", True), (577, 218, None, False), (550, 181, None, False),
       (538, 135, "curve", True), (528, 96, None, False), (541, 54, None, False)]
c.points.clear()
for x, y, t, s in new:
    c.points.append(Point(x, y, t, smooth=s))
font.save()
print("ʑ: the counter's lower left round")
