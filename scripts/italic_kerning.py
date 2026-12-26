"""An italic's Latin kerning computed from the white its own shapes leave.

    python scripts/italic_kerning.py UPRIGHT.ufo ITALIC.ufo [--out FILE] [--pairs "To Av ..."]

A prototype (TODO.md F2, phase 3): it reads both UFOs and writes a table,
nothing in sources/. The rule it tries, in docs/claude/spacing.md:

    an upright pair's kerning says how much white the pair is to have
    against the style's plain rhythm (n n, H H); the italic of the same
    weight gets the kerning that gives its own shapes that share of its
    own rhythm.

    white(a b)  the mean white between a's right and b's left edge over the
                rows where the two face each other (both have ink between
                their lowest and highest point), each row counted no
                further than DEPTH x-heights past the pair's near white;
                the near white is the row at QUANTILE, not the nearest: an
                entry or exit hairline counts by the rows it fills
    share       (white(a b) + kerning) / white of the pair's plain rhythm:
                n n, H H, H n or n H by the two letters' case
    italic's    share * the italic's rhythm - the italic's white(a b)

with three limits:
- no tighter than the upright's own value (TIGHTEN, below);
- the inks come no nearer than the upright's pair has them (its nearest
  white, by the same scale: j's dot under T's bar is in too few rows to
  count in the mean) or, where that is less, than the italic's own n n
  or H H has them;
- a kerning keeps its sign or goes (the upright's k v stays open after
  its kerning because k is; the italic k is not, and is not opened to
  match).
Values under DROP are no pair.

Not computed, the upright's value kept (the table says which):
- pairs whose letters do not face each other (’ before s: no row in
  common), "no rows";
- Greek and Cyrillic (measured against their references per style,
  greek_pairs.py) and small caps (smallcaps.py makes theirs).
"""

import argparse
import copy
import math
import sys
import unicodedata
from pathlib import Path

import numpy as np
import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "quality"))
sys.path.insert(0, str(ROOT / "scripts"))
from kern_coverage import YS, Profiles  # noqa: E402

DEPTH = 0.2  # of the x-height: how far past the near white a row counts
QUANTILE = 0.2  # the near white: this share of the facing rows are nearer
MIN_ROWS = 8  # facing rows (of 10 units) under which a pair is not measured
DROP = 8  # a computed value under this is no pair
# how much of a tightening past the upright's value is taken (1: all).
# The italic leans away from what follows it at the baseline (V Y P F T
# before comma, J, a), and the rule would close that fully (V, -320 to
# -467); the reference italics leave such pairs looser than their romans.
# Measured 2026-11-11 against five reference italics, pairs outside their
# range, Italic / Bold Italic: today 81 / 59; at 1.0 60 / 41; at 0.5
# 45 / 33; at 0: 40 / 29. So none is taken, unless the review says otherwise.
TIGHTEN = 0.0


def representative(font, key):
    """The glyph that stands for a kerning key: itself, or its group's
    name-giver (public.kern1.A: A), or the group's first glyph."""
    if not key.startswith("public.kern"):
        return key if key in font else None
    members = [m for m in font.groups.get(key, []) if m in font]
    name = key.split(".", 2)[2]
    return name if name in members else (members[0] if members else None)


def kind(font, name):
    """"lower", "upper" (capitals, figures, punctuation: what stands with
    capitals), or None for what is not computed."""
    if ".sc" in name:
        return None
    g = font[name]
    if not g.unicodes:
        return "upper"
    ch = chr(g.unicodes[0])
    script = unicodedata.name(ch, "?").split()[0]
    if script in ("GREEK", "CYRILLIC", "COPTIC"):
        return None
    return "lower" if unicodedata.category(ch) == "Ll" else "upper"


def white(font, prof, a, b):
    """The unkerned white of a b (see the module's text), or None where
    the two do not face each other."""
    _, ra, _, _ = prof[a]
    lb, _, _, _ = prof[b]
    ina, inb = np.isfinite(ra), np.isfinite(lb)
    if not ina.any() or not inb.any():
        return None
    lo = max(YS[ina].min(), YS[inb].min())
    hi = min(YS[ina].max(), YS[inb].max())
    band = (YS >= lo) & (YS <= hi)
    facing = band & ina & inb
    if facing.sum() < MIN_ROWS:
        return None
    d = (lb + font[a].width - ra)[facing]
    limit = float(np.quantile(d, QUANTILE)) + DEPTH * font.info.xHeight
    # rows of the band where one letter has no ink (between i and its dot) are open
    return float((np.minimum(d, limit).sum() + limit * (band.sum() - facing.sum())) / band.sum())


