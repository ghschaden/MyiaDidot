"""The blank glyphs' widths: parts of the em, the figures', the full stop's,
and in the bolds the word space of the style each is made from
(scripts/blank_spaces.py)."""

import sys
from pathlib import Path

import pytest
import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from blank_spaces import WORD_SPACE, widths  # noqa: E402

MADE_FROM = {"Regular": None, "Italic": None, "Bold": "Regular", "BoldItalic": "Italic"}


def style(name):
    return ufoLib2.Font.open(ROOT / "sources" / f"MyiaDidot-{name}.ufo")


@pytest.mark.parametrize("name", MADE_FROM)
def test_blank_widths(name):
    font = style(name)
    source = MADE_FROM[name] and style(MADE_FROM[name])
    wanted = widths(font, source)
    assert len(wanted) == 14, f"{name}: a blank glyph, or one it is measured by, is missing: {sorted(wanted)}"
    wrong = {n: (font[n].width, w) for n, w in wanted.items() if font[n].width != w}
    assert not wrong, f"{name}: blank glyphs (width, wanted): {wrong}"
    if name in ("Bold", "BoldItalic"):
        assert font["space"].width == WORD_SPACE.get(name, source["space"].width)
