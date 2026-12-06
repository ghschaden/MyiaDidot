"""Keep a quarter's handles inside its two nodes' box (the Bold, phase 7's long tail, 2026-12-06).

A quarter is a curve from a node with a vertical tangent to one with a
horizontal tangent (or the other way round): a ball's side to its top, a
shoulder, a bowl's extreme to its foot. Its curve stays between its two
nodes only while each handle does: a handle that reaches past the other
node's coordinate makes the curve bulge past that node and turn back (a
loop where Ѵ's ball meets its arm, a notch at ƒ's lower ball, a lip at the
horn's shoulder, a beak at л.sc's foot).

The emboldening moves a quarter's two nodes apart unevenly (AX 90 across,
AY 8 up) and its handles with them, so a short quarter's handle can land
past the other node. The Regular has three such quarters in all
(fiveoldstyle, ˀ, ˁ, by 2-3 units); the Bold had 109 in 71 glyphs (up to
37 units), all of the emboldening: a family fault, mended here for the
style (CLAUDE.md, "Fix finished letters locally").

The mend shortens the handle along its own tangent to the box's edge, so
the node's tangent and its smoothness stay as they are; nothing else moves.
Runs as a finishing pass in the Bold after stem_handles (finalization.py),
over every glyph, derived ones and small caps included; drawn glyphs are put
back as saved afterwards (style_write).

    .venv/bin/python -I scripts/quarter_handles.py UFO [GLYPH ...]   the faults, unchanged
"""

import sys

import ufoLib2

# a quarter narrower or lower than this is a corner's rounding, not a curve
LEAST = 3


def _quarters(glyph):
    """(contour index, h1 index, h2 index, axis of h1, axis of h2, box) per
    quarter: h1 leaves the first node, h2 enters the second; an axis says
    which of the handle's coordinates is free along its tangent."""
    for ci, c in enumerate(glyph.contours):
        pts = c.points
        n = len(pts)
        for i, p in enumerate(pts):
            if p.type != "curve":
                continue
            p0, h1, h2 = pts[(i - 3) % n], pts[(i - 2) % n], pts[(i - 1) % n]
            if h1.type or h2.type or not p0.type:
                continue
            box = (min(p0.x, p.x), max(p0.x, p.x), min(p0.y, p.y), max(p0.y, p.y))
            if box[1] - box[0] < LEAST or box[3] - box[2] < LEAST:
                continue
            if h1.x == p0.x and h2.y == p.y:  # leaves vertical, arrives horizontal
                yield ci, (i - 2) % n, (i - 1) % n, "y", "x", box
            elif h1.y == p0.y and h2.x == p.x:  # leaves horizontal, arrives vertical
                yield ci, (i - 2) % n, (i - 1) % n, "x", "y", box


def _inside(value, axis, box):
    lo, hi = (box[0], box[1]) if axis == "x" else (box[2], box[3])
    return min(max(value, lo), hi)


def _moves(glyph):
    """(handle, axis, new value) for each handle outside its quarter's box.
    A handle the box would shrink onto its own node is left: it lies on the
    far side of that node, a turn the other way (an inflection, psi.sc's arm,
    л.sc's foot), not a quarter's overshoot; at length 0 the smooth node
    would become a corner."""
    for ci, a, b, ax_a, ax_b, box in list(_quarters(glyph)):
        pts = glyph.contours[ci].points
        n = len(pts)
        for m, own, axis in ((a, (a - 1) % n, ax_a), (b, (b + 1) % n, ax_b)):
            h = pts[m]
            v = getattr(h, axis)
            w = _inside(v, axis, box)
            if w != v and w != getattr(pts[own], axis):
                yield h, axis, w


def faults(glyph):
    """[(x, y, units past)] of the handles outside their quarter's box."""
    return [(h.x, h.y, abs(w - getattr(h, axis))) for h, axis, w in _moves(glyph)]


def fair(font, names=None):
    """font's glyphs (names, or all) with every quarter's handles moved
    into its box, in place; the names of those changed."""
    changed = []
    for name in names or sorted(font.keys()):
        moves = list(_moves(font[name]))
        for h, axis, w in moves:
            setattr(h, axis, w)
        if moves:
            changed.append(name)
    return changed


def finish(font):
    fair(font)


def main():
    import argparse

    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("ufo")
    ap.add_argument("glyphs", nargs="*")
    args = ap.parse_args()
    font = ufoLib2.Font.open(args.ufo)
    for name in args.glyphs or sorted(font.keys()):
        for x, y, past in faults(font[name]):
            print(f"{name:16} handle {x},{y}: {past} units past its quarter")


if __name__ == "__main__":
    sys.exit(main())