RHYTHM = {("lower", "lower"): ("n", "n"), ("upper", "upper"): ("H", "H"),
          ("upper", "lower"): ("H", "n"), ("lower", "upper"): ("n", "H")}


def rhythm(font, prof):
    return {k: white(font, prof, *pair) for k, pair in RHYTHM.items()}


def upright_kerning(font):
    """The upright's kerning before kern_clear loosened it for its own
    outlines (as the generators start from it)."""
    import common_kerning
    import kern_clear

    f = copy.copy(font)
    f.kerning = dict(font.kerning)
    f.lib = copy.deepcopy(dict(font.lib))
    kern_clear.undo(f)
    common_kerning.off(f)  # (each style has its own)
    return f.kerning


def compute(upright, italic, only=None):
    """{(left, right): row} for the upright's Latin pairs; row: a, b (the
    glyphs measured), upright (its kerning), value (the italic's, None
    where not computed), note."""
    pu, pi = Profiles(upright), Profiles(italic)
    ru, ri = rhythm(upright, pu), rhythm(italic, pi)
    out = {}
    for (left, right), k in sorted(upright_kerning(upright).items()):
        a, b = representative(upright, left), representative(upright, right)
        if a is None or b is None or a not in italic or b not in italic:
            continue
        if only is not None and (a, b) not in only:
            continue
        ka, kb = kind(upright, a), kind(upright, b)
        if ka is None or kb is None:
            continue
        row = {"a": a, "b": b, "upright": k, "value": None, "note": ""}
        out[(left, right)] = row
        wu, wi = white(upright, pu, a, b), white(italic, pi, a, b)
        if wu is None or wi is None:
            row["note"] = "no rows"
            continue
        scale = ri[(ka, kb)] / ru[(ka, kb)]
        v = round(scale * (wu + k) - wi)
        # the inks no nearer than the upright's pair has them, or than
        # the italic's own rhythm has them anyway (its exits and entries)
        short = min(scale * pu.gap(a, b, k), pi.gap(*RHYTHM[(ka, kb)], 0)) - pi.gap(a, b, v)
        if short > 0:
            v += math.ceil(short)
            row["note"] = "nearest"
        # a kerning keeps its sign or goes: the italic is not opened
        # where the upright closed, nor closed where it opened
        if v * k < 0:
            v, row["note"] = 0, "sign"
        if v < k < 0:
            v = round(k + TIGHTEN * (v - k))
        row["value"] = 0 if abs(v) < DROP else v
        row["share"] = round((wu + k) / ru[(ka, kb)], 3)
        row["white"], row["rhythm"] = wi, ri[(ka, kb)]
    # spacing.md point 5: accented right-side groups are never tighter than
    # their base group; a mark draws no letter nearer.
    if only is None:
        for base_g, acc_g in (("public.kern2.a", "public.kern2.agrave"),
                              ("public.kern2.c", "public.kern2.egrave")):
            for (left, right), row in out.items():
                if right != acc_g or row["value"] is None:
                    continue
                base = out.get((left, base_g))
                if base is None:
                    vb = 0
                elif base["value"] is not None:
                    vb = base["value"]
                else:
                    vb = italic.kerning.get((left, base_g), 0)
                if row["value"] < vb:
                    row["value"] = vb
                    row["note"] = "accent-floor"
    return out


def apply(upright, italic, skip=()):
    """The computed values into italic.kerning (the generators' step, on
    the finished outlines, before their hand exceptions and kern_clear):
    a computed pair is set, and one that comes to 0 is kept at 0: the
    italic sets plain what the upright kerns, and kern_clear's guard still
    holds the accented members of its groups clear (ᵬ's tilde ran into v
    when b v was dropped, 2026-11-12). Pairs not computed (no rows, Greek,
    Cyrillic, small caps) keep what the italic has. skip: the upright's
    pairs not to carry (the Bold's own exceptions). Returns (set, unkerned)."""
    rows = compute(upright, italic)
    done = plain = 0
    for pair, row in rows.items():
        if pair in skip or row["value"] is None:
            continue
        italic.kerning[pair] = row["value"]
        if row["value"]:
            done += 1
        else:
            plain += 1
    return done, plain


