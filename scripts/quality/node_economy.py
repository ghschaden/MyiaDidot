"""Core-set node-economy check (TODO.md: phases 5-8).

    python scripts/quality/node_economy.py UFO ... [--source UFO] [--glyphs G ...] [--all]

Checks each core glyph's outline economy:
  surplus  on-curve node count exceeds its counterpart's by more than
           MAX_SURPLUS (4, redraw.py's gate): Regular for Italic and Bold,
           Italic for BoldItalic
  off      on-curve nodes between two curves that are neither true corners
           (tangent turn > CORNER = 8 degrees) nor at horizontal/vertical
           extremes (both handles axial within AXIS_TOL = 0.5 units)

Core set (~230 glyphs, skipping pure composites whose bases are checked):
a-z (with dotlessi, uni0237), A-Z, lining and old-style figures, basic
punctuation, the core f-ligatures, and Greek and Cyrillic basic lowercase
and capitals.

tests/test_node_economy.py holds each style to tests/data/node-economy*.txt
(the lists only shrink; after an intended change:
scripts/update_test_data.py --node-economy --ufo UFO).

Writes build/quality/node-economy-STYLE.txt.
"""

import argparse
import math
import sys
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "quality"))

from common import OUT, SETS  # noqa: E402
from source_ufo import SOURCE_OF, source_of  # noqa: E402

CORNER = 8.0      # degrees: tangent turn above this is a true corner (redraw.CORNER)
AXIS_TOL = 0.5    # units: handle within this of horizontal or vertical is at an extreme
MAX_SURPLUS = 4   # nodes above counterpart before flagging surplus (redraw.gate)

PUNCTUATION = ".,;:!?¡¿-–—()[]{}\"'‘’«»„“”/\\&@#$%*"
OLDSTYLE_FIGURES = (
    "zerooldstyle", "oneoldstyle", "twooldstyle", "threeoldstyle", "fouroldstyle",
    "fiveoldstyle", "sixoldstyle", "sevenoldstyle", "eightoldstyle", "nineoldstyle",
)
F_LIGATURES = ("ff", "fi", "fl", "ffi", "ffl", "f_j", "f_f_j")

CORE_CHARS = (
    SETS["latin-lc"][:26] + "ıȷ"
    + SETS["latin-uc"][:26]
    + SETS["figures"]
    + PUNCTUATION
    + SETS["greek-lc"]
    + SETS["greek-uc"]
    + SETS["cyr-lc"][:33]
    + SETS["cyr-uc"][:33]
)


def style_of(path):
    return Path(path).stem.split("-", 1)[-1]


def counterpart_font(path, source=None):
    src = source_of(path, source, styles=SOURCE_OF)
    return ufoLib2.Font.open(src) if src and Path(src).exists() else None


def core_glyphs(font):
    """Core-set glyph names present in font with their own contours."""
    cmap = {u: g.name for g in font for u in g.unicodes}
    names, seen = [], set()
    for ch in CORE_CHARS:
        name = cmap.get(ord(ch))
        if name and name not in seen and name in font and font[name].contours:
            seen.add(name)
            names.append(name)
    for name in (*OLDSTYLE_FIGURES, *F_LIGATURES):
        if name not in seen and name in font and font[name].contours:
            seen.add(name)
            names.append(name)
    return names


def node_count(glyph):
    """Count on-curve nodes across all contours of glyph."""
    return sum(1 for c in glyph.contours for p in c.points if p.type)


def _turn_deg(va, vb):
    da = math.atan2(va[1], va[0])
    db = math.atan2(vb[1], vb[0])
    return abs(math.degrees((db - da + math.pi) % (2 * math.pi) - math.pi))


def _seg_tangent(pts, start):
    """Unit-direction vector leaving pts[0] (start=True) or arriving at pts[-1] (start=False)."""
    if start:
        p0 = pts[0]
        for q in pts[1:]:
            v = (q[0] - p0[0], q[1] - p0[1])
            if math.hypot(*v) > 1e-6:
                return v
    else:
        p3 = pts[-1]
        for q in reversed(pts[:-1]):
            v = (p3[0] - q[0], p3[1] - q[1])
            if math.hypot(*v) > 1e-6:
                return v
    return (0.0, 0.0)


def _is_extreme(va, vb):
    """True if both tangents are horizontal or both are vertical."""
    horiz = abs(va[1]) <= AXIS_TOL and abs(vb[1]) <= AXIS_TOL
    vert = abs(va[0]) <= AXIS_TOL and abs(vb[0]) <= AXIS_TOL
    return horiz or vert


