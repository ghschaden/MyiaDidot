"""Accepted italic ligatures, built from the final same-style letters."""

import math
from collections import namedtuple
from contextlib import contextmanager
from copy import deepcopy

from derive import BIG, draw_path, path_op, rect_path, stems_at, to_path
from draft_ligatures import QU_TAIL_LOOP, ellipse, qu_ligature, t_t_ligature, th_ligature
from draft_symbols import KAPPA
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.pointPen import PointToSegmentPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from italic_geometry import SLANT, XH, shear, upright
from ufoLib2.objects import Glyph
from upright_aleph import add_extrema, fair_joins


def shift(path, dx):
    rec = RecordingPen()
    path.draw(TransformPen(rec, (1, 0, 0, 1, dx, 0)))
    return to_path(None, rec=rec)


def signed_area(contour):
    pen = AreaPen()
    contour.drawPoints(PointToSegmentPen(pen))
    return pen.value


F_LIGATURES = tuple(f"{prefix}_{letter}" for prefix in ("f", "f_f") for letter in ("b", "h", "k", "t"))
LONGS = (
    ("longs_b", "f_b"),
    ("longs_h", "f_h"),
    ("longs_k", "f_k"),
    ("longs_t", "f_t"),
    ("longs_i", "fi"),
    ("longs_l", "fl"),
    ("longs_longs", "ff"),
    ("longs_longs_i", "ffi"),
    ("longs_longs_l", "ffl"),
    ("longs_longs_b", "f_f_b"),
    ("longs_longs_h", "f_f_h"),
    ("longs_longs_k", "f_f_k"),
    ("longs_longs_t", "f_f_t"),
    ("longs_j", "f_j"),
    ("longs_longs_j", "f_f_j"),
)
NAMES = (*F_LIGATURES, *(name for name, _ in LONGS), "c_t", "s_t", "s_p", "Q_u", "T_h", "t_h", "t_t")


ITALIC_TH_CLOSER = 70  # th: the h this much nearer than after t (100 chosen 2026-11-08 from 140 100 60; "a bit tight", 70 chosen 2026-11-09 from 70 40)
ITALIC_TT_CLOSER = 100  # tt: the second t as near as th's h was, kept so 2026-11-09
HOOK_MARGIN = 40  # ſ ligatures: the f's hook below is cleared this much further left of the stem than it reaches
HOOK_TOP = -120  # and under this height (the hook leaves the stem's edge by more than the crossbar's 220 below -180)
J_BELOW = 1100  # fj ffj: a contour ending under this is the j's (x-height 884, the f's top 1451)
TH_INTO = 0  # Th: the bracket's inner foot at the h's stem's edge, not 8 units in (the curve crossed the edge at 15 degrees, 2026-12-03)
TH_PEAK = 1600  # th: the arch's top, above the ascender (1434) and below the accents


