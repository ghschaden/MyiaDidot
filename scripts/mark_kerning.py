"""Room for an accent after a hook, made at build time: ʃɪ̃ fɨ̈ ʃĩ ɗə̃.

    python scripts/mark_kerning.py UFO     # what it would add, nothing written

The hook at the top of ʃ ʄ ɗ ɠ ʆ ʧ ſ reaches over the next letter, and ran into
its accent where that letter is narrow. Kerning by pairs does not see a mark typed
after its letter, and would move the letter without one too. mark_anchors.finish
calls this last, on the compiler's copy of the UFO:

    a letter with loose marks    a rule in the kern feature: hook, letter, mark
    an accented character (ĩ)    its own pair, so that both forms stand alike
    f ff before loose marks      f.short ff.short, as calt sets before î ï; then
                                 the same rules
    ʃ ſ before either            uni0283.short longs.short, their hook shortened
                                 as f's (draft_ligatures.short_hook) from the
                                 finished letter; the uprights only, as the
                                 italics' f.short is their f

Each gets just the room that leaves CLEAR units of white between the hook and the
accent, measured every way, and none where that much is there. Marks below are
passed over (ʃɪ̟̃). Nothing without an accent moves. tests/test_mark_kerning.py.
"""

import math
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np
import ufoLib2
from fontTools.pens.recordingPen import DecomposingRecordingPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kern_clear  # noqa: E402
import mark_forms  # noqa: E402

CLEAR = kern_clear.ACCENT_CLEAR
ROW = 2  # of the outlines' rows, in units
ROUND = 20  # the values in steps, so that letters and marks alike share a rule
SHORT = {"f": "f.short", "ff": "ff.short"}  # in the sources
MADE = {"uni0283": "uni0283.short", "longs": "longs.short"}  # here
LETTERS = kern_clear.TRANSCRIPTION | {"ı", "ȷ", "ſ"}  # the hooks, and what carries a loose mark
TOPS = ("Top", "Acute", "Grave", "Dotaccent", "TopMark")
AT = "    # Automatic Code\n} kern;"
CALT = "lookup caltShortF;"


def ink(font, name, from_y):
    """The outline above from_y as points a few units apart."""
    pen = DecomposingRecordingPen(font)
    font[name].draw(pen)
    pts = kern_clear.points(pen.value)
    return pts[pts[:, 1] >= from_y] if len(pts) else pts


def edge(pts, side):
    """Of an outline's points the outermost in each row of ROW units, on the
    side that faces the other glyph (1 right, -1 left): the others cannot decide."""
    order = np.lexsort((-side * pts[:, 0], np.floor(pts[:, 1] / ROW)))
    rows = np.floor(pts[order, 1] / ROW)
    return pts[order][np.r_[True, rows[1:] != rows[:-1]]] if len(pts) else pts


def distance(a, b, clear):
    """How far right of the edge a the edge b must be moved, at the least, to keep
    clear units of white every way; None where they are never that near."""
    dy = np.abs(a[:, None, 1] - b[None, :, 1])
    near = dy < clear
    if not near.any():
        return None
    return float((a[:, None, 0] - b[None, :, 0] + np.sqrt(np.maximum(clear**2 - dy**2, 0)))[near].max())


def hooked(font):
    """The letters of a transcription whose top reaches past their advance, the slant
    taken off, and the short f's."""
    slope = math.tan(math.radians(-(font.info.italicAngle or 0)))
    out = [n for n in (*SHORT.values(), *MADE.values()) if n in font]
    for g in font:
        c = chr(g.unicode) if g.unicode else ""
        if c not in LETTERS or g.name in SHORT:
            continue
        top = ink(font, g.name, font.info.xHeight + 150)
        if len(top) and (top[:, 0] - (top[:, 1] - font.info.xHeight) * slope).max() > g.width + 20:
            out.append(g.name)
    return sorted(out)


