"""Small capitals: import drafts, build the rest, write smcp/c2sc.

    python scripts/smallcaps.py UFO --drafts DRAFT.ufo   # import new drafts
    python scripts/smallcaps.py UFO                      # rebuild derived parts

Small caps are named after the lowercase letter ("a.sc"; "idotaccent.sc"
for İ, whose lowercase is two characters). They come in four kinds:

* drafts: outlines from scripts/smallcaps_draft.py (FontForge), imported
  once and then edited by hand; marked with lib key DRAFT_KEY until someone
  clears it after review. Existing outlines are never overwritten.
* aliases: a capital that is a single component of another (Α -> A,
  А -> A) gives a small cap that is a component of the other's small cap.
* accented: from the capital's decomposition, on the small-cap base, with
  lowercase accents raised to the small-cap height (scripts/composites.py).
* specials: ß, ı, ĳ, ſ, ĸ, Latvian comma accents, Ľ, ǭ.
* signs: & ? ! ¿ ¡, brackets and lining figures at the small-cap height
  (build_signs), made again on every run from the style's own full-size ones.

The quotes stay at full size (the designer, 2026-12-23).

Anchors of drafts are derived from the capital's, scaled horizontally;
kerning between capitals is copied to their small caps, scaled. The OpenType
code is the block between the BEGIN/END markers in features.fea.
"""

import argparse
import cmath
import math
import sys
import unicodedata
from pathlib import Path

import ufoLib2
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arithmetic  # noqa: F401  (first: AVX2 at most, before numpy loads)
import private_letters
from accepted import acceptances, carry
from composites import NARROW_SC, SPECIAL, Builder

CAP_HEIGHT = 1434
X_HEIGHT = 884
LC_STEM, UC_STEM = 164, 208
DRAFT_KEY = "org.myiadidot.smallcapDraft"
HEIGHT_KEY = "org.myiadidot.smallcapHeight"  # in the UFO's lib
DEFAULT_HEIGHT = 960

# A capital before a small cap (smcp text: P a.sc r.sc ...): most
# references leave these unkerned, so only the pairs outside the
# references' range are kerned, just inside it (final values, measured per
# style by scripts/quality/capsc_pairs.py; rerun it after changing capitals,
# small caps or their spacing). Greek and Yĵ against two references only.
CAP_SC_KERNING = {
    "Regular": {
        ("public.kern1.T", "public.kern2.J.sc"): 113,  # Tj
        ("public.kern1.F", "public.kern2.J.sc"): 107,  # Fj
        ("public.kern1.Alpha", "public.kern2.Tau.sc"): -52,  # Ατ
        ("public.kern1.Rho", "public.kern2.Deltagreek.sc"): -54,  # Ρδ
        ("public.kern1.Tau", "public.kern2.Alpha.sc"): -55,  # Τα
        ("public.kern1.Lambda", "public.kern2.Tau.sc"): -58,  # Λτ
        ("public.kern1.Nu", "public.kern2.Deltagreek.sc"): -58,  # Νδ
        ("public.kern1.T", "public.kern2.AE.sc"): -78,  # Tæ
        ("public.kern1.Alpha", "public.kern2.Psi.sc"): -84,  # Αψ
        ("public.kern1.R", "public.kern2.Y.sc"): -84,  # Ry
        ("public.kern1.Lambda", "public.kern2.Psi.sc"): -89,  # Λψ
    },
    "Italic": {
        # (B and R less by what their right sides gained, 2026-12-26: as far as they were)
        ("public.kern1.S", "public.kern2.Y.sc"): 94,  # Sy
        ("public.kern1.A", "public.kern2.Y.sc"): 68,  # Ay
        ("public.kern1.T", "public.kern2.J.sc"): 53,  # Tj
        ("public.kern1.R", "public.kern2.C.sc"): 148,  # Rc
        ("public.kern1.S", "public.kern2.V.sc"): 56,  # Sv
        ("public.kern1.L", "public.kern2.T.sc"): 57,  # Lt
        ("public.kern1.B", "public.kern2.Y.sc"): 112,  # By
        ("public.kern1.R", "public.kern2.U.sc"): 113,  # Ru
        ("public.kern1.B", "public.kern2.V.sc"): 75,  # Bv
        ("public.kern1.R", "public.kern2.V.sc"): 17,  # Rv
    },
    "Bold": {
        ("public.kern1.F", "public.kern2.J.sc"): 46,  # Fj
        ("public.kern1.S", "public.kern2.Y.sc"): -47,  # Sy
        ("public.kern1.F", "public.kern2.A.sc"): -55,  # Fa
        ("public.kern1.V", "public.kern2.J.sc"): -56,  # Vj
        ("public.kern1.W", "public.kern2.J.sc"): -56,  # Wj (W split from V's group 2026-11-13)
        ("public.kern1.A", "public.kern2.T.sc"): -59,  # At
        ("public.kern1.V", "public.kern2.A.sc"): -59,  # Va
        ("public.kern1.W", "public.kern2.A.sc"): -59,  # Wa
        ("public.kern1.R", "public.kern2.Y.sc"): -60,  # Ry
        ("public.kern1.Y", "public.kern2.J.sc"): -65,  # Yĵ
        ("public.kern1.T", "public.kern2.A.sc"): -71,  # Ta
        ("public.kern1.A", "public.kern2.V.sc"): -114,  # Av
        ("public.kern1.F", "public.kern2.AE.sc"): -141,  # Fæ
        ("public.kern1.T", "public.kern2.AE.sc"): -141,  # Tæ
    },
    "BoldItalic": {
        ("public.kern1.R", "public.kern2.C.sc"): 128,  # Rc
        ("public.kern1.B", "public.kern2.Y.sc"): 109,  # By
        ("public.kern1.R", "public.kern2.U.sc"): 82,  # Ru
        ("public.kern1.P", "public.kern2.Y.sc"): 53,  # Py
        ("public.kern1.B", "public.kern2.V.sc"): 67,  # Bv
        ("public.kern1.N", "public.kern2.AE.sc"): -48,  # Næ
        ("public.kern1.U", "public.kern2.O.sc"): -49,  # Uo
        ("public.kern1.U", "public.kern2.C.sc"): -51,  # Uc
        ("public.kern1.N", "public.kern2.A.sc"): -52,  # Na
        ("public.kern1.C", "public.kern2.AE.sc"): -52,  # Cæ
        ("public.kern1.V", "public.kern2.A.sc"): -84,  # Va
        ("public.kern1.W", "public.kern2.A.sc"): -84,  # Wa
        ("public.kern1.Y", "public.kern2.J.sc"): -137,  # Yĵ
    },
}

# Reviewed local small-cap pairs, applied after copying the capitals' pairs.
# The italic Florin tails need room at a preceding foot serif or Q/R tail
# (approved 2026-11-07, docs/2026-11/hook-reference-reset-review-2026-11-07.md).
# Final values: first whole-unit separation plus 16 units of clearance.
SMALLCAP_KERNING = {
    "Bold": {
        # the stops nearer (data_bold.BOLD_LOWER_SIDES, 2026-12-25): these keep their room
        ("g.sc", "public.kern2.comma"): 65,
        ("g.sc", "colon"): 40,
        ("g.sc", "semicolon"): 45,
        ("ae.sc", "public.kern2.comma"): 55,
    },
    "Italic": {
        ("q.sc", "florin.sc"): 73,
        ("r.sc", "florin.sc"): 29,
    },
    "BoldItalic": {
        ("a.sc", "florin.sc"): 116,
        ("e.sc", "florin.sc"): 54,
        ("h.sc", "florin.sc"): 52,
        ("i.sc", "florin.sc"): 52,
        ("k.sc", "florin.sc"): 101,
        ("l.sc", "florin.sc"): 72,
        ("m.sc", "florin.sc"): 56,
        ("q.sc", "florin.sc"): 44,
        ("r.sc", "florin.sc"): 56,
        ("x.sc", "florin.sc"): 86,
        ("z.sc", "florin.sc"): 31,
        # not as Ҳ Н and Ƙ H, opened for the capitals' nearer sides (2026-12-23), which these have not
        ("uni04B3.sc", "h.sc"): 17,
        ("uni0199.sc", "h.sc"): 38,
    },
}

