"""A linguist's text: nothing in it is missing, and no mark meets a letter.

The lines stand in the golden corpus (tests/data/shaping-corpus.txt, under
"Linguistics"), which holds their shaping; here every mark is held clear of
what stands beside it, over the whole line: a mark has its own letter for a
neighbour in test_mark_anchors.py, but the next one in a text."""

import pathops
import pytest
from conftest import DATA
from fontTools.pens.transformPen import TransformPen
from mark_anchors import TOUCH
from shaping_baselines import golden_cases

HEADING = "# --- Linguistics"
JOINED = {"uni0327", "uni0328", "uni0334", "uni0335"}  # marks drawn onto the letter


def lines():
    text = (DATA / "shaping-corpus.txt").read_text(encoding="utf-8").split(HEADING, 1)[1]
    mine = {row.split("|")[0].strip() for row in text.splitlines()[1:]}
    return [case for case in golden_cases() if case[0] in mine]


def meeting(ttfont, shaper, text, features, language):
    """Pairs of glyphs, one of them a mark, whose ink overlaps."""
    glyphs, x, placed = ttfont.getGlyphSet(), 0, []
    for name, advance, dx, dy in shaper.shape(text, features, language=language):
        path = pathops.Path()
        glyphs[name].draw(TransformPen(path.getPen(glyphSet=glyphs), (1, 0, 0, 1, x + dx, dy)))
        if path.bounds:
            placed.append((name, advance, path))
        x += advance
    out = []
    for i, (n, a, p) in enumerate(placed):
        for m, b, q in placed[max(0, i - 5):i]:
            if (a and b) or {n, m} & JOINED:
                continue
            s, t = p.bounds, q.bounds
            if s[0] < t[2] and t[0] < s[2] and s[1] < t[3] and t[1] < s[3] \
                    and abs(pathops.op(p, q, pathops.PathOp.INTERSECTION).area) > TOUCH:
                out.append(f"{m}+{n}")
    return out


def test_every_character_is_there(shaper):
    missing = {c for text, _, _ in lines() for c in text if ord(c) not in shaper.cmap}
    assert not missing, " ".join(f"{c} U+{ord(c):04X}" for c in sorted(missing))


@pytest.mark.parametrize("small", [False, True], ids=["text", "small caps"])
def test_no_mark_meets_a_letter(ttfont, shaper, small):
    assert len(lines()) > 15
    found = {t: hit for t, f, lang in lines()
             if (hit := meeting(ttfont, shaper, t, {**f, **({"smcp": True} if small else {})}, lang))}
    assert not found, "\n".join(f"{t}: {' '.join(h)}" for t, h in found.items())
