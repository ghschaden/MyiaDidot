"""Capitals beside quotes and hyphens: the white against the references'.

    python scripts/quality/sign_pairs.py STYLE FONT.otf

pairs.py and test_latin_pairs measure letters by the rows where they face
each other; a hyphen or a quote faces a capital in none, and collisions.py
finds only signs too near. Here the white is the plain one between the two
inks' extremes, kerning on, less the same of H beside the sign, in
thousandths of the em. Listed: the pairs outside the references' range.
Myia's italics lean, so do the references'.
"""

import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import italic_kerning  # noqa: E402

PAIRS = ("T-", "V-", "W-", "Y-", "-T", "-V", "-W", "-Y", "“A", "‘A", "A”", "A’")
MARGIN = 5  # thousandths of the em past the range


def whites(path):
    font = TTFont(path)
    cmap, glyphs, em = font.getBestCmap(), font.getGlyphSet(), font["head"].unitsPerEm
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def white(pair):
        buf = hb.Buffer()
        buf.add_str(pair)
        buf.guess_segment_properties()
        hb.shape(shaper, buf)
        left, right = (BoundsPen(glyphs) for _ in pair)
        glyphs[cmap[ord(pair[0])]].draw(left)
        glyphs[cmap[ord(pair[1])]].draw(right)
        return (buf.glyph_positions[0].x_advance - left.bounds[2] + right.bounds[0]) * 1000 / em

    return {p: white(p) - white("".join("H" if c.isalpha() else c for c in p)) for p in PAIRS}


def outside(style, otf):
    """{pair: thousandths of the em past the references' range (+ loose)}"""
    mine = whites(otf)
    refs = [whites(p) for p in italic_kerning.references(style)]
    out = {}
    for pair, w in mine.items():
        low, high = min(r[pair] for r in refs), max(r[pair] for r in refs)
        off = w - high if w > high else w - low if w < low else 0
        if abs(off) > MARGIN:
            out[pair] = round(off)
    return out


if __name__ == "__main__":
    print(outside(*sys.argv[1:]) or "none outside the references' range")
