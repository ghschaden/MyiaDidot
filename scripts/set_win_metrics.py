"""Set OS/2 usWinAscent/usWinDescent to what the family's text reaches.

    python scripts/set_win_metrics.py UFO...

Windows programs may cut off what stands outside the win metrics, so they
cover every glyph and the letters with the marks typed after them that are in
use (stacks()): any letter of the alphabet or the IPA with one mark below (y̥
ɣ̥ ʝ̥), and capitals and tall letters with a length or nasal mark and a tone on
it (l̄́ β̃́). Not covered, as in Charis SIL and Gentium: two marks below a letter
with a tail (ŋ̩̥), a ring or a circumflex with another accent on a tall letter
(k̊́), a comma below a tail. Room for these would be paid in every line by the
programs that take their line spacing from these values.

All the UFOs given (the styles of one family) get the same values, the
largest over all of them, so the styles keep one line spacing on Windows.
Line spacing elsewhere comes from the typo/hhea values (USE_TYPO_METRICS)
and is not affected. Measured on the fonts as compiled, with what
mark_anchors.py adds at build time (about a minute when they are not cached).
tests/test_win_metrics.py.
"""

import sys
import unicodedata
from pathlib import Path

import ufoLib2
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.ttLib import TTFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from font_builds import compiled_variant  # noqa: E402
from font_shaping import Shaper  # noqa: E402

LOWER = "abcdefghijklmnopqrstuvwxyzæçðøħŋœβθχ" + "".join(map(chr, range(0x250, 0x2B0)))
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TALL = "bdfhklɓɗɖɦɬɮʃʎʔʕβðθ"
BELOW = [chr(u) for u in (*range(0x316, 0x31B), *range(0x31C, 0x321), *range(0x323, 0x326), *range(0x329, 0x334),
                          *range(0x339, 0x33D))]
TONES = [a + b for a in "\u0304\u0303" for b in "\u0301\u0300"]


def stacks(cmap):
    """The letters with marks that the limits have to hold, of those in the font."""
    texts = [c + m for c in LOWER + UPPER for m in BELOW] + [c + t for c in TALL + UPPER for t in TONES]
    return [t for t in texts if all(ord(c) in cmap for c in t)]


def reach(path):
    """The lowest and the highest point of the compiled font's glyphs and stacks."""
    font, shaper = TTFont(path), Shaper(path)
    glyphs, bounds = font.getGlyphSet(), {}
    for name in font.getGlyphOrder():
        pen = ControlBoundsPen(glyphs)
        glyphs[name].draw(pen)
        if pen.bounds:
            bounds[name] = pen.bounds[1], pen.bounds[3]
    low, high = min(b[0] for b in bounds.values()), max(b[1] for b in bounds.values())
    for text in stacks(shaper.cmap):
        for name, _, _, dy in shaper.shape(unicodedata.normalize("NFC", text)):
            if name in bounds:
                low, high = min(low, bounds[name][0] + dy), max(high, bounds[name][1] + dy)
    return low, high


def main():
    ufos = [(path, ufoLib2.Font.open(path)) for path in sys.argv[1:]]
    found = [reach(compiled_variant(Path(path), "test_otf")) for path, _ in ufos]
    asc, desc = round(max(high for _, high in found)), round(-min(low for low, _ in found))
    for path, ufo in ufos:
        old = ufo.info.openTypeOS2WinAscent, ufo.info.openTypeOS2WinDescent
        ufo.info.openTypeOS2WinAscent, ufo.info.openTypeOS2WinDescent = asc, desc
        if old != (asc, desc):
            ufo.save()
        print(f"{path}: win {asc}/{desc} (was {old[0]}/{old[1]})")


if __name__ == "__main__":
    main()
