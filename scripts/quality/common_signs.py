"""Common pairs the letters' measure does not judge: a letter or figure beside a
sign, two small caps, a capital and a small cap.

    python scripts/quality/common_signs.py STYLE FONT.otf

Listed is a pair that two measures both put outside the range of the references
(spacing_audit.REFS, four of them or more, three for small caps), on the same side:

    white    spacing_audit's, plain and over the font's own n n, by MARGIN units
    second   beside a sign the nearest distance of the two inks, by INK units;
             of small caps capsc_pairs' gap over h h (H h), by GAP

The second is taken only where the first finds something, so a run is short.
Where the first cannot judge (the apostrophe above an s shares too few heights
with it), a pair beside a sign is judged by the second alone, by ALONE units; one
that neither can judge is reported, never passed over in silence. Every quote and
bracket beside every letter: quote_letters.py.
The pairs beside signs: tests/data/common-signs.txt; the small caps' are the
letters' of tests/data/common-pairs.txt. Held by tests/test_common_signs.py.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "quality")]
import capsc_pairs  # noqa: E402
import spacing_audit as audit  # noqa: E402

MARGIN, INK, ALONE, GAP = 20, 10, 40, 0.15
SC = {"smcp": True}
DATA = ROOT / "tests" / "data"


def read(name):
    lines = (DATA / name).read_text(encoding="utf-8").splitlines()
    return [p for line in lines if not line.startswith("#") for p in line.split()]


def ink(font, pair):
    """The nearest distance of the two inks, kerned, at 2048 to the em."""
    shaped = font.b._shape_pair(pair)
    if not shaped:
        return None
    a, b, dx = shaped
    left, right = font.b._ink(a)[1][::2], font.b._ink(b)[1][::2] + (dx, 0.0)
    return float(min(np.sqrt(((left[:, None] - part[None]) ** 2).sum(-1)).min() for part in np.array_split(right, 8)))


def gap(font, pair):
    """capsc_pairs' gap of a pair in smcp over that of h h (H h)."""
    small = font.small_cap(pair)
    plain = font.small_cap("Hh" if pair[0].isupper() else "hh")
    if not small or not plain or (pair[0].islower() and small[0][0] == font.cmap[ord(pair[0])]):
        return None
    h = font.top(plain[0][1])
    got, base = (font.gap(names, adv[0], h) for names, adv in (small, plain))
    return got / base if got is not None and base else None


def findings(style, otf):
    """({pair beside a sign: units off}, {small caps' pair: units off}, [pairs beside signs not judged]), + loose"""
    paths = [p for n in audit.REFS for e in ("ttf", "otf") if (p := ROOT / f"build/refs/{n}-{style}.{e}").exists()]
    if len(paths) < 4:
        raise FileNotFoundError("references missing (scripts/quality/fetch_refs.py)")
    me, refs = audit.Font(otf), [audit.Font(p) for p in paths]
    rhythm = {f: f.white("n", {}, "n", {})[0] for f in (me, *refs)}
    caps, unjudged = {}, []

    def cap_font(f):
        if f not in caps:
            caps[f] = capsc_pairs.Font(str(f.b.path))
        return caps[f]

    def judged(pairs, features, least, second, margin, alone=None):
        out = {}
        for pair in pairs:
            fa, fb = features(pair)
            mine = me.white(pair[0], fa, pair[1], fb)
            theirs = [(w[0], rhythm[f]) for f in refs if (w := f.white(pair[0], fa, pair[1], fb)) and mine and w[1] == mine[1]]
            if len(theirs) < least:
                if alone:
                    m, got = second(me, pair), [x for f in refs if (x := second(f, pair)) is not None]
                    if m is None or len(got) < least:
                        unjudged.append(pair)
                    elif abs(d := audit.outside(m, got)) >= alone:
                        out[pair] = round(d)
                continue
            off = audit.verdict(mine[0], rhythm[me], *zip(*theirs)) * me.xh / 100
            if abs(off) < MARGIN:
                continue
            m = second(me, pair)
            got = [x for f in refs if (x := second(f, pair)) is not None]
            if m is None or len(got) < least:
                continue
            if abs(d := audit.outside(m, got)) >= margin and d * off > 0:
                out[pair] = round(off)
        return out

    signs = judged(read("common-signs.txt"), lambda p: ({}, {}), 4, ink, INK, ALONE)
    small = [p for p in read("common-pairs.txt") if p[0].isalpha() and p[1].islower()]
    return signs, judged(small, lambda p: (SC if p[0].islower() else {}, SC), 3,
                         lambda f, p: gap(cap_font(f), p), GAP), unjudged


if __name__ == "__main__":
    for kind, found in zip(("beside signs", "small caps", "not judged"), findings(*sys.argv[1:]), strict=True):
        print(kind, found or "none")
