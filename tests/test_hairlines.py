"""No hairline too thin to print.

README names 9 pt as the smallest size in print. There the letters' thinnest
strokes are at least LETTER millimetres, and those of the superior figures and
letters, set beside them, no thinner than one dot of a 600 dpi printer (DOT).
Measured on the outlines filled at 512 pixels to the em: at each point of the
ink the shortest of four chords (across, up, both diagonals), of these the
narrowest but five per cent (a stroke's tapering end is thinner anywhere).
"""

import freetype
import numpy as np
import pytest

PX = 512
LONGEST = 40  # pixels each way
SIZE = 9 * 25.4 / 72  # 9 pt in millimetres
LETTER, DOT = 0.055, 25.4 / 600
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789αβγδεζηθικλμνξοπρστυφχψωбгдежзийлфцшщъыьэюя"
SUPERIORS = "⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉ªºʰʲʷⁿˡˠˤ"


def runs(ink, dy, dx):
    """At each point of the ink, the length in steps of the chord through it"""
    def one_way(dy, dx):
        out, reach = np.zeros(ink.shape, int), ink.astype(int)
        for _ in range(LONGEST):  # a longer chord is no hairline
            out += reach
            reach = np.roll(reach, (dy, dx), (0, 1)) * ink
        return out

    return one_way(dy, dx) + one_way(-dy, -dx) - 1


def narrowest(ink):
    """in pixels; the ink has an empty margin"""
    chords = [runs(ink, dy, dx) * length for dy, dx, length in ((0, 1, 1), (1, 0, 1), (1, 1, 2**0.5), (1, -1, 2**0.5))]
    return float(np.percentile(np.minimum.reduce(chords)[ink], 5))


@pytest.fixture(scope="module")
def thinnest(otf_path):
    """millimetres at 9 pt"""
    face = freetype.Face(str(otf_path))
    face.set_pixel_sizes(0, PX)

    def of(ch):
        face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        b = face.glyph.bitmap
        ink = np.array(b.buffer, np.uint8).reshape(b.rows, b.pitch)[:, :b.width] > 127
        return narrowest(np.pad(ink, 1)) / PX * SIZE

    return of


def test_letters_and_figures(thinnest):
    thin = {c: round(v, 4) for c in LETTERS if (v := thinnest(c)) < LETTER}
    assert not thin, thin


def test_superiors_and_inferiors(thinnest, shaper):
    thin = {c: round(v, 4) for c in SUPERIORS if ord(c) in shaper.cmap and (v := thinnest(c)) < DOT}
    assert not thin, thin


def test_a_hairline_is_measured():
    ink = np.zeros((60, 60), bool)
    ink[5:55, 5:25] = ink[5:55, 40:55] = ink[30:33, 20:45] = True
    assert narrowest(ink) >= 3
    ink = np.zeros((60, 60), bool)
    ink[10:13, 5:55] = True
    assert 2 * 2**0.5 <= narrowest(ink) <= 3  # its corners, on the diagonal
