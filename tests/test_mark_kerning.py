"""An accent stands clear of the hook of the letter before it: ʃɪ̃ fɨ̈ ʃĩ ɗə̃
(scripts/mark_kerning.py), and nothing without an accent has moved for it."""

import unicodedata

import kern_clear
import mark_kerning
import pytest
from fontTools.pens.recordingPen import DecomposingRecordingPen

HOOKS = "ʃfʄɗɠʆʧſ"
LETTERS = "iɪɨeɛæaɑɐəɜɘɵøœʌɔoɤuʉʊɯyʏnmŋrɹjv"
MARKS = "\u0303\u0308\u0301\u0300\u0302\u030c\u0306\u0304\u030a\u0307"
WHITE = 32  # of the 40 meant, some lost to the steps the heights are taken in


@pytest.fixture(scope="module")
def near(ttfont, shaper):
    """Does the first letter's top come within WHITE of what follows it?"""
    glyphs, edges = ttfont.getGlyphSet(), {}
    x_height = ttfont["OS/2"].sxHeight

    def edge(name, side):
        if (name, side) not in edges:
            pen = DecomposingRecordingPen(glyphs)
            glyphs[name].draw(pen)
            pts = kern_clear.points(pen.value)
            edges[name, side] = mark_kerning.edge(pts[pts[:, 1] >= x_height + (0 if side > 0 else 16)], side) if len(pts) else pts
        return edges[name, side]

    def check(text):
        (first, x, _, _), *rest = shaper.shape(text)
        for name, advance, dx, dy in rest:
            if len(q := edge(name, -1)):
                d = mark_kerning.distance(edge(first, 1), q + (0, dy), WHITE)
                if d is not None and d > x + dx:
                    return True
            x += advance
        return False

    return check


@pytest.mark.parametrize("form", ["NFC", "NFD"])
def test_accents_clear_the_hook(near, form):
    bad = [t for a in HOOKS for b in LETTERS for m in MARKS if near(t := unicodedata.normalize(form, a + b + m))]
    assert not bad, " ".join(bad)


def test_a_mark_below_is_passed_over(shaper):
    def width(text):
        return sum(g[1] for g in shaper.shape(text))

    for a in "ʃɗɠ":
        assert width(a + "ɪ\u031f\u0308") == width(a + "ɪ\u0308") >= width(a + "ɪ")
    assert width("ɠɪ\u0308") > width("ɠɪ")


def test_nothing_moves_without_an_accent(ttfont, ufo, shaper):
    """The advance of a hook before a plain letter is its own with its pair."""
    keys, _ = kern_clear.kern_lookup(ufo)
    for a in "ʃɗɠ":
        for b in "aɪəɔnlh":
            m, n = shaper.cmap[ord(a)], shaper.cmap[ord(b)]
            kern = next((ufo.kerning[k] for k in keys(m, n) if k in ufo.kerning), 0)
            assert [g[:2] for g in shaper.shape(a + b)] == [(m, ufo[m].width + kern), (n, ufo[n].width)], a + b


def test_the_short_hook(shaper, ufo_path):
    """ʃ and ſ before an accent they would meet, in the uprights."""
    def first(text, **kw):
        return shaper.shape(text, **kw)[0][0]

    upright = "Italic" not in ufo_path.stem
    for text in ("ʃɪ\u0303", "ʃĩ", "ʃï", "ʃɪ\u031f\u0303"):
        assert first(text) == ("uni0283.short" if upright else "uni0283"), text
    assert first("ſĩ") == ("longs.short" if upright else "longs")
    assert first("fɪ\u0303") == "f.short"
    assert first("ʃɪ") == first("ʃa\u0303") == "uni0283"
    assert first("ʃĩ", features={"smcp": True}) == "uni0283.sc"
