"""pair_sheet.py: two styles' glyphs side by side, large, each in its own clipped cell.

    python scripts/pair_sheet.py OUT.pdf OLD.ufo NEW.ufo "GLYPH ..." [--title T] [--zone 1040]
        [--xheight 884] [--per-page 3]

One row per glyph: the old outline in one frame, the new in another, never
overlaid, never touching (each frame clips its own glyph, the frames are
separated by a gap). The frame holds y from -700 to 1650 and x from -150 to
1650, so tall, deep and swash glyphs fit; baseline, x-height, small-cap
height and ascender lines are drawn grey with the glyph's own top and bottom
in numbers. Pages are made with rsvg-convert and joined with pdfunite.
"""

import argparse
import subprocess
import tempfile
from html import escape
from pathlib import Path

import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen

Y0, Y1 = -700, 1650
SCALE = 0.2
H = (Y1 - Y0) * SCALE
GAP, LABEL, ROWGAP = 24, 150, 40


def cell(font, name, x, y, lines, X0, X1, marks=()):
    W = (X1 - X0) * SCALE
    p = SVGPathPen(font)
    font[name].draw(p)
    bp = BoundsPen(font)
    font[name].draw(bp)
    b = bp.bounds or (0, 0, 0, 0)
    g = [f'<svg x="{x}" y="{y}" width="{W}" height="{H}" viewBox="0 0 {W} {H}" overflow="hidden">',
         f'<rect width="{W}" height="{H}" fill="#fff" stroke="#999"/>',
         f'<g transform="translate({-X0 * SCALE},{Y1 * SCALE}) scale({SCALE},{-SCALE})">']
    for ly in lines:
        g.append(f'<line x1="{X0}" x2="{X1}" y1="{ly}" y2="{ly}" stroke="#ccc" stroke-width="4"/>')
    for ly in (b[1], b[3]):
        g.append(f'<line x1="{X0}" x2="{X1}" y1="{ly}" y2="{ly}" stroke="#d33" stroke-width="3" '
                 f'stroke-dasharray="14 10"/>')
    g.append(f'<path d="{p.getCommands()}" fill="#000"/>')
    for mx, my in marks:  # red arrow from lower left onto the spot
        g.append(f'<path d="M{mx - 150},{my - 150} L{mx - 12},{my - 12} M{mx - 12},{my - 60} L{mx - 12},{my - 12} '
                 f'L{mx - 60},{my - 12}" fill="none" stroke="#e00" stroke-width="10"/>')
    g.append('</g>')
    g.append(f'<text x="6" y="14" font-family="sans-serif" font-size="11" fill="#d33">'
             f'bottom {b[1]:.0f}  top {b[3]:.0f}  adv {font[name].width}</text></svg>')
    return "\n".join(g)


def extent(old, new, name):
    """x range holding the glyph in both styles whole, with its advance, and a margin"""
    lo, hi = -150, 1650
    for f in (old, new):
        bp = BoundsPen(f)
        f[name].draw(bp)
        if bp.bounds:
            lo, hi = min(lo, bp.bounds[0] - 60), max(hi, bp.bounds[2] + 60)
        hi = max(hi, f[name].width + 60)
    return lo, hi


def label(font, name, y):
    g = font[name]
    cp = f"U+{g.unicodes[0]:04X}" if g.unicodes else "no code point"
    ch = chr(g.unicodes[0]) if g.unicodes and g.unicodes[0] > 0x20 else ""
    return (f'<text x="8" y="{y + 24}" font-family="sans-serif" font-size="15" font-weight="bold">{cp}</text>'
            f'<text x="8" y="{y + 44}" font-family="sans-serif" font-size="11" fill="#555">{name}</text>'
            f'<text x="8" y="{y + 100}" font-family="serif" font-size="48">{ch}</text>')


def main():
    global Y0, H
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("glyphs")
    ap.add_argument("--title", default="")
    ap.add_argument("--zone", type=int, default=1040)
    ap.add_argument("--xheight", type=int, default=884)
    ap.add_argument("--asc", type=int, default=1434)
    ap.add_argument("--per-page", type=int, default=3)
    ap.add_argument("--names", nargs=2, default=("old", "new"))
    ap.add_argument("--y0", type=int, default=Y0, help="the frame's bottom (subscripts' descenders: -1050)")
    ap.add_argument("--marks", help='file of lines "GLYPH x,y [x,y ...] [# note]": red arrows in the new cell, the note below')
    a = ap.parse_args()
    Y0, H = a.y0, (Y1 - a.y0) * SCALE
    old, new = ufoLib2.Font.open(a.old), ufoLib2.Font.open(a.new)
    cmap = {chr(u): g.name for g in new for u in g.unicodes}
    names = [cmap.get(t, t) for t in a.glyphs.split()]
    names = [n for n in names if n in new and n in old]
    lines = (0, a.xheight, a.zone, a.asc)
    marks, notes = {}, {}
    for ln in Path(a.marks).read_text().splitlines() if a.marks else ():
        head, _, note = ln.partition("#")
        if head.split():
            n, *pts = head.split()
            marks.setdefault(n, []).extend(tuple(map(float, q.split(","))) for q in pts)
            notes[n] = (notes.get(n, "") + " " + note.strip()).strip()
    width = LABEL + 2 * max((e[1] - e[0]) for e in (extent(old, new, n) for n in names)) * SCALE + GAP + 20
    tmp = Path(tempfile.mkdtemp())
    pages = []
    for pi in range(0, len(names), a.per_page):
        chunk = names[pi:pi + a.per_page]
        h = 60 + len(chunk) * (H + ROWGAP) + 10
        out = [(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" '
                f'viewBox="0 0 {width} {h}"><rect width="100%" height="100%" fill="#fff"/>'),
               f'<text x="12" y="22" font-family="sans-serif" font-size="14">{a.title}</text>',
               f'<text x="{LABEL}" y="48" font-family="sans-serif" font-size="12" fill="#555">{a.names[0]}</text>',
               f'<text x="{LABEL + (width - LABEL - GAP - 20) / 2 + GAP}" y="48" font-family="sans-serif" font-size="12" fill="#555">{a.names[1]}</text>']
        for r, name in enumerate(chunk):
            y = 60 + r * (H + ROWGAP)
            X0, X1 = extent(old, new, name)
            W = (X1 - X0) * SCALE
            out.append(label(new, name, y))
            out.append(cell(old, name, LABEL, y, lines, X0, X1))
            out.append(cell(new, name, LABEL + W + GAP, y, lines, X0, X1, marks.get(name, ())))
            if name in notes:
                out.append(f'<text x="{LABEL}" y="{y + H + 16}" font-family="sans-serif" font-size="12" '
                           f'fill="#e00">{escape(notes[name])}</text>')
        out.append("</svg>")
        svg = tmp / f"p{pi:04d}.svg"
        svg.write_text("\n".join(out))
        pdf = tmp / f"p{pi:04d}.pdf"
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf), str(svg)], check=True)
        pages.append(str(pdf))
    subprocess.run(["pdfunite", *pages, a.out], check=True)
    print(f"{a.out}: {len(names)} glyphs, {len(pages)} pages")


if __name__ == "__main__":
    main()
