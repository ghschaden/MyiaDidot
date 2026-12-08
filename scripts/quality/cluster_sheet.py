"""Sheets for the design clusters: one page per cluster, for the designer's verdict.

    python scripts/quality/cluster_sheet.py --style Regular [--min 3] OUT.pdf

A cluster (families.clusters, docs/claude/longtail.md family 5) is the
lines of one style's quality list that say the same thing of different
glyphs: "stroke Greek lc lighter", "zone top +3 from 1040", "slant past
the angle". Each page shows the cluster's glyphs in Myia Didot (black,
labelled with the list's own measure) and the same characters in the
reference fonts (Old Standard, Bodoni Moda, Libre Bodoni, GFS Didot,
Charis, Libertinus; a small cap shaped with smcp, an old-style figure with
onum), each row led by that font's own reference letters in grey (the
stroke check's stem and round, the zone's flat letter with its top and
bottom drawn across the row, the slant's angle through every glyph). The
reference fonts are scaled to Myia's x-height. A glyph a reference lacks
is left as a gap.

Marks after a name: ^ the parent style lists it too (decided there),
* a glyph it is built from lists it (follows its base).

Reads the UFOs, the lists and build/refs (scripts/quality/fetch_refs.py);
writes OUT.pdf only.
"""

import argparse
import collections
import html
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import ufoLib2
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from families import DESIGN, clusters, sort  # noqa: E402

REFS = {
    "Regular": ["OldStandard-Regular", "BodoniModa-11-Regular", "LibreBodoni-Regular", "GFSDidot-Regular",
                "CharisSIL-Regular", "LibertinusSerif-Regular"],
    "Italic": ["OldStandard-Italic", "BodoniModa-11-Italic", "LibreBodoni-Italic",
               "CharisSIL-Italic", "LibertinusSerif-Italic"],
    "Bold": ["OldStandard-Bold", "BodoniModa-11-Bold", "LibreBodoni-Bold", "CharisSIL-Bold", "LibertinusSerif-Bold"],
    "BoldItalic": ["BodoniModa-11-BoldItalic", "LibreBodoni-BoldItalic", "CharisSIL-BoldItalic",
                   "LibertinusSerif-BoldItalic"],
}
STROKE_LEAD = {"lc": ["n", "o"], "uc": ["H", "O"], "sc": ["h.sc", "o.sc"]}
ZONE_LEAD = {884: "x", 0: "x", 1040: "x.sc", 1434: "H", 1496: "l", -468: "p", -461: "p", -23: "x"}

QUESTIONS = {
    "stroke": "The main stroke against the style's references (grey: stem, round). "
              "Drawn so (designed / accepted), or to be brought to the references (candidate)?",
    "zone": "The glyph ends off its alignment zone (grey letter: the zone, its top and bottom drawn across). "
            "An overshoot or depth of the design (designed / accepted), or to be put on the zone (candidate)?",
    "slant": "The stems' slant measured against the style's angle (blue line through each glyph). "
             "The measure reading entry strokes or rounds (accepted), or a slant to mend (candidate)?",
    "weight": "Weight against n (grey). Drawn so, or a candidate?",
}
UNIT_W = 15000      # a row's width, font units
LINE_H = 2500       # a glyph line: ascender to descender, with room
LABEL_H = 260
CELL_MIN = 1550    # a labelled column's least width


def short(name, n=15):
    return name if len(name) <= n else name[: n - 1] + "…"


def wrap(text, n):
    out, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > n:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    return out + [line] if line else out


def cmap_names(font):
    return {g.unicode: g.name for g in font if g.unicode}


def char_of(font, name):
    """the character and the features that give the glyph in another font"""
    base, _, suffix = name.partition(".")
    if name.endswith("oldstyle"):
        word = name[: -len("oldstyle")]
        digits = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
        return (str(digits.index(word)), {"onum": True}) if word in digits else (None, {})
    glyph = font.get(name)
    if glyph is not None and glyph.unicode:
        return chr(glyph.unicode), {}
    if suffix == "sc" and font.get(base) is not None and font[base].unicode:
        return chr(font[base].unicode), {"smcp": True}
    return None, {}


