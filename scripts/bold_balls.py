"""Give the upright Bold's ball terminals round proportions (Phase 7, 2026-12-04).

make_bold widens strokes far more than it heightens them (AX 90 against AY 8),
so circular teardrop ball terminals (c, f, longs, uni0283, r, y, dotlessj, J)
gain ~97 u across and only ~2-4 u vertically, turning into horizontal ovals
(w/h 1.28-1.59) and crowding the inner neck (causing f/longs/uni0283's neck
bulge and r's split extreme).

Calibrated to the Phase 7 Bold pilot (a: 234x214, w/h 1.09) and designer
review (proofs/2026-12/bold-family-rules-2026-12-04.pdf):
- Keep the outer edge (outer.x), outer arch peak (outer_arch.y), and inner
  arch peak (inner_arch.y) fixed, preserving outer ink bounds and advances.
- Redistribute the horizontal emboldening gain into width (56%) and height
  (28%) — with r given a fuller round ball (256x238, w/h 1.08, disc ~115
  matching old Bold r's visual mass).
- Scale the Regular ball+neck (outer .. n2) affinely to preserve Regular's
  smoothness and curvature continuity, align the neck inflection n1 to
  integer-collinear handles, and reconnect outer_arch -> outer and
  n2 -> inner_arch in Regular's proportions.
- Also replace Bold upsilon.sc's pinched, 39-degree-wobble open beak with a
  clean round teardrop ball (224x236).

Runs in make_bold before stem_handles, follow_bases, rederive, and
draft_ligatures so all derived letters, hooks, and f/longs ligatures inherit
the final rounded balls.
"""

import math

from ufoLib2.objects import Point

# Latin ball-terminal family (plus c_t, which shares c's top ball directly)
BALL_GLYPHS = (
    "c", "c_t",
    "f", "longs", "uni0283",
    "r",
    "y",
    "uni0237",
    "J",
    # Batch 3 (2026-12-06): the Cyrillic balls (ж к's arms, л љ's hook,
    # ц щ's tail) came out 1.57-1.74 wide to high, as the Latin ones did;
    # ц щ Ц Щ's tail with its ball is their hist form since 2026-12-16
    # (scripts/tse_spur.py), the plain letters' a spur
    "uni0436", "uni043A", "uni043B", "uni0459", "uni0446.hist", "uni0449.hist",
    "uni0497", "uni049B",  # җ қ: emboldened whole, then joined with ж к (follow_bases)
    # Batch 4 (2026-12-06): the Cyrillic capitals' balls (Ж К's arms, Л Љ's
    # hook, Ц Щ's tail, Җ Қ as җ қ) 1.48-1.56 wide to high, and the figures'
    # (3 5 6 9's tails, 3's top) 1.23-1.31 against their Regular's 0.85-0.93
    "uni0416", "uni041A", "uni041B", "uni0409", "uni0426.hist", "uni0429.hist",
    "uni0496", "uni049A",
    "three", "five", "six", "nine",
    # ɺ (2026-12-06): kept whole (BOLD_KEEP_WHOLE), so it missed r's ball
    # that ɹ ɻ take from r; its emboldened neck dipped 13 units past itself
    # (a step at 254,76) beside a spurious extreme
    "uni027A",
)

# The Regular's ball looked for within (width, height, the neck's least
# share of the width from the outer edge); the capitals' and figures' are
# larger than the lowercase's (Л Љ 271 wide, 3's lower 272 x 306 with its
# neck at 0.47, 5 280 high)
BALL_LIMITS = {"uni041B": (300, 270), "uni0409": (300, 270), "three": (300, 310, 0.45),
               "five": (260, 300)}

# Share of horizontal emboldening gain (w_pre - w_reg) put into ball width / height
WIDTH_SHARE = 0.56
HEIGHT_SHARE = 0.28

# Per-glyph target (width, height) where Regular's narrower ball wants fuller
# Bold mass while staying round (r: disc ~115, matching old Bold r 115.6)
BALL_TARGET = {
    "r": (256, 238),
    "J": (318, 302),  # Batch 2 (2026-12-05): at the capital stem's weight (was 288x274)
    "uni027A": (256, 238),  # ɺ: r's ball turned, as ɹ ɻ have it
}


