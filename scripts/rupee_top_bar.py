"""₹ redrawn (the designer, 2026-12-15): a straight top bar parallel to the middle
one, the bowl hanging from it, as in every reference (Charis, Libertinus, EB
Garamond, Libre Bodoni), as thick as the middle bar (64; 2026-12-15); and an R-like leg instead of the straight diagonal:
it hangs from the bowl's lower hairline, turns down into a stem of R's leg
width (208) and ends in R's tail (R's leg points shifted -276), on the
baseline instead of 55 below it. The lower hairline starts at 150 with the bars,
the three left ends on one line as in the references, all three strokes 64
thick (the hairline lowered to 576). The bowl and the
middle bar are kept otherwise.

    .venv/bin/python -I scripts/rupee_top_bar.py sources/MyiaDidot-Regular.ufo
"""
import sys

import ufoLib2

L, C, Q = "line", "curve", None  # point types; Q = off-curve
# (x, y, type, smooth), in the stored contour's direction
POINTS = [
    (150, 640, L, False), (666, 640, L, True),
    (841, 640, Q, False), (886, 782, Q, False), (886, 980, C, False),
    (150, 980, L, False), (150, 1044, L, False), (883, 1044, L, False),
    (873, 1160, Q, False), (829, 1290, Q, False), (704, 1354, C, True),
    (680, 1366, Q, False), (650, 1370, Q, False), (620, 1370, C, True),
    # the top bar, full width and as thick (64) as the middle bar
    (150, 1370, L, False), (150, 1434, L, False), (1180, 1434, L, False),
    (1180, 1370, L, False), (855, 1370, L, False),
    (879, 1358, Q, False), (901, 1345, Q, False), (920, 1330, C, True),
    (1022, 1251, Q, False), (1084, 1157, Q, False), (1104, 1044, C, False),
    (1180, 1044, L, False), (1180, 980, L, False), (1110, 980, L, False), (1110, 966, L, True),
    (1110, 718, Q, False), (870, 576, Q, False),
    # the leg: from the hairline's underside (the bowl's curve runs into it:
    # a flat piece between them tilted 2 degrees in the Bold) down into R's stem and tail
    (600, 576, C, False),
    (760, 548, Q, False), (900, 440, Q, False), (900, 300, C, True),
    (900, 236, L, True),
    (900, 96, Q, False), (942, 44, Q, False), (1051, 44, C, True),
    (1092, 44, Q, False), (1135, 54, Q, False), (1170, 67, C, False),
    (1182, 17, L, False),
    (1112, -6, Q, False), (1054, -16, Q, False), (973, -16, C, True),
    (856, -16, Q, False), (692, 32, Q, False), (692, 235, C, True),
    (692, 330, L, True),
    (692, 470, Q, False), (560, 576, Q, False), (400, 576, C, True),
    (150, 576, L, False),
]


def main(path):
    font = ufoLib2.Font.open(path)
    g = font["uni20B9"]
    g.clearContours()
    pen = g.getPointPen()
    pen.beginPath()
    for x, y, t, smooth in POINTS:
        pen.addPoint((x, y), segmentType=t, smooth=smooth)
    pen.endPath()
    font.save()
    print(f"{path}: uni20B9 redrawn, {len(POINTS)} points")


if __name__ == "__main__":
    main(sys.argv[1])
