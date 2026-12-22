"""Two of the Italic's zone lines mended by hand (the designer, 2026-12-15,
TODO 6; proofs/2026-12/review-candidates-italic-zone-2026-12-15.pdf):

- ʋ.sc: the left serif's top at 1044 (4 over the small-cap height, its zone
  line) put on 1040; the right arm's curl, which stopped at 987, run up
  along its stem's slope (0.2754) to the same 1040, as the Bold Italic's
  drawn ʋ.sc has it; the advance widened by the curl's move right.
- ћ: the stem's edges above the bar put on their lines below it (the right
  edge 4.2 off, stem_lines offset at 449,808; the left a short line at 0.18
  against the stem's 0.2748, 8 off at the bar's top).

    python scripts/mend_6_italic_zone.py ITALIC_UFO
Then mark both drawn (scripts/drawn.py) and make normalize.
"""
import sys

import ufoLib2

font = ufoLib2.Font.open(sys.argv[1])


def moved(glyph, moves):
    pts = {(p.x, p.y): p for c in glyph.contours for p in c.points}
    missing = [k for k in moves if k not in pts]
    assert not missing, f"{glyph.name} is not as measured: {missing}"
    for k, (x, y) in moves.items():
        pts[k].x, pts[k].y = x, y


# ʋ.sc
g = font["uni028B.sc"]
c = g.contours[0]
xy = [(p.x, p.y) for p in c.points]
i, j = xy.index((1014, 859)), xy.index((1077, 864))
assert j > i and g.width == 1164, "ʋ.sc is not as measured"
DY = 1040 - 987  # the curl's top to the serif's
DX = round(DY * (1014 - 854) / (859 - 278))
for p in c.points[i:j + 1]:
    p.x, p.y = p.x + DX, p.y + DY
moved(g, {(184, 1044): (183, 1040), (647, 1044): (646, 1040)})
g.width += DX

# ћ
k = 0.2748  # the left edge below the bar: (84,0) -> (306,808)
r = 0.2694  # the right edge below the bar: (331,370) -> (449,808)
moved(font["uni045B"], {
    (329, 863): (round(306 + 55 * k), 863),
    (338, 912): (round(306 + 104 * k), 912),
    (347, 961): (round(306 + 104 * k) + 14, 961),  # in line with the edge's last line (14 across 49 up), not bending back
    (468, 863): (round(449 + 55 * r), 863),
    (502, 991): (round(449 + 183 * r), 991),
    (592, 1330): (round(449 + 522 * r), 1330),
})
font.save()
print("ʋ.sc and ћ mended; ʋ.sc advance", g.width)
