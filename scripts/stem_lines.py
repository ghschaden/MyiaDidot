"""A straight stem into its joins: three faults stem_joins.retreats does not see.

Asked by the designer 2026-12-03, on the Bold Italic's p and w.sc (mended
by hand that day: proofs/2026-12/bi-p-wsc-hand-2026-12-03.pdf). retreats
reads only curves between a stem's edge and its serif's flat, and only steps
into the ink; the kink check wants both arms 20 or longer and 1-8 degrees.

    knees(glyph)     a corner at a stem's end: between the edge and its
                     serif's flat (a short line under KNEE_LINE counted with
                     the bracket), a node where the outline turns by more
                     than KNEE degrees (w.sc's left and middle strokes'
                     right edges, 526,904 and 530,915; 1032,918)
    offsets(glyph)   a stem's edge out of line across a crotch: two near-
                     parallel steep lines on one side of a stroke, the same
                     way, whose extensions pass within OFF_MAX of each other
                     but more than OFF_MIN apart (w.sc's middle left edge, 8
                     units off above the crotch at 738,646)
    bends(glyph)     a stem bending before its join: a long line run on by
                     curves within BEND_ANGLE of it for over BEND_RUN units,
                     drifting off its line by more than BEND_DRIFT (p's left
                     edge from 620 to 790, 14 off): candidates for the eye

Each returns [(x, y, measure)], x,y a node of the place. A generated style
is read against its source (`offsets(glyph, source)`): an offset is a fault only where the
source's two lines are more nearly in line. scripts/quality/stem_lines.py lists them;
tests/test_stem_lines.py holds the four styles to their lists.
"""

import math

from stem_joins import RUN, SPAN, STEM, _area, _bezier, _segments

KNEE = 2.0        # degrees: a turn at a stem's end more than this is a knee
KNEE_MAX = 45.0   # degrees: a sharper turn is a corner drawn as one (ȿ ₡ ₿)
KNEE_LINE = 16    # units: a line this short between edge and flat is the bracket's
EDGE = 60         # units: the shorter of two lines in an offset at least this long
OFF_MIN = 1.5     # units apart: two lines further apart than this are out of line
OFF_MAX = 12      # units apart: ... and nearer than this were meant as one
OFF_ANGLE = 4.0   # degrees: near-parallel
OFF_GAP = 300     # units along the line between the two
SOURCE_SLACK = 20 # units: a source pair's gap this near the style's is the same place
BEND_ANGLE = 12.0 # degrees from the line: a curve this near still runs on it (p: 10.8)
BEND_TOTAL = 6.0  # degrees: the run's end seen from the line's end no further off
                  # (p 3.2; an arch leaving its stem, h n m u, 9-12)
BEND_RUN = 60     # units of such curves
BEND_DRIFT = 4.0  # units off the line at the most


def _steep(pts):
    (ax, ay), (bx, by) = pts
    return pts[0] != pts[1] and abs(by - ay) >= 2 * abs(bx - ax)


