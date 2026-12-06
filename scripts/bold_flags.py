"""Give the upright Bold's flags their Regular weight (Phase 7, Batch 2, 2026-12-05).

A flag is the thin vertical serif at the end of an arm (E F L T Z, C G S's
beaks, E F's middle-arm serifs): a short horizontal tip between an outer
corner, from which a straight edge runs to the arm, and an inner corner,
from which a bracket of curves runs back into the arm. Emboldening by
weight gives the tip the arm's gain (the junction takes the heavier
stroke's weight, derive.factor), so the Bold's flags come out 2.2-2.8
times the Regular's where the references gain 1.0-1.3 (Old Standard 1.06-
1.33, Libre Bodoni 1.14, Bodoni Moda 1.0) and the drawn lowercase s z c e
of Batch 1 about 1.4. Approved on proofs/2026-12/bold-uc-batch2-2026-12-05.pdf.

The rule: the tip is brought back to GAIN times the Regular's tip by a
shear of the bracket alone, x' = x + s (y - yJ) / (yB - yJ): the inner
corner B moves toward the outer corner by s, the join J (where the bracket
meets the arm with a horizontal tangent) and its handle stay. A shear is
affine, so smooth nodes stay smooth and the join keeps its tangent; the
outer edge, the ink bounds and so the advance and side space stay as
fitted.

Runs in make_bold beside bold_balls, before stem_handles, follow_bases and
rederive, so that the letters built from E F L T Z C G S inherit the
finished flags; a glyph marked drawn is left as it is.
"""

GAIN = 1.3  # the Bold's tip over the Regular's
MIN_GAIN = 1.6  # a tip gaining less is left as it is
MAX_REGULAR_TIP = 80  # font units: thicker tips are not flags
MAX_BRACKET = 3  # curves from the inner corner to the join
FLAT = 2  # units: a tip, a join handle this far off horizontal
OUTER_SLOPE = 0.2  # |dx| / |dy| of the straight outer edge at most


def _on(points):
    return [i for i, p in enumerate(points) if p.type]


def _bracket(P, b, step):
    """Indices from the inner corner b along a run of curves (direction step)
    to the join, and the join's index; None if no horizontal-tangent join."""
    n = len(P)
    idxs = []
    i = b
    for _ in range(MAX_BRACKET):
        h1, h2, e = (i + step) % n, (i + 2 * step) % n, (i + 3 * step) % n
        # a cubic between i and e: its end point (the later one) typed "curve"
        if P[h1].type or P[h2].type or not P[e].type or P[e if step == 1 else i].type != "curve":
            return None
        idxs += [h1, h2]
        if abs(P[h2].y - P[e].y) <= FLAT and abs(P[h2].x - P[e].x) > FLAT:
            return idxs, e
        idxs.append(e)
        i = e
    return None


def find_flags(P):
    """Flags in one contour's points: [(a, b, bracket indices, join)]."""
    n = len(P)
    found = []
    for a in _on(P):
        for step in (1, -1):
            b = (a + step) % n
            if not P[b].type:
                continue
            # the tip a-b is a line (the later point of the two typed "line")
            if P[b if step == 1 else a].type != "line":
                continue
            if abs(P[a].y - P[b].y) > FLAT or abs(P[a].x - P[b].x) < 4:
                continue
            # the outer edge: a straight line from a, away from the tip
            o = (a - step) % n
            if not P[o].type or P[a if step == 1 else o].type != "line":
                continue
            dx, dy = P[o].x - P[a].x, P[o].y - P[a].y
            if abs(dy) < 3 * abs(P[a].x - P[b].x) or abs(dx) > OUTER_SLOPE * abs(dy):
                continue
            br = _bracket(P, b, step)
            if not br:
                continue
            idxs, j = br
            # the bracket runs the outer edge's way (up from a top flag's tip)
            if (P[j].y - P[b].y) * dy <= 0:
                continue
            # and the inner corner lies between the outer edge and the join
            if not min(P[a].x, P[j].x) < P[b].x < max(P[a].x, P[j].x):
                continue
            found.append((a, b, idxs, j))
    return found


def _same_structure(bc, rc):
    return len(bc.points) == len(rc.points) and all(
        (p.type is None) == (q.type is None) for p, q in zip(bc.points, rc.points))


def plan(font, regular, names=None):
    """What finish() would do: [(glyph, contour, a, b, regular tip, bold tip, shift)]."""
    from drawn import is_drawn

    out = []
    for g in font:
        if names is not None and g.name not in names:
            continue
        if not g.contours or g.name not in regular or is_drawn(g):
            continue
        r = regular[g.name]
        if len(r.contours) != len(g.contours):
            continue
        for ci, (bc, rc) in enumerate(zip(g.contours, r.contours)):
            if not _same_structure(bc, rc):
                continue
            P, R = bc.points, rc.points
            for a, b, idxs, j in find_flags(P):
                tip_r = abs(R[a].x - R[b].x)
                tip_b = abs(P[a].x - P[b].x)
                if tip_r > MAX_REGULAR_TIP or tip_b < MIN_GAIN * tip_r:
                    continue
                # the Regular has the same flag
                if not any(fa == a and fb == b for fa, fb, _, _ in find_flags(R)):
                    continue
                target = round(tip_r * GAIN)
                s = (tip_b - target) * (1 if P[a].x > P[b].x else -1)
                out.append((g.name, ci, a, b, idxs, j, tip_r, tip_b, s))
    return out


def finish(font, regular, names=None):
    """Shear each flag's bracket so that its tip is GAIN x the Regular's."""
    done = plan(font, regular, names)
    for name, ci, _a, b, idxs, j, _tip_r, _tip_b, s in done:
        P = font[name].contours[ci].points
        yj, yb = P[j].y, P[b].y
        for i in [b] + idxs:
            P[i].x = round(P[i].x + s * (P[i].y - yj) / (yb - yj))
    return done


if __name__ == "__main__":
    import argparse
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent))

    import ufoLib2

    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("regular")
    ap.add_argument("bold")
    ap.add_argument("--out", help="write the sheared Bold here (a trial; never sources/)")
    ap.add_argument("glyphs", nargs="*")
    args = ap.parse_args()
    reg = ufoLib2.Font.open(args.regular)
    bold = ufoLib2.Font.open(args.bold)
    names = set(args.glyphs) or None
    rows = finish(bold, reg, names) if args.out else plan(bold, reg, names)
    for name, ci, a, b, _idxs, _j, tip_r, tip_b, s in rows:
        print(f"{name}\tc{ci} tip {a}-{b}\tregular {tip_r:g}\tbold {tip_b:g}\t-> {round(tip_r * GAIN)}\tshift {s:+g}")
    print(len(rows), "flags in", len({r[0] for r in rows}), "glyphs")
    if args.out:
        bold.save(args.out, overwrite=True)
