"""RECORD, not part of the build (as w_hook.py): run once on the Italic, then
mark both glyphs drawn (scripts/drawn.py) and make normalize.

    python scripts/italic_vw_hook.py [UFO]

The designer, 2026-12-21: ⱱ's and ⱳ's hooks level with the serifs' top
(884), as Ⱳ's already stood; ⱱ (U+2C71, new) as ⱳ.

1. ⱳ (drawn, w_hook.py): its hook's top stood at 891. The right arm and the
   hook above 620 pressed down in proportion to their height over 620, 7
   units at the top and none at 620 (the handles turn at most 0.1 degree).
2. ⱱ: v's left arm and bottom, then ⱳ's right arm and hook 483 to the left.
   The Italic v's right side is w's 483 to the left (360,23 and 843,23 its
   outer bottom, 338,-15 and 822,-15 its inner), so ⱳ's drawn arm (one
   thickness into the hook, the larger ball) is carried over whole. The
   generated ⱱ (the Regular's curl slanted onto v's ball) read as another
   letter beside ⱳ.

Each splice point is asserted, so the script refuses a glyph that changed.
"""
import sys
from pathlib import Path

import ufoLib2
from ufoLib2.objects import Contour, Point

ROOT = Path(__file__).resolve().parent.parent
TOP, NEW_TOP, FROM = 891, 884, 620
DX = 483
W_OUT, W_IN = (843, 23), (822, -15)  # ⱳ: the right arm's outer and inner ends at the bottom
V_OUT, V_IN = (360, 23), (338, -15)  # v: the same


def at(points, xy, kind=True):
    hits = [i for i, p in enumerate(points) if (p.x, p.y) == xy and bool(p.type) == kind]
    assert len(hits) == 1, (xy, hits)
    return hits[0]


def lower_hook(glyph):
    (c,) = glyph.contours
    P = c.points
    a, b = at(P, W_OUT), at(P, W_IN)
    assert max(p.y for p in P[a:b]) == TOP, max(p.y for p in P[a:b])
    for p in P[a + 1:b]:
        if p.y > FROM:
            p.y = round(p.y - (TOP - NEW_TOP) * (p.y - FROM) / (TOP - FROM))


def v_hook(font):
    (w,) = font["uni2C73"].contours
    (v,) = font["v"].contours
    W, V = w.points, v.points
    a, b = at(W, W_OUT), at(W, W_IN)
    i, j = at(V, V_OUT), at(V, V_IN)
    assert i < j and a < b
    arm = [Point(p.x - DX, p.y, p.type, p.smooth) for p in W[a + 1:b]]
    new = [Point(p.x, p.y, p.type, p.smooth) for p in V[:i + 1]] + arm + [Point(p.x, p.y, p.type, p.smooth) for p in V[j:]]
    g = font["uni2C71"]
    g.clearContours()
    g.contours.append(Contour(points=new))
    g.width = font["v"].width + font["uni2C73"].width - font["w"].width


def main(path):
    font = ufoLib2.Font.open(path)
    lower_hook(font["uni2C73"])
    v_hook(font)
    font.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "sources/MyiaDidot-Italic.ufo")
