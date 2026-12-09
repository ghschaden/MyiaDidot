"""θ.sc of the Italic and the Bold Italic made from their o.sc (the designer, 2026-12-09).

    python scripts/theta_sc_from_o.py UFO [UFO ...]

The italics' θ.sc was a hand-made draft (an oval and two counters drawn
apart), uneven in its counters and narrower than the o.sc (Italic 1074 to
1147, Bold Italic 1166 to 1273). It is now the o.sc squeezed to the old
advance width, with the bar across its counter at the draft's own height
and thickness (the draft's counters' edges: the lower one's top, the
upper one's bottom), the two merged into one outline. The Regular's and
the Bold's θ.sc already are the o.sc and a bar. The glyph keeps its
advance, anchors and lib; mark it drawn after (scripts/drawn.py).
Squeezing thins the verticals by the ratio (0.93 and 0.92), which the
designer saw on proofs/2026-12/theta-sc-o-squeezed-2026-12-09.pdf and
accepted.
"""

import sys

import pathops
import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

BAR_FROM = 250  # the bar runs from this far inside the o.sc's width, in ink either side


def bar_edges(glyph, font):
    """The bar's lower and upper edge: the lower counter's top, the upper's bottom."""
    spans = []
    for c in glyph.contours:
        bp = BoundsPen(font)
        c.draw(bp)
        spans.append(bp.bounds)
    # contours: the outer, then the counters; the bar lies between the two counters
    counters = sorted(spans[1:], key=lambda b: b[1])
    return counters[0][3], counters[1][1]


def build(ufo):
    font = ufoLib2.Font.open(ufo)
    o, th = font["o.sc"], font["theta.sc"]
    y0, y1 = bar_edges(th, font)
    sx = th.width / o.width
    path = pathops.Path()
    o.draw(TransformPen(path.getPen(), (sx, 0, 0, 1, 0, 0)))
    bar = pathops.Path()
    bp = bar.getPen()
    x0, x1 = BAR_FROM * sx, (o.width - BAR_FROM) * sx
    bp.moveTo((x0, y0))
    bp.lineTo((x0, y1))
    bp.lineTo((x1, y1))
    bp.lineTo((x1, y0))
    bp.closePath()
    bar.draw(path.getPen())
    path.simplify(fix_winding=True)
    th.clearContours()
    path.draw(th.getPen())
    font.save()
    print(f"{ufo}: theta.sc from o.sc x{sx:.3f}, bar {y0:.0f} to {y1:.0f}, {len(th.contours)} contours")


if __name__ == "__main__":
    for u in sys.argv[1:]:
        build(u)
