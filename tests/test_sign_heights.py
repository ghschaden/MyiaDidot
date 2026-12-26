"""Dashes, signs and accents stand at matching heights in the four styles.

A line may change style in the middle of a sum or between two dashes. The
signs of LEVEL have their middle at one height in all four; every other sign
of a bold has its source's height, up to the weight added: its middle where
the source's is, or its foot on the same line (stops). Accents: one height on
the same letter in all four.
"""

import unicodedata

import pytest
from conftest import SOURCES
from font_builds import compiled_variant
from font_shaping import Shaper
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

LEVEL = "-\u2010\u2013\u2014\u2212+=\u00d7<>\u00ab\u00bb\u2039\u203a\u2022@\u20ac~^"
SIGNS = LEVEL + "()[]{}|/\u201c\u201d\u2018\u2019.,:;\u00b7*\u2020\u2021%#&$\u00a3\u00a5\u00a7\u00b6_\u00bf\u00a1?!\u00f70123456789"
MARKS = "\u0300\u0301\u0302\u0303\u0304\u0306\u0307\u0308\u030a\u030b\u030c\u0323\u0327\u0328\u0331"
MIDDLE, FOOT = 12, 8  # units
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
# "the bolds' upper dot stands 50 units further from the bar than the lower
# one: candidate, 2026-12-26 (TODO.md)"
CANDIDATE = {"\u00f7"}


@pytest.fixture(scope="module")
def heights():
    """{style: f(text) -> (foot, top) of the last glyph's ink}"""
    out = {}
    for style in STYLES:
        path = compiled_variant(SOURCES / f"MyiaDidot-{style}.ufo", "test_otf")
        glyphs, shaper = TTFont(path).getGlyphSet(), Shaper(path)

        def height(text, glyphs=glyphs, shaper=shaper):
            name, _, _, dy = shaper.shape(text)[-1]
            pen = BoundsPen(glyphs)
            glyphs[name].draw(pen)
            return pen.bounds[1] + dy, pen.bounds[3] + dy

        out[style] = height
    return out


def middle(box):
    return (box[0] + box[1]) / 2


def test_level_signs_in_all_styles(heights):
    off = {}
    for ch in LEVEL:
        at = [middle(heights[s](ch)) for s in STYLES]
        if max(at) - min(at) > MIDDLE:
            off[ch] = at
    assert not off, off


def test_bold_signs_at_their_sources_height(heights):
    off = set()
    for source, bold in (("Regular", "Bold"), ("Italic", "BoldItalic")):
        for ch in SIGNS:
            a, b = heights[source](ch), heights[bold](ch)
            foot = abs(a[0] - b[0]) <= FOOT and ch not in "\u00f7"
            if abs(middle(a) - middle(b)) > MIDDLE and not foot:
                off.add(ch)
    assert not off - CANDIDATE, off - CANDIDATE
    assert off >= CANDIDATE, f"mended, take off CANDIDATE: {CANDIDATE - off}"


def test_accents_in_all_styles(heights):
    off = {}
    for letter in "xH":  # x: few precomposed forms
        for mark in MARKS:
            if len(unicodedata.normalize("NFC", letter + mark)) < 2:
                continue  # one glyph: the letter would be measured too
            at = [middle(heights[s](letter + mark)) for s in STYLES]
            if max(at) - min(at) > MIDDLE:
                off[letter + mark] = at
    assert not off, off