# Pairs of small caps ("kt") and of a capital and a small cap ("Kt") outside the
# references' range by both measures, italic_kerning's share and capsc_pairs' gap:
# units on top of what the pair has from the tables above, to the range's nearer edge
# by the smaller of the two, none opened past 90 (the designer, 2026-12-26,
# proofs/2026-12/smallcap-accent-pairs-trial-2026-12-26.pdf).
SMALLCAP_PAIRS = {
    "Regular": {
        "kt": -98, "ku": -57, "kv": -64, "ky": -68, "vj": 29, "xt": -57, "xu": -25, "Aw": -21, "Kt": -44,
        "Ts": 51, "Vy": -22,
        # all but touching, and beside quotes, 2026-12-26 (near-touches-, quotes-accents-, opening-quotes-trials)
        "b»": 28, "b›": 28, "d»": 54, "d›": 54, "nv": 12, "ny": 12, "o»": 28, "o›": 28, "p»": 28, "p›": 28,
        "q»": 28, "q›": 28, "rn": 12, "vu": 13, "wu": 13, "xx": 20, "yu": 17, "‘x": 25,
        # the last quotes beside small caps, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
        "a’": -48, "c’": -57, "e’": -65, "f’": -26, "k’": -113, "m’": -43, "r’": -95, "s’": -106, "t’": -76,
        "x’": -74, "z’": -65, "‚t": -38, "‚v": -35, "„t": -38, "„v": -35,
        # Cyrillic and Greek, a letter's shape alone, 2026-12-27 (the same sheet; beside ї with its narrow dieresis)
        # Э э Є є in the capital C's build, 2026-12-27 (ie-iota-trial-3-2026-12-27.pdf)
        "э)=": -34, "э]=": -26,
        "«л=": 22, "‹л=": 22, "«љ=": 22, "‹љ=": 22, "а”=": -44, "а’=": -44, "α”=": -44, "α’=": -44, "λ”=": -50,
        "λ’=": -50, "жа=": 40, "жя=": 40, "ка=": 32, "кя=": 24,
        "αλ=": 32, "αχ=": 16, "κλ=": 24,
        "κχ=": 16, "λα=": 24, "λλ=": 32, "λχ=": 16, "υχ=": 8, "υψ=": 16, "χα=": 24, "χλ=": 32, "χχ=": 16,
        "Уї=": 24, "її=": 56,
        # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
        # recheck-trial, 2026-12-27 (the designer): Ƙ
        "Ƙa": 120, "Ƙi": 81, "Ƙæ": 126, "Ƙı": 81,
        # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
        "ľt=": 76, "ľv=": 93, "ľw=": 93, "ľy=": 93, "Ƙb": 81, "Ƙd": 82, "Ƙe": 81, "Ƙf": 77, "Ƙh": 82, "Ƙj": 76,
        "Ƙk": 82, "Ƙl": 78, "Ƙm": 94, "Ƙn": 91, "Ƙp": 77, "Ƙr": 82, "Ƙs": 47, "Ƙx": 109, "Ƙz": 62,
        # the serif before the shorter hook clear of it (2026-12-28, touching-pairs-2026-12-28.pdf)
        "fɓ=": 36, "fɗ=": 36, "nɓ=": 8, "nɗ=": 8, "ŋɓ=": 8, "ŋɗ=": 8, "tɓ=": 20, "tɗ=": 20, "ŧɓ=": 20,
        "ŧɗ=": 20, "uɓ=": 8, "uɗ=": 8, "vɓ=": 22, "vɗ=": 22, "wɓ=": 22, "wɗ=": 22, "yɓ=": 22, "yɗ=": 22,
        "ƴɓ=": 22, "ƴɗ=": 22,
    },
    "Italic": {
        "bb": 28, "bd": 27, "bi": 33, "by": 35, "bz": 35, "dy": 22, "oa": 21, "oy": 49, "pa": 40, "wa": 38,
        "xs": -48, "xx": -56, "yc": 22, "zs": -24, "Bu": 24, "Cu": 21, "Cy": 39, "Eu": 27, "Ro": 41, "Ra": -90,
        "Tc": 68, "To": 53,
        # all but touching, and beside quotes, 2026-12-26 (near-touches-, quotes-accents-, opening-quotes-trials)
        "ab": 13, "ad": 15, "ar": 12, "b»": 36, "b›": 36, "fy": 15, "hy": 37, "iy": 37, "jx": 17, "jy": 67,
        "ky": 52, "my": 37, "nu": 12, "nx": 22, "ny": 72, "o»": 36, "o›": 36, "p»": 18, "p›": 18, "ty": 13,
        "ux": 12, "uy": 57, "vd": 13, "ve": 15, "vi": 15, "vk": 15, "vl": 15, "vr": 15, "vu": 35, "yu": 18,
        "yy": 45, "‘g": 18, "‘q": 18,
        # the last quotes beside small caps, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
        "z’": -29, "«v": -34, "«x": -29, "‚y": 44, "„y": 44, "‹v": -34, "‹x": -29,
        # Cyrillic and Greek, a letter's shape alone, 2026-12-27 (the same sheet; beside ї with its narrow dieresis)
        # brackets (brackets-yi-latin-twins-trial-2026-12-27.pdf)
        "(д=": 21, "[д=": 53, "д]=": 51, "ц]=": 52, "щ]=": 49, "ї]=": 19, "ґ]=": 18,
        "„ч=": -25, "‚ч=": -25, "«δ=": 20, "‹δ=": 20, "δ”=": -39, "δ’=": -39, "λ”=": -23, "λ’=": -23,
        "аа=": 40, "Аа=": 32, "аб=": 40, "ад=": 24, "уд=": 88, "Ха=": 32, "Ча=": 48, "ґд=": 104, "ћа=": 32,
        "αα=": 56, "Αα=": 48, "αδ=": 64, "Αδ=": 64, "αλ=": 64, "Αλ=": 56, "κα=": 40, "κδ=": 48, "Κδ=": 40,
        "κλ=": 48, "Κλ=": 32, "νψ=": 48, "υψ=": 48, "φυ=": 64, "Χα=": 48, "Χδ=": 56, "Χλ=": 56, "ψψ=": 56,
        "Уї=": 16, "її=": 48,
        # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
        # recheck-trial, 2026-12-27 (the designer): Ƙ, ľ, ɓ ɗ after a letter, vy
        "Ƙa": 194, "Ƙi": 146, "Ƙu": 47, "Ƙæ": 193, "Ƙı": 146, "cɓ=": 59, "cɗ=": 60, "eɓ=": 38, "eɗ=": 39, "fɓ=": 77,
        "fɗ=": 78, "hɓ=": 93, "hɗ=": 94, "iɓ=": 93, "iɗ=": 94, "jɓ=": 124, "jɗ=": 125, "kɓ=": 107, "kɗ=": 108,
        "mɓ=": 93, "mɗ=": 94, "nɓ=": 127, "nɗ=": 126, "pɓ=": 38, "pɗ=": 39, "tɓ=": 74, "tɗ=": 75, "uɓ=": 119,
        "uɗ=": 120, "vɓ=": 156, "vɗ=": 157, "wɓ=": 162, "wɗ=": 163, "xɓ=": 43, "xɗ=": 44, "yɓ=": 139, "yɗ=": 140,
        "ßɓ=": 82, "ßɗ=": 86, "æɓ=": 52, "æɗ=": 53, "ħɓ=": 93, "ħɗ=": 94, "ıɓ=": 93, "ıɗ=": 94, "ľɓ=": 317, "ľɗ=": 318,
        "ŋɓ=": 172, "ŋɗ=": 173, "œɓ=": 38, "œɗ=": 39, "ŧɓ=": 74, "ŧɗ=": 75, "ƴɓ=": 126, "ƴɗ=": 127, "ľb=": 140,
        "ľd=": 140, "ľe=": 140, "ľf=": 140, "ľh=": 140, "ľi=": 144, "ľk=": 147, "ľl=": 141, "ľm=": 147, "ľn=": 127,
        "ľp=": 144, "ľr=": 144, "ľt=": 126, "ľu=": 157, "ľv=": 132, "ľw=": 126, "ľx=": 138, "ľy=": 100, "ľz=": 118,
        "ľð=": 140, "ľþ=": 141, "ľđ=": 140, "ľħ=": 148, "ľı=": 144, "ľľ=": 141, "ľł=": 141, "ľŋ=": 142, "ľŧ=": 126,
        "ľƙ=": 150, "ľƴ=": 145, "vy": 62,
        # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
        "ľs=": 54, "Ƙb": 146, "Ƙd": 147, "Ƙe": 139, "Ƙf": 146, "Ƙh": 146, "Ƙj": 117, "Ƙk": 146, "Ƙl": 139,
        "Ƙm": 146, "Ƙn": 128, "Ƙp": 146, "Ƙr": 147, "Ƙs": 68, "Ƙz": 93,
    },
    "Bold": {
        # g's spur all but on the next round (2026-12-28, the designer: A of leftovers-trial-2026-12-28.pdf)
        "gg": 25, "go": 25,
        "aw": 40, "dg": 25, "dm": 37, "do": 25, "dw": 36, "dy": 21, "gh": 22, "gk": 21, "gr": 20,
        "kt": -113, "ku": -33, "kv": -71, "ky": -100, "nm": 32, "oc": 22, "wa": 42, "xt": -40, "Kt": -77, "Ky": -61,
        "Nx": -24, "Va": -24, "Vy": -61, "Ya": -49, "Ja": -51,
        # all but touching, and beside quotes, 2026-12-26 (near-touches-, quotes-accents-, opening-quotes-trials)
        "Kn": 17, "Xa": 12, "am": 12, "an": 15, "d»": 30, "d’": -50, "d›": 30, "km": 30, "kn": 23, "k’": -103,
        "l’": -101, "nu": 17, "nv": 30, "nx": 30, "ny": 32, "o»": 30, "o’": -50, "o›": 30, "p’": -50, "q»": 30,
        "q’": -50, "q›": 30, "rm": 20, "rn": 23, "s’": -103, "t’": -50, "ub": 25, "ud": 25, "uh": 25, "ui": 25,
        "uk": 25, "ul": 27, "um": 48, "un": 42, "up": 25, "ur": 25, "uu": 38, "uv": 52, "ux": 63, "uy": 53,
        "vn": 13, "vu": 18, "xx": 15, "x’": -50, "ym": 20, "yn": 13, "yu": 10, "‘b": 45, "‘d": 45, "‘h": 45,
        "‘i": 45, "‘k": 45, "‘l": 45, "‘m": 65, "‘n": 55, "‘p": 45, "‘r": 45, "‘u": 45, "‘x": 65, "‘z": 22,
        # the last quotes beside small caps, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
        "a’": -90, "b’": -23, "c’": -27, "f’": -29, "m’": -30, "r’": -36, "z’": -23, "«v": -25, "«y": -24,
        "‚c": -39, "‚e": -29, "‚j": -26, "‚l": -31, "‚o": -43, "‚t": -72, "‚v": -42, "‚x": -24, "‚y": -29,
        "„c": -39, "„e": -29, "„j": -26, "„l": -31, "„o": -43, "„t": -72, "„v": -42, "„x": -24, "„y": -29,
        "‹v": -25, "‹y": -24,
        # Cyrillic and Greek, a letter's shape alone, 2026-12-27 (the same sheet; beside ї with its narrow dieresis)
        # Э э Є є in the capital C's build, 2026-12-27 (ie-iota-trial-3-2026-12-27.pdf)
        "э)=": -30,
        "«л=": 30, "‹л=": 30, "«љ=": 30, "‹љ=": 30, "а”=": -83, "а’=": -83, "ґ”=": 32, "ґ’=": 32, "α”=": -83,
        "α’=": -83, "λ”=": -88, "λ’=": -88, "ал=": 48, "Ал=": 24, "ая=": 24, "Ая=": 24,
        "аљ=": 48, "Аљ=": 24,
        "Ка=": 32, "Кд=": 32, "Кж=": 40, "Км=": 40, "Кх=": 32, "кя=": 32,
        "Кя=": 48, "хл=": 40,
        "Хл=": 24, "хя=": 32, "Хя=": 24, "хљ=": 40, "Хљ=": 24,
        "ћя=": 32,
        "κα=": 40, "Κα=": 24, "κλ=": 40, "Κλ=": 24, "υχ=": 40, "χλ=": 32,
        # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
        # recheck-trial, 2026-12-27 (the designer): Ƙ
        "Ƙa": 129, "Ƙi": 96, "Ƙæ": 139, "Ƙı": 96,
        # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
        "ľt=": 19, "ľv=": 46, "ľw=": 46, "ľy=": 46, "Ƙj": 106, "Ƙs": 65, "Ƙz": 68,
        # the serif before the shorter hook clear of it (2026-12-28, touching-pairs-2026-12-28.pdf)
        "fɓ=": 12, "fɗ=": 12, "uɓ=": 16, "uɗ=": 16,
    },
    "BoldItalic": {
        "ac": 22, "ca": -47, "bb": 23, "bd": 22, "bi": 28, "br": 27, "by": 50, "bz": 37, "cc": 22, "db": 35, "dc": 28,
        "dd": 35, "de": 25, "df": 22, "dh": 22, "di": 35, "dk": 22, "dl": 24, "dp": 22, "dr": 38, "dv": 21,
        "dy": 97, "dz": 20, "eg": 28, "ic": 24, "iy": 23, "jg": 24, "ky": 47, "ng": 32, "nq": 20, "ny": 28,
        "oa": 28, "ob": 38, "oc": 25, "od": 37, "oe": 27, "of": 25, "oh": 25, "oi": 39, "ok": 25, "ol": 27,
        "op": 25, "or": 42, "oy": 87, "oz": 23, "pa": 41, "py": 23, "pz": 27, "qe": 45, "qi": 39, "ql": 36,
        "qr": 42, "qu": 20, "wa": 24, "wc": 25, "wo": 22, "wz": 28, "yc": 22, "yo": 23, "Be": 34, "Bh": 34,
        "Bi": 27, "Bl": 33, "Br": 31, "Bu": 44, "Cu": 28, "Cy": 58, "Ec": 38, "Eq": 27, "Eu": 54, "Ey": 79,
        "Gy": 33, "Hy": 36, "It": 34, "Lo": 20, "Lu": 50, "My": 25, "Ny": 40, "Ro": 90, "Ru": 8, "Su": 28,
        "Sy": 41, "Sz": 31, "Tc": 90, "Tj": 50, "To": 90, "Ts": 27, "Tu": 20, "Ty": 49, "Uc": 30, "Zg": 29,
        "Zu": 44,
        # all but touching, and beside quotes, 2026-12-26 (near-touches-, quotes-accents-, opening-quotes-trials)
        "hy": 15, "jy": 13, "my": 15, "s’": -45, "ux": 12, "uy": 50, "vy": 50, "wu": 12, "wy": 55, "x’": -45,
        "yy": 45, "z’": -45, "‘b": 50, "‘c": 50, "‘d": 49, "‘e": 58, "‘f": 56, "‘h": 57, "‘i": 55, "‘k": 57, "‘l": 60, "‘m": 60,
        "‘n": 12, "‘o": 50, "‘p": 50, "‘r": 50, "‘s": 42, "‘u": 50, "‘z": 18, "’a": -60, "’w": -50,
        # the last quotes beside small caps, 2026-12-26 (quotes-small-caps-trial-2026-12-26.pdf)
        "«u": -38, "«v": -109, "«x": -24, "‚s": -28, "„s": -28, "‹u": -38, "‹v": -109, "‹x": -24,
        # Cyrillic and Greek, a letter's shape alone, 2026-12-27 (the same sheet; beside ї with its narrow dieresis)
        # brackets (brackets-yi-latin-twins-trial-2026-12-27.pdf)
        "(д=": 32, "д)=": 50, "ц)=": 43, "щ)=": 47, "ї)=": 19,
        "„ч=": -39, "‚ч=": -39, "«у=": -46, "‹у=": -46, "ґ”=": 56, "ґ’=": 56, "«δ=": 46, "‹δ=": 46, "«λ=": 32,
        "‹λ=": 32, "δ”=": -48, "δ’=": -48, "λ”=": -40, "λ’=": -40, "ψ”=": 24, "ψ’=": 24, "уд=": 72, "ґд=": 88,
        "αδ=": 56, "Αδ=": 56, "κδ=": 40, "κψ=": 40, "νψ=": 40, "υψ=": 88, "φυ=": 56, "Χδ=": 56, "ψψ=": 96,
        # letters whose accent, hook, stroke or tonos ran into the neighbour, the nearest edge (A) of
        # recheck-trial, 2026-12-27 (the designer): Ƙ, ľ, ɓ ɗ after a letter
        "Ƙa": 135, "Ƙi": 98, "Ƙu": 70, "Ƙæ": 152, "Ƙı": 98, "cɓ=": 59, "cɗ=": 60, "eɓ=": 50, "eɗ=": 51, "fɓ=": 110,
        "fɗ=": 111, "hɓ=": 110, "hɗ=": 111, "iɓ=": 108, "iɗ=": 109, "jɓ=": 109, "jɗ=": 110, "kɓ=": 128, "kɗ=": 129,
        "mɓ=": 109, "mɗ=": 110, "nɓ=": 142, "nɗ=": 143, "pɓ=": 68, "pɗ=": 68, "tɓ=": 103, "tɗ=": 104, "uɓ=": 162,
        "uɗ=": 163, "vɓ=": 180, "vɗ=": 181, "wɓ=": 185, "wɗ=": 186, "xɓ=": 50, "xɗ=": 51, "yɓ=": 159, "yɗ=": 160,
        "ßɓ=": 64, "ßɗ=": 65, "æɓ=": 96, "æɗ=": 97, "ħɓ=": 113, "ħɗ=": 114, "ıɓ=": 108, "ıɗ=": 109, "ľɓ=": 317,
        "ľɗ=": 318, "ŋɓ=": 162, "ŋɗ=": 163, "œɓ=": 82, "œɗ=": 83, "ŧɓ=": 112, "ŧɗ=": 111, "ƴɓ=": 26, "ƴɗ=": 24,
        "ɓɓ=": 47, "ɓɗ=": 47, "ľb=": 153, "ľd=": 152, "ľe=": 163, "ľf=": 161, "ľg=": 80, "ľh=": 161, "ľi=": 158,
        "ľk=": 161, "ľl=": 162, "ľm=": 185, "ľn=": 161, "ľp=": 151, "ľr=": 154, "ľs=": 87, "ľt=": 116, "ľu=": 186,
        "ľv=": 153, "ľw=": 96, "ľx=": 150, "ľy=": 208, "ľz=": 147, "ľð=": 156, "ľþ=": 157, "ľđ=": 156, "ľħ=": 163,
        "ľı=": 158, "ľľ=": 162, "ľł=": 167, "ľŋ=": 180, "ľœ=": 62, "ľŧ=": 115, "ľƙ=": 122, "ľƴ=": 153,
        # all but touching, found by nearest.py on two capitals and on Ƙ ľ, the nearest edge (A), 2026-12-27 (the designer)
        "ľc=": 75, "ľo=": 69, "ľq=": 69, "Ƙb": 100, "Ƙd": 101, "Ƙe": 100, "Ƙf": 99, "Ƙh": 99, "Ƙj": 96, "Ƙk": 99,
        "Ƙl": 100, "Ƙn": 107, "Ƙp": 99, "Ƙr": 100, "Ƙs": 13, "Ƙt": 47, "Ƙz": 75,
    },
}

