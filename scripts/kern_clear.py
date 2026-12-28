"""Kerning that keeps letters apart: pairs whose inks would touch or run
into each other are loosened just enough to leave CLEAR units between them.

    python scripts/kern_clear.py UFO [--dry-run]

Run on the Regular; make_italic.py and make_bold.py apply it to the styles
they make (after their own kerning), and smallcaps.py again after the small
caps' kerning, so the values follow each style's outlines. Only the entries
of entries() are touched (reviewed collisions: PAIRS, and the sign pairs
found by scripts/quality/collisions.py, glyph by glyph):
an entry already in the kerning is only ever loosened; one that is not
(a letter's exception to its group's pair) is added where its letters
would come too close at the kerning they take now, and left out where
they would not. Besides, every capital before an ascender letter of its
script (ascender_entries(): U b, Н б, Η β) keeps ASCENDER_CLEAR units
of white measured every way above the x-height, and every capital before
a lowercase letter with a mark above (accent_entries) and the short fs
before the letters calt sets them before (short_f_entries) ACCENT_CLEAR. What it changed is recorded in the lib (KEY: the
entries and the values they had, "added" where it added one); undo() puts
those back, so a style made from another (the Bold from the Regular)
starts from the kerning before it and finds its own.

Letters kern_groups.py put in a group though its kerning would bring their
accent too near (lib GUARD_KEY: Ά Ǎ ǐ Ľ ...; and their small caps) are
guarded: each of the group's pairs that would leave less than GUARD units
of white between their ink and the other letter's (kern_coverage's gap)
gets an exception for that letter, as tight as GUARD allows (looser than
unkerned where even that is too near). When the other side is a group, that
exception is measured on the group's representative glyph alone, so a taller
or wider member takes its own glyph-pair exception instead of loosening the
whole group. A guarded member that an entry's
group decides gets its own exception where the group's value leaves it
touching. Idempotent.
"""

import argparse
import math
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pathops
import ufoLib2
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "quality"))
import private_letters
import respace
from kern_coverage import MIN_GAP, Profiles

