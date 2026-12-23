"""The Bold Italic's joins smoothed where the Italic's are smooth, named one
by one (finalization, last).

Emboldened by its strokes, the Bold Italic keeps some joins the Italic has
smooth as slight corners, 11-33 degrees (scripts/quality/corners.py; the
designer's list from build/corners/bolditalic-letters.pdf, 2026-11-09):

- a straight edge running into a curve whose first handle stands off the
  line's direction (m's middle stem into its second arch), or two curves
  whose handles do not line up: JOINS. Crumbs at the node (segments under
  CRUMB units: ƴ had a zero-length curve and line stacked there) are dropped,
  the next segment starting from the node before; then the curve's handle
  takes the line's direction (between two curves, both the mean of theirs),
  at least a third of its curve's chord long (1-2 unit handles rounded back
  where they were).
- a gap closed to a slit (ʊ's between its flags: Ʊ made small and brought
  to the lowercase's weight, 2026-11-09): GAPS, cut open again to a width,
  a channel upright in the unslanted letter.
- a serif's bracket collapsed into a short curve or two bending back (ψ.sc's
  feet and top, я.sc's top): FILLETS, redrawn as one curve tangent to the
  serif's flat and the stroke (sc_feet.fillets, as the Bold Italic's x.sc),
  reaching at least as far as the Italic's brackets there.

Each entry names a node by its position in the finished glyph; an entry
that finds none fails (the generator moved it: look again). Glyphs kept as
drawn (drawn.py) are put back after finishing and are fixed in place
instead; ℵ's join was put in line by aleph.py (retired 2026-12-13: the Bold ℵ is drawn).
The Italic has a few of its own (ITALIC_JOINS), put in line the same way;
the Bold Italic made from it takes them with its letters.
"""

import math

import sc_feet
from derive import path_op, rect_path, to_path
from finalization import absent
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from italic_geometry import SLANT, XH

CRUMB = 12

