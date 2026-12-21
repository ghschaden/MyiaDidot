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

Contours (the designer, 2026-12-21, after Charis): a run of tone letters
is one line from level to level, ending in the last letter's stem. calt
(features.fea, caltToneContours) sets each letter followed by another as
toneseg.AB (a line from its level A to the next one's B, 5 = extra high,
starting where its tick starts and ending a SEG further on, where the
next starts) and the last as tonestaff (the stem alone, at that point).
The lines are of the stems' weight, cut square at the start and joined
round (a disc at each end, inside the stem at the last).

The left-stem letters ꜒꜓꜔꜕꜖ (U+A712-A716) mirrored (2026-12-21): the
stem first, the line after. caltLToneContours sets the first letter
followed by another as ltonestaff.A (the stem alone; A its level, which
the next letter reads) and each one after as ltoneseg.AB (a line from the
previous letter's level A to its own B, a disc at the start, inside the
stem at the first, cut square at the end, a SEG on, its tick's end).
"""

import argparse
import math
import sys
from pathlib import Path

import ufoLib2
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
from derive import BIG, draw_path, path_op, rect, rect_path, stroke, to_path

NAMES = [f"uni{0x02E5 + i:04X}" for i in range(5)]  # extra-high to extra-low

# upright style: (left, right, bottom, top, weight); left is the ticks' end,
# right the stem's outer edge, bottom and top the stem's (the Bold's 4 units
# of overshoot each way as make_bold gave them)
BOX = {
    "Regular": (120, 484, 0, 1434, 98),   # bar 108
    "Bold": (105, 499, -4, 1438, 140),    # bar 159
}


SEG = 420  # a contour segment's advance: the line's run from letter to letter
SEGS = [f"toneseg.{a}{b}" for a in range(1, 6) for b in range(1, 6)]
STAFF = "tonestaff"
LSEGS = [f"ltoneseg.{a}{b}" for a in range(1, 6) for b in range(1, 6)]
LSTAFFS = [f"ltonestaff.{a}" for a in range(1, 6)]
CATEGORY = "public.openTypeCategories"


def level(bottom, top, w, k):
    """The centre of the tick at level k (1 extra low ... 5 extra high)."""
    return top - w / 2 - (5 - k) * (top - bottom - w) / 4


def disc(pen, x, y, r):
    """Clockwise, as derive.stroke and rect, or the overlaps cancel."""
    k = 0.5523 * r
    pen.moveTo((x + r, y))
    pen.curveTo((x + r, y - k), (x + k, y - r), (x, y - r))
    pen.curveTo((x - k, y - r), (x - r, y - k), (x - r, y))
    pen.curveTo((x - r, y + k), (x - k, y + r), (x, y + r))
    pen.curveTo((x + k, y + r), (x + r, y + k), (x + r, y))
    pen.closePath()


def contours(left, right, bottom, top, w, width):
    """(name, painter, advance) of the contour glyphs."""
    for a in range(1, 6):
        for b in range(1, 6):
            p0 = (left, level(bottom, top, w, a))
            p1 = (left + SEG, level(bottom, top, w, b))
            def paint(pen, p0=p0, p1=p1):
                stroke(pen, p0, p1, w)
                disc(pen, *p1, w / 2)
            yield f"toneseg.{a}{b}", paint, SEG
    yield STAFF, lambda pen: rect(pen, left - w / 2, bottom, left + w / 2, top), \
        round(left + w / 2 + width - right)


def lcontours(left, right, bottom, top, w, width):
    """(name, painter, advance) of the left-stem contour glyphs, the mirror
    of contours(): the stem's centre at a SEG's start, the right side
    bearing the right-stem letters' left one."""
    for a in range(1, 6):
        for b in range(1, 6):
            p0 = (-left, level(bottom, top, w, a))
            p1 = (SEG - left, level(bottom, top, w, b))
            def paint(pen, p0=p0, p1=p1):
                stroke(pen, p0, p1, w)
                disc(pen, *p0, w / 2)
            yield f"ltoneseg.{a}{b}", paint, SEG
    x0 = width - right  # the stem's outer edge
    for name in LSTAFFS:
        yield name, lambda pen: rect(pen, x0, bottom, x0 + w, top), round(x0 + w / 2 + left)


def make(font, name, paint, slant, width):
    """Draw a contour glyph (made if missing; its lib kept)."""
    rec = RecordingPen()
    paint(TransformPen(rec, (1, 0, slant, 1, 0, 0)) if slant else rec)
    out = path_op(to_path(None, rec=rec), rect_path(-BIG, -BIG, BIG, BIG), "INTERSECTION")
    if name not in font:
        font.newGlyph(name)
        font.glyphOrder = [*font.glyphOrder, name]
    g = font[name]
    g.clearContours()
    draw_path(font, font["period"], g, out)
    g.width = width
    font.lib.setdefault(CATEGORY, {})[name] = "base"
    for c in g.contours:
        for p in c:
            p.x, p.y = int(round(p.x)), int(round(p.y))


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
    for name, paint, width in [*contours(*BOX[upright], font[NAMES[0]].width),
                               *lcontours(*BOX[upright], font[NAMES[0]].width)]:
        make(font, name, paint, slant, width)
    print(f"{len(SEGS) + 1} contour glyphs: toneseg.11 ... toneseg.55, {STAFF}; "
          f"{len(LSEGS) + len(LSTAFFS)} left-stem: ltoneseg.11 ... ltoneseg.55, ltonestaff.1-5")
    if not args.dry_run:
        font.save()


if __name__ == "__main__":
    main()