CLEAR = 20  # units of white the inks keep, measured across
# a sign beside a letter keeps more (chosen on running text,
# proofs/2026-11/sign-clearance-*-2026-11-13.pdf): the opening signs before a
# letter, ! ? after one, the other closing signs after one
OPEN_CLEAR = 100
MARK_CLEAR = 60
CLOSE_CLEAR = 40
# a superior figure (a note's number) after a letter or figure: 60; ª º
# after one keep CLEAR (chosen on proofs/2026-11/superior-clearance-text-2026-11-13.pdf)
SUPERIOR_CLEAR = 60
# a capital's top before an ascender (U b, N l, the italics' V h; Üb on
# the pangram page of samples.pdf, 2026-11-13): their serifs meet in the
# italics and nearly in the Bold, mostly on a diagonal (b's serif just
# above U's), where the measure across has no row in common. Measured
# every way (Ink.white_above), on the inks above the x-height only: foot
# serifs meet before every lowercase letter alike (A n as A b) and are
# spacing's. Chosen on running text (proofs/2026-11/ascender-clearance-2026-11-13.pdf)
ASCENDER_CLEAR = 60
# a capital before a lowercase letter whose mark rises above the x-height
# (N ǐ, U ȉ, H ȉ, the Bold's U ǐ at 0; TODO.md phase 2, 2026-11-13): a
# wide mark on a narrow letter reaches over the capital's serif, on a
# diagonal as the ascenders do. The same measure; GUARD's white, which a
# guarded accent keeps across (kern_groups); chosen by the designer
# (2026-11-14) from 20/40/60 on proofs/2026-11/accent-clearance-2026-11-13.pdf
ACCENT_CLEAR = 40
SUPERIOR_FIGURES = {f + "superior" for f in (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")}
MARKS = ("exclam", "question")
ROW_MARGIN = 20  # rows 10 units apart may miss ink between them: two rows either way
STEP = 2
LIMIT = 800  # no pair needs more: a sign that something else is wrong (ʐ ɲ in the Bold 610 or so: ʐ stands 440 past its advance)
KEY = "org.myiadidot.kernCleared"
GUARD_KEY = "org.myiadidot.kernGuarded"  # {letter: [side, ...]}, by kern_groups.py
GUARD = MIN_GAP  # units of white a guarded letter keeps (kern_groups' measure)
# letters guarded against only these left entries, not in all their pairs
# (GUARD_KEY's): the accented round letters before ſ and ſſ, kerned -60
# (Bold Italic -80) so that ſ's hook overhangs them (ſc too
# wide, 2026-11-05), the accent then under the hook; their other pairs
# left as they were (review: A.sc ö.sc kept at -78)
GUARDED_AGAINST = {
    **{name: ("longs", "longs_longs") for name in (
        "ccaron", "ebreve", "ecaron", "edieresis", "emacron", "obreve", "odieresis", "omacron", "otilde",
        "uni01ED", "uni1E15", "uni1E17", "uni1E21", "uni1E4D", "uni1E51", "uni1E53", "uni1EBD", "uni1EE1")},
}

OGONEK = ("aogonek", "eogonek", "iogonek", "uogonek", "uni01EB", "uni01ED",
          "Aogonek", "Eogonek", "Iogonek", "Uogonek", "uni01EA", "uni01EC")
HORN = ("uni01AF", "uni1EE8", "uni1EEA", "uni1EEC", "uni1EEE", "uni1EF0")  # Ư Ứ Ừ Ử Ữ Ự
# (left, right): glyph or group names, as kerning keys
PAIRS = [
    # the ogonek runs into j's ball (Lithuanian įj ųj, Polish ąj)
    *((o, "public.kern2.j") for o in OGONEK),
    # the Bold Italic's foot serifs meet (A's right, Y's left)
    ("public.kern1.A", "public.kern2.Y"),
    ("A", "Y"),
    ("Aogonek", "Y"),
    # the horn reaches over a small cap's accent (the Bold Italic's Ư ỗ.sc)
    *((h, "public.kern2.O.sc") for h in HORN),
    # hooks and tails that overhang their advance (data_regular.SPACING; found by
    # scripts/quality/derived_spacing.py): ɗ ɠ ʄ over a tall letter, ʐ's
    # tail under ) ], the descenders' tails at a foot serif, the opening
    # bracket over a hook below
    *((a, b) for a in ("uni0257", "uni0260", "uni0284", "uni0290", "uni01AD")
      for b in ("l", "h", "k", "b", "exclam", "question", "parenright", "bracketright")),
    *((a, b) for a in ("uni049B", "uni0497", "uni04B3") for b in ("l", "h", "k", "b")),
    *((a, b) for a in ("uni049A", "uni0496", "uni04B2", "uni0198") for b in ("l", "H")),
    *((a, b) for a in ("parenleft", "bracketleft") for b in ("uni0272", "uni0191", "uni0283")),
    # the opening signs over j's hook (Regular, Bold: [j (j; found by
    # scripts/quality/collisions.py, 2026-11-13)
    *((o, "public.kern2.j") for o in ("parenleft", "bracketleft", "braceleft", "exclamdown", "questiondown")),
]

# The signs set beside letters, by character (scripts/quality/collisions.py
# sweeps them; sets() takes the letters and figures from the font)
CLOSERS = "?!)]}”“’*:;"
OPENERS = "([{„“‘¿¡"
NOTE_LETTERS = ("ordfeminine", "ordmasculine")  # ª º: set after a word, as the superiors
FIGURE_SUFFIXES = {"tf", "zero"}
F_FAMILY = ("f", "longs", "ff", "fi", "fl", "ffi", "ffl")  # f ſ and their ligatures (f_b, longs_t ...)


def sets(font):
    """{name: [glyph names]} for LETTERS FIGURES CAPITALS CLOSERS OPENERS
    SUPERIORS F_FAMILY, as docs/claude/collisions.md defines them: taken
    from the font, so a new letter is in them the day it is added."""
    from data_bold import LINING_FIGURES, SMALL_SUFFIXES

    cut_for = respace.classifier(font, 1, 1)
    superiors = [f + SMALL_SUFFIXES[0] for f in LINING_FIGURES if f + SMALL_SUFFIXES[0] in font]
    superiors += [n for n in NOTE_LETTERS if n in font]
    letters = sorted(g.name for g in font if g.width and cut_for(g.name) and g.name not in superiors)
    oldstyle = tuple(f + "oldstyle" for f in LINING_FIGURES)
    figures, lining = [], []
    for g in font:
        base, *suffixes = g.name.split(".")
        if base in LINING_FIGURES + oldstyle and set(suffixes) <= FIGURE_SUFFIXES | {"sc"}:
            figures.append(g.name)
            if base in LINING_FIGURES and "sc" not in suffixes:
                lining.append(g.name)

    def first_char(name):
        base = name.split(".")[0].split("_")[0]
        if "." not in name and "_" not in name and font[name].unicode is not None:
            return chr(font[name].unicode)
        g = font[base] if base in font else None
        if g is not None and g.unicode is not None:
            return chr(g.unicode)
        return respace.NAMES.get(base) or respace.agl.toUnicode(base)[:1]

    def small(name):
        return name.partition(".")[2].split(".")[0] in ("sc", "c2sc")

    def capital(name):
        c = first_char(name)
        return not small(name) and bool(c) and private_letters.category(c) == "Lu"

    def by_char(chars):
        cmap = {g.unicode: g.name for g in font if g.unicode is not None}
        return [cmap[ord(c)] for c in chars if ord(c) in cmap]

    cmap = {g.unicode: g.name for g in font if g.unicode is not None}
    # three quarters of the way from the x-height to the capitals: t's top
    # (1164 in the Regular, the midway 1159) is no ascender
    mid = font.info.xHeight + 0.75 * (font.info.capHeight - font.info.xHeight)

    def ascender(name):
        """a lowercase letter whose base letter (without its marks) rises
        well above the x-height: b d f h k l þ ß, ľ ḷ by their l, β δ ζ θ λ ξ, б ђ ћ
        (not i j: their dot)"""
        c = first_char(name)
        if small(name) or not c or unicodedata.category(c) != "Ll":
            return False
        # i and j by their dotless forms, the other dotted ones not at
        # all: the dot is no ascender (ĭ î ȉ ǰ, і ї ј, ϳ, ĳ, ɨ)
        first = unicodedata.normalize("NFD", c)[0]
        if first in DOTTED:
            first = DOTTED[first]
            if first is None:
                return False
        base = cmap.get(ord(first))
        box = font[base].getBounds(font) if base is not None else None
        return box is not None and box.yMax > mid

    return {
        "LETTERS": letters,
        "ASCENDERS": [n for n in letters if ascender(n)],
        "SCRIPT": {n: script(first_char(n)) for n in letters},
        "FIGURES": sorted(figures),
        "CAPITALS": sorted([n for n in letters if capital(n)] + lining),
        "CLOSERS": by_char(CLOSERS),
        "OPENERS": by_char(OPENERS),
        "SUPERIORS": superiors,
        "F_FAMILY": [n for n in letters if not small(n) and (
            n.split(".")[0] in F_FAMILY or n.split(".")[0].split("_")[0] in ("f", "longs"))],
    }


def sign_entries(font):
    """The glyph pairs of a sign and a letter or figure: every opening sign
    before one, every closing sign and superior after one, and the case forms
    beside the capitals (reviewed 2026-11-13), the small-cap signs beside
    the small caps, their figures and the capitals. Each glyph pair its own entry,
    so that one member's overhang does not loosen its group."""
    s = sets(font)
    words = s["LETTERS"] + s["FIGURES"]
    out = [(o, b) for o in s["OPENERS"] for b in words]
    out += [(a, c) for a in words for c in s["CLOSERS"] + s["SUPERIORS"]]
    out += [(o + ".case", b) for o in s["OPENERS"] if o + ".case" in font for b in s["CAPITALS"]]
    out += [(a, c + ".case") for c in s["CLOSERS"] if c + ".case" in font for a in s["CAPITALS"]]
    small = [n for n in words if n.partition(".")[2].split(".")[-1] == "sc"]
    small += [n for n in s["CAPITALS"] if n in s["LETTERS"]]
    out += [(o + ".sc", b) for o in s["OPENERS"] if o + ".sc" in font for b in small]
    out += [(a, c + ".sc") for a in small for c in s["CLOSERS"] if c + ".sc" in font]
    return list(dict.fromkeys(out))


def entries(font):
    """PAIRS and sign_entries() (kept as one list for callers expecting both)."""
    return list(dict.fromkeys(list(PAIRS) + sign_entries(font)))


# the letters of a transcription: the IPA's own, and the plain and extended
# Latin and Greek ones it takes
TRANSCRIPTION = {*"abcdefghijklmnopqrstuvwxyzæçðøħŋœβθχⱱ", *map(chr, range(0x250, 0x2A9))}


def transcription_entries(font):
    """(left, right) for every two letters of a transcription (ʈʂ, ɳj), and so
    of plain text (the italics' y f, g f): hooks and tails that overhang their
    advance (data_regular.SPACING) run into the next letter's. Not after f:
    its hook rides over the ascender beside it (short_f_entries)."""
    letters = [g.name for g in font if g.unicode and chr(g.unicode) in TRANSCRIPTION]
    return [(a, b) for a in letters if a not in F_FAMILY for b in letters]


def script(c):
    """LATIN GREEK CYRILLIC ... by the character's name ("" for none)."""
    name = unicodedata.name(c, "") if c else ""
    return name.split(" ")[0]


def ascender_entries(font):
    """(left, right) kerning keys for every capital before an ascender
    letter of the same script: the capital's kerning group (or itself),
    the ascender itself (b h k l have no left-side group; a group such as
    d's would loosen c e o with it)."""
    s = sets(font)
    g1 = {m: g for g, ms in font.groups.items() if g.startswith("public.kern1.") for m in ms}
    figures = set(s["FIGURES"])
    out = []
    for a in s["CAPITALS"]:
        if a in figures or not s["SCRIPT"].get(a):
            continue
        for b in s["ASCENDERS"]:
            if s["SCRIPT"][b] == s["SCRIPT"][a]:
                out.append((g1.get(a, a), b))
    return list(dict.fromkeys(out))


def accent_entries(font):
    """(left, right) kerning keys for every capital before a lowercase
    letter of the same script that carries a mark or dot above and is no
    ascender (ǐ ȉ ĭ ï, ῖ ἶ ϊ, ё й ї): keyed as ascender_entries."""
    s = sets(font)
    g1 = {m: g for g, ms in font.groups.items() if g.startswith("public.kern1.") for m in ms}
    figures, asc = set(s["FIGURES"]), set(s["ASCENDERS"])

    def marked(name):
        g = font[name]
        if name in asc or "." in name or g.unicode is None:
            return False
        c = chr(g.unicode)
        if unicodedata.category(c) != "Ll":
            return False
        d = unicodedata.normalize("NFD", c)
        return d[0] in DOTTED or any(unicodedata.combining(m) == 230 for m in d[1:])

    right = [b for b in s["LETTERS"] if marked(b)]
    out = []
    for a in s["CAPITALS"]:
        if a in figures or not s["SCRIPT"].get(a):
            continue
        for b in right:
            if s["SCRIPT"][b] == s["SCRIPT"][a]:
                out.append((g1.get(a, a), b))
    return list(dict.fromkeys(out))


# the short fs (draft_ligatures.SHORT_F) that calt sets before a letter
# whose mark or ascender f's hook meets (fî fǐ fä fľ; TODO.md phase 2,
# 2026-11-14)
SHORT_F = ("f.short", "ff.short")


def short_f_letters(font, clear=None):
    """The Latin lowercase letters (encoded) whose ink above the x-height
    f's hook comes within clear (ACCENT_CLEAR unless given) of, measured
    every way at the kerning f takes: the class calt's ShortF lookup
    sets f.short before (features.fea; tests/test_f_short.py)."""
    clear = ACCENT_CLEAR if clear is None else clear
    if "f" not in font:
        return []
    keys, _ = kern_lookup(font)
    ink = Ink(font)
    out = []
    for g in font:
        if g.unicode is None or "." in g.name or unicodedata.category(chr(g.unicode)) != "Ll":
            continue
        if not unicodedata.name(chr(g.unicode), "").startswith("LATIN"):
            continue
        k = next((font.kerning[x] for x in keys("f", g.name) if x in font.kerning), 0)
        w = ink.white_above("f", g.name, k, clear)
        if w is not None and w < clear:
            out.append(g.name)
    return sorted(out)


def short_f_entries(font):
    """(f.short or ff.short, letter) for short_f_letters with a mark
    above and no ascender: the short f keeps ACCENT_CLEAR where its
    shorter hook still meets a wide mark reaching back over its stem
    (ǐ ĭ ȉ). Not before the ascenders: the italics' short f is their f,
    whose hook rides over the ascender beside it (German sets f h, f b
    without a ligature; kerned apart, Kaufhaus opened 140 units)."""
    ascenders = set(sets(font)["ASCENDERS"])
    letters = [b for b in short_f_letters(font) if b not in ascenders]
    return [(a, b) for a in SHORT_F if a in font for b in letters]


DOTTED = {"i": "ı", "j": "ȷ", "і": None, "ј": None, "ϳ": None, "ĳ": None, "ɨ": None}

SIGN_NAMES = {}


def sign_names():
    """{"open": names, "close": names} of the signs, by the characters
    (the AGL names; a font without one has no pair with it)."""
    from fontTools import agl

    return {k: {agl.UV2AGL.get(ord(c), f"uni{ord(c):04X}") for c in chars}
            for k, chars in (("open", OPENERS), ("close", CLOSERS))}


def clearance(left, right):
    """The white a pair keeps across: a sign's own (OPEN_CLEAR before a
    letter, MARK_CLEAR for ! ? after one, CLOSE_CLEAR for the other
    closing signs, SUPERIOR_CLEAR for a superior figure), else CLEAR. left and right are glyph names or kerning
    keys; “ ‘ open before a letter and close after one."""
    a, b = (n.removesuffix(".case").removesuffix(".sc") for n in (left, right))
    if not SIGN_NAMES:
        SIGN_NAMES.update(sign_names())
    if a in SIGN_NAMES["open"]:
        return OPEN_CLEAR
    if b in MARKS:
        return MARK_CLEAR
    if b in SUPERIOR_FIGURES:
        return SUPERIOR_CLEAR
    if b in SIGN_NAMES["close"]:
        return CLOSE_CLEAR
    return CLEAR


def kern_lookup(font):
    m1, m2 = {}, {}
    for gname, members in font.groups.items():
        for m in members:
            if gname.startswith("public.kern1."):
                m1[m] = gname
            elif gname.startswith("public.kern2."):
                m2[m] = gname

    def keys(a, b):
        """The kerning keys for glyphs a b, most specific first (the UFO's order)."""
        return [(a, b), (a, m2.get(b)), (m1.get(a), b), (m1.get(a), m2.get(b))]

    def entry(a, b):
        return next((k for k in keys(a, b) if k in font.kerning), None)

    return keys, entry


def members(font, item):
    return [m for m in font.groups.get(item, [item]) if m in font]


class Ink:
    def __init__(self, font):
        self.font = font
        self._rec = {}

    def path(self, name, dx):
        """the glyph's ink, decomposed, moved by dx (drawn once per glyph,
        then only moved: the same points, a fraction of the time)"""
        if name not in self._rec:
            rec = DecomposingRecordingPen(self.font)
            self.font[name].draw(rec)
            p = pathops.Path()
            rec.replay(p.getPen())
            self._rec[name] = p
        return self._rec[name] if dx == 0 else self._rec[name].transform(1, 0, 0, 1, dx, 0)

    def touch(self, a, b, kern, clear=CLEAR):
        """Do a's ink and b's, set after it with kern, come within clear
        units (CLEAR unless given; scripts/quality/collisions.py asks
        for less to measure the white left)?"""
        dx = self.font[a].width + kern - clear
        both = pathops.op(self.path(a, 0), self.path(b, dx), pathops.PathOp.INTERSECTION)
        return abs(both.area) > 1

    def above(self, name):
        """(the ink above the x-height as a path, its outline as points
        at most SAMPLE units apart)"""
        key = ("above", name)
        if key not in self._rec:
            box = pathops.Path()
            pen = box.getPen()
            y, w = self.font.info.xHeight, 100000
            pen.moveTo((-w, y))
            pen.lineTo((-w, y + w))
            pen.lineTo((w, y + w))
            pen.lineTo((w, y))
            pen.closePath()
            top = pathops.op(self.path(name, 0), box, pathops.PathOp.INTERSECTION)
            rec = RecordingPen()
            top.draw(rec)
            self._rec[key] = (top, points(rec.value))
        return self._rec[key]

    def white_above(self, a, b, kern, clear=None):
        """The white between a's ink and b's, set after it with kern, above
        the x-height, measured every way (the nearest two points; 0 where
        they overlap; None where either has no ink there). Only white under
        clear (ASCENDER_CLEAR unless given) is measured exactly: more is
        returned as math.inf."""
        clear = ASCENDER_CLEAR if clear is None else clear
        (pa, qa), (pb, qb) = self.above(a), self.above(b)
        if not len(qa) or not len(qb):
            return None
        dx = self.font[a].width + kern
        if qb[:, 0].min() + dx - qa[:, 0].max() >= clear:
            return math.inf
        qb = qb + (dx, 0)
        qa = qa[qa[:, 0] > qb[:, 0].min() - clear]
        qb = qb[qb[:, 0] < qa[:, 0].max() + clear] if len(qa) else qb[:0]
        if not len(qa) or not len(qb):
            return math.inf
        d = qa[:, None, :] - qb[None, :, :]
        w = float(np.sqrt((d * d).sum(-1)).min())
        if w < 2 * SAMPLE and abs(pathops.op(pa, pb.transform(1, 0, 0, 1, dx, 0),
                                             pathops.PathOp.INTERSECTION).area) > 1:
            return 0
        return w if w < clear else math.inf


SAMPLE = 4  # units between the points of Ink.above's outlines


def points(value):
    """A recorded outline's points, curves and lines cut every SAMPLE units."""
    from fontTools.pens.basePen import decomposeQuadraticSegment

    out, cur, start = [], None, None
    for op, args in value:
        if op == "moveTo":
            cur = start = args[0]
            out.append(cur)
            continue
        if op == "closePath":
            if cur is None or start is None or cur == start:
                continue
            args, op = (start,), "lineTo"
        if op == "lineTo":
            segs = [[cur, args[0]]]
        elif op == "curveTo":
            segs = [[cur, *args]]
        elif op == "qCurveTo":
            if not args:
                continue
            if args[-1] is None:
                pts_q = args[:-1]
                if not pts_q:
                    continue
                cur = start = (
                    (pts_q[-1][0] + pts_q[0][0]) / 2.0,
                    (pts_q[-1][1] + pts_q[0][1]) / 2.0,
                )
                out.append(cur)
                args = (*pts_q, cur)
            if len(args) == 1:
                segs = [[cur, args[0]]]
            else:
                segs, p0 = [], cur
                for a, b in decomposeQuadraticSegment(args):
                    segs.append([p0, a, b])
                    p0 = b
        else:
            continue
        for ctrl in segs:
            c = np.array(ctrl, dtype=float)
            n = max(2, math.ceil(np.abs(np.diff(c, axis=0)).sum() / SAMPLE) + 1)
            t = np.linspace(0, 1, n)[:, None]
            if len(c) == 2:
                pts = c[0] + (c[1] - c[0]) * t
            elif len(c) == 3:
                pts = (1 - t) ** 2 * c[0] + 2 * (1 - t) * t * c[1] + t * t * c[2]
            else:
                pts = (
                    (1 - t) ** 3 * c[0]
                    + 3 * (1 - t) ** 2 * t * c[1]
                    + 3 * (1 - t) * t * t * c[2]
                    + t ** 3 * c[3]
                )
            out.extend(map(tuple, pts))
            cur = tuple(c[-1])
    return np.array(out, dtype=float).reshape(-1, 2)


def needed(ink, pairs, kern, clear=CLEAR):
    """The kerning, from kern up, at which no pair comes within clear
    (None: kern does)."""
    v = kern
    while any(ink.touch(a, b, v, clear=clear) for a, b in pairs):
        v += STEP
        if v - kern > LIMIT:
            raise SystemExit(f"kern_clear: {pairs[0]} still touch at {v}")
    return None if v == kern else v


def needed_above(ink, pairs, kern, clear=None):
    """needed() for the measure every way above the x-height
    (Ink.white_above): the kerning, from kern up, at which every pair
    keeps clear (ASCENDER_CLEAR unless given; None: kern does)."""
    clear = ASCENDER_CLEAR if clear is None else clear
    v = kern
    while True:
        whites = [w for a, b in pairs if (w := ink.white_above(a, b, v, clear)) is not None]
        if not whites or min(whites) >= clear:
            break
        # the white grows by at most what b moves: the missing white at
        # once, in steps of STEP, never past the first value that keeps clear
        v += max(STEP, STEP * math.ceil((clear - min(whites)) / STEP))
        if v - kern > LIMIT:
            raise SystemExit(f"kern_clear: {pairs[0]} still near at {v}")
    return None if v == kern else v


def undo(font):
    """Put back the entries clear() changed, as they were before it."""
    for key, was in font.lib.pop(KEY, {}).items():
        pair = tuple(key.split(" "))
        if was == "added":
            font.kerning.pop(pair, None)
        else:
            font.kerning[pair] = was


# Single authoritative table of clearance families (docs/claude/spacing.md, point 8),
# read by both kern_clear.clear() and scripts/quality/collisions.py:
#   (name, entries_fn, clear_spec, measure)
# where measure is "across" (Ink.touch with clearance(a, b)) or "above"
# (Ink.white_above with fixed clearance).
FAMILIES = (
    ("pairs", lambda font: list(PAIRS), clearance, "across"),
    ("signs", sign_entries, clearance, "across"),
    ("ascenders", ascender_entries, ASCENDER_CLEAR, "above"),
    ("accents", accent_entries, ACCENT_CLEAR, "above"),
    ("short_f", short_f_entries, ACCENT_CLEAR, "above"),
    ("transcription", transcription_entries, clearance, "across"),
)


def measured(font):
    """(left, right, above) for every entry in FAMILIES that clear() measures
    with Ink: across (above=None) first, then the families measured every way
    above the x-height; an entry in two is measured twice, after its first
    value. The guard's exceptions are not among them (guard(), with Profiles)."""
    todo = []
    for _name, fn, clear_spec, measure in FAMILIES:
        above = None if measure == "across" else clear_spec
        todo += [(left, right, above) for left, right in fn(font)]
    return todo


def clear(font, log=None):
    """Loosen PAIRS where they touch (after undoing a previous run)."""
    undo(font)
    keys, entry = kern_lookup(font)
    ink = Ink(font)
    prof = Profiles(font)
    record = {}
    # the guarded letters have exceptions of their own (guard()): they do
    # not loosen their group's pairs
    held = {s: {n for n, side, _ in guarded(font) if side == s} for s in (1, 2)}
    todo = measured(font)
    for left, right, above in todo:
        if left not in font.groups and left not in font or right not in font.groups and right not in font:
            continue
        # the glyph pairs this entry decides: those with no entry as specific
        pairs = []
        for a in members(font, left):
            for b in members(font, right):
                if (a in held[1] and left != a) or (b in held[2] and right != b):
                    continue
                k = keys(a, b)
                if (left, right) in k and not any(x in font.kerning for x in k[:k.index((left, right))]):
                    pairs.append((a, b))
        was = font.kerning.get((left, right))
        if was is None:
            # an exception to the group's pair: from the kerning the letters take now
            now = {font.kerning[entry(a, b)] if entry(a, b) else 0 for a, b in pairs}
            if len(now) > 1:
                raise SystemExit(f"kern_clear: {left} {right} take {sorted(now)}")
            kern = now.pop() if now else 0
        else:
            kern = was
        if above is not None:
            # a group's entry measured on its name-giving glyph (as the
            # groups' pairs are, spacing.md); a member that needs more
            # gets its own exception (the italics' Ĳ in J's group would
            # have set J b at +218)
            model = [(a, b) for a, b in pairs if left in font.groups and a == left.split(".", 2)[2]]
            v = needed_above(ink, model or pairs, kern, above) if pairs else None
            for a, b in (pairs if model else []):
                if a != model[0][0] and (w := needed_above(ink, [(a, b)], kern if v is None else v, above)) is not None:
                    font.kerning[(a, right)] = w
                    record.setdefault(f"{a} {right}", "added")
                    if log is not None:
                        log.append(f"kern_clear: {a} {right} (beyond its group) -> {w}")
        else:
            c = clearance(left, right)
            # cheap first: the rows show which pairs cannot come within c
            pairs = [(a, b) for a, b in pairs if (g := prof.gap(a, b, kern)) is not None and g < c + ROW_MARGIN]
            v = needed(ink, pairs, kern, clear=c) if pairs else None
        if v is not None:
            font.kerning[(left, right)] = v
            record.setdefault(f"{left} {right}", "added" if was is None else was)
            if log is not None:
                log.append(f"kern_clear: {left} {right} {kern} -> {v}")
    by_guard = guard(font, record, log, {(left, right) for left, right, _ in todo})
    # a guarded member was left out of its group's entry above (its accent
    # must not loosen the group) but takes the entry's value all the same,
    # or guard()'s exception: where that value leaves it touching, an
    # exception of its own (the Bold's ( ɉ, 2026-11-13), or guard()'s
    # loosened further (its Profiles measure the white across, this entry's
    # Ink above: the italics' Ɐ b, 2026-11-16)
    _, entry = kern_lookup(font)
    for left, right, above in todo:
        if (left, right) not in font.kerning:
            continue
        own = {}
        for a in members(font, left):
            for b in members(font, right):
                mine = (a, right) if a in held[1] and left != a else (left, b) if b in held[2] and right != b else None
                if mine is None:
                    continue
                e = entry(a, b)
                # guard() now emits glyph-pair exceptions for members taller than their group's model
                if e == (a, b) and e in by_guard:
                    own.setdefault(e, []).append((a, b))
                elif (mine not in font.kerning or mine in by_guard) and e in ((left, right), mine):
                    own.setdefault(mine, []).append((a, b))
        for mine, its in own.items():
            # measured from the entry's value, as without guard(); the pair
            # then takes the looser of the two measures
            kern = font.kerning[(left, right)]
            v = (needed_above(ink, its, kern, above) if above is not None
                 else needed(ink, its, kern, clear=clearance(left, right)))
            if v is not None and mine in by_guard and v <= font.kerning[mine]:
                v = None
            if v is not None:
                font.kerning[mine] = v
                record[f"{mine[0]} {mine[1]}"] = "added"
                if log is not None:
                    log.append(f"kern_clear: {mine[0]} {mine[1]} (guarded) -> {v}")
    if record:
        font.lib[KEY] = record
    return record


def guarded(font):
    """(letter, side, its group) for the guarded letters and their small caps."""
    side = {1: {}, 2: {}}
    for gname, names in font.groups.items():
        for s in (1, 2):
            if gname.startswith(f"public.kern{s}."):
                for m in names:
                    side[s][m] = gname
    for name, sides in sorted(font.lib.get(GUARD_KEY, {}).items()):
        for s in sides:
            for n in (name, name + ".sc"):
                if n in side[s]:
                    yield n, s, side[s][n]


def guarded_all(font):
    """(letter, side, its group, against) in the order guard() walks them:
    guarded() with against None, and GUARDED_AGAINST's letters on the right
    with the left entries they are guarded against; the left side first."""
    full = list(guarded(font))
    held = {(n, s) for n, s, _ in full}
    only = [(n, 2, group, against) for n, (group, against) in sorted(
        (n, (g, a)) for n, a in GUARDED_AGAINST.items()
        for g in [next((k for k, m in font.groups.items() if k.startswith("public.kern2.") and n in m), None)]
        if g is not None and (n, 2) not in held)]
    return sorted([(*t, None) for t in full] + only, key=lambda t: t[1])


def guard(font, record, log=None, inked=()):
    """Exceptions for the guarded letters where their group's pairs bring
    them nearer than GUARD (added to record, and returned).

    When the other side is a group, the group's exception is measured on its
    representative glyph alone (spacing.md point 1), so a single taller or
    wider member (e.g. ǟ ǡ in a's group) takes its own glyph-pair exception
    instead of loosening the whole group. A guarded letter's own entry
    against a group (common_kerning.accented: b's group before ï) is
    measured on every member too (ồ ï), but for those of FAMILIES (inked).
    """
    from italic_kerning import representative

    _, entry = kern_lookup(font)
    prof = Profiles(font)
    added = {}
    # the letters guarded on the left first, each one's exceptions in the
    # kerning before the next is measured: a member of a right group with
    # an exception of its own (ᵬ against ɉ) then answers by it and is not
    # measured for its group, so one member's accent no longer loosens the
    # whole group (b o p ... before ɉ; tried 2026-11-04, rebuilt 2026-11-08)
    for name, s, group, against in guarded_all(font):
        for (left, right), v in list(font.kerning.items()):
            mine, other = (left, right) if s == 1 else (right, left)
            # at any value: at 0 the italics keep the upright's pairs they set
            # plain (italic_kerning.apply), and a pair loosened for the
            # group's model may still be too little for a member's accent
            if mine != group or (against is not None and other not in against):
                continue
            key = (name, other) if s == 1 else (other, name)
            if key in font.kerning or key in added:
                continue
            needs = {}
            for o in members(font, other):
                a, b = (name, o) if s == 1 else (o, name)
                if entry(a, b) != (left, right):
                    continue  # decided by a more specific entry
                gap = prof.gap(a, b, v)
                if gap is not None and gap < GUARD:
                    needs[o] = v + math.ceil(GUARD - gap)
            if not needs:
                continue
            if other not in font.groups:
                # loosened past unkerned where even that is too near (the
                # italics' Ľ's apostrophe in V's arm)
                added[key] = needs[other]
                if log is not None:
                    log.append(f"kern_clear: guard {key[0]} {key[1]} {v} -> {needs[other]}")
            else:
                model = representative(font, other)
                mod_need = needs.get(model)
                base = v if mod_need is None else mod_need
                if mod_need is not None:
                    added[key] = mod_need
                    if log is not None:
                        log.append(f"kern_clear: guard {key[0]} {key[1]} {v} -> {mod_need}")
                for o, need in needs.items():
                    if need > base:
                        own = (name, o) if s == 1 else (o, name)
                        if own not in added:
                            added[own] = need
                            if log is not None:
                                log.append(f"kern_clear: guard {own[0]} {own[1]} {base} -> {need}")
        for (left, right), v in list(font.kerning.items()):
            mine, other = (left, right) if s == 1 else (right, left)
            if mine != name or other not in font.groups or against is not None and other not in against:
                continue
            for o in members(font, other):
                own = (name, o) if s == 1 else (o, name)
                if own in added or (left, right) in inked or entry(*own) != (left, right):
                    continue
                gap = prof.gap(*own, v)
                if gap is not None and gap < GUARD:
                    added[own] = v + math.ceil(GUARD - gap)
                    if log is not None:
                        log.append(f"kern_clear: guard {own[0]} {own[1]} {v} -> {added[own]}")
        # on the right side, (letter, group) would override the group's own
        # exceptions for single letters of that group: carried over as they are
        if s == 1:
            for left, right in list(added):
                if left != name or right not in font.groups:
                    continue
                for o in members(font, right):
                    if (group, o) in font.kerning and (name, o) not in added and (name, o) not in font.kerning:
                        added[(name, o)] = font.kerning[(group, o)]
        for key, v in added.items():
            font.kerning[key] = v
    for key, v in added.items():
        font.kerning[key] = v
        record[f"{key[0]} {key[1]}"] = "added"
    return added


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    font = ufoLib2.Font.open(a.ufo)
    log = []
    before = (dict(font.kerning), font.lib.get(KEY))
    clear(font, log)
    print("\n".join(log) or "kern_clear: nothing to loosen")
    if (dict(font.kerning), font.lib.get(KEY)) != before and not a.dry_run:
        font.save()


if __name__ == "__main__":
    sys.exit(main())
