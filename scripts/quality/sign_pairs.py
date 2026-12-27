"""Capitals beside quotes and hyphens: the white against the references'.

    python scripts/quality/sign_pairs.py STYLE FONT.otf

pairs.py and test_latin_pairs measure letters by the rows where they face
each other; a hyphen or a quote faces a capital in none, and collisions.py
finds only signs too near. Here the white is the plain one between the two
inks' extremes, kerning on, less the same of H beside the sign, in
thousandths of the em. Listed: the pairs outside the references' range.
Myia's italics lean, so do the references'. Most references leave Greek and
Cyrillic capitals unkerned there: a letter with a Latin twin (Т: T) may
stand as either does in them. The hyphen pairs are measured again with case
on ("T- case"), against the references' case forms (most have none: their
plain hyphen).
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
TWINS = {"Т": "T", "Τ": "T", "У": "Y", "Υ": "Y", "Ѵ": "V"}
PAIRS += tuple(p for c in (*TWINS, "Г", "Γ") for p in (f"{c}-", f"-{c}"))
TWINS |= dict(zip("АВЕКМНОРСХЅІЈΑΒΕΖΗΙΚΜΝΟΡΧ", "ABEKMHOPCXSIJABEZHIKMNOPX"))
TWINS["Є"] = "C"  # the uprights' is C with a bar (2026-12-27)
MARGIN = 5  # thousandths of the em past the range
# the other capitals beside a hyphen, held less closely. Not measured: Ў, У's
# with its breve the outermost ink
MORE = tuple(p for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZАБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЋЉЊЏЄІЇЈЅҐ"
             "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ" for p in (f"{c}-", f"-{c}") if p not in PAIRS)
MORE_MARGIN = 10
# tight only by a tail or foot below the hyphen, the white at its height being
# plain (no fault: the designer's sheet of 2026-12-23)
LOW = ("-Д", "-Δ")
# loose only by the letters' extremes: at the hyphen's height J's stem and Z's foot are at the
# references' near edge (approved with proofs/2026-12/sign-pairs-trial-2026-12-26.pdf); up to this far
OPENED = {"Italic": ("-J", "-Ј", "Z-", "Ζ-"), "BoldItalic": ("-J", "-Ј")}
OPENED_MAX = 35


def whites(path):
    font = TTFont(path)
    cmap, glyphs, em = font.getBestCmap(), font.getGlyphSet(), font["head"].unitsPerEm
    order = font.getGlyphOrder()
    shaper = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))

    def white(pair, features):
        buf = hb.Buffer()
        buf.add_str(pair)
        buf.guess_segment_properties()
        hb.shape(shaper, buf, features)
        left, right = (BoundsPen(glyphs) for _ in pair)
        glyphs[order[buf.glyph_infos[0].codepoint]].draw(left)
        glyphs[order[buf.glyph_infos[1].codepoint]].draw(right)
        return (buf.glyph_positions[0].x_advance - left.bounds[2] + right.bounds[0]) * 1000 / em

    def less_h(pair, features):
        return white(pair, features) - white("".join("H" if c.isalpha() else c for c in pair), features)

    pairs = [p for p in PAIRS + MORE if all(ord(c) in cmap for c in p)]
    return ({p: less_h(p, {}) for p in pairs}
            | {f"{p} case": less_h(p, {"case": True}) for p in pairs if "-" in p})


def outside(style, otf):
    """{pair: thousandths of the em past the references' range (+ loose)}"""
    mine = whites(otf)
    refs = [whites(p) for p in italic_kerning.references(style)]
    out = {}
    for pair, w in mine.items():
        letters, case = pair.removesuffix(" case"), pair[len(pair.removesuffix(" case")):]
        twin = "".join(TWINS.get(c, c) for c in letters) + case
        theirs = [r[p] for r in refs for p in {pair, twin} if p in r]
        low, high = min(theirs), max(theirs)
        off = w - high if w > high else w - low if w < low else 0
        if off < 0 and letters in LOW:
            continue
        if 0 < off <= OPENED_MAX and letters in OPENED.get(style, ()):
            continue
        if abs(off) > (MARGIN if letters in PAIRS else MORE_MARGIN):
            out[pair] = round(off)
    return out


if __name__ == "__main__":
    print(outside(*sys.argv[1:]) or "none outside the references' range")
