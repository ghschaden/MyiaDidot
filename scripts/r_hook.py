"""Round italic r's inner shoulder and give retroflex r a full U-shaped hook."""

import math
from copy import deepcopy
from pathlib import Path

from fontTools.pens.transformPen import TransformPointPen
from ufoLib2.objects import Point

ROOT = Path(__file__).resolve().parent.parent
DERIVATIVES = ("r", "uni024D", "uni0279", "uni027A", "uni027B", "uni027D", "uni027E", "uni1D72", "uni1D73")


def round_shoulder(font, skip=()):
    """Fair the short return into r's ball before its derivatives are built.

    Keep the top of the return, the ball's leftmost node and its lower
    curve. Replace the two small intermediate turns with one cubic whose
    handles preserve the horizontal top and vertical lower tangent.
    """
    if "r" in skip:
        return
    points = font["r"].contours[0].points
    right = max(p.x for p in points)
    lower = [i for i, p in enumerate(points) if p.type and 690 < p.y < 710 and p.x > .64 * right]
    tips = [i for i, p in enumerate(points) if p.type and 800 < p.y < 825 and p.x > .64 * right]
    if len(lower) != 1 or not tips:
        raise ValueError("r's shoulder landmarks changed; review the rounded return")
    a, b = lower[0], max(tips, key=lambda i: points[i].y)
    if a >= b:
        raise ValueError("r's shoulder direction changed; review the rounded return")
    lo, tip = points[a], points[b]
    points[a + 1:b] = [Point(lo.x, lo.y + (tip.y - lo.y) * .7), Point(tip.x + 29, tip.y)]
    lo.smooth = tip.smooth = True
    from italic_contours import _add_extrema

    _add_extrema(points, lambda x, y: x >= lo.x and lo.y <= y <= tip.y)


def finish_shoulders(font):
    """Keep extrema and shallow joins after reflection, Boolean work and rounding."""
    if font.info.styleName not in ("Italic", "Bold Italic"):
        return
    for name in DERIVATIVES:
        if name in font and name != "uni027D":  # rebuilt from r below
            glyph = font[name]
            _finish_geometry(glyph, lambda x, y, width=glyph.width: (
                font.info.styleName == "Bold Italic" or (x > .6 * width and 650 < y < 850)))


def finish_turned_r_top(font):
    """Give Bold Italic ɺ the bracket of its l's top serif.

    ɺ is ɹ with l's top (make_italic.ITALIC_RECIPES), its bracket split in
    two curves there (l's is one); emboldened by strokes both brackets move
    whole, to the same ends. The stems' left edges coincide (l's
    shifted by dx at every height), so l's bracket, from its stem's end to
    the serif's underside, replaces ɺ's there exactly.
    """
    import derive

    if font.info.styleName != "Bold Italic" or "uni027A" not in font:
        return
    lp = font["l"].contours[0].points
    # the stem's end: a line point below the serif whose next point is a
    # handle, or a short line (60 units at most) on into the bracket (l
    # redrawn onto clean nodes, 2026-12-10: 363,1388 to 372,1423)
    def short_line(i):
        q, r = lp[i], lp[(i + 1) % len(lp)]
        return r.type == "line" and r.y > q.y and abs(r.x - q.x) + (r.y - q.y) <= 60

    starts = [i for i, p in enumerate(lp) if p.type == "line" and 1300 <= p.y <= 1420
              and (lp[(i + 1) % len(lp)].type is None or short_line(i))]
    if len(starts) != 1:
        raise ValueError("l's top bracket landmarks changed; review ɺ's top")
    s = starts[0]
    # the bracket runs to the next line point (one curve, or two since step C),
    # after the short line where there is one
    first = s + 2 if short_line(s) else s + 1
    e = next((j for j in range(first, len(lp)) if lp[j].type == "line"), None)
    if e is None or not lp[e - 1].type:
        raise ValueError("l's top bracket landmarks changed; review ɺ's top")
    bracket = lp[s + 1:e]  # the handles and curve ends up to the serif's underside
    corner = lp[e]
    dx = round(derive.stems_at(font, "uni027A", 1300)[-1][0] - derive.stems_at(font, "l", 1300)[0][0])
    _run_as(font["uni027A"], font["l"].contours[0])
    points = font["uni027A"].contours[0].points
    # (within a few units: the two are fitted and rounded apart; the
    # serif's corner within 8: ɺ's stem thinner than l's since 2026-11-30,
    # trimmed to ɹ's, the stroker sets its serif's underside 6 left)
    a = [i for i, p in enumerate(points) if p.type == "line" and abs(p.x - lp[s].x - dx) <= 4 and p.y == lp[s].y]
    b = [i for i, p in enumerate(points) if p.type == "line" and abs(p.x - corner.x - dx) <= 8 and p.y == corner.y]
    if len(a) != 1 or len(b) != 1 or not a[0] < b[0]:
        near = [(round(p.x), p.y, p.type) for p in points if p.type and p.y >= lp[s].y - 60]
        raise ValueError(f"ɺ's top no longer meets l's stem edge (l's at {lp[s].x + dx:.0f},{lp[s].y}, "
                         f"corner {corner.x + dx:.0f},{corner.y}; ɺ's nodes there {near}); review ɺ's top")
    new = []
    for p in bracket:
        q = deepcopy(p)
        q.x += dx
        new.append(q)
    points[a[0]].x, points[b[0]].x = lp[s].x + dx, corner.x + dx
    points[a[0] + 1:b[0]] = new


