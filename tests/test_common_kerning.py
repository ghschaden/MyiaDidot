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


def test_accented_letters_take_a_plain_letters_kern():
    """a g kerned by its glyphs is kerned in âg too; à's group keeps its own."""
    font = ufoLib2.Font()
    for ch in "agvâà":
        font.newGlyph(f"uni{ord(ch):04X}").unicode = ord(ch)
    a, g, v, acirc, agrave = (f"uni{ord(ch):04X}" for ch in "agvâà")
    font.groups = {"public.kern1.a": [a, acirc, agrave], "public.kern2.agrave": [acirc, agrave]}
    font.kerning = {(a, g): -56, (v, a): 20}
    common_kerning.on(font, {})
    assert dict(font.kerning) == {(a, g): -56, (acirc, g): -56, (agrave, g): -56, (v, a): 20}
    common_kerning.off(font)
    assert dict(font.kerning) == {(a, g): -56, (v, a): 20}


def test_an_accented_letter_named_itself_leaves_its_group():
    font = ufoLib2.Font()
    for name, u in (("L", "L"), ("Lcaron", "\u013d"), ("T", "T")):
        font.newGlyph(name).unicode = ord(u)
    font.groups = {"public.kern1.L": ["L", "Lcaron"], "public.kern2.T": ["T"]}
    font.kerning = {("public.kern1.L", "public.kern2.T"): -140}
    common_kerning.on(font, {"\u013dT": 53})
    assert dict(font.kerning) == {("public.kern1.L", "public.kern2.T"): -140, ("Lcaron", "public.kern2.T"): -87}


def test_an_entry_against_the_accented_group_is_carried():
    font = ufoLib2.Font()
    for ch in "ta\u0165\u00e0":
        font.newGlyph(f"uni{ord(ch):04X}").unicode = ord(ch)
    t, a, tcaron, agrave = (f"uni{ord(ch):04X}" for ch in "ta\u0165\u00e0")
    font.groups = {"public.kern2.a": [a], "public.kern2.agrave": [agrave]}
    font.kerning = {(t, "public.kern2.a"): 10, (t, "public.kern2.agrave"): 10}
    common_kerning.on(font, {})
    assert font.kerning[tcaron, "public.kern2.a"] == font.kerning[tcaron, "public.kern2.agrave"] == 10


def test_an_accented_second_letter_moves_alone():
    """F ĩ opened leaves F n, on top of what the group gets; Væ leaves Va."""
    font = ufoLib2.Font()
    for ch in "FinVa\u0129\u00e6":
        font.newGlyph(f"uni{ord(ch):04X}").unicode = ord(ch)
    F, i, n, V, a, itilde, ae = (f"uni{ord(ch):04X}" for ch in "FinVa\u0129\u00e6")
    font.groups = {"public.kern2.i": [i, n, itilde], "public.kern2.a": [a, ae]}
    font.kerning = {(V, "public.kern2.a"): -90}
    common_kerning.on(font, {"F\u0129": 15, "Fi": 4, "V\u00e6": -80})
    assert dict(font.kerning) == {(F, "public.kern2.i"): 4, (F, itilde): 19,
                                  (V, "public.kern2.a"): -90, (V, ae): -170}
    common_kerning.off(font)
    assert dict(font.kerning) == {(V, "public.kern2.a"): -90}


def test_an_entry_for_one_shape_leaves_the_rest_of_the_group():
    """„Ъ= moves Ъ and a letter with its outline, not Т, which shares the group."""
    font = ufoLib2.Font()
    for ch, box in (("\u201e", (0, 200)), ("\u042a", (0, 700)), ("\u0422", (100, 700)), ("\u0402", (0, 700))):
        g = font.newGlyph(f"uni{ord(ch):04X}")
        g.unicode, g.width = ord(ch), 800
        pen = g.getPen()
        pen.moveTo((box[0], 0))
        for at in ((box[1], 0), (box[1], 700), (box[0], 700)):
            pen.lineTo(at)
        pen.closePath()
    low, hard, te, dje = (f"uni{ord(ch):04X}" for ch in "\u201e\u042a\u0422\u0402")
    font.groups = {"public.kern2.x": [hard, te, dje]}
    font.kerning = {(low, "public.kern2.x"): -10}
    common_kerning.on(font, {"\u201e\u042a=": -200})
    assert dict(font.kerning) == {(low, "public.kern2.x"): -10, (low, hard): -210, (low, dje): -210}
    common_kerning.off(font)
    assert dict(font.kerning) == {(low, "public.kern2.x"): -10}
