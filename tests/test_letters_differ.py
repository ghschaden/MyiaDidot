"""Letters a reader must tell apart are drawn apart.

Two characters of one alphabet drawn the same are listed in SAME with why;
any other pair of the Latin and IPA letters, of the Greek or of the Cyrillic
must differ (a recipe that loses its bar or hook leaves its base). The pairs
most often confused must differ clearly (CLEAR), as in the references.
Measured: the ink not shared, over the ink of both, centred on each other.
"""

import itertools
import unicodedata

import freetype
import numpy as np
import pytest

PX = 128
LEAST = 0.008  # the thinnest bar, the Bold's ƀ, is 0.011
APART = {"lI": 0.10, "vν": 0.2, "ʋυ": 0.2, "ʊυ": 0.2, "θɵ": 0.3, "ɸφ": 0.2, "ʃſ": 0.2, "ce": 0.07, "oɵ": 0.02,
         "nŋ": 0.05, "ɜɛ": 0.2, "ʒз": 0.1, "uʊ": 0.1, "hɦ": 0.05, "0O": 0.1, "1l": 0.1}
APART |= {"aɑ": 0.2, "ɣγ": 0.2, "ɣɤ": 0.2}
UPRIGHT = {"gɡ": 0.3, "ɛε": 0.2}  # the italics have one form for both
SAME = {
    "IꞮ XꞳ ÐĐƉꟇ ǝə Ɂʔ": "one form in print, told apart by their small letters or their use",
}
SAME_ITALIC = {"gɡ": "an italic g has the one-storey form already"}
# To be drawn apart (the designer, 2026-12-26: phonetic text needs its own forms; TODO.md)
OPEN_ITALIC = set()
OPEN = set()
# a and ɑ differ in the foot and the head of the stem alone, a smaller share of the heavier
# ink: in the Bold Italic a and o are only 0.21 apart by this measure
BOLD_ITALIC = {"aɑ": 0.12}


def drawn_same(style):
    table = SAME | (SAME_ITALIC | dict.fromkeys(OPEN_ITALIC) if "Italic" in style else {})
    return {frozenset(p) for row in table for word in row.split() for p in itertools.combinations(word, 2)}


@pytest.fixture(scope="module")
def pictures(otf_path):
    """{character: (its ink on a square, height, width, top, ink)}"""
    face = freetype.Face(str(otf_path))
    face.set_pixel_sizes(0, PX)
    out = {}

    def picture(ch):
        if ch not in out:
            face.load_char(ch, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
            bitmap, top = face.glyph.bitmap, face.glyph.bitmap_top
            ink = np.array(bitmap.buffer, np.uint8).reshape(bitmap.rows, bitmap.pitch)[:, :bitmap.width] / 255
            square = np.zeros((3 * PX, 4 * PX), np.float32)
            y, x = 2 * PX - top, 2 * PX - bitmap.width // 2
            square[y:y + bitmap.rows, x:x + bitmap.width] = ink
            out[ch] = square, bitmap.rows, bitmap.width, top, float(ink.sum())
        return out[ch]

    return picture


def difference(a, b):
    return min(float(np.abs(a[0] - np.roll(b[0], d, 1)).sum()) for d in (-2, -1, 0, 1, 2)) / (a[4] + b[4])


def test_no_two_letters_alike(pictures, shaper, ufo_path):
    alphabets = {"LATIN": [], "GREEK": [], "CYRILLIC": []}
    for u in shaper.cmap:
        ch = chr(u)
        script = unicodedata.name(ch, "").split(" ")[0]
        if (script in alphabets and unicodedata.category(ch) in ("Ll", "Lu", "Lo")
                and unicodedata.normalize("NFKD", ch) == ch):
            alphabets[script].append(ch)
    assert min(map(len, alphabets.values())) > 40
    alike = set()
    for letters in alphabets.values():
        for a, b in itertools.combinations(letters, 2):
            p, q = pictures(a), pictures(b)
            if any(abs(p[i] - q[i]) > 3 for i in (1, 2, 3)) or abs(p[4] - q[4]) > 0.05 * (p[4] + q[4]):
                continue
            if difference(p, q) < LEAST:
                alike.add(frozenset((a, b)))
    known = drawn_same(ufo_path.stem.split("-", 1)[-1])
    assert not alike - known, "drawn alike: " + " ".join(sorted("".join(sorted(p)) for p in alike - known))
    assert not known - alike, "no longer alike, take them off: " + " ".join("".join(sorted(p)) for p in known - alike)


def test_confusable_letters_are_apart(pictures, ufo_path):
    pairs = APART if "Italic" in ufo_path.stem else APART | UPRIGHT
    if "BoldItalic" in ufo_path.stem:
        pairs = pairs | BOLD_ITALIC
    near = {p: round(d, 3) for p, least in pairs.items() if (d := difference(*map(pictures, p))) < least}
    waiting = OPEN | (OPEN_ITALIC if "Italic" in ufo_path.stem else set())
    assert not set(near) - waiting, near
    assert waiting <= set(near), f"drawn apart now, take off the open ones: {waiting - set(near)}"


def test_the_two_a_of_phonetic_text(shaper):
    """Tagged as IPA, a is the two-storey one in the italics too, accented or not."""
    for text in ("a", "ã", "á"):
        assert shaper.shape(text, language="und-fonipa")[0][0] == "a.ipa", text
    assert shaper.shape("ɑ", language="und-fonipa")[0][0] == "uni0251"
