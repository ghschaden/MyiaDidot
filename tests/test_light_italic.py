"""The Bold Italic is made from the Italic's letters as before their heavier
hairlines (scripts/light_italic.py): each stored form still stands for the
Italic's glyph as it is, and brings nothing of the Italic's record along."""

import sys

import ufoLib2
from conftest import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import light_italic


def test_stored_forms_stand_for_the_italic():
    font = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Italic.ufo")
    heavier = {g.name for g in font if light_italic.HAIR_KEY in g.lib}
    light, edited = light_italic.lighten(font)
    assert not edited, ("Italic glyphs edited since their light form was stored; the Bold Italic now follows the "
                        f"edit: look at it there, then delete their files in scripts/data/light-italic: {edited}")
    assert heavier <= set(light)
    assert not any(light_italic.HAIR_KEY in g.lib for g in font)


def test_an_edited_glyph_is_left_as_it_is():
    font = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Italic.ufo")
    font["e"].width += 7
    width = font["e"].width
    light, edited = light_italic.lighten(font)
    assert edited == ["e"] and "e" not in light and font["e"].width == width
