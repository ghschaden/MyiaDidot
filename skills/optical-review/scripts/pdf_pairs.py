"""Every pair of neighbouring glyphs as PDFs really set it, against the reference fonts.

    python skills/optical-review/scripts/pdf_pairs.py OUT_DIR FILE.pdf [FILE.pdf ...]
        [--fonts fonts/otf] [--styles Regular Bold ...] [--top 40]

Glyph ids and positions are read from the PDF's content (qpdf), so what is
measured is what the typesetter placed: kerning, features and language
included. It works on PDFs whose fonts keep their glyph ids (LuaTeX does) and
which embed the very build in --fonts; another build is refused by its widths.

Per style, OUT_DIR/STYLE.txt lists, distances in units of 2048 to the em with
the references brought to Myia's x-height:

    lost     pairs set at more than one distance (kerning lost at a TeX boundary)
    touch    inks nearer than TOUCH, and nearer than 0.55 of the references' median
    outside  white outside every reference's, by itself and as a share of n n
    sides    one side of a glyph off the same way in most of its pairs
    unjudged pairs nearer than TOUCH that fewer than two references can set

and STYLE.tsv every pair. Candidates for the eye, never a verdict.
"""

import argparse
import base64
import collections
import concurrent.futures
import json
import math
import re
import statistics
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[3]
REFDIR = ROOT / "build" / "refs"
REFERENCES = ("BodoniModa-11", "LibreBodoni", "EBGaramond", "LibertinusSerif", "CharisSIL",
              "OldStandard", "GFSDidot")
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
STEP, Y0, Y1 = 8, -640, 1960
YS = np.arange(Y0, Y1, STEP) + 0.5
N = len(YS)
TOUCH, MARGIN, XH = 60, 12, 880
SPACE = 200  # a larger gap than this is a word space
TOKEN = re.compile(rb"<([0-9A-Fa-f\s]*)>|(\((?:\\.|[^\\)])*\))|(\[)|(\])|/([^\s/<>\[\]()]+)"
                   rb"|([-+]?\d*\.?\d+)|([A-Za-z'\"]+[0-9]*\*?)|<<|>>", re.S)


# -- the PDF ---------------------------------------------------------------
def mul(a, b):
    return (a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3], a[2] * b[0] + a[3] * b[2],
            a[2] * b[1] + a[3] * b[3], a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5])


def placed(path):
    """(page, font, size, glyph id, x, y, width) of each glyph of a CID font, in order."""
    run = subprocess.run(["qpdf", "--json=2", "--json-stream-data=inline", "--decode-level=generalized",
                          str(path)], capture_output=True)
    if run.returncode not in (0, 3):  # 3: warnings
        raise SystemExit(f"qpdf: {path}: {run.stderr.decode()[:300]}")
    doc = json.loads(run.stdout)
    objs = doc["qpdf"][1]

    def get(o):
        while isinstance(o, str) and re.fullmatch(r"\d+ \d+ R", o):
            o = objs["obj:" + o]
            o = o.get("value", o)
        return o

    def widths(ref):
        d = get(ref)
        name = d["/BaseFont"].split("+")[-1].lstrip("/")
        if "/DescendantFonts" not in d:
            return name, None, 0
        cid = get(get(d["/DescendantFonts"])[0])
        table, w, i = get(cid.get("/W", [])), {}, 0
        while i < len(table):
            second = get(table[i + 1])
            if isinstance(second, list):
                w.update({table[i] + k: v for k, v in enumerate(second)})
                i += 2
            else:
                w.update(dict.fromkeys(range(table[i], second + 1), table[i + 2]))
                i += 3
        return name, w, cid.get("/DW", 1000)

    fonts, out, one = {}, [], (1, 0, 0, 1, 0, 0)
    for number, entry in enumerate(doc["pages"], 1):
        page = get(entry["object"])
        node = page
        while "/Resources" not in node:
            node = get(node["/Parent"])
        named = get(get(node["/Resources"]).get("/Font", {}))
        data = b"\n".join(base64.b64decode(get(c)["stream"]["data"]) for c in entry["contents"])
        ctm, saved, tm, line, font, size, stack, array = one, [], one, one, None, 0, [], None
        for m in TOKEN.finditer(data):
            hexed, text, opened, closed, name, num, op = m.groups()
            into = stack if array is None else array
            if hexed is not None:
                into.append(bytes.fromhex(re.sub(rb"\s", b"", hexed).decode()))
            elif text:
                into.append(None)
            elif opened:
                array = []
            elif closed:
                stack.append(array or [])
                array = None
            elif name:
                stack.append(name.decode())
            elif num:
                into.append(float(num))
            elif op:
                op = op.decode()
                if op == "q":
                    saved.append((ctm, font, size))
                elif op == "Q" and saved:
                    ctm, font, size = saved.pop()
                elif op == "cm":
                    ctm = mul(tuple(stack[-6:]), ctm)
                elif op == "BT":
                    tm = line = one
                elif op == "Tf":
                    ref = named["/" + stack[-2]]
                    key = str(ref)
                    if key not in fonts:
                        fonts[key] = widths(ref)
                    font, size = fonts[key], stack[-1]
                elif op == "Tm":
                    tm = line = tuple(stack[-6:])
                elif op in ("Td", "TD"):
                    line = tm = mul((1, 0, 0, 1, stack[-2], stack[-1]), line)
                elif op in ("TJ", "Tj") and font and font[1] is not None:
                    for v in stack[-1] if op == "TJ" else [stack[-1]]:
                        if isinstance(v, float):
                            tm = mul((1, 0, 0, 1, -v / 1000 * size, 0), tm)
                        elif v:
                            for k in range(0, len(v) - 1, 2):
                                g = v[k] << 8 | v[k + 1]
                                w = font[1].get(g, font[2])
                                t = mul(tm, ctm)
                                out.append((number, font[0], size * math.hypot(t[0], t[1]), g, t[4], t[5], w))
                                tm = mul((1, 0, 0, 1, w / 1000 * size, 0), tm)
                stack = []
    return out