def marks_above(font):
    """{mark: {anchor: (x, y)}} for the marks set above a letter."""
    category = font.lib.get("public.openTypeCategories", {})
    out = {}
    for g in font:
        own = {a.name[1:]: (a.x, a.y) for a in g.anchors if a.name[0] == "_" and a.name[1:] in TOPS}
        if own and category.get(g.name) == "mark" and (g.unicode or g.name.endswith(".i")):
            out[g.name] = own
    return out


def followers(font):
    """(loose, composed): {lowercase letter a mark above can follow: ({anchor:
    (x, y)}, narrow)}, narrow where it takes the accents .i, and {accented
    character: [(accent, x, y)]}."""
    loose, composed = {}, {}
    for g in font:
        c = chr(g.unicode) if g.unicode else ""
        plain = g.name.endswith(".dotless")
        if not plain and (not c or unicodedata.category(c) != "Ll" or not unicodedata.name(c, "").startswith(("LATIN", "GREEK"))):
            continue
        if g.name in ("i", "j"):  # dotless before a mark
            continue
        at = {a.name: (a.x, a.y) for a in g.anchors if a.name in TOPS}
        if at and (plain or c in LETTERS):
            loose[g.name] = at, plain or g.name in ("dotlessi", "uni0237")
        if c and any(unicodedata.combining(m) == 230 for m in unicodedata.normalize("NFD", c)[1:]):
            parts = [p for p in g.components if (b := font[p.baseGlyph].getBounds(font))
                     and b.yMin + p.transformation[5] > font.info.xHeight]
            if parts:
                composed[g.name] = [(p.baseGlyph, p.transformation[4], p.transformation[5]) for p in parts]
    return loose, composed


class Room:
    """What a hook lacks before the letters with an accent."""

    def __init__(self, font, clear=None):
        self.font, self.clear = font, CLEAR if clear is None else clear
        self.keys, _ = kern_clear.kern_lookup(font)
        self.loose, self.composed = followers(font)
        self.marks = marks_above(font)
        self.edges, self.known = {}, {}

    def reach(self, a, mark, y):
        """How far right of a's origin the mark's must stand at height y (-inf: anywhere)."""
        if (a, mark, y) not in self.known:
            for n, low, side in ((a, self.font.info.xHeight, 1), (mark, -9999, -1)):
                if (n, side) not in self.edges:
                    self.edges[n, side] = edge(ink(self.font, n, low), side)
            m = self.edges[mark, -1]
            d = distance(self.edges[a, 1], m + (0, y), self.clear) if len(m) else None
            self.known[a, mark, y] = -math.inf if d is None else d
        return self.known[a, mark, y]

    def kern(self, a, b):
        return next((self.font.kerning[k] for k in self.keys(a, b) if k in self.font.kerning), 0)

    def pair(self, a, b):
        """Before the accented character b."""
        at = self.font[a].width + self.kern(a, b)
        return max(self.reach(a, m, round(y)) - x for m, x, y in self.composed[b]) - at

    def classes(self, a):
        """[(letters, marks, units)], every letter in one set of letters and
        every mark in one of marks: the letters by where they carry the accent,
        the marks by how far they reach, each in steps of ROUND."""
        letters, reaches = defaultdict(set), defaultdict(dict)
        for b, (at, narrow) in self.loose.items():
            x = min(x for x, _ in at.values())
            high = tuple(sorted((n, round(y / ROUND) * ROUND) for n, (_, y) in at.items()))
            letters[math.floor((self.font[a].width + self.kern(a, b) + x) / ROUND) * ROUND, high, narrow].add(b)
        for m, own in self.marks.items():
            for _, high, narrow in letters:
                heights = dict(high)
                hit = next((n for n in own if n in heights), None)
                if hit is None or (m + ".i" in self.marks if narrow else m.endswith(".i")):
                    continue
                r = self.reach(a, m, round(heights[hit] - own[hit][1])) + own[hit][0]
                reaches[m][high, narrow] = r if r == -math.inf else math.ceil(r / ROUND) * ROUND
        alike = defaultdict(set)
        for m, row in reaches.items():
            alike[tuple(sorted(row.items()))].add(m)
        out = []
        for (x, high, narrow), its in letters.items():
            for row, ms in alike.items():
                if (v := dict(row).get((high, narrow), -math.inf) - x) > 0:
                    out.append((its, ms, v))
        return sorted(out, key=lambda t: (t[2], sorted(t[0]), sorted(t[1])))