def off_structure_nodes(glyph):
    """Sorted list of (x, y) on-curve nodes off extremes, corners, and line ends.

    Invariant to contour direction and start node.
    """
    out = []
    for contour in glyph.contours:
        pts = list(contour.points)
        n = len(pts)
        ons = [i for i, p in enumerate(pts) if p.type]
        if len(ons) < 2:
            continue
        segs = []
        for k, i in enumerate(ons):
            j = ons[(k + 1) % len(ons)]
            offs = [(i + m) % n for m in range(1, (j - i) % n or n)]
            segs.append((pts[j].type == "line", [(pts[q].x, pts[q].y) for q in (i, *offs, j)]))
        for k, i in enumerate(ons):
            in_line, prev_pts = segs[k - 1]
            out_line, next_pts = segs[k]
            if in_line or out_line:
                continue
            va = _seg_tangent(prev_pts, start=False)
            vb = _seg_tangent(next_pts, start=True)
            if math.hypot(*va) < 1e-6 or math.hypot(*vb) < 1e-6:
                continue
            if _turn_deg(va, vb) > CORNER:
                continue
            if _is_extreme(va, vb):
                continue
            p = pts[i]
            out.append((round(p.x), round(p.y)))
    return sorted(out)


def analyze(font, counterpart=None, glyphs=None):
    """Per-glyph node-economy measurements over the core set (or given glyphs).

    Returns list of dicts sorted by glyph name:
        {"glyph", "nodes", "counterpart", "delta", "surplus", "off"}
    """
    names = list(glyphs) if glyphs is not None else core_glyphs(font)
    rows = []
    for name in sorted(names):
        if name not in font or not font[name].contours:
            continue
        g = font[name]
        nc = node_count(g)
        cp = (node_count(counterpart[name])
              if counterpart is not None and name in counterpart and counterpart[name].contours
              else None)
        delta = nc - cp if cp is not None else None
        off = off_structure_nodes(g)
        rows.append({
            "glyph": name,
            "nodes": nc,
            "counterpart": cp,
            "delta": delta,
            "surplus": delta if delta is not None and delta > MAX_SURPLUS else 0,
            "off": off,
        })
    return rows


def economy_keys(font, counterpart=None, glyphs=None):
    """{"glyph kind count": detail} for the ratcheting test and baseline updater."""
    keys = {}
    for row in analyze(font, counterpart, glyphs):
        name = row["glyph"]
        if row["surplus"]:
            keys[f"{name} surplus {row['surplus']}"] = f"{row['nodes']} vs {row['counterpart']} (+{row['surplus']})"
        if row["off"]:
            coords = "; ".join(f"{x},{y}" for x, y in row["off"])
            keys[f"{name} off {len(row['off'])}"] = coords
    return keys


def format_report(rows, show_all=False):
    lines = ["# glyph  nodes  counterpart  delta  off  off_nodes\n"]
    for row in rows:
        if not show_all and not row["surplus"] and not row["off"]:
            continue
        cp = "-" if row["counterpart"] is None else str(row["counterpart"])
        delta = "-" if row["delta"] is None else f"{row['delta']:+d}"
        flag = "*" if row["surplus"] else " "
        coords = "; ".join(f"{x},{y}" for x, y in row["off"]) if row["off"] else "-"
        lines.append(
            f"{row['glyph']:<16} {row['nodes']:>4} {cp:>6} {delta:>5}{flag} {len(row['off']):>4}  {coords}\n"
        )
    return "".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo", nargs="+")
    ap.add_argument("--source", help="counterpart UFO (default: Regular for Italic/Bold, Italic for BoldItalic)")
    ap.add_argument("--glyphs", nargs="+", help="check only these glyph names")
    ap.add_argument("--all", action="store_true", help="include clean core glyphs in the written report")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for path in a.ufo:
        font = ufoLib2.Font.open(path)
        cp = counterpart_font(path, a.source)
        rows = analyze(font, cp, a.glyphs)
        style = style_of(path)
        total_nodes = sum(r["nodes"] for r in rows)
        cp_nodes = sum(r["counterpart"] for r in rows if r["counterpart"] is not None)
        surplus = [r for r in rows if r["surplus"]]
        with_off = [r for r in rows if r["off"]]
        total_off = sum(len(r["off"]) for r in with_off)
        report = OUT / f"node-economy-{style}.txt"
        report.write_text(format_report(rows, show_all=a.all), encoding="utf-8")
        vs = f" (counterpart {cp_nodes}, {total_nodes - cp_nodes:+d})" if cp is not None else ""
        print(
            f"{style}: {len(rows)} core glyphs, {total_nodes} nodes{vs}, "
            f"{len(surplus)} surplus (>{MAX_SURPLUS}), {len(with_off)} glyphs / {total_off} off-extreme -> "
            f"{report.relative_to(ROOT)}"
        )


if __name__ == "__main__":
    main()
