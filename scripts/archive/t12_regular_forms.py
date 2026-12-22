"""The Regular's forms against the references, the designer's verdicts of
2026-11-27 on build/quality/reference-sides-Regular.pdf (TODO.md T12; the
other 19 candidates kept as drawn; Ʝ and ɉ settled on 2026-11-29 in five
rounds, build/pending/t12-J-fifth-round.pdf):

    python scripts/t12_regular_forms.py UFO

1. Made again by derive.py from their changed recipes (data_regular.py):
   ɉ  the bar longer, out on the right as in Charis and Libertinus, and
      centred on the stem (190 past it each side), 60 more on the right;
   Ⱦ  the slash out above the top (to 1560, the same angle): its end stood
      a step on the top line;
   ƴ  the curl starting at 723, not 700: its top at 884, the height of the
      serif on y's other arm;
   Ɲ  a curl at N's hairline (64) under the left stem, not ȷ's tail
      squeezed to 0.39 x 0.6 (a trial for a bigger hook), 90 more on the left;
   Ʝ  one stroke, as Charis (the designer, fifth round): J's stem running
      at its full width into a loop about the size of J's own hook, on up
      its left and over, and on down to the right across the stem,
      tapering to the baseline (a curl and a tapering stroke on its
      tangent; the loop overshoots to -28 as O and U do); it was J run into
      ȷ's descender, crossed by a line (ʝ.sc's listed stub goes with it);
   ɬ  the ring at 0.43: at 0.45 it stood 5 units past the stem's right
      edge, a bump in the edge;
   ᵽ  the bar across the bowl at the bar height, standing out 100 on the
      right (it crossed the descender at -290), 60 more on the right side.
2. ƴ's two joins mended as regular_curl.py mended them (the ring's handle
   onto the arm's edge line at the outer join; the crumbs dropped at the
   inner, the node smooth), at their new places (+8, +23); in Ʝ's counter
   a crumb dropped and a corner put in line where the stem meets the loop.
3. ɲ.sc, enlarged from Ɲ, made again on it; ʝ.sc made by its own recipe,
   Ʝ's stroke drawn on j.sc (enlarged from Ʝ its counter closed to a slit).

The Regular's derived letters are kept once made (derive.py), so this
remakes the kept glyphs once their recipes have changed. Run once on the
Regular, then make normalize; the other styles follow in make generate.
"""
import sys
from pathlib import Path

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_joins  # noqa: E402
from regular_attach import node, rederive  # noqa: E402
from regular_curl import INNER_CRUMB  # noqa: E402

LETTERS = {"uni0249": "ɉ", "uni1D7D": "ᵽ", "uni023E": "Ⱦ", "uni01B4": "ƴ", "uni019D": "Ɲ", "uniA7B2": "Ʝ", "uni026C": "ɬ"}
SMALL_CAPS = {"uni0272.sc": "ɲ.sc", "uni029D.sc": "ʝ.sc"}
Y_OUTER = (743, 723)  # ƴ: the ring's start on the arm's outer edge
Y_INNER = (798, 718)  # ƴ: the ring's end on the arm's inner edge
# Ʝ's counter, where the stem's left edge meets the loop's inner curve: a
# 3-unit crumb at the loop's start dropped, the corner above it put in line
CRUMBS = {"uniA7B2": [(438, 162)]}
ALIGN = {"uniA7B2": [(438, 186)]}


def mend_y(glyph):
    smooth_joins.align(glyph, *Y_OUTER)
    c, i = node(glyph, *Y_OUTER)
    c.points[i].smooth = True
    smooth_joins.crumbs(glyph, *Y_INNER, INNER_CRUMB)
    smooth_joins.align(glyph, *Y_INNER)
    c, i = node(glyph, *Y_INNER)
    c.points[i].smooth = True


def main():
    path = sys.argv[1]
    font = rederive(path, LETTERS)
    mend_y(font["uni01B4"])
    for name, places in CRUMBS.items():
        for x, y in places:
            smooth_joins.crumbs(font[name], x, y, INNER_CRUMB)
    for name, places in ALIGN.items():
        for x, y in places:
            smooth_joins.align(font[name], x, y)
            c, i = node(font[name], x, y)
            c.points[i].smooth = True
    font.save()
    font = rederive(path, {n: ch for n, ch in SMALL_CAPS.items() if n in ufoLib2.Font.open(path)})
    font.save()


if __name__ == "__main__":
    main()