class Built:
    """A built font (Myia's or a reference) as Profiles and white() read a
    UFO: glyphs by name, drawn at 2048 units to the em."""

    class _Glyph:
        def __init__(self, glyph, scale):
            self._g, self._s = glyph, scale
            self.width = glyph.width * scale

        def draw(self, pen):
            # decomposed first: TransformPen passes a component on, and its
            # glyph would be scaled again when it is drawn
            from fontTools.pens.recordingPen import DecomposingRecordingPen
            from fontTools.pens.transformPen import TransformPen

            rec = DecomposingRecordingPen(self._g.glyphSet)
            self._g.draw(rec)
            rec.replay(TransformPen(pen, (self._s, 0, 0, self._s, 0, 0)))

    class _Info:
        pass

    def __init__(self, path):
        import uharfbuzz as hb
        from fontTools.ttLib import TTFont

        self.path = Path(path)
        self.name = self.path.stem
        self.tt = TTFont(path)
        self.scale = 2048 / self.tt["head"].unitsPerEm
        self._gs = self.tt.getGlyphSet()
        self._order = self.tt.getGlyphOrder()
        self.cmap = self.tt.getBestCmap()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(path)))
        self.info = self._Info()
        prof = Profiles(self)
        top = prof[self.cmap[ord("x")]][1]
        self.info.xHeight = float(YS[np.isfinite(top)].max())
        self.prof = prof
        self._rhythm_white = {}
        self._rhythm_ink = {}
        self._ink_cache = {}

    def __getitem__(self, name):
        return self._Glyph(self._gs[name], self.scale)

    def __contains__(self, name):
        return name in self._gs

    def keys(self):  # a glyph set, for DecomposingRecordingPen
        return self._gs.keys()

    def _shape_pair(self, text, kern=True):
        """(glyph_a, glyph_b, dx_2048) for a 2-char pair with liga off, or None."""
        import uharfbuzz as hb

        if len(text) != 2 or any(ord(c) not in self.cmap for c in text):
            return None
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": kern, "liga": False})
        if len(buf.glyph_infos) != 2:
            return None
        a, b = (self._order[i.codepoint] for i in buf.glyph_infos)
        pos = buf.glyph_positions
        dx = (pos[0].x_advance + pos[1].x_offset) * self.scale
        return a, b, dx

    def pair_white(self, text, kern=True):
        """White of a 2-char pair (kerned or unkerned), or None if no facing rows."""
        shaped = self._shape_pair(text, kern=kern)
        if shaped is None:
            return None
        a, b, dx = shaped
        w = white(self, self.prof, a, b)
        if w is None:
            return None
        return w + dx - self[a].width

    def rhythm_white(self, cases):
        """Plain rhythm white (n n, H H, H n, n H) for a (case_a, case_b) pair."""
        if cases not in self._rhythm_white:
            self._rhythm_white[cases] = self.pair_white("".join(RHYTHM[cases]), kern=True)
        return self._rhythm_white[cases]

    @staticmethod
    def pair_cases(text):
        return tuple("lower" if unicodedata.category(c) == "Ll" else "upper" for c in text)

    def share(self, text):
        """The pair's white as set (kerning on), over its plain rhythm;
        None where the font lacks a letter or the two do not face."""
        w = self.pair_white(text, kern=True)
        r = self.rhythm_white(self.pair_cases(text))
        return None if w is None or not r else w / r

    def _ink(self, name):
        """(pathops.Path, sampled_points) for a glyph at 2048 UPM."""
        if name not in self._ink_cache:
            import pathops
            from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
            from kern_clear import points

            rec = DecomposingRecordingPen(self)
            self[name].draw(rec)
            p = pathops.Path()
            rec.replay(p.getPen())
            out = RecordingPen()
            p.draw(out)
            self._ink_cache[name] = (p, points(out.value))
        return self._ink_cache[name]

    def ink_distance(self, text, kern=True):
        """Nearest ink-to-ink distance every way (0 where overlapping, None if missing)."""
        import pathops
        from kern_clear import SAMPLE

        shaped = self._shape_pair(text, kern=kern)
        if shaped is None:
            return None
        a, b, dx = shaped
        (pa, qa), (pb, qb) = self._ink(a), self._ink(b)
        if not len(qa) or not len(qb):
            return None
        qb_s = qb + (dx, 0.0)
        d = qa[:, None, :] - qb_s[None, :, :]
        w = float(np.sqrt((d * d).sum(-1)).min())
        if w < 2 * SAMPLE and abs(pathops.op(pa, pb.transform(1, 0, 0, 1, dx, 0),
                                             pathops.PathOp.INTERSECTION).area) > 1:
            return 0.0
        return w

    def clearance(self, text):
        """Nearest ink-to-ink distance over the same of the cases' plain rhythm
        (spacing.md: fallback ONLY where share() is None, < MIN_ROWS facing rows)."""
        cases = self.pair_cases(text)
        if cases not in self._rhythm_ink:
            self._rhythm_ink[cases] = self.ink_distance("".join(RHYTHM[cases]), kern=True)
        r = self._rhythm_ink[cases]
        d = self.ink_distance(text, kern=True)
        return None if d is None or not r else d / r


