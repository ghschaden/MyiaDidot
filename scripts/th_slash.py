"""ᵺ (U+1D7A) in the Bold: its own final t_h with one slash through t's
stem and h's (the designer, 2026-12-20: the ligature with a slash). The
Regular's comes from its recipe (data_regular), the italics' from t and h
(no t_h arch: their recipes); the Bold makes t_h late (draft_ligatures),
so this runs after it. The slash as derive.slash_shape's "box": fractions of
t_h's ink box at y0 and y1, at the Bold's own hairline (as the Bold Italic's ⱦ)."""

from derive import draw_merged, slash_shape

# style: (fx0, y0, fx1, y1[, thickness])
SLASH = {"Bold": (0.084, -80, 0.66, 1496, 69)}  # level at h's top line


def finish(font):
    args = SLASH.get(font.info.styleName)
    if args is None or "uni1D7A" not in font:
        return
    g, src = font["uni1D7A"], font["t_h"]
    g.clearContours()
    g.clearComponents()
    g.width = src.width
    draw_merged(font, src, g, slash_shape(font, "t_h", "x", ("box", *args)))


if __name__ == "__main__":
    # self-check: the slash adds ink to t_h and keeps its advance
    import sys

    import ufoLib2
    from fontTools.pens.areaPen import AreaPen

    f = ufoLib2.Font.open(sys.argv[1])
    finish(f)

    def area(name):
        pen = AreaPen(f)
        f[name].draw(pen)
        return abs(pen.value)

    assert f["uni1D7A"].width == f["t_h"].width
    assert area("uni1D7A") > area("t_h"), (area("uni1D7A"), area("t_h"))
    print("ok", f.info.styleName, round(area("uni1D7A") - area("t_h")))
