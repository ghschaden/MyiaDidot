"""The Bold Italic's ᵱ: the stem's right edge below the centred tilde (the
designer, 2026-12-15, TODO 6) put back on its line. The union of the tilde
and p's descender left the edge's upper node at 298,-289, a unit off p's
own edge line (393,80 -> 282,-355, 0.2552: 298.8 there), so the short line
below it ran at 0.242 against the line above's 0.253, 2.8 off at the tilde
(stem_lines offset); the node put on p's line, 299.

    python scripts/mend_6_bi_p_tilde.py BOLD_ITALIC_UFO
Then mark it drawn (scripts/drawn.py) and make normalize.
"""
import sys

import ufoLib2

font = ufoLib2.Font.open(sys.argv[1])
pts = {(p.x, p.y): p for c in font["uni1D71"].contours for p in c.points}
assert (298, -289) in pts and (282, -355) in pts and pts[(298, -289)].type, "the Bold Italic's ᵱ is not as measured"
pts[(298, -289)].x = 299  # 282 + 66 x 0.2552, on p's edge line
font.save()
print("ᵱ: the stem's edge below the tilde on its line")