UPRIGHT = {"Italic": "Regular", "BoldItalic": "Bold"}
ALL_STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
REFERENCES = ("BodoniModa-11-{}.ttf", "LibreBodoni-{}.ttf", "EBGaramond-{}.ttf",
              "LibertinusSerif-{}.otf", "CharisSIL-{}.ttf")
CL_PREFIXES = ("LibertinusSerif-", "CharisSIL-")
ALIKE_TOL = 0.05  # spacing.md point 4: side distance from group model over rhythm


def references(style):
    """The five reference fonts for STYLE (spacing.md)."""
    paths = [ROOT / "build" / "refs" / n.format(style) for n in REFERENCES]
    if missing := [p.name for p in paths if not p.exists()]:
        raise FileNotFoundError("references missing (scripts/quality/fetch_refs.py): " + ", ".join(missing))
    return paths


def alike_outliers(font, tol=ALIKE_TOL):
    """[(group, member, side, model, dist)] for Latin kerning-group members
    whose unkerned white beside n (lower) or H (upper) differs from their
    group model's by more than tol of that rhythm (spacing.md point 4).
    Pure single-base accented composites whose non-model base is in the same
    group with the same side distance (within tol) are represented by that base."""
    prof = Profiles(font)
    r_nn = white(font, prof, "n", "n")
    r_HH = white(font, prof, "H", "H")
    out = []
    for gname, members in sorted(font.groups.items()):
        if not gname.startswith(("public.kern1.", "public.kern2.")):
            continue
        side = 1 if gname.startswith("public.kern1.") else 2
        model = representative(font, gname)
        if model is None or kind(font, model) is None:
            continue
        partner = "n" if kind(font, model) == "lower" else "H"
        rhy = r_nn if partner == "n" else r_HH
        wm = white(font, prof, model, partner) if side == 1 else white(font, prof, partner, model)
        if wm is None or not rhy:
            continue
        mset = set(members)
        whites = {}
        for m in members:
            if m in font and kind(font, m) is not None:
                whites[m] = white(font, prof, m, partner) if side == 1 else white(font, prof, partner, m)
        for m in members:
            if m == model or whites.get(m) is None:
                continue
            d = (whites[m] - wm) / rhy
            if abs(d) <= tol:
                continue
            g = font[m]
            if not g.contours and g.components:
                bases = [c.baseGlyph for c in g.components if c.baseGlyph in mset and c.baseGlyph != model]
                if len(bases) == 1 and whites.get(bases[0]) is not None:
                    if abs(whites[m] - whites[bases[0]]) / rhy <= tol:
                        continue
            out.append((gname, m, side, model, round(d, 3)))
    return out


def latin_pairs(upright, include_alike=False, alike_font=None):
    """The upright's kerned Latin pairs as text (each key's name-giving
    glyphs), the set the rule is applied to. When include_alike is True
    (spacing.md point 4), also include group pairs with any member > 0.05
    off its model in alike_font (defaults to upright) substituted in."""
    out = set()
    by_group = {}
    if include_alike:
        af = alike_font or upright
        for gname, m, side, _, _ in alike_outliers(af):
            by_group.setdefault((side, gname), []).append(m)
    for left, right in upright_kerning(upright):
        a, b = representative(upright, left), representative(upright, right)
        if a is None or b is None or None in (kind(upright, a), kind(upright, b)):
            continue
        la = [a] + by_group.get((1, left), [])
        rb = [b] + by_group.get((2, right), [])
        for ga in la:
            if ga not in upright or not upright[ga].unicodes:
                continue
            for gb in rb:
                if gb not in upright or not upright[gb].unicodes:
                    continue
                if ga != a and gb != b:
                    continue  # substitute one side at a time against the partner's model
                out.add(chr(upright[ga].unicodes[0]) + chr(upright[gb].unicodes[0]))
    return sorted(out)