# Set by configure() from the UFO's small-cap height.
SC_HEIGHT = SCALE = TOP = TOPCAP = None


def configure(height):
    """Derive the small-cap metrics from their height."""
    global SC_HEIGHT, SCALE, TOP, TOPCAP
    SC_HEIGHT = height
    SCALE = height / CAP_HEIGHT
    # Small caps take the flatter capital accents, as far above the small-cap
    # height as they sit above the cap height (TopCap 1580 at 1434). Top and
    # its kin are kept for marks that have no capital form.
    TOP = height + (1000 - X_HEIGHT)
    TOPCAP = height + (1580 - CAP_HEIGHT)


def stem_for(height):
    """Small-cap stem: between lowercase and capital stems, by height."""
    return round(LC_STEM + (height - X_HEIGHT) / (CAP_HEIGHT - X_HEIGHT) * (UC_STEM - LC_STEM))


configure(DEFAULT_HEIGHT)

BEGIN = "# BEGIN small caps (generated by scripts/smallcaps.py; do not edit)"
END = "# END small caps"
SIGNS_BEGIN = "# BEGIN small-cap signs (generated by scripts/smallcaps.py; do not edit)"
SIGNS_END = "# END small-cap signs"

FIGURES = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
BRACKETS = ("parenleft", "parenright", "bracketleft", "bracketright", "braceleft", "braceright")
TURNED = {"questiondown": "question", "exclamdown": "exclam"}  # ¿ ¡: the small ? ! turned
SIGN_GAIN = 0.5  # all of it was darker than the small caps in the bolds
SIGN_STROKES = (45, 75)  # units: thinner strokes gain nothing, thicker ones all (weight_thick)
SIGNS = ("ampersand", "question", "exclam", *TURNED, *BRACKETS, *FIGURES, "zero.zero")