def arch(left, right, base, peak, t_left, t_right, t_top, clip):
    """The italics' arch (ct st sp th): the upper half of an elliptical ring
    from x=left to x=right (outer), springing at y=base and reaching peak,
    cut off below clip. Its inside keeps the left side concentric with the
    outer ellipse (t_left in, t_top under the top: an even hairline, no dip
    as draft_ligatures.arch's shifted ellipse left in the wide italic arches,
    2026-12-01). When the thick right stem leaves ra much narrower than la
    (la > 1.5 * ra: t_h's (la/ra)^2 was 33x in the Bold Italic and 4.6x in
    the Italic), the concentric left quarter-ellipse stops slightly left of
    the top and meets one G2-continuous cubic down to (cx + ra, base),
    keeping the full t_top hairline while removing the curvature jump at the
    arch peak (2026-12-04)."""
    cx, rx, ry = (left + right) / 2, (right - left) / 2, peak - base
    iy = ry - t_top
    ra, la = rx - t_right, rx - t_left
    inner = RecordingPen()
    inner.moveTo((cx + ra, base))
    if la <= 1.5 * ra:
        inner.curveTo((cx + ra, base + KAPPA * iy), (cx + KAPPA * ra, base + iy), (cx, base + iy))
        inner.curveTo((cx - KAPPA * la, base + iy), (cx - la, base + KAPPA * iy), (cx - la, base))
    else:
        def lerp(a, b, t):
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

        u = min(0.30, 0.12 + 0.14 * (1.0 - ra / la))
        q0, q1, q2, q3 = (0.0, iy), (-KAPPA * la, iy), (-la, KAPPA * iy), (-la, 0.0)
        a, b, c = lerp(q0, q1, u), lerp(q1, q2, u), lerp(q2, q3, u)
        d, e = lerp(a, b, u), lerp(b, c, u)
        p0 = lerp(d, e, u)  # split point on concentric left quarter-ellipse
        # left segment from p0 to q3: [p0, e, c, q3]; tangent into right segment is -(e - p0)
        d1 = (e[0] - p0[0], e[1] - p0[1])
        d2 = (c[0] - e[0], c[1] - e[1])
        n1 = math.hypot(*d1)
        t0 = (-d1[0] / n1, -d1[1] / n1)
        k_left = -2 / 3 * (d1[0] * d2[1] - d1[1] * d2[0]) / n1 ** 3
        p2 = (ra, 0.60 * p0[1])
        num = 2 / 3 * (t0[0] * (p2[1] - p0[1]) - t0[1] * (p2[0] - p0[0]))
        h0 = math.sqrt(num / k_left)
        p1 = (p0[0] + h0 * t0[0], p0[1] + h0 * t0[1])
        inner.curveTo((cx + p2[0], base + p2[1]), (cx + p1[0], base + p1[1]), (cx + p0[0], base + p0[1]))
        inner.curveTo((cx + e[0], base + e[1]), (cx + c[0], base + c[1]), (cx + q3[0], base + q3[1]))
    # on down through the outer's lower half (th clips a unit under its base:
    # a bar across the foot otherwise)
    inner.lineTo((cx - la, base - ry))
    inner.lineTo((cx + ra, base - ry))
    inner.closePath()
    ring = path_op(ellipse(cx, base, rx, ry), to_path(None, rec=inner), "DIFFERENCE")
    return path_op(ring, rect_path(-BIG, clip, BIG, BIG), "INTERSECTION")


def italic_th(up, closer=ITALIC_TH_CLOSER, peak=TH_PEAK):
    """The italics' th in the upright frame: (path, width)."""
    bar = sorted({p.y for c in up["t"].contours for p in c.points if p.type == "line" and 780 < p.y < 900})
    hair = (bar[-1] - bar[0]) * 0.7
    top = max(p.y for c in up["t"].contours for p in c.points)
    dx = up["t"].width - closer
    ta, tb = stems_at(up, "t", 1000)[0]
    xe = tb - hair  # the hairline's left edge, on the t's top
    y_l = top - 0.6 * (tb - ta)
    scoop = RecordingPen()
    scoop.moveTo((ta - 40, y_l))
    scoop.lineTo((ta, y_l))
    scoop.curveTo((ta + 0.55 * (xe - ta), y_l), (xe, top - 0.55 * (top - y_l)), (xe, top))
    scoop.lineTo((xe, top + 40))
    scoop.lineTo((ta - 40, top + 40))
    scoop.closePath()
    tee = path_op(to_path(up, up["t"]), to_path(None, rec=scoop), "DIFFERENCE")
    # the h below its serif; the arch's leg on its stem as measured there
    h = path_op(to_path(up, up["h"]), rect_path(-BIG, top - 80, BIG, BIG), "DIFFERENCE")
    ja, jb = stems_at(up, "h", top - 60)[0]
    bow = arch(xe, dx + jb, top - 81, peak, hair, jb - ja, hair, top - 82)
    out = path_op(path_op(tee, shift(h, dx), "UNION"), bow, "UNION")
    return out, dx + up["h"].width


KEEP_NEAR = 3  # units: a ligature's node this close to its base's is the base's
_XY = namedtuple("_XY", "x y")


