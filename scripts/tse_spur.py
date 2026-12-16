"""Ц ц Щ щ with a spur; Theano's swash tail kept as their hist forms.

    python scripts/tse_spur.py UFO

Theano Didot hangs a long swash under Ц ц Щ щ, running left under the
whole letter to a ball; at text size it reads as an underline. The plain
letters take a spur under the right stem instead, after Old Standard's
(Kryukov's own other face): the stem's outer edge turns out onto a short
shelf, the spur drops straight on its right, its left edge one bracket
running flat into the baseline. Old Standard's measures, taken from the
right stem's outer edge and the baseline, are scaled by height (capital,
x-height, small-cap height) and hung from this font's stem.

The swash outlines are kept first as NAME.hist (the small caps' as
NAME.sc.hist), reached through `hist` (features.fea). Run once on the
Regular, before derive.py makes again the letters that copy Ц ц's tail
(Ң Қ Җ Ҳ Ҷ, the Bulgarian ц щ); the other styles follow when generated.
Idempotent: a glyph whose .hist exists is left alone.
"""

import argparse
import copy

import ufoLib2
from ufoLib2.objects import Point

# Old Standard Regular's Ц and ц (1000 units), relative to the right stem's
# outer edge (x) and the baseline (y): where the edge starts to turn, the
# shelf's height, the spur's right edge, its bottom and its foot's width,
# where its left edge meets the baseline
CAP = dict(h=712, start=72, shelf=18, xr=121, bottom=-200, bw=25, base=-46)
LC = dict(h=456, start=52, shelf=20, xr=86, bottom=-156, bw=20, base=-45)
LIFT = RUN = 0.62  # the bracket's handles, as shares of its height and run
MIN_FOOT = 46  # the spur's foot no thinner than about a hairline (o's: 48)

GLYPHS = {"uni0426": ("cap", CAP), "uni0429": ("cap", CAP),
          "uni0446": ("x", LC), "uni0449": ("x", LC),
          "uni0446.sc": ("sc", CAP), "uni0449.sc": ("sc", CAP)}


def q2c(p0, q, p2):
    """The cubic handles of the quadratic p0 q p2."""
    return ((p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1])),
            (p2[0] + 2 / 3 * (q[0] - p2[0]), p2[1] + 2 / 3 * (q[1] - p2[1])))


def spur(glyph, model, height):
    """The tail after the right stem's foot replaced by the spur. The foot
    is the last smooth line node: the stem's outer edge, where the swash
    begins; the contour runs from there round the tail back to the
    baseline, then to its start."""
    contour = glyph.contours[0]
    points = contour.points
    i = max(k for k, p in enumerate(points) if p.type == "line" and p.smooth)
    xs = points[i].x
    k = height / model["h"]
    start_y = round(model["start"] * k)
    shelf_y = round(model["shelf"] * k)
    xr = round(xs + model["xr"] * k)
    bottom = round(model["bottom"] * k)
    foot = max(MIN_FOOT, round(model["bw"] * k))
    # the stem's edge turns onto the shelf (Old Standard: one quadratic)
    out = (round(xs + 0.45 * (xr - xs)), shelf_y)
    c1, c2 = q2c((xs, start_y), (xs, shelf_y), out)
    # the spur's left edge: one bracket from its foot, straight up, into
    # the baseline, running in flat
    b0 = (xr - foot, bottom)
    base = (round(xs + model["base"] * k), 0)
    h1 = (b0[0], round(bottom * (1 - LIFT)))
    h2 = (round(base[0] + RUN * (b0[0] - base[0])), 0)
    contour.points[i:] = [
        Point(xs, start_y, "line", smooth=True),
        Point(round(c1[0]), round(c1[1])), Point(round(c2[0]), round(c2[1])),
        Point(*out, "curve", smooth=True),
        Point(xr, shelf_y, "line"), Point(xr, bottom, "line"), Point(*b0, "line"),
        Point(*h1), Point(*h2), Point(*base, "curve", smooth=True)]


def keep_hist(font, name):
    """NAME.hist (NAME.sc.hist): a copy of the glyph as it is, unencoded,
    of its category, next to it in the glyph order."""
    hist = name + ".hist"
    g = font.newGlyph(hist)
    src = font[name]
    g.width = src.width
    for c in src.contours:
        g.contours.append(copy.deepcopy(c))
    for a in src.anchors:
        g.anchors.append(copy.deepcopy(a))
    cats = font.lib.setdefault("public.openTypeCategories", {})
    if name in cats:
        cats[hist] = cats[name]
    order = [n for n in font.glyphOrder if n != hist]
    order.insert(order.index(name) + 1, hist)
    font.glyphOrder = order


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo")
    a = ap.parse_args()
    font = ufoLib2.Font.open(a.ufo)
    heights = {"cap": font.info.capHeight, "x": font.info.xHeight}
    done = []
    for name, (band, model) in GLYPHS.items():
        if name + ".hist" in font:
            continue
        keep_hist(font, name)
        bounds = font[name].getBounds(font)
        spur(font[name], model, heights.get(band, bounds.yMax))
        done.append(name)
    if done:
        font.save()
    print(f"spur: {' '.join(done) or 'nothing to do'}")


if __name__ == "__main__":
    main()
