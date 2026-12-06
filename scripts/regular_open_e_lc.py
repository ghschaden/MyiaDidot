#!/usr/bin/env python3
"""RECORD, not part of the build: run once (2026-12-06), what it drew is kept
in the Regular; no generator, Makefile target or test calls it. Kept to show
how the glyph was made; do not run it again on sources/ (it would redo what
may since have been edited by hand).

ɛ (U+025B, uni025B) of the Regular drawn on c, as Ɛ on C
(scripts/regular_open_e.py), approved by the designer for the Regular and
the Bold on proofs/2026-12/open-e-lc-2026-12-06.pdf (the second candidate,
broader than the first and its upper bowl larger against the lower). Before,
it was an alias of Greek ε (data_regular.RECIPES): ε's horizontal stress,
a 30-unit waist and a 48-unit upper-left side. The italics keep theirs, the
alias of their ε (data_italic.ITALIC_RECIPES).

Now two bowls with vertical stress and c's own terminals: c's ball, at 1.1,
ending the upper bowl, c's beak the lower (its top at 225); the waist a
single outer corner (290,468), a short middle arm inside. Upper bowl 432
tall against the lower's 484; left sides 170 (upper) and 184 (lower, c's),
hairlines 48 (c's), overshoots c's (-16, 900), advance 772 -> 848 (c 904,
ε 808). Its anchors the Latin set (ANCHORS), no longer the alias's
GreekTop.

    python scripts/regular_open_e_lc.py UFO
"""

import sys

import ufoLib2

# c's order and direction; '*' smooth on-curve, '#' corner, else off-curve
OUTLINE = """
120,680* 120,815 265,900 500,900* 679,900 761,771 761,691* 761,639 732,585 667,585*
624,585 595,612 595,648* 595,667 601,692 607,709* 613,726 618,755 618,770*
618,806 586,852 492,852* 400,852 290,790 290,680* 290,580 350,520 450,500*
520,486 600,482 660,476# 650,438# 600,444 540,452 500,452* 360,452 260,370 260,235*
260,100 360,32 515,32* 665,32 718,140 720,225# 772,225# 770,100 712,-16 500,-16*
250,-16 76,110 76,235* 76,360 170,440 290,468# 190,515 120,580
"""
WIDTH = 848
# the Latin lowercase set (docs/claude/glyphs.md), placed as c's and e's:
# Top just inside the top extreme (500), Bottom on the bottom one; the
# alias's GreekTop goes with ε's shape
ANCHORS = {"Top": (480, 1000), "Acute": (480, 980), "Grave": (480, 980), "Dotaccent": (480, 1020),
           "Bottom": (500, 0), "DotBelow": (500, -20)}


def parse(text):
    pts = []
    for tok in text.split():
        mark = tok[-1] if tok[-1] in "*#" else ""
        x, y = (int(v) for v in tok.rstrip("*#").split(","))
        pts.append((x, y, mark))
    return pts


def install(glyph, pts, width):
    glyph.clearComponents()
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
    glyph.clearAnchors()
    for name, (x, y) in ANCHORS.items():
        glyph.appendAnchor({"name": name, "x": x, "y": y})


if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1])
    install(font["uni025B"], parse(OUTLINE), WIDTH)
    font.save()