def lower_of(builder, cap):
    u = builder.font[cap].unicode
    lo = private_letters.lower(chr(u))
    return builder.cmap.get(ord(lo)) if len(lo) == 1 else None


def sc_name(builder, cap):
    lo = lower_of(builder, cap)
    return f"{lo or cap.lower()}.sc"


def is_cap(font, name):
    g = font[name]
    return g.unicode is not None and private_letters.category(chr(g.unicode)) == "Lu"


def script_of(font, name):
    u = font[name].unicode
    n = unicodedata.name(chr(u), "") if u is not None else ""
    return "grek" if "GREEK" in n else "cyrl" if "CYRILLIC" in n else "latn"


def sc_anchors(cap_glyph, sx):
    """Anchors for a small cap drawn from cap_glyph, horizontally scaled."""
    a = {an.name: (an.x, an.y) for an in cap_glyph.anchors}
    out = []
    if "TopCap" in a:
        x = round(a["TopCap"][0] * sx)
        out += [("Top", x, TOP), ("Acute", x, TOP - 20), ("Grave", x, TOP - 20),
                ("Dotaccent", x, TOP + 20), ("TopCap", x, TOPCAP)]
    for n in ("Bottom", "DotBelow", "Cedilla"):
        if n in a:
            out.append((n, round(a[n][0] * sx), a[n][1]))
    return out


def set_anchors(glyph, anchors):
    for an in list(glyph.anchors):
        glyph.anchors.remove(an)
    for n, x, y in anchors:
        glyph.appendAnchor({"name": n, "x": x, "y": y})


def ink_bounds(font, name):
    pen = BoundsPen(font)
    font[name].draw(pen)
    return pen.bounds


class _SlicePen(BasePen):
    """Collects the x where the outline crosses a horizontal line at y."""

    def __init__(self, glyphset, y):
        super().__init__(glyphset)
        self.y, self.xs = y, []

    def _cross(self, p0, p1):
        (x0, y0), (x1, y1) = p0, p1
        if (y0 - self.y) * (y1 - self.y) < 0:
            self.xs.append(x0 + (self.y - y0) * (x1 - x0) / (y1 - y0))

    def _moveTo(self, p):
        self.cur = self.start = p

    def _lineTo(self, p):
        self._cross(self.cur, p)
        self.cur = p

    def _curveToOne(self, a, b, c):
        p0 = self.cur
        for i in range(1, 33):
            t = i / 32
            m = 1 - t
            q = tuple(m**3 * p0[k] + 3 * m * m * t * a[k] + 3 * m * t * t * b[k] + t**3 * c[k]
                      for k in (0, 1))
            self._cross(self.cur, q)
            self.cur = q

    def _closePath(self):
        self._lineTo(self.start)


def ink_slice(font, name, y):
    pen = _SlicePen(font, y)
    font[name].draw(pen)
    return sorted(pen.xs)


def new_glyph(font, name, width, components=(), anchors=()):
    if name in font:
        del font[name]
    g = font.newGlyph(name)
    g.width = width
    pen = g.getPointPen()
    for base, dx, dy in components:
        pen.addComponent(base, (1, 0, 0, 1, dx, dy))
    set_anchors(g, anchors)
    if name not in font.glyphOrder:
        font.glyphOrder = [*font.glyphOrder, name]
    font.lib.setdefault("public.openTypeCategories", {})[name] = "base"
    return g


def import_drafts(font, drafts, log, redraft=False):
    """Import FontForge drafts. Outlines already in the font are kept, except
    with redraft=True, which replaces those still marked as unreviewed drafts."""
    b = Builder(font)
    for cap in [g.name for g in font if is_cap(font, g.name)]:
        name = sc_name(b, cap)
        if name not in drafts:
            continue
        if name in font and font[name].lib.get("org.myiadidot.derived"):
            continue  # derived by derive.py (ɔ.sc = mirrored c.sc), not by FontForge
        if name in font and not (redraft and font[name].lib.get(DRAFT_KEY)):
            continue  # never replace edited outlines or a small cap built from components
        d = drafts[name]
        g = new_glyph(font, name, d.width)
        pen = g.getPointPen()
        d.drawPoints(pen)
        sx = d.width / font[cap].width
        set_anchors(g, sc_anchors(font[cap], sx))
        g.lib[DRAFT_KEY] = True
        log.append(f"draft {name} (from {cap}, x{sx:.3f})")