def _sample(start, segment, n=48):
    """Points along a segment (start, then its off-curves and end)."""
    pts = [(start.x, start.y)] + [(p.x, p.y) for p in segment]
    if len(pts) == 2:
        (x0, y0), (x1, y1) = pts
        return [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    out = []
    for k in range(n + 1):
        t = k / n
        m = 1 - t
        out.append((m**3 * x0 + 3 * m * m * t * x1 + 3 * m * t * t * x2 + t**3 * x3,
                    m**3 * y0 + 3 * m * m * t * y1 + 3 * m * t * t * y2 + t**3 * y3))
    return out


def _segments(points):
    """(start index, [points after it up to and with the next on-curve])
    for each segment of a closed contour."""
    ons = [i for i, p in enumerate(points) if p.type]
    out = []
    for k, i in enumerate(ons):
        j = ons[(k + 1) % len(ons)]
        span = [points[(i + d) % len(points)] for d in range(1, (j - i) % len(points) + 1)]
        out.append((i, span))
    return out


def keep_base(glyph, base, dx=0):
    """Put the base's own nodes back where the ligature is the base.

    The ligature is made in the upright frame, by boolean operations, and
    slanted back: the base's outline returns a unit or two off and split at
    the upright frame's extremes (the Bold Italic's T_h: T's bracket 2 units
    off, the beak cut in two at 301,899, a 4.2x curvature jump at 363,1041
    where T has 2.1x; 2026-12-02). Where two consecutive on-curve nodes of
    the base stand in the ligature within KEEP_NEAR, in the same order, and
    the ligature's outline between them keeps within KEEP_NEAR of the
    base's segment, that stretch becomes the base's segment, exactly.
    Elsewhere (the joins with the other letter) nothing moves. Returns the
    number of stretches replaced."""
    def near(p, x, y):
        return math.hypot(p.x - x, p.y - y) <= KEEP_NEAR

    replaced = 0
    for bc in base.contours:
        for bi, bspan in _segments(bc.points):
            ax, ay = bc.points[bi].x + dx, bc.points[bi].y
            ex, ey = bspan[-1].x + dx, bspan[-1].y
            seg = [(p.x + dx, p.y, p.type, p.smooth) for p in bspan]
            # at least one sample every ~2 units so a long cubic (e.g. redrawn
            # T's 680-unit beak bracket) never misses KEEP_NEAR between samples
            n_dense = max(96, int(math.hypot(ex - ax, ey - ay)))
            dense = _sample(_XY(ax, ay), [_XY(x, y) for x, y, _, _ in seg], n_dense)
            for contour in glyph.contours:
                pts = contour.points
                n = len(pts)
                starts = [i for i, p in enumerate(pts) if p.type and near(p, ax, ay)]
                for i in starts:
                    # walk on-curve by on-curve to a node near the base's end
                    j, ok, walked = i, True, 0
                    while True:
                        j2 = (j + 1) % n
                        while pts[j2].type is None:
                            j2 = (j2 + 1) % n
                        span = [pts[(j + d) % n] for d in range(1, (j2 - j) % n + 1)]
                        for x, y in _sample(pts[j], span, 24):
                            if min(math.hypot(x - u, y - v) for u, v in dense) > KEEP_NEAR:
                                ok = False
                                break
                        walked += 1
                        j = j2
                        if not ok or near(pts[j], ex, ey) or walked > 4:
                            break
                    if not ok or not near(pts[j], ex, ey):
                        continue
                    old = [(pts[(i + d) % n].x, pts[(i + d) % n].y, pts[(i + d) % n].type)
                           for d in range((j - i) % n + 1)]
                    new = [(ax, ay, pts[i].type)] + [(x, y, t) for x, y, t, _ in seg]
                    if old == new:
                        continue
                    pts[i].x, pts[i].y = ax, ay
                    kept = [pts[(i + d) % n] for d in range(1, (j - i) % n + 1)]
                    proto = kept[-1]
                    fresh = []
                    for x, y, t, smooth in seg:
                        q = deepcopy(proto)
                        q.x, q.y, q.type, q.smooth = x, y, t, smooth
                        fresh.append(q)
                    # rebuild the contour: i, then fresh, then the rest after
                    # j; turned back to start where it started (when that
                    # point is not one of those replaced)
                    order = [pts[(i + d) % n] for d in range(n)]
                    rest = order[(j - i) % n + 1:]
                    out = [order[0], *fresh, *rest]
                    first = pts[0]
                    if any(q is first for q in out):
                        at = next(k for k, q in enumerate(out) if q is first)
                        out = out[at:] + out[:at]
                    contour.points[:] = out
                    replaced += 1
                    break
    return replaced


@contextmanager
def held():
    """A block that reads a glyph the run does not hold is left out under
    --only (finalization.SKIPPED is a list there): the ligatures of the
    glyphs it has are made, the rest stay as they were. In a whole run a
    missing glyph is an error."""
    try:
        yield
    except (KeyError, NameError):  # (NameError: a value an earlier block of a glyph not held would have set)
        import finalization

        if finalization.SKIPPED is None:
            raise


def make(font):
    """Rebuild new ligatures from final bases at this italic weight."""
    if not font.info.italicAngle:
        return []
    up = upright(font)
    made = []

    def put(name, path, width, carets=(), keep=()):
        # what the glyph made before carries over: its code points (ſt st:
        # U+FB05 U+FB06) and its acceptance (accepted.py compares outlines)
        before = font[name] if name in font else None
        g = Glyph(name=name)
        g.width = round(width)
        draw_path(up, up["f"], g, path)
        add_extrema(g)
        fair_joins(g)
        up.layers.defaultLayer.insertGlyph(g, name, overwrite=True)
        shear(g, SLANT, XH / 2)
        final = deepcopy(g)
        cleaned = Glyph(name=name)
        draw_path(None, final, cleaned, to_path(None, final))
        final = cleaned
        add_extrema(final)
        fair_joins(final)
        cleaned = Glyph(name=name)
        draw_path(None, final, cleaned, to_path(None, final))
        final = cleaned
        fair_joins(final)
        # Remove the artificial splice node on an otherwise straight stem.
        for contour in final.contours:
            points = contour.points
            for i in range(len(points) - 1, -1, -1):
                a, p, b = points[i - 1], points[i], points[(i + 1) % len(points)]
                if p.type and a.type and b.type:
                    turn = abs(
                        (math.degrees(math.atan2(p.y - a.y, p.x - a.x) - math.atan2(b.y - p.y, b.x - p.x)) + 180) % 360
                        - 180
                    )
                    if turn < 8:
                        del points[i]
        fair_joins(final)
        # the base's own nodes where the ligature is the base (keep_base)
        for base in keep:
            keep_base(final, font[base])
        final.width = round(width)
        final.lib["org.myiadidot.italicSource"] = "ligature"
        if before is not None:
            final.unicodes = list(before.unicodes)
            if "org.myiadidot.accepted" in before.lib:
                final.lib["org.myiadidot.accepted"] = before.lib["org.myiadidot.accepted"]
        for i, x in enumerate(carets, 1):
            final.appendAnchor({"name": f"caret_{i}", "x": round(x), "y": 0})
        font.layers.defaultLayer.insertGlyph(final, name, overwrite=True)
        font.lib.setdefault("public.openTypeCategories", {})[name] = "ligature"
        if name not in font.glyphOrder:
            font.glyphOrder = [*font.glyphOrder, name]
        ending = name.split("_")[-1]
        group = {"b": "public.kern1.b", "k": "public.kern1.k"}.get(ending)
        if group and name not in font.groups.get(group, []):
            font.groups[group] = [*font.groups.get(group, []), name]
        # restore the upright glyph for dependent ligatures
        shear(g, -SLANT, XH / 2)
        made.append(name)

    for prefix, base in (("f", "fl"), ("f_f", "ffl")):
        with held():
            lx = stems_at(up, base, 1000)[-1][0]
            for letter in ("b", "h", "k", "t"):
                with held():
                    cut = 1200
                    dx = lx - stems_at(up, letter, 1000)[0][0]
                    keep = path_op(to_path(up, up[base]), rect_path(lx - 100, -BIG, BIG, cut), "DIFFERENCE")
                    part = path_op(to_path(up, up[letter]), rect_path(-BIG, cut, BIG, BIG), "DIFFERENCE")
                    out = path_op(keep, shift(part, dx), "UNION")
                    if letter == "t":
                        fx = stems_at(up, base, 700)[-2][0]
                        ys = sorted({p.y for c in up["t"].contours for p in c.points if p.type == "line" and 780 < p.y < 900})
                        out = path_op(out, rect_path(fx, ys[0], dx + stems_at(up, "t", 700)[0][1], ys[-1]), "UNION")
                    put(
                        f"{prefix}_{letter}",
                        out,
                        dx + up[letter].width,
                        [a.x for a in font[base].anchors if a.name.startswith("caret_")],
                    )
    # Replace the crossbar region with the same-style long s; keep joined heads.
    # how far left of its stem the f's hook reaches in this style (upright)
    reach = HOOK_MARGIN + stems_at(up, "f", 700)[0][0] - min(
        p.x for c in up["f"].contours for p in c.points if p.y < HOOK_TOP)
    for name, base in LONGS:
        with held():
            path = to_path(up, up[base])
            count = 2 if "longs_longs" in name else 1
            stem_pairs = stems_at(up, base, 700)[:count]
            stems = []
            for i, (a, b) in enumerate(stem_pairs):
                # cut in the straight stem band above the crossbar (861) and
                # below longs's left shoulder bend (942 in Bold Italic, 946 in
                # Italic): cutting at 1000 spliced longs's shoulder onto fl's
                # arch (10-degree corner in Bold Italic, 5-unit stubs at y=1000
                # in Italic once f's upper stem was aligned, 2026-12-11)
                cut = 920
                ca, cb = stems_at(up, base, cut)[i]
                la, lb = stems_at(up, "longs", cut)[0]
                dx = (ca + cb - la - lb) / 2
                right = b + 230
                if name in ("longs_t", "longs_longs_t"):
                    # not into t's own crossbar arm (where f_t set t: lx - t's
                    # stem): the Bold Italic's wider f stem cut it to a stub
                    fl = "fl" if name == "longs_t" else "ffl"
                    t_dx = stems_at(up, fl, 1000)[-1][0] - stems_at(up, "t", 1000)[0][0]
                    arm = min(p.x for c in up["t"].contours for p in c.points if p.type == "line" and 780 < p.y < 900)
                    right = min(right, t_dx + arm)
                region = rect_path(a - 220, -BIG, right, cut)
                path = path_op(path, region, "DIFFERENCE")
                # the f's hook below (2026-11-11) reaches further left than its
                # crossbar: cleared too, the ſ keeps its flat foot
                path = path_op(path, rect_path(a - reach, -BIG, right, HOOK_TOP), "DIFFERENCE")
                stem = path_op(to_path(up, up["longs"]), rect_path(-BIG, cut, BIG, BIG), "DIFFERENCE")
                stems.append(shift(stem, dx))
            # the stems after every clearing: the second f's hook lies under the
            # first, and clearing it would cut the first ſ's foot
            for stem in stems:
                path = path_op(path, stem, "UNION")
            if name.endswith("_j"):
                # the j's ball curls back under the f's stem, its dot near the
                # f's hook: both fell in the region cleared for the ſ (cut off in
                # the Bold Italic, 2026-11-08); the j's part of fj ffj put back:
                # the contours that end at the x-height (the f's rise above it)
                # (ink only: where the Bold Italic's second hook closes on the
                # first f's tail, the white between the stems is a contour too)
                j_part = Glyph(name="j_part")
                turn = {id(c): signed_area(c) for c in up[base].contours}
                ink = max(turn.values(), key=abs) > 0
                for contour in up[base].contours:
                    if max(p.y for p in contour.points) < J_BELOW and (turn[id(contour)] > 0) == ink:
                        j_part.appendContour(deepcopy(contour))
                if not j_part.contours:
                    raise ValueError(f"{base}: no contour of its own for the j")
                path = path_op(path, to_path(None, j_part), "UNION")
            put(name, path, up[base].width, [a.x for a in font[base].anchors if a.name.startswith("caret_")])
    for first in ("c", "s"):
        with held():
            dx = up[first].width - 70
            tx0, tx1 = stems_at(up, "t", 700)[0]
            part = path_op(to_path(up, up["t"]), rect_path(-BIG, 884, BIG, BIG), "DIFFERENCE")
            a = to_path(up, up[first])
            bar_heights = sorted({p.y for c in up["t"].contours for p in c.points if p.type == "line" and 780 < p.y < 900})
            hair = (bar_heights[-1] - bar_heights[0]) * 0.7
            bow = arch(300, dx + tx1, 790, 1434, hair, tx1 - tx0, hair, 810)
            out = path_op(path_op(a, shift(part, dx), "UNION"), bow, "UNION")
            put(f"{first}_t", out, dx + up["t"].width, [dx])
    # sp: st's arch landing on the p's stem, its stem where st's t stem
    # stands; the p's entry hook (all left of the stem) cut away and the
    # stem's top above the bowl's crotch (above it the stem narrows into the
    # hook, both edges leaning), the stem carried on upright from there, its
    # left edge where it is clean (400), its right where the bowl leaves it,
    # into the arch's right leg
    with held():
        ta = stems_at(up, "t", 700)[0][0]
        pa, pb0 = stems_at(up, "p", 400)[0]
        dx = up["s"].width - 70 - (pa - ta)
        mid = (pa + pb0) / 2

        def split(y):  # the bowl's inside opens beside the stem
            runs = stems_at(up, "p", y)
            stem = next(r for r in runs if r[0] <= mid <= r[1])
            return any(0 <= a - stem[1] < 25 for a, _ in runs)

        crotch = next(y for y in range(550, 800, 2) if split(y))
        pb = next(b for a, b in stems_at(up, "p", crotch) if a <= mid <= b)
        part = path_op(to_path(up, up["p"]), rect_path(-BIG, 400, pa, BIG), "DIFFERENCE")
        part = path_op(part, rect_path(-BIG, crotch, pb, BIG), "DIFFERENCE")
        part = path_op(part, rect_path(pa, 400, pb, 815), "UNION")
        bow = arch(300, dx + pb, 790, 1434, hair, pb - pa, hair, 810)
        out = path_op(path_op(to_path(up, up["s"]), shift(part, dx), "UNION"), bow, "UNION")
        put("s_p", out, dx + up["p"].width, [dx])
    # Th as the Regular's (draft_ligatures.th_ligature), on this style's T and h
    # the italic T's arm is short: the h 0.8 of a T stem further out
    # (chosen 2026-11-08 from 0, 0.5, 1)
    with held():
        ta, tb = stems_at(up, "T", 700)[0]
        out, width = th_ligature(up, reach=0.8 * (tb - ta), into=TH_INTO)
        put("T_h", out, width, [width - up["h"].width + stems_at(up, "h", 700)[0][0]], keep=("T",))
    # th (accepted 2026-11-08): an arch from the t's top to the h's, as the
    # ct st arches: a hairline rising from the t's top, its stem's top a
    # concave scoop as the Regular t's (leaving the stem's left edge level,
    # arriving upright at the hairline), over the top as a hairline and down
    # into the h's stem at its full width; the h's sloped top serif cut
    # away, the h ITALIC_TH_CLOSER nearer than set after t
    with held():
        put("t_h", *italic_th(up), [up["t"].width - ITALIC_TH_CLOSER])
    # Qu: the tail with the 2's head looping in the O (the upright styles
    # hang only its lower part from the O), on this style's O and u (mapped
    # onto the O, at this style's stem and hairline), upright then slanted
    with held():
        put("Q_u", *qu_ligature(up, QU_TAIL_LOOP), [up["O"].width])
    # tt: two t's on one crossbar, the second as near as th's h
    with held():
        put("t_t", *t_t_ligature(up, ITALIC_TT_CLOSER), [up["t"].width - ITALIC_TT_CLOSER])
    return made
