"""The Regular's ℓ (U+2113) redrawn: its loop one stroke (the designer,
2026-12-03; TODO.md step 3; the weight C1 chosen on
proofs/2026-12/ell-one-stroke-2026-12-03.pdf, the entry C5 on
proofs/2026-12/ell-curve-2026-12-03.pdf).

    python scripts/regular_ell.py UFO [X0 Y0 ANGLE [RUN]]

(X0 Y0 ANGLE RUN: a trial's entry, its angle and the run past the stem;
ELL_DUMP=FILE writes the stroke's curves as JSON for a trial's drawing.)

The ℓ drafted by draft_letterlike.script_l closed its loop onto the stem
from the right and stopped; the references' (Charis, Libertinus, Noto
Serif) cross the stem: the loop's stroke enters at the lower left, crosses
the stem and rises into the loop. Made from the ℓ as it stood (its points
checked first; run once, then make normalize; the italics take the
Regular's ℓ as it is, data_italic.SLOPED_IN_ROMAN, the Bold and Bold
Italic follow in make generate):

- the stem's foot put on its edge line (the curve from the foot serif
  arrived at 236,140 5.1 degrees off it);
- the silhouette (the outer contour filled) less the loop's bottom (the
  outer from 795,1030 round 511,560 into the stem at 463,575, closed up
  the stem's right edge line to 545,1030);
- plus the stroke: its centre line one curve turning one way, from a
  square cut about 200,635 leaving at -2 degrees (level) to the loop at
  775,1030 along the loop's tangent there. Through the stem and RUN past
  its right edge both edges follow that curve 40 apart, so the stub left
  of the stem lies where the rising stroke right of it, carried back,
  leads the eye (a stub at 25 degrees from 190,470 read too low: curving
  and thickening inside the stem, or straight through it beside the
  turning hook); from there the lower edge runs on to the loop's outer
  node 795,1030 along the outer's tangent there;
- less a new counter: the stem's right edge one straight line (387,152 ->
  463,575 carried on to 545,1030, where the counter's side above runs on at
  the same slope: the stem had bent upright at 520,776, a knee once the
  loop's bottom no longer hid it), the counter's left side and top as
  drawn (545,1030 -> 728,1460), its right side redrawn from the top
  (728,1460, horizontal, its handle above 740,1215: turning one way) down
  through 740,1215 upright (the rising stroke 72 there against the outer's
  812: it was 31, "very thin towards the top right"; 60 was the other
  weight shown) to the stroke's upper edge, and along it to the start;
- the smooth flags put back (draw_path draws every node as a corner).
"""
import copy
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ufoLib2
from derive import draw_path, path_op, rect_path, to_path
from fontTools.pens.recordingPen import RecordingPen

path = sys.argv[1]
bx, by = 740, 1215
X0, Y0, ANGLE, THICK, HIN, HOUT, RUN = 200, 635, -2, 40, 0.4, 0.35, 30
if len(sys.argv) > 4:  # a trial: the stroke's entry (its square cut's centre), angle, run
    X0, Y0, ANGLE = (float(v) for v in sys.argv[2:5])
    RUN = float(sys.argv[5]) if len(sys.argv) > 5 else RUN

font = ufoLib2.Font.open(path)
g = font["uni2113"]
outer_pts = [(p.x, p.y) for p in g.contours[0].points]
inner_pts = [(p.x, p.y) for p in g.contours[1].points]
assert outer_pts[0] == (795, 1030) and outer_pts[6] == (463, 575), "the Regular's ℓ is not as measured"
assert inner_pts[6] == (728, 1460) and inner_pts[9] == (545, 1030), "the Regular's ℓ is not as measured"

# the stem's foot: the curve from the foot serif arrived at 236,140 5.1
# degrees off the stem's edge line (236,140 -> 395,1030; quality.txt's kink,
# known from the start): its handle put on that line
foot = g.contours[0].points
k = next(i for i, q in enumerate(foot) if (q.x, q.y) == (236, 140))
assert (foot[k - 1].x, foot[k - 1].y) == (229, 60), "the Regular's ℓ is not as measured"
foot[k - 1].x = round(236 - (395 - 236) / (1030 - 140) * 80)


def unit(dx, dy):
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def path_of(draw):
    rec = RecordingPen()
    draw(rec)
    return to_path(None, rec=rec)


# the silhouette: the outer contour alone, filled
silhouette = RecordingPen()
g.contours[0].draw(silhouette)
sil = to_path(None, rec=silhouette)


