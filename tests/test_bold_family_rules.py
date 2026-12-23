"""Phase 7 Bold family rules: vaulted G2 inner arches (stem_handles) and
round ball terminals (bold_balls)."""

import sys
from copy import deepcopy

import ufoLib2
from conftest import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import bold_balls  # noqa: E402
import checks  # noqa: E402
import curvature  # noqa: E402
import stem_handles  # noqa: E402


def test_bold_arch_family_has_no_curvature_jumps_or_dents():
    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    for name in ("n", "m", "h", "u", "r", "upsilon.sc"):
        g = bold[name]
        assert not stem_handles.faults(g), f"{name} still has stem handle faults"
        assert not curvature.jumps(g), f"{name} has curvature jump: {curvature.jumps(g)}"
        assert not checks.construction(g), f"{name} has construction finding: {checks.construction(g)}"
    # Idempotence on final Bold outlines
    copy = deepcopy(bold)
    assert stem_handles.fair(copy, names=["n", "m", "h", "u", "r", "upsilon.sc"]) == []


def test_bold_ball_family_is_round_and_clean():
    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    for name in ("c", "f", "longs", "uni0283", "r", "y", "uni0237", "J"):
        assert not checks.construction(bold[name]), f"{name}: {checks.construction(bold[name])}"
        P = bold[name].contours[0].points
        balls = bold_balls.find_balls(P, max_w=340, max_h=320)  # J 318x302 (Batch 2)
        assert balls, f"{name}: rounded ball landmarks not found"
        for idxs, _step, _sx, _sy in balls:
            w = abs(P[idxs[3]].x - P[idxs[1]].x)
            h = abs(P[idxs[5]].y - P[idxs[2]].y)
            assert 0.90 <= w / h <= 1.25, f"{name}: ball w/h={w / h:.2f} out of round range"
    # n, f, longs, uni0283 are generated cleanly without drawn marks
    for name in ("n", "f", "longs", "uni0283"):
        assert "org.myiadidot.drawn" not in bold[name].lib
    # upsilon.sc ball cleared of extreme and curvature jump
    assert not checks.construction(bold["upsilon.sc"])
    assert not curvature.jumps(bold["upsilon.sc"])


def test_bold_batch3_cyrillic_balls_round():
    """Batch 3 (2026-12-06): ж к's arms, ц щ's tails round (were 1.57-1.61
    wide to high); л љ's hook at 1.32 against its Regular's own 1.21. The
    tails with a ball are Theano's, kept as the hist forms since 2026-12-16
    (scripts/tse_spur.py); җ қ keep their arms' balls."""
    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    limits = {"uni0436": 1.25, "uni043A": 1.25, "uni0446.hist": 1.25, "uni0449.hist": 1.25,
              "uni0497": 1.25, "uni049B": 1.25, "uni043B": 1.40, "uni0459": 1.40}
    for name, top in limits.items():
        P = bold[name].contours[0].points
        balls = bold_balls.find_balls(P, max_w=340, max_h=320)  # л љ 265 wide
        assert balls, f"{name}: ball landmarks not found"
        for idxs, _step, _sx, _sy in balls:
            w = abs(P[idxs[3]].x - P[idxs[1]].x)
            h = abs(P[idxs[5]].y - P[idxs[2]].y)
            assert 1.0 <= w / h <= top, f"{name}: ball w/h={w / h:.2f}"


def test_bold_batch4_capital_and_figure_balls_round():
    """Batch 4 (2026-12-06): the Cyrillic capitals' balls (were 1.48-1.56
    wide to high) at 1.17-1.25, the figures' (were 1.23-1.31) at 0.96-1.04,
    both of 3's balls alike. Ц Щ's tail ball is in their hist forms since
    2026-12-16 (scripts/tse_spur.py), and Җ Қ keep only their arms' balls."""
    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    expect = {"uni0416": (2, 1.0, 1.30), "uni041A": (1, 1.0, 1.30), "uni041B": (1, 1.0, 1.30),
              "uni0409": (1, 1.0, 1.30), "uni0426.hist": (1, 1.0, 1.30), "uni0429.hist": (1, 1.0, 1.30),
              "uni0496": (2, 1.0, 1.30), "uni049A": (1, 1.0, 1.30),
              "three": (2, 0.90, 1.10), "five": (1, 0.90, 1.10), "six": (1, 0.90, 1.10),
              "nine": (1, 0.90, 1.10)}
    for name, (count, low, top) in expect.items():
        P = bold[name].contours[0].points
        balls = bold_balls.find_balls(P, max_w=400, max_h=400, min_neck=0.4)  # 3's lower 329 x 334
        assert len(balls) == count, f"{name}: {len(balls)} balls found, {count} expected"
        for idxs, _step, _sx, _sy in balls:
            w = abs(P[idxs[3]].x - P[idxs[1]].x)
            h = abs(P[idxs[5]].y - P[idxs[2]].y)
            assert low <= w / h <= top, f"{name}: ball w/h={w / h:.2f}"