# -- the fonts -------------------------------------------------------------
class Font:
    """A font's left and right edges by rows, at 2048 to the em."""

    def __init__(self, path):
        self.tt = TTFont(path)
        self.glyphs, self.order, self.cmap = self.tt.getGlyphSet(), self.tt.getGlyphOrder(), self.tt.getBestCmap()
        self.k = 2048 / self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        self.cache = {}
        self.xh, self.cap = self.top("x"), self.top("H")
        table = self.tt["GSUB"].table.FeatureList if "GSUB" in self.tt else None
        self.features = {r.FeatureTag for r in table.FeatureRecord} if table else set()

    def advance(self, g):
        return self.tt["hmtx"][g][0] * self.k

    def top(self, ch):
        return YS[np.where(np.isfinite(self.edges(self.cmap[ord(ch)])[0]))[0][-1]]

    def edges(self, g):
        if g in self.cache:
            return self.cache[g]
        left, right = np.full(N, np.inf), np.full(N, -np.inf)
        pen = DecomposingRecordingPen(self.glyphs)
        self.glyphs[g].draw(pen)

        def segment(a, b):
            if a[1] > b[1]:
                a, b = b, a
            i, j = max(0, math.ceil((a[1] - YS[0]) / STEP)), min(N - 1, math.floor((b[1] - YS[0]) / STEP))
            if a[1] == b[1] or j < i:
                return
            x = a[0] + (b[0] - a[0]) * (YS[i:j + 1] - a[1]) / (b[1] - a[1])
            left[i:j + 1], right[i:j + 1] = np.minimum(left[i:j + 1], x), np.maximum(right[i:j + 1], x)

        def curve(points):
            last = points[0]
            for t in np.linspace(0, 1, 17)[1:]:
                q = points
                while len(q) > 1:
                    q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
                segment(last, q[0])
                last = q[0]

        at = start = None
        for op, args in pen.value:
            p = [(q[0] * self.k, q[1] * self.k) if q else None for q in args]
            if op == "moveTo":
                at = start = p[0]
            elif op == "lineTo":
                segment(at, p[0])
                at = p[0]
            elif op == "curveTo":
                curve([at, *p])
                at = p[-1]
            elif op == "qCurveTo":
                if p[-1] is None:
                    p[-1] = ((p[-2][0] + p[0][0]) / 2, (p[-2][1] + p[0][1]) / 2)
                    at = start = p[-1]
                for i, c in enumerate(p[:-1]):
                    end = p[-1] if i == len(p) - 2 else ((c[0] + p[i + 1][0]) / 2, (c[1] + p[i + 1][1]) / 2)
                    curve([at, c, end])
                    at = end
            elif at and start and at != start:
                segment(at, start)
                at = start
        self.cache[g] = left, right
        return left, right

    def shape(self, text, features, language):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = language
        hb.shape(self.hb, buf, {"kern": True, "liga": False, "clig": False, "calt": False, **features})
        return [self.order[i.codepoint] for i in buf.glyph_infos], buf.glyph_positions[0].x_advance * self.k

    def nearest(self, a, b, advance):
        """The inks' distance every way; negative where they overlap in a row."""
        right, left = self.edges(a)[1], self.edges(b)[0] + advance
        best = np.min(left - right)
        if best > 0:
            for o in range(1, 24):
                for d in (left[o:] - right[:-o], left[:-o] - right[o:]):
                    m = np.min(d)
                    if np.isfinite(m):
                        best = min(best, math.hypot(max(m, 0), o * STEP))
        return float(best)

    def white(self, a, b, advance, top):
        """The mean white up to `top`, a row counted at most 0.3 x-heights past the near ones."""
        d = (self.edges(b)[0] + advance - self.edges(a)[1])[(YS >= 0) & (YS <= top)]
        facing = np.sort(d[np.isfinite(d)])
        if len(facing) < 12:  # a hyphen or a stop faces too little: judged by `nearest` alone
            return None
        return float(np.mean(np.minimum(d, facing[int(0.15 * len(facing))] + 0.3 * self.xh)))


