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
        balls = bold_balls.find_balls(P, max_w=320, max_h=300)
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