# glyph: nodes (x, y) whose handles are put in line
JOINS = {
    # ʋ: the ball's join with the ring (was 697,889; 747,889 since the stem
    # tapers into a ring of 175, 2026-12-02: 17 degrees there, crumbs of 9
    # units before it); its one-way foot (919,168) gone with u redrawn onto
    # clean nodes (2026-12-10: one curve there, no node to align)
    "uni028B": [(778, 889)],
    # m kept drawn at adv 1745 (2026-12-04), inner arch 1 already smooth at 808,598;
    # т (uni0442) redrawn onto clean nodes (2026-12-11), smooth there too
    # Ƙ / ƙ.sc / ƴ.sc: Ƙ's curl dir matched to K's arm (43.0 deg, 2026-12-11)
    # and its two arm-to-curl line/curve join nodes aligned smoothly
    "uni0198": [(1162, 1145), (1274, 1104)],
    "uni0199.sc": [(837, 829), (964, 791)],
    "uni01B4.sc": [(640, 906)],  # was 661,906: thick strokes 21 lighter (ITALIC_BOLD_SC_GAIN, 2026-12-14)
    # ω.sc: the right foot's bracket handle fell onto its node (a 33 degree
    # corner); ђ.sc ћ.sc: a 9-unit back-step where the stem meets the bar's
    # underside (crumb), both with the small caps' gain 0.8 (2026-12-14)
    "omega.sc": [(726, 171)],
    "uni0452.sc": [(509, 970)],
    "uni045B.sc": [(510, 970)],
    # ɯ (turned m): shifted +37 / +72 with widened m (adv 1745, 2026-12-04; were 900,286 and 1354,194)
    # (its one-way foot, 1426,194, gone with m redrawn onto clean nodes, 2026-12-10)
    "uni026F": [(937, 286)],
    # Җ: the ball's joins with the ring 17 right since its descender reads
    # Ж's leg (2026-11-29; were 1016,-314 and 926,-237); 1774,285 -> 1774,297
    # with Ж (uni0416) redrawn onto clean nodes (2026-12-11)
    "uni0496": [(1033, -314), (944, -237), (1774, 297), (1447, 268)],
    "u1D510": [(1838, 92)],
    "ordfeminine": [(659, 903)],  # was 649,865: ª without its line, raised 38 (2026-12-23)
    "uni044F.sc": [(428, 168)],  # was 465,195: the Italic's lighter small-cap stem (2026-12-14)
    # ⱦ: the slash's lower edge into the stem's inner curve, a 4-unit crumb
    # there (2026-11-09, its slash drawn at this weight)
    # was (278, 167): the rebuilt ⱦ and ƭ (2026-11-20) have it at (294, 164);
    # ⱦ's gone since the stroker joins its input's cuts (2026-12-03: one
    # curve from the slash to the stem, nothing to align); ƭ (uni01AD) trimmed
    # -22 u and aligned in place (2026-12-11, pre-spacing Batch A)
    # ʢ: the bar merged onto ʕ (ITALIC_BOLD_REBUILD, 2026-11-24) rounds ʕ's
    # 2-unit handle at the head's inner turn anew, its node no longer
    # smooth: the short curve after it bends back (a wobble, 17 degrees)
    "uni02A2": [(438, 967)],
    # the entry strokes and feet kept turning one way (stroke_bold.one_way,
    # 2026-11-09): fair_arcs' split or the cleaning leaves a short handle
    # or a crumb at their node, rounded off its course (11-26 degrees;
    # ʋ ɯ's above);
    # ı's entry, here before, has no corner left; nor n's, ᵯ's (316,690) and
    # ʉ's foot (919,168) since n m u were redrawn onto clean nodes (2026-12-10:
    # one curve there, no node to align), nor п's (uni043F, 316,690) since п
    # was redrawn onto clean nodes (2026-12-11)
    "uni1D43": [(422, 1046)],
    # uni1DA4 (ᶤ) shifted into the 642..1462 band when italic zerosuperior was
    # harmonized with Regular (2026-12-18); old node (387, 615) no longer exists
    # Ɠ: G's top beak curve into the hook (2026-12-11, after G redrawn onto
    # clean nodes: short incoming handle turned 8 degrees off the hook's start,
    # leaving a 6-degree micro-wobble at 1524,1442)
    "uni0193": [(1528, 1450)],
}
# the Italic's, the same way (its node made smooth too); ɱ's, for ȷ's
# descender on m's leg, gone with it (2026-12-13: ɧ's hook instead)
ITALIC_JOINS = {}
# glyph: (x, y, reach) of the brackets redrawn as fillets
FILLETS = {
    "psi.sc": [(973, 928, 30), (745, 90, 35)],
    "uni044F.sc": [(1199, 927, 30)],
    "uni0274": [(134, 138, 0)],
    # eng.sc: the stem into its foot serif by a short upright curve and the
    # bracket, the handles at odds (aligned, the join bent back)
    "eng.sc": [(263, 170, 0)],
    "eth.sc": [(88, 101, 35), (613, 928, 30)],
    # 2026-11-09, the second list: Ѫ's inner right leg's feet, ꞵ.sc's stem
    # (under its top serif the bracket turned the wrong way, a notch)
    "uni046A": [(1835, 121, 35), (1570, 110, 0)],
    "uniA7B5.sc": [(390, 101, 35), (316, 945, 30)],
}


# glyph: (centre x and bottom y of the channel in the unslanted letter, width)
GAPS = {
    # ʊ: 19 units between the flags, the Italic's 97 (90 chosen 2026-11-09
    # from 60, 90); the bowl's top at 625
    "uni028A": (554, 625, 90),
}

# glyph: [(x, y, radius)] of zero/tiny segments dropped before stem_joins.finish
CRUMBS = {
    # 𝼄 (U+1DF04): pathops.union + rounding leaves a zero-length line at
    # (325, 813) inside uni029F's unmended top-left serif bracket, hiding the
    # retreat from stem_joins.finish until degenerate.mend removes it later
    "u1DF04": [(325, 813, 2)],
}


def _ons(contour):
    return [i for i, p in enumerate(contour.points) if p.type]


