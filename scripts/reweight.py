#!/usr/bin/env python3
"""Letters whose main stroke stood outside the references' range, reweighted.

    python scripts/reweight.py UFO [--dry-run]

The stroke clusters of the quality lists (docs/claude/longtail.md family 5)
measured against the reference fonts with the check's own measure
(2026-12-01): a letter lighter (or heavier) than every reference that has
it gets its thick strokes moved to about the lightest (heaviest) one, its
hairlines and thin strokes as they are, and keeps its side bearings (the
advance grows or shrinks by what the ink did; composites built on it at
no offset follow, respace.sidebearings). Chosen by the designer on text
sheets (proofs/2026-12/weight-trial-text-2026-12-01.pdf,
italic-a-weight-2026-12-01.pdf); not δ (the measure reads a stroke the
operation cannot reach) and not the Regular's old-style 3 8
(lighten_figures.py's weight kept).

Operations, in the style's upright frame (the Italic set upright about the
x-height's middle and slanted back):

    thick   make_italic.weight_thick: the thick strokes AMOUNT heavier
            (negative: lighter), none below 80 units, all above 120
    bowl    the Italic a's bowl left of its counter's middle AMOUNT heavier
            (make_italic.lighten_a's operation, the other way: lighten_a
            took 40 off on 2026-10-21, this gives 20 back)
    hairlines()   the Italic's small letters: the thin strokes only (HAIRLINES)

The Regular's letters are the master's (the Bold follows in make_bold);
the Italic's are drawn letters (org.myiadidot.drawn), marked again after
this with scripts/drawn.py. Recorded per glyph in lib org.myiadidot.reweighted;
a glyph recorded already is skipped (refused if the table
now says otherwise), so a later batch runs over the earlier ones.
"""

import argparse
import copy
import math
import sys
from datetime import date
from pathlib import Path

import ufoLib2
from fontTools.misc.roundTools import otRound
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from drawn import light_italic
from light_italic import HAIR_KEY

