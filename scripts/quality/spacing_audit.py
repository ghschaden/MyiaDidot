"""The whole font's spacing against the references', kind by kind.

    python scripts/quality/spacing_audit.py STYLE FONT.otf [--out FILE] [--json FILE]

The other spacing checks each see one part, and most measure a pair over
the font's own n n or H H: a whole kind standing too tight, or a space too
wide, passes them (the bolds' word space and the old-style figures did,
2026-12-25). Here every kind of character is set beside every kind it
meets in text, kerning on, ligatures off, and measured twice:

    white   the white between the two, in per cent of the x-height
    share   the same over the font's own median white in lowercase text

White: the mean over the rows where both have ink, a row counted for at
most 0.2 of the cap height more than the nearest. Signs that face the letter
in fewer than MIN_ROWS rows (T . or A ”): the plain distance between their
extremes, upright.

Listed is only what lies outside the range of all references that have the
glyphs (MIN_REFS at least) in both measures, the same way, by more than
TOLERANCE per cent of the x-height:

    kinds   the median pair of two kinds together
    sides   one character's side, the median over its partners of a kind
    pairs   single pairs, the furthest first

Candidates for the eye, not a gate. No reference: the small-cap figures and
signs (none of the references has them), said at the end with the font's
own numbers.
"""

import argparse
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "quality")]
import italic_kerning as K  # noqa: E402

REFS = ("BodoniModa-11", "LibreBodoni", "OldStandard", "EBGaramond", "GFSDidot", "LibertinusSerif", "CharisSIL")
MIN_REFS, MIN_ROWS, TOLERANCE = 2, 6, 1.5
OFF = {"liga": False, "clig": False, "dlig": False, "calt": False, "hlig": False}
LINING, OLDSTYLE = {"lnum": True, "pnum": True}, {"onum": True, "pnum": True}
KINDS = {  # name: (characters, features)
    "lower": ("abcdefghijklmnopqrstuvwxyzßæœøðþłđħŋı", {}),
    "capital": ("ABCDEFGHIJKLMNOPQRSTUVWXYZÆŒØÐÞŁ", {}),
    "smallcap": ("abcdefghijklmnopqrstuvwxyzæœøðþł", {"smcp": True}),
    "lining": ("0123456789", LINING),
    "oldstyle": ("0123456789", OLDSTYLE),
    "tabular": ("0123456789", {"lnum": True, "tnum": True}),
    "superior": ("0123456789", {"sups": True}),
    "greek": ("αβγδεζηθικλμνξοπρσςτυφχψω", {}),
    "Greek": ("ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", {}),
    "cyrillic": ("абвгдежзийклмнопрстуфхцчшщъыьэюяђєѕіјљњћџґ", {}),
    "Cyrillic": ("АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЂЄЅІЈЉЊЋЏҐ", {}),
    "phonetic": ("ɐɑɒɓɔɕɖɗəɘɚɛɜɞɟɠɡɢɣɤɥɦɧɨɪɫɬɭɮɯɰɱɲɳɴɵɶɸɹɺɻɽɾʀʁʂʃʄʈʉʊʋʌʍʎʏʐʑʒʔʕʘʙʛʜʝʟʡʢβθχ", {}),
    "modifier": ("ʰʱʲʷˠˤⁿˡʼː", {}),
    "stop": (".,:;!?…", {}),
    "opener": ("([{“‘„«‹¿¡", {}),
    "closer": (")]}”’»›", {}),
    "dash": ("-–—", {}),
    "slash": ("/|\\", {}),
    "sign": ("&*%§†@#°", {}),
    "money": ("$€£", {}),
    "maths": ("+−=×<>", {}),
}
TEXT = ("lower", "capital", "smallcap", "lining", "oldstyle", "greek", "Greek", "cyrillic", "Cyrillic")
BESIDE = (
    [(k, k) for k in (*TEXT, "tabular", "superior")]
    + [("capital", "lower"), ("capital", "smallcap"), ("Greek", "greek"), ("Cyrillic", "cyrillic")]
    + [(k, s) for k in TEXT for s in ("stop", "closer", "dash", "slash")]
    + [(s, k) for k in TEXT for s in ("opener", "dash", "slash")]
    + [("lower", "phonetic"), ("phonetic", "lower"), ("phonetic", "phonetic"), ("lower", "modifier"),
       ("modifier", "lower"), ("phonetic", "modifier"), ("modifier", "phonetic"), ("phonetic", "stop"),
       ("phonetic", "closer"), ("opener", "phonetic"), ("phonetic", "slash"), ("slash", "phonetic")]
    + [("lower", "superior"), ("lower", "sign"), ("sign", "lower"), ("capital", "sign"), ("sign", "capital"),
       ("money", "lining"), ("lining", "money"), ("money", "oldstyle"), ("oldstyle", "money"),
       ("lining", "sign"), ("oldstyle", "sign"), ("lining", "maths"), ("maths", "lining"),
       ("capital", "lining"), ("lining", "capital"), ("lower", "oldstyle"), ("oldstyle", "lower"),
       ("stop", "closer"), ("closer", "stop"), ("opener", "opener"), ("closer", "closer"), ("stop", "stop")]
)


