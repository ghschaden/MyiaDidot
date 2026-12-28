"""Letters that all but touch: the smallest distance of two neighbours' inks.

    python scripts/quality/nearest.py STYLE FONT.otf

test_latin_pairs and common_signs.py judge the white averaged over the letters'
height, and collisions.py the signs: two serifs' tips may meet in a pair whose
average is right (the Bold's T u stood 4 units apart, 2026-12-26). Here the
nearest distance every way, kerning on, ligatures off (but f's pairs as text sets
them: fi a ligature, f before į the short one), at 2048 to the em. Listed
is a pair nearer than FLOOR and more than BELOW nearer than the nearest of the
references that set it (where fewer than two do: nearer than BARE):

    letters     tests/data/common-pairs.txt, its capitals and small letters
    small caps  the same in smcp, a capital first as a capital
    accented    the letters composed on them, after and before what overhangs
    Cyrillic, Greek   every two small letters, and a capital before one, in small caps too,
                and every two capitals, the Greek ones with tonos too (2026-12-27)
    hooks       letters with something that stands out (HOOKS: Ľ Ƙ ł Ɗ ...)

Held by tests/test_nearest.py.
"""

import sys
import unicodedata
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "quality")]
import spacing_audit as audit  # noqa: E402
from kern_clear import SAMPLE  # noqa: E402

FLOOR, BELOW, BARE = 45, 10, 20
COARSE = 6
SC = {"smcp": True}
TEXT = {"calt": True, "liga": True}  # f's pairs as text sets them: ligatures (not judged) and the short f
OVERHANG = ("TVWYFPKLRAfrvwyk", "aeiouycs"), ("TKLRAYf", "aeiouvwyt")
CYRILLIC = "абвгдежзийклмнопрстуфхцчшщъыьэюяіїєґ"
GREEK = "αβγδεζηθικλμνξοπρσςτυφχψωάέήίόύώ"
# (first letters, second letters, features) of what stands out beside its letter: a caron, hook or stroke
# (the designer's choice of 2026-12-27, small-cap ɓ ɗ of 2026-12-28)
CAPS, SMALL = "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"
HOOKS = (("Ľ", CAPS, False), ("Ŋ", "U", False), ("Ƙ", "AIU" + SMALL, False), ("Ƙ", SMALL, True), ("U", "ƁƊ", False),
         ("ľ", SMALL, True), ("ł", "nupy", False), ("GS", "ł", False), (SMALL, "ɓɗ", True))
TONOS, TONOS_FLOOR = "ΆΈΉΊΌΎΏ", 35  # kern_clear's guard sets a tonos 40 from the letter before


def common():
    lines = (ROOT / "tests" / "data" / "common-pairs.txt").read_text(encoding="utf-8").splitlines()
    return [p for line in lines if not line.startswith("#") for p in line.split() if p.isalpha()]


def composed(cmap):
    out = {}
    for u in cmap:
        base = unicodedata.normalize("NFD", chr(u))[0]
        if (0xC0 <= u < 0x250 or 0x1E00 <= u < 0x1F00) and base.isascii() and base != chr(u):
            out.setdefault(base, []).append(chr(u))
    return out


def gap(font, pair, features=({}, {}), limit=10000):
    """The nearest distance of the pair's inks, or None: not in the font, or past limit."""
    a, b = (font.glyph(c, f) for c, f in zip(pair, features, strict=True))
    if not a or not b or len(shaped := font.shape(pair, *features)) != 2:
        return None
    (a, advance, _), (b, _, offset) = shaped
    left, right = font.b._ink(a)[1], font.b._ink(b)[1]
    if not len(left) or not len(right):
        return None
    right = right + (advance + offset, 0.0)
    # every COARSE-th point first: they lie SAMPLE apart, so this is at most 2 * SAMPLE * COARSE too far
    rough = float(np.sqrt(((left[::COARSE, None] - right[None, ::COARSE]) ** 2).sum(-1).min()))
    if rough > limit + 2 * SAMPLE * COARSE:
        return None
    # only these can be as near as that
    left, right = left[left[:, 0] >= right[:, 0].min() - rough], right[right[:, 0] <= left[:, 0].max() + rough]
    near = min(((left[:, None] - part[None]) ** 2).sum(-1).min() for part in np.array_split(right, 1 + len(right) // 200))
    return float(np.sqrt(near)) if near <= limit * limit else None


def items(cmap):
    """{key: (pair, features)}"""
    pairs, plain = common(), ({}, {})
    out = {p: (p, plain) for p in pairs}
    out.update({f"sc {p}": (p, (SC if p[0].islower() else {}, SC)) for p in pairs if p[1].islower()})
    marked, known = composed(cmap), set(pairs)
    for i, (firsts, seconds) in enumerate(OVERHANG):
        for a in firsts:
            for b in seconds:
                if a + b in known:
                    out.update({p: (p, plain) for c in marked.get((a, b)[1 - i], ()) for p in [a + c if i == 0 else c + b]})
    for alphabet in (CYRILLIC, GREEK):
        for b in alphabet:
            for a in alphabet:
                if a != "ς":
                    out[a + b] = (a + b, plain)
                    if b != "ς":
                        out[f"sc {a + b}"] = (a + b, (SC, SC))
                        if a.upper() != a and len(a.upper()) == 1:
                            out[f"sc {a.upper() + b}"] = (a.upper() + b, ({}, SC))
                    if a.upper() != a and len(a.upper()) == 1:
                        out[a.upper() + b] = (a.upper() + b, plain)
        capitals = [c.upper() for c in alphabet if c != "ς" and len(c.upper()) == 1]
        out.update({a + b: (a + b, plain) for a in capitals for b in capitals})
    for firsts, seconds, small in HOOKS:
        for p in (a + b for a in firsts for b in seconds):
            if small:
                out.setdefault(f"sc {p}", (p, (SC if p[0].islower() else {}, SC)))
            else:
                out.setdefault(p, (p, plain))
    out = {k: (p, (TEXT, TEXT)) if p[0] in "fḟ" and fs == plain else (p, fs) for k, (p, fs) in out.items()}
    return {k: v for k, v in out.items() if all(ord(c) in cmap for c in v[0])}


def findings(style, otf, floor=FLOOR):
    """{key: (units between the inks, the nearest of the references or None)}"""
    paths = [p for n in audit.REFS for e in ("ttf", "otf") if (p := ROOT / f"build/refs/{n}-{style}.{e}").exists()]
    if len(paths) < 4:
        raise FileNotFoundError("references missing (scripts/quality/fetch_refs.py)")
    me, refs, out = audit.Font(otf), None, {}
    for key, (pair, features) in items(me.b.cmap).items():
        mine = gap(me, pair, features, min(floor, TONOS_FLOOR) if pair[1] in TONOS else floor)
        if mine is None:
            continue
        refs = refs or [audit.Font(p) for p in paths]
        having = [f for f in refs if all(ord(c) in f.b.cmap for c in pair) and gap(f, pair, features) is not None]
        if len(having) < 2:
            if mine < BARE:
                out[key] = round(mine), None
        elif not any(gap(f, pair, features, mine + BELOW) is not None for f in having):
            out[key] = round(mine), round(min(g for f in having if (g := gap(f, pair, features)) is not None))
    return out


if __name__ == "__main__":
    for key, (mine, theirs) in sorted(findings(*sys.argv[1:]).items(), key=lambda x: x[1][0]):
        print(f"{key}  {mine}  references from {theirs}")
