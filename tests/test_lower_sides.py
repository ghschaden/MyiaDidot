"""The lowercase's sides (data_*.LOWER_SIDES, respace.sides_on): what the lib
records is what the table gives on the letters as they stand without it, and
taking it off and on again changes nothing."""

import sys

import pytest
import ufoLib2
from conftest import ROOT, SOURCES

sys.path.insert(0, str(ROOT / "scripts"))
import respace
from data_bold import BOLD_LOWER_SIDES
from data_italic import ITALIC_LOWER_SIDES
from data_regular import LOWER_SIDES

TABLES = {"Regular": LOWER_SIDES, "Bold": BOLD_LOWER_SIDES, "Italic": ITALIC_LOWER_SIDES}


def places(font):
    return {g.name: (g.width, [(p.x, p.y) for c in g.contours for p in c.points],
                     [tuple(c.transformation) for c in g.components], [(a.name, a.x, a.y) for a in g.anchors])
            for g in font}


@pytest.mark.parametrize("style", TABLES)
def test_sides_recorded_and_undone(style):
    font = ufoLib2.Font.open(SOURCES / f"MyiaDidot-{style}.ufo")
    before = places(font)
    done = respace.sides_off(font)
    bare = font["o" if style != "Italic" else "f"].width
    assert done and {n: list(v) for n, v in TABLES[style].items() if n in ("c", "e", "t")}.items() <= done.items()
    respace.sides_again(font, done)
    assert places(font) == before
    assert font["o" if style != "Italic" else "f"].width - bare == sum(TABLES[style]["o" if style != "Italic" else "f"])


def test_the_bold_italic_has_none():
    assert respace.SIDES_KEY not in ufoLib2.Font.open(SOURCES / "MyiaDidot-BoldItalic.ufo").lib