def build_aliases(font, log):
    b = Builder(font)
    for cap in [g.name for g in font if is_cap(font, g.name)]:
        g = font[cap]
        if g.contours or len(g.components) != 1:
            continue
        c = g.components[0]
        if tuple(c.transformation) != (1, 0, 0, 1, 0, 0) or not is_cap(font, c.baseGlyph):
            continue
        base_sc = sc_name(b, c.baseGlyph)
        name = sc_name(b, cap)
        if base_sc not in font or (name in font and font[name].contours):
            continue
        ref = font[base_sc]
        sx = ref.width / font[c.baseGlyph].width
        width = round(ref.width + (g.width - font[c.baseGlyph].width) * sx)
        anchors = [(a.name, a.x, a.y) for a in ref.anchors]
        # the capital's own anchors win where they differ from its letter's
        # (Greek/Cyrillic capitals may); else the small cap's letter's, as
        # placed there (sc_anchors scales across but does not slant: the
        # italics' ο.sc о.sc stood 44-76 off o.sc's, 2026-11-08)
        mine = {a.name: (a.x, a.y) for a in g.anchors}
        theirs = {a.name: (a.x, a.y) for a in font[c.baseGlyph].anchors}
        if any(mine[k] != theirs[k] for k in mine.keys() & theirs.keys()):
            own = sc_anchors(g, sx)
            if own:
                anchors = own
        new_glyph(font, name, width, [(base_sc, 0, 0)], anchors)
        log.append(f"alias {name} -> {base_sc}")


def lowercase_marks(b, marks):
    return [b.cmap[ord(m)] for m in marks]


def build_accented(font, log, failed):
    b = Builder(font)
    for cap in [g.name for g in font if is_cap(font, g.name)]:
        g = font[cap]
        if script_of(font, cap) == "grek":
            continue  # Greek small caps drop their accents (see the features)
        nfd = unicodedata.normalize("NFD", chr(g.unicode))
        if len(nfd) < 2:
            continue
        name = sc_name(b, cap)
        if name in font and font[name].contours:
            continue
        base_cap = b.cmap.get(ord(nfd[0]))
        if base_cap is None or sc_name(b, base_cap) not in font:
            failed.append(f"{name}: no small cap for base {nfd[0]}")
            continue
        base_sc = sc_name(b, base_cap)
        if cap in SPECIAL or cap == "uni01EC":
            continue  # handled in build_specials (Ǭ: ogonek and macron, no anchors)
        try:
            r = b.compose(name, None, base_sc, lowercase_marks(b, nfd[1:]), upper=True)
        except ValueError as e:
            failed.append(str(e))
            continue
        if name in font:
            del font[name]
        b.write(r)
        log.append(f"accented {name} = " + " + ".join(c.glyph for c in r.components))


def build_lowercase_only(font, log, failed):
    """Small caps for accented lowercase letters with no capital (ǰ, ẖ, ẗ ...)."""
    b = Builder(font)
    for g in list(font):
        if g.unicode is None or g.name.endswith(".sc"):
            continue
        ch = chr(g.unicode)
        up = ch.upper()
        has_capital = len(up) == 1 and ord(up) in b.cmap
        if unicodedata.category(ch) != "Ll" or has_capital or script_of(font, g.name) == "grek":
            continue
        nfd = unicodedata.normalize("NFD", ch)
        name = f"{g.name}.sc"
        if len(nfd) < 2 or (name in font and font[name].contours):
            continue
        base = b.cmap.get(ord(nfd[0]))
        if base is None or f"{base}.sc" not in font:
            continue
        try:
            r = b.compose(name, None, f"{base}.sc", lowercase_marks(b, nfd[1:]), upper=True)
        except ValueError as e:
            failed.append(str(e))
            continue
        if name in font:
            del font[name]
        b.write(r)
        log.append(f"accented {name} (lowercase only)")


def build_specials(font, log, failed):
    b = Builder(font)

    def need(*names):
        missing = [n for n in names if n not in font]
        if missing:
            failed.append(f"specials: missing {missing}")
        return not missing

    if need("s.sc"):
        # ß and ẞ take the small ẞ (drafted from ẞ); SS is the ss02 alternate
        w = font["s.sc"].width
        new_glyph(font, "s_s.sc", 2 * w, [("s.sc", 0, 0), ("s.sc", w, 0)])
        new_glyph(font, "longs.sc", w, [("s.sc", 0, 0)], [(a.name, a.x, a.y) for a in font["s.sc"].anchors])
    if need("i.sc"):
        new_glyph(font, "dotlessi.sc", font["i.sc"].width, [("i.sc", 0, 0)],
                  [(a.name, a.x, a.y) for a in font["i.sc"].anchors])
        try:
            if "uni0307" in font:  # (a partial run: the mark is held when idotaccent.sc is)
                r = b.compose("idotaccent.sc", None, "i.sc", ["uni0307"], upper=True)
                if "idotaccent.sc" in font:
                    del font["idotaccent.sc"]
                b.write(r)
        except ValueError as e:
            failed.append(str(e))
    if need("j.sc") and "uni0237" in font:
        new_glyph(font, "uni0237.sc", font["j.sc"].width, [("j.sc", 0, 0)],
                  [(a.name, a.x, a.y) for a in font["j.sc"].anchors])
    if need("k.sc") and "kgreenlandic" in font:
        new_glyph(font, "kgreenlandic.sc", font["k.sc"].width, [("k.sc", 0, 0)])
    if need("i.sc", "j.sc") and "IJ" in font:
        ij = font["IJ"]
        jdx = next((c.transformation[4] for c in ij.components if c.baseGlyph == "J"), font["I"].width)
        dx = round(jdx * font["i.sc"].width / font["I"].width)
        new_glyph(font, "ij.sc", dx + font["j.sc"].width, [("i.sc", 0, 0), ("j.sc", dx, 0)])
    # the digraphs (composites.DIGRAPHS: ǆ ǉ ǌ ǳ, their capital and
    # titlecase forms reach them by lower_of): the two small caps side by
    # side, the second at the first's advance plus their kerning, as the
    # digraph itself is made
    from composites import DIGRAPHS

    keys = None
    for cp in sorted(DIGRAPHS):
        c = chr(cp)
        if unicodedata.category(c) != "Ll" or cp not in b.cmap:
            continue
        a, z = (b.cmap.get(ord(x)) for x in unicodedata.normalize("NFKC", c))
        if a is None or z is None or not need(f"{a}.sc", f"{z}.sc"):
            continue
        if keys is None:
            from kern_clear import kern_lookup

            keys = kern_lookup(font)[0]
        a, z = f"{a}.sc", f"{z}.sc"
        k = next((font.kerning[x] for x in keys(a, z) if x in font.kerning), 0)
        dx = font[a].width + k
        new_glyph(font, f"{b.cmap[cp]}.sc", dx + font[z].width, [(a, 0, 0), (z, dx, 0)])

    # Latvian/Livonian comma below, Lcaron's apostrophe: mirror the capital.
    for cap in ("Gcommaaccent", "Kcommaaccent", "Lcommaaccent", "Ncommaaccent", "Rcommaaccent"):
        base = cap[0]
        if cap not in font or not need(f"{base.lower()}.sc"):
            continue
        base_sc = f"{base.lower()}.sc"
        bottom = {a.name: (a.x, a.y) for a in font[base_sc].anchors}.get("Bottom")
        comma = next((c for c in font[cap].components if c.baseGlyph == "commaaccent"), None)
        if bottom is None or comma is None:
            failed.append(f"{cap}: no Bottom anchor on {base_sc} or no comma in {cap}")
            continue
        cap_bottom = {a.name: (a.x, a.y) for a in font[base].anchors}["Bottom"]
        dx = comma.transformation[4] - cap_bottom[0] + bottom[0]
        new_glyph(font, sc_name(b, cap), font[base_sc].width,
                  [(base_sc, 0, 0), ("commaaccent", round(dx), 0)])
    def beside_l(cap, dy=None):
        """Small cap of Ŀ/Ľ: l.sc plus the capital's mark, which keeps its
        size. Its centre goes at the same fraction of the way from the stem
        to the end of the foot as in the capital; vertically at the same
        height fraction, or shifted by dy."""
        mark = next(c for c in font[cap].components if c.baseGlyph != "L")
        mx0, my0, mx1, my1 = ink_bounds(font, mark.baseGlyph)
        cx = mark.transformation[4] + (mx0 + mx1) / 2
        cy = mark.transformation[5] + (my0 + my1) / 2
        stem = max(x for x in ink_slice(font, "L", cy) if x < cx)
        foot = ink_bounds(font, "L")[2]
        t = (cx - stem) / (foot - stem)
        sc_cy = cy * SCALE if dy is None else cy + dy
        sc_stem = max(x for x in ink_slice(font, "l.sc", sc_cy) if x < font["l.sc"].width / 2)
        sc_cx = sc_stem + t * (ink_bounds(font, "l.sc")[2] - sc_stem)
        return mark.baseGlyph, round(sc_cx - (mx0 + mx1) / 2), round(sc_cy - (my0 + my1) / 2)

    if "Ldot" in font and need("l.sc"):
        new_glyph(font, "ldot.sc", font["l.sc"].width, [("l.sc", 0, 0), beside_l("Ldot")])
    if "Lcaron" in font and need("l.sc"):
        # the apostrophe keeps its height above the letter
        new_glyph(font, "lcaron.sc", font["l.sc"].width,
                  [("l.sc", 0, 0), beside_l("Lcaron", dy=-(CAP_HEIGHT - SC_HEIGHT))])
    # Ǭ ǭ are upstream specials (SPECIAL in composites.py): ǫ's small cap
    # with the capital macron on its TopCap anchor, as ō.sc has it
    if "uni01EC" in font and need("oogonek.sc"):
        top = {a.name: (a.x, a.y) for a in font["oogonek.sc"].anchors}["TopCap"]
        # where the capital macron attaches: the combining one's anchor, 880
        # to the right (in a sloped italic it moved with the slope)
        mark = {a.name: (a.x, a.y) for a in font["macroncmb.cap"].anchors}.get("_TopCap", (-440, 1580))
        new_glyph(font, sc_name(b, "uni01EC"), font["oogonek.sc"].width,
                  [("oogonek.sc", 0, 0), ("Macron", round(top[0] - mark[0] - 880), round(top[1] - mark[1]))])
    # Greek: small caps keep the dialytika only.
    for lo in ("iotadieresis", "upsilondieresis"):
        if lo in font:
            base = {"iotadieresis": "iota.sc", "upsilondieresis": "upsilon.sc"}[lo]
            if not need(base):
                continue
            try:
                r = b.compose(f"{lo}.sc", None, base, ["uni0308"], upper=True)
                if r.name in font:
                    del font[r.name]
                b.write(r)
            except ValueError as e:
                failed.append(str(e))
    log.append("specials built")