def cls(names):
    return "[" + " ".join("\\" + n for n in sorted(names)) + "]"


def short_forms(font):
    """{letter: its short form}, those of MADE drawn from the finished letter."""
    if not font.info.italicAngle:
        from draft_ligatures import put_short

        for name, new in MADE.items():
            if name in font and new not in font:
                put_short(font, new, name)
                mark_forms.like(font, new, name, "base")
    return {a: b for a, b in {**SHORT, **MADE}.items() if a in font and b in font}


def finish(font, clear=None):
    """The rules and pairs added; {hook: [(letters, marks, units)]}, {pair: units}."""
    text = font.features.text or ""
    if "kernHookAccent" in text or AT not in text:
        return {}, {}
    forms = short_forms(font)
    room = Room(font, clear)
    flag = f"    lookupflag UseMarkFilteringSet {cls(room.marks)};"
    hooks = hooked(font)
    pairs = {(a, b): room.kern(a, b) + math.ceil(v) for a in hooks for b in room.composed if (v := room.pair(a, b)) > 0}
    rules = {a: found for a in hooks if (found := room.classes(a))}
    if CALT in text:  # the short form where the letter's own hook would meet the accent
        loose = []
        for f, new in forms.items():
            meets, alike = defaultdict(set), defaultdict(set)  # {letter: marks}, and the letters by those
            for bs, ms, _ in room.classes(f):
                for b in bs:
                    meets[b] |= ms
            for b, ms in meets.items():
                alike[tuple(sorted(ms))].add(b)
            loose += [f"    sub \\{f}' {cls(bs)} {cls(ms)} by \\{new};" for ms, bs in sorted(alike.items())]
        whole = [f"    sub \\{f}' {cls(its)} by \\{new};" for f, new in forms.items()
                 if f in MADE and (its := [b for b in room.composed if room.pair(f, b) > 0])]
        for name, head, subs in (("caltShortMarks", [flag], loose), ("caltShortEsh", [], whole)):
            if subs:
                block = "\n".join([f"lookup {name} {{", *head, *subs, f"}} {name};"])
                text = text.replace("lookup caltShortF {", block + "\n\nlookup caltShortF {", 1)
                text = text.replace(CALT, CALT + f"\n      lookup {name};")
    font.kerning.update(pairs)
    blocks = [f"lookup kernHookAccent{i} {{\n{flag}\n" + "\n".join(
        f"    pos \\{a}' <0 0 {v} 0> {cls(bs)} {cls(ms)};" for bs, ms, v in found) + f"\n}} kernHookAccent{i};"
        for i, (a, found) in enumerate(rules.items())]
    if blocks:
        at = text.rindex("feature kern {")
        text = text[:at] + "\n\n".join(blocks) + "\n\n" + text[at:]
        text = text.replace(AT, "".join(f"    lookup kernHookAccent{i};\n" for i in range(len(blocks))) + AT)
    font.features.text = text
    return rules, pairs


def main():
    import mark_anchors

    font, run = ufoLib2.Font.open(sys.argv[1]), finish
    sys.modules["mark_kerning"].finish = lambda font: {}
    mark_anchors.finish(font)
    rules, pairs = run(font)
    for a, found in rules.items():
        for bs, ms, v in found:
            print(a, f"+{v}", *sorted(bs), "before", *sorted(ms))
    for (a, b), v in sorted(pairs.items()):
        print(a, b, v)
    print(f"{Path(sys.argv[1]).name}: {len(rules)} hooks, {sum(map(len, rules.values()))} rules, {len(pairs)} pairs",
          file=sys.stderr)


if __name__ == "__main__":
    main()
