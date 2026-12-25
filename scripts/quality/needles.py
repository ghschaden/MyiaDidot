"""needles.py UFO [GLYPH ...]: outlines running out to a point and back, and
smooth curves with a small S in them.

Both were found by eye where no check reads (TODO.md, "Optional quality
checks"): the Bold Italic њ's zero-width needle on its bowl's edge, the Italic
x.sc's hairline entering its foot as an S (both mended 2026-12-01).

- needle: the outline, followed REACH units both ways from a node, comes back
  within WIDTH units of itself: a spike of ink, or a slit of white, thinner
  than any hairline drawn. Read on the outline, not on the handles, so a
  tip drawn over two or three short segments is found as one drawn on a
  single node; and on the ink with its overlaps merged, so a tip hidden in it
  is none.
- s: between two corners a curve bends one way, back for a short stretch
  (SHORT to LENGTH units: shorter is a node's rounding to whole units) by a
  little (TURN to BACK degrees), and on the first way again: a hollow or a
  bump. A drawn S (s, a tilde, a tail) bends the other way once, for longer
  or by more. checks.reversals reads the same in the Bold and the Bold Italic
  against their source, by whole samples; this one in every style.

On a glyph's own contours (a composite's bases are read themselves).
Candidates for the designer's eye; the lists tests/data/needles*.txt hold them
(tests/test_needles.py: a new one fails, a mended one's line goes;
update_test_data.py --needles): the needles of every style, the s of the
Regular and the Italic (`keys`; the bolds' have checks.wobbles).
"""

import argparse
import math
import sys
from pathlib import Path

import ufoLib2
from ufoLib2.objects import Glyph

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from glyph_lint import ink  # noqa: E402

REACH = 30  # units from the tip, along the outline
WIDTH = 4  # units
SHORT, LENGTH = 8, 60  # units
TURN, BACK = 2, 25  # degrees
CORNER = 8  # degrees: a node turning more ends the curve
STEP = 4  # units between samples


def _segments(contour):
    """[(points)] of a closed contour: 2 a line, 4 a cubic; lengthless ones left out"""
    pts = contour.points
    if len(pts) < 2 or pts[0].type == "move":
        return []
    ons = [i for i, p in enumerate(pts) if p.type]
    out = []
    for i, j in zip(ons, ons[1:] + [ons[0] + len(pts)]):
        seg = [(pts[k % len(pts)].x, pts[k % len(pts)].y) for k in range(i, j + 1)]
        if len(seg) in (2, 4) and any(p != seg[0] for p in seg):
            out.append(seg)
    return out


def _samples(seg):
    if len(seg) == 2:
        n = max(1, math.ceil(math.dist(*seg) / STEP))
        return [(seg[0][0] + (seg[1][0] - seg[0][0]) * k / n, seg[0][1] + (seg[1][1] - seg[0][1]) * k / n) for k in range(n)]
    n = max(4, math.ceil(sum(math.dist(a, b) for a, b in zip(seg, seg[1:])) / STEP))
    out = []
    for k in range(n):
        t = k / n
        u = 1 - t
        w = (u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t)
        out.append((sum(a * p[0] for a, p in zip(w, seg)), sum(a * p[1] for a, p in zip(w, seg))))
    return out


class _Contours:
    """a point pen passing on the contours, not the components"""

    def __init__(self, pen):
        self.beginPath, self.endPath, self.addPoint = pen.beginPath, pen.endPath, pen.addPoint

    def addComponent(self, *args, **kwargs):
        pass


def _walk(line, i, way, reach):
    """the point reach units along the closed polyline from its point i"""
    left, p = reach, line[i]
    for k in range(1, len(line)):
        q = line[(i + way * k) % len(line)]
        d = math.dist(p, q)
        if d >= left:
            return p[0] + (q[0] - p[0]) * left / d, p[1] + (q[1] - p[1]) * left / d
        left, p = left - d, q
    return p


