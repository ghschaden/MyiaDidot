"""The Italic ƥ: p's stem rising at full weight into the retroflex hook turned
upside down (2026-12-13), thinning steadily on the outside into the turn,
the ball hanging beside it."""

import ufoLib2
from conftest import SOURCES
from derive import stems_at
from italic_geometry import upright


def test_italic_p_hook_rises_at_full_weight_and_thins_steadily():
    font = upright(ufoLib2.Font.open(SOURCES / "MyiaDidot-Italic.ufo"))
    p = stems_at(font, "p", 450)[0]
    low, high = stems_at(font, "uni01A5", 450)[0], stems_at(font, "uni01A5", 900)[0]
    # the stem straight and as heavy as p's from the bowl up to the hook
    assert abs((high[1] - high[0]) - (p[1] - p[0])) < 4
    assert abs(high[0] - low[0]) < 4
    # thinning steadily into the turn, the ball beside it
    widths = []
    for y in (1000, 1100, 1150, 1200, 1250):
        runs = stems_at(font, "uni01A5", y)
        assert len(runs) == 2, y
        widths.append(runs[0][1] - runs[0][0])
    assert all(a > b for a, b in zip(widths, widths[1:])), widths