def crumbs(glyph, x, y, r=CRUMB):
    """segments under r units, ending within r of (x, y), dropped"""
    for c in glyph.contours:
        while len(_ons(c)) > 4:
            P, n, hit = c.points, len(c.points), None
            ons = _ons(c)
            for k, i in enumerate(ons):
                j = ons[k - 1]
                seg = [P[(j + m) % n] for m in range(1, (i - j) % n + 1)]
                if (all(math.dist((q.x, q.y), (P[j].x, P[j].y)) < r for q in seg)
                        and math.dist((P[i].x, P[i].y), (x, y)) < r):
                    hit = [(j + m) % n for m in range(1, (i - j) % n + 1)]
                    break
            if not hit:
                break
            for idx in sorted(hit, reverse=True):
                del c.points[idx]


def _far(P, i, step):
    """the on-curve at the other end of the segment leaving P[i] (step 1 or -1)"""
    k = (i + step) % len(P)
    while P[k].type is None:
        k = (k + step) % len(P)
    return P[k]


def align(glyph, x, y, r=CRUMB):
    """the node nearest (x, y), crumbs dropped, its handles put in line"""
    crumbs(glyph, x, y, r)
    best = None
    for c in glyph.contours:
        for i, p in enumerate(c.points):
            d = math.dist((p.x, p.y), (x, y))
            if p.type and d < r and (best is None or d < best[0]):
                best = (d, c, i)
    if best is None:
        near = sorted((round(math.dist((p.x, p.y), (x, y))), round(p.x), round(p.y)) for c in glyph.contours
                      for p in c.points if p.type and math.dist((p.x, p.y), (x, y)) < 6 * r)[:4]
        raise ValueError(f"smooth_joins: {glyph.name} has no node near {x},{y} (nearest on-curve nodes: distance, x, y: {near})")
    _, c, i = best
    P = c.points
    p, a, b = P[i], P[i - 1], P[(i + 1) % len(P)]
    if a.type and b.type:
        raise ValueError(f"smooth_joins: {glyph.name} {x},{y} joins two lines")

    def unit(dx, dy):
        n = math.hypot(dx, dy)
        return (dx / n, dy / n) if n else None

    ua, ub = unit(p.x - a.x, p.y - a.y), unit(b.x - p.x, b.y - p.y)
    if a.type:
        u = ua
    elif b.type:
        u = ub
    else:
        ua, ub = ua or ub, ub or ua
        u = unit(ua[0] + ub[0], ua[1] + ub[1])
    for h, step in ((a, -1), (b, 1)):
        if h.type:
            continue
        far = _far(P, i, step)
        length = max(math.dist((h.x, h.y), (p.x, p.y)), math.dist((far.x, far.y), (p.x, p.y)) / 3)
        h.x, h.y = round(p.x + step * u[0] * length), round(p.y + step * u[1] * length)


def fillet(glyph, x, y, reach=0, near=60):
    """sc_feet's fillets, on the brackets near (x, y) only, a single curve
    too, reaching at least reach along serif and stroke"""
    sc_feet.fillets(glyph, near=(x, y, near), reach=reach)


def gap(glyph, cx, y0, width):
    """a channel width wide, upright in the unslanted letter, cut from y0 up"""
    channel = rect_path(cx - width / 2, y0, cx + width / 2, 4000)
    rec = RecordingPen()
    channel.draw(TransformPen(rec, (1, 0, SLANT, 1, -SLANT * XH / 2, 0)))
    out = path_op(to_path(None, glyph), to_path(None, rec=rec), "DIFFERENCE")
    glyph.clearContours()
    pen = glyph.getPen()
    rounded = RecordingPen()
    out.draw(rounded)
    for op, pts in rounded.value:
        getattr(pen, op)(*[(round(x), round(y)) for x, y in pts])


