"""Curves running into a straight stem kept on their side of its edge (Bold).

Emboldened by weight, a curve that runs into a vertical stem (an arch's
inner side into n m h r's stem, u's bowl into its stem at the foot, a hook
into j J ʃ, Œ's counter into E's stem) gets a handle past the stem's edge:
the curve crosses the edge and comes back, a dent in the straight stem
(Bold n 24 units past, m 32; the Regular has none; 2026-11-04).

Two cases:
- A two-span smooth inner arch (apex horizontal -> mid oblique -> edge on
  the vertical stem: n m h u r, eng, ɥ ɦ ɧ ɯ ɰ ɱ ɲ ɳ ɹ ɺ ɻ ɽ ʋ, ligatures,
  upsilon.sc): lifting the stem join cleanly into the vault and placing the
  mid-arch node proportionally with an analytical G2 solve preserves the
  taut, vaulted Didot arch while clearing curvature jumps and stem-line
  bends (Phase 7 Bold family rule, 2026-12-04; supersedes r_hook.fair_bold_stem).
- All other curves into a stem edge (single-span horizontal quarter-turns
  like J, ȷ, Œ, a, n's right arch, Cyrillic tails): put the stem-side handle
  back on the edge and shorten the far handle along its own direction until
  it reaches the edge.

Found on unrounded points too: make_bold runs it before the derived letters
are made of their bases, and again once rounded (finalization).
"""

import math
import sys

import ufoLib2

PAST = 1.0  # units: a handle further past the edge is moved
STEM = 40  # units: the shortest straight run that is a stem's edge
AWAY = 4  # units: the far node at least this far from the edge (not a curve along the stem; m's arch joins 9.8 off before rounding)

# Vaulted proportional G2 inner-arch parameters (Phase 7, 2026-12-04):
# calibrated to stay within ~6-8 u of the emboldened Bold m/h/u silhouette
# while clearing the 8-41x curvature jumps and all stem-line bends.
ARCH_LIFT = 0.31        # fraction of original arch height lifted along the straight stem
ARCH_MID = (0.16, 0.58)  # (u, v) of mid-arch smooth node inside lifted (edge, apex) box
ARCH_OUT = (0.015, 0.40) # (u, v) of outgoing handle from mid toward edge (strictly inside counter)
ARCH_EDGE = 0.20        # v of stem-edge handle along x = edge.x
ARCH_MAX_IN = 0.80      # max fraction of |apex.y - mid.y| for incoming handle (tall arches)


def faults(glyph):
    """[(contour index, edge node index, far node index, handle indices, past indices)]:
    each curve into a stem edge with a handle past it."""
    out = []
    for ci, contour in enumerate(glyph.contours):
        P = contour.points
        n = len(P)
        on = [i for i, p in enumerate(P) if p.type]
        if len(on) < 3:
            continue
        for k, i in enumerate(on):
            j = on[(k + 1) % len(on)]
            if P[j].type != "curve":
                continue
            offs = [m % n for m in range(i + 1, j if j > i else j + n)]
            if len(offs) != 2:
                continue
            # the stem's edge after the curve's end, or before its start
            for edge, far, beyond, line in ((j, i, on[(k + 2) % len(on)], P[on[(k + 2) % len(on)]].type == "line"),
                                           (i, j, on[k - 1], P[i].type == "line")):
                e, f, b = P[edge], P[far], P[beyond]
                if not line or abs(b.x - e.x) > 0.5 or abs(b.y - e.y) < STEM or abs(f.x - e.x) < AWAY:
                    continue
                side = 1 if f.x > e.x else -1
                past = [m for m in offs if (e.x - P[m].x) * side > PAST]
                if past:
                    out.append((ci, edge, far, offs, past))
    return out


def _two_span_arch(P, edge, far, offs):
    """If (edge, far) is the stem-side curve of a smooth 2-span inner arch
    (apex horizontal -> mid oblique -> edge vertical), return its landmarks;
    else None."""
    n = len(P)
    e, mid = P[edge], P[far]
    if mid.type != "curve" or not mid.smooth or abs(mid.y - e.y) < 100:
        return None
    if edge == (offs[-1] + 1) % n:
        h_mo, h_ed = offs[0], offs[1]
        h_mi, h_ap, apex = (far - 1) % n, (far - 2) % n, (far - 3) % n
    elif far == (offs[-1] + 1) % n:
        h_ed, h_mo = offs[0], offs[1]
        h_mi, h_ap, apex = (far + 1) % n, (far + 2) % n, (far + 3) % n
    else:
        return None
    if P[h_mi].type is not None or P[h_ap].type is not None or P[apex].type != "curve":
        return None
    ap = P[apex]
    if abs(P[h_ap].y - ap.y) > 1.5 or abs(P[h_mo].y - mid.y) <= 2.0:
        return None
    W, H = abs(ap.x - e.x), abs(ap.y - e.y)
    if W < 80 or H < 150:
        return None
    sx = 1 if ap.x > e.x else -1
    sy = 1 if ap.y > e.y else -1
    if not (0 < (mid.x - e.x) * sx < W and 0 < (mid.y - e.y) * sy < H):
        return None
    if (e.x - P[h_mo].x) * sx <= PAST:
        return None
    return {
        "apex": apex, "h_ap": h_ap, "h_mi": h_mi,
        "mid": far, "h_mo": h_mo, "h_ed": h_ed, "edge": edge,
        "sx": sx, "sy": sy,
    }


