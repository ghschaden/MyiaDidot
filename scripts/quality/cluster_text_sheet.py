"""Text sheets for the design clusters: the cluster's glyphs set in running text.

    python scripts/quality/cluster_text_sheet.py --style Bold [--min 3] [--only KEYWORD] OUT.pdf

The companion of cluster_sheet.py for the judgement that big filled glyphs
cannot give: is it too light (too heavy, too wide) in text? One page per
cluster (same clusters, same order as cluster_sheet.py). For each glyph:
its name and the list's measure, then the glyph inside a line of words of
its own kind (lower case, capitals, small caps, Greek, Cyrillic, figures,
punctuation) at 10, 14 and 18 pt in Myia Didot, then the same line at 12 pt
in each reference font of the style, so the colour can be compared.

Fonts: fonts/otf (run `make otf` first, or the page shows an old state) and
build/refs. Written through chromium's print to PDF; writes OUT.pdf only.
"""

import argparse
import collections
import html
import subprocess
import sys
import tempfile
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from cluster_sheet import REFS, char_of  # noqa: E402
from families import DESIGN, clusters, sort  # noqa: E402

SIZES = (10, 14, 18)
REF_PT = 12
STYLE_CSS = {"Regular": "normal normal", "Italic": "italic normal", "Bold": "normal bold",
             "BoldItalic": "italic bold"}


def context(key, name, char, feats):
    """a line of words in which the character stands"""
    c = char
    if "Greek" in key or 0x370 <= ord(c[0]) < 0x400:
        if "uc" in key:
            return f"ΝΟΜΟΣ {c} ΗΠΟΙΟ {c} ΟΜΗΡΟΣ {c} ΠΟΛΙΣ {c}"
        return f"νομος {c} ανθρωπος {c} ομηρος {c} πολις {c}"
    if "Cyrillic" in key or 0x400 <= ord(c[0]) < 0x530:
        return f"номер {c} голос {c} Москва {c} дом {c}"
    if feats.get("smcp") or "sc" in key.split():
        return f"nomen {c} honor {c} morum {c} unum {c}"
    if c.isdigit():
        return f"1 {c} 2 {c} 10 {c} 1789 {c} 365 {c}"
    if c.isalpha() and c.isupper():
        return f"HONOR {c} NOMEN {c} ROMA {c} UNUM {c}"
    if c.isalpha():
        return f"nomen {c} honor {c} morum {c} unum {c} Rome {c}"
    return f"Roma, nomen: honor {c} unum {c} Hamburgefonstiv {c} morum {c} nomen {c}"


def page(style, key, rows, ufo, font_faces):
    title = html.escape(" ".join(key) if isinstance(key, tuple) else str(key))
    out = [f"<section><h1>{html.escape(style)}: {title} &nbsp;<small>{len(rows)} lines, in text</small></h1>"]
    seen = set()
    for r in rows:
        name = r["glyph"]
        if name in seen:
            continue
        seen.add(name)
        char, feats = char_of(ufo, name)
        if char is None:
            out.append(f'<div class="row"><b>{html.escape(name)}</b> '
                       f'<span class="m">no character to set in text</span></div>')
            continue
        key_s = key if isinstance(key, str) else " ".join(key)
        line = html.escape(context(key_s, name, char, feats))
        fe = ", ".join(f'"{f}" 1' for f in feats) or "normal"
        measure = html.escape(str(r.get("reason", "")))
        out.append(f'<div class="row"><div class="lab"><b>{html.escape(name)}</b> <span class="m">{measure}</span></div>')
        for pt in SIZES:
            out.append(f'<div class="t myia" style="font-size:{pt}pt;font-feature-settings:{fe}">{line}</div>')
        for fam in font_faces:
            out.append(f'<div class="t" style="font-family:\'{fam}\';font-size:{REF_PT}pt;'
                       f'font-feature-settings:{fe}"><i class="m">{html.escape(fam)}</i> {line}</div>')
        out.append("</div>")
    out.append("</section>")
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--style", default="Bold", choices=list(REFS))
    ap.add_argument("--min", type=int, default=3)
    ap.add_argument("--only", help="only clusters whose key contains this word, e.g. width")
    ap.add_argument("out")
    args = ap.parse_args()
    ufo = ufoLib2.Font.open(ROOT / f"sources/MyiaDidot-{args.style}.ufo")
    said = collections.defaultdict(list)
    for r in sort():
        if r["style"] == args.style and r["kind"] in DESIGN:
            for key in clusters(r):
                said[key].append(r)
    chosen = sorted(((k, v) for k, v in said.items() if len(v) >= args.min), key=lambda kv: -len(kv[1]))
    if args.only:
        chosen = [(k, v) for k, v in chosen if args.only in (k if isinstance(k, str) else " ".join(k))]
    css, faces = [], []
    myia = ROOT / f"fonts/otf/MyiaDidot-{args.style}.otf"
    css.append(f'@font-face{{font-family:"Myia";src:url("file://{myia}")}}')
    for n in REFS[args.style]:
        p = next((q for e in (".ttf", ".otf") for q in [ROOT / "build/refs" / (n + e)] if q.exists()), None)
        if p:
            css.append(f'@font-face{{font-family:"{n}";src:url("file://{p}")}}')
            faces.append(n)
    wt = STYLE_CSS[args.style].split()
    doc = (f'<!doctype html><meta charset="utf-8"><style>{"".join(css)}'
           '@page{size:A4;margin:12mm}body{font:9pt sans-serif;color:#000}'
           'section{page-break-after:always}h1{font-size:13pt;margin:0 0 4mm}small{font-weight:normal;color:#555}'
           f'.myia{{font-family:"Myia";font-style:{wt[0]};font-weight:{wt[1]}}}'
           '.row{break-inside:avoid;border-top:1px solid #ccc;padding:2mm 0}'
           '.lab{font-size:8pt}.m{color:#666;font-size:7.5pt;font-style:normal;font-family:sans-serif}'
           '.t{line-height:1.35}</style>'
           + "".join(page(args.style, k, v, ufo, faces) for k, v in chosen))
    with tempfile.TemporaryDirectory() as tmp:
        h = Path(tmp) / "s.html"
        h.write_text(doc, encoding="utf-8")
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["chromium", "--headless", "--disable-gpu", "--no-sandbox", "--allow-file-access-from-files",
                        "--no-pdf-header-footer", f"--print-to-pdf={Path(args.out).resolve()}", f"file://{h}"],
                       check=True, capture_output=True)
    print(f"{args.out}: {len(chosen)} clusters in text")
    return 0


if __name__ == "__main__":
    sys.exit(main())
