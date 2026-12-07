"""The Regular's ɝ (U+025D): the hook's join smooth (the designer,
2026-12-07, on the Bold's review sheet of the quality list's step lines).

    python scripts/regular_rhotic_join.py UFO

The hook's lower edge came down to 666,625 and ran left to 632,633 on the
stem's right edge, a short ledge (34 aside) before the stem went on
down. Made one curve: the edge's last handle set above the stem's edge
line and the curve ended on that line (632,612), upright, where the stem's
next handle (632,569) leaves it: the three nodes 666,625 632,633 632,632
become one smooth node. Run once on the Regular, then make normalize; the
Bold follows in make generate. Plain ints for the points.
"""
import sys

import ufoLib2

GLYPH = "uni025D"
OLD = [(666, 625), (632, 633), (632, 632)]
NEW = (632, 612)
HANDLE = (632, 672)  # the edge's second handle, straight above the end


def mend(font):
    glyph = font[GLYPH]
    for contour in glyph.contours:
        pts = contour.points
        n = len(pts)
        for i in range(n):
            if [(int(pts[(i + k) % n].x), int(pts[(i + k) % n].y)) for k in range(3)] == OLD:
                prev = pts[i - 1]
                if prev.type is not None:
                    return False  # the handle before the end is an off point
                a = pts[i]
                prev.x, prev.y = HANDLE
                a.x, a.y = NEW
                a.type = "curve"
                a.smooth = True
                for j in sorted({(i + 1) % n, (i + 2) % n}, reverse=True):
                    del contour.points[j]
                return True
    return False


if __name__ == "__main__":
    font = ufoLib2.Font.open(sys.argv[1])
    ok = mend(font)
    print("mended" if ok else "pattern not found")
    if ok:
        font.save()