def finish(font):
    if font.info.styleName == "Italic":
        for name, spots in ITALIC_JOINS.items():
            if absent(font, name):
                continue
            for x, y in spots:
                align(font[name], x, y)
                node = min((p for c in font[name].contours for p in c.points if p.type),
                           key=lambda p: math.dist((p.x, p.y), (x, y)))
                node.smooth = True
        return
    for name, (cx, y0, width) in GAPS.items():
        if absent(font, name):
            continue
        gap(font[name], cx, y0, width)
    for name, spots in CRUMBS.items():
        if absent(font, name):
            continue
        for x, y, r in spots:
            crumbs(font[name], x, y, r)
    for name, spots in FILLETS.items():
        if absent(font, name):
            continue
        for x, y, reach in spots:
            fillet(font[name], x, y, reach)
    for name, spots in JOINS.items():
        if absent(font, name):
            continue
        for x, y in spots:
            align(font[name], x, y)
    for name in FF_HOOKS:
        if absent(font, name):
            continue
        while hook_ball(font[name]):
            pass


# the ff-ligatures' lower hooks (2026-11-20, the designer: "a strange lower
# hook" in ffi): the stroker leaves the ball's leftmost node out and joins
# its two curves in a corner a bend of this many degrees or more, the curve
# after it running on to the left past the node (a lobe)
FF_HOOKS = ("ff", "ffi", "ffl", "f_f_j")
BALL_BEND = 30


def hook_ball(glyph):
    """Mend one such corner (below the baseline, between two curves): the
    two curves through it are fitted again with a node at the ball's
    leftmost point, upright there. Returns whether one was mended."""
    import numpy as np
    from redraw import fit_cubic
    from ufoLib2.objects import Point

    for c in glyph.contours:
        P = c.points
        n = len(P)
        for i, p in enumerate(P):
            if not (p.type == "curve" and not p.smooth and p.y < -20):
                continue
            a, b = P[i - 1], P[(i + 1) % n]
            if a.type or b.type:
                continue
            u = (p.x - a.x, p.y - a.y)
            v = (b.x - p.x, b.y - p.y)
            bend = abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])))
            if bend < BALL_BEND:
                continue
            if not 3 <= i <= n - 4 or P[i - 3].type != "curve" or P[i + 3].type != "curve":
                raise ValueError(f"hook_ball: {glyph.name} {p.x},{p.y}: the corner's curves are not whole in the contour")
            A, C, D = P[i - 3], p, P[i + 3]
            s1 = [(A.x, A.y), (P[i - 2].x, P[i - 2].y), (a.x, a.y), (C.x, C.y)]
            s2 = [(C.x, C.y), (b.x, b.y), (P[i + 2].x, P[i + 2].y), (D.x, D.y)]
            # the ball's leftmost point: above the corner (the lobe's tip,
            # which ran on to the left, is not the ball's), halfway between
            # the ball's bottom and its top, upright there; the lower curve
            # fitted to the stroker's own samples, the upper a quarter ellipse
            def sample(seg, m=24):
                s = np.linspace(0, 1, m)[:, None]
                q = np.array(seg, float)
                return ((1 - s) ** 3) * q[0] + 3 * ((1 - s) ** 2) * s * q[1] + 3 * (1 - s) * s * s * q[2] + s ** 3 * q[3]

            E = np.array([C.x, (A.y + D.y) / 2], float)
            up = np.array([0.0, 1.0])
            tA = np.array([s1[1][0] - s1[0][0], s1[1][1] - s1[0][1]], float)
            tA /= np.linalg.norm(tA)
            tD = np.array([s2[3][0] - s2[2][0], s2[3][1] - s2[2][1]], float)
            tD /= np.linalg.norm(tD)
            lower = fit_cubic(sample(s1), np.array(s1[0], float), tA, E, up)
            k = 0.5523
            Dn = np.array(s2[3], float)
            upper = [E, E + up * k * (Dn[1] - E[1]), Dn - tD * k * abs(Dn[0] - E[0]), Dn]
            new = [Point(round(q[0]), round(q[1]), kind, smooth=kind == "curve")
                   for q, kind in ((lower[1], None), (lower[2], None), (E, "curve"), (upper[1], None), (upper[2], None))]
            P[i - 2:i + 3] = new
            return True
    return False