class Built(K.Built):
    """with the components of a glyph scaled once (TransformPen passes a
    component on, and its glyph is scaled again when it is drawn)"""

    class _Glyph(K.Built._Glyph):
        def draw(self, pen):
            rec = DecomposingRecordingPen(self._g.glyphSet)
            self._g.draw(rec)
            rec.replay(TransformPen(pen, (self._s, 0, 0, self._s, 0, 0)))


class Font:
    def __init__(self, path):
        self.b = b = Built(str(path))
        self.name, self.xh = b.name.rsplit("-", 1)[0], b.info.xHeight
        self.slope = math.tan(math.radians(-b.tt["post"].italicAngle))
        self.cap = K.YS[np.isfinite(b.prof[b.cmap[ord("H")]][0])].max()
        self.glyphs, self.extremes = {}, {}
        self.rhythm = 1.0

    def glyph(self, ch, features):
        """The glyph a kind's features give ch; None where they give nothing."""
        key = ch, tuple(features)
        if key not in self.glyphs:
            got = self.shape(ch, features)[0][0] if ord(ch) in self.b.cmap else None
            if got and any(f in features for f in ("smcp", "sups")) and got == self.b.cmap[ord(ch)]:
                got = None
            if got and "onum" in features and ch in "3" and got == self.shape(ch, LINING)[0][0]:
                got = None
            self.glyphs[key] = got
        return self.glyphs[key]

    def shape(self, text, *features):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        ranges = {"kern": True, **OFF}
        for i, fs in enumerate(features):
            for f, v in fs.items():
                ranges.setdefault(f, []).append((i, i + 1, v))
        hb.shape(self.b.hb, buf, ranges)
        return [(self.b._order[g.codepoint], p.x_advance * self.b.scale, p.x_offset * self.b.scale)
                for g, p in zip(buf.glyph_infos, buf.glyph_positions)]

    def ends(self, name):
        """the ink's extremes, upright"""
        if name not in self.extremes:
            left, right = self.b.prof[name][:2]
            lean = self.slope * K.YS
            self.extremes[name] = float(np.nanmin(np.where(np.isfinite(left), left - lean, np.nan))), \
                float(np.nanmax(np.where(np.isfinite(right), right - lean, np.nan)))
        return self.extremes[name]

    def white(self, a, fa, b, fb):
        """(white in per cent of the x-height, whether by rows)"""
        if not self.glyph(a, fa) or not self.glyph(b, fb):
            return None
        shaped = self.shape(a + b, fa, fb)
        if len(shaped) != 2:
            return None
        (ga, adv, _), (gb, _, off) = shaped
        gap = adv + off + self.b.prof[gb][0] - self.b.prof[ga][1]
        rows = gap[np.isfinite(gap)]
        if len(rows) >= MIN_ROWS:
            return 100 * float(np.minimum(rows, rows.min() + 0.2 * self.cap).mean()) / self.xh, True
        return 100 * (adv + off + self.ends(gb)[0] - self.ends(ga)[1]) / self.xh, False


def measure(font):
    out = {}
    for ka, kb in BESIDE:
        (ca, fa), (cb, fb) = KINDS[ka], KINDS[kb]
        for a in ca:
            for b in cb:
                w = font.white(a, fa, b, fb)
                if w:
                    out[ka, kb, a, b] = w
    font.rhythm = statistics.median(v for (ka, kb, *_), (v, _) in out.items() if ka == kb == "lower")
    return out


def outside(mine, theirs):
    """How far mine lies outside theirs: 0 inside"""
    lo, hi = min(theirs), max(theirs)
    return mine - lo if mine < lo else mine - hi if mine > hi else 0.0


def verdict(mine, my_rhythm, theirs, rhythms):
    """The smaller of the two measures' distances, in per cent of the x-height, where both agree; else 0"""
    d = outside(mine, theirs)
    s = outside(mine / my_rhythm, [t / r for t, r in zip(theirs, rhythms)]) * my_rhythm
    return 0.0 if d * s <= 0 else min(d, s, key=abs)


