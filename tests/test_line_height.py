"""What stands over and under the letters keeps to its line.

The line height is the ascender plus the descender (hhea and typo, no gap).
Letters of the common alphabets lie inside it; only the capitals with two
marks (Vietnamese Ắ Ễ) rise over it, as in most fonts, and they and the
stacked marks of phonetic text keep off the line above and the line below.
"""

import unicodedata

import coverage
import pytest
from fontTools.pens.boundsPen import BoundsPen

HORN = 36  # units: the horn of Ư and the accents of Й ĺ, a hair over the line
ABOVE = ["\u0303\u0301", "\u0304\u0301", "\u0303\u0300", "\u0308\u0301", "\u0303\u0304", "\u0301"]
BELOW = ["\u0325", "\u0329", "\u0330", "\u032a", "\u0329\u0301", "\u0325\u0303"]


@pytest.fixture(scope="module")
def reach(ttfont, shaper):
    """The lowest and the highest ink of a text"""
    glyphs, boxes = ttfont.getGlyphSet(), {}

    def box(name):
        if name not in boxes:
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            boxes[name] = pen.bounds
        return boxes[name]

    def of(text):
        inks = [(box(n)[1] + dy, box(n)[3] + dy) for n, _, _, dy in shaper.shape(text) if box(n)]
        return min(i[0] for i in inks), max(i[1] for i in inks)

    return of


def test_one_line_height(ttfont):
    hhea, os2 = ttfont["hhea"], ttfont["OS/2"]
    assert (hhea.ascent, hhea.descent, hhea.lineGap) == (os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap)
    assert hhea.lineGap == 0


def test_common_letters_inside_the_line(ttfont, shaper, reach):
    top, foot = ttfont["hhea"].ascent, ttfont["hhea"].descent
    out = {}
    for ch in (chr(u) for u in sorted(coverage.common_letters()) if u in shaper.cmap):
        low, high = reach(ch)
        marks = [m for m in unicodedata.normalize("NFD", ch)[1:] if unicodedata.combining(m) == 230]
        if low < foot or high > top + HORN and not (ch.isupper() and len(marks) == 2):
            out[ch] = round(low), round(high)
    assert not out, out


def test_stacked_marks_keep_off_the_next_lines(ttfont, shaper, reach):
    """Over the line: under the baseline of the line above, by a descender's
    half; under it: clear of the capitals of the line below."""
    hhea = ttfont["hhea"]
    line, capital = hhea.ascent - hhea.descent, ttfont["OS/2"].sCapHeight
    texts = [chr(u) for u in coverage.common_letters() if u in shaper.cmap]
    texts += [c + m for c in "aeiouɛɔəɑyɨʉæœ" for m in ABOVE] + [c + m for c in "nmlrŋɲbdgʃʒɣ" for m in BELOW]
    high = {t: round(h) for t in texts if (h := reach(t)[1]) > line + hhea.descent / 2}
    low = {t: round(d) for t in texts if (d := reach(t)[0]) < capital - line}
    assert not high and not low, (high, low)
