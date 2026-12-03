"""Geometry helpers and alignment zones shared by derive.py and stroke_bold.py.

Kept as a leaf module (no imports from other project scripts) so that
stroke_bold's cache key (stroke_cache.py) depends only on the stroker and its
own geometry helpers, not on derive.py's transitive import graph.
"""

import pathops
import ufoLib2
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.basePen import BasePen
from fontTools.pens.reverseContourPen import ReverseContourPen

# the alignment edges (flat tops and bottoms) of the Regular, which
# emboldening by ay moves by ay / 2: bottoms (descender, baseline), tops
ZONE_BOTTOMS = (-612, 0)
ZONE_TOPS = (884, 1040, 1434, 1496)


class CubicPen(BasePen):
    """Passes outlines on with quadratic segments made cubic."""

    def __init__(self, out):
        super().__init__(None)
        self.out = out

    def _moveTo(self, p):
        self.out.moveTo(p)

    def _lineTo(self, p):
        self.out.lineTo(p)

    def _curveToOne(self, p1, p2, p3):
        self.out.curveTo(p1, p2, p3)

    def _closePath(self):
        self.out.closePath()

    def _endPath(self):
        self.out.endPath()


def merged_glyph(rec):
    """rec's outline with overlaps removed (pathops), as a ufoLib2 Glyph,
    cubic, winding as rec's does (pathops turns contours round)."""
    def winding(g):
        best = 0.0
        for c in g.contours:
            pen = AreaPen()
            c.draw(pen)
            if abs(pen.value) > abs(best):
                best = pen.value
        return best

    source = ufoLib2.objects.Glyph()
    rec.replay(source.getPen())
    merged = pathops.Path()
    rec.replay(merged.getPen())
    merged = pathops.simplify(merged)
    glyph = ufoLib2.objects.Glyph()
    merged.draw(CubicPen(glyph.getPen()))
    if winding(glyph) * winding(source) < 0:
        turned = ufoLib2.objects.Glyph()
        glyph.draw(ReverseContourPen(turned.getPen()))
        glyph = turned
    return glyph