def references(style):
    paths = (REFDIR / f"{n}-{style}{e}" for n in REFERENCES for e in (".ttf", ".otf"))
    return [Font(p) for p in paths if p.exists()]


# -- the judgement ---------------------------------------------------------
VARIANTS = {"sc": {"smcp": True}, "osf": {"onum": True, "pnum": True}, "loclBGR": {}, "loclSRB": {}}
LANGUAGE = {"loclBGR": "bg", "loclSRB": "sr"}


def reading(reverse, glyph):
    """(character, variant) of a glyph name, or None (ligatures, tone marks)."""
    if glyph in reverse:
        return reverse[glyph], ""
    base, _, variant = glyph.partition(".")
    return (reverse[base], variant) if base in reverse and variant in VARIANTS else None


def kind(read):
    if read is None or read[1]:
        return "l"
    category = unicodedata.category(read[0])
    return "C" if category in ("Lu", "Lt", "Nd") else "l" if category[0] in "LN" else "p"


def judge(style, path, pairs, top):
    """The report on one style. pairs: {(left id, right id): Counter(kerning)}, places."""
    me, refs = Font(path), references(style)
    reverse = {g: chr(c) for c, g in sorted(me.cmap.items(), reverse=True)}
    plain = {}
    for f in (me, *refs):
        for text, height in (("nn", f.xh), ("HH", f.cap)):
            g, adv = f.shape(text, {}, "en")
            plain[f, text] = f.white(*g, adv, height)
    rows = []
    for (i, j), (kerns, place) in pairs.items():
        a, b, kern, count = me.order[i], me.order[j], max(kerns, key=kerns.get), sum(kerns.values())
        ra, rb = reading(reverse, a), reading(reverse, b)
        kinds = kind(ra) + kind(rb)
        capital = "C" in kinds and "l" not in kinds
        rhythm = "HH" if capital else "nn"

        def measured(f, x, y, adv, capital=capital, rhythm=rhythm):
            scale = XH / f.xh
            w = f.white(x, y, adv, f.cap if capital else f.xh)
            return (f.nearest(x, y, adv) * scale, None if w is None else w * scale,
                    None if w is None else w / plain[f, rhythm])

        mine, theirs = measured(me, a, b, me.advance(a) + kern), []
        if ra and rb:
            variants = {ra[1], rb[1]} - {""}
            features, language = {}, "en"
            for v in variants:
                features.update(VARIANTS[v])
                language = LANGUAGE.get(v, language)
            small = [r for r in (ra, rb) if r[1] == "sc"]
            skip = small and (rb[1] != "sc" or any(r[0] != r[0].lower() for r in small)
                              or (ra[1] != "sc" and ra[0] == ra[0].lower()))
            for f in refs if not skip else ():
                if any(ord(r[0]) not in f.cmap for r in (ra, rb)) or not set(features) <= f.features:
                    continue
                g, adv = f.shape(ra[0] + rb[0], features, language)
                if len(g) != 2 or ".notdef" in g:
                    continue
                # a font without the variant answers with its plain letter: another shape
                plainly = f.shape(ra[0] + rb[0], {}, "en")[0]
                if all(not r[1] or r[1] == "osf" or x != y for r, x, y in zip((ra, rb), g, plainly)):
                    theirs.append(measured(f, *g, adv))
        rows.append({"a": a, "b": b, "text": (ra or "·")[0] + (rb or "·")[0], "n": count, "kern": kern,
                     "kerns": kerns, "place": place, "mine": mine, "theirs": theirs})

    def past(value, others):
        return max(0, value - max(others)) or min(0, value - min(others))

    lost, touch, unjudged, outside = [], [], [], []
    sides = collections.defaultdict(list)
    for r in rows:
        near, white, share = r["mine"]
        head = f"{r['text']}  {r['a']} {r['b']}  n={r['n']} kern={r['kern']:+d} near={near:.0f}"
        tail = f"  ({r['place'][0]} p.{r['place'][1]})"
        if max(r["kerns"]) - min(r["kerns"]) > 12:
            lost.append((-r["n"], f"{head} set at {dict(sorted(r['kerns'].items()))}{tail}"))
        nears = sorted(t[0] for t in r["theirs"])
        if near < TOUCH and len(nears) < 2:
            unjudged.append((near, head + tail))
        elif near < TOUCH and near < 0.55 * statistics.median(nears):
            touch.append((near, f"{head} references {[round(x) for x in nears]}{tail}"))
        whites = [t for t in r["theirs"] if t[1] is not None]
        if white is None or len(whites) < 2:
            continue
        by_white, by_share = past(white, [t[1] for t in whites]), past(share, [t[2] for t in whites])
        middle = white - statistics.median(t[1] for t in whites)
        r["past"], r["middle"] = by_white, middle
        if by_white * by_share > 0 and abs(by_white) >= MARGIN:
            line = f"{head} past the edge {by_white:+.0f}, from the middle {middle:+.0f} ({len(whites)} references){tail}"
            outside.append((-abs(by_white) * r["n"] ** 0.5, line))
        for g, side in ((r["a"], "right"), (r["b"], "left")):
            sides[g, side].append((middle, by_white, r["n"], r["text"]))
    whole = []
    for (g, side), found in sides.items():
        middle = statistics.median(f[0] for f in found)
        off = sum(f[1] * middle > 0 for f in found) / len(found)
        if len(found) >= 6 and off >= 0.5:
            words = " ".join(f[3] for f in sorted(found, key=lambda f: -f[2])[:8])
            whole.append((-abs(middle), f"{g} {side}: {middle:+.0f} in {len(found)} pairs, {off:.0%} outside: {words}"))
    report = [f"{style}: {len(rows)} pairs in {sum(r['n'] for r in rows)} places, {len(refs)} references"]
    for title, found in (("lost", lost), ("touch", touch), ("outside", outside), ("sides", whole), ("unjudged", unjudged)):
        report += [f"\n{title}: {len(found)}", *(f"  {line}" for _, line in sorted(found)[:top])]
    table = ["pair\tleft\tright\tcount\tkerning\tnearest\twhite\tpast_edge\tfrom_middle\treferences"]
    for r in rows:
        near, white, _ = r["mine"]
        cells = [r["text"], r["a"], r["b"], r["n"], r["kern"], round(near) if math.isfinite(near) else "",
                 "" if white is None else round(white), round(r["past"]) if "past" in r else "",
                 round(r["middle"]) if "middle" in r else "", len(r["theirs"])]
        table.append("\t".join(map(str, cells)))
    return "\n".join(report) + "\n", "\n".join(table) + "\n"


