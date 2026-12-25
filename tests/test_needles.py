"""scripts/quality/needles.py on drawn shapes, and each style's finds against
its list, data/needles.txt, needles-Italic.txt ... (a new one fails, a mended
one too: delete its line, or scripts/update_test_data.py --needles --ufo UFO)."""

import sys

import ufoLib2
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import needles  # noqa: E402


def glyph(*contours):
    """a glyph of contours: points a line, 3-tuples of points a curve"""
    font = ufoLib2.Font()
    g = font.newGlyph("a")
    pen = g.getPen()
    for start, *rest in contours:
        pen.moveTo(start)
        for p in rest:
            if isinstance(p[0], tuple):
                pen.curveTo(*p)
            else:
                pen.lineTo(p)
        pen.closePath()
    return font, g


def tips(*contours):
    return [(round(x), round(y)) for x, y, _w in needles.needles(*glyph(*contours))]


def test_needles():
    box = [(0, 0), (0, 400), (400, 400), (400, 0)]
    assert tips(box) == []
    # a spike of ink out of the box's top, a slit of white into it
    assert tips([(0, 0), (0, 400), (199, 400), (200, 500), (201, 400), (400, 400), (400, 0)]) == [(200, 500)]
    assert tips([(0, 0), (0, 400), (199, 400), (200, 300), (201, 400), (400, 400), (400, 0)]) == [(200, 300)]
    # its tip cut blunt, 1 unit wide: still one, found once
    assert len(tips([(0, 0), (0, 400), (199, 400), (200, 500), (201, 500), (202, 400), (400, 400), (400, 0)])) == 1
    # a hairline's end, and a sharp corner as drawn (an A's crotch, 20 degrees)
    assert tips([(0, 0), (0, 400), (180, 400), (180, 500), (205, 500), (205, 400), (400, 400), (400, 0)]) == []
    assert tips([(0, 0), (100, 567), (200, 0)]) == []
    # hidden in the ink of another contour
    assert tips([(100, 100), (200, 300), (102, 100)], box) == []


def test_small_s():
    def back(*contour):
        return [(round(t), round(length)) for _x, _y, t, length in needles.small_s(glyph(contour)[1])]

    # an arch, evenly bent; the same with a hollow 30 units long in its top
    assert back((0, 0), ((0, 200), (100, 300), (300, 300)), ((500, 300), (600, 200), (600, 0))) == []
    dented = back((0, 0), ((0, 200), (100, 309.25), (285, 300)), ((295, 299.5), (305, 299.5), (315, 300)),
                  ((500, 309.25), (600, 200), (600, 0)))
    assert len(dented) == 1 and dented[0][0] in (5, 6) and 20 < dented[0][1] <= 38  # (a sample more at each end)
    # an S as drawn bends the other way once
    assert back((0, 0), ((100, 0), (100, 300), (200, 300)), (200, 340), ((60, 340), (60, 40), (0, 40))) == []


def test_needles_and_small_s_as_listed(ufo, ufo_path):
    listed = read_list(style_data("needles.txt", ufo_path).name)
    found = needles.keys(ufo, ufo_path)
    new = {k: v for k, v in found.items() if k not in listed}
    gone = sorted(set(listed) - set(found))
    assert not new, f"new (scripts/quality/needles.py UFO GLYPH; if intended: update_test_data.py --needles): {new}"
    assert not gone, f"mended, remove from the list: {gone}"
