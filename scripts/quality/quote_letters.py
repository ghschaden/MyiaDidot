"""Every quote and bracket beside every letter, small and in small caps.

    python scripts/quality/quote_letters.py STYLE FONT.otf

common_signs.py judges the pairs common in the Declaration of Human Rights, which
has hardly a quotation: the opening quote before l stood too near in three styles
and nothing said so (2026-12-26). Here the nearest distance of the two inks
(nearest.gap, at 2048 to the em), judged twice:

    range   outside the references' (four or more, three for small caps) by OUT
    kin     by APART from the median of the letters of one shape on that side
            (KIN), where the references' own letters of the shape stand together

Of each pair of signs with one inner side (' and ", the guillemets) the double one.
Held by tests/test_quote_letters.py.
"""

import statistics
import sys
from pathlib import Path
from string import ascii_lowercase

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "quality")]
import spacing_audit as audit  # noqa: E402
from nearest import SC, gap  # noqa: E402

OUT, APART = 20, 30
OPENING, CLOSING = "\u201c\u201e\u00ab([", "\u201d\u00bb)]"
# (small caps?, letter before the sign?): letters alike on the side that meets it
# (no descenders: they reach under a low quote or into a bracket)
KIN = {(False, False): ("bhl", "mnr", "ceo"), (False, True): ("hmn", "bo"),
       (True, False): ("bdefhiklpr", "cgo"), (True, True): ("do",)}


def findings(style, otf):
    """({key: units off the references' range}, {key: units off its kin}), + loose; "sc" before a small cap's"""
    paths = [p for n in audit.REFS for e in ("ttf", "otf") if (p := ROOT / f"build/refs/{n}-{style}.{e}").exists()]
    if len(paths) < 4:
        raise FileNotFoundError("references missing (scripts/quality/fetch_refs.py)")
    me, refs = audit.Font(otf), [audit.Font(p) for p in paths]
    ranged, kin = {}, {}
    for small in (False, True):
        for sign, after in [(s, False) for s in OPENING] + [(s, True) for s in CLOSING]:
            def distance(font, letter, sign=sign, after=after, small=small):
                f = SC if small else {}
                return gap(font, letter + sign if after else sign + letter, (f, {}) if after else ({}, f))

            mine = {c: distance(me, c) for c in ascii_lowercase}
            theirs = [{c: distance(f, c) for c in ascii_lowercase} for f in refs]
            for c, m in mine.items():
                got = [t[c] for t in theirs if t[c] is not None]
                if m is not None and len(got) >= (3 if small else 4) and abs(d := audit.outside(m, got)) >= OUT:
                    ranged[("sc " if small else "") + (c + sign if after else sign + c)] = round(d)
            for letters in KIN[small, after]:
                middle = statistics.median(mine[c] for c in letters)
                for c in letters:
                    own = [t[c] - statistics.median(t[x] for x in letters) for t in theirs if all(t[x] is not None for x in letters)]
                    d = mine[c] - middle
                    if abs(d) >= APART and own and abs(audit.outside(d, own)) >= OUT / 2:
                        kin[("sc " if small else "") + (c + sign if after else sign + c)] = round(d)
    return ranged, kin


if __name__ == "__main__":
    for kind, found in zip(("range", "kin"), findings(*sys.argv[1:]), strict=True):
        print(kind, found or "none")