def find_balls(P, max_w=260, max_h=270, min_neck=0.5):
    """Find 7-node teardrop ball sequences (outer_arch, outer, tip, inner,
    n1, n2, inner_arch) in contour points P. Returns [(idxs, step, sx, sy)]."""
    n = len(P)
    on = [i for i, p in enumerate(P) if p.type]
    m = len(on)
    if m < 7:
        return []
    found = []
    for k in range(m):
        for step in (1, -1):
            idxs = [on[(k + j * step) % m] for j in range(7)]
            pts = [P[i] for i in idxs]
            if not all(p.type == "curve" for p in pts):
                continue
            oa, out, tip, inn, n1, n2, ia = pts
            if not all(((idxs[j + 1] - idxs[j]) % n if step == 1 else (idxs[j] - idxs[j + 1]) % n) == 3
                       for j in range(6)):
                continue

            def h_after(i, s=step):
                return P[(i + s) % n]

            def h_before(i, s=step):
                return P[(i - s) % n]

            if (abs(h_after(idxs[0]).y - oa.y) > 2
                    or abs(h_before(idxs[1]).x - out.x) > 2 or abs(h_after(idxs[1]).x - out.x) > 2
                    or abs(h_before(idxs[2]).y - tip.y) > 2 or abs(h_after(idxs[2]).y - tip.y) > 2
                    or abs(h_before(idxs[3]).x - inn.x) > 2 or abs(h_after(idxs[3]).x - inn.x) > 2
                    or abs(h_before(idxs[5]).x - n2.x) > 2 or abs(h_after(idxs[5]).x - n2.x) > 2
                    or abs(h_before(idxs[6]).y - ia.y) > 2):
                continue
            w = abs(inn.x - out.x)
            h = abs(n2.y - tip.y)
            if not (120 <= w <= max_w and 120 <= h <= max_h):
                continue
            if not (min(out.x, inn.x) < tip.x < max(out.x, inn.x)):
                continue
            sy = 1 if oa.y > tip.y else -1
            if (ia.y - tip.y) * sy <= h:
                continue
            if not (0 < (out.y - tip.y) * sy < abs(oa.y - tip.y)):
                continue
            if not (0 < (inn.y - tip.y) * sy < h):
                continue
            sx = 1 if inn.x > out.x else -1
            if not (min_neck * w <= (n2.x - out.x) * sx <= 1.05 * w):
                continue
            if (ia.x - out.x) * sx <= 0:
                continue
            found.append((idxs, step, sx, sy))
    return found


def _align_collinear(p_in, p_mid, p_out, min_len=0.0):
    """Snap (p_in, p_mid, p_out) to integer-collinear handles (< 0.8 deg),
    using exact opposite integer offsets when handle lengths nearly match so
    small-cap scaling stays 0.0 deg smooth at any scale factor."""
    l_in = math.hypot(p_mid.x - p_in.x, p_mid.y - p_in.y)
    l_out = math.hypot(p_out.x - p_mid.x, p_out.y - p_mid.y)
    dx, dy = p_out.x - p_in.x, p_out.y - p_in.y
    L = math.hypot(dx, dy)
    if L < 1e-6 or l_in < 1e-6 or l_out < 1e-6:
        return
    ux, uy = dx / L, dy / L
    mx, my = round(p_mid.x), round(p_mid.y)
    p_mid.x, p_mid.y = mx, my
    if abs(l_in - l_out) <= 5.0:
        l_avg = max(0.5 * (l_in + l_out), min_len)
        bx, by = round(l_avg * ux), round(l_avg * uy)
        p_in.x, p_in.y = mx - bx, my - by
        p_out.x, p_out.y = mx + bx, my + by
        return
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
                    a_out = math.atan2(by, bx)
                    diff = abs((a_out - a_in + math.pi) % (2 * math.pi) - math.pi)
                    err = (math.hypot(ax + l_in * ux, ay + l_in * uy)
                           + math.hypot(bx - l_out * ux, by - l_out * uy))
                    same_slope = 0 if ax * by == ay * bx else 1
                    score = (0 if diff < math.radians(0.8) else 1, same_slope, diff * 20 + err)
                    if best is None or score < best[0]:
                        best = (score, ax, ay, bx, by)
    if best is not None:
        _, ax, ay, bx, by = best
        p_in.x, p_in.y = mx + ax, my + ay
        p_out.x, p_out.y = mx + bx, my + by


