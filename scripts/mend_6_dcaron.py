"""ď in the bolds: the caron further from the d's ascender (the designer,
2026-12-15, TODO 6; the lint sheet: the Bold's caron touched the d, a slit
at 1059,1413, and the Bold Italic's stood 34 from it). The caron component
moved right so its least gap to the d is its source style's (the Regular's
72 for the Bold, the Italic's 114 for the Bold Italic), the advance widened
by as much. ď is a SPECIAL composite (composites.py): no anchor rule
places its caron, the bolds carried their sources' offsets over while the
d grew.

    python scripts/mend_6_dcaron.py Bold|BoldItalic UFO
Then mark it drawn (scripts/drawn.py) and make normalize.
"""
import sys

import ufoLib2

MOVE = {"Bold": (956, 69), "BoldItalic": (1041, 80)}  # the caron's x as generated, the move
style, path = sys.argv[1], sys.argv[2]
font = ufoLib2.Font.open(path)
g = font["dcaron"]
x0, dx = MOVE[style]
caron = [c for c in g.components if c.baseGlyph == "caroncommaaccent"]
assert len(caron) == 1 and caron[0].transformation[4] == x0, f"the {style}'s ď is not as measured"
t = caron[0].transformation
caron[0].transformation = (t[0], t[1], t[2], t[3], t[4] + dx, t[5])
g.width += dx
font.save()
print(style, "ď: the caron", dx, "further; advance", g.width)
