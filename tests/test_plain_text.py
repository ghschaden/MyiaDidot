"""The build step for typed marks leaves plain text alone.

scripts/mark_anchors.py adds anchors, forms and kerning when a font is built.
The shaping report compiles both of its sides with the present step, so a
change of the step that moved plain text would show in neither. Here the font
as built is compared with one compiled from the same source without the step:
text without a combining mark is set the same, glyph by glyph.
"""

import sys
import unicodedata

import pytest
from conftest import ROOT
from shaping import golden_cases

sys.path.insert(0, str(ROOT / "scripts"))
import coverage  # noqa: E402
from font_builds import compiled_variant  # noqa: E402
from font_shaping import Shaper  # noqa: E402
from mark_kerning import LETTERS  # noqa: E402


@pytest.fixture(scope="module")
def plain(ufo_path):
    return Shaper(compiled_variant(ufo_path, "plain_otf"))


def test_plain_text_is_set_as_without_the_step(shaper, plain):
    def marked(text):
        return any(unicodedata.combining(c) for c in unicodedata.normalize("NFC", text))

    cases = [(unicodedata.normalize("NFC", t), f, lang) for t, f, lang in golden_cases() if not marked(t)]
    signs = [c for c in map(chr, shaper.cmap) if ord(c) < 0x2100 and unicodedata.category(c)[0] in "NPS"]
    chars = sorted(map(chr, coverage.common_letters() & set(shaper.cmap))) + signs
    # the hooks make room for an accent, on purpose (mark_kerning.py)
    hooks = {c for c in LETTERS if ord(c) > 0x7F}
    accented = {c for c in chars if len(unicodedata.normalize("NFD", c)) > 1}
    cases += [("".join(a + b for a in chars[i::20] if not {a, b} & hooks or not {a, b} & accented) + b, {}, None)
              for b in chars for i in range(20)]
    assert len(cases) > 10000
    moved = [t for t, f, lang in cases if shaper.shape(t, f, language=lang) != plain.shape(t, f, language=lang)]
    assert not moved, f"{len(moved)} texts set otherwise: {moved[:5]}"


def test_the_step_is_seen(shaper, plain):
    """The two fonts do differ where they should: a mark on ʃ."""
    assert shaper.shape("ʃ\u0301") != plain.shape("ʃ\u0301")
