"""Draw the tone letters ˥˦˧˨˩ (U+02E5-02E9) at their style's weight.

    python scripts/tone_bars.py UFO [--dry-run]

A stem on the right and a tick to the left at five levels, stem and tick of
one weight: 0.9 of the style's bar `|`, as Charis's (the designer,
2026-12-01). Before, drawn at 64 by draft_ipa_marks.py, they stood at 0.58
of the bar, and make_bold, which gives every horizontal the hairline's +8,
left the bold styles' ticks thinner than their stems (Bold 94 / 72).

One table, by upright style; an italic style (italicAngle != 0) takes its
upright's tone letters slanted about the baseline, as make_italic slants
the Regular's. The Italic is generated from the Regular as before; in the
Bold and the Bold Italic, where make_bold would thin the ticks again, the
letters are drawn here and marked drawn (scripts/drawn.py) by the caller.
Width, side bearings, lib and code points are kept.
"""

import argparse
import math
import sys
from pathlib import Path

import ufoLib2
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive import BIG, draw_path, path_op, rect, rect_path, to_path

NAMES = [f"uni{0x02E5 + i:04X}" for i in range(5)]  # extra-high to extra-low

# upright style: (left, right, bottom, top, weight); left is the ticks' end,
# right the stem's outer edge, bottom and top the stem's (the Bold's 4 units
# of overshoot each way as make_bold gave them)
BOX = {
    "Regular": (120, 484, 0, 1434, 98),   # bar 108
    "Bold": (105, 499, -4, 1438, 140),    # bar 159
}


def outline(left, right, bottom, top, w):
    """The five glyphs' rectangles, extra-high first: the ticks evenly
    spaced, the extra-high flush with the stem's top, the extra-low with its
    foot."""
    step = (top - bottom - w) / 4
    for i in range(5):
        y0 = round(top - w - i * step)
        yield [(right - w, bottom, right, top), (left, y0, right - w // 2, y0 + w)]


def draw(font, name, boxes, slant):
    rec = RecordingPen()
    pen = TransformPen(rec, (1, 0, slant, 1, 0, 0)) if slant else rec
    for b in boxes:
        rect(pen, *b)
    out = path_op(to_path(None, rec=rec), rect_path(-BIG, -BIG, BIG, BIG), "INTERSECTION")
    g = font[name]
    width, lib, unicodes = g.width, dict(g.lib), list(g.unicodes)
    g.clearContours()
    draw_path(font, font["period"], g, out)
    g.width, g.unicodes = width, unicodes
    g.lib.clear()
    g.lib.update(lib)
    for c in g.contours:
        for p in c:
            p.x, p.y = int(round(p.x)), int(round(p.y))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ufo")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    font = ufoLib2.Font.open(args.ufo)
    upright = "Bold" if "Bold" in (font.info.styleName or "") else "Regular"
    angle = font.info.italicAngle or 0
    slant = math.tan(math.radians(-angle))
    for name, boxes in zip(NAMES, outline(*BOX[upright])):
        draw(font, name, boxes, slant)
        print(name, [(p.x, p.y) for c in font[name].contours for p in c])
    if not args.dry_run:
        font.save()


if __name__ == "__main__":
    main()