def _match_bold_ball(Pb, Pr, r_idxs, step):
    """Locate the matching 7 landmarks in bold contour Pb, allowing 1 spurious
    emboldening extreme between n2 and inner_arch (e.g. Bold r)."""
    nb = len(Pb)
    if nb == len(Pr):
        return list(r_idxs), False
    on_b = [i for i, p in enumerate(Pb) if p.type]
    mb = len(on_b)
    for kb in range(mb):
        cand = [on_b[(kb + j * step) % mb] for j in range(6)]
        if not all(Pb[i].type == "curve" for i in cand):
            continue
        if not all(((cand[j + 1] - cand[j]) % nb if step == 1 else (cand[j] - cand[j + 1]) % nb) == 3
                   for j in range(5)):
            continue
        if (abs(Pb[cand[1]].y - Pr[r_idxs[1]].y) < 30
                and abs(Pb[cand[2]].y - Pr[r_idxs[2]].y) < 30
                and abs(Pb[cand[3]].y - Pr[r_idxs[3]].y) < 30
                and abs(Pb[cand[5]].y - Pr[r_idxs[5]].y) < 30):
            ia6 = on_b[(kb + 6 * step) % mb]
            ia7 = on_b[(kb + 7 * step) % mb]
            if abs(Pb[ia6].y - Pr[r_idxs[6]].y) < 25 and abs(Pb[(ia6 - step) % nb].y - Pb[ia6].y) <= 2:
                return cand + [ia6], False
            if abs(Pb[ia7].y - Pr[r_idxs[6]].y) < 25 and abs(Pb[(ia7 - step) % nb].y - Pb[ia7].y) <= 2:
                return cand + [ia7], True
    return None, False


def _round_upsilon_sc(font):
    """Replace Bold upsilon.sc's pinched, 39-degree-wobble right-arm beak with
    a clean round teardrop ball keeping outer reach and inner arch top."""
    if "upsilon.sc" not in font or not font["upsilon.sc"].contours:
        return False
    P = font["upsilon.sc"].contours[0].points
    oa_i = next((i for i, p in enumerate(P) if p.type == "curve" and abs(p.y - 1060) < 3 and p.x > 850), None)
    ia_i = next((i for i, p in enumerate(P) if p.type == "curve" and abs(p.y - 950) < 3 and 800 < p.x < 920), None)
    if oa_i is None or ia_i is None or ia_i <= oa_i:
        return False
    ox = max(p.x for p in P[oa_i:ia_i + 1])
    ay_out = P[oa_i].y
    ay_in = P[ia_i].y
    ia_x = P[ia_i].x

    w = 224.0
    tip_y = 824.0
    inn_x = ox - w
    tip_x = ox - 0.50 * w
    out_y = 934.0
    inn_y = 886.0
    n2_x = ox - 0.90 * w
    n2_y = 922.0

    rx_out = ox - tip_x
    rx_in = tip_x - inn_x
    ry_bot_out = out_y - tip_y
    ry_bot_in = inn_y - tip_y

    P[oa_i + 1:ia_i] = [
        Point(P[oa_i].x + 0.62 * (ox - P[oa_i].x), ay_out),
        Point(ox, out_y + 0.55 * (ay_out - out_y)),
        Point(ox, out_y, "curve", True),
        Point(ox, out_y - 0.56 * ry_bot_out),
        Point(tip_x + 0.56 * rx_out, tip_y),
        Point(tip_x, tip_y, "curve", True),
        Point(tip_x - 0.56 * rx_in, tip_y),
        Point(inn_x, tip_y + 0.56 * ry_bot_in),
        Point(inn_x, inn_y, "curve", True),
        Point(inn_x, inn_y + 0.45 * (n2_y - inn_y)),
        Point(n2_x, n2_y - 0.45 * (n2_y - inn_y)),
        Point(n2_x, n2_y, "curve", True),
        Point(n2_x, n2_y + 0.60 * (ay_in - n2_y)),
        Point(ia_x + 0.65 * (n2_x - ia_x), ay_in),
    ]
    return True


