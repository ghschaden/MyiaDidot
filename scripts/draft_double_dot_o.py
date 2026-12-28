"""The double-dot wide o, Speculative Grammarian's sign for the nasal-ingressive
voiceless velar trill: a wide o with two dots in it.

    python scripts/draft_double_dot_o.py UFO ... --date D --why TEXT

Unicode has no such character. It stands at U+FDD00, private use (plane 15,
clear of the crowded U+E000-F8FF), until Unicode gives it a code point of its
own; the private one stays then too, so that older documents keep it. Its
capital is U+FDD01; the small cap has no code point (smcp, c2sc: smallcaps.py).

A ring with the o's height, weight and hairline in each style (SHAPE), sheared
in the italics, its two dots round in all four. The curves of the design are
fitted between the ring's extremes, one curve to a quarter. Its sides are set
so that the mean white beside it is the o's. The marks above and below stand
as on o. The sign is drawn in each style and marked so (drawn.py): the
generators keep it. Then kern_groups.py on the Regular (it kerns as o).
"""

import argparse
import sys
from math import radians, tan
from pathlib import Path

import numpy as np
import ufoLib2
from fontTools.pens.recordingPen import RecordingPen
from ufoLib2.objects import Anchor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drawn

# glyph: (code point, the letter it is made after)
GLYPHS = {"uFDD00": (0xFDD00, "o"), "uFDD01": (0xFDD01, "O"), "uFDD00.sc": (None, "o.sc")}
# the ring's width (before the italics' shear), its sides' weight, its
# hairline, a dot's diameter, the dots' centres apart
SHAPE = {
    "Regular": {"o": (1032, 184, 48, 198, 290), "O": (1675, 234, 52, 306, 480), "o.sc": (1284, 198, 42, 236, 356)},
    "Italic": {"o": (989, 158, 46, 190, 275), "O": (1645, 187, 56, 292, 473), "o.sc": (1254, 178, 50, 234, 349)},
    "Bold": {"o": (1199, 292, 56, 219, 311), "O": (1877, 323, 60, 340, 523), "o.sc": (1466, 287, 50, 266, 401)},
    "Bold Italic": {"o": (1129, 250, 52, 208, 297), "O": (1727, 278, 66, 306, 473), "o.sc": (1367, 251, 60, 247, 370)},
}
DEPTH = 160  # white further in than this from the letter's side does not count


