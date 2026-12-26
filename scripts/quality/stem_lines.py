"""stem_lines.py UFO ... [--sheet] [--kind K] [--glyphs G ...]: stems not
straight into their joins.

Three detectors (scripts/stem_lines.py; the designer, 2026-12-03, on the
Bold Italic's p and w.sc): knees (a corner between a stem's edge and its
serif's flat), offsets (a stem's edge out of line across a crotch or a bar,
in a generated style only where its source is more nearly in line) and
bends (a stem's edge run on by curves that drift off its line: candidates
for the eye). One line a place: kind, glyph, x,y, the measure (degrees for
a knee, units for the others). Composites are not read (their base is).
tests/test_stem_lines.py holds the styles to tests/data/stem-lines*.txt.

Writes build/quality/stem-lines-STYLE.txt; --sheet a PDF beside it, the
places ringed (red a knee, blue an offset, green a bend).
"""

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import ufoLib2
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("_stem_lines_core", ROOT / "scripts" / "stem_lines.py")
stem_lines = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stem_lines)
import light_italic  # noqa: E402
from source_ufo import source_of  # noqa: E402

OUT = ROOT / "build" / "quality"
KINDS = ("knee", "offset", "bend")
COLOUR = {"knee": "#d22", "offset": "#26c", "bend": "#2a2"}
# the style each is made from: an offset is the style's where its source's
# lines are more nearly in line
SOURCE = {"Italic": "Regular", "Bold": "Regular", "BoldItalic": "Italic"}


def style_of(path):
    return Path(path).stem.split("-", 1)[-1]


def source_font(path, source=None):
    src = source_of(path, source, styles=SOURCE)
    return light_italic.opened(src, path) if src else None


def found(font, source=None):
    """{(kind, glyph, x, y): measure} of every place in font"""
    out = {}
    for g in font:
        if not g.contours:
            continue
        src = source[g.name] if source is not None and g.name in source else None
        for kind, places in (("knee", stem_lines.knees(g)),
                             ("offset", stem_lines.offsets(g, src) if source is None or src is not None else []),
                             ("bend", stem_lines.bends(g))):
            for x, y, m in places:
                out[(kind, g.name, x, y)] = m
    return out


def key(kind, glyph, x, y):
    """a place as the lists write it"""
    return f"{kind} {glyph} {x},{y}"


def sheet(out, font, places, per_row=4, cell=320):
    """each glyph with its places ringed, four a row, one scale a glyph"""
    by_glyph = {}
    for (kind, name, x, y), m in places.items():
        by_glyph.setdefault(name, []).append((kind, x, y, m))
    names = sorted(by_glyph)
    pad, head = 20, 46
    rows = [names[i:i + per_row] for i in range(0, len(names), per_row)]
    pages = [rows[i:i + 4] for i in range(0, len(rows), 4)]
    svgs = []
    W = pad * 2 + per_row * cell
    upm = font.info.unitsPerEm or 2048
    for p, page in enumerate(pages):
        body = [(f'<text x="{pad}" y="26" font-family="DejaVu Sans" font-size="14" font-weight="bold">'
                 f'{out.stem}: {len(places)} places in {len(names)} glyphs (page {p + 1}/{len(pages)})</text>'),
                (f'<text x="{pad}" y="40" font-family="DejaVu Sans" font-size="10" fill="#555">'
                 'red a knee (degrees), blue an offset (units), green a bend (units)</text>')]
        for r, row in enumerate(page):
            y0 = head + r * (cell + 40)
            for c, name in enumerate(row):
                g = font[name]
                x0 = pad + c * cell
                scale = (cell - 20) / max(g.width or upm, upm * 1.4)
                base = y0 + 20 + upm * 1.0 * scale
                ox = x0 + 10
                pen = SVGPathPen(font)
                g.draw(TransformPen(pen, (scale, 0, 0, -scale, ox, base)))
                body.append(f'<path d="{pen.getCommands()}" fill="#bbb" stroke="#000" stroke-width="0.4"/>')
                label = name
                for kind, x, y, m in by_glyph[name]:
                    cx, cy = ox + x * scale, base - y * scale
                    body.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="none" '
                                f'stroke="{COLOUR[kind]}" stroke-width="1.6"/>')
                    label += f"  {kind[0]}{m:g}"
                body.append(f'<text x="{x0 + 10}" y="{y0 + cell + 30}" font-family="DejaVu Sans" '
                            f'font-size="10">{label[:44].replace("&", "&amp;").replace("<", "&lt;")}</text>')
        H = head + len(page) * (cell + 40) + 10
        svg = out.with_name(f"{out.stem}-{p + 1}.svg")
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
                       '<rect width="100%" height="100%" fill="#fff"/>' + "".join(body) + "</svg>", encoding="utf-8")
        svgs.append(svg)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(out), *map(str, svgs)], check=True)
    for svg in svgs:
        svg.unlink()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo", nargs="+")
    ap.add_argument("--sheet", action="store_true", help="a PDF beside each report")
    ap.add_argument("--source", help="source style UFO for offset checks (default: sibling, else sources/)")
    ap.add_argument("--kind", choices=KINDS, action="append", help="only these kinds")
    ap.add_argument("--glyphs", nargs="+", help="only these glyphs")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for path in a.ufo:
        font = ufoLib2.Font.open(path)
        got = found(font, source_font(path, a.source))
        got = {k: m for k, m in got.items()
               if (not a.kind or k[0] in a.kind) and (not a.glyphs or k[1] in a.glyphs)}
        style = style_of(path)
        counts = {kind: sum(1 for k in got if k[0] == kind) for kind in KINDS}
        report = OUT / f"stem-lines-{style}.txt"
        report.write_text("".join(f"{key(*k)} # {m:g}\n" for k, m in sorted(got.items())), encoding="utf-8")
        print(style, ", ".join(f"{n} {kind}s" for kind, n in counts.items()), "->", report.relative_to(ROOT))
        if a.sheet and got:
            print("   ", sheet(report.with_suffix(".pdf"), font, got).relative_to(ROOT))


if __name__ == "__main__":
    main()