def cl_agrees(myia_val, ref_map, off):
    """True when both Libertinus and Charis set the pair and lie on the
    references' side of Myia (spacing.md step 4: reference-font rule)."""
    cl = [v for name, v in ref_map.items() if name.startswith(CL_PREFIXES)]
    if len(cl) < 2:
        return False
    return all(v > myia_val for v in cl) if off < 0 else all(v < myia_val for v in cl)


def outside(style, otf, upright=None, pairs=None, include_alike=False, cl_agree=False):
    """{pair: off} for Latin pairs whose share (white as set over the
    rhythm, kerning on) in the built font lies outside the references'
    range: off the distance past it, + too loose, - too tight. Pairs that
    fewer than three references set are not judged."""
    base_style = UPRIGHT.get(style, style)
    upright = upright or ufoLib2.Font.open(ROOT / "sources" / f"MyiaDidot-{base_style}.ufo")
    alike_font = None
    if include_alike:
        alike_font = ufoLib2.Font.open(ROOT / "sources" / f"MyiaDidot-{style}.ufo") if style in UPRIGHT else upright
    pair_list = pairs if pairs is not None else latin_pairs(upright, include_alike=include_alike,
                                                            alike_font=alike_font)
    refs = [Built(str(p)) for p in references(style)]
    myia = Built(str(otf))
    found = {}
    for text in pair_list:
        s = myia.share(text)
        got = {f.name: x for f in refs if (x := f.share(text)) is not None}
        if s is None or len(got) < 3:
            continue
        vals = list(got.values())
        off = s - max(vals) if s > max(vals) else s - min(vals) if s < min(vals) else 0
        if off and (not cl_agree or cl_agrees(s, got, off)):
            found[text] = round(off, 3)
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("upright")
    ap.add_argument("italic")
    ap.add_argument("--out")
    ap.add_argument("--pairs", help="only these glyph-name pairs, 'T:o A:v'")
    ap.add_argument("--refs", nargs="*", default=[],
                    help="reference italics (built fonts): their shares' range in the table")
    a = ap.parse_args()
    upright, italic = ufoLib2.Font.open(a.upright), ufoLib2.Font.open(a.italic)
    only = {tuple(p.split(":")) for p in a.pairs.split()} if a.pairs else None
    rows = compute(upright, italic, only)
    style = Path(a.italic).stem.split("-")[-1]
    out = Path(a.out) if a.out else ROOT / "build" / "quality" / f"italic-kerning-{style}.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    refs = [Built(p) for p in a.refs]
    lines = [("left\tright\ta\tb\tupright\ttoday\tcomputed\tchange\tshare\tshare today\tshare computed"
              "\trefs low\trefs high\tnote")]
    changes = []
    for (left, right), r in rows.items():
        today = italic.kerning.get((left, right), 0)
        v = r["value"]
        change = "" if v is None else v - today
        if v is not None:
            changes.append(abs(change))
        shares = ["", "", "", ""]
        if v is not None:
            shares[:2] = [f"{(r['white'] + x) / r['rhythm']:.3f}" for x in (today, v)]
            ua, ub = upright[r["a"]].unicodes, upright[r["b"]].unicodes
            if refs and ua and ub:
                got = [x for x in (f.share(chr(ua[0]) + chr(ub[0])) for f in refs) if x is not None]
                if len(got) >= 2:
                    shares[2:] = [f"{min(got):.3f}", f"{max(got):.3f}"]
        lines.append(f"{left}\t{right}\t{r['a']}\t{r['b']}\t{r['upright']}\t{today}\t"
                     f"{'' if v is None else v}\t{change}\t{r.get('share', '')}\t"
                     + "\t".join(shares) + f"\t{r['note']}")
    out.write_text("\n".join(lines) + "\n")
    c = np.array(changes or [0])
    print(f"{style}: {len(rows)} Latin pairs, {len(changes)} computed, "
          f"{sum(1 for r in rows.values() if r['note'] == 'no rows')} with no facing rows, "
          f"{sum(1 for r in rows.values() if r['note'] == 'nearest')} held by the nearest white, "
          f"{sum(1 for r in rows.values() if r['note'] == 'sign')} gone with their sign; "
          f"against today's: median {np.median(c):.0f}, over 30 units {int((c > 30).sum())}, "
          f"over 60 {int((c > 60).sum())}: {out}")


if __name__ == "__main__":
    sys.exit(main())