def _snap_collinear(p_in, p_mid, p_out, ex, sx):
    """Snap (p_in, p_mid, p_out) to integer coordinates with < 0.8 deg tangent
    mismatch while keeping p_out strictly on the counter side of ex."""
    l_in = math.hypot(p_mid.x - p_in.x, p_mid.y - p_in.y)
    l_out = math.hypot(p_out.x - p_mid.x, p_out.y - p_mid.y)
    dx, dy = p_out.x - p_in.x, p_out.y - p_in.y
    L = math.hypot(dx, dy)
    if L < 1e-6 or l_in < 1e-6 or l_out < 1e-6:
        return
    ux, uy = dx / L, dy / L
    mx, my = round(p_mid.x), round(p_mid.y)
    p_mid.x, p_mid.y = mx, my
    ix0, iy0 = round(-l_in * ux), round(-l_in * uy)
    ox0, oy0 = round(l_out * ux), round(l_out * uy)
    best = None
    for dax in (-1, 0, 1):
        for day in (-1, 0, 1):
            ax, ay = ix0 + dax, iy0 + day
            if ax == 0 and ay == 0:
                continue
            a_in = math.atan2(-ay, -ax)
            for dbx in (-1, 0, 1):
                for dby in (-1, 0, 1):
                    bx, by = ox0 + dbx, oy0 + dby
                    if bx == 0 and by == 0:
                        continue
                    if (mx + bx - ex) * sx < 1.0:
                        continue
                    a_out = math.atan2(by, bx)
                    diff = abs((a_out - a_in + math.pi) % (2 * math.pi) - math.pi)
                    err = (math.hypot(ax + l_in * ux, ay + l_in * uy)
                           + math.hypot(bx - l_out * ux, by - l_out * uy))
                    score = (0 if diff < math.radians(0.8) else 1, diff * 20 + err)
                    if best is None or score < best[0]:
                        best = (score, ax, ay, bx, by)
    if best is not None:
        _, ax, ay, bx, by = best
        p_in.x, p_in.y = mx + ax, my + ay
        p_out.x, p_out.y = mx + bx, my + by


def _fair_g2_arch(P, arch):
    """Fair a two-span inner arch proportionally with G2 continuity at mid."""
    ap = P[arch["apex"]]
    h_ap = P[arch["h_ap"]]
    h_mi = P[arch["h_mi"]]
    mid = P[arch["mid"]]
    h_mo = P[arch["h_mo"]]
    h_ed = P[arch["h_ed"]]
    edge = P[arch["edge"]]
    sx, sy = arch["sx"], arch["sy"]
    ex, ey = edge.x, edge.y
    ax, ay = ap.x, ap.y

    H0 = abs(ay - ey)
    ey_new = ey + sy * ARCH_LIFT * H0
    W = abs(ax - ex)
    H = abs(ay - ey_new)

    mx = ex + sx * ARCH_MID[0] * W
    my = ey_new + sy * ARCH_MID[1] * H
    mox = ex + sx * ARCH_OUT[0] * W
    moy = ey_new + sy * ARCH_OUT[1] * H
    edx = ex
    edy = ey_new + sy * ARCH_EDGE * H

    tx, ty = mox - mx, moy - my
    L_out = math.hypot(tx, ty)
    ux, uy = tx / L_out, ty / L_out

    d_ed = abs((edx - mx) * uy - (edy - my) * ux)
    d_ap = abs((h_ap.x - mx) * uy - (h_ap.y - my) * ux)
    L_in = L_out * math.sqrt(d_ap / d_ed)
    max_L_in = ARCH_MAX_IN * abs(ay - my) / max(abs(uy), 1e-6)
    if L_in > max_L_in:
        L_in = max_L_in
        L_out = L_in * math.sqrt(d_ed / d_ap)
        mox = mx + L_out * ux
        moy = my + L_out * uy

    mix = mx - L_in * ux
    miy = my - L_in * uy

    edge.y = ey_new
    h_ed.x, h_ed.y = edx, edy
    h_mo.x, h_mo.y = mox, moy
    mid.x, mid.y = mx, my
    h_mi.x, h_mi.y = mix, miy
    _snap_collinear(h_mi, mid, h_mo, ex, sx)


def fair(font, names=None, bold=None):
    """font's glyphs (names, or all) faired so in place; their names.
    bold: the font is the Bold (make_bold, before it is named so)."""
    if not (font.info.styleName == "Bold" if bold is None else bold):
        return []
    changed = []
    for name in names or sorted(font.keys()):
        g = font[name]
        if not g.contours:
            continue
        for _ in range(4):
            found = faults(g)
            if not found:
                break
            for ci, edge, far, offs, past in found:
                P = g.contours[ci].points
                arch = _two_span_arch(P, edge, far, offs)
                if arch is not None:
                    _fair_g2_arch(P, arch)
                    continue
                e, f = P[edge], P[far]
                for m in past:
                    h = P[m]
                    # the handle's own node: the one next to it on the curve
                    near_edge = (offs.index(m) == 1) == (edge == (offs[-1] + 1) % len(P))
                    if near_edge:
                        h.x = e.x
                    else:
                        t = (f.x - e.x) / (f.x - h.x)
                        h.x, h.y = e.x, f.y + t * (h.y - f.y)
            if name not in changed:
                changed.append(name)
    return changed


def finish(font):
    fair(font)


def main():
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("glyphs", nargs="*")
    args = ap.parse_args()
    font = ufoLib2.Font.open(args.ufo)
    for name in args.glyphs or sorted(font.keys()):
        for ci, edge, far, _offs, past in faults(font[name]):
            P = font[name].contours[ci].points
            print(f"{name:16} node {P[edge].x},{P[edge].y} from {P[far].x},{P[far].y}: "
                  + ", ".join(f"{P[m].x},{P[m].y}" for m in past))


if __name__ == "__main__":
    sys.exit(main())
