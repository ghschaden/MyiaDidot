"""The bolds' signs in the shape of their lighter style's.

make_bold widens every glyph (KX) in the unslanted frame. A sign that stands
upright in the Italic too (| ■ ↑ the letter in ©) so came out leaning back
0.7 degrees in the Bold Italic; and a disc, a ring or a square came out wider
than high in both bolds (• 1.23 and 1.29 to 1). The designer, 2026-12-27
(proofs/2026-12/glyph-mends-trial-2026-12-27.pdf): set upright, set even.
"""

import math

import finalization

# signs that stand upright in the Italic, all their contours
UPRIGHT = (".notdef", "bar", "braceleft", "braceright", "brokenbar", "copyright", "registered", "uni207A", "uni208A",
           "uni2191", "uni2193", "uni2195", "uni23D7", "uni23D8", "uni23D9", "uni24B9", "uni24D0", "uni25A0", "uni25A1",
           "uni25AA", "uni25AB", "uni25B6", "uni25B7", "uni25B8", "uni25B9", "uni25C0", "uni25C1", "uni25C2", "uni25C3",
           "uni2E0B", "uni300C", "uni300D", "uni301A", "uni301B", "uniA71B", "uniA71C")
# discs, rings and squares; of some only a part: "dot" the small one, "ring" the wide one
EVEN = {"bullet": "all", "uni25CF": "all", "uni25A0": "all", "uni25AA": "all", "uni25A1": "all", "uni25AB": "all",
        "uni25CB": "all", "uni2297": "all", "uni0298": "dot", "registered": "ring"}
LONG = 90  # an edge whose lean counts, at least so high


def _box(contours):
    b = [c.getBounds() for c in contours]
    return min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)


def lean(glyph):
    """the lean of the glyph's long near-upright straight edges, in degrees
    (left negative), weighed by their height"""
    edges = []
    for contour in glyph.contours:
        points = list(contour.points)
        for a, b in zip(points, points[1:] + points[:1], strict=True):
            dx, dy = (b.x - a.x, b.y - a.y) if b.y > a.y else (a.x - b.x, a.y - b.y)
            if b.type == "line" and dy >= LONG and abs(dx) < 0.2 * dy:
                edges.append((dy, math.degrees(math.atan2(dx, dy))))
    return sum(h * t for h, t in edges) / sum(h for h, _ in edges) if edges else 0


def set_upright(glyph):
    k = math.tan(math.radians(-lean(glyph)))
    _, low, _, high = _box(glyph.contours)
    for contour in glyph.contours:
        for p in contour.points:
            p.x = round(p.x + k * (p.y - (low + high) / 2))


def set_even(contours):
    x0, y0, x1, y1 = _box(contours)
    k = (y1 - y0) / (x1 - x0)
    if abs(k - 1) < 0.02:
        return
    for contour in contours:
        for p in contour.points:
            p.x = round((x0 + x1) / 2 + (p.x - (x0 + x1) / 2) * k)


def finish(font):
    if font.info.styleName == "Bold Italic":
        for name in UPRIGHT:
            if not finalization.absent(font, name) and abs(lean(font[name])) > 0.15:
                set_upright(font[name])
    for name, part in EVEN.items():
        if finalization.absent(font, name) or not font[name].contours:
            continue
        contours = list(font[name].contours)
        if part != "all":
            wide = [c for c in contours if _box([c])[2] - _box([c])[0] > 700]
            contours = wide if part == "ring" else [c for c in contours if _box([c])[2] - _box([c])[0] < 400]
        if contours:
            set_even(contours)
