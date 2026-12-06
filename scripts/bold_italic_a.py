#!/usr/bin/env python3
"""RECORD, not part of the build: run once (2026-12-06), what it drew is kept
in the Bold Italic (marked drawn); no generator, Makefile target or test
calls it. Kept to show how the glyph was made; do not run it again on
sources/ (it would redo what may since have been edited by hand).

The Bold Italic a with its bowl built on the Bold Italic o, the right side
(stem, flag, exit and crotch) kept, as the designer asked (2026-12-06;
approved on proofs/2026-12/bi-a-2026-12-06.pdf). Before, the counter was
pinched to a point at its lower left, with an extra node at its upper left.

How: o's counter as it is, and o's outer left half from its top extreme
(623,884) round to its bottom extreme (422,-15); two new joins, the top
shoulder into the stem's notch (802,752) and the crotch (658,186) down to
o's bottom. That outline, approved, was then refitted onto o's nodes
without its extra ones (o's 261,8 and 499,49 gone): the counter one cubic
between each two of its four axial extremes, the outer left two cubics
from the bottom over the leftmost point to the top, each held within 3.4
units of the approved outline. Node economy: 5 nodes off extremes
before (the old a), 6 with o's nodes, 1 now (858,166, the stem's, kept);
20 -> 18 nodes. Advance 1165 as before.

    python scripts/bold_italic_a.py UFO
"""

import sys

import ufoLib2

# '*' smooth on-curve, '#' corner, else off-curve
OUTER = """
422,-15* 90,-15 60,240 60,339* 60,613 312,884 623,884* 713,884 770,836 802,752#
833,861# 1052,861# 882,252* 877,234 861,177 858,166* 852,144 843,112 843,71* 843,55
845,51 856,51* 944,51 1035,298 1057,360# 1109,345# 1063,217 981,-15 805,-15* 671,-15
649,73 658,186# 608,106 562,-15
"""
COUNTER = """
307,184* 307,103 336,28 422,28* 638,28 729,562 729,678* 729,744 712,832 616,832*
401,832 307,325
"""


def parse(text):
    pts = []
    for tok in text.split():
        mark = tok[-1] if tok[-1] in "*#" else ""
        x, y = (int(v) for v in tok.rstrip("*#").split(","))
        pts.append((x, y, mark))
    return pts


def install(glyph, contours):
    glyph.clearContours()
    pen = glyph.getPointPen()
    for pts in contours:
        pen.beginPath()
        for x, y, mark in pts:
            pen.addPoint((x, y), segmentType="curve" if mark else None, smooth=mark == "*")
        pen.endPath()
    for contour in glyph.contours:
        points = contour.points
        for i, p in enumerate(points):
            if p.type and points[i - 1].type:  # between two on-curve points: a line
                p.type = "line"


if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1])
    install(font["a"], [parse(OUTER), parse(COUNTER)])
    font.save()