KEY = "org.myiadidot.reweighted"
TABLE = {
    "MyiaDidot-Regular": {
        # batch 1 (2026-12-01, weight-trial-text-2026-12-01.pdf)
        "alpha": ("thick", 22), "rho": ("thick", 45), "phi": ("thick", 48), "psi": ("thick", 28),
        # batch 2 (2026-12-01, weight-trial-batch2-2026-12-01.pdf and its text sheet): heavier
        "Sigma": ("thick", 31), "uni0196": ("thick", 37),
        "uni03DF": ("thick", 20), "uni03DE": ("thick", 53),
        # lighter
        "G": ("thick", -17), "uni0193": ("thick", -20), "omega": ("thick", -25),
        "pisymbolgreek": ("thick", -22), "uni03E1": ("thick", -53),
        # not ǥ (+34 made its stem 192 against g's 161: the reference measure
        # read another stroke, g is in range) nor ǀ ǁ ǂ (-18 left them 90
        # against the bar's 108 they are built from: the bar is the place),
        # nor ℓ (+6: the Bold's loop 18 past its stem for a change nobody sees)
    },
    "MyiaDidot-Italic": {
        # batch 1
        "s": ("thick", 28), "six": ("thick", -31), "a": ("bowl", 20),
        # batch 2, lighter
        "q": ("thick", -17), "beta": ("thick", -34), "omega": ("thick", -17),
        "two": ("thick", -39), "uni0417": ("thick", -22), "uni042D": ("thick", -56),
        # not the small ones (0.04 of the ratio each), every one a new finding
        # where the generators read it: W +10 (the Bold Italic's bracket
        # wobbles), ѵ +8 and ĸ +13 (Bold Italic extremes), к +11 (the Bold
        # Italic's drawn қ no longer on it), p -11 (stubs where s_p ү ᵱ ᵽ
        # join its edges, ұ's wobble)
        # TODO 3a (2026-12-15): drawn small caps left at the old weight when
        # the small caps were redrafted lighter, brought to their bases'
        # stems (b.sc d.sc 183, r.sc 175)
        "uni0253.sc": ("thick", -22), "uni0257.sc": ("thick", -18), "uni0280.sc": ("thick", -23),
    },
    "MyiaDidot-Bold": {
        # 2026-12-22 (proof proofs/2026-12/marks-below-2026-12-22.pdf): pale
        # beside the figures; ink against the Regular's now 1.35 and 1.32
        "Euro": ("thick", 48), "dollar": ("thick", 20),
        # ($: its two bars then set straight by hand, their free ends had
        # moved 10 out)
    },
    "MyiaDidot-BoldItalic": {
        # 2026-12-22, the same proof: ink against the Italic's now 1.34
        "section": ("thick", 36),
        # TODO 3a (2026-12-15): the drawn ɓ.sc ɗ.sc, lightened 2026-12-14 by
        # 21 with the 15 (weight_thick) but still 290 286 against b.sc
        # d.sc's 269; made again from the lighter Italic they lose their
        # drawn foot brackets (knees 11.8 and 20 degrees, a stub)
        "uni0253.sc": ("thick", -21), "uni0257.sc": ("thick", -17),
    },
}
# places where the weight fades out, (x, y, r0, r1) in the glyph's own
# frame: none within r0, all beyond r1, eased between (a node's handles
# take its factor, so a smooth node stays smooth). Where a thick part meets
# a thin one or a narrow white, a full weight on one side only steps the
# edge or closes the white, and the Bold makes it worse (2026-12-01):
KEEP = {
    "MyiaDidot-Regular": {
        # φ: the white between the left loop's terminal and the stem (67
        # units, 39 weighted whole; the Bold's closed), and the stem's foot
        # at the bowl (the more slanted stem met it with a corner, a notch
        # in the Bold)
        "phi": [(460, 785, 120, 320), (515, 330, 40, 480)],
        # ψ: the right arm's terminal (thick, its arm thin: weighted whole
        # its outer handle went 22 out past the arm, a shoulder under it)
        "psi": [(1110, 850, 60, 230)],
        # Σ (batch 2): the lower arm's two ends, the left tip's vertical cut
        # (114,0-35: weighted it slanted, the Bold's tip a 2.9-degree kink)
        # and the right spur's outer edge (leaning; the Bold's bracket 5
        # past its end)
        "Sigma": [(114, 18, 40, 160), (1150, 300, 90, 220), (1164, 0, 40, 160), (1164, 439, 40, 160)],
    },
    "MyiaDidot-Italic": {
        # З (batch 2): where the serifs meet the bowl, the bottom's inner
        # curve (170,240-190,297: weighted it ran 5 left past its end, an
        # S the Bold Italic stroked into a knot of nodes) and the top's
        # (466,1500-517,1382: its small cap split there, 4.8 degrees)
        "uni0417": [(180, 270, 50, 170), (470, 1440, 60, 170)],
    },
}


def sides(font, g):
    bp = BoundsPen(font)
    g.draw(bp)
    return bp.bounds[0], g.width - bp.bounds[2]


def fade(keep, x, y):
    """how much of the weight a point at (x, y) takes under keep (KEEP's
    (x, y, r0, r1) entries): 0 within r0, 1 beyond r1, eased between"""
    w = 1.0
    for kx, ky, r0, r1 in keep:
        t = min(1.0, max(0.0, (math.dist((x, y), (kx, ky)) - r0) / (r1 - r0)))
        w = min(w, t * t * (3 - 2 * t))
    return w


def faded(old, new, keep):
    """new's points pulled back toward old's where KEEP fades the weight out"""
    def w_at(x, y):
        return fade(keep, x, y)

    for ca, cb in zip(old.contours, new.contours, strict=True):
        pa, pb = ca.points, cb.points
        n = len(pa)
        for i, (a, b) in enumerate(zip(pa, pb, strict=True)):
            k = i if a.type else next(j % n for j in (i - 1, i + 1) if pa[j % n].type)
            w = w_at(pa[k].x, pa[k].y)
            b.x, b.y = a.x + w * (b.x - a.x), a.y + w * (b.y - a.y)