def _run_as(glyph, model):
    """glyph's first contour turned to run the way model does (the cleaning
    may draw it either way round; the bracket is found by its order)"""
    from fontTools.pens.pointPen import ReverseContourPointPen
    from ufoLib2.objects import Glyph

    def area(c):
        P = [(p.x, p.y) for p in c.points if p.type]
        return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]))

    contour = glyph.contours[0]
    if area(contour) * area(model) >= 0:
        return
    turned = Glyph()
    contour.drawPoints(ReverseContourPointPen(turned.getPointPen()))
    contour.points[:] = turned.contours[0].points


def _finish_geometry(glyph, region):
    from italic_contours import _add_extrema, _align_handles
    from style_write import round_smoothly

    for contour in glyph.contours:
        for _ in range(4):
            before = deepcopy(contour.points)
            _align_handles(contour.points, region)
            _add_extrema(contour.points, lambda x, y: True)
            round_smoothly(contour.points)
            if before == contour.points:
                break
        else:
            raise ValueError(f"{glyph.name}: r contour finishing did not settle")


def finish(font):
    """Build ɽ from the final r body and the unified Didot retroflex hook.

    Uses the same continuous left-tapering Didot retroflex hook as ɖ ɳ ɭ ʈ ɻ
    (depth -402, slimming smoothly down the left edge of r's stem to its
    turning point, ending in the Didot teardrop ball). The body follows r
    exactly. Only outlines are replaced: ɽ keeps its own advance, anchors
    and glyph metadata.
    """
    if font.info.styleName not in ("Italic", "Bold Italic") or "uni027D" not in font:
        return
    body = deepcopy(font["r"])
    points = body.contours[0].points
    inner = [i for i, p in enumerate(points) if p.type and 115 <= p.y <= 130 and p.x > 300]
    outer = [i for i, p in enumerate(points) if p.type and 0 <= p.y <= 4 and p.x < 200]
    if len(inner) != 1 or len(outer) != 1 or inner[0] >= outer[0]:
        raise ValueError("r's stem landmarks changed; review the retroflex hook")
    a, b = inner[0], outer[0]
    slope = math.tan(math.radians(-font.info.italicAngle))
    l_up = points[b].x - slope * points[b].y
    r_up = points[a].x - slope * points[a].y
    sy = 402 / 420
    # Match r's exact outer-left stem line (points[b] -> points[b + 1]) so the
    # taper leaves the stem with zero corner or bend.
    stem_top = points[b + 1]
    k_l = (stem_top.x - points[b].x) / (stem_top.y - points[b].y)
    if font.info.styleName == "Italic":
        x_bot = r_up + 127.0
        x_h1 = l_up + (x_bot - l_up) * 0.40
        y_end = round(48 * sy)
        y_h2 = round(-246 * sy)
        raw = [
            (r_up, -119 * sy, "curve", True),
            (r_up, -268 * sy, None, False),
            (r_up + 20, -374 * sy, None, False),
            (r_up + 110, -374 * sy, "curve", True),
            (r_up + 172, -374 * sy, None, False),
            (r_up + 196, -333 * sy, None, False),
            (r_up + 196, -279 * sy, "curve", True),
            (r_up + 196, -262 * sy, None, False),
            (r_up + 191, -230 * sy, None, False),
            (r_up + 186, -208 * sy, "curve", True),
            (r_up + 181, -187 * sy, None, False),
            (r_up + 177, -160 * sy, None, False),
            (r_up + 177, -144 * sy, "curve", True),
            (r_up + 177, -92 * sy, None, False),
            (r_up + 210, -69 * sy, None, False),
            (r_up + 253, -69 * sy, "curve", True),
            (r_up + 305, -69 * sy, None, False),
            (r_up + 352, -108 * sy, None, False),
            (r_up + 352, -195 * sy, "curve", True),
            (r_up + 352, -332 * sy, None, False),
            (r_up + 245, -420 * sy, None, False),
            (x_bot, -420 * sy, "curve", True),
            (x_h1, -420 * sy, None, False),
        ]
    else:
        x_bot = r_up + 87.0
        x_h1 = l_up + (x_bot - l_up) * 0.50
        y_end = round(56 * sy)
        y_h2 = round(-242 * sy)
        raw = [
            (r_up, -115 * sy, "curve", True),
            (r_up, -265 * sy, None, False),
            (r_up, -366 * sy, None, False),
            (r_up + 69, -366 * sy, "curve", True),
            (r_up + 136, -366 * sy, None, False),
            (r_up + 162, -330 * sy, None, False),
            (r_up + 162, -283 * sy, "curve", True),
            (r_up + 162, -264 * sy, None, False),
            (r_up + 159, -240 * sy, None, False),
            (r_up + 149, -203 * sy, "curve", True),
            (r_up + 139, -166 * sy, None, False),
            (r_up + 137, -148 * sy, None, False),
            (r_up + 137, -130 * sy, "curve", True),
            (r_up + 137, -72 * sy, None, False),
            (r_up + 180, -46 * sy, None, False),
            (r_up + 236, -46 * sy, "curve", True),
            (r_up + 305, -46 * sy, None, False),
            (r_up + 366, -90 * sy, None, False),
            (r_up + 366, -188 * sy, "curve", True),
            (r_up + 366, -329 * sy, None, False),
            (r_up + 195, -420 * sy, None, False),
            (x_bot, -420 * sy, "curve", True),
            (x_h1, -420 * sy, None, False),
        ]
    hook = [Point(round(x + slope * y), round(y), ptype, smooth) for x, y, ptype, smooth in raw]
    hook.append(Point(round(points[b].x + k_l * y_h2), y_h2, None, False))
    hook.append(Point(round(points[b].x + k_l * y_end), y_end, "curve", True))
    # Ease the inner stem into its slanted continuation with the existing
    # shoulder tangent, avoiding a new corner at the attachment height.
    node, incoming = points[a], points[a - 1]
    target = hook[0]
    handles = [Point(round(node.x + (node.x - incoming.x) * .35),
                     round(node.y + (node.y - incoming.y) * .35)),
               Point(round(target.x + slope * 80), target.y + 80)]
    points[a + 1:b + 1] = handles + hook
    glyph = font["uni027D"]
    glyph.clearContours()
    body.drawPoints(glyph.getPointPen())
    _finish_geometry(glyph, lambda x, y: y < 130)
    if "uni2C79" in font:  # ⱹ: ɽ turned, on its own sides
        turned = font["uni2C79"]
        left = turned.getBounds(font).xMin
        turned.clearContours()
        glyph.drawPoints(TransformPointPen(turned.getPointPen(), (-1, 0, 0, -1, 0, font.info.xHeight)))
        turned.move((round(left - turned.getBounds(font).xMin), 0))

