"""Regular ʒ and kin: the ball's joins to the inner curve made smooth (once, 2026-12-15).

The quality list's kinks where the ball meets the inner curve (Ʒ 5.9°,
ʒ 3.9° and 4.8°, the same on the mirrored ƹ, the small caps ʒ.sc ƹ.sc) and
Ʒ's 2.2° smooth. The glyphs are kept (reviewed; derive does not redraw
them, as scripts/ezh_point.py), so they are mended here in place. At each
node named both handles turn onto their bisector, lengths kept; a bisector
within 4° of vertical becomes vertical (the node is the curve's x-extreme).
On-curve points stay; handles move a few units.

    python scripts/ezh_ball_join.py [UFO] [--report]
"""

import math
import sys

import ufoLib2

NODES = {
    "uni01B7": [(336, -42), (506, 201)],
    "uni01B8": [(1024, -42), (854, 201)],
    "uni0292": [(427, -133), (385, -225)],
    "uni01B9": [(643, -133), (685, -225)],
    "uni0292.sc": [(381, 148), (258, -27)],
    "uni01B9.sc": [(586, 148), (709, -27)],
}


def kink(a, n, b):
    """Degrees between the in-handle a->n and the out-handle n->b."""
    t1 = math.atan2(n.y - a.y, n.x - a.x)
    t2 = math.atan2(b.y - n.y, b.x - n.x)
    return abs((math.degrees(t2 - t1) + 180) % 360 - 180)


def mend(a, n, b):
    la, lb = math.hypot(n.x - a.x, n.y - a.y), math.hypot(b.x - n.x, b.y - n.y)
    ux = (n.x - a.x) / la + (b.x - n.x) / lb
    uy = (n.y - a.y) / la + (b.y - n.y) / lb
    u = math.hypot(ux, uy)
    ux, uy = ux / u, uy / u
    if abs(ux) < math.sin(math.radians(4)):
        ux, uy = 0.0, math.copysign(1.0, uy)
    a.x, a.y = round(n.x - la * ux), round(n.y - la * uy)
    b.x, b.y = round(n.x + lb * ux), round(n.y + lb * uy)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    report = "--report" in sys.argv
    ufo = ufoLib2.Font.open(args[0] if args else "sources/MyiaDidot-Regular.ufo")
    for name, nodes in NODES.items():
        if name not in ufo:
            continue
        for c in ufo[name].contours:
            pts = c.points
            for i, n in enumerate(pts):
                if n.type is None or (n.x, n.y) not in nodes:
                    continue
                a, b = pts[i - 1], pts[(i + 1) % len(pts)]
                assert a.type is None and b.type is None, (name, n.x, n.y)
                before = kink(a, n, b)
                if not report:
                    mend(a, n, b)
                print(f"{name} {n.x},{n.y} {before:.1f} -> {kink(a, n, b):.1f} degrees")
    if not report:
        ufo.save()


if __name__ == "__main__":
    main()