def test_bold_batch1_serif_gaps_and_lowercase_clean():
    import derive
    import make_bold

    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    # k: B1 keep_gaps runs before rounder, keeping bottom serifs parted (1 contour, 27 points)
    assert len(bold["k"].contours) == 1
    assert len(bold["k"].contours[0].points) == 27
    # x: top serif gap opened cleanly (shifted V gap, >= 65 u)
    xp = make_bold._simple_path(bold["x"])
    assert make_bold._gap_near(xp, 635, 878, 80) >= 65
    # Cyrillic ч, ш, щ: top serifs parted (2 runs on ч, 3 on ш/щ, every gap >= 40 u)
    for gn, expected_runs in (("uni0447", 2), ("uni0448", 3), ("uni0449", 3)):
        runs = derive.stems_at(bold, gn, 878)
        assert len(runs) == expected_runs, f"{gn}: expected {expected_runs} top serif runs, got {runs}"
        for i in range(len(runs) - 1):
            assert runs[i + 1][0] - runs[i][1] >= 40, f"{gn}: top gap {i} too narrow"
    # c, t, z, y: drawn Batch 1 letters clean; t right stem straight (x=455 before its side, 2026-12-23) above and below crossbar
    for gn in ("c", "t", "z", "y"):
        assert not checks.construction(bold[gn]), f"{gn}: {checks.construction(bold[gn])}"
        assert not curvature.jumps(bold[gn]), f"{gn}: {curvature.jumps(bold[gn])}"
    tp = bold["t"].contours[0].points
    assert round(tp[12].x) == round(tp[15].x) == 455 + make_bold.BOLD_LOWER_SIDES["t"][0]



def test_bold_batch2_flags_at_regular_weight():
    """bold_flags: every flag of the upright Bold within GAIN of the Regular's
    tip (nothing left for the rule to do), E T Z C G S among them; J's ball
    at its Batch 2 target."""
    import bold_flags

    regular = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Regular.ufo")
    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    # left by later steps, each following its own base: г.loclBGR is the
    # drawn s mirrored (its flags 56/57, the designer's), as ƨ (uni01A8, 2026-12-21), ᵴ (uni1D74) is the
    # drawn s with a midtilde (same 56/57 flags, T12 2026-12-12), threeoldstyle is
    # made again by oldstyle_figures (tip 128 -> 69, 1.6 of the Regular's)
    # Қ Җ қ: the tail's flat top at the serif's height, square into its
    # corner (derive.tail_step, the designer 2026-12-17: "tails look
    # right"), read as a flag; longer than the Regular's as the Bold's tail
    # ends where its foot serif's flared end does
    left = {row[0] for row in bold_flags.plan(bold, regular)}
    assert left <= {"uni0433.loclBGR", "uni01A8", "threeoldstyle", "uni1D74", "uni049A", "uni0496", "uni049B"}, sorted(left)
    for name in ("C", "E", "F", "G", "L", "S", "T", "Z"):
        P, R = bold[name].contours[0].points, regular[name].contours[0].points
        flags = bold_flags.find_flags(P)
        assert flags, f"{name}: no flag found"
        for a, b, _idxs, _j in flags:
            tip_r, tip_b = abs(R[a].x - R[b].x), abs(P[a].x - P[b].x)
            assert tip_b <= round(tip_r * bold_flags.GAIN) + 1, f"{name}: tip {tip_b} against {tip_r}"
        assert not checks.construction(bold[name]), f"{name}: {checks.construction(bold[name])}"
    P = bold["J"].contours[0].points
    (idxs, _step, _sx, _sy), = bold_balls.find_balls(P, max_w=340, max_h=320)
    w = abs(P[idxs[3]].x - P[idxs[1]].x)
    h = abs(P[idxs[5]].y - P[idxs[2]].y)
    assert abs(w - 318) <= 3 and abs(h - 302) <= 3, f"J ball {w}x{h}"


def test_bold_quarters_keep_their_handles_inside():
    """Phase 7's long tail (2026-12-06, quarter_handles): no quarter's handle
    past its other node in the Bold (109 in 71 glyphs before: Ѵ's loop, ƒ's
    notch, the horns' lip, л.sc's beak); drawn glyphs are read by hand."""
    import quarter_handles

    bold = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    found = {g.name: quarter_handles.faults(g) for g in bold
             if "org.myiadidot.drawn" not in g.lib and quarter_handles.faults(g)}
    assert not found, found
    regular = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Regular.ufo")
    wobbling = {name for name, *_ in checks.wobbles(bold, regular)}
    assert not {"florin", "horn", "Horn"} & wobbling
    # idempotent but for the drawn glyphs, which the pass leaves to style_write
    assert quarter_handles.fair(deepcopy(bold)) == [n for n in sorted(bold.keys())
                                                     if "org.myiadidot.drawn" in bold[n].lib
                                                     and quarter_handles.faults(bold[n])]
