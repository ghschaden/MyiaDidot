"""The Bold Italic's ц щ: the tail under the last stem drawn again.

    python scripts/bi_tse_tail.py [UFO]

The Bold Italic's ц щ are drawn and kept (redrawn onto clean nodes,
2026-12-11). Their tail's right edge bent in under the exit stroke (977
at -21) and out again (995 at -175), a dent where the stem runs into the
tail; the left edge ran diagonal, then upright, then into the foot; the
foot hung to -462 and reached 370 units left of the right edge (the
Italic's 310). The designer's review, 2026-12-17: too low, too far left,
an unsmooth transition into the hook. Drawn again after the Italic's
tail: the right edge from the exit stroke's foot easing 7 units left and
upright again at -250 (an inflection between: an edge straight from the
foot jumped 45x in curvature there, curvature.extremes), the left edge
one curve from the bowl's join to the upright, the foot at -430 and 290
units left. The Bulgarian ц щ are components of these and follow.

In щ the left edge of the middle stroke (678,125 to the hairline's join at
738,358) is one curve, as ц draws it, not three (a lump at 683,174).

Run once; refuses a glyph that is no longer as it was drawn on 2026-12-11.
Then mark the two drawn again (scripts/drawn.py).
"""

import sys

import ufoLib2
from ufoLib2.objects import Point

# ц's tail, from the handle after the exit stroke's foot (977,-21) to the
# handle before the bowl's join (864,-22): (x, y, type, smooth)
TAIL = [(977, -81, None, False), (970, -210, None, False), (970, -250, "curve", True),
        (970, -385, None, False), (820, -430, None, False), (690, -430, "curve", False),
        (698, -378, "line", False),
        (758, -378, None, False), (783, -305, None, False), (783, -260, "curve", True),
        (783, -170, None, False), (800, -120, None, False)]
# glyph: (the exit stroke's foot, the bowl's join, the tail's x offset)
WHERE = {"uni0446": ((977, -21), (864, -22), 0), "uni0449": ((1458, -23), (1346, -21), 481)}


def mend(font):
    for name, (a, b, dx) in WHERE.items():
        pts = font[name].contours[0].points
        at = {(p.x, p.y): i for i, p in enumerate(pts) if p.type}
        i, j = at[a], at[b]
        if j - i != 17:
            raise SystemExit(f"{name}: the tail is not as drawn on 2026-12-11 ({j - i - 1} points between)")
        pts[i + 1:j] = [Point(x + dx, y, type=t, smooth=s) for x, y, t, s in TAIL]
        pts[i].smooth = True
    pts = font["uni0449"].contours[0].points
    at = {(p.x, p.y): i for i, p in enumerate(pts) if p.type}
    i, j = at[(678, 125)], at[(738, 358)]
    if j - i != 9:
        raise SystemExit(f"uni0449: the middle stroke's edge is not as drawn on 2026-12-11 ({j - i - 1} points between)")
    pts[i + 1:j] = [Point(678, 190), Point(715, 295)]


if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1] if len(sys.argv) > 1 else "sources/MyiaDidot-BoldItalic.ufo")
    mend(font)
    font.save()