def collect(pdfs, fonts, styles):
    """{style: {(left id, right id): (Counter(kerning), (file, page))}}"""
    found = {s: {} for s in styles}
    metrics = {}
    for pdf, glyphs in pdfs:
        for p, q in zip(glyphs, glyphs[1:]):
            family, _, style = p[1].rpartition("-")
            if p[:3] != q[:3] or abs(p[5] - q[5]) > 0.01 or style not in found or not family.startswith("Myia"):
                continue
            if style not in metrics:
                tt = TTFont(fonts / f"{p[1]}.otf")
                metrics[style] = tt.getGlyphOrder(), tt["hmtx"], tt["head"].unitsPerEm
            order, hmtx, upem = metrics[style]
            advance = hmtx[order[p[3]]][0]
            if not advance:
                continue
            # LuaTeX writes the widths in font units, others in thousandths of the em
            scale = 1 if abs(p[6] - advance) < 1.5 else 1000 / upem
            if abs(p[6] - advance * scale) > 1.5:
                raise SystemExit(f"{pdf}: {p[1]} {order[p[3]]} is {p[6]} wide there, {advance} in {fonts}: another build")
            gap = (q[4] - p[4]) / p[2] * 1000 / scale - advance
            if -700 < gap < SPACE:
                kerns, _ = found[style].setdefault((p[3], q[3]), (collections.Counter(), (pdf.stem, p[0])))
                kerns[round(gap / 3) * 3] += 1
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("pdfs", nargs="+", type=Path)
    ap.add_argument("--fonts", type=Path, default=ROOT / "fonts" / "otf")
    ap.add_argument("--styles", nargs="+", default=STYLES, choices=STYLES)
    ap.add_argument("--top", type=int, default=40, help="lines of each list")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        read = list(zip(args.pdfs, pool.map(placed, args.pdfs)))
        found = {s: p for s, p in collect(read, args.fonts, args.styles).items() if p}
        if not found:
            raise SystemExit("no pair of a Myia Didot style found")
        jobs = {s: pool.submit(judge, s, args.fonts / f"MyiaDidot-{s}.otf", p, args.top) for s, p in found.items()}
        for style, job in jobs.items():
            report, table = job.result()
            (args.out / f"{style}.txt").write_text(report, encoding="utf-8")
            (args.out / f"{style}.tsv").write_text(table, encoding="utf-8")
            print(report.splitlines()[0], "->", args.out / f"{style}.txt")


if __name__ == "__main__":
    sys.exit(main())
