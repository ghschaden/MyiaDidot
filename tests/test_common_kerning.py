"""The common pairs (scripts/common_kerning.py) stand in each style as its
table says, and come off again without a trace."""

import sys

import ufoLib2
from conftest import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
import common_kerning
import kern_clear


def test_tables_stand_and_come_off(ufo_path):
    font = ufoLib2.Font.open(ufo_path)
    kern_clear.undo(font)
    # (smallcaps.py's pairs came after the table)
    font.kerning = {p: v for p, v in font.kerning.items() if not any(x.endswith(".sc") for x in p)}
    record = dict(font.lib[common_kerning.KEY])
    common_kerning.off(font)
    assert common_kerning.KEY not in font.lib
    was = dict(font.kerning)
    common_kerning.on(font, *common_kerning.tables()[ufo_path.stem.split("-", 1)[-1]])
    assert font.lib[common_kerning.KEY] == record, "the table is not what the style was made with"
    assert common_kerning.before(font) == was
    common_kerning.off(font)
    assert dict(font.kerning) == was


def test_a_moved_side_leaves_its_kerned_pairs():
    font = ufoLib2.Font()
    for name, u in (("R", "R"), ("Racute", "\u0154"), ("v", "v"), ("a", "a"), ("aacute", "\u00e1")):
        font.newGlyph(name).unicode = ord(u)
    font.groups = {"public.kern1.R": ["R", "Racute"]}
    font.kerning = {("public.kern1.R", "v"): -30}
    common_kerning.on(font, {"Ra": 10}, {"R": 45})
    assert dict(font.kerning) == {("public.kern1.R", "v"): -75, ("public.kern1.R", "a"): 10,
                                  ("public.kern1.R", "aacute"): 10}
