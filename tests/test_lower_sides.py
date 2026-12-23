"""The letters' sides (data_*.LOWER_SIDES, respace.sides_on): what the lib
records is what the table gives on the letters as they stand without it, and
taking it off and on again changes nothing."""

import sys

import pytest
import ufoLib2
from conftest import ROOT, SOURCES

sys.path.insert(0, str(ROOT / "scripts"))
import respace
from data_bold import BOLD_LOWER_SIDES
from data_bold_italic import BOLD_ITALIC_LOWER_SIDES
from data_italic import ITALIC_LOWER_SIDES
from data_regular import LOWER_SIDES

TABLES = {"Regular": LOWER_SIDES, "Bold": BOLD_LOWER_SIDES, "Italic": ITALIC_LOWER_SIDES,
          "BoldItalic": BOLD_ITALIC_LOWER_SIDES}


def places(font):
    return {g.name: (g.width, [(p.x, p.y) for c in g.contours for p in c.points],
                     [tuple(c.transformation) for c in g.components], [(a.name, a.x, a.y) for a in g.anchors])
            for g in font}


@pytest.mark.parametrize("style", TABLES)
def test_sides_recorded_and_undone(style):
    font = ufoLib2.Font.open(SOURCES / f"MyiaDidot-{style}.ufo")
    before = places(font)
    done = respace.sides_off(font)
    letter = {"Italic": "f", "BoldItalic": "S"}.get(style, "o")
    bare = font[letter].width
    assert done and {n: list(v) for n, v in TABLES[style].items() if n in ("c", "e", "t", "S")}.items() <= done.items()
    respace.sides_again(font, done)
    assert places(font) == before
    assert font[letter].width - bare == sum(TABLES[style][letter])


@pytest.mark.parametrize("style", TABLES)
def test_capitals_and_the_letters_beside_each_other(style):
    """Π and И take H's side as Η and Н do; Ⅱ is two I as typed, whatever I's sides"""
    font = ufoLib2.Font.open(SOURCES / f"MyiaDidot-{style}.ufo")
    done, left = font.lib[respace.SIDES_KEY], TABLES[style]["H"][0]
    assert left < 0 and {done[n][0] for n in ("H", "Pi", "uni0418")} == {left}
    assert ("O" in done) == ("O" in TABLES[style])
    assert font["uni2161"].width == 2 * font["I"].width
    # Ή Ἰ, the sign before the letter: their right side is Η's and Ι's
    for name, base in (("Etatonos", "Eta"), ("uni1F28", "Eta"), ("uni1F38", "Iota")):
        letter = next(c for c in font[name].components if c.baseGlyph == base)
        assert font[name].width == letter.transformation[4] + font[base].width
    for ligature, letter in (("T_h", "T"), ("Q_u", "Q")):
        assert done.get(ligature, (0, 0))[0] == TABLES[style].get(letter, (0, 0))[0]
    respace.sides_off(font)
    assert font["uni2161"].width == 2 * font["I"].width
