"""The widths of the blank glyphs, one rule for the four styles.

    python scripts/blank_spaces.py UFO      (the Regular's, in place)

The em space, the en space and their fractions are parts of the em; the
figure space is as wide as a tabular figure, the punctuation space as the
full stop; the no-break space is the word space, the narrow no-break
space the thin space. The word, thin and hair spaces of the bolds are
those of the style each is made from (the designer, 2026-12-25,
proofs/2026-12/bold-word-space-2026-12-25.pdf), but the Bold Italic's
word space, a little narrower than the Italic's (2026-12-26, WORD_SPACE): the emboldening adds its
advance to every glyph, to the blank ones as well, and the Bold's em space
stood wider than the em.

make_italic.py and make_bold.py call set_widths last, on the final figures
and full stop: what a recipe builds on the space before that is as it was.
tests/test_blank_spaces.py holds the styles to it.
"""

import sys

import ufoLib2

EM_PARTS = {"uni2000": 2, "uni2001": 1, "uni2002": 2, "uni2003": 1, "uni2004": 3, "uni2005": 4, "uni2006": 6}
OWN = ("space", "uni2009", "uni200A")  # drawn in the Regular and the Italic, the bolds' taken from them

# halfway from the Italic's 554 to the references' widest, 517 (the designer, 2026-12-26,
# proofs/2026-12/leftover-pairs-word-space-trial-2026-12-26.pdf)
WORD_SPACE = {"BoldItalic": 535}


def widths(font, source=None):
    """{blank glyph: its width}; source: the style a bold is made from.
    A partial run (--only) holds some glyphs only: a blank is left out
    where it, or the glyph it is measured by, is absent."""
    source = source or font
    as_wide_as = {
        **{n: (source, n) for n in OWN},
        "nonbreakingspace": (source, "space"),
        "uni202F": (source, "uni2009"),
        "uni2007": (font, "zero.tf"),
        "uni2008": (font, "period"),
    }
    out = {n: round(font.info.unitsPerEm / part) for n, part in EM_PARTS.items() if n in font}
    out.update({n: f[like].width for n, (f, like) in as_wide_as.items() if n in font and like in f})
    if source is not font and source.info.italicAngle:  # (the Bold Italic, made from the Italic)
        out.update({n: WORD_SPACE["BoldItalic"] for n in ("space", "nonbreakingspace") if n in out})
    return out


def set_widths(font, source=None):
    for name, width in widths(font, source).items():
        font[name].width = width


if __name__ == "__main__":
    ufo = ufoLib2.Font.open(sys.argv[1])
    set_widths(ufo)
    ufo.save()
