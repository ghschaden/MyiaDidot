"""Marks below hang under a letter's tail, not on it (scripts/marks_below.py)."""

import marks_below
import ufoLib2


def test_no_mark_below_stands_on_a_tail(ufo_path):
    """The rule finds nothing left to move (ɻ̩ ɭ̩ ŋ̩)."""
    assert marks_below.finish(ufoLib2.Font.open(ufo_path)) == []


def test_syllabic_mark_clears_the_hook(ufo_path):
    font = ufoLib2.Font.open(ufo_path)
    names = {g.unicode: g.name for g in font if g.unicode}
    mark = font[names[0x329]]
    own = next(a for a in mark.anchors if a.name == "_Bottom")
    for c in "ɻɭŋ":
        at = next(a for a in font[names[ord(c)]].anchors if a.name == "Bottom")
        ink = marks_below.path_of(font, names[ord(c)]).bounds
        assert marks_below.path_of(font, mark.name, at.x - own.x, at.y - own.y).bounds[3] < ink[1], c


def test_every_ligature_has_its_carets(ufo_path):
    """GDEF: the cursor stands between the letters of a ligature."""
    from draft_ligatures import carets

    assert carets(ufoLib2.Font.open(ufo_path)) == []
