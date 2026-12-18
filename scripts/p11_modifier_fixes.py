"""Phase 11's modifier letters mended by hand in the bolds (the designer,
2026-12-17), after make_bold made them from their own letters:

gaps:   ᶷ (Bold, Bold Italic): the slit between the top bar's two halves
        widened to a visible gap (7 and 12 units across as made).
lower:  ᶹ (Bold): the top of its right stem lowered 15, so the white
        inside the hook opens visibly under the arc, as ʋ's.
        (In both each on-curve point moves with its own handles.)
remake: ᶹ (Bold Italic): derive's superior on the Bold Italic's own ʋ, in
        its slanted frame, at half the stroke gain, set on the old side
        bearings. Made again by make_bold (rederive, unslanted, then the
        Bold Italic's finishing) its left stem came out lumpy and broken.
fillet: ᶰ (Bold Italic): stem_joins' fillet at its left stem's top
        (665,992) made again on the saved outline. As generated, the
        fillet left a stub and a zero line, and degenerate's mend (after
        the finishing passes) put the 2.6-unit step back.

Run a step once on the generated UFOs, then mark each glyph drawn
(scripts/drawn.py).

    python scripts/p11_modifier_fixes.py gaps|lower|remake|fillet
"""

import sys

import ufoLib2

sys.path.insert(0, "scripts")
import derive  # noqa: E402

# (style, glyph, {on-curve (x, y): (dx, dy)}) as made on 2026-12-17
GAPS = [
    ("Bold", "uni1DB7", {(302, 1140): (-5, 0), (302, 1054): (-5, 0), (309, 1054): (5, 0), (309, 1140): (5, 0)}),
    ("BoldItalic", "uni1DB7", {(536, 1064): (-5, 0), (496, 925): (-5, 0), (548, 1064): (5, 0), (509, 926): (5, 0)}),
]
LOWER = [("Bold", "uni1DB9", {(431, 1104): (0, -15)})]


def widen(glyph, moves):
    done = set()
    for c in glyph.contours:
        pts = c.points
        n = len(pts)
        for i, p in enumerate(pts):
            d = moves.get((p.x, p.y)) if p.type else None
            if d is None:
                continue
            done.add((p.x, p.y))
            # the point and its own handles (the off-curves next to it)
            group = [p] + [pts[j % n] for j in (i - 1, i + 1) if pts[j % n].type is None]
            for q in group:
                q.x += d[0]
                q.y += d[1]
    missing = set(moves) - done
    assert not missing, f"{glyph.name}: not found {missing}"


def remake(font, ch, base, gain):
    """the glyph of ch made again as derive's superior of base, on its old side bearings"""
    cmap = {u: g.name for g in font for u in g.unicodes}
    name = cmap[ord(ch)]
    new = derive.build(font, ch, "superior", cmap[ord(base)], ("zerosuperior", gain), "_p11")
    (x0, _, x1, _), (o0, _, o1, _) = derive.ink_bounds(font, "_p11"), derive.ink_bounds(font, name)
    dx = round(o0 - x0)
    old = font[name]
    old.clearContours()
    for c in new.contours:
        for p in c.points:
            p.x += dx
        old.appendContour(c)
    old.width = round(old.width + (x1 - x0) - (o1 - o0))
    del font["_p11"]
    font.glyphOrder = [n for n in font.glyphOrder if n != "_p11"]
    font.lib.get("public.openTypeCategories", {}).pop("_p11", None)


def main():
    step = sys.argv[1]
    fonts = {}
    if step == "gaps":
        for style, name, moves in GAPS:
            f = fonts.setdefault(style, ufoLib2.Font.open(f"sources/MyiaDidot-{style}.ufo"))
            widen(f[name], moves)
    elif step == "lower":
        for style, name, moves in LOWER:
            f = fonts.setdefault(style, ufoLib2.Font.open(f"sources/MyiaDidot-{style}.ufo"))
            widen(f[name], moves)
    elif step == "remake":
        f = fonts.setdefault("BoldItalic", ufoLib2.Font.open("sources/MyiaDidot-BoldItalic.ufo"))
        for ch, base in (("ᶹ", "ʋ"), ("ᶦ", "ɪ"), ("𐞨", "ɽ"), ("𐞄", "ʙ"), ("𐞩", "ɾ"), ("𐞖", "ʜ"), ("𐞪", "ʀ")):
            remake(f, ch, base, 0.5)
    elif step == "fillet":
        import degenerate
        import stem_joins

        f = fonts.setdefault("BoldItalic", ufoLib2.Font.open("sources/MyiaDidot-BoldItalic.ufo"))
        g = f["uni1DB0"]
        assert stem_joins.mend(g) == [(665, 992, 2.6)]
        degenerate.mend(g)
        assert not stem_joins.retreats(g) and not degenerate.findings(g)
        assert all(float(p.x).is_integer() and float(p.y).is_integer() for c in g.contours for p in c.points)
    else:
        sys.exit(__doc__)
    for f in fonts.values():
        f.save()


if __name__ == "__main__":
    main()