def needles(font, glyph):
    """[(x, y, width)]: the tips, the width REACH units from each"""
    if not glyph.contours:
        return []
    out, own = [], Glyph(glyph.name)
    glyph.drawPoints(_Contours(own.getPointPen()))
    glyph = Glyph(glyph.name)
    ink(font, own).draw(glyph.getPen())
    for contour in glyph.contours:
        segs = _segments(contour)
        line, nodes = [], []
        for seg in segs:
            nodes.append(len(line))
            line += _samples(seg)
        around = sum(math.dist(a, b) for a, b in zip(line, line[1:] + line[:1]))
        if around < 4 * REACH:
            continue
        here = []
        for i in nodes:
            width = math.dist(_walk(line, i, 1, REACH), _walk(line, i, -1, REACH))
            if width < WIDTH:
                here.append((*line[i], width))
        # nodes of one tip: the narrowest stands for it
        for f in sorted(here, key=lambda f: f[2]):
            if all(math.dist(f[:2], o[:2]) > 2 * REACH for o in out):
                out.append(f)
    return out


def _lobes(contour):
    """per run between corners, its bends: [[turn in degrees, length, mid point]]"""
    segs = _segments(contour)
    if not segs:
        return []

    def turn(a, b):
        return math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))

    def ends(seg):
        ps = [p for k, p in enumerate(seg) if k == 0 or p != seg[k - 1]]
        return ((ps[1][0] - ps[0][0], ps[1][1] - ps[0][1]), (ps[-1][0] - ps[-2][0], ps[-1][1] - ps[-2][1]))

    n = len(segs)
    corner = [abs(turn(ends(segs[k - 1])[1], ends(segs[k])[0])) > CORNER for k in range(n)]
    starts = [k for k in range(n) if corner[k]]
    spans = ([(a, b) for a, b in zip(starts, starts[1:] + [starts[0] + n])] if starts else [(0, n)])
    out = []
    for a, b in spans:
        line = [p for k in range(a, b) for p in _samples(segs[k % n])] + [segs[(b - 1) % n][-1]]
        dirs = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(line, line[1:])]
        lobes = []
        for i, (d, e) in enumerate(zip(dirs, dirs[1:])):
            t = turn(d, e)
            if abs(t) < 1e-6:
                if lobes:
                    lobes[-1][1] += math.hypot(*e)
                continue
            if lobes and (lobes[-1][0] > 0) == (t > 0):
                lobes[-1][0] += t
                lobes[-1][1] += math.hypot(*e)
                lobes[-1][3] = i + 1
            else:
                lobes.append([t, math.hypot(*e), i + 1, i + 1])
        out.append([(t, length, line[(i + j) // 2]) for t, length, i, j in lobes])
    return out


def small_s(glyph):
    """[(x, y, degrees back, units)]"""
    out = []
    for contour in glyph.contours:
        for lobes in _lobes(contour):
            big = [f for f in lobes if abs(f[0]) >= TURN]
            for a, b, c in zip(big, big[1:], big[2:]):
                if (a[0] > 0) == (c[0] > 0) != (b[0] > 0) and SHORT <= b[1] <= LENGTH and abs(b[0]) <= BACK:
                    out.append((*b[2], abs(b[0]), b[1]))
    return out


def find(font, names=None):
    """{glyph: [(kind, "x,y", detail)]}"""
    found = {}
    for name in names or sorted(font.keys()):
        g = font[name]
        hits = [("needle", f"{x:.0f},{y:.0f}", f"{w:.1f} units wide at {REACH}") for x, y, w in needles(font, g)]
        hits += [("s", f"{x:.0f},{y:.0f}", f"{t:.1f} degrees back over {length:.0f} units") for x, y, t, length in small_s(g)]
        if hits:
            found[name] = hits
    return found


def keys(font, path):
    """{"glyph kind count": the finds, as text}, for the style's list"""
    generated = Path(path).stem.endswith(("-Bold", "-BoldItalic"))
    out = {}
    for name, hits in find(font).items():
        for kind in ("needle",) if generated else ("needle", "s"):
            mine = [f"{where} {detail}" for k, where, detail in hits if k == kind]
            if mine:
                out[f"{name} {kind} {len(mine)}"] = "; ".join(mine)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("glyphs", nargs="*")
    args = ap.parse_args()
    found = find(ufoLib2.Font.open(args.ufo), args.glyphs or None)
    for name, hits in found.items():
        for kind, where, detail in hits:
            print(f"{name:16} {kind:7} {where:12} {detail}")
    counts = {k: sum(h[0] == k for hits in found.values() for h in hits) for k in ("needle", "s")}
    print(f"{Path(args.ufo).name}: {len(found)} glyphs, {counts['needle']} needles, {counts['s']} s", file=sys.stderr)


if __name__ == "__main__":
    main()
