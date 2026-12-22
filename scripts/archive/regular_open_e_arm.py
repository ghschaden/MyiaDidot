#!/usr/bin/env python3
"""RECORD, not part of the build: run once (2026-12-08), what it drew is kept
in the Regular; no generator, Makefile target or test calls it. Do not run
it again on sources/ (it would redo what may since have been edited by hand).

ɛ (U+025B) of the Regular: the middle arm shortened and its inner curve
mended (the designer, 2026-12-08, on the candidates of the session's
sheets). Before, the arm ran out to x 660 as a long wedge cut slantwise;
a step showed where the upper bowl's inside runs into its top edge (radius
about 330 on one side of the node (450,500), about 650 on the other).

Now the arm ends at x 530 (top 487, bottom 450 at x 521: 37 thick, the cut
as slanted as before). The handle on the bowl's inside is lengthened from
102 to 130 (the curve moves 6.4 units at most), and the arm's top edge
leaves the node with the curvature the bowl arrives with (0.0019 on both
sides, was 0.0030 against 0.0015): no step. The lower edge keeps the node
(500,452) and its horizontal tangent.

Greek ε keeps its arm; ɜ and ɞ are made from this ɛ (data_regular.RECIPES).

    python scripts/regular_open_e_arm.py UFO
"""

import sys

import ufoLib2

# point index in the contour: new (x, y); the types and smooth marks stay
NEW = {26: (323, 525), 28: (475, 495), 29: (520, 488), 30: (530, 487),
       31: (521, 450), 32: (514, 451), 33: (506, 452)}
OLD = {26: (350, 520), 28: (520, 486), 29: (600, 482), 30: (660, 476),
       31: (650, 438), 32: (600, 444), 33: (540, 452)}

if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1])
    points = font["uni025B"].contours[0].points
    for i, old in OLD.items():
        if (points[i].x, points[i].y) != old:
            raise SystemExit(f"uni025B point {i} is not at {old}: not the glyph this was made for")
    for i, (x, y) in NEW.items():
        points[i].x, points[i].y = int(x), int(y)
    font.save()
    print("uni025B: arm shortened to x 530, inner curve mended")