def aligned(glyph, most=8):
    """glyph with the handles at every node that turns by less than most
    degrees put in line, their lengths kept: along the straight edge where
    one side is one, else along the chord between the two handles."""
    for c in glyph.contours:
        for i, p in enumerate(c.points):
            a, b = c.points[i - 1], c.points[(i + 1) % len(c.points)]
            if not p.type or (a.type and b.type):
                continue
            u, v = complex(p.x - a.x, p.y - a.y), complex(b.x - p.x, b.y - p.y)
            if abs(u) < 1 or abs(v) < 1 or abs(math.degrees(cmath.phase(v / u))) >= most:
                continue
            d = u if a.type else v if b.type else u + v
            d /= abs(d)
            if max(abs(d.real), abs(d.imag)) > 0.999:  # at an extreme: level or upright
                d = complex(round(d.real), round(d.imag))
            p.smooth = True
            if not a.type:
                a.x, a.y = p.x - d.real * abs(u), p.y - d.imag * abs(u)
            if not b.type:
                b.x, b.y = p.x + d.real * abs(v), p.y + d.imag * abs(v)
        # a short curve whose nodes the weight brought together: its handles
        # no longer than a quarter circle's, 0.4 of the chord (the Bold 2's ball)
        for i, h in enumerate(c.points):
            n = len(c.points)
            before, after = c.points[i - 1], c.points[(i + 1) % n]
            if h.type or not (before.type or after.type):
                continue
            own, other = (before, c.points[(i + 2) % n]) if before.type else (after, c.points[i - 2])
            chord = math.dist((own.x, own.y), (other.x, other.y))
            k = 0.4 * chord / max(math.dist((own.x, own.y), (h.x, h.y)), 0.01)
            if chord < 40 and k < 1:
                h.x, h.y = own.x + k * (h.x - own.x), own.y + k * (h.y - own.y)
    return glyph


def small_sign(font, name):
    """name's outline scaled to the small caps about the baseline, its
    strokes SIGN_GAIN of the way from the scaled weight to o.sc's against
    O's: the hairlines everywhere, the rest on the thick strokes only
    (weight_thick), since added everywhere it closed the joints of 4 5 7 &."""
    import derive
    from make_italic import weight_thick

    def recorded(glyph):
        rec = RecordingPen()
        glyph.draw(rec)
        return rec

    (_, s0, h0), (_, s1, h1) = derive.strokes(font, "O"), derive.strokes(font, "o.sc")
    ax, ay = SIGN_GAIN * (s1 - SCALE * s0), SIGN_GAIN * (h1 - SCALE * h0)
    rec = DecomposingRecordingPen(font)
    font[name].draw(TransformPen(rec, (SCALE, 0, 0, SCALE, 0, 0)))
    glyph = weight_thick(recorded(derive.embolden(rec, ay, ay)), ax - ay, *SIGN_STROKES)
    return recorded(derive.rezone(aligned(derive.uncross(glyph)), ay))


def build_signs(font, log):
    """The SIGNS' small forms (small_sign), their own sidebearings scaled; the brackets centred on the small caps, ¿ ¡ turned
    about their middle, so standing on the baseline."""
    if "O" not in font or "o.sc" not in font:
        return  # a partial run (scripts/only_run.py)
    import kern_clear
    import quarter_handles
    from style_write import round_smoothly

    slant = math.tan(math.radians(-(font.info.italicAngle or 0)))

    def put(name, rec, matrix, width):
        g = new_glyph(font, name, round(width))
        rec.replay(TransformPen(g.getPen(), matrix))
        for c in g.contours:
            round_smoothly(c.points)
        quarter_handles.fair(font, [name])

    for name in SIGNS:
        if name not in font:
            continue
        if name in TURNED:
            source = f"{TURNED[name]}.sc"
            if source not in font:
                continue
            rec = DecomposingRecordingPen(font)
            font[source].draw(rec)
            w = font[source].width
            x = w + SC_HEIGHT * slant
            put(f"{name}.sc", rec, (-1, 0, 0, -1, x, SC_HEIGHT), w)
            # back from the letter after it by what kern_clear would kern
            # nearly every one (the italics: the bearing is that of ?'s back)
            near = "h.sc" in font and kern_clear.needed(
                kern_clear.Ink(font), [(f"{name}.sc", "h.sc")], 0, kern_clear.OPEN_CLEAR)
            if near:
                put(f"{name}.sc", rec, (-1, 0, 0, -1, x - near, SC_HEIGHT), w)
        else:
            rec = small_sign(font, name)
            bp = BoundsPen(None)
            rec.replay(bp)
            x0, y0, x1, y1 = bp.bounds
            sx0, _, sx1, _ = ink_bounds(font, name)
            dx = sx0 * SCALE - x0
            dy = round(SC_HEIGHT / 2 - (y0 + y1) / 2) if name in BRACKETS else 0
            put(f"{name}.sc", rec, (1, 0, 0, 1, dx + dy * slant, dy),
                dx + x1 + (font[name].width - sx1) * SCALE)
        log.append(f"sign {name}.sc")


def small_pairs(font, pairs):
    """SMALLCAP_PAIRS of a style given to its kerning, by the letters' groups
    (a letter in none brings its accented forms along), with "=" after it the
    letter's shape alone (common_kerning.py); the entries written."""
    from common_kerning import alone, composed, side_groups

    groups = side_groups(font)
    names = {g.unicode: g.name for g in font if g.unicode is not None}
    kerning, out = dict(font.kerning), {}

    def keys(ch, side, small):
        end = ".sc" if small else ""
        name = names[ord(ch)] + end
        if name in groups[side]:
            return name, [groups[side][name]]
        if not ch.isalpha():
            return name, [name]
        return name, [n + end for n in composed(font, ch) if n + end in font and n + end not in groups[side]]

    def value(left, right):
        lg, rg = groups[1].get(left), groups[2].get(right)
        return next((kerning[p] for p in ((left, right), (left, rg), (lg, right), (lg, rg)) if p in kerning), 0)

    for (a, b), d in ((p, d) for p, d in pairs.items() if not p.endswith("=")):
        left, lefts = keys(a, 1, a.islower())
        right, rights = keys(b, 2, b.isalpha())  # or a sign
        base = value(left, right)
        for pair in ((x, y) for x in lefts for y in rights):
            # letters of one group ask for one value: the least of the changes
            if pair not in out or abs(d) < abs(out[pair][0]):
                out[pair] = d, base + d
    font.kerning.update({p: v for p, (_, v) in out.items()})
    kerning = dict(font.kerning)
    for pair, d in alone(font, pairs, lambda ch, side: ".sc" if side == 2 or ch.islower() else "").items():
        out[pair] = d, value(*pair) + d
    font.kerning.update({p: v for p, (_, v) in out.items()})
    return out


