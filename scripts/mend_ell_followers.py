"""The Didot ℓ's followers mended by hand (the designer, 2026-12-15; TODO 6):

- Bold: the stem, emboldened to the left, left 59 units of the crossing
  outside it (checks.py step at 141,502); run on along its own edges to
  the Regular's 100 beyond the stem, the glyph moved right to keep the
  tip's side bearing (82).
- Bold Italic: the foot's left extreme (65,136) sat on the stem's own line
  carried down, so the bowl bulged past it and turned back into the stem at
  82,198 (a notch); the extreme put lower and on the stem's line, the turn
  into the stem along the stem's slope; the stem's left edge below the
  crossing put on its line above (stem_lines offset 7.6).
- Both: the counter's inner top rounder (the designer: pointed in both
  bolds), in the Regular's and the Italic's proportions. The Bold's
  counter also: its foot on the stem's edge (offset 2.4), its lower curve
  leaving the stem with the Regular's handle (a curvature run), the handle
  above its right extreme matched to the one below (a 7.6x jump). The
  Bold Italic's bend at 585,1146 kept (designed, stem-lines-BoldItalic.txt).

    python scripts/mend_ell_followers.py Bold|BoldItalic UFO
Then mark drawn (scripts/drawn.py) and make normalize.
"""
import sys

import ufoLib2

style, path = sys.argv[1], sys.argv[2]
font = ufoLib2.Font.open(path)
g = font["uni2113"]
c = g.contours[0]
pts = [(p.x, p.y) for p in c.points]

if style == "Bold":
    i, j = pts.index((82, 466)), pts.index((82, 537))
    assert pts[i - 1] == (141, 502) and pts[j + 1] == (141, 575), "the Bold's ℓ is not as measured"
    x0 = 141 - 100
    lo = round(502 - (141 - x0) * (502 - 466) / (141 - 82))
    up = round(575 - (141 - x0) * (575 - 537) / (141 - 82))
    c.points[i].x, c.points[i].y = x0, lo
    c.points[j].x, c.points[j].y = x0, up
    dx = 82 - x0
    for k in g.contours:
        for p in k.points:
            p.x += dx
    g.width += dx
elif style == "BoldItalic":
    k = pts.index((65, 136))
    assert pts[k - 3:k + 4] == [(293, -16), (192, -16), (65, 27), (65, 136), (65, 167), (76, 176), (82, 198)], \
        "the Bold Italic's ℓ is not as measured"
    # stem slope (82,198) -> (164,500): 82/302
    # the stem's lower left edge put on its upper edge's line ((176,573) ->
    # (275,936), dx/dy 0.2727; stem_lines offset 7.6 at 164,500): its join with
    # the crossing slid along the crossing's lower edge to 155,495, its foot
    # end to 74,198, the foot's extreme on that line (52,115; stem_lines bend)
    new = [(293, -16), (165, -16), (52, 30), (52, 115), (52, 145), (65, 166), (74, 198)]
    c.points[pts.index((164, 500))].x, c.points[pts.index((164, 500))].y = 155, 495
    for n, (x, y) in enumerate(new):
        c.points[k - 3 + n].x, c.points[k - 3 + n].y = x, y
else:
    sys.exit("Bold or BoldItalic")

# the counter's inner top rounder (the designer, 2026-12-15: pointed in both
# bolds): the top node and its handles in the Regular's and the Italic's
# proportions (the Regular's top node 31 % across the counter, its left
# handle 12 %; the Italic's left handles 33 units off the top and along the
# stem's slope from the wall)
inner = g.contours[1]
pts = [(p.x, p.y) for p in inner.points]
if style == "Bold":
    want = {(441, 1456): (457, 1456), (451, 1456): (482, 1456), (521, 1456): (534, 1456),  # after the shift
            # the counter's foot on the stem's right edge (stem_lines offset 2.4 at 441,636);
            # the handle above the right extreme shortened to the one below's curvature (7.6x)
            (439, 713): (441, 713), (573, 1359): (573, 1224),
            # the counter's lower curve leaving the stem with the Regular's handle
            # (its 98,65 scaled to the narrower counter: a 10-unit handle made a
            # flat run, r 1107 against the Regular's 430, at 489,814)
            (449, 719): (517, 762)}
else:
    want = {(684, 1456): (658, 1456), (586, 1153): (636, 1336)}
assert set(want) <= set(pts), f"the {style}'s ℓ counter is not as measured"
for p in inner.points:
    if (p.x, p.y) in want:
        p.x, p.y = want[(p.x, p.y)]
font.save()
print(style, "uni2113 mended:", g.width)