def finish(font, regular, names=None):
    """Round ball terminals of font's glyphs in place against regular; return changed names."""
    changed = []
    targets = names if names is not None else BALL_GLYPHS
    for name in targets:
        if name not in font or name not in regular:
            continue
        bg, rg = font[name], regular[name]
        if len(bg.contours) != len(rg.contours):
            continue
        hit = False
        for bc, rc in zip(bg.contours, rg.contours):
            Pr = rc.points
            balls = find_balls(Pr, *BALL_LIMITS.get(name, (260, 270)))
            if not balls:
                continue
            for r_idxs, step, _sx, sy in balls:
                Pb = bc.points
                b_idxs, extra = _match_bold_ball(Pb, Pr, r_idxs, step)
                if b_idxs is None:
                    continue
                if extra:
                    if step != 1:
                        continue
                    n2_i, ia_i = b_idxs[5], b_idxs[6]
                    del Pb[n2_i + 2:ia_i - 1]
                    b_idxs = [i - 3 if i > n2_i else i for i in b_idxs]
                nb, nr = len(Pb), len(Pr)
                r_oa, r_out, r_tip, r_inn, _r_n1, r_n2, r_ia = [Pr[i] for i in r_idxs]
                b_oa, b_out, b_tip, b_inn, _b_n1, b_n2, b_ia = [Pb[i] for i in b_idxs]

                w_reg = abs(r_inn.x - r_out.x)
                h_reg = abs(r_n2.y - r_tip.y)
                w_pre = abs(b_inn.x - b_out.x)
                h_pre = abs(b_n2.y - b_tip.y)
                if name in BALL_TARGET:
                    w_new, h_new = BALL_TARGET[name]
                else:
                    dw = w_pre - w_reg
                    w_new = w_reg + WIDTH_SHARE * dw
                    h_new = h_reg + HEIGHT_SHARE * dw
                dh = h_new - h_pre

                ox, ay_out, ay_in = b_out.x, b_oa.y, b_ia.y
                arch_gap = abs(ay_in - b_n2.y)
                up = min(0.35 * dh, 0.15 * arch_gap) if dh > 0 else 0.0
                down = dh - up
                ty_new = b_tip.y - sy * down
                n2y_new = b_n2.y + sy * up
                h_actual = abs(n2y_new - ty_new)

                kx = w_new / w_reg
                ky = h_actual / h_reg
                for off in range(13):
                    ri = (r_idxs[1] + off * step) % nr
                    bi = (b_idxs[1] + off * step) % nb
                    Pb[bi].x = ox + (Pr[ri].x - r_out.x) * kx
                    Pb[bi].y = ty_new + (Pr[ri].y - r_tip.y) * ky
                    if Pr[ri].type:
                        Pb[bi].smooth = True

                n1_i = b_idxs[4]
                s_in = math.hypot(Pb[n1_i].x - b_inn.x, Pb[n1_i].y - b_inn.y)
                s_out = math.hypot(b_n2.x - Pb[n1_i].x, b_n2.y - Pb[n1_i].y)
                # derive.HOOK_SRC scales f and uni0237 into small-cap hooks; keep n1 handles
                # long enough that integer rounding after scaling stays under 2 deg smooth
                min_h = min(38.0, 0.56 * min(s_in, s_out)) if name in ("f", "uni0237") else 0.0
                _align_collinear(Pb[(n1_i - step) % nb], Pb[n1_i], Pb[(n1_i + step) % nb], min_len=min_h)

                r_h_out_in = Pr[(r_idxs[1] - step) % nr]
                b_h_oa = Pb[(b_idxs[0] + step) % nb]
                b_h_out_in = Pb[(b_idxs[1] - step) % nb]
                t_out_y = (r_h_out_in.y - r_out.y) / (r_oa.y - r_out.y)
                b_h_out_in.x = ox
                b_h_out_in.y = b_out.y + (ay_out - b_out.y) * t_out_y
                b_h_oa.y = ay_out

                r_h_n2_out = Pr[(r_idxs[5] + step) % nr]
                r_h_ia_in = Pr[(r_idxs[6] - step) % nr]
                b_h_n2_out = Pb[(b_idxs[5] + step) % nb]
                b_h_ia_in = Pb[(b_idxs[6] - step) % nb]
                t_n2_y = (r_h_n2_out.y - r_n2.y) / (r_ia.y - r_n2.y)
                t_ia_x = (r_h_ia_in.x - r_ia.x) / (r_n2.x - r_ia.x)
                b_h_n2_out.x = b_n2.x
                b_h_n2_out.y = b_n2.y + (ay_in - b_n2.y) * t_n2_y
                b_h_ia_in.y = ay_in
                b_h_ia_in.x = b_ia.x + (b_n2.x - b_ia.x) * t_ia_x
                hit = True
        if hit:
            changed.append(name)
    if (names is None or "upsilon.sc" in names) and _round_upsilon_sc(font):
        changed.append("upsilon.sc")
    return changed