def audit(style, path):
    me = Font(path)
    mine = measure(me)
    refs = [Font(p) for n in REFS for e in ("ttf", "otf") if (p := ROOT / f"build/refs/{n}-{style}.{e}").exists()]
    data = [(r, measure(r)) for r in refs]
    res = {"kinds": [], "sides": [], "pairs": []}

    def judge(keys):
        """(verdict, my median, the references' medians) over the pairs in keys that MIN_REFS have"""
        cols = []
        for r, d in data:
            have = [k for k in keys if k in d and d[k][1] == mine[k][1]]
            if len(have) >= max(1, 0.8 * len(keys)):
                cols.append((r, statistics.median(d[k][0] for k in have)))
        m = statistics.median(mine[k][0] for k in keys)
        if len(cols) < MIN_REFS:
            return None
        return verdict(m, me.rhythm, [c for _, c in cols], [r.rhythm for r, _ in cols]), m, [c for _, c in cols]

    for ka, kb in BESIDE:
        keys = [k for k in mine if k[:2] == (ka, kb)]
        if not keys:
            continue
        j = judge(keys)
        res["kinds"].append((ka, kb, *(j or (None, statistics.median(mine[k][0] for k in keys), []))))
        for at, side in ((2, "right"), (3, "left")):
            for ch in dict.fromkeys(k[at] for k in keys):
                sub = [k for k in keys if k[at] == ch]
                j = judge(sub)
                if j and abs(j[0]) > TOLERANCE:
                    res["sides"].append((ka, kb, ch, side, *j))
        for k in keys:
            j = judge([k])
            if j and abs(j[0]) > TOLERANCE:
                res["pairs"].append((*k, *j))
    counts = {}
    for k in mine:
        counts[k[:2]] = counts.get(k[:2], 0) + 1
    # the blank glyphs and the tabular figure, over the x-height
    widths = []
    for ch, what in ((" ", "word space"), ("\u2009", "thin space"), ("\u200a", "hair space"), ("0", "tabular figure")):
        f = KINDS["tabular"][1] if ch == "0" else {}
        w = [100 * r.shape(ch, f)[0][1] / r.xh for r in refs if ord(ch) in r.b.cmap]
        m = 100 * me.shape(ch, f)[0][1] / me.xh
        widths.append((what, m, w, outside(m, w) if len(w) >= MIN_REFS else None))
    return me, res, counts, widths, [r.name for r in refs]


def kinds_outside(style, path):
    """{"kind kind": units off} of the kinds whose median lies outside the
    references' by more than TOLERANCE, and the word space; {} without them."""
    me, res, _, widths, names = audit(style, path)
    if not names:
        raise FileNotFoundError("build/refs")
    off = [(f"{a} {b}", d) for a, b, d, *_ in res["kinds"]] + [(w, d) for w, _, _, d in widths if w == "word space"]
    return {k: round(d * me.xh / 100) for k, d in off if d and abs(d) > TOLERANCE}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("style")
    ap.add_argument("font")
    ap.add_argument("--out")
    ap.add_argument("--json")
    a = ap.parse_args()
    me, res, counts, widths, names = audit(a.style, a.font)
    u = me.xh / 100
    lines = [f"{a.style}: spacing against {', '.join(names)}", "white in per cent of the x-height; off: units outside the range", ""]
    lines.append("widths")
    lines += [f"  {w:16} {m:6.1f}  refs {min(r):.1f}-{max(r):.1f}  off {(d or 0) * u:+.0f}" for w, m, r, d in widths if r]
    lines.append("kinds (median pair; pairs outside: tight/loose of all)")
    for ka, kb, d, m, r in res["kinds"]:
        t = sum(p[4] < 0 for p in res["pairs"] if p[:2] == (ka, kb))
        o = sum(p[4] > 0 for p in res["pairs"] if p[:2] == (ka, kb))
        rng = f"{min(r):5.1f}-{max(r):5.1f} ({len(r)})" if r else "no reference   "
        lines.append(f"  {ka + ' ' + kb:22} {m:6.1f}  {rng}  {'' if not d else f'OFF {d * u:+.0f}':9} {t:4}/{o:<4} of {counts[ka, kb]}")
    lines.append("sides (median over the kind's characters)")
    for ka, kb, ch, side, d, m, r in sorted(res["sides"], key=lambda s: -abs(s[4])):
        lines.append(f"  {ka + ' ' + kb:22} {ch} {side:5} {d * u:+5.0f}   {m:.1f} against {min(r):.1f}-{max(r):.1f}")
    lines.append("pairs")
    for ka, kb, x, y, d, m, r in sorted(res["pairs"], key=lambda s: -abs(s[4])):
        lines.append(f"  {ka + ' ' + kb:22} {x}{y} {d * u:+5.0f}   {m:.1f} against {min(r):.1f}-{max(r):.1f}")
    if a.out:
        Path(a.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    print("\n".join(lines[:lines.index("sides (median over the kind's characters)")]))
    print(f"{len(res['sides'])} sides, {len(res['pairs'])} pairs outside")


if __name__ == "__main__":
    main()