def loop_bottom(pen):
    pen.moveTo((795, 1030))
    pen.curveTo((749, 770), (621, 560), (511, 560))
    pen.curveTo((494, 560), (478, 565), (463, 575))
    pen.lineTo((545, 1030))
    pen.closePath()


shape = path_op(sil, path_of(loop_bottom), "DIFFERENCE")

t_in = (math.cos(math.radians(ANGLE)), math.sin(math.radians(ANGLE)))
n_in = (-t_in[1], t_in[0])
upper0 = (X0 + n_in[0] * THICK / 2, Y0 + n_in[1] * THICK / 2)
lower0 = (X0 - n_in[0] * THICK / 2, Y0 - n_in[1] * THICK / 2)
outer_t = unit(46, 260)  # the loop's outer at 795,1030, going up


def split(c, t):
    """the cubic c (four points) cut at t: the first part"""
    lerp = lambda a, b: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)  # noqa: E731
    ab, bc, cd = lerp(c[0], c[1]), lerp(c[1], c[2]), lerp(c[2], c[3])
    abc, bcd = lerp(ab, bc), lerp(bc, cd)
    return (c[0], ab, abc, lerp(abc, bcd))


def at(c, t):
    w = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t**3)
    return (sum(a * q[0] for a, q in zip(w, c)), sum(a * q[1] for a, q in zip(w, c)))


def offset(c, h):
    """the cubic c offset by h to its left (each control point moved along its
    legs' normals, Tiller-Hanson: close for a gentle curve)"""
    legs = [(c[0], c[1]), (c[1], c[2]), (c[2], c[3])]
    lines = []
    for a, b in legs:
        d = unit(b[0] - a[0], b[1] - a[1])
        lines.append(((a[0] - d[1] * h, a[1] + d[0] * h), (b[0] - d[1] * h, b[1] + d[0] * h)))

    def meet(l1, l2):
        (x1, y1), (x2, y2) = l1
        (x3, y3), (x4, y4) = l2
        den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(den) < 1e-9:
            return x2, y2
        u = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
        return x1 + u * (x2 - x1), y1 + u * (y2 - y1)

    return (lines[0][0], meet(lines[0], lines[1]), meet(lines[1], lines[2]), lines[2][1])


# the stroke's centre line one curve, from the entry up to the loop at
# 775,1030 along the loop's tangent there, turning one way; through the stem
# and RUN past its right edge both edges follow it 40 apart, so the stub left
# of the stem lies on the curve the rising stroke shows right of it
# (2026-12-03: the designer, after a straight run read too low beside the
# turning hook, and the first draft, curving and thickening in the stem,
# came out above where the stub pointed)
centre_end = (775, 1030)
chord = math.hypot(centre_end[0] - X0, centre_end[1] - Y0)
centre = ((X0, Y0), (X0 + t_in[0] * HIN * chord, Y0 + t_in[1] * HIN * chord),
          (centre_end[0] - outer_t[0] * HIN * chord, centre_end[1] - outer_t[1] * HIN * chord), centre_end)
k_stem = (545 - 387) / (1030 - 152)
pts_c = [at(centre, j / 400) for j in range(401)]
cross = next(j for j, q in enumerate(pts_c) if q[0] > 387 + k_stem * (q[1] - 152))
walked, j1 = 0.0, cross
while walked < RUN and j1 < 400:
    walked += math.dist(pts_c[j1], pts_c[j1 + 1])
    j1 += 1
inner = split(centre, j1 / 400)
upper_in, lower_in = offset(inner, THICK / 2), offset(inner, -THICK / 2)
upper1, lower1 = upper_in[3], lower_in[3]
d1 = unit(inner[3][0] - inner[2][0], inner[3][1] - inner[2][1])


def upper_edge(pen, start_with_move=False):
    """the counter's right side below its widest point: (bx, by) down to the
    stroke's part in the stem (arriving along the centre line), then along
    it to the start's upper corner"""
    chord = math.hypot(bx - upper1[0], by - upper1[1])
    if start_with_move:
        pen.moveTo((bx, by))
    pen.curveTo((bx, by - 0.45 * chord), (upper1[0] + d1[0] * HIN * chord, upper1[1] + d1[1] * HIN * chord), upper1)
    pen.curveTo(upper_in[2], upper_in[1], upper_in[0])