def reweighted(font, name, op, amount, keep=()):
    """the glyph's contours, reweighted, as a new glyph (components kept)"""
    from make_italic import weight_thick

    slant = math.tan(math.radians(-(font.info.italicAngle or 0)))
    y0 = font.info.xHeight / 2
    g = font[name]
    rec = RecordingPen()
    for c in g.contours:
        c.draw(TransformPen(rec, (1, 0, -slant, 1, slant * y0, 0)))
    if op == "thick":
        out = weight_thick(rec, amount)
    elif op == "bowl":
        from derive import embolden
        from smallcaps import ink_slice

        up = ufoLib2.Font()
        a = ufoLib2.objects.Glyph(name=name, width=g.width)
        rec.replay(a.getPen())
        up.layers.defaultLayer.insertGlyph(a, name)
        xs = ink_slice(up, name, font.info.xHeight / 2)
        cut = (xs[1] + xs[2]) / 2  # the counter's middle
        out = embolden(rec, amount, 0, lambda x, y, inward: 1.0 if x < cut else 0.0)
    else:
        raise ValueError(op)
    new = copy.deepcopy(g)
    new.clearContours()
    out.draw(TransformPen(new.getPen(), (1, 0, slant, 1, -slant * y0, 0)))
    if keep:
        faded(g, new, keep)
    for c in new.contours:  # plain ints, rounded as RoundingPen rounds (numpy floats empty an outline at normalizing)
        for p in c.points:
            p.x, p.y = int(otRound(float(p.x))), int(otRound(float(p.y)))
    # the pen guesses smooth from the moved handles and drops it on short
    # curves (a serif bracket's 2-unit segments, glyph_lint stubs; the
    # Italic ɓ.sc ɗ.sc, 2026-12-15): the nodes keep the flags they had
    if [len(c.points) for c in new.contours] == [len(c.points) for c in g.contours]:
        for ca, cb in zip(g.contours, new.contours):
            for a, b in zip(ca.points, cb.points):
                if a.type and b.type:
                    b.smooth = a.smooth
            realign(ca.points, cb.points)
    mend_bends(new)
    return new


def realign(old, new, tol=1.5, grew=0.5):
    """smooth nodes whose handles stood in line (within tol degrees: under
    checks' smooth finding) and that the weighting turned more than grew
    degrees further apart (the Italic ʀ.sc's foot bracket 3.1 degrees,
    2026-12-15): the shorter handle turned onto the longer one's line, its
    length kept"""
    n = len(new)

    def angle(p, a, b):
        u = (a.x - p.x, a.y - p.y)
        v = (b.x - p.x, b.y - p.y)
        cross, dot = u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]
        return abs(180 - abs(math.degrees(math.atan2(cross, dot))))

    for i, (a, b) in enumerate(zip(old, new)):
        pa, na = old[i - 1], old[(i + 1) % n]
        pb, nb = new[i - 1], new[(i + 1) % n]
        if not (b.type and b.smooth) or (pb.type and nb.type):
            continue
        if (a.x, a.y) in ((pa.x, pa.y), (na.x, na.y)) or (b.x, b.y) in ((pb.x, pb.y), (nb.x, nb.y)):
            continue
        if angle(a, pa, na) > tol or angle(b, pb, nb) - angle(a, pa, na) <= grew:
            continue
        if pb.type or nb.type:  # a curve into a line: the handle onto the line
            long_, short = (pb, nb) if pb.type else (nb, pb)
        else:
            long_, short = (pb, nb) if math.dist((b.x, b.y), (pb.x, pb.y)) >= math.dist((b.x, b.y), (nb.x, nb.y)) else (nb, pb)
        d = math.dist((b.x, b.y), (long_.x, long_.y))
        r = math.dist((b.x, b.y), (short.x, short.y))
        short.x = int(otRound(b.x - (long_.x - b.x) * r / d))
        short.y = int(otRound(b.y - (long_.y - b.y) * r / d))