def cubic(p, n=60):
    t = np.linspace(0, 1, n)[:, None]
    a, b, c, d = map(np.array, p)
    return (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t**3 * d


def design(cx, cy, w, h, flat, kx, ky, shear):
    """The design's outline as points, clockwise from the left: curves of
    handles kx, ky (shares of a quarter's sides), flat at top and bottom."""
    q = w / 2 - flat
    quarter = cubic([(-w / 2, 0), (-w / 2, h / 2 * ky), (-flat - q * kx, h / 2), (-flat, h / 2)], 400)
    level = np.column_stack([np.linspace(-flat, flat, 40), np.full(40, h / 2)])
    top = np.vstack([quarter, level, (quarter * (-1, 1))[::-1]])
    pts = np.vstack([top, -top])
    return np.column_stack([cx + pts[:, 0] + pts[:, 1] * shear, cy + pts[:, 1]])


def fitted(pts):
    """Four curves between the extremes of pts, nearest to them; and how far
    the furthest point of a curve lies from pts."""
    x, y = pts.T
    left, right = pts[x.argmin()], pts[x.argmax()]
    top, bottom = ((float(np.mean(x[abs(y - level) < 0.01])), level) for level in (y.max(), y.min()))
    nodes = [tuple(round(float(v)) for v in p) for p in (left, top, right, bottom)]
    curves, worst = [], 0
    for i, a in enumerate(nodes):
        b = nodes[(i + 1) % 4]
        # a's handle runs up or down from the sides, along from top and bottom
        def handles(s, t, a=a, b=b, upright=i % 2 == 0):
            dx, dy = b[0] - a[0], b[1] - a[1]
            if upright:
                return (a[0], a[1] + s * dy), (b[0] - t * dx, b[1])
            return (a[0] + s * dx, a[1]), (b[0], b[1] - t * dy)

        def off(s, t, a=a, b=b, handles=handles):
            c = cubic([a, *handles(s, t), b])
            return np.sqrt(((c[:, None] - pts[None]) ** 2).sum(2).min(1))

        best, step = (0.56, 0.56), 0.08
        while step > 0.002:
            near = [(best[0] + u * step, best[1] + v * step) for u in (-1, 0, 1) for v in (-1, 0, 1)]
            new = min(near, key=lambda k: (off(*k) ** 2).sum())
            if new == best:
                step /= 2
            best = new
        worst = max(worst, off(*best).max())
        curves.append([a, *(tuple(round(v) for v in p) for p in handles(*best)), b])
    return curves, worst


def reversed_(curves):
    return [c[::-1] for c in curves[::-1]]


def white(glyph, y0, y1):
    """The mean white left and right of the ink between y0 and y1, from the
    ink's own extremes, no deeper than DEPTH."""
    rec, pts, last = RecordingPen(), [], None
    glyph.draw(rec)
    for op, args in rec.value:
        if op == "curveTo":
            pts.append(cubic([last, *args], 400))
        if args:
            last = args[-1]
    p = np.vstack(pts)
    lo, hi = p[:, 0].min(), p[:, 0].max()
    rows = [p[abs(p[:, 1] - y) < 6][:, 0] for y in np.linspace(y0 + 10, y1 - 10, 60)]
    return (np.mean([min(r.min() - lo, DEPTH) for r in rows]), np.mean([min(hi - r.max(), DEPTH) for r in rows]), lo, hi)


def draw(font, name):
    """The sign's form name in font, in its style; how far the fit is off the design."""
    code, base = GLYPHS[name]
    w, side, hair, dot, apart = SHAPE[font.info.styleName][base]
    o = font[base]
    box = o.getBounds(font)
    y0, y1 = round(box.yMin), round(box.yMax)
    cy, shear = (y0 + y1) / 2, tan(radians(-(font.info.italicAngle or 0)))
    outer, off1 = fitted(design(0, cy, w, y1 - y0, 0, 0.56, 0.56, shear))
    within = w - 2 * side
    inner, off2 = fitted(design(0, cy, within, y1 - y0 - 2 * hair, within * 0.03, 0.60, 0.60, shear))
    dots = [fitted(design(s * apart / 2, round(cy), dot, dot, 0, 0.5523, 0.5523, 0))[0] for s in (-1, 1)]

    glyph = font[name] if name in font else font.newGlyph(name)
    glyph.clearContours()
    glyph.clearAnchors()
    glyph.unicodes = [code] if code else []
    pen = glyph.getPen()
    for curves in (outer, reversed_(inner), *dots):
        pen.moveTo(curves[0][0])
        for c in curves:
            pen.curveTo(*c[1:])
        pen.closePath()
    for contour in glyph:
        for p in contour:
            p.smooth = p.type is not None

    wl, wr, lo, hi = white(o, y0, y1)
    sl, sr, slo, shi = white(glyph, y0, y1)
    left, right = round(lo + wl - sl), round(o.width - hi + wr - sr)
    move = left - round(slo)
    glyph.move((move, 0))
    glyph.width = round(shi - slo) + left + right
    middle = move - (lo + hi) / 2  # from o's middle to the sign's
    for a in o.anchors:
        if a.name != "Horn":
            glyph.appendAnchor(Anchor(round(a.x + middle), a.y, a.name))
    font.lib["public.openTypeCategories"][name] = "base"
    if name not in font.glyphOrder:
        font.glyphOrder = [*font.glyphOrder, name]
    return max(off1, off2), left, right


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo", nargs="+", help="the Regular first, the Italic before the Bold Italic")
    ap.add_argument("--date", required=True)
    ap.add_argument("--why", required=True)
    args = ap.parse_args()
    for path in args.ufo:
        font = ufoLib2.Font.open(path)
        for name, (_, base) in GLYPHS.items():
            off, left, right = draw(font, name)
            if font.info.styleName != "Regular":
                # the Bold Italic's reason in words of its own: it must not read as the Italic's mark
                why = f"in the Bold Italic, {args.why}" if font.info.styleName == "Bold Italic" else args.why
                drawn.mark(font, name, args.date, why)
            o = font[base].getBounds(font)
            print(f"{font.info.styleName} {name}: width {font[name].width}, sides {left} {right} "
                  f"({base} {o.xMin:.0f} {font[base].width - o.xMax:.0f}), {off:.1f} off the design")
        font.save()


if __name__ == "__main__":
    main()
