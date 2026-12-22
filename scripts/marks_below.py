"""A mark below hung under the tail of a letter it would stand on.

    python scripts/marks_below.py UFO

ɻ̩ ɭ̩ ŋ̩ ɡ̥ (2026-12-22: ɻ̩'s syllabic mark, set at the baseline, looked like
a stem running past the hook): a Latin letter with a tail, whose syllabic or
voiceless mark (Bottom) or dot (DotBelow) would touch the tail, gets the
anchor RAISE above the tail's lowest point, in its place along the slant.
Where mark and tail stand side by side (ɳ̩ in the Regular) it stays.

Runs on the Regular as a step (tests/test_generated_current.STEPS) and on
every generated style in style_write.write, after the drawn glyphs are put
back: an anchor is no part of the drawing. An anchor carried over already low
is set again from the style's own tail, so a second run changes nothing.
"""

import math
import sys
import unicodedata
from pathlib import Path

import pathops
import ufoLib2
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

# above the tail's lowest point: the mark hangs 90 under it, against 150 under
# the baseline; the dot 20 lower
RAISE = {"Bottom": 60, "DotBelow": 40}
TOUCH = 400  # square units of overlap that count
TAIL = -80  # ink below this is a tail; an anchor below it was set here
MARKS = {"Bottom": (0x329, 0x325), "DotBelow": (0x323,)}
# font lib: the anchors set here where the letter had none ("uni0292 Bottom"),
# in the middle of its ink; a style made from this one centres them on its own
ADDED = "org.myiadidot.marksBelowAdded"


def latin(g):
    """A Latin letter of its own: no accented one (its base's anchors place
    its marks), no modifier letter."""
    c = chr(g.unicode) if g.unicode else ""
    return (bool(c) and g.width > 0 and "LATIN" in unicodedata.name(c, "")
            and unicodedata.category(c) in ("Lu", "Ll", "Lo") and not unicodedata.decomposition(c))


def path_of(font, name, dx=0, dy=0):
    path = pathops.Path()
    font[name].draw(TransformPen(path.getPen(glyphSet=font), (1, 0, 0, 1, dx, dy)))
    return path


def finish(font):
    """The letters whose anchors moved."""
    names = {g.unicode: g.name for g in font if g.unicode}
    slant = math.tan(math.radians(-(font.info.italicAngle or 0)))
    moved, tailed, added = [], set(), set(font.lib.get(ADDED, ()))
    for g in font:
        if not latin(g):
            continue
        pen = BoundsPen(font)
        g.draw(pen)
        if pen.bounds is None or pen.bounds[1] > TAIL:
            continue
        x0, y0, x1, y1 = pen.bounds
        ink = path_of(font, g.name)
        for anchor, marks in MARKS.items():
            at = next((a for a in g.anchors if a.name == anchor), None)
            # set here before, or added in the style this one is made from (a
            # drawn glyph put back without it: the Italic's ƒ)
            touches = at.y < TAIL if at else f"{g.name} {anchor}" in added
            for mark in (names[c] for c in marks if c in names):
                own = next((a for a in font[mark].anchors if a.name == "_" + anchor), None)
                if touches or own is None:
                    continue
                # without an anchor the mark stands where its zero width puts it
                dx, dy = (at.x - own.x, at.y - own.y) if at else (g.width, 0)
                touches = abs(pathops.op(ink, path_of(font, mark, dx, dy), pathops.PathOp.INTERSECTION).area) > TOUCH
            if not touches:
                continue
            tailed.add(g.name)
            y = round(y0) + RAISE[anchor]
            if at is None:
                added.add(f"{g.name} {anchor}")
            own_place = f"{g.name} {anchor}" not in added
            foot = at.x - at.y * slant if own_place else (x0 + x1) / 2 - (y0 + y1) / 2 * slant
            place = (round(foot + y * slant), y)
            if at is None:
                g.appendAnchor({"name": anchor, "x": place[0], "y": place[1]})
            elif (at.x, at.y) == place:
                continue
            else:
                at.x, at.y = place
            moved.append(g.name)
    # an accented letter's anchors are its base's (composites.py --carry-anchors)
    for g in font:
        base = font[g.components[0].baseGlyph] if g.components else None
        if base is None or base.name not in tailed:
            continue
        dx, dy = g.components[0].transformation[4:]
        for a in g.anchors:
            of = next((b for b in base.anchors if b.name == a.name), None)
            if a.name in MARKS and of and (a.x, a.y) != (of.x + dx, of.y + dy):
                a.x, a.y = of.x + dx, of.y + dy
                moved.append(g.name)
    if added:
        font.lib[ADDED] = sorted(added)
    return sorted(set(moved))


def main():
    font = ufoLib2.Font.open(sys.argv[1])
    moved = finish(font)
    if moved:
        font.save()
    print(f"{Path(sys.argv[1]).name}: marks below moved on {len(moved)} letters")


if __name__ == "__main__":
    main()
