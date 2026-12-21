"""RECORD, not part of the build (as italic_vw_hook.py): run once on the Bold
Italic, then mark both glyphs drawn (scripts/drawn.py) and make normalize.

    python scripts/bold_italic_vw_hook.py [UFO]

The designer, 2026-12-21: ⱱ's and ⱳ's hooks level with the serifs' top (884).

1. ⱳ (drawn 2026-11-08, its arm at one weight): the hook's top stood at 952.
   The hook (curl and ball, from the arm's join at 775 on both edges) moved
   down 68 whole; the arm below it shortened: the handles meeting the hook
   keep their direction and are shortened by the arm's own ratio, so the
   joins stay smooth.
2. ⱱ: v's left arm and bottom, then ⱳ's right arm and hook 486 to the left
   (v's right side lies 486 left of ⱳ's: 859,549 and 1345,554), its two ends
   snapped onto v's own (412,29 outer, 385,-15 inner, both on level
   tangents).

Each node used is asserted, so the script refuses a glyph that changed.
"""
import sys
from pathlib import Path

import ufoLib2
from ufoLib2.objects import Contour, Point

ROOT = Path(__file__).resolve().parent.parent
DROP = 68
FOOT_OUT, JOIN_OUT = (1345, 554), (1370, 775)  # outer edge: the arm's node, the hook's start
JOIN_IN, FOOT_IN = (1450, 775), (1401, 419)  # inner edge: the hook's end, the arm's node
W_OUT, W_IN = (897, 31), (886, -15)  # ⱳ: the right side's ends at the bottom
V_OUT, V_IN = (412, 29), (385, -15)  # v: the same
DX = 486


def at(points, xy):
    hits = [i for i, p in enumerate(points) if (p.x, p.y) == xy and p.type]
    assert len(hits) == 1, (xy, hits)
    return hits[0]


def shorten(node, handle, ratio):
    handle.x = round(node.x + (handle.x - node.x) * ratio)
    handle.y = round(node.y + (handle.y - node.y) * ratio)


def lower_hook(glyph):
    (c,) = glyph.contours
    P = c.points
    fo, jo, ji, fi = at(P, FOOT_OUT), at(P, JOIN_OUT), at(P, JOIN_IN), at(P, FOOT_IN)
    assert fo + 3 == jo < ji and ji + 3 == fi, (fo, jo, ji, fi)
    assert max(p.y for p in P[jo:ji + 1]) == 884 + DROP
    for p in P[jo:ji + 1]:
        p.y -= DROP
    # outer: FOOT_OUT, its handle, JOIN_OUT's in-handle, JOIN_OUT
    r_out = (P[jo].y - P[fo].y) / (P[jo].y + DROP - P[fo].y)
    shorten(P[fo], P[fo + 1], r_out)
    P[jo - 1].y -= DROP
    shorten(P[jo], P[jo - 1], r_out)
    # inner: JOIN_IN, its out-handle, FOOT_IN's in-handle, FOOT_IN
    r_in = (P[ji].y - P[fi].y) / (P[ji].y + DROP - P[fi].y)
    P[ji + 1].y -= DROP
    shorten(P[ji], P[ji + 1], r_in)
    shorten(P[fi], P[fi - 1], r_in)


def v_hook(font):
    (w,) = font["uni2C73"].contours
    (v,) = font["v"].contours
    W, V = w.points, v.points
    a, b = at(W, W_OUT), at(W, W_IN)
    i, j = at(V, V_OUT), at(V, V_IN)
    copy = lambda p, dx=0: Point(p.x - dx, p.y, p.type, p.smooth)  # noqa: E731
    new = [copy(p) for p in V[:i + 1]] + [copy(p, DX) for p in W[a + 1:b]] + [copy(p) for p in V[j:]]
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
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "sources/MyiaDidot-BoldItalic.ufo")
