"""What stays fixed from 1.000 on (README.md, "Versions and layout
stability"): the line height, the widths of the common glyphs and the
kerning between them, recorded per style in tests/data/layout-metrics*.json.

    python scripts/update_test_data.py --metrics --ufo UFO     (record)
    tests/test_layout_metrics.py                               (compare)

The common glyphs: coverage.common_letters(), the figures, punctuation,
signs and spaces of the same sets, and every form of theirs (small
capitals, old-style and tabular figures, case and local forms, ligatures
of common letters). Glyphs added later are not a change, nor is anything
of a rare letter. A glyph taken away is.

The kerning is compared as it falls on two glyphs, whatever groups and
exceptions give it, so moving a pair from a group to its members is no
change. It is recorded by classes: the glyphs kerned alike on the left
(on the right) of all the others stand under the first of them.

From 1.000 on --metrics records additions only; a change needs a new major
version.
"""

import re
import unicodedata

import coverage
import numpy as np

VERTICAL = ("unitsPerEm", "openTypeHheaAscender", "openTypeHheaDescender", "openTypeHheaLineGap",
            "openTypeOS2TypoAscender", "openTypeOS2TypoDescender", "openTypeOS2TypoLineGap",
            "openTypeOS2WinAscent", "openTypeOS2WinDescent", "openTypeOS2Selection")
BLANKS = {0x20, 0xA0, 0x202F, *range(0x2000, 0x200B)}
LIGATURES = set(range(0xFB00, 0xFB07))
FORM = re.compile(r"(oldstyle|superior|inferior)$")
LEFT, RIGHT = "public.kern1.", "public.kern2."


def common_codes():
    signs = {cp for s in coverage.COMMON_SETS for cp in coverage.unicodes(s)
             if unicodedata.category(chr(cp))[0] in "NPS"}
    return coverage.common_letters() | signs | BLANKS | LIGATURES


def common_glyphs(font):
    """The names of the common glyphs and their forms, sorted."""
    codes = common_codes()
    encoded = {g.name for g in font if set(g.unicodes) & codes}

    def common(name):
        if name in encoded:
            return True
        if font[name].unicodes and not name.endswith(("superior", "inferior")):
            return False  # a character of its own, and not a common one
        base = name.split(".")[0]
        parts = [FORM.sub("", part) for part in base.split("_")]
        return bool(base) and all(p in encoded for p in parts)

    return sorted(g.name for g in font if common(g.name))


def kerning_matrix(font, names):
    """The kerning on each two of names, as the font sets it: a pair of
    glyphs before glyph and group, before group and glyph, before groups."""
    at = {n: i for i, n in enumerate(names)}
    out = np.zeros((len(names), len(names)), dtype=np.int32)
    ranked = sorted(font.kerning.items(),
                    key=lambda kv: (not kv[0][0].startswith(LEFT)) * 2 + (not kv[0][1].startswith(RIGHT)))
    for (a, b), value in ranked:  # the weakest first, overwritten by the stronger
        rows, cols = ([at[n] for n in (font.groups.get(s, ()) if s.startswith(p) else (s,)) if n in at]
                      for s, p in ((a, LEFT), (b, RIGHT)))
        if rows and cols:
            out[np.ix_(rows, cols)] = value
    return out


def _classes(matrix, names):
    """[(first row's index, its names)] of the rows that are alike"""
    seen = {}
    for i, row in enumerate(matrix):
        seen.setdefault(row.tobytes(), []).append(i)
    return [(m[0], " ".join(names[i] for i in m)) for m in seen.values()]


def collect(font):
    names = common_glyphs(font)
    matrix = kerning_matrix(font, names)
    left, right = _classes(matrix, names), _classes(matrix.T.copy(), names)
    pairs = {}
    for i, _ in left:
        row = {names[j]: int(matrix[i, j]) for j, _ in right if matrix[i, j]}
        if row:
            pairs[names[i]] = row
    return {
        "major": font.info.versionMajor or 0,
        "vertical": {k: getattr(font.info, k) for k in VERTICAL},
        "widths": {n: font[n].width for n in names},
        "left": {names[i]: members for i, members in left},
        "right": {names[j]: members for j, members in right},
        "pairs": pairs,
    }


def _recorded_matrix(data, names):
    at = {n: i for i, n in enumerate(names)}
    left = {k: [at[n] for n in v.split()] for k, v in data["left"].items()}
    right = {k: [at[n] for n in v.split()] for k, v in data["right"].items()}
    out = np.zeros((len(names), len(names)), dtype=np.int32)
    for a, row in data["pairs"].items():
        for b, value in row.items():
            out[np.ix_(left[a], right[b])] = value
    return out


def changes(data, font):
    """What of the recorded data the font has otherwise, a line each."""
    out = [f"line height: {k} {was} -> {getattr(font.info, k)}"
           for k, was in data["vertical"].items() if getattr(font.info, k) != was]
    names = list(data["widths"])
    for n, was in data["widths"].items():
        if n not in font:
            out.append(f"glyph gone: {n}")
        elif font[n].width != was:
            out.append(f"width: {n} {was} -> {font[n].width}")
    was, now = _recorded_matrix(data, names), kerning_matrix(font, names)
    out += [f"kerning: {names[i]} {names[j]} {was[i, j]} -> {now[i, j]}" for i, j in np.argwhere(was != now)]
    return out


def may_record(data, font):
    """Whether changes may be recorded: before 1.000, or with a new major version."""
    major = font.info.versionMajor or 0
    return major < 1 or major > data["major"]