def mend_bends(glyph):
    """the curves that the moved nodes left bending the other way a little
    at one end (redraw.wrong_turn: a node moves out more than its handle's
    far end, 2026-12-01: the Italic a 2.3 degrees, s 1.4, ρ 1.0) drawn back
    one way by redraw.one_bend (the far handle shortened along its own
    direction: the tangents, and so the smooth nodes, as they were).
    Returns the curves mended."""
    import numpy as np
    from redraw import one_bend, wrong_turn

    mended = 0
    for c in glyph.contours:
        pts = c.points
        n = len(pts)
        for i, p in enumerate(pts):
            if p.type != "curve":
                continue
            seg = [pts[(i - 3) % n], pts[(i - 2) % n], pts[(i - 1) % n], p]
            if seg[1].type or seg[2].type:
                continue
            ctrl = np.array([(q.x, q.y) for q in seg], float)
            if wrong_turn(ctrl) is None:
                continue
            t0 = (ctrl[1] - ctrl[0]) / np.linalg.norm(ctrl[1] - ctrl[0])
            t3 = (ctrl[3] - ctrl[2]) / np.linalg.norm(ctrl[3] - ctrl[2])
            fixed = one_bend(ctrl, t0, t3)
            for q, (x, y) in zip(seg[1:3], fixed[1:3]):
                q.x, q.y = int(round(float(x))), int(round(float(y)))
            mended += 1
    return mended


def marks_follow(font, name, shift):
    """the glyph's anchors, and the marks of the composites built on it (at
    no offset, composites on composites too), moved by shift: the ink's
    centre moves where the weight grew more on one side than the other
    (ρ's stem 22 out on the left, its bowl 4 on the right: -9), and a mark
    sits over the ink, not over the old side bearing (2026-12-01: the
    accents over ρ stood 9 right, over α 5.5 left)"""
    if not shift:
        return []
    for a in font[name].anchors:
        a.x += shift
    built, grown = {name}, True
    while grown:
        grown = False
        for g in font:
            if g.name in built or not g.components or g.contours:
                continue
            if any(c.baseGlyph in built and abs(c.transformation[4]) < 1 and abs(c.transformation[5]) < 1
                   for c in g.components):
                built.add(g.name)
                grown = True
                for c in g.components:
                    if c.baseGlyph not in built:
                        xx, xy, yx, yy, dx, dy = c.transformation
                        c.transformation = (xx, xy, yx, yy, dx + shift, dy)
                for a in g.anchors:
                    a.x += shift
    return sorted(built - {name})


# The Italic's small letters: hairlines and thin strokes heavier, the thick ones as they are (the
# designer, 2026-12-26, proofs/2026-12/italic-hairlines-trial-2-2026-12-26.pdf). They stood at 40 to 45
# units, the Regular's at 48; each letter gains what its thinnest stroke lacked to 51 (at most 11), so that
# they are even. b f o ß α δ and others had it already. Units by glyph:
HAIRLINES = {n: d for d, names in {
    11: "a aogonek c dotlessi e eng iota m mugreek n nu omega sigmalunatesymbolgreek tau u uni03F5 uni0433 "
        "uni0438 uni043F uni0442 uni0446 uni0447 uni0448 uni0449 uni0454 uni045A uni045F uni0463 uogonek v w x "
        "xi",
    7: "kappa kgreenlandic lslash oe pi pisymbolgreek r s uni01DD uni0254 uni0437 uni043A uni043B uni043C "
        "uni043D uni044D uni044E uni044F uni0459 uni0473 uni2C73 y",
    6: "d fi gamma h k l oslash p q tbar uni0237 uni028F uni029D uni0436 uni045B uni046B uni0475 uni0491 "
        "uni2C71 upsilon z",
    3: "epsilon ffi g psi uni0299 uni0432 uni0452 uni1D05",
}.items() for n in names.split()}
# as KEEP: where a thin stroke meets a stem and moved alone would step or notch the edge
HAIR_KEEP = {
    "n": [(540, 640, 60, 200)],  # the arch's root: its curve runs on down the stem, which the small caps are measured by
    "u": [(718, 359, 70, 220)], "k": [(507, 465, 20, 120)], "m": [(557, 715, 25, 120)],
    "uni0437": [(521, 464, 30, 130)], "uni0463": [(955, 701, 30, 130)],
    "uni2C73": [(1460, 832, 30, 130)], "uni043B": [(496, 753, 30, 130)], "uni0459": [(496, 753, 30, 130)],
    "tbar": [(49, 657, 30, 120), (548, 657, 30, 120)],
}
# a level bar between thick strokes, whose ends are the strokes' nodes: {glyph: {edge's height: moved by}}
HAIR_BARS = {"uni043D": {465: 3, 419: -3}, "uni0473": {465: 3, 419: -3}}
HAIR_THIN, HAIR_THICK = 70, 125  # units: all of the gain up to the first, none from the second