def stroke(pen):
    """the stroke's band: along the centre line through the stem, the lower
    edge on to the loop's outer node, up the outer as drawn to the right
    extreme 812,1213, across to the counter's new widest point, and back down
    its upper edge"""
    chord = math.hypot(795 - lower1[0], 1030 - lower1[1])
    pen.moveTo(lower_in[0])
    pen.curveTo(*lower_in[1:])
    pen.curveTo((lower1[0] + d1[0] * HIN * chord, lower1[1] + d1[1] * HIN * chord),
                (795 - outer_t[0] * HOUT * chord, 1030 - outer_t[1] * HOUT * chord), (795, 1030))
    pen.curveTo((807, 1095), (812, 1157), (812, 1213))
    pen.lineTo((bx, by))
    upper_edge(pen)
    pen.closePath()


shape = path_op(shape, path_of(stroke), "UNION")
if os.environ.get("ELL_DUMP"):  # the stroke's curves, for a trial's drawing
    chord_l = math.hypot(795 - lower1[0], 1030 - lower1[1])
    chord_u = math.hypot(bx - upper1[0], by - upper1[1])
    Path(os.environ["ELL_DUMP"]).write_text(json.dumps({
        "centre": centre, "inner": inner, "upper_in": upper_in, "lower_in": lower_in,
        "lower_on": (lower1, (lower1[0] + d1[0] * HIN * chord_l, lower1[1] + d1[1] * HIN * chord_l),
                     (795 - outer_t[0] * HOUT * chord_l, 1030 - outer_t[1] * HOUT * chord_l), (795, 1030)),
        "upper_on": (upper1, (upper1[0] + d1[0] * HIN * chord_u, upper1[1] + d1[1] * HIN * chord_u),
                     (bx, by - 0.45 * chord_u), (bx, by))}))


def counter(pen):
    """the new counter, unclipped: left side and top as drawn, the right side
    redrawn, the stroke's upper edge back to its start, closed through the stem"""
    pen.moveTo((545, 1030))
    pen.curveTo((588, 1267), (670, 1460), (728, 1460))
    # turning one way: the top's handle straight above the widest point (at
    # 752,1460, right of the side below, the curve swung right before turning
    # left, an inflection the Bold's emboldening made a reversal at 787,1241)
    pen.curveTo((bx, 1460), (bx, by + 130), (bx, by))
    upper_edge(pen)
    pen.closePath()


def right_of_stem(pen):
    """the half-plane right of the stem's right edge line (387,152 -> 545,1030)"""
    d = unit(545 - 387, 1030 - 152)
    a = (387 - d[0] * 2000, 152 - d[1] * 2000)
    b = (387 + d[0] * 4000, 152 + d[1] * 4000)
    pen.moveTo(a)
    pen.lineTo(b)
    pen.lineTo((b[0] + 3000, b[1]))
    pen.lineTo((a[0] + 3000, a[1]))
    pen.closePath()


hole = path_op(path_of(counter), path_of(right_of_stem), "INTERSECTION")
hole = path_op(hole, rect_path(-10000, -10000, 10000, 1460), "INTERSECTION")
shape = path_op(shape, hole, "DIFFERENCE")
was_smooth = {(q.x, q.y) for c in g.contours for q in c.points if q.type and q.smooth}
src_g = copy.deepcopy(g)
g.clearContours()
draw_path(font, src_g, g, shape)
# on-curve nodes between two lines in line with them (the stem's edge kept
# its 463,575 from the old join)
for c in g.contours:
    pts = c.points
    for i in range(len(pts) - 1, -1, -1):
        a, p, b = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
        if p.type == "line" and a.type and (p.x, p.y) == (a.x, a.y):
            del pts[i]  # a line of no length
            continue
        if p.type == "line" and a.type and b.type == "line":
            turn = math.degrees(math.atan2(b.y - p.y, b.x - p.x) - math.atan2(p.y - a.y, p.x - a.x))
            if abs((turn + 180) % 360 - 180) < 1.5:
                del pts[i]
# smooth where the ℓ was smooth (draw_path draws the merge's nodes as
# corners) and at the new joins, whose handles are in line by construction
for c in g.contours:
    pts = c.points
    for i, q in enumerate(pts):
        if not q.type:
            continue
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        if (q.x, q.y) in was_smooth:
            q.smooth = True
        elif q.type == "curve" or (b.type is None):
            if (a.x, a.y) == (q.x, q.y) or (b.x, b.y) == (q.x, q.y):
                continue
            turn = math.degrees(math.atan2(b.y - q.y, b.x - q.x) - math.atan2(q.y - a.y, q.x - a.x))
            q.smooth = abs((turn + 180) % 360 - 180) < 1.0
font.save()
print(path, "uni2113:", len(g.contours), "contours", sum(1 for c in g.contours for p in c.points if p.type), "nodes")