def _dir(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _turn(a, b):
    """degrees between two directions, 0-180"""
    d = abs(a - b) % 360
    return min(d, 360 - d)


def _out_dir(seg):
    """the direction a segment leaves its start (its first handle that is
    not on the start)"""
    p0 = seg[1][0]
    for q in seg[1][1:]:
        if q != p0:
            return _dir(p0, q)
    return None


def _in_dir(seg):
    """the direction a segment arrives at its end"""
    p1 = seg[1][-1]
    for q in reversed(seg[1][:-1]):
        if q != p1:
            return _dir(q, p1)
    return None


def _contours(glyph):
    return [s for s in (_segments(c) for c in glyph.contours) if s]


def _stem_edges(segs):
    """indices of the stem edges of a contour: steep lines STEM long"""
    return [i for i, (kind, pts) in enumerate(segs)
            if kind == "line" and _steep(pts) and math.dist(*pts) >= STEM]


def knees(glyph):
    """[(x, y, degrees)]: corners between a stem's edge and its serif's flat"""
    out = []
    for segs in _contours(glyph):
        n = len(segs)
        for i in _stem_edges(segs):
            for step in (1, -1):
                # the pieces after (before) the edge up to a level line: curves,
                # and lines shorter than KNEE_LINE
                run, k = [], i + step
                while len(run) <= RUN + 1:
                    kind, pts = segs[k % n]
                    if kind == "curve" or (kind == "line" and math.dist(*pts) < KNEE_LINE
                                           and abs(pts[1][1] - pts[0][1]) > 1):
                        run.append(segs[k % n])
                        k += step
                    else:
                        break
                flat = segs[k % n]
                if (not run or len(run) > RUN + 1 or flat[0] != "line"
                        or abs(flat[1][0][1] - flat[1][1][1]) > 1):
                    continue
                if not any(kind == "curve" for kind, _ in run):
                    continue
                edge_end = segs[i][1][-1] if step == 1 else segs[i][1][0]
                far = run[-1][1][-1] if step == 1 else run[-1][1][0]
                if math.dist(edge_end, far) > SPAN:
                    continue
                # in contour order: edge, run..., the nodes between them
                chain = [segs[i]] + run if step == 1 else list(reversed(run)) + [segs[i]]
                for a, b in zip(chain, chain[1:]):
                    da, db = _in_dir(a), _out_dir(b)
                    if da is None or db is None:
                        continue
                    t = _turn(da, db)
                    if KNEE < t <= KNEE_MAX:
                        x, y = a[1][-1]
                        out.append((round(x), round(y), round(t, 1)))
    return sorted(set(out))


def _lines(glyph):
    """[(start, end, ink side)] of every steep line EDGE long or more,
    the ink side +1 left of its direction, -1 right"""
    contours = _contours(glyph)
    if not contours:
        return []
    outer = max(contours, key=lambda s: abs(_area([seg[1][0] for seg in s])))
    sign = 1 if _area([seg[1][0] for seg in outer]) > 0 else -1
    return [(pts[0], pts[1], sign) for segs in contours for kind, pts in segs
            if kind == "line" and _steep(pts) and math.dist(*pts) >= EDGE]


def _line_dist(p, a, b):
    """signed distance of p from the line through a, b (positive left)"""
    lx, ly = b[0] - a[0], b[1] - a[1]
    length = math.hypot(lx, ly)
    return (lx * (p[1] - a[1]) - ly * (p[0] - a[0])) / length


def pairs(glyph, lo=0.0, hi=OFF_MAX):
    """[(a, b, units)]: two steep lines of the glyph, near-parallel, the same
    way, one run on from the other within OFF_GAP, their extensions lo to hi
    apart (the larger of each near end's distance from the other's line);
    a the lower one"""
    lines = _lines(glyph)
    out = []
    for i, (a0, a1, _) in enumerate(lines):
        for b0, b1, _ in lines[i + 1:]:
            if _turn(_dir(a0, a1), _dir(b0, b1)) > OFF_ANGLE:
                continue
            # one beyond the other along the direction: order by height
            (p0, p1), (q0, q1) = sorted(((a0, a1), (b0, b1)), key=lambda l: min(l[0][1], l[1][1]))
            top_p, bot_q = max(p0[1], p1[1]), min(q0[1], q1[1])
            gap = bot_q - top_p
            if gap < 0 or gap > OFF_GAP:
                continue
            near_p = p0 if p0[1] > p1[1] else p1
            near_q = q0 if q0[1] < q1[1] else q1
            units = max(abs(_line_dist(near_q, p0, p1)), abs(_line_dist(near_p, q0, q1)))
            if lo < units <= hi:
                out.append(((p0, p1), (q0, q1), units))
    return out


def _gap(pair):
    """the heights between the two lines of a pair"""
    (p0, p1), (q0, q1), _ = pair
    return max(p0[1], p1[1]), min(q0[1], q1[1])


def offsets(glyph, source=None):
    """[(x, y, units)]: two lines of one edge out of line; x,y the lower
    line's upper end. With source (the glyph the style is made from: the
    Regular's for the Bold and Italic, the Italic's for the Bold Italic)
    only where the source has two such lines across the same heights
    (within SOURCE_SLACK) more nearly in line, by OFF_MIN or more: the
    generated style put it out of line (the Italic's w.sc 1.8 off, the
    Bold Italic's 8.9). Where the source has no such lines the offset is
    the design's; where it is as far off, the source's own, listed there"""
    found = pairs(glyph, OFF_MIN, OFF_MAX)
    if source is not None:
        theirs = [(_gap(q), q[2]) for q in pairs(source, -1.0, OFF_MAX)]
        found = [f for f in found
                 if any(lo <= _gap(f)[1] + SOURCE_SLACK and hi >= _gap(f)[0] - SOURCE_SLACK
                        and units <= f[2] - OFF_MIN for (lo, hi), units in theirs)]
    out = []
    for (p0, p1), _, units in found:
        x, y = p0 if p0[1] > p1[1] else p1
        out.append((round(x), round(y), round(units, 1)))
    return sorted(set(out))


def bends(glyph):
    """[(x, y, units)]: a stem's edge run on by curves near its direction
    that drift off its line; x,y the line's end, units the drift"""
    out = []
    for segs in _contours(glyph):
        n = len(segs)
        for i in _stem_edges(segs):
            a, b = segs[i][1]
            for step, end in ((1, b), (-1, a)):
                ang = _dir(a, b) if step == 1 else _dir(b, a)
                run, k = [], i + step
                while len(run) < 8:
                    kind, pts = segs[k % n]
                    if kind != "curve":
                        break
                    s, e = (pts[0], pts[-1]) if step == 1 else (pts[-1], pts[0])
                    if s == e or _turn(_dir(s, e), ang) > BEND_ANGLE:
                        break
                    run.append(pts)
                    k += step
                # cut from the far end until the run's end lies within
                # BEND_TOTAL of the line run on
                while run and _turn(_dir(end, run[-1][-1] if step == 1 else run[-1][0]), ang) > BEND_TOTAL:
                    run.pop()
                length = sum(math.dist(c[0], c[-1]) for c in run)
                if length <= BEND_RUN:
                    continue
                drift = max(abs(_line_dist(q, a, b))
                            for c in run for q in (_bezier(*c, t / 8) for t in range(9)))
                if drift > BEND_DRIFT:
                    out.append((round(end[0]), round(end[1]), round(drift, 1)))
    return sorted(set(out))