def hair_shares(glyph):
    """for each contour {node: 1 on a hairline ... 0 on a thick stroke}, by the ink's thickness across at
    the node, on a long straight edge at its middle; at a junction the thicker stroke's; the
    end of a short edge as the nodes beside it"""
    from derive import stroke_gauge

    across = stroke_gauge(glyph)

    def area(c):
        return sum(a.x * b.y - b.x * a.y for a, b in zip(c.points, c.points[1:] + c.points[:1]))

    side = 1 if max((area(c) for c in glyph.contours), key=abs) > 0 else -1

    def share(x, y, dx, dy):
        length = math.hypot(dx, dy)
        w = length > 1e-6 and across(x, y, -side * dy / length, side * dx / length)
        if not w:
            return []
        t = min(1.0, max(0.0, (w - HAIR_THIN) / (HAIR_THICK - HAIR_THIN)))
        return [1 - t * t * (3 - 2 * t)]

    out = []
    for c in glyph.contours:
        P, n = c.points, len(c.points)
        ons = [i for i, p in enumerate(P) if p.type]
        found = {i: [] for i in ons}
        for i, j in zip(ons, ons[1:] + ons[:1]):
            a, b = P[i], P[j]
            if b.type != "line":
                a1, b1 = P[(i + 1) % n], P[(j - 1) % n]
                found[i] += share(a.x, a.y, a1.x - a.x, a1.y - a.y)
                found[j] += share(b.x, b.y, b.x - b1.x, b.y - b1.y)
            elif math.dist((a.x, a.y), (b.x, b.y)) >= 60:
                w = share((a.x + b.x) / 2, (a.y + b.y) / 2, b.x - a.x, b.y - a.y)
                found[i] += w
                found[j] += w
        got = {i: min(v) if v else None for i, v in found.items()}
        for k, i in enumerate(ons):
            if got[i] is None:
                got[i] = min((got[ons[(k + s) % len(ons)]] for s in (-1, 1)
                              if got[ons[(k + s) % len(ons)]] is not None), default=0)
        out.append(got)
    return out


def unbend(glyph):
    """mend_bends, and where the rounding to whole units leaves a bend all the same, the handle at the
    far end from it shortened by a few units more"""
    import numpy as np
    from redraw import wrong_turn

    mend_bends(glyph)
    for c in glyph.contours:
        pts, n = c.points, len(c.points)
        for i, p in enumerate(pts):
            seg = [pts[(i - 3) % n], pts[(i - 2) % n], pts[(i - 1) % n], p]
            if p.type != "curve" or seg[1].type or seg[2].type:
                continue
            ctrl = np.array([(q.x, q.y) for q in seg], float)
            wrong = wrong_turn(ctrl)
            if wrong is None:
                continue
            tries = []
            for k, end in ((2, 3), (1, 0)) if wrong[0] == 0 else ((1, 0), (2, 3)):
                way = ctrl[end] - ctrl[k]
                for less in range(1, 13):
                    new = ctrl.copy()
                    new[k] = np.round(ctrl[k] + way / np.linalg.norm(way) * less)
                    if wrong_turn(new) is None:
                        tries.append((less, k, new[k]))
                        break
            if tries:
                _, k, (x, y) = min(tries, key=lambda t: t[0])
                seg[k].x, seg[k].y = int(x), int(y)


