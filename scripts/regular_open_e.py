#!/usr/bin/env python3
"""RECORD, not part of the build: run once (2026-12-06), what it drew is kept
in the Regular; no generator, Makefile target or test calls it. Kept to show
how the glyph was made; do not run it again on sources/ (it would redo what
may since have been edited by hand).

Ɛ (U+0190, uni0190) of the Regular drawn onto clean nodes, approved by the
designer on proofs/2026-12/open-e-2026-12-06.pdf (candidate B). Before, it
was derive.enlarge of Greek ε (data_regular.RECIPES): ε's horizontal stress
scaled up, its upper-left side thinned to 9 units under 214-224 unit
horizontals, and the Bold emboldened that (a stray contour at the tail).

Now two bowls with Didot vertical stress and C's own terminals, as the
Italic's Ɛ has them: the top flag of C (moved in by 250, its foot at 1140
for the smaller bowl) and the bottom beak of C (moved in by 180, its top
at 363); the waist a single corner outside and the middle arm's tip inside,
from the lining three mirrored. Left sides 190 (upper) and 204 (lower)
against C's 196-201 at the same heights, hairlines 52-68, advance 1266
(C 1446), overshoots C's (-28, 1462).

    python scripts/regular_open_e.py UFO
"""

import sys

import ufoLib2

DRAWN = "org.myiadidot.builtFrom"  # dropped: no longer built by a recipe

# C's order and direction; '*' smooth on-curve, '#' corner, else off-curve
OUTLINE = """
190,1124* 190,1310 375,1462 600,1462* 720,1462 790,1435 844,1415* 884,1400 905,1393 938,1393*
983,1393 1000,1423 1020,1462# 1064,1462# 1064,1140# 1020,1140# 1002,1205 980,1258 935,1310*
890,1365 790,1410 600,1410* 472,1410 380,1247 380,1129* 380,972 445,846 583,802*
643,783 716,767 782,754# 770,705# 698,722 618,740 579,740* 431,740 330,618 330,410*
330,198 440,24 634,24* 836,24 925,99 977,158* 1038,226 1067,287 1090,363# 1134,363#
1134,-28# 1090,-28# 1070,11 1053,41 1008,41* 975,41 954,34 914,19* 851,-4 761,-28 634,-28*
360,-28 126,170 126,400* 126,600 266,739 462,780# 326,843 190,932
"""
WIDTH = 1266


def parse(text):
    pts = []
    for tok in text.split():
        mark = tok[-1] if tok[-1] in "*#" else ""
        x, y = (int(v) for v in tok.rstrip("*#").split(","))
        pts.append((x, y, mark))
    return pts


def install(glyph, pts, width):
    glyph.clearContours()
    pen = glyph.getPointPen()
    pen.beginPath()
    for x, y, mark in pts:
        pen.addPoint((x, y), segmentType="curve" if mark else None, smooth=mark == "*")
    pen.endPath()
    points = glyph.contours[0].points
    for i, p in enumerate(points):
        if p.type and points[i - 1].type:  # between two on-curve points: a line
            p.type = "line"
    glyph.width = width
    glyph.lib.pop(DRAWN, None)


if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1])
    install(font["uni0190"], parse(OUTLINE), WIDTH)
    font.save()