def scale_kerning(font, log):
    b = Builder(font)
    # Each small cap takes the kerning of its canonical capital only (the
    # uppercase of its lowercase letter): Θ, not ϴ, for theta.sc.
    cap_sc = {}
    for g in font:
        if not is_cap(font, g.name):
            continue
        sc = sc_name(b, g.name)
        lo = lower_of(b, g.name)
        canonical = lo is None or private_letters.upper(chr(font[lo].unicode)) == chr(g.unicode)
        if sc in font and canonical and sc not in cap_sc.values():
            cap_sc[g.name] = sc
    new_groups = {}
    for gname, members in list(font.groups.items()):
        if not gname.startswith(("public.kern1.", "public.kern2.")) or gname.endswith(".sc"):
            continue
        scs = [cap_sc[m] for m in members if m in cap_sc]
        if scs:
            new_groups[gname] = (gname + ".sc", scs)
    for scname, scs in new_groups.values():
        font.groups[scname] = scs

    def side(item):
        if item in new_groups:
            return new_groups[item][0]
        return cap_sc.get(item)

    for k in [k for k in font.kerning if k[0].endswith(".sc") or k[1].endswith(".sc")]:
        del font.kerning[k]
    n = 0
    # the capitals' common pairs are fitted to the capitals' own white and sides
    from common_kerning import before

    for (left, right), value in before(font).items():
        l2, r2 = side(left), side(right)
        if l2 and r2:
            font.kerning[(l2, r2)] = round(value * SCALE)
            n += 1
    log.append(f"kerning: {len(new_groups)} groups, {n} pairs scaled by {SCALE:.3f}")
    import kern_clear

    # the figures' own pairs (7 1, 7 comma), without those kern_clear added
    # for the full-size inks: it finds the small ones' below
    cleared = font.lib.get(kern_clear.KEY, {})
    for (left, right), value in list(font.kerning.items()):
        if (left in FIGURES or right in FIGURES) and f"{left} {right}" not in cleared:
            pair = tuple(f"{x}.sc" if x in FIGURES else side(x) or x for x in (left, right))
            if all(x in font or x in font.groups for x in pair):
                font.kerning[pair] = round(value * SCALE)
    style = (font.info.styleName or "Regular").replace(" ", "")
    for (left, right), value in CAP_SC_KERNING.get(style, {}).items():
        if left not in font.groups or right not in font.groups:
            raise SystemExit(f"CAP_SC_KERNING {style}: no group {left} or {right}")
        font.kerning[(left, right)] = value
    log.append(f"kerning: {len(CAP_SC_KERNING.get(style, {}))} capital + small cap pairs")
    local = SMALLCAP_KERNING.get(style, {})
    font.kerning.update(local)
    log.append(f"kerning: {len(local)} local small cap pairs")
    log.append(f"kerning: {len(small_pairs(font, SMALLCAP_PAIRS.get(style, {})))} entries of the small caps' own pairs")
    kern_clear.clear(font, log)  # the small caps' pairs whose inks would meet
    # Typed Catalan l·l: kern the middle dot over the foot of l.sc, where
    # ŀ (ldot.sc) has it, and keep the total advance of ŀl.
    if all(n in font for n in ("ldot.sc", "l.sc", "periodcentered")):
        dot = next(c for c in font["ldot.sc"].components if c.baseGlyph != "l.sc")
        target = dot.transformation[4] + ink_bounds(font, dot.baseGlyph)[0]
        left = font["l.sc"].width + ink_bounds(font, "periodcentered")[0]
        k1 = round(target - left)
        k2 = font["ldot.sc"].width - font["l.sc"].width - k1 - font["periodcentered"].width
        font.kerning[("l.sc", "periodcentered")] = k1
        font.kerning[("periodcentered", "l.sc")] = k2
        log.append(f"kerning: l.sc·l.sc {k1}/{k2}")


def smcp_map(font):
    """(glyph -> small cap) for smcp and c2sc, and (glyph -> [small caps]) for
    letters that are two small caps: Greek with ypogegrammeni/prosgegrammeni,
    which take an adscript iota (ᾳ -> ΑΙ), and ŉ."""
    b = Builder(font)
    smcp, c2sc = {}, {}
    multi_lo, multi_up = {}, {}
    for g in font:
        if g.unicode is None or g.name.endswith(".sc"):
            continue
        ch = chr(g.unicode)
        cat = private_letters.category(ch)
        if cat == "Lt":
            cat = "Lu"  # Greek capitals with prosgegrammeni (ᾼ) are titlecase
        if cat not in ("Ll", "Lu"):
            continue
        if cat == "Lu":
            target = sc_name(b, g.name)
        else:
            target = f"{g.name}.sc"
        iota = False
        if target not in font and script_of(font, g.name) == "grek":
            # strip Greek accents, keep the dialytika; ypogegrammeni -> adscript
            nfd = unicodedata.normalize("NFD", ch)
            iota = "\u0345" in nfd
            kept = nfd[0] + ("\u0308" if "\u0308" in nfd else "")
            base_ch = unicodedata.normalize("NFC", kept).lower()
            if len(base_ch) == 1 and ord(base_ch) in b.cmap:
                target = f"{b.cmap[ord(base_ch)]}.sc"
        if target not in font:
            continue
        if iota and "iota.sc" in font:
            (multi_up if cat == "Lu" else multi_lo)[g.name] = [target, "iota.sc"]
            continue
        (c2sc if cat == "Lu" else smcp)[g.name] = target
    # ς and the symbol variants follow their letters
    for lo, sc in (("sigma1", "sigma.sc"), ("uni03C2", "sigma.sc")):
        if lo in font and sc in font:
            smcp[lo] = sc
    # ŉ is ʼn in one character: its small cap is those two (as ᾳ's are ΑΙ)
    if "napostrophe" in font and "n.sc" in font and "uni02BC" in font:
        multi_lo["napostrophe"] = ["uni02BC", "n.sc"]
    # Aleph is Lo, without Unicode case mappings. Offer its reviewed smaller
    # drawing through either small-cap feature explicitly.
    if "uni2135.sc" in font:
        smcp["uni2135"] = c2sc["uni2135"] = "uni2135.sc"
    # Livonian locl variants (D/d with comma below) map to their small cap
    if "uni1E11.loclLIV.sc" in font:
        if "uni1E11.loclLIV" in font:
            smcp["uni1E11.loclLIV"] = "uni1E11.loclLIV.sc"
        if "uni1E10.loclLIV" in font:
            c2sc["uni1E10.loclLIV"] = "uni1E11.loclLIV.sc"
    return smcp, c2sc, multi_lo, multi_up


GREEK_MARK_PARTS = ("uni0313", "uni0314", "uni0342", "uni0343", "uni0344")


def greek_marks(font):
    """Mark glyphs that can follow a Greek letter once ccmp has run."""
    cats = font.lib.get("public.openTypeCategories", {})
    out = []
    for name, cat in cats.items():
        if cat != "mark" or name not in font:
            continue
        if (name.endswith((".grek", ".iota")) or any(p in name for p in GREEK_MARK_PARTS)
                or name in ("acutecomb", "gravecomb", "uni0308", "macroncmb", "brevecmb")):
            out.append(name)
    return sorted(out)


def has_dieresis(mark):
    return "uni0308" in mark or "uni0344" in mark


