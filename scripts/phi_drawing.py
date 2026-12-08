"""Approved Bold Italic ɸ: wider white counters; its inner returns as the
refitted o draws them (make_bold.oval), no longer replaced here."""

from copy import deepcopy
from math import radians, tan

import derive
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.roundingPen import RoundingPen
from fontTools.pens.transformPen import TransformPen
from italic_geometry import XH, shear
from ufoLib2.objects import Glyph
from upright_aleph import add_extrema, fair_joins

NAME = "uni0278"


def drop_slivers(glyph):
    """The shear's rounding can leave a corner as two on-curve points a unit
    apart, a curve between them (a stub): the first is dropped with its
    handles and the second made a corner."""
    for contour in glyph.contours:
        pts = contour.points
        i = 0
        while i < len(pts):
            p = pts[i]
            if p.type == "curve" and i >= 3 and pts[i - 1].type is None and pts[i - 2].type is None:
                q = pts[i - 3]
                if q.type and abs(p.x - q.x) <= 1.5 and abs(p.y - q.y) <= 1.5:
                    p.type = "line"
                    for j in (i - 1, i - 2, i - 3):
                        contour.points.remove(pts[j])
                    pts = contour.points
                    i = 0
                    continue
            i += 1


def finish(font):
    if font.info.styleName != "Bold Italic":
        return
    # Measure the final bases in the recipe's upright frame.
    up = deepcopy(font)
    slant = tan(radians(-font.info.italicAngle))
    for name in ("o", "l", "q"):
        shear(up[name], -slant, XH / 2)
    bounds = derive.ink_bounds(up, "o")
    cx = (bounds[0] + bounds[2]) / 2
    a, b = derive.stems_at(up, "l", XH / 2)[0]
    half = (b - a) * .8 / 2
    delta = (bounds[2] - bounds[0]) * .05
    bowl = derive.to_path(up, up["o"])
    bowl.reset()
    # Add the same absolute width to both contours: extra white rather
    # than a proportional increase in the black ring's thickness.
    for contour in up["o"].contours:
        pen = BoundsPen(None)
        contour.draw(pen)
        x0, _, x1, _ = pen.bounds
        scale = (x1 - x0 + delta) / (x1 - x0)
        center = (x0 + x1) / 2
        contour.draw(TransformPen(bowl.getPen(), (scale, 0, 0, 1, center * (1 - scale), 0)))
    lo, hi = cx - half, cx + half
    outline = derive.path_op(bowl, derive.rect_path(lo, -560, hi, 1495), "UNION")
    # the stem's top serif of l and the foot of q's descender (the Regular's ɸ, the Italic's): their
    # arms only, the same on both sides of the bar (which is lighter than l's and q's stems)
    for src, box, dy in (("l", (1438, 2000), 0), ("q", (-2000, -404), -560 - derive.ink_bounds(up, "q")[1])):
        outline = derive.path_op(outline, derive.phi_arms(up, src, box, lo, hi, dy), "UNION")
    candidate = Glyph()
    outline.draw(candidate.getPen())
    fitted = Glyph()
    candidate.draw(TransformPen(RoundingPen(fitted.getPen()), (1, 0, slant, 1, -slant*XH/2, 0)))
    add_extrema(fitted)
    fair_joins(fitted)
    glyph = font[NAME]
    glyph.clearContours()
    glyph.clearComponents()
    fitted.draw(glyph.getPen())
    drop_slivers(glyph)
    # the union comes from pathops wound counter-clockwise: as the Regular
    from winding import orient

    orient(font, [NAME])
