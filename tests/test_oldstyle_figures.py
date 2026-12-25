"""Approved figure drawings, tabular inheritance and isolated regeneration."""

from copy import deepcopy

import pytest
import ufoLib2
from built_from import KEY, stamp
from conftest import ROOT
from glyph_lint import lint_glyph
from oldstyle_figures import FIGURES, finish
from quality.checks import construction
from respace import sides_off


@pytest.mark.parametrize("style", ("Regular", "Italic"))
def test_approved_figures_rebuild_and_tabular_forms_follow(style):
    font = ufoLib2.Font.open(ROOT / f'sources/MyiaDidot-{style}.ufo')
    sides_off(font)  # the drawings as approved, without the style's own sides (as style_write runs finish)
    if KEY in font['zerooldstyle.zero'].lib:
        stamp(font, 'zerooldstyle.zero', ['zerooldstyle'])  # recorded with the sides on
    names = [d + 'oldstyle' for d in FIGURES] + ['zerooldstyle.zero']
    affected = set(names + [n + '.tf' for n in names])
    before = deepcopy(font)
    for name in names:
        font[name].clearContours()
    finish(font)
    for name in affected:
        assert font[name] == before[name]
    for name in names:
        glyph = font[name]
        assert not construction(glyph)
        assert not lint_glyph(font, glyph)
        tab = font[name + '.tf']
        assert tab.width == font['zero'].width
        assert tab.components[0].baseGlyph == name
        assert tab.components[0].transformation[4] == round((tab.width-glyph.width)/2)
        assert glyph.anchors == before[name].anchors
        assert glyph.lib == before[name].lib
    assert all(font[n] == before[n] for n in font.keys() - affected)
    assert font.lib == before.lib
    finish(font)
    assert all(font[n] == before[n] for n in affected)
    # The descending 3/4/5 and curled 9 share the reviewed text band.
    for digit in ('three', 'four', 'five', 'nine'):
        bounds = font[digit+'oldstyle'].getBounds(font)
        assert abs(bounds[3]-905) <= 1
        assert abs(bounds[1]+380) <= 1


def test_other_styles_do_not_load_italic_drawings():
    for style in ('Bold', 'BoldItalic'):
        font = ufoLib2.Font.open(ROOT / f'sources/MyiaDidot-{style}.ufo')
        sides_off(font)
        before = deepcopy(font['nineoldstyle'])
        finish(font)
        assert font['nineoldstyle'] == before


def _bowl(font, name, rows=range(0, 260, 10)):
    """The widest run of the bowl's right side, on rows through its side
    (not its top or bottom)."""
    from derive import stems_at

    return max(b - a for y in rows for a, b in stems_at(font, name, y)[-1:])


def test_bold_reduced_figures_keep_weight_and_room():
    from quality.strokes import strokes

    font = ufoLib2.Font.open(ROOT / 'sources/MyiaDidot-Bold.ufo')
    sides_off(font)
    names = [d+'oldstyle' for d in FIGURES] + ['zerooldstyle.zero']
    before = {name: deepcopy(font[name]) for name in names}
    finish(font)
    assert all(font[name] == before[name] for name in names)
    _, measured = strokes(font, only=('threeoldstyle',))
    assert all(.80 <= ratio <= 1.10 for _, ratio, *_ in measured.values())
    # strokes.py's rows (20-60 % of the x-height) catch only the top of the
    # 5's descending bowl: its bowl is measured at its widest instead, as
    # heavy as the 3's and heavier than o's side
    five, three = _bowl(font, 'fiveoldstyle'), _bowl(font, 'threeoldstyle')
    assert .90 <= five / three <= 1.10
    assert five >= _bowl(font, 'o', (font.info.xHeight / 2,))
    glyph = font['fouroldstyle']
    left, _, right, _ = glyph.getBounds(font)
    assert left > 0 and glyph.width-right > 0
    assert glyph.width == 820
    assert all(not construction(font[name]) for name in names)


@pytest.mark.parametrize("style", ("Regular", "Italic", "Bold", "BoldItalic"))
def test_slashed_zeros_stand_as_the_zeros(style):
    """as wide as the zero, the ink where its ink is, in every form"""
    font = ufoLib2.Font.open(ROOT / f'sources/MyiaDidot-{style}.ufo')
    for zero, slash in (("zero", "zero.zero"), ("zero.tf", "zero.zero.tf"), ("zero.sc", "zero.zero.sc"),
                        ("zerooldstyle", "zerooldstyle.zero"), ("zerooldstyle.tf", "zerooldstyle.zero.tf")):
        a, b = font[zero], font[slash]
        assert a.width == b.width, slash
        assert abs(a.getBounds(font).xMin - b.getBounds(font).xMin) <= 1, slash
