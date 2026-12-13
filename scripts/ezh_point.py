"""ʒ and kin: the diagonal's foot ends in a point, as in the Bold (2026-12-13).

derive.ezh left two nicks where the diagonal of z/Z meets the bowl hung from
the figure 3: a little lozenge at the diagonal's foot on the outer side (the
foot stood out past the tongue's point) and a notch on the other side. The
designer: the Regular follows the Bold, which has a point and a clean edge.
The glyphs are kept (reviewed), so derive does not redraw them; this script
mends them once in the Regular, on exact point sequences (it stops on a glyph
that does not hold the expected sequence, so a second run does nothing).

  tip   the lozenge's points go; the tongue's tip moves onto the line of the
        diagonal's edge (the same y)
  edge  the notch's points go; the bowl's start moves onto the line of the
        diagonal's other edge (the same y), its handle as long as before

    python scripts/ezh_point.py [UFO]     (default sources/MyiaDidot-Regular.ufo)
"""

import sys
from pathlib import Path

import ufoLib2
from ufoLib2.objects import Point

# glyph: [(old coordinates, new points)]; a new point is (x, y, k): it takes
# its type and smooth flag from the old point k of the sequence
SEQ = {
    "uni0292": [
        ([(451, 390), (430, 442), (447, 444), (463, 448), (478, 451)], [(442, 390, 0)]),
        ([(721, 540), (685, 481), (719, 461), (885, 423)], [(675, 461, 2), (841, 423, 3)]),
    ],
    "uni026E": [
        ([(558, 390), (537, 442), (554, 444), (570, 448), (585, 451)], [(549, 390, 0)]),
        ([(828, 540), (792, 481), (826, 461), (992, 423)], [(782, 461, 2), (948, 423, 3)]),
    ],
    "uni01B7": [
        ([(517, 618), (515, 670), (528, 673), (544, 676), (545, 680)], [(510, 618, 0)]),
        ([(801, 711), (855, 699), (864, 689), (1094, 649)], [(788, 689, 2), (1018, 649, 3)]),
    ],
    "uni0292.sc": [
        ([(361, 443), (359, 488), (368, 491), (381, 493), (382, 494)], [(354, 443, 0)]),
        ([(603, 517), (627, 510), (634, 503), (802, 474)], [(587, 503, 2), (755, 474, 3)]),
    ],
    # the mirrored ones run the other way round
    "uni01B9": [
        ([(592, 451), (607, 448), (623, 444), (640, 442), (619, 390)], [(628, 390, 4)]),
        ([(185, 423), (351, 461), (385, 481), (349, 540)], [(229, 423, 0), (395, 461, 1)]),
    ],
    "uni01B8": [
        ([(815, 680), (816, 676), (832, 673), (845, 670), (843, 618)], [(851, 618, 4)]),
        ([(266, 649), (496, 689), (505, 699), (559, 711), (523, 771)], [(342, 649, 0), (572, 689, 1)]),
    ],
}


def main(path):
    font = ufoLib2.Font.open(path)
    for name, edits in SEQ.items():
        for old, new in edits:
            for contour in font[name].contours:
                pts = contour.points
                at = next((i for i in range(len(pts) - len(old) + 1)
                           if [(int(p.x), int(p.y)) for p in pts[i:i + len(old)]] == old), None)
                if at is not None:
                    break
            else:
                print(f"{name}: {old[0]} sequence not found (already mended?)")
                continue
            was = pts[at:at + len(old)]
            pts[at:at + len(old)] = [Point(x, y, type=was[k].type, smooth=was[k].smooth) for x, y, k in new]
            print(f"{name}: {len(old)} points -> {len(new)}")
    font.save()


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("sources/MyiaDidot-Regular.ufo"))