def features_block(font):
    smcp, c2sc, multi_lo, multi_up = smcp_map(font)
    # After a small cap, a combining accent takes its capital form, as in the
    # precomposed small caps (ccmp may have picked the narrow ".i" form).
    cats = font.lib.get("public.openTypeCategories", {})
    marks_fix = []
    for g in font:
        if g.name.endswith(".cap") and cats.get(g.name) == "mark":
            plain = g.name[: -len(".cap")]
            if plain in font:
                marks_fix.append((plain, g.name))
                if plain + ".i" in font:
                    marks_fix.append((plain + ".i", g.name))
        if g.name.endswith(".cyrcap") and cats.get(g.name) == "mark":
            stem = g.name[: -len(".cyrcap")]
            if stem + ".cyrl" in font:
                marks_fix.append((stem + ".cyrl", g.name))
    cap_marks = sorted({cap for _, cap in marks_fix})
    sc_glyphs = sorted({*smcp.values(), *c2sc.values(), *(x for v in (*multi_lo.values(), *multi_up.values()) for x in v)}
                       - {"uni02BC"})  # (ŉ's apostrophe, no small cap itself)
    greek_sc = sorted({t for k, t in [*smcp.items(), *c2sc.items()] if script_of(font, k) == "grek"})
    gmarks = greek_marks(font)
    lines = [BEGIN, ""]
    turkish = "i" in smcp and "idotaccent.sc" in font
    if turkish:
        # defined first: GSUB applies lookups in list order, so this must run
        # before SmallCapsLower turns i into the dotless small cap
        lines.append("lookup SmallCapsTurkish {\n    sub \\i by \\idotaccent.sc;\n} SmallCapsTurkish;\n")
    lines.append("lookup SmallCapsLower {")
    lines += [f"    sub \\{k} by \\{v};" for k, v in sorted(smcp.items())]
    lines.append("} SmallCapsLower;\n")
    lines.append("lookup SmallCapsUpper {")
    lines += [f"    sub \\{k} by \\{v};" for k, v in sorted(c2sc.items())]
    lines.append("} SmallCapsUpper;\n")
    for lname, mp in (("SmallCapsLowerIota", multi_lo), ("SmallCapsUpperIota", multi_up)):
        lines.append(f"lookup {lname} {{")
        lines += [f"    sub \\{k} by " + " ".join(f"\\{x}" for x in v) + ";" for k, v in sorted(mp.items())]
        lines.append(f"}} {lname};\n")
    # Decomposed Greek: accents after a small cap are dropped, the dialytika
    # kept (ϊ, ϋ), the ypogegrammeni becomes an adscript iota. Two passes for
    # two marks in a row.
    dier = {"iota.sc": "iotadieresis.sc", "upsilon.sc": "upsilondieresis.sc"}
    for k in (1, 2):
        lines.append(f"lookup SmallCapsGreekAccents{k} {{")
        for sc in greek_sc:
            for m in gmarks:
                out = dier.get(sc, sc) if has_dieresis(m) and dier.get(sc) in font else sc
                lines.append(f"    sub \\{sc} \\{m} by \\{out};")
        lines.append(f"}} SmallCapsGreekAccents{k};\n")
    lines.append("lookup SmallCapsGreekIota {")
    lines.append("    sub [" + " ".join(f"\\{n}" for n in greek_sc) + "] \\uni0345' by \\iota.sc;")
    lines.append("} SmallCapsGreekIota;\n")
    lines.append("@SmallCaps = [" + " ".join(f"\\{n}" for n in sc_glyphs) + "];\n")
    if "germandbls.sc" in font and "s_s.sc" in font:
        lines.append("lookup SmallCapSharpSAsSS {\n    sub \\germandbls.sc by \\s_s.sc;\n} SmallCapSharpSAsSS;\n")
    lines.append("lookup SmallCapMarkForms {")
    lines.append("    # combining accents take their capital form after a small cap")
    lines.append("    lookupflag 0;")
    # but the small capital i keeps the narrow dieresis, an accent over it (ḯ) the capital form
    narrow = [n for m, n in sorted(NARROW_SC) if m == "uni0308" and n in font]
    if narrow and "uni0308.i" in font:
        base_cls = "[" + " ".join(f"\\{n}" for n in narrow) + "]"
        lines.append(f"    sub {base_cls} [\\uni0308 \\uni0308.cap]' by \\uni0308.i;")
        lines.append(f"    ignore sub {base_cls} \\uni0308.i';")
        for m, base in marks_fix:
            if not m.startswith("uni0308"):
                lines.append(f"    sub {base_cls} \\uni0308.i [\\{m}]' by \\{base};")
    for m, base in marks_fix:
        lines.append(f"    sub @SmallCaps [\\{m}]' by \\{base};")
    # past a mark below (ậ), and the second accent of a stack follows the
    # first into its capital form
    b = Builder(font)
    below = sorted(n for n, c in cats.items() if c == "mark" and n in font and b.mark_side(n) == "bottom")
    below_cls = "[" + " ".join(f"\\{n}" for n in below) + "]"
    caps = "[" + " ".join(f"\\{c}" for c in cap_marks) + "]"
    for m, base in marks_fix:
        lines.append(f"    sub @SmallCaps {below_cls} [\\{m}]' by \\{base};")
        lines.append(f"    sub {caps} [\\{m}]' by \\{base};")
    lines.append("} SmallCapMarkForms;\n")
    for tag, lookup in (("smcp", "SmallCapsLower"), ("c2sc", "SmallCapsUpper")):
        # default lookups first: they register for every language system, and
        # a language block below keeps them (include_dflt)
        lines.append(f"feature {tag} {{")
        lines.append(f"    lookup {lookup};")
        lines.append(f"    lookup {lookup}Iota;")
        lines.append("    lookup SmallCapsGreekAccents1;")
        lines.append("    lookup SmallCapsGreekAccents2;")
        lines.append("    lookup SmallCapsGreekIota;")
        lines.append("    lookup SmallCapMarkForms;")
        if tag == "smcp" and turkish:
            lines.append("    script latn;")
            for lang in ("TRK", "AZE", "CRT", "GAG", "KAZ", "TAT"):
                lines.append(f"    language {lang};\n    lookup SmallCapsTurkish;")
        lines.append(f"}} {tag};\n")
    if "germandbls.sc" in font and "s_s.sc" in font:
        lines.append("feature ss02 {")
        lines.append('    featureNames { name "Small caps: SS for ß and ẞ"; };')
        lines.append("    lookup SmallCapSharpSAsSS;")
        lines.append("} ss02;\n")
    lines.append(END)
    return "\n".join(lines), len(smcp), len(c2sc)


def signs_block(font):
    """smcp and c2sc of the signs: a block of its own after the figure forms,
    since lookups run in the order of the file, so that onum, tnum, frac,
    sups and their like keep the figures they are asked for."""
    return "\n".join([
        SIGNS_BEGIN,
        "lookup SmallCapsSigns {",
        *(f"    sub \\{n} by \\{n}.sc;" for n in SIGNS if f"{n}.sc" in font),
        "} SmallCapsSigns;",
        "",
        *(f"feature {tag} {{\n    lookup SmallCapsSigns;\n}} {tag};" for tag in ("smcp", "c2sc")),
        SIGNS_END,
    ])


def write_features(font, log):
    block, n_lo, n_up = features_block(font)
    text = font.features.text
    if BEGIN in text:
        start = text.index(BEGIN)
        end = text.index(END) + len(END)
        text = text[:start] + block + text[end:]
    else:
        anchor = "} loclss01RomanianVariantForms;"
        i = text.index(anchor) + len(anchor)
        text = text[:i] + "\n\n" + block + "\n" + text[i:]
    if SIGNS_BEGIN in text:
        start, end = text.index(SIGNS_BEGIN), text.index(SIGNS_END) + len(SIGNS_END)
    else:
        start = end = text.index("# END figure forms") + len("# END figure forms")
    text = text[:start] + ("" if start < end else "\n\n") + signs_block(font) + text[end:]
    font.features.text = text
    log.append(f"features: smcp {n_lo} glyphs, c2sc {n_up} glyphs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ufo")
    ap.add_argument("--drafts", help="UFO written by scripts/smallcaps_draft.py")
    ap.add_argument("--redraft", action="store_true",
                    help="replace small caps still marked as unreviewed drafts")
    ap.add_argument("--height", type=int,
                    help=f"set the small-cap height (stored in lib {HEIGHT_KEY})")
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--glyphs-only", action="store_true",
                    help="the glyphs only, not the kerning or the features (a partial run, "
                    "scripts/only_run.py: the font holds some of its glyphs)")
    args = ap.parse_args()

    font = ufoLib2.Font.open(args.ufo)
    accepted = acceptances(font)  # the, kept for the glyphs made anew
    from drawn import restore, saved

    kept = saved(args.ufo)  # a generated style's glyphs kept as drawn (drawn.py)
    if args.height:
        font.lib[HEIGHT_KEY] = args.height
    configure(font.lib.get(HEIGHT_KEY, DEFAULT_HEIGHT))
    from upright_aleph import install as install_aleph

    install_aleph(font)
    log, failed = [], []
    if args.drafts:
        drafts = ufoLib2.Font.open(args.drafts)
        import_drafts(font, {g.name: g for g in drafts if g.name.endswith(".sc")}, log,
                      redraft=args.redraft)
    build_aliases(font, log)
    build_accented(font, log, failed)
    build_specials(font, log, failed)
    build_lowercase_only(font, log, failed)
    build_signs(font, log)
    if not args.glyphs_only:
        scale_kerning(font, log)
        write_features(font, log)
    from degenerate import mend_font

    mend_font(font)  # zero segments, lined-up corners (degenerate.py)
    carry(accepted, font)
    restore(kept, font)
    from winding import orient  # wound as the Regular (style_write.write)

    _, left = orient(font)
    if left:
        print("contour direction undecided (overlapping contours wound both ways):", " ".join(sorted(left)))
    font.save()

    kinds = {}
    for line in log:
        kinds[line.split()[0]] = kinds.get(line.split()[0], 0) + 1
    for line in log if args.verbose else [m for m in log if not m.startswith(("draft", "alias", "accented", "sign "))]:
        print(line)
    print("counts:", kinds)
    for f in failed:
        print("FAIL", f)


if __name__ == "__main__":
    main()
