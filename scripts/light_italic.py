"""The Italic's letters as they were before their hairlines were made heavier,
for the Bold Italic.

    python scripts/light_italic.py store BEFORE_UFO   # the Italic before the change

The Italic's small letters got heavier hairlines on 2026-12-26
(reweight.HAIRLINES); the Bold Italic, stroked from the Italic, was to stay
as it was (the designer). Stroked from the heavier letters with that much
less gain, its letters came out a few units off, with new kinks. So
make_bold reads the letters as they were, from scripts/data/light-italic/:
every glyph the change reached (those reweighted, those derived from them,
composites whose parts moved), each with the fingerprint of the Italic's glyph
it stands for. A glyph of the Italic edited since has another
fingerprint: its stored form is left aside and named in the log, and the Bold
Italic follows the Italic again (look at its hairlines then: they gain
what the Italic's did). After an edit that is not meant for the Bold Italic:
store again, from the Italic of before the hairlines (commit 4ed133f8b).
"""

import hashlib
import re
import shutil
import sys
from pathlib import Path

import ufoLib2
from fontTools.ufoLib.filenames import userNameToFileName
from fontTools.ufoLib.glifLib import readGlyphFromString, writeGlyphToString
from ufoLib2.objects import Glyph

sys.path.insert(0, str(Path(__file__).resolve().parent))
from respace import SIDES_KEY  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts/data/light-italic"
HAIR_KEY = "org.myiadidot.hairlines"  # reweight's record on a glyph of the Italic
FOR_KEY = "org.myiadidot.standsFor"  # in a stored glyph: the fingerprint of the Italic's


def fingerprint(g):
    """a glyph's own outline, parts, width and anchors (a composite whose base alone changed follows it)"""
    return hashlib.sha1(repr((
        [[(round(p.x), round(p.y), p.type) for p in c.points] for c in g.contours],
        [(c.baseGlyph, [round(v, 4) for v in c.transformation]) for c in g.components],
        round(g.width), sorted((a.name or "", round(a.x), round(a.y)) for a in g.anchors),
    )).encode()).hexdigest()[:12]


def store(before, now=ROOT / "sources/MyiaDidot-Italic.ufo"):
    before, now = ufoLib2.Font.open(before), ufoLib2.Font.open(now)
    shutil.rmtree(DATA, ignore_errors=True)
    DATA.mkdir(parents=True)
    used, count = set(), 0
    for g in sorted(before, key=lambda g: g.name):
        if g.name not in now or fingerprint(g) == (new := fingerprint(now[g.name])):
            continue
        g.lib.clear()
        g.lib[FOR_KEY] = new
        g.lib[SIDES_KEY] = list(before.lib.get(SIDES_KEY, {}).get(g.name, (0, 0)))
        name = userNameToFileName(g.name, existing=used, suffix=".glif")
        used.add(name.lower())
        (DATA / name).write_text(writeGlyphToString(g.name, g, g.drawPoints))
        count += 1
    return count


def lighten(font):
    """font's (the Italic's) glyphs that have a stored form given it: outline, width, anchors;
    returns (names, names edited since)"""
    found = {}
    for path in sorted(DATA.glob("*.glif")):
        text = path.read_text()
        g = found[re.search(r'<glyph name="([^"]+)"', text)[1]] = Glyph()
        readGlyphFromString(text, g, g.getPointPen())
    same = {n for n, g in found.items() if n in font and fingerprint(font[n]) == g.lib[FOR_KEY]}
    # the side space each stood with (respace.sides_on, which make_bold takes off again)
    sides = {n: v for n, v in font.lib.get(SIDES_KEY, {}).items() if n not in same}
    sides |= {n: v for n in same if any(v := found[n].lib[SIDES_KEY])}
    if SIDES_KEY in font.lib:
        font.lib[SIDES_KEY] = dict(sorted(sides.items()))
    for g in font:  # the Italic's record, not for the Bold Italic
        g.lib.pop(HAIR_KEY, None)
    for name in same:
        g, old = font[name], found[name]
        g.contours[:], g.components[:] = old.contours, old.components
        g.width, g.anchors = old.width, old.anchors
    return sorted(same), sorted(set(found) - same)


def opened(source, ufo):
    """the UFO at source, which the one at ufo is made from, as its generator reads it"""
    font = ufoLib2.Font.open(source)
    if Path(ufo).stem.endswith("-BoldItalic"):
        lighten(font)
    return font


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "store":
        sys.exit(__doc__)
    print(f"{store(sys.argv[2])} glyphs stored in {DATA.relative_to(ROOT)}")