class Ref:
    """a reference font: shaped by HarfBuzz, drawn by fontTools, scaled to
    Myia's x-height"""

    def __init__(self, path, xheight):
        self.name = path.stem
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.order = self.tt.getGlyphOrder()
        self.scale = 1.0
        x = self.shape("x", {})
        if x:
            bp = BoundsPen(self.glyphs)
            self.glyphs[x[0]].draw(bp)
            self.scale = xheight / bp.bounds[3]
        post = self.tt["post"]
        self.angle = post.italicAngle

    def shape(self, text, features):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, features)
        out = [(self.order[i.codepoint], p.x_advance) for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
        if not out or any(n == ".notdef" for n, _ in out) or len(out) != 1:
            return None
        if features:  # the feature must have changed the glyph
            plain = hb.Buffer()
            plain.add_str(text)
            plain.guess_segment_properties()
            hb.shape(self.hb, plain, {})
            if self.order[plain.glyph_infos[0].codepoint] == out[0][0]:
                return None
        return out[0]

    def get(self, myia, name):
        text, features = char_of(myia, name)
        if text is None:
            return None
        found = self.shape(text, features)
        if found is None:
            return None
        gname, adv = found
        return lambda pen: self.glyphs[gname].draw(pen), adv * self.scale, self.scale, self.glyphs


def myia_get(font, name):
    if name not in font:
        return None
    return lambda pen: font[name].draw(pen), font[name].width, 1.0, font


def bounds(draw, scale, glyphset):
    bp = BoundsPen(glyphset)
    draw(TransformPen(bp, (scale, 0, 0, scale, 0, 0)))
    return bp.bounds


def ref_getter(ref, font):
    return lambda n: ref.get(font, n)


def leads(key, rows):
    """the grey reference letters of a cluster, and what is drawn across"""
    kind = key.split()[0]
    if kind == "stroke":
        case = key.split()[2] if len(key.split()) > 2 else "lc"
        return STROKE_LEAD.get(case, ["n", "o"]), None
    if kind == "zone":
        try:
            zone = int(key.rsplit(" ", 1)[1])
        except ValueError:  # a line whose reason carries no measure: baseline and x-height
            zone = 0
        return [ZONE_LEAD.get(zone, "x")], "zone"
    if kind == "slant":
        return ["l", "H"], "slant"
    return ["n", "o"], None


MEASURE = re.compile(r"(?:[a-z]+ -?\d+ against \d+ \([^)]*\)|(?:top|bottom) [+-]?\d+ from -?\d+|"
                     r"-?[\d.]+ degrees(?:, not [\d.]+)?|\d+% of \w+ kept[^;:]*|\d+% exact[^;:]*)")


def measure(reason):
    """the number a line carries, wherever its reason puts it, and the rest as a short note"""
    m = MEASURE.search(reason)
    if m:
        return m.group(0), reason[:m.start()].rstrip(" :,;") or reason[m.end():].lstrip(" :,;")
    return "(no figure in the line)", reason


def page(style, key, rows, font, refs, angle):
    names = [r["glyph"] for r in rows]
    marks = {"parent": "^", "base": "*"}
    labels = {r["glyph"]: (short(r["glyph"]) + marks.get(r["family"], ""),) + measure(r["reason"]) for r in rows}
    lead, across = leads(key, rows)
    parts, y = [], 0
    kind = key.split()[0]
    head = f"{style}: {key} ({len(rows)} lines)"
    parts.append(f'<text x="0" y="{y + 330}" font-size="300" font-family="sans-serif" font-weight="bold">'
                 f'{html.escape(head)}</text>')
    for k, chunk in enumerate(wrap(QUESTIONS.get(kind, "Drawn so (designed / accepted), or a candidate?"), 120)):
        parts.append(f'<text x="0" y="{y + 650 + 230 * k}" font-size="190" font-family="sans-serif">'
                     f'{html.escape(chunk)}</text>')
    legend = ("^ the parent style lists it too (its verdict decides), * a base lists it (follows the base). "
              "Grey: the font's own reference letters. References scaled to Myia's x-height.")
    for k, chunk in enumerate(wrap(legend, 140)):
        parts.append(f'<text x="0" y="{y + 1150 + 190 * k}" font-size="160" font-family="sans-serif" '
                     f'fill="#555">{html.escape(chunk)}</text>')
    y += 1550
    sources = [("Myia Didot " + style, lambda n: myia_get(font, n), angle)]
    sources += [(ref.name, ref_getter(ref, font), ref.angle) for ref in refs]
    cells = [(n, True) for n in lead] + [(n, False) for n in names]
    got_all = {label: {n: get(n) for n, _ in cells} for label, get, _ in sources}
    # a reference with none of the cluster's glyphs is left out
    sources = [s for s in sources if s is sources[0] or any(got_all[s[0]][n] for n in names)]
    # one column per glyph, as wide as its widest font (and its label), so the rows line up
    width = {n: max([CELL_MIN if not is_lead else 0]
                    + [got_all[s[0]][n][1] for s in sources if got_all[s[0]][n]]) + 150
             for n, is_lead in cells}
    rows_of, line, x = [], [], 0
    for n, is_lead in cells:
        if x + width[n] > UNIT_W and line:
            rows_of.append(line)
            line, x = [], 0
        line.append((n, is_lead, x))
        x += width[n]
    rows_of.append(line)
    for label, _, ang in sources:
        mine = label.startswith("Myia")
        got_of = got_all[label]
        parts.append(f'<text x="0" y="{y + 220}" font-size="200" font-family="sans-serif" fill="#036">'
                     f'{html.escape(label)}</text>')
        y += 300
        zone_y = None
        if across == "zone" and got_of[lead[0]]:
            g = got_of[lead[0]]
            b = bounds(g[0], g[2], g[3])
            zone_y = (b[1], b[3]) if b else None
        for line in rows_of:
            base = y + 1750
            for n, is_lead, x in line:
                got = got_of[n]
                if got:
                    draw, _, scale, gset = got
                    pen = SVGPathPen(gset)
                    draw(TransformPen(pen, (scale, 0, 0, -scale, x, base)))
                    parts.append(f'<path d="{pen.getCommands()}" fill="{"#aaa" if is_lead else "black"}"/>')
                    if across == "slant" and not is_lead:
                        b = bounds(draw, scale, gset)
                        if b:
                            cx = (b[0] + b[2]) / 2 + x
                            t = math.tan(math.radians(-ang if ang else 15.2))
                            mid = (b[1] + b[3]) / 2
                            parts.append(f'<line x1="{cx + (b[1] - mid) * t:.0f}" y1="{base - b[1]:.0f}" '
                                         f'x2="{cx + (b[3] - mid) * t:.0f}" y2="{base - b[3]:.0f}" '
                                         'stroke="#06c" stroke-width="14"/>')
                elif not is_lead:
                    parts.append(f'<text x="{x + 50}" y="{base - 300}" font-size="160" '
                                 'font-family="sans-serif" fill="#bbb">none</text>')
                if mine and not is_lead:
                    name, fig, note = labels[n]
                    if n in font:
                        ext = bounds(font[n].draw, 1, font)
                        if ext:
                            fig = (f"{fig}; " if not fig.startswith("(no") else "") + f"drawn: bottom {ext[1]:.0f}, top {ext[3]:.0f}"
                    parts.append(f'<text x="{x}" y="{base + 620}" font-size="170" font-family="sans-serif" '
                                 f'font-weight="bold">{html.escape(name)}</text>')
                    for k, chunk in enumerate(wrap(fig, 20)[:3]):
                        parts.append(f'<text x="{x}" y="{base + 830 + 170 * k}" font-size="150" '
                                     f'font-family="sans-serif" fill="#a00">{html.escape(chunk)}</text>')
                    for k, chunk in enumerate(wrap(note, 26)[:4]):
                        parts.append(f'<text x="{x}" y="{base + 1400 + 130 * k}" font-size="105" '
                                     f'font-family="sans-serif" fill="#555">{html.escape(chunk)}</text>')
            end = line[-1][2] + width[line[-1][0]]
            if zone_y:
                for v in zone_y:
                    parts.append(f'<line x1="0" y1="{base - v:.0f}" x2="{end:.0f}" y2="{base - v:.0f}" '
                                 'stroke="#c33" stroke-width="7"/>')
            y += LINE_H + (LABEL_H * 6 if mine else 0)
        y += 200
    return parts, y


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--style", default="Regular", choices=list(REFS))
    ap.add_argument("--min", type=int, default=3, help="clusters of at least this many lines")
    ap.add_argument("--family", help="only lines of this family (e.g. verdict)")
    ap.add_argument("out")
    args = ap.parse_args()
    font = ufoLib2.Font.open(ROOT / f"sources/MyiaDidot-{args.style}.ufo")
    refs = [Ref(p, font.info.xHeight) for n in REFS[args.style]
            for p in [next((q for e in (".ttf", ".otf") for q in [ROOT / "build/refs" / (n + e)] if q.exists()), None)] if p]
    said = collections.defaultdict(list)
    for r in sort():
        if r["style"] == args.style and r["kind"] in DESIGN and (not args.family or r["family"] == args.family):
            for key in clusters(r):
                said[key].append(r)
    chosen = sorted(((k, v) for k, v in said.items() if len(v) >= args.min), key=lambda kv: -len(kv[1]))
    singles = sorted((k, v) for k, v in said.items() if len(v) < args.min)
    with tempfile.TemporaryDirectory() as tmp:
        pdfs = []
        for i, (key, rows) in enumerate(chosen):
            parts, h = page(args.style, key, rows, font, refs, font.info.italicAngle or 0)
            svg = Path(tmp) / f"{i:03}.svg"
            svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{UNIT_W}" height="{h}" '
                           f'viewBox="-200 0 {UNIT_W + 400} {h}"><rect x="-200" width="{UNIT_W + 400}" '
                           f'height="{h}" fill="white"/>{"".join(parts)}</svg>', encoding="utf-8")
            pdf = svg.with_suffix(".pdf")
            subprocess.run(["rsvg-convert", "-f", "pdf", "-w", "1100", "-o", str(pdf), str(svg)], check=True)
            pdfs.append(str(pdf))
        if singles:  # the small clusters, named on a last page
            lines = [f"{args.style}: clusters under {args.min} lines (judged with their letters)"]
            marks = {"parent": "^", "base": "*"}
            lines += [f"{k}: " + " ".join(r["glyph"] + marks.get(r["family"], "") for r in v) for k, v in singles]
            h = 300 * (len(lines) + 1)
            body = "".join(f'<text x="0" y="{300 * (j + 1)}" font-size="{220 if j == 0 else 170}" '
                           f'font-family="sans-serif">{html.escape(t)}</text>' for j, t in enumerate(lines))
            svg = Path(tmp) / "999.svg"
            svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{UNIT_W}" height="{h}" '
                           f'viewBox="-200 0 {UNIT_W + 400} {h}"><rect x="-200" width="{UNIT_W + 400}" '
                           f'height="{h}" fill="white"/>{body}</svg>', encoding="utf-8")
            subprocess.run(["rsvg-convert", "-f", "pdf", "-w", "1100", "-o", str(svg.with_suffix(".pdf")),
                            str(svg)], check=True)
            pdfs.append(str(svg.with_suffix(".pdf")))
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["pdfunite", *pdfs, args.out], check=True)
    print(f"{args.out}: {len(chosen)} clusters, {len(singles)} small ones listed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