def hairlines(glyph, amount, keep=(), bars=None, slope=0.0):
    """glyph with its thin strokes amount heavier, as a new glyph: every node goes its hair_shares' part of the
    way to where emboldening the whole letter would take it, a thick stroke's stays where it is"""
    from derive import embolden, rezone

    def whole(v):
        return int(otRound(float(v)))

    new = copy.deepcopy(glyph)
    rec = RecordingPen()
    for c in glyph.contours:
        c.draw(rec)
    bolder = rezone(embolden(rec, amount, amount), amount)
    for old, bold, c, part in zip(glyph.contours, bolder.contours, new.contours, hair_shares(glyph), strict=True):
        P, n = old.points, len(old.points)
        if len(bold.points) != n:
            raise ValueError("emboldened with other nodes")
        # embolden may begin the contour at another node
        at = min((k for k in range(n) if [p.type for p in bold.points[k:] + bold.points[:k]] == [p.type for p in P]),
                 key=lambda k: sum(math.dist((a.x, a.y), (b.x, b.y))
                                   for a, b in zip(P, bold.points[k:] + bold.points[:k])))
        for i, (a, b, p) in enumerate(zip(P, bold.points[at:] + bold.points[:at], c.points)):
            k = i if a.type else next(j % n for j in (i - 1, i + 1) if P[j % n].type)
            p.x, p.y = whole(a.x + part[k] * (b.x - a.x)), whole(a.y + part[k] * (b.y - a.y))
        realign(P, c.points)
    mend_bends(new)
    if keep:
        faded(glyph, new, keep)
        for c in new.contours:
            for p in c.points:
                p.x, p.y = whole(p.x), whole(p.y)
    for old, c in zip(glyph.contours, new.contours, strict=True) if bars else ():
        P, n = old.points, len(old.points)
        level = [i for i, p in enumerate(P) if p.type and p.y in bars and any(
            q.type and q.y == p.y for q in (P[i - 1], P[(i + 1) % n]))]
        moved = {k % n: bars[P[i].y] for i in level
                 for k in (i - 1, i, i + 1) if k % n == i or not P[k % n].type}
        for k, dy in moved.items():
            c.points[k].x, c.points[k].y = whole(c.points[k].x + slope * dy), c.points[k].y + dy
    unbend(new)  # again: a kept spot or the rounding may have bent one back
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("--dry-run", action="store_true", help="measure and say, change nothing")
    args = ap.parse_args()
    font = ufoLib2.Font.open(args.ufo)
    table = TABLE.get(Path(args.ufo).stem)
    if not table:
        sys.exit(f"{args.ufo}: nothing to reweight")
    from respace import sidebearings

    done, deltas = {}, {}
    for name, (op, amount) in table.items():
        rec = font[name].lib.get(KEY)
        if rec:  # an earlier batch: skipped as it stands, never weighted twice
            if (rec.get("op"), rec.get("amount")) != (op, amount):
                sys.exit(f"{name}: reweighted already ({rec}), the table says {op} {amount:+}")
            continue
        before = sides(font, font[name])
        new = reweighted(font, name, op, amount, KEEP.get(Path(args.ufo).stem, {}).get(name, ()))
        after = sides(font, new)
        dl, dr = round(before[0] - after[0]), round(before[1] - after[1])
        print(f"{name:8} {op} {amount:+}: sides {before[0]:.0f} {before[1]:.0f} -> {after[0]:.0f} {after[1]:.0f}, "
              f"kept ({dl:+} {dr:+}): advance {font[name].width} -> {font[name].width + dl + dr}")
        if args.dry_run:
            continue
        font.layers.defaultLayer.insertGlyph(new, name, overwrite=True)
        # the ink's centre moved by half what its two sides moved
        marks_follow(font, name, otRound(((after[0] - before[0]) + (before[1] - after[1])) / 2))
        font[name].lib[KEY] = {"date": date.today().isoformat(), "op": op, "amount": amount}
        deltas[name] = (dl, dr)
        done[name] = amount
    if light_italic(font):
        slope = math.tan(math.radians(-font.info.italicAngle))
        for name, amount in HAIRLINES.items():
            if HAIR_KEY in font[name].lib:
                continue
            new = hairlines(font[name], amount, HAIR_KEEP.get(name, ()), HAIR_BARS.get(name), slope)
            print(f"{name:8} hairlines {amount:+}")
            if not args.dry_run:
                font[name].contours[:] = new.contours
                font[name].lib[HAIR_KEY] = {"date": date.today().isoformat(), "amount": amount}
                done[name] = amount
    if args.dry_run:
        return
    moved = sidebearings(font, deltas)
    font.save()
    print(f"{args.ufo}: {len(done)} reweighted; side bearings kept on {len(moved)} glyphs (with their composites)")


if __name__ == "__main__":
    main()
