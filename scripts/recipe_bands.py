"""Recipe bands that read their base (2026-11-27; TODO.md, "Recipes that read
their bases, family by family").

A recipe's band (derive.build's third element) copied its base's numbers: a
stem's centre and width, where a curl starts, cut boxes on the stem's edges.
When the base moved the copies went stale silently (step C: ɮ ɭ ʈ ƃ, found
only by a sweep, 2026-11-26). A band here is a callable

    band(up, source, name) -> the band derive.build takes

called by make_bold.rederive and scripts/only_glyph.py, `up` the style in
the recipes' upright frame, `source` the style it is generated from, `name`
the glyph's name. Every number that belongs to the base is measured in `up`
(derive.stems_at), as make_bold.lezh_band does; what is the family's (a
depth, the style's curl) is one constant.

Tail: a base's stem or leg run on below a cut and curled through 170 degrees
into a ball, right (ccw) for the retroflex tails (ɖ ɭ ɳ ʈ ɻ Ɽ Ʈ ɽ.sc ʈ.sc),
left (cw) for the Cyrillic descenders. Used by the Bold Italic
(data_bold_italic) and the Italic (data_italic, made in
make_italic.derive_stage; its radii its own per size, not scaled from a
reference). Family rule: the ball as heavy as the
tail's stroke (half of it as a radius), the depth the source glyph's (the
Bold Italic keeps the Italic's, as the Bold the Regular's: the designer,
2026-11-26, option A).
"""

import math
from dataclasses import dataclass
from functools import partial

BIG = 10000

# a style's reference curl at its stroke: radii and hairline scale with the
# stem, the ball (a radius) is `ball` of the stroke. The Bold Italic's is
# Ʈ's: 195/170 on a stroke of 290, hairline 60, ball half the stroke
BOLD_ITALIC_CURL = {"stroke": 290, "r": (195, 170), "th": 60, "ball": 0.5}
# a measured stem's width against o's stem: outside it, the band picked the
# wrong run (a hairline, a serif, two stems merged)
STEM_RANGE = (0.6, 1.4)
# where a leaning leg's slope is read (Tail's lean "leg"): this far above stem_y
LEG_RISE = 80


def rel(v, x):
    """a cut box's x counted from the stem's centre x (+-BIG: open)"""
    return v if abs(v) >= BIG else x + v


@dataclass(frozen=True)
class Tail:
    """the stem of `base` measured at `stem_y` (its `pick`th ink run in the
    upright frame, where it runs straight, not at a serif's bracket); a line
    from `top` down to where the curl must start for the tail to reach its
    depth, as wide as the stem; the curl `ref` scaled to the stem, or its own
    radii `r`, hairline `th`, ball `ball`. `cuts` are derive.attach's boxes
    (x0, y0, x1, y1), each x within +-BIG counted from the stem's centre.

    The ring's lowest point lies b + t_h / 2 below the curl's start (b its
    vertical radius, t_h the hairline across), for either turn: the curl
    starts at -(depth - b - t_h / 2), rounded away from zero; or at `start`
    (the Italic's tails all start at -150, their depths following from their
    radii)."""

    base: str
    stem_y: float
    top: float
    cuts: tuple
    pick: int = 0  # which ink run at stem_y, left to right (n d ɹ: 1, the leg, not the exit hairline)
    frame: str = "x"
    ref: dict | None = None  # the style's curl (None: BOLD_ITALIC_CURL)
    r: tuple | None = None  # radii of its own, not ref's scaled
    th: float | None = None  # a hairline of its own
    ball: float | None = None  # a ball of its own (a radius)
    depth: float | None = None  # the family's depth; None: the source glyph's
    start: float | None = None  # where the curl starts, in place of a depth (the Italic: -150)
    turn: str = "ccw"  # ccw: curling right (retroflex); cw: left (descenders)
    # the descenders' (2026-11-29, family 2): a leg that leans runs on
    # leaning, `lean` units right from `top` to the curl's start, through
    # the stem's centre at stem_y; the curl heading `dir` through `sweep`;
    # the line run `run_on` past the curl's start along itself ("auto":
    # 12, none when it heads as the curl does; data_italic.descender's
    # rule); the ball `ball_of` of the stroke, at least `ball_min`; the
    # ball on the curl's parametric angle when `normal` is False
    lean: float | str = 0  # "leg": the leg's own slope, read LEG_RISE above stem_y, carried on
    dir: float | str = 270  # "line": the line's own heading (the curl starts as the line runs)
    sweep: float = 170
    run_on: float | str = 0
    ball_of: float | None = None
    ball_min: float = 0
    normal: bool | None = None
    lead: float | None = None  # derive.curl's lead (degrees the ring starts back inside the line)

    def stem(self, up):
        """the stem's centre and width; refused when the run picked is no
        stem (2026-11-27: the draft's pick -1 took n's exit hairline, 63
        units, for its leg)"""
        import derive

        runs = derive.stems_at(up, self.base, self.stem_y)
        x0, x1 = runs[self.pick]
        o = derive.strokes(up, "o")[1]
        if not STEM_RANGE[0] * o <= x1 - x0 <= STEM_RANGE[1] * o:
            raise ValueError(f"Tail on {self.base}: the run picked at y {self.stem_y} ({self.pick} of "
                             f"{[(round(a), round(b)) for a, b in runs]}) is {x1 - x0:.0f} wide, o's stem {o:.0f}")
        return (x0 + x1) / 2, x1 - x0

    def curl(self, w):
        ref = self.ref or BOLD_ITALIC_CURL
        r = self.r or tuple(round(v * w / ref["stroke"]) for v in ref["r"])
        th = self.th or round(ref["th"] * w / ref["stroke"])
        ball = self.ball or max(self.ball_min, round(w * (self.ball_of or ref["ball"])))
        return r, th, ball

    def depth_of(self, source, name):
        if self.depth is not None:
            return self.depth
        from fontTools.pens.boundsPen import BoundsPen

        pen = BoundsPen(source)
        source[name].draw(pen)
        return -pen.bounds[1]

    def __call__(self, up, source, name):
        import derive

        stems, hairs = up.lib.get(derive.STROKE_KEY, (1, 1))
        x, w = self.stem(up)
        w /= stems  # (derive.attach draws it at stems times this)
        x, w = round(x * 2) / 2, round(w * 2) / 2  # (the recipes' half units)
        r, th, ball = self.curl(w)
        drawn_th = th * (stems if th >= 100 else hairs)  # (as derive.attach scales it)
        if self.start is not None:
            y = self.start
        else:
            y = -math.ceil(round(self.depth_of(source, name)) - r[1] - drawn_th / 2)
        boxes = [(rel(x0, x), y0, rel(x1, x), y1) for x0, y0, x1, y1 in self.cuts]
        lean = self.lean
        if lean == "leg":  # the leg's centre LEG_RISE higher: its slope, on to the curl
            x_hi = sum(min(derive.stems_at(up, self.base, self.stem_y + LEG_RISE),
                           key=lambda r: abs(r[0] + r[1] - 2 * x))) / 2
            lean = round((x - x_hi) / LEG_RISE * (self.top - y) * 2) / 2
        # the line through (x, stem_y), lean units right from top to y
        x_top = round((x - lean * (self.top - self.stem_y) / (self.top - y)) * 2) / 2
        x_end = x_top + lean
        dx, dy = x_end - x_top, y - self.top
        heading = math.degrees(math.atan2(dy, dx)) % 360
        d = round(heading, 1) if self.dir == "line" else self.dir
        on = self.run_on
        if on == "auto":
            on = 0 if abs(heading - d) < 0.5 else 12
        n = math.hypot(dx, dy)
        foot = (x_end + dx / n * on, y + dy / n * on) if on else (x_end, y)
        curl = {"at": ("pt", x_end, y, w), "dir": d, "turn": self.turn, "r": r,
                "sweep": self.sweep, "ball": ball, "t": (w, th)}
        if self.normal is not None:
            curl["normal"] = self.normal
        if self.lead is not None:
            curl["lead"] = self.lead
        pieces = [("line", ((x_top, self.top), foot, w), (0, 0), (1, 1, 0, 0)),
                  ("curl", curl, (0, 0), (1, 1, 0, 0))]
        if lean:
            # a leaning line's top is square to it, tilted: under a level cut
            # it left a wedge of white at its low corner (җ, 2026-11-29). A
            # piece on the line's own edges with a level top fills it
            hw = w * (stems if w >= 100 else hairs) / 2 * n / abs(dy)  # (half the line's width across, as attach draws it)
            h = 2 * hw * abs(dx) / abs(dy) + 2
            cx = x_top + dx * h / abs(dy)  # (the centre h lower)
            pieces.append(("poly", [(x_top - hw, self.top), (x_top + hw, self.top),
                                    (cx + hw, self.top - h), (cx - hw, self.top - h)], (0, 0), (1, 1, 0, 0)))
        return (self.frame, boxes, pieces)


@dataclass(frozen=True)
class Graft:
    """Family 3 (2026-11-30): a stem of another glyph set onto a base's
    stem below a cut, its centre on the base's, scaled across to the base
    stem's width (`scale` "stem") or by a given factor: ȷ's descender on
    ɦ's leg (ɧ), ɥ's on ɯ's last stem (ɰ). The recipes copied both stems'
    centres and widths; ɦ and ɥ moved with h in phase 6's step B
    (2026-11-17) and the copies went stale (ɧ's descender 34 left of the
    leg, ɰ's 11-28 wider than its stem).

    The base's stem is its `pick`th ink run at `y` (where the piece joins:
    the cut), the piece's its `piece_pick`th at `piece_y` (where its stem
    runs straight). The piece is kept below `clip` (above it when
    `above`: l's ascender on ɹ's stem, ɺ), and right of its stem's left
    edge when `edge` (ɥ's bowl cut away). `scale` "trim": the piece at its
    own size, its stem's left edge on the base's at the cut and its right
    edge cut to the base stem's width (ɺ: l's serif and bracket on the
    left kept whole, its stem thinned to ɹ's). `cuts` are
    derive.attach's boxes, each x within +-BIG counted from the base
    stem's centre, as Tail's; `advance`, if given, counted from it too.
    `taper`, (y0, near, y_ink, side): derive's taper piece run from the
    leg into the descender, its stroke read at y_ink on the base stem's
    centre (ɧ)."""

    base: str
    piece: str
    y: float
    piece_y: float
    clip: float
    cuts: tuple
    pick: int = 0
    piece_pick: int = 0
    edge: bool = False
    scale: float | str = "stem"
    taper: tuple | None = None
    advance: float | None = None
    above: bool = False
    frame: str = "x"

    def stem(self, up, name, y, pick):
        """centre and width of the run picked, in the recipes' half units;
        refused when it is no stem (as Tail's)"""
        import derive

        runs = derive.stems_at(up, name, y)
        x0, x1 = runs[pick]
        o = derive.strokes(up, "o")[1]
        if not STEM_RANGE[0] * o <= x1 - x0 <= STEM_RANGE[1] * o:
            raise ValueError(f"Graft {self.piece} on {self.base}: the run picked in {name} at y {y} ({pick} of "
                             f"{[(round(a), round(b)) for a, b in runs]}) is {x1 - x0:.0f} wide, o's stem {o:.0f}")
        return round(x0 + x1) / 2, round((x1 - x0) * 2) / 2

    def __call__(self, up, source, name):
        cb, wb = self.stem(up, self.base, self.y, self.pick)
        cp, wp = self.stem(up, self.piece, self.piece_y, self.piece_pick)
        boxes = [(rel(x0, cb), y0, rel(x1, cb), y1) for x0, y0, x1, y1 in self.cuts]
        x0 = cp - wp / 2 if self.edge else -BIG
        x1 = BIG
        if self.scale == "trim":
            sx, x1 = 1, cp - wp / 2 + wb
            cp, cb = cp - wp / 2, cb - wb / 2  # (placed by the left edges)
        else:
            sx = wb / wp if self.scale == "stem" else self.scale
        clip = (x0, self.clip, x1, BIG) if self.above else (x0, -BIG, x1, self.clip)
        pieces = [(self.piece, clip, (cp, self.y), (sx, 1, cb, self.y))]
        if self.taper:
            y0, near, y_ink, side = self.taper
            pieces.append(("taper", (y0, near, ("ink", y_ink, cb), side), (0, 0), (1, 1, 0, 0)))
        band = (self.frame, boxes, pieces)
        return (*band, round(cb + self.advance)) if self.advance is not None else band


@dataclass(frozen=True)
class Lezh:
    """ɮ (family 3, 2026-11-30): l's stem read where it runs straight (`y`),
    its edges the stem below the foot's cut and the box clearing l's exit
    stroke; ʒ, its entry stroke cut, `back` left of the stem's right edge,
    its top bar run on to the stem; two lines fill the notch where ʒ's
    diagonal meets its bowl (ʒ's own coordinates, moved with it). The
    copied stem edges went stale when step C reweighted l (2026-11-26).
    2026-12-08 (the Italic's and Bold Italic's bar looked strange): the box
    filling the bar is ʒ's own bar's height (721 to 884, it was 720 to 880,
    a dent in each edge where the wave took over) and runs to where the
    wave's top is level (92: its peak); the wave's flag (its underside dipped 11 below the
    box) is cut at 330 above 640, so the bar's edges run flat into the wave."""

    back: float
    base: str = "l"
    piece: str = "uni0292"
    y: float = 400

    def __call__(self, up, source, name):
        import derive

        x0, x1 = (round(v) for v in derive.stems_at(up, self.base, self.y)[0])
        dx = x1 - self.back
        line = lambda p0, p1, t: ("line", (p0, p1, t), (0, 0), (1, 1, 0, 0))  # noqa: E731
        return ("x", [(-BIG, -BIG, BIG, 250), (x1, -BIG, BIG, 600)],  # l's exit stroke too
                [("rect", (x0, 0, x1, 260), (0, 0), (1, 1, 0, 0)),
                 (self.piece, (250, 0, BIG, 640), (0, 0), (1, 1, dx, 0)),
                 (self.piece, (330, 640, BIG, BIG), (0, 0), (1, 1, dx, 0)),
                 (self.piece, (-BIG, -BIG, BIG, 0), (0, 0), (1, 1, dx, 0)),
                 ("rect", (280, 721, 250 + dx + 92, 884), (0, 0), (1, 1, 0, 0)),
                 line((393 + dx, 307), (452 + dx, 300), 14),
                 line((390 + dx, 300), (430 + dx, 300), 10)],
                950 + dx)


@dataclass(frozen=True)
class Twice:
    """ǁ (family 3, 2026-11-30): `piece` set again `gap` right of itself,
    its width read (the click bar is weighed against l in make_italic)."""

    gap: float
    piece: str = "_clickbar"
    y: float = 500

    def __call__(self, up, source, name):
        import derive

        x0, x1 = derive.stems_at(up, self.piece, self.y)[0]
        return ("x", [(-BIG, -BIG, BIG, 0)],
                [(self.piece, (-BIG, 0, BIG, BIG), (0, 0), (1, 1, round(x1 - x0) + self.gap, 0))])


@dataclass(frozen=True)
class Run:
    """Family 4 (2026-11-30): a base's stem run on past a cut with a box or
    a polygon, and what hangs on it (a curl, a serif, a bar): p's up into
    ƥ's hook, b's ascender into ƃ's bar, B's and F's down into Ꞵ's serif
    and Ƒ's hook, J's into Ʝ's loop, ɟ's up into ʄ's. The recipes copied
    the stem's edges; when the base moved they went stale (Ꞵ's run-on 13
    out of B's stem at the cut, Ʝ's 17 left of J's).

    The stem is the base's `pick`th ink run at `y` (where it runs straight,
    at or near the cut), its edges l, r rounded to units; `make(l, r, t)`
    returns derive.attach's (cuts, pieces) or (cuts, pieces, advance) with
    every x the stem's own counted from l, r or their middle, t the stem's
    width as a curl's stroke (derive.attach draws a stroke of 100 and up
    at the style's stems times it; boxes and polygons as written)."""

    base: str
    y: float
    make: object
    pick: int = 0
    frame: str = "x"

    def edges(self, up):
        """the stem's edges; refused when the run picked is no stem"""
        import derive

        runs = derive.stems_at(up, self.base, self.y)
        x0, x1 = runs[self.pick]
        o = derive.strokes(up, "o")[1]
        if not STEM_RANGE[0] * o <= x1 - x0 <= STEM_RANGE[1] * o:
            raise ValueError(f"Run on {self.base}: the run picked at y {self.y} ({self.pick} of "
                             f"{[(round(a), round(b)) for a, b in runs]}) is {x1 - x0:.0f} wide, o's stem {o:.0f}")
        return round(x0), round(x1)

    def __call__(self, up, source, name):
        import derive

        stems = up.lib.get(derive.STROKE_KEY, (1, 1))[0]
        l, r = self.edges(up)
        return (self.frame, *self.make(l, r, round((r - l) / stems * 2) / 2))


@dataclass(frozen=True)
class RunOn:
    """A stroke's square end run on `length` units along the stroke (the
    designer, 2026-11-30: the Bold Italic's ʝ.sc, its tail emboldened from
    the Italic's draft, stood 10 units past the widened stem). The end is
    `base`'s rightmost straight segment wholly below `below` (the tail's
    square end, read in the recipes' frame); each of the stroke's two
    edges is continued along its own tangent where it meets the end (run
    on square to the end, the edges broke by 6 degrees: the end is not
    quite square to the stroke)."""

    base: str
    below: float
    length: float
    frame: str = "x"

    def end(self, up):
        """the end's two points and the directions their edges arrive in"""
        import math

        ends = []
        for c in up[self.base].contours:
            pts = list(c.points)
            n = len(pts)
            for i, p in enumerate(pts):
                q = pts[(i + 1) % n]
                if p.type is not None and q.type == "line" and max(p.y, q.y) < self.below:
                    ends.append(((p.x + q.x) / 2, pts[i - 1], p, q, pts[(i + 2) % n]))
        if not ends:
            raise ValueError(f"RunOn on {self.base}: no straight segment below {self.below}")
        _, before, a, b, after = max(ends, key=lambda e: e[0])

        def unit(frm, to):
            d = math.hypot(to.x - frm.x, to.y - frm.y)
            return (to.x - frm.x) / d, (to.y - frm.y) / d

        return (a.x, a.y), (b.x, b.y), unit(before, a), unit(after, b)

    def __call__(self, up, source, name):
        a, b, ua, ub = self.end(up)
        far_a = (round(a[0] + ua[0] * self.length, 1), round(a[1] + ua[1] * self.length, 1))
        far_b = (round(b[0] + ub[0] * self.length, 1), round(b[1] + ub[1] * self.length, 1))
        return (self.frame, [], [("poly", [a, b, far_b, far_a], (0, 0), (1, 1, 0, 0))])


@dataclass(frozen=True)
class Stroke:
    """Family 5 (2026-11-30): a hook on a terminal, an arm or a bar: a line
    run on from the base's stroke into a curl. The stroke is the base's
    `pick`th ink run at `at` (a height; with `across`, an x, the run read
    upward: a bar, c's top hairline); with `at2`, a second height, the
    stroke read there too (an arm that leans). `make(l, r, t)` (or
    `make(l, r, l2, r2, t)`, the edges to 0.1) returns derive.attach's (cuts, pieces) with
    every number of the base's counted from its edges l, r, t the stroke's
    width as derive.attach takes a line's (a hairline under 100: drawn at
    the style's hairlines times it). The recipes copied the terminals' and
    arms' positions; Ɲ's and Ⱳ's went stale when N and W moved in phase
    6's step B (2026-11-17), Ⱳ's width too when the Italic's recipes were
    scaled (make_italic.recipe_scale). Family 6 (2026-12-01): a capital's
    stem curling over at its top (Ɓ Ɗ Ƥ Ɦ, the Bold Italic's ɦ.sc), `make`
    returning derive.curl's (cuts, arguments); the Italic's ring had stood
    23 units left of B's stem and 14 narrower (copied before step C)."""

    base: str
    at: float
    make: object
    pick: int = -1
    across: bool = False
    at2: float | None = None
    frame: str = "c"

    def run(self, up, at):
        import derive

        runs = (derive.vertical_runs if self.across else derive.stems_at)(up, self.base, at)
        x0, x1 = runs[self.pick]
        o = derive.strokes(up, "o")
        if not 0.5 * o[2] <= x1 - x0 <= 1.4 * o[1]:
            raise ValueError(f"Stroke on {self.base}: the run picked at {at} ({self.pick} of "
                             f"{[(round(a), round(b)) for a, b in runs]}) is {x1 - x0:.0f} wide")
        return round(x0, 1), round(x1, 1)  # (the recipe rounds what it places: a centre of edges rounded first went half a unit off)

    def __call__(self, up, source, name):
        import derive

        stems, hairs = up.lib.get(derive.STROKE_KEY, (1, 1))
        l, r = self.run(up, self.at)
        w = round(r) - round(l)
        t = round(w / (stems if w / stems >= 100 else hairs) * 2) / 2
        if self.at2 is None:
            return (self.frame, *self.make(l, r, t))
        return (self.frame, *self.make(l, r, *self.run(up, self.at2), t))


@dataclass(frozen=True)
class Lines:
    """Family 8 (2026-12-01): the currency signs' straight strokes (derive's
    "lines": ₮ ₸ ₵ ₲ ₡ ₩ ₫ ₿) placed on what they cross. `reads` are the
    base's x edges, each (y, pick, edge): the `pick`th ink run at height y,
    its left (0) or right (1) edge; y None: the base's ink bounds. `make(*xs)`
    returns derive's lines band (t, items) with every number of the base's
    counted from those edges. The recipes copied a stem's centre or a
    letter's extent: the italics' ₮ bars stood 16 and 25 left of T's stem
    when it moved, ₵ and ₲ drifted 24 apart in the Bold Italic."""

    base: str
    reads: tuple
    make: object
    frame: str = "c"

    def edge(self, up, y, pick, edge):
        import derive

        if y is None:
            b = up[self.base].getBounds(up)
            return round((b.xMin, b.xMax)[edge], 1)
        runs = derive.stems_at(up, self.base, y)
        if not runs:
            raise ValueError(f"Lines on {self.base}: no ink at {y}")
        return round(runs[pick][edge], 1)

    def __call__(self, up, source, name):
        return (self.frame, *self.make(*(self.edge(up, *r) for r in self.reads)))


def didot_retroflex_poly(l, r, y_top, y_base, depth, sx=0.80, bold=False):
    """Smooth Didot teardrop retroflex hook polygon (same contour geometry as
    data_italic.retroflex_didot_italic / data_bold_italic.retroflex_taper_bi),
    straight down from y_top, thinning continuously to y_base - depth."""
    sy = depth / 420.0
    if bold:
        x_bot = round(r + 87 * sx, 1)
        x_h1 = round(l + (x_bot - l) * 0.50, 1)
        return [
            (l, y_top),
            (r, y_top),
            (r, round(y_base - 115 * sy, 1)),
            ((r, round(y_base - 265 * sy, 1)), (r, round(y_base - 366 * sy, 1)), (round(r + 69 * sx, 1), round(y_base - 366 * sy, 1))),
            ((round(r + 136 * sx, 1), round(y_base - 366 * sy, 1)), (round(r + 162 * sx, 1), round(y_base - 330 * sy, 1)), (round(r + 162 * sx, 1), round(y_base - 283 * sy, 1))),
            ((round(r + 162 * sx, 1), round(y_base - 264 * sy, 1)), (round(r + 159 * sx, 1), round(y_base - 240 * sy, 1)), (round(r + 149 * sx, 1), round(y_base - 203 * sy, 1))),
            ((round(r + 139 * sx, 1), round(y_base - 166 * sy, 1)), (round(r + 137 * sx, 1), round(y_base - 148 * sy, 1)), (round(r + 137 * sx, 1), round(y_base - 130 * sy, 1))),
            ((round(r + 137 * sx, 1), round(y_base - 72 * sy, 1)), (round(r + 180 * sx, 1), round(y_base - 46 * sy, 1)), (round(r + 236 * sx, 1), round(y_base - 46 * sy, 1))),
            ((round(r + 305 * sx, 1), round(y_base - 46 * sy, 1)), (round(r + 366 * sx, 1), round(y_base - 90 * sy, 1)), (round(r + 366 * sx, 1), round(y_base - 188 * sy, 1))),
            ((round(r + 366 * sx, 1), round(y_base - 329 * sy, 1)), (round(r + 195 * sx, 1), round(y_base - depth, 1)), (x_bot, round(y_base - depth, 1))),
            ((x_h1, round(y_base - depth, 1)), (l, round(y_base - 242 * sy, 1)), (l, round(y_base + 56 * sy, 1))),
        ]
    x_bot = round(r + 127 * sx, 1)
    x_h1 = round(l + (x_bot - l) * 0.40, 1)
    # the flag's node: whole and equal offsets to its two handles, so the grid turns neither
    fx, fy = round(r + 186 * sx, 1), round(y_base - 208 * sy, 1)
    hx, hy = round(5 * sx), round(21.5 * sy)
    return [
        (l, y_top),
        (r, y_top),
        (r, round(y_base - 119 * sy, 1)),
        ((r, round(y_base - 268 * sy, 1)), (round(r + 20 * sx, 1), round(y_base - 374 * sy, 1)), (round(r + 110 * sx, 1), round(y_base - 374 * sy, 1))),
        ((round(r + 172 * sx, 1), round(y_base - 374 * sy, 1)), (round(r + 196 * sx, 1), round(y_base - 333 * sy, 1)), (round(r + 196 * sx, 1), round(y_base - 279 * sy, 1))),
        ((round(r + 196 * sx, 1), round(y_base - 262 * sy, 1)), (round(fx + hx, 1), round(fy - hy, 1)), (fx, fy)),
        ((round(fx - hx, 1), round(fy + hy, 1)), (round(r + 177 * sx, 1), round(y_base - 160 * sy, 1)), (round(r + 177 * sx, 1), round(y_base - 144 * sy, 1))),
        ((round(r + 177 * sx, 1), round(y_base - 92 * sy, 1)), (round(r + 210 * sx, 1), round(y_base - 69 * sy, 1)), (round(r + 253 * sx, 1), round(y_base - 69 * sy, 1))),
        ((round(r + 305 * sx, 1), round(y_base - 69 * sy, 1)), (round(r + 352 * sx, 1), round(y_base - 108 * sy, 1)), (round(r + 352 * sx, 1), round(y_base - 195 * sy, 1))),
        ((round(r + 352 * sx, 1), round(y_base - 332 * sy, 1)), (round(r + 245 * sx, 1), round(y_base - depth, 1)), (x_bot, round(y_base - depth, 1))),
        ((x_h1, round(y_base - depth, 1)), (l, round(y_base - 246 * sy, 1)), (l, round(y_base + 48 * sy, 1))),
    ]


def _under_fillet(x, under, l, cy, t):
    """A tilted curl's (rise) underside made again: from the exit stroke's
    underside at x (under: its y and slope) along it, down into the hook
    stem's left edge l at the ring's end cy, upright. The tilted ring's
    inner ellipse (as narrow as the stem is wide against the radius) dipped
    under the stroke there in a tooth (the Bold Italic's 𝼓 𝼕 𝼚, 2026-12-20).
    Pieces: what lies below the curve cleared, above it filled. under may
    name its own start (x, y, slope) back along the stroke, past the base's
    last node there (at x itself the cut left that node a stub away).
    """
    if len(under) == 3:
        x, yb, sb = under
    else:
        yb, sb = under
    h = (l - x) * 0.5
    fillet = ((round(x + h, 1), round(yb + sb * h, 1)), (l, round(cy + (yb - cy) * 0.5, 1)), (l, round(cy, 1)))
    top = round(yb + t * 0.5, 1)
    return [
        ("clear", [(x, round(yb, 1)), fillet, (l, round(cy - 300, 1)), (x, round(cy - 300, 1))], (0, 0), (1, 1, 0, 0)),
        ("poly", [(x, round(yb, 1)), fillet, (round(l + 5, 1), round(cy, 1)),
                  (round(l + 5, 1), top), (x, top)], (0, 0), (1, 1, 0, 0)),
    ]


def retroflex_tail(x, y, t, side, w_stem=140, rx_in=120, ry_in=90, y_bot=-420,
                   hook_depth=260, sx=0.80, bold=False, cuts=(), width=None,
                   ball=None, lead=3, raw=False, rise=0, under=None):
    """Retroflex tail (2026-12-18): a 90° turn down from the base's hairline
    (x, y, thickness t) to the right (cw) or left (ccw) into an upright stem of
    width w_stem, ending in didot_retroflex_poly (no curl ball-to-ring tooth).
    raw: the curl at t as measured (no style stroke scale, the Italic's);
    rise: degrees the curl leaves upwards, along a rising exit stroke (right
    side only; t then is the stroke's width across it); under: the stroke's
    underside at x (y, slope), for the fillet that replaces the tilted
    ring's underside (_under_fillet)."""
    k = math.radians(rise)
    d_in, t_in, out = (rise, "cw", 1 + math.sin(k)) if side == "right" else (180, "ccw", -1)
    # the stem's edges on the grid, its top 1 unit into the turn: as palatal_tail's
    edge = x + rx_in * out - w_stem / 2
    rx_in += (round(edge) - edge) / out
    xs = x + rx_in * out
    y_stem_top = round(y - ry_in * math.cos(k) + 1, 1)
    y_base = y_bot + hook_depth
    pad = (56 if bold else 48) * (hook_depth / 420.0)
    if y_base + pad > y_stem_top - 4:
        y_base = round(y_stem_top - 4 - pad, 1)
        hook_depth = max(120.0, y_base - y_bot)
    l, r = round(xs - w_stem / 2, 1), round(xs + w_stem / 2, 1)
    pieces = [
        ("curl", {"at": ("pt", x, y, t), "dir": d_in, "turn": t_in,
                  "r": (rx_in, ry_in), "sweep": 90 + rise,
                  "ball": min(40, round(t * 0.8)) if ball is None else ball,
                  "lead": lead, "raw": raw, "t": (w_stem, t)}, (0, 0), (1, 1, 0, 0)),
        *(_under_fillet(x, under, l, y_stem_top - 1, t) if under and side == "right" else ()),
        ("poly", didot_retroflex_poly(l, r, y_stem_top, y_base, hook_depth, sx=sx, bold=bold),
         (0, 0), (1, 1, 0, 0)),
    ]
    return ("x", list(cuts), pieces) if width is None else ("x", list(cuts), pieces, width)


def retroflex_tail_stroke(side, x_cut, cut_top=None, cuts=None, **kw):
    """Stroke callback wrapping retroflex_tail so generated styles measure (y, t)
    from their own base's hairline at x_cut (across=True, pick=0)."""
    def _build(l, r, t):
        y = round((l + r) / 2, 1)
        if cuts is not None:
            cs = list(cuts)
        elif cut_top is None:
            cs = []
        elif side == "right":
            cs = [(x_cut, -BIG, BIG, cut_top)]
        else:
            cs = [(-BIG, -BIG, x_cut, cut_top)]
        _, _, pieces = retroflex_tail(x_cut, y, t, side, **kw)
        return cs, pieces
    return _build


def fishhook_leg(y_cut, y_bot, y_top, **kw):
    """Stroke's make: didot_fishhook_top on a leaning leg, read at y_bot and 80 below (at2). The
    leg is cut at y_cut, where the piece's outer edge starts to curve (56 units under y_bot, scaled)."""
    def _build(l, r, l2, r2, t):
        lean = (l + r - l2 - r2) / 2 / 80
        return ([(-BIG, y_cut, r + 90, BIG)],
                [("poly", didot_fishhook_top(l, r, y_bot, y_top, overlap=y_bot - y_cut + 2, lean=lean, **kw), (0, 0), (1, 1, 0, 0))])
    return _build


def tail_on_stem(y_cut, y_top, y_base, depth, width, **kw):
    """Stroke's make: didot_retroflex_poly hung from the stem's own edges."""
    def _build(l, r, t):
        return ([(l - 160, -BIG, BIG, y_cut)],
                [("poly", didot_retroflex_poly(l, r, y_top, y_base, depth, **kw), (0, 0), (1, 1, 0, 0))], width)
    return _build


def didot_c_hook(x, under, over, back, r_s, w_stem, y_bot, sx, bold=False, gap=0.8, k=0.55):
    """𝼝 (2026-12-20): c's lower stroke turning down into a retroflex stem
    hung straight below c's ball (r_s: the ball's right edge), so the letter
    is no wider than c. Cut from c at x (gap stem widths left of the stem);
    the stroke's underside and top edge there (under, over: y and slope;
    back: both 12 u further in) each run on along their own slope in one
    curve into the stem's left and right edges, upright, the handles
    toward where the two tangents meet (no tilted ring: it lumped)."""
    (yb, sb), (yt, st), (bb, bt) = under, over, back
    l_s = round(r_s - w_stem, 1)
    gi = l_s - x
    pi = (l_s, yb + sb * gi)
    y_s = round(pi[1] - gi, 1)
    po = (r_s, yt + st * (r_s - x))

    def lerp(a, b):
        return (round(a[0] + (b[0] - a[0]) * k, 1), round(a[1] + (b[1] - a[1]) * k, 1))
    def topped(a, b, c, d):
        """the curve, split at its top when it rises past its ends (a node at the extreme)"""
        from fontTools.misc.bezierTools import solveQuadratic, splitCubicAtT
        ya, yb_, yc, yd = a[1], b[1], c[1], d[1]
        ts = [t for t in solveQuadratic(3 * (-ya + 3 * yb_ - 3 * yc + yd), 6 * (ya - 2 * yb_ + yc), 3 * (yb_ - ya))
              if 0.02 < t < 0.98]
        if not ts:
            return [(b, c, d)]
        segs = splitCubicAtT(a, b, c, d, ts[0])
        def r(q):
            return (round(q[0], 1), round(q[1], 1))
        top = r(segs[0][3])
        # the handles either side of the top level with it (a smooth extreme)
        return [(r(segs[0][1]), (r(segs[0][2])[0], top[1]), top),
                ((r(segs[1][1])[0], top[1]), r(segs[1][2]), r(segs[1][3]))]
    s_i, e_i, s_o, e_o = (x, round(yb, 1)), (l_s, y_s), (x, round(yt, 1)), (r_s, y_s)
    turn = [(round(x - 12, 1), round(bb + 2, 1)), s_i, *topped(s_i, lerp(s_i, pi), lerp(e_i, pi), e_i),
            (l_s, round(y_s - 10, 1)), (r_s, round(y_s - 10, 1)), e_o,
            *topped(e_o, lerp(e_o, po), lerp(s_o, po), s_o), (round(x - 12, 1), round(bt - 2, 1))]
    y_base = round(y_s - 64, 1)  # (the stem's left edge ends below its top: no doubling back)
    return ("x", [(x, -BIG, BIG, 380)], [
        ("poly", turn, (0, 0), (1, 1, 0, 0)),
        ("poly", didot_retroflex_poly(l_s, r_s, round(y_s - 4, 1), y_base, round(y_base - y_bot, 1),
                                      sx=sx, bold=bold), (0, 0), (1, 1, 0, 0)),
    ])


def c_hook_measure(font, w_stem, gap=0.8):
    """didot_c_hook's arguments read off the font's c: (x, under, over, back, r_s)"""
    import derive
    r_s = round(max(p.x for c in font["c"] for p in c if p.y > 400), 1)
    x = round(r_s - w_stem - gap * w_stem, 1)
    run = {d: derive.vertical_runs(font, "c", x + d)[0] for d in (-12, -10, 0, 10)}
    under = (round(run[0][0], 1), round((run[10][0] - run[-10][0]) / 20, 3))
    over = (round(run[0][1], 1), round((run[10][1] - run[-10][1]) / 20, 3))
    back = (round(run[-12][0], 1), round(run[-12][1], 1))
    return x, under, over, back, r_s


def didot_palatal_poly(l, r, y_top, y_base, depth, sx=0.70, bold=False):
    """Left-curling Didot teardrop palatal hook polygon: horizontal mirror of
    didot_retroflex_poly around the stem centre (l + r) / 2, reversed so the
    winding order matches didot_retroflex_poly."""
    cx = l + r

    def mx(pt):
        return (round(cx - pt[0], 1), pt[1])

    pts = didot_retroflex_poly(l, r, y_top, y_base, depth, sx=sx, bold=bold)
    segs = []
    cur = pts[0]
    for item in pts[1:]:
        if isinstance(item[0], (tuple, list)):
            c1, c2, end = item
            segs.append(("c", cur, c1, c2, end))
            cur = end
        else:
            segs.append(("l", cur, item))
            cur = item
    if cur != pts[0]:
        segs.append(("l", cur, pts[0]))
    rev = [mx(pts[0])]
    for seg in reversed(segs):
        if seg[0] == "l":
            rev.append(mx(seg[1]))
        else:
            _, p0, c1, c2, _ = seg
            rev.append((mx(c2), mx(c1), mx(p0)))
    return rev


def palatal_tail(x, y, t, w_stem=105, rx_in=65, ry_in=68, y_bot=-420,
                 hook_depth=260, sx=0.70, bold=False, cuts=(), width=None,
                 x_from=None, ball=None, raw=False, rise=0, under=None, lead=3):
    """Palatal hook tail (2026-12-18): optional horizontal bridge from x_from
    to x, then a 90° cw turn down from the base's hairline (x, y, thickness t)
    into an upright stem of width w_stem, ending in didot_palatal_poly.
    raw, rise, under: as retroflex_tail's."""
    k = math.radians(rise)
    # the stem's edges on the grid: on half units they rounded apart, 2 degrees on a line of 24
    edge = x + rx_in * (1 + math.sin(k)) - w_stem / 2
    rx_in += (round(edge) - edge) / (1 + math.sin(k))
    xs = x + rx_in * (1 + math.sin(k))
    # 1 unit into the turn's end, where it is upright (6 cut it at 5 degrees: a kink)
    y_stem_top = round(y - ry_in * math.cos(k) + 1, 1)
    y_base = y_bot + hook_depth
    pad = (56 if bold else 48) * (hook_depth / 420.0)
    if y_base + pad > y_stem_top - 4:
        y_base = round(y_stem_top - 4 - pad, 1)
        hook_depth = max(120.0, y_base - y_bot)
    l, r = round(xs - w_stem / 2, 1), round(xs + w_stem / 2, 1)
    pieces = []
    if x_from is not None and x_from < x:
        pieces.append(("rect", (x_from, round(y - t / 2, 1), x + 2, round(y + t / 2, 1)),
                       (0, 0), (1, 1, 0, 0)))
    ball_r = min(40, round(t * 0.8)) if ball is None else ball
    pieces.extend([
        ("curl", {"at": ("pt", x, y, t), "dir": rise, "turn": "cw",
                  "r": (rx_in, ry_in), "sweep": 90 + rise, "ball": ball_r, "lead": lead,
                  "raw": raw, "t": (w_stem, t)}, (0, 0), (1, 1, 0, 0)),
        *(_under_fillet(x, under, l, y_stem_top - 1, t) if under else ()),
        ("poly", didot_palatal_poly(l, r, y_stem_top, y_base, hook_depth, sx=sx, bold=bold),
         (0, 0), (1, 1, 0, 0)),
    ])
    return ("x", list(cuts), pieces) if width is None else ("x", list(cuts), pieces, width)


def didot_omega_cap(x_lo, x_li, x_ri, x_ro, y_base=440, y_top=900, hair=48, overlap=8):
    """Smooth Didot top arch closing ω into ɷ (U+0277): outer and inner cubic
    half-ellipses leave vertically at (x_lo, x_li, x_ri, x_ro) so they join ω's
    walls with 0 step and 0 kink, tapering smoothly to hairline `hair` at y_top."""
    k = 0.5523
    yb = round(y_base - overlap, 1)
    xmo = round((x_lo + x_ro) / 2, 1)
    xmi = round((x_li + x_ri) / 2, 1)
    rxo = (x_ro - x_lo) / 2
    rxi = (x_ri - x_li) / 2
    ryo = y_top - y_base
    yi_top = y_top - hair
    ryi = yi_top - y_base
    return [
        (round(x_lo, 1), yb),
        (round(x_lo, 1), round(y_base, 1)),
        ((round(x_lo, 1), round(y_base + k * ryo, 1)),
         (round(xmo - k * rxo, 1), round(y_top, 1)),
         (xmo, round(y_top, 1))),
        ((round(xmo + k * rxo, 1), round(y_top, 1)),
         (round(x_ro, 1), round(y_base + k * ryo, 1)),
         (round(x_ro, 1), round(y_base, 1))),
        (round(x_ro, 1), yb),
        (round(x_ri, 1), yb),
        (round(x_ri, 1), round(y_base, 1)),
        ((round(x_ri, 1), round(y_base + k * ryi, 1)),
         (round(xmi + k * rxi, 1), round(yi_top, 1)),
         (xmi, round(yi_top, 1))),
        ((round(xmi - k * rxi, 1), round(yi_top, 1)),
         (round(x_li, 1), round(y_base + k * ryi, 1)),
         (round(x_li, 1), round(y_base, 1))),
        (round(x_li, 1), yb),
    ]


def didot_fishhook_top(l, r, y_bot, y_top, sx=0.80, bold=False, overlap=40, lean=0):
    """Top-left Didot fishhook rising straight out of stem [l, r] at y_bot up to
    y_top (vertical mirror of didot_palatal_poly): straight vertical stem at bottom,
    smooth taper into a Didot teardrop ball curling left at top."""
    depth = y_top - y_bot
    raw = didot_palatal_poly(l, r, y_top=depth + overlap, y_base=depth, depth=depth, sx=sx, bold=bold)

    def flip(pt):
        y = round(y_top - pt[1], 1)
        return (round(pt[0] + lean * (y - y_bot), 1), y)

    out = []
    for item in raw:
        if isinstance(item[0], tuple):
            out.append((flip(item[0]), flip(item[1]), flip(item[2])))
        else:
            out.append(flip(item))
    return out


def didot_esh_curl_pieces(l, r, y_join, y_bot=-328, y_top=40, rx_left=240,
                          x_exit_dx=175, y_exit=-330, hair=54, t_left=110,
                          t_exit=96, overlap=60, x_low=0.48, x_high=None, lean=0):
    """Smooth Didot bottom loop + crossing tail for ʆ (U+0286): leaves stem
    [l, r] vertically at y_join with exact stem width (0 step), tapers around
    an open loop and crosses back through the stem into a tapered exit tail. x_low, x_high: the
    loop's lowest and highest points, as shares of rx_left; lean: the tail's
    run outward per unit down at its end (0: upright)."""
    k = 0.5523
    x_bot = round(l - rx_left * x_low, 1)
    x_lo = round(l - rx_left, 1)
    x_li = round(x_lo + t_left, 1)
    ym = round((y_bot + y_top) / 2, 1)
    x_top = round((x_lo + r) / 2 - 10 if x_high is None else l - rx_left * x_high, 1)
    ry_b = y_join - y_bot
    ry_bi = y_join - (y_bot + hair)
    ry_lo_b = ym - y_bot
    ry_lo_t = y_top - ym
    ry_li_b = ym - (y_bot + hair)
    ry_li_t = (y_top - hair) - ym
    y_st = round(y_join + overlap, 1)

    p_loop = [
        (round(l, 1), y_st),
        (round(r, 1), y_st),
        (round(r, 1), round(y_join, 1)),
        ((round(r, 1), round(y_join - k * ry_b, 1)),
         (round(x_bot + k * (r - x_bot), 1), round(y_bot, 1)),
         (x_bot, round(y_bot, 1))),
        ((round(x_bot - k * (x_bot - x_lo), 1), round(y_bot, 1)),
         (x_lo, round(ym - k * ry_lo_b, 1)),
         (x_lo, ym)),
        ((x_lo, round(ym + k * ry_lo_t, 1)),
         (round(x_top - k * (x_top - x_lo), 1), round(y_top, 1)),
         (x_top, round(y_top, 1))),
        (round(x_top + 6, 1), round(y_top, 1)),
        (round(x_top + 6, 1), round(y_top - hair, 1)),
        (x_top, round(y_top - hair, 1)),
        ((round(x_top - k * (x_top - x_li), 1), round(y_top - hair, 1)),
         (x_li, round(ym + k * ry_li_t, 1)),
         (x_li, ym)),
        ((x_li, round(ym - k * ry_li_b, 1)),
         (round(x_bot - k * (x_bot - x_li), 1), round(y_bot + hair, 1)),
         (x_bot, round(y_bot + hair, 1))),
        ((round(x_bot + k * (l - x_bot), 1), round(y_bot + hair, 1)),
         (round(l, 1), round(y_join - k * ry_bi, 1)),
         (round(l, 1), round(y_join, 1))),
    ]
    x_ex_o = round(r + x_exit_dx, 1)
    x_ex_i = round(x_ex_o - t_exit, 1)
    dx_o = x_ex_o - x_top
    dy_o = y_top - y_exit
    dx_i = x_ex_i - x_top
    dy_i = (y_top - hair) - y_exit
    p_exit = [
        (round(x_top - 4, 1), round(y_top, 1)),
        (x_top, round(y_top, 1)),
        ((round(x_top + k * dx_o, 1), round(y_top, 1)),
         (round(x_ex_o - lean * k * dy_o, 1), round(y_exit + k * dy_o, 1)),
         (x_ex_o, round(y_exit, 1))),
        (x_ex_i, round(y_exit, 1)),
        ((round(x_ex_i - lean * k * dy_i, 1), round(y_exit + k * dy_i, 1)),
         (round(x_top + k * dx_i, 1), round(y_top - hair, 1)),
         (x_top, round(y_top - hair, 1))),
        (round(x_top - 4, 1), round(y_top - hair, 1)),
    ]
    return [("poly", p_loop, (0, 0), (1, 1, 0, 0)),
            ("poly", p_exit, (0, 0), (1, 1, 0, 0))]


# ʆ's loop and tail, 𝼌's too (2026-12-22: the loop round, the tail swung
# out, as ȡ ȴ ȵ ȶ's; the designer)
ESH_CURL = {
    "Regular": {"y_bot": -345, "y_top": 45, "rx_left": 310, "x_exit_dx": 200, "y_exit": -345, "hair": 52,
                "t_left": 86, "t_exit": 100, "x_low": 0.32, "x_high": 0.32, "lean": 0.5},
    "Italic": {"y_bot": -325, "y_top": 40, "rx_left": 290, "x_exit_dx": 290, "y_exit": -325, "hair": 52,
               "t_left": 82, "t_exit": 94, "x_low": 0.32, "x_high": 0.32, "lean": 0.75},
    "Bold": {"y_bot": -350, "y_top": 66, "rx_left": 350, "x_exit_dx": 215, "y_exit": -350, "hair": 62,
             "t_left": 125, "t_exit": 136, "x_low": 0.3, "x_high": 0.3, "lean": 0.5},
    "BoldItalic": {"y_bot": -330, "y_top": 62, "rx_left": 325, "x_exit_dx": 305, "y_exit": -330, "hair": 62,
                   "t_left": 118, "t_exit": 126, "x_low": 0.3, "x_high": 0.3, "lean": 0.75},
}
# ȡ ȴ ȵ ȶ: the same curl on the other side, smaller and standing on the
# baseline, its tail too: only a letter that descends anyway has its curl
# below the line (the designer, 2026-12-22); in the italics the slant
# already swings the tail out
FOOT_CURL = {
    "Regular": {"y_join": 174, "y_bot": -16, "y_top": 300, "rx_left": 265, "x_exit_dx": 170, "y_exit": 0, "hair": 48,
                "t_left": 80, "t_exit": 90, "x_low": 0.32, "x_high": 0.32, "lean": 0.5},
    "Italic": {"y_join": 160, "y_bot": -15, "y_top": 290, "rx_left": 250, "x_exit_dx": 125, "y_exit": 0, "hair": 50,
               "t_left": 76, "t_exit": 86, "x_low": 0.32, "x_high": 0.32, "lean": 0.23},
    "Bold": {"y_join": 190, "y_bot": -16, "y_top": 330, "rx_left": 310, "x_exit_dx": 175, "y_exit": 0, "hair": 60,
             "t_left": 118, "t_exit": 125, "x_low": 0.3, "x_high": 0.3, "lean": 0.5},
    "BoldItalic": {"y_join": 130, "y_bot": -15, "y_top": 318, "rx_left": 290, "x_exit_dx": 130, "y_exit": 0, "hair": 60,
                   "t_left": 110, "t_exit": 118, "x_low": 0.3, "x_high": 0.3, "lean": 0.23},
}


def foot_curl(style, ch):
    """FOOT_CURL's numbers for ch: ȡ's tail reaches half as far (a third in
    the Bold Italic), clear of the bowl's underside"""
    kw = FOOT_CURL[style]
    return {**kw, "x_exit_dx": kw["x_exit_dx"] * (0.3 if style == "BoldItalic" else 0.5)} if ch == "ȡ" else kw


def didot_foot_curl_pieces(l, r, y_join, **kw):
    """ȡ ȴ ȵ ȶ (2026-12-22): ʆ's curl (ESH_CURL) mirrored about the stem
    [l, r]: the stem runs on down into the loop at its right, the hairline
    crosses it nearly level and slopes down to the baseline at its left
    (the designer)."""
    def mirrored(point):
        return (round(l + r - point[0], 1), point[1])

    return [(kind, [tuple(map(mirrored, p)) if isinstance(p[0], tuple) else mirrored(p) for p in points], *rest)
            for kind, points, *rest in didot_esh_curl_pieces(l, r, y_join, **kw)]


def didot_foot_curl_stroke(y_cut=300, foot=10, side=45, y_left=None, **kw):
    """Stroke callback wrapping didot_foot_curl_pieces: the base's foot cut
    away under y_cut from `foot` left of the stem on, and the tip of its
    exit stroke; the stem [l, r] run straight down from there; `side` the
    white right of the loop. y_left (with at2): the italics' n, whose leg
    leans: its left edge stands upright higher up than its right."""
    def _build(l, r, *more):
        if y_left is not None:
            l = more[0]
        cuts = [(l - foot, -BIG, BIG, y_cut), (r + 60, -BIG, BIG, 400)]
        return (cuts, didot_foot_curl_pieces(l, r, overlap=(y_left or y_cut) - kw["y_join"], **kw),
                round(r + kw["rx_left"] + side))
    return _build


def didot_ring_curl_pieces(x0, lo, hi, x_tail, w_tail, x_right, y_top, y_side, y_exit, hair, t, over=20):
    """ɕ ʑ (2026-12-22): the base's bottom stroke (lo to hi at x0, level
    there) run on as one stroke: along its underside, round an even ring and
    straight down into the tail [x_tail, x_tail + w_tail], every node on an
    extreme, so that no corner is left at the curl (the designer). t: the
    ring's right side, hair: its top; its bottom as thick as the base's
    stroke. over: how far it runs back into the base."""
    k = 0.5523
    xi, xr = x_tail + w_tail, x_right - t  # the counter's sides
    xm, ym = round((xi + xr) / 2, 1), round((lo + y_top) / 2, 1)
    even = hi - lo <= 1.3 * hair  # (else it thins into the ring: z's in the italics)
    bot, top = hi if even else lo + hair, y_top - hair

    def quarter(x0, y0, x1, y1, level):
        """an ellipse's quarter from (x0, y0) to (x1, y1), level or upright at its start"""
        a, b = ((x0 + k * (x1 - x0), y0), (x1, y1 - k * (y1 - y0))) if level else (
            (x0, y0 + k * (y1 - y0)), (x1 - k * (x1 - x0), y1))
        return tuple((round(u, 1), round(v, 1)) for u, v in (a, b, (x1, y1)))

    back = (x0, hi) if even else ((round((xm + x0) / 2, 1), bot), (round((xm + x0) / 2, 1), hi), (x0, hi))
    ring = [(x0 - over, lo), (xm, lo), quarter(xm, lo, x_right, ym, True), quarter(x_right, ym, xm, y_top, False),
            (xm, top), quarter(xm, top, xr, ym, True), quarter(xr, ym, xm, bot, False), back, (x0 - over, hi)]
    tail = [(xm, y_top), quarter(xm, y_top, x_tail, y_side, True), (x_tail, y_exit), (xi, y_exit),
            (xi, y_side), quarter(xi, y_side, xm, top, False)]
    return [("poly", ring, (0, 0), (1, 1, 0, 0)), ("poly", tail, (0, 0), (1, 1, 0, 0))]


def _s_edge(p0, p3, a, b, d0=(1, 0)):
    """A stroke's edge as an S from p0 (heading d0) to p3, level there: its
    handles a and b of the run across, a node at its inflection, so that
    each curve turns one way."""
    dx = p3[0] - p0[0]
    p = [p0, (p0[0] + a * dx * d0[0], p0[1] + a * dx * d0[1]), (p3[0] - b * dx, p3[1]), p3]

    def turning(t):
        d = [(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]) for i in range(3)]
        u, v = ([(1 - t) ** 2 * d[0][k] + 2 * t * (1 - t) * d[1][k] + t * t * d[2][k] for k in (0, 1)],
                [(1 - t) * (d[1][k] - d[0][k]) + t * (d[2][k] - d[1][k]) for k in (0, 1)])
        return u[0] * v[1] - u[1] * v[0]

    def between(q, r, t):
        return (q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t)

    lo, hi = 0.02, 0.98
    if turning(lo) * turning(hi) > 0:
        return [_rounded(p[1:])]
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if turning(lo) * turning(mid) > 0 else (lo, mid)
    q = [between(p[i], p[i + 1], lo) for i in range(3)]
    r = [between(q[i], q[i + 1], lo) for i in range(2)]
    m = between(*r, lo)
    return [_rounded((q[0], r[0], m)), _rounded((r[1], q[2], p3))]


def _rounded(points):
    return tuple((round(x, 1), round(y, 1)) for x, y in points)


def swash_tail(low, up, right, depth, bold=False, al=(0.35, 0.6), au=(0.6, 0.4), sx=1, dl=(1, 0), du=(1, 0)):
    """ȿ ɀ (2026-12-22): a swelling stroke from the letter's foot, its edges
    leaving at low and up (headings dl, du; handles al, au), swinging down
    right into the ball of the retroflex tails (didot_retroflex_poly's
    outline from its inner bottom on), the ball's edge at `right`."""
    x = right - (366 if bold else 352) * sx
    poly = didot_retroflex_poly(x - 150, x, 150, 0, depth, sx, bold)
    inner, ball = poly[3][-1], poly[4:-1]
    lower = [low, *(q for seg in _s_edge(low, ball[-1][-1], *al, dl) for q in seg)][-2::-1]
    return [("poly", [up, *_s_edge(up, inner, *au, du), *ball,
                      *(tuple(lower[i:i + 3]) for i in range(0, len(lower), 3))], (0, 0), (1, 1, 0, 0))]


def bar_tail(x0, lo, hi, xr, t, ym, tip, w):
    """Ȥ ȥ (2026-12-22): the bottom bar (lo to hi, level at x0) run on,
    turned down round its end at xr, t thick there at ym, and tapering back
    left to its tip, w wide (as Libertinus, not Charis's square corner)."""
    xt, yt = tip
    k, xi, yi = 0.5523, xr - t, ym - 10
    level = min(xi - x0, lo - yi)  # the inner turn's radius
    return [("poly", [
        (x0 - 8, hi), (x0, hi),
        _rounded(((x0 + 1.1 * k * (xr - x0), hi), (xr, ym + k * (hi - ym)), (xr, ym))),
        _rounded(((xr, ym - 0.56 * (ym - yt)), (xt + w + 0.5 * (xr - xt - w), yt + 0.2 * (ym - yt)), (xt + w, yt))),
        (xt, yt),
        _rounded(((xt + 0.55 * (xi - xt), yt + 0.3 * (yi - yt)), (xi, yi - 0.5 * (yi - yt)), (xi, yi))),
        _rounded(((xi, yi + k * (lo - yi)), (xi - 0.8 * k * level, lo), (xi - level, lo))),
        (x0 - 8, lo)], (0, 0), (1, 1, 0, 0))]


# Ȥ ȥ ȥ.sc ȿ ɀ per style: the base's left edge and advance where the numbers
# were set (the saved fonts, the italics upright), what is cut from the
# base, the tail (the designer, 2026-12-22:
# proofs/2026-12/p11-latin-hook-swash-2026-12-22.pdf)
HOOK_SWASH = {
    "Regular": {
        "Ȥ": (140, 1360, [(790, -BIG, BIG, 100), (960, -BIG, BIG, 600)],
            bar_tail(x0=790, lo=0, hi=52, xr=1215, t=150, ym=-105, tip=(960, -370), w=36)),
        "ȥ": (64, 894, [(500, -BIG, BIG, 100), (600, -BIG, BIG, 450)],
            bar_tail(x0=500, lo=0, hi=48, xr=800, t=122, ym=-90, tip=(600, -305), w=34)),
        "ȥ.sc": (96, 988, [(570, -BIG, BIG, 100), (680, -BIG, BIG, 450)],
            bar_tail(x0=570, lo=0, hi=44, xr=890, t=128, ym=-90, tip=(680, -310), w=34)),
        "ȿ": (106, 800, [],
            swash_tail(low=(262, 8), up=(400, 0), right=850, depth=420)),
        "ɀ": (64, 894, [(286, -BIG, BIG, 49), (511, -BIG, BIG, 100), (600, -BIG, BIG, 450)],
            swash_tail(low=(100, 0), up=(286, 48), right=900, depth=420)),
    },
    "Italic": {
        "Ȥ": (79.8, 1314, [(780, -BIG, BIG, 110), (950, -BIG, BIG, 600)],
            bar_tail(x0=780, lo=0, hi=62, xr=1165, t=150, ym=-105, tip=(960, -370), w=36)),
        "ȥ": (103.8, 839, [(560, -BIG, BIG, 130), (660, -BIG, BIG, 400)],
            bar_tail(x0=560, lo=-15, hi=101, xr=790, t=126, ym=-110, tip=(630, -305), w=34)),
        "ȥ.sc": (68.7, 982, [(600, -BIG, BIG, 100), (700, -BIG, BIG, 450)],
            bar_tail(x0=600, lo=0, hi=55, xr=870, t=128, ym=-90, tip=(700, -310), w=34)),
        "ȿ": (85.2, 828, [],
            swash_tail(low=(335, 0), up=(475, 0), right=950, depth=402, sx=0.86, al=(0.3, 0.5), au=(0.5, 0.3))),
        "ɀ": (103.8, 839, [(320, -BIG, BIG, 185), (620, -BIG, BIG, 400)],
            swash_tail(low=(320, 93.1), up=(320, 165.7), right=985, depth=402, sx=0.9, dl=(1, -0.739), al=(0.24, 0.5), au=(0.62, 0.27), du=(1, -0.377))),
    },
    "Bold": {
        "Ȥ": (135, 1448, [(840, -BIG, BIG, 100), (1010, -BIG, BIG, 600)],
            bar_tail(x0=840, lo=0, hi=59, xr=1330, t=215, ym=-105, tip=(1020, -370), w=44)),
        "ȥ": (68, 957, [(535, -BIG, BIG, 100), (650, -BIG, BIG, 450)],
            bar_tail(x0=535, lo=0, hi=55, xr=880, t=175, ym=-90, tip=(640, -305), w=42)),
        "ȥ.sc": (89, 1049, [(610, -BIG, BIG, 100), (740, -BIG, BIG, 450)],
            bar_tail(x0=610, lo=0, hi=52, xr=970, t=185, ym=-90, tip=(720, -310), w=42)),
        "ȿ": (94, 859, [],
            swash_tail(low=(300, 4), up=(470, 0), right=920, depth=420, dl=(1, -0.25), bold=True)),
        "ɀ": (68, 957, [(360, -BIG, BIG, 56), (544, -BIG, BIG, 100), (650, -BIG, BIG, 450)],
            swash_tail(low=(72, 0), up=(360, 55), right=970, depth=420, bold=True)),
    },
    "BoldItalic": {
        "Ȥ": (65.0, 1398, [(840, -BIG, BIG, 110), (1010, -BIG, BIG, 640)],
            bar_tail(x0=840, lo=0, hi=69, xr=1275, t=212, ym=-105, tip=(1030, -370), w=44)),
        "ȥ": (113.9, 918, [(604, -BIG, BIG, 180), (700, -BIG, BIG, 400)],
            bar_tail(x0=604, lo=-16, hi=133, xr=875, t=182, ym=-110, tip=(680, -305), w=42)),
        "ȥ.sc": (57.6, 1048, [(620, -BIG, BIG, 110), (760, -BIG, BIG, 450)],
            bar_tail(x0=620, lo=0, hi=62, xr=950, t=185, ym=-90, tip=(730, -310), w=42)),
        "ȿ": (62.3, 922, [],
            swash_tail(low=(385, 4), up=(540, 2), right=1030, depth=402, dl=(1, -0.12), sx=0.86, al=(0.3, 0.5), au=(0.5, 0.3), bold=True)),
        "ɀ": (113.9, 918, [(350, 45, BIG, 212), (362, -BIG, BIG, 212), (690, -BIG, BIG, 420)],
            swash_tail(low=(350, 87.3), up=(350, 189.5), right=1080, depth=402, sx=0.9, dl=(1, -0.635), al=(0.24, 0.5), au=(0.7, 0.25), du=(1, -0.302), bold=True)),
    },
}


def hook_swash(style, ch, dx=0, room=0):
    """derive.attach's band of HOOK_SWASH's ch, dx to the right, its advance
    the base's (the tails hang under what follows) and `room`"""
    _, width, cuts, pieces = HOOK_SWASH[style][ch]

    def moved(p):
        return tuple(moved(q) for q in p) if isinstance(p[0], tuple) else (round(p[0] + dx, 1), p[1])

    frame = "c" if ch == "Ȥ" else "s" if ch.endswith(".sc") else "x"
    return (frame, [(x0 + dx, y0, x1 + dx, y1) for x0, y0, x1, y1 in cuts],
            [(kind, [moved(p) for p in points], *rest) for kind, points, *rest in pieces], width + room)


@dataclass(frozen=True)
class HookSwash:
    """hook_swash on the style's own base, wherever it stands in `up`"""
    style: str
    ch: str
    base: str

    def __call__(self, up, source, name):
        import derive

        left, width, *_ = HOOK_SWASH[self.style][self.ch]
        return hook_swash(self.style, self.ch, round(derive.ink_bounds(up, self.base)[0] - left, 1),
                          up[self.base].width - width)


def hook_swash_recipes(style):
    """{ch: recipe} of a generated style's Ȥ ȥ ȥ.sc ȿ ɀ"""
    return {ch: ("attach", base, HookSwash(style, ch, base))
            for ch, base in (("Ȥ", "Z"), ("ȥ", "z"), ("ȥ.sc", "z.sc"), ("ȿ", "s"), ("ɀ", "z"))}


@dataclass(frozen=True)
class OnBase:
    """derive.attach's band as make(up) measures it on `base` and the
    glyphs in `reads`, for scripts/only.py to know them"""
    make: object
    base: str
    reads: tuple = ()

    def __call__(self, up, source, name):
        return self.make(up)


# Ȿ ȿ.sc (2026-12-22, the designer: proofs/2026-12/
# p11-latin-swash-caps-long-leg-2026-12-22.pdf): where the tail's two edges
# leave S's bottom stroke and its ball ends, from S's left edge
SWASH_S = {
    "Regular": {"Ȿ": (287, 472, 1022), "ȿ.sc": (234, 369, 784)},
    "Italic": {"Ȿ": (407, 562, 1037), "ȿ.sc": (283, 413, 788)},
    "Bold": {"Ȿ": (330, 540, 1120), "ȿ.sc": (253, 418, 868)},
    "BoldItalic": {"Ȿ": (375, 555, 1105), "ȿ.sc": (315, 450, 905)},
}
# Ɀ ɀ.sc: the ball's end, from Z's left edge
SWASH_Z = {
    "Regular": {"Ɀ": 1200, "ɀ.sc": 884},
    "Italic": {"Ɀ": 1170, "ɀ.sc": 861},
    "Bold": {"Ɀ": 1285, "ɀ.sc": 961},
    "BoldItalic": {"Ɀ": 1265, "ɀ.sc": 952},
}


def _depth(style):
    return 402 if "Italic" in style else 420


def swash_s(style, ch, base, up):
    """Ȿ ȿ.sc: S whole, ȿ's tail from just inside its under edge"""
    import derive

    left = derive.ink_bounds(up, base)[0]
    low, high, right = (round(left + v, 1) for v in SWASH_S[style][ch])
    under = derive.vertical_runs(up, base, low)[0][0]
    return ("c" if base == "S" else "s", [],
            swash_tail((low, round(under + 7, 1)), (high, 0), right, _depth(style), "Bold" in style), up[base].width)


def swash_z(style, ch, base, up):
    """Ɀ ɀ.sc: Z without its bottom bar and the bar's serif, cut clear of
    the diagonal's under edge; ɀ's tail from its inner corner and left foot"""
    import derive

    left = derive.ink_bounds(up, base)[0]
    bar = derive.vertical_runs(up, base, left + 0.55 * (derive.ink_bounds(up, base)[2] - left))[0][1]
    inner = derive.stems_at(up, base, bar + 3)[0][1] - 1
    cuts = [(round(inner, 1), -BIG, BIG, round(bar + 1, 1))]
    cuts += [(round(derive.stems_at(up, base, y)[0][1] + 6, 1), -BIG, BIG, y)
             for y in ((90, 180, 320, 480, 640) if base == "Z" else (80, 150, 250, 380, 480))]
    foot = derive.stems_at(up, base, 4)[0][0]
    return ("c" if base == "Z" else "s", cuts,
            swash_tail((round(foot + 45, 1), 0), (round(inner, 1), round(bar, 1)), round(left + SWASH_Z[style][ch], 1),
                       _depth(style), "Bold" in style), up[base].width)


def hooked_m(style, y_cut, base, up):
    """Ɱ ɱ.sc: M's right stem, its foot serif away, into ɱ's hook (the
    retroflex tail mirrored)"""
    import derive

    foot = derive.stems_at(up, base, 20)[-1][0]
    l, r = derive.stems_at(up, base, y_cut + 60)[-1]

    def mirrored(p):
        return tuple(mirrored(q) for q in p) if isinstance(p[0], tuple) else (round(l + r - p[0], 1), p[1])

    poly = didot_retroflex_poly(l, r, y_cut + 10, 0, _depth(style), 1.0, "Bold" in style)
    return ("c" if base == "M" else "s", [(round(foot - 10, 1), -BIG, BIG, y_cut)],
            [("poly", [mirrored(p) for p in poly], (0, 0), (1, 1, 0, 0))], up[base].width)


def long_leg(base, y_cut, y_foot, clear, up):
    """ƞ: n's right leg (the italics' ŋ's, straight, its hook away) run down
    to q's foot serif, q's room on its right"""
    import derive

    l, r = derive.stems_at(up, base, y_cut + 20)[-1]
    ql, qr = derive.stems_at(up, "q", y_foot)[-1]
    k = 1 if abs((qr - ql) - (r - l)) < 6 else (r - l) / (qr - ql)
    r1 = l + k * (qr - ql)
    return ("x", [(l - clear, -BIG, BIG, y_cut), (-BIG, -BIG, BIG, -30)],
            [("poly", [(l, y_cut + 10), (r, y_cut + 10), (r1, y_foot), (l, y_foot)], (0, 0), (1, 1, 0, 0)),
             ("q", (-BIG, -BIG, BIG, y_foot + 1), (ql, 0), (k, 1, l, 0))], round(r + up["q"].width - qr))


# Ƞ ƞ.sc in the italics, which have no roman n: the upright style's, 0.78 of
# its width, enlarged to the style's own capitals (small caps) above y 235,
# x from the left stem
LONG_LEG_HEAD = {
    "Italic": {
        False: [
            (0.1, 235), (0.1, 1370.6), (-181.5, 1370.6), (-181.5, 1429.8), (184.0, 1429.8), (184.0, 1088.1),
            (220.5, 1078.1), ((307.3, 1340.8), (444.8, 1456.0), (611.2, 1456.0)),
            ((722.1, 1456.0), (793.6, 1405.9), (847.1, 1321.2)), ((905.4, 1229.0), (925.7, 1097.2), (925.7, 987.0)),
            (925.7, 235), (741.8, 235), (741.8, 1046.1), ((741.8, 1210.6), (692.8, 1357.5), (519.2, 1357.5)),
            ((391.8, 1357.5), (305.2, 1228.6), (256.5, 1103.7)), ((195.9, 949.9), (184.0, 835.0), (184.0, 665.7)),
            (184.0, 235),
        ],
        True: [
            (-0.2, 235), (-0.2, 984.3), (-130.7, 984.3), (-130.7, 1037.2), (171.2, 1037.2), (171.2, 790.4),
            (165.1, 785.9), ((224.5, 965.3), (324.0, 1056.0), (458.3, 1056.0)),
            ((543.5, 1056.0), (604.9, 1019.0), (644.3, 956.8)), ((688.1, 887.5), (703.8, 795.0), (703.8, 714.0)),
            (703.8, 235), (532.4, 235), (532.4, 756.4), ((532.4, 874.3), (499.8, 974.9), (392.2, 974.9)),
            ((315.5, 974.9), (256.7, 885.4), (221.9, 795.9)), ((178.8, 686.7), (171.2, 604.3), (171.2, 483.3)),
            (171.2, 235),
        ],
    },
    "BoldItalic": {
        False: [
            (0.2, 235), (0.2, 1361.3), (-180.6, 1361.3), (-180.6, 1428.1), (291.8, 1429.7), (300.9, 1225.6),
            ((418.9, 1403.8), (564.5, 1456.0), (687.8, 1456.0)), ((795.6, 1456.0), (906.5, 1408.5), (966.1, 1319.5)),
            ((1034.8, 1217.1), (1065.1, 1101.0), (1065.1, 985.3)), (1065.1, 235), (773.4, 235), (773.4, 1042.8),
            ((773.4, 1192.6), (774.6, 1348.1), (591.6, 1348.1)), ((451.8, 1348.1), (364.5, 1199.0), (338.8, 1146.3)),
            ((296.1, 1059.0), (291.8, 966.4), (291.8, 873.5)), (291.8, 235),
        ],
        True: [
            (0.3, 235), (0.3, 976.4), (-129.4, 976.4), (-129.4, 1036.0), (256.7, 1037.1), (253.2, 896.1),
            ((319.0, 995.3), (400.6, 1056.0), (517.1, 1056.0)), ((597.7, 1056.0), (691.4, 1022.6), (736.4, 955.5)),
            ((787.3, 879.5), (811.4, 797.8), (811.4, 712.6)), (811.4, 235), (555.0, 235), (555.0, 753.8),
            ((555.0, 862.9), (554.6, 967.0), (448.2, 967.0)), ((366.2, 967.0), (306.4, 863.0), (288.1, 825.5)),
            ((258.8, 765.7), (256.7, 697.8), (256.7, 632.4)), (256.7, 235),
        ],
    },
}


def _enlarged_n(small, up):
    """the uprights' n, 0.8 of its width, at the capitals' (small caps') height and weight"""
    import derive
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from fontTools.pens.transformPen import TransformPen

    rec = DecomposingRecordingPen(up)
    up["n"].draw(TransformPen(rec, (0.8, 0, 0, 1, 0, 0)))
    tmp = up.newGlyph("_narrow.n")
    try:
        tmp.width = up["n"].width * 0.8
        rec.replay(tmp.getPen())
        out, _ = derive.enlarge(up, tmp.name, "o", "o.sc" if small else "O", (0, 1056 if small else 1456),
                                stems=(tmp.name, "h.sc" if small else "H"))
    finally:
        del up[tmp.name]
    if [op for op, _ in out.value].count("moveTo") != 1:
        raise ValueError("Ƞ: the enlarged n is not one outline")
    return [args[0] if len(args) == 1 else args for op, args in out.value if args]


def long_leg_cap(style, base, dep, up):
    """Ƞ ƞ.sc: an enlarged n (Charis, Libertinus) on H's feet, the right
    one `dep` lower; H's sidebearings"""
    import derive

    small = base == "h.sc"
    head = LONG_LEG_HEAD[style][small] if style in LONG_LEG_HEAD else _enlarged_n(small, up)
    (hl, hr), (gl, gr) = (derive.stems_at(up, base, 250)[i] for i in (0, -1))
    tmp = up.newGlyph("_head.n")
    try:
        pen = tmp.getPen()
        pen.moveTo(head[0])
        for q in head[1:]:
            pen.curveTo(*q) if isinstance(q[0], tuple) else pen.lineTo(q)
        pen.closePath()
        (l1, r1), (l2, r2) = (derive.stems_at(up, tmp.name, 300 if small else 400)[i] for i in (0, -1))
    finally:
        del up[tmp.name]
    half = (hr + gl) / 2
    box = derive.ink_bounds(up, base)
    k1, k2 = (r1 - l1) / (hr - hl), (r2 - l2) / (gr - gl)
    points = [p for q in head for p in (q if isinstance(q[0], tuple) else (q,))]
    dx = box[0] - min(l1 - k1 * (hl - box[0]), min(x for x, _ in points))

    def moved(p):
        return tuple(moved(q) for q in p) if isinstance(p[0], tuple) else (round(p[0] + dx, 1), round(p[1], 1))

    whole = (0, 0), (1, 1, 0, 0)
    right = l2 + dx + k2 * (box[2] - gl)
    return ("s" if small else "c", [(-BIG, -BIG, BIG, BIG)], [
        ("poly", [moved(p) for p in head], *whole),
        ("clear", [(-BIG, -BIG), (BIG, -BIG), (BIG, 240), (-BIG, 240)], *whole),
        (base, (-BIG, -BIG, half, 251), (hl, 0), (k1, 1, round(l1 + dx, 1), 0)),
        (base, (half, -BIG, BIG, 251), (gl, 0), (k2, 1, round(l2 + dx, 1), -dep)),
        ("poly", [(l2 + dx, 241), (r2 + dx, 241), (r2 + dx, 250 - dep), (l2 + dx, 250 - dep)], *whole),
    ], round(right + up[base].width - box[2]))


def swash_cap_recipes(style):
    """{ch: recipe} of a style's Ȿ Ɀ Ɱ ƞ Ƞ and the small caps ȿ ɀ ɱ ƞ"""
    italic, bold = "Italic" in style, "Bold" in style
    leg = "eng" if italic else "n"
    y_m, y_msc = (130, 110 if bold else 100) if italic else (64, 56) if bold else (60, 50)
    # Ƞ as deep as ƞ; ƞ.sc no deeper than the small caps' other tails (the designer)
    out = {ch: ("attach", base, OnBase(partial(make, style, ch, base), base))
           for ch, base, make in (("Ȿ", "S", swash_s), ("ȿ.sc", "s.sc", swash_s),
                                  ("Ɀ", "Z", swash_z), ("ɀ.sc", "z.sc", swash_z))}
    out["Ɱ"] = ("attach", "M", OnBase(partial(hooked_m, style, y_m, "M"), "M"))
    out["ɱ.sc"] = ("attach", "m.sc", OnBase(partial(hooked_m, style, y_msc, "m.sc"), "m.sc"))
    out["ƞ"] = ("attach", leg, OnBase(
        partial(long_leg, leg, *((200, -250, 120) if italic else (56 if bold else 49, -300, 140 if bold else 160))), leg, ("q",)))
    for ch, base, dep in (("Ƞ", "H", 461 if italic else 612), ("ƞ.sc", "h.sc", _depth(style))):
        out[ch] = ("attach", base, OnBase(partial(long_leg_cap, style, base, dep), base, ("o", "O", "o.sc", "n")))
    return out


# ẜ ẝ ẚ ⱺ ⱴ (2026-12-22, the designer: proofs/2026-12/
# p11-latin-marks-2026-12-22.pdf), one table per style, x from the base's own
# edge. slash: ł's, from the stem's middle at y 500; bar: y, thickness,
# overhang left and right of the stem; half: where ʾ begins, from a's left
# edge; ring: its half width, top, sides' and top's thickness
MARKS = {
    "Regular": {"slash": [(-318, 596), (308, 956), (338, 904), (-288, 544)], "bar": (1132, 56, 168, 168),
                "half": 518, "ring": (146, 340, 66, 44)},
    "Italic": {"slash": [(-242.1, 601), (256.3, 872), (282.8, 826), (-215.3, 554)], "bar": (1132, 56, 166, 160),
               "half": 510, "ring": (136, 336, 60, 44)},
    "Bold": {"slash": [(-368.5, 578), (353.5, 975), (388.5, 917), (-333.5, 520)], "bar": (1128, 64, 130, 150),
             "half": 617, "ring": (150, 370, 82, 54)},
    "BoldItalic": {"slash": [(-267.8, 599), (271.4, 878), (304.4, 823), (-233.3, 542)], "bar": (1132, 64, 150, 135),
                   "half": 623, "ring": (146, 360, 78, 52)},
}
# ⱴ, x from v's left edge: the arm's edges where it is cut and their
# headings (dx per dy); the loop's top and right side, the counter's top; how
# far the inner edge runs straight; the hairline back: where it leaves the
# loop, its end, thickness, slope; v's right serif from `serif` on; v itself,
# for the italics, which take the upright's sloped (as ʌ)
CURL_V = {
    False: {"arm": ((245.7, 422.6), 505), "dir": (-0.3888, -0.3885), "left": (206, 722), "top": (392, 900),
            "right": (558, 748), "side": 80, "itop": (396, 852), "straight": 735, "low": (420, 572),
            "tail": (78, 48, 0.40), "serif": 644,
            "v": [(245.7, 505), (422.6, 505), (531, 226), (751, 836), (644, 836), (644, 884), (904, 884), (904, 836),
                  (802, 836), (493, -18), (449, -18)], "ink": 20, "width": 940},
    True: {"arm": ((255.8, 530.5), 490), "dir": (-0.4184, -0.407), "one": (165, 195), "top": (468, 900),
           "right": (658, 742), "side": 112, "itop": (476, 844), "ileft": (424, 762), "straight": 690, "low": (510, 556),
           "tail": (38, 58, 0.36), "serif": 735,
           "v": [(255.8, 490), (530.5, 490), (612, 289), (816, 829), (735, 829), (735, 884), (1011, 884), (1011, 829),
                 (872, 829), (551, -18), (468, -17)], "ink": 10, "width": 1027},
}
WHOLE = (0, 0), (1, 1, 0, 0)


def _quarter(x0, y0, x1, y1, level, k=0.5523):
    """an ellipse's quarter from (x0, y0) to (x1, y1), level or upright at its start"""
    if level:
        return ((x0 + k * (x1 - x0), y0), (x1, y1 - k * (y1 - y0)), (x1, y1))
    return ((x0, y0 + k * (y1 - y0)), (x1 - k * (x1 - x0), y1), (x1, y1))


def _with_left_extreme(p0, p1, p2, p3):
    """the curve as two, a node at its leftmost point"""
    from fontTools.misc.bezierTools import splitCubicAtT

    lo, hi = 0, 1
    for _ in range(40):
        t = (lo + hi) / 2
        d = (1 - t) ** 2 * (p1[0] - p0[0]) + 2 * t * (1 - t) * (p2[0] - p1[0]) + t * t * (p3[0] - p2[0])
        lo, hi = (t, hi) if d < 0 else (lo, t)
    return [tuple(half[1:]) for half in splitCubicAtT(p0, p1, p2, p3, lo)]


def curl_v_pieces(bold):
    """ⱴ's loop: v's left arm run up round to its right, its inner edge
    straight on into the counter, the outer bending in, so that it thins from
    the outside (the designer); then back across itself, a hairline"""
    c = CURL_V[bold]
    (l, r), y0 = c["arm"]
    dl, dr = c["dir"]
    xt, yt = c["top"]
    xr, yr = c["right"]
    ixt, it = c["itop"]
    ir, yk = xr - c["side"], c["straight"]
    xk = r + dr * (yk - y0)
    if "one" in c:
        up, across = c["one"]
        outer = _with_left_extreme((l, y0), (l + dl * up, y0 + up), (xt - across, yt), (xt, yt))
    else:
        xl, yl = c["left"]
        h = yl - y0
        outer = [((l + dl * h * 0.4, y0 + h * 0.4), (xl, yl - h * 0.35), (xl, yl)),
                 ((xl, yl + 0.5 * (yt - yl)), (xt - 0.62 * (xt - xl), yt), (xt, yt))]
    end = (xk + dr * (it - yk) * 0.55, yk + (it - yk) * 0.55)
    if "ileft" in c:  # the counter's leftmost point given: a narrow counter's top even on both sides
        xe, ye = c["ileft"]
        inner = [_quarter(ixt, it, xe, ye, True), ((xe, ye - 0.4 * (ye - yk)), (xk + dr * 0.4 * (ye - yk), yk + 0.4 * (ye - yk)), (xk, yk))]
    else:
        inner = _with_left_extreme((ixt, it), (ixt - (ixt - xk) / 2, it), end, (xk, yk))
    arm = [(l, y0), *outer, _quarter(xt, yt, xr, yr, True), (ir, yr), _quarter(ir, yr, ixt, it, False),
           *inner, (r, y0)]
    mx, my = c["low"]
    tx, w, m = c["tail"]
    n = math.hypot(1, m)
    ux, uy = mx - m / n * w, my + w / n
    ty = my + (tx - mx) * m
    back = [(xr - 20, yr + 8), (xr, yr),
            ((xr, yr - 0.58 * (yr - my)), (mx + (xr - mx) * 0.45, my + (xr - mx) * 0.45 * m), (mx, my)),
            (tx, ty), (tx - m / n * w, ty + w / n), (ux, uy),
            ((ux + (ir - ux) / 2, uy + (ir - ux) / 2 * m), (ir, yr - 0.497 * (yr - uy)), (ir, yr)), (ir + 20, yr + 8)]
    return arm, back


def _placed(points, dx, sx=1):
    return [_placed(p, dx, sx) if isinstance(p[0], tuple) else (round(sx * p[0] + dx, 1), round(p[1], 1)) for p in points]


def curl_v(style, up):
    """ⱴ on v; in the italics the upright's, 0.95 of its width, sloped"""
    import derive

    bold = "Bold" in style
    c = CURL_V[bold]
    pieces = curl_v_pieces(bold)
    if "Italic" in style:
        k, room = 0.95, 18 if bold else 16  # room: what the italics' spacing takes off each side again
        return ("x", [(-BIG, -BIG, BIG, BIG)],
                [("poly", [tuple(p) for p in _placed(one, k * c["ink"] + room, k)], *WHOLE) for one in (c["v"], *pieces)],
                round(k * c["width"]) + 2 * room)
    x = derive.ink_bounds(up, "v")[0]
    y0 = c["arm"][1]
    return ("x", [(-BIG, y0, x + (630 if bold else 580), BIG), (x + 600, 800, x + c["serif"], BIG)],
            [("poly", [tuple(p) for p in _placed(one, x)], *WHOLE) for one in pieces], up["v"].width)


def slashed_long_s(style, up):
    """ẜ: ł's slash on ſ"""
    import derive

    x = sum(derive.stems_at(up, "longs", 500)[0]) / 2
    return ("x", [], [("poly", [(round(x + dx, 1), y) for dx, y in MARKS[style]["slash"]], *WHOLE)], up["longs"].width)


def barred_long_s(style, up):
    """ẝ: a bar as high as ħ's, clear of the ball"""
    import derive

    y, t, left, right = MARKS[style]["bar"]
    l, r = derive.stems_at(up, "longs", y)[0]
    return ("x", [], [("rect", (round(l - left, 1), y - t / 2, round(r + right, 1), y + t / 2), *WHOLE)], up["longs"].width)


def a_half_ring(style, up):
    """ẚ: ʾ, 0.86 of its size, over a's right side"""
    import derive

    x = derive.ink_bounds(up, "a")[0] + MARKS[style]["half"]
    return ("x", [], [("uni02BE", (-BIG, -BIG, BIG, BIG), (derive.ink_bounds(up, "uni02BE")[0], 0),
                       (0.86, 0.86, round(x, 1), 195))], up["a"].width)


def low_ring_o(style, up):
    """ⱺ: an upright oval ring on the bowl's bottom, in the middle of the
    counter where it stands (y 100-220); o again over the ring's hole"""
    import derive

    rx, top, side, hair = MARKS[style]["ring"]
    mid = [(s[0][1] + s[-1][0]) / 2 for s in (derive.stems_at(up, "o", y) for y in (100, 160, 220))]
    x, foot = round(sum(mid) / 3), -8
    ym = (foot + top) / 2

    def oval(rx, ry):
        return [(x - rx, ym), _quarter(x - rx, ym, x, ym + ry, False), _quarter(x, ym + ry, x + rx, ym, True),
                _quarter(x + rx, ym, x, ym - ry, False), _quarter(x, ym - ry, x - rx, ym, True)]

    ry = (top - foot) / 2
    return ("x", [], [("poly", oval(rx, ry), *WHOLE), ("clear", oval(rx - side, ry - hair), *WHOLE),
                      ("o", (-BIG, -BIG, BIG, BIG), *WHOLE)], up["o"].width)


def mark_recipes(style):
    """{ch: recipe} of a style's ẜ ẝ ẚ ⱺ ⱴ"""
    return {ch: ("attach", base, OnBase(partial(make, style), base, reads)) for ch, base, make, reads in (
        ("ẜ", "longs", slashed_long_s, ()), ("ẝ", "longs", barred_long_s, ()), ("ẚ", "a", a_half_ring, ("uni02BE",)),
        ("ⱺ", "o", low_ring_o, ()), ("ⱴ", "v", curl_v, ()))}


# ȸ ȹ ƕ Ƕ Ⱶ ⱶ Ɒ and the small caps ƕ ⱶ ɒ (2026-12-22, the designer: proofs/2026-12/
# p11-latin-hwair-half-h-2026-12-22.pdf). Per letter: the light between the
# two stems of ƕ's u, then its right stroke's thickness, the thickness of its
# bottom and how deep that stands; the lowercase's right serif: thickness,
# left and right of the stroke
HWAIR = {
    "Regular": {"Ƕ": (580, 64, 52, 28), "ƕ.sc": (430, 54, 41, 20), "ƕ": (400, 52, 44, 16), "serif": (48, 120, 118)},
    "Italic": {"Ƕ": (590, 75, 54, 27), "ƕ.sc": (440, 67, 44, 20)},
    "Bold": {"Ƕ": (600, 73, 60, 28), "ƕ.sc": (425, 56, 49, 20), "ƕ": (400, 56, 50, 16), "serif": (54, 135, 150)},
    "BoldItalic": {"Ƕ": (580, 109, 62, 27), "ƕ.sc": (430, 88, 52, 20)},
}


def db_digraph(style, up):
    """ȸ: d, its stem straight down onto the baseline (no foot serif: the bowls
    leave it no room, the designer), with p's bowl"""
    import derive

    l = derive.stems_at(up, "d", 1000)[-1][0]
    r = derive.stems_at(up, "d", 440)[-1][1]
    pr = derive.stems_at(up, "p", 100)[0][1] if "Bold" not in style else derive.stems_at(up, "p", -200)[0][1]
    return ("x", [(l, -BIG, BIG, 400)],
            [("poly", [(l, 410), (r, 410), (r, 0), (l, 0)], *WHOLE),
             ("p", ((pr - 30, -40, BIG, BIG), (-BIG, -BIG, pr + 12, 0)), (pr, 0), (1, 1, r, 0))], round(r + up["p"].width - pr))


def qp_digraph(style, up):
    """ȹ: q without its flag, with p's bowl"""
    import derive

    r = derive.stems_at(up, "q", 440)[-1][1]
    pr = derive.stems_at(up, "p", 100)[0][1] if "Bold" not in style else derive.stems_at(up, "p", -200)[0][1]
    return ("x", [(r, 700, BIG, BIG)], [("p", (pr - 30, -40, BIG, BIG), (pr, 0), (1, 1, r, 0))],
            round(r + up["p"].width - pr))


def u_bowl(l, r, light, t, foot, deep, top):
    """U's bottom, from the stem l-r round to a stroke t thick up to top"""
    a, b = r + light, r + light + t
    w = b - l
    xm = l + 0.522 * w
    y1, y2 = 0.32 * w, 0.41 * w
    y0 = foot - deep
    return [(l, y2 + 20), (r, y2 + 20), (r, y1), ((r, 0.085 * w), (r + 0.45 * (xm - r), y0), (xm, y0)),
            ((xm + 0.588 * (a - xm), y0), (a, 0.15 * w), (a, y2)), (a, top), (b, top), (b, y2),
            ((b, 0.115 * w), (xm + 0.6 * (b - xm), -deep), (xm, -deep)),
            ((xm - 0.57 * (xm - l), -deep), (l, 0.083 * w), (l, y2))]


def hwair(style, ch, base, up):
    """Ƕ ƕ.sc ƕ: H's (h's) right stem run round into a u, its right stroke's
    top U's; ƕ's a serif as v's"""
    import derive

    light, t, foot, deep = HWAIR[style][ch]
    low = 330 if base != "H" else 520
    l, r = derive.stems_at(up, base, low)[-1]
    y2 = 0.41 * (r + light + t - l)
    cuts = [((l + derive.stems_at(up, base, low)[0][1]) / 2, -BIG, BIG, round(y2 + 10, 1))]
    top = {"H": 900, "h.sc": 700, "h": 884}[base]
    pieces = [("poly", [tuple(p) for p in _placed(u_bowl(l, r, light, t, foot, deep, top), 0)], *WHOLE)]
    b = r + light + t
    if base == "h":
        h, out_l, out_r = HWAIR[style]["serif"]
        pieces.append(("rect", (b - t - out_l, 884 - h, b + out_r, 884), *WHOLE))
        return ("x", cuts, pieces, round(b + out_r + up["v"].width - derive.ink_bounds(up, "v")[2]))
    u = "U" if base == "H" else "u.sc"
    ub = derive.stems_at(up, u, top - 10)[-1][1]
    mid = (derive.stems_at(up, u, top)[0][1] + ub) / 2
    pieces.append((u, (mid, top - 10, BIG, BIG), (ub, 0), (1, 1, round(b, 1), 0)))
    return ("c" if base == "H" else "s", cuts, pieces, round(b + up[u].width - ub))


def hwair_italic(up):
    """the italics' ƕ: h, its leg run round into v's right side"""
    import derive

    y = 420
    (l, _), (vl, _) = derive.stems_at(up, "h", y)[-1], derive.stems_at(up, "v", y)[0]
    return ("x", [(l - 60, -BIG, BIG, y)],
            [("v", ((vl - 40, -BIG, BIG, BIG), (-BIG, y, vl + 300, BIG)), (vl, 0), (1, 1, l, 0))],
            round(l + up["v"].width - vl))


def half_h(style, ch, up):
    """Ⱶ ⱶ.sc ⱶ: H's left stem with F's middle arm; ⱶ н's with f.sc's, 0.85 of
    its size, in the italics, whose н is cursive, h.sc's brought down to н's height"""
    import derive

    cursive = ch == "ⱶ" and "Italic" in style
    base = {"Ⱶ": "H", "ⱶ.sc": "h.sc", "ⱶ": "h.sc" if cursive else "uni043D"}[ch]
    f, lo, hi, room = ("F", 330, 1150, 130) if ch == "Ⱶ" else ("f.sc", 250, 860, 105 if ch == "ⱶ.sc" else 95)
    k = 0.85 if ch == "ⱶ" else 1
    (hl, hr), (gl, _) = (derive.stems_at(up, base, 300)[i] for i in (0, -1))
    fr = derive.stems_at(up, f, lo)[0][1]
    mid = round((hr + gl) / 2, 1)
    y0, y1 = derive.vertical_runs(up, base, mid)[0]
    f0, f1 = derive.vertical_runs(up, f, fr + 40)[1]
    end = max(derive.stems_at(up, f, y)[-1][1] for y in range(round(f0) - 100, round(f1) + 100, 10))
    ym = 442 if cursive else (y0 + y1) / 2
    pieces = [(f, (fr - 20, lo, end + 3, hi), (fr, (f0 + f1) / 2), (k, k, round(hr, 1), ym))]
    cuts = [(mid, -BIG, BIG, BIG)]
    if cursive:
        drop = 156
        (al, ar), (bl, br) = (derive.stems_at(up, base, y)[0] for y in (300, 700))
        cuts += [(-BIG, 300, BIG, BIG)]
        pieces += [(base, (-BIG, 700, mid, BIG), (0, 0), (1, 1, 0, -drop)),
                   ("poly", [(al, 299), (ar, 299), (br, 701 - drop), (bl, 701 - drop)], *WHOLE)]
    elif ch == "ⱶ":
        pieces.append(("rect", (hr - 20, y0, hr + k * (end - fr) - 20, y1), *WHOLE))
    return ("c" if ch == "Ⱶ" else "x" if ch == "ⱶ" else "s", cuts, pieces, round(hr + k * (end - fr) + room))


def hwair_recipes(style):
    """{ch: recipe} of a style's ȸ ȹ ƕ Ƕ Ⱶ ⱶ and the small caps ƕ ⱶ ɒ"""
    italic = "Italic" in style
    small_en = "h.sc" if italic else "uni043D"
    lower = OnBase(hwair_italic, "h", ("v",)) if italic else OnBase(partial(hwair, style, "ƕ", "h"), "h", ("v",))
    return {
        "ȸ": ("attach", "d", OnBase(partial(db_digraph, style), "d", ("p",))),
        "ȹ": ("attach", "q", OnBase(partial(qp_digraph, style), "q", ("p",))),
        "ƕ": ("attach", "h", lower),
        "Ƕ": ("attach", "H", OnBase(partial(hwair, style, "Ƕ", "H"), "H", ("U",))),
        "ƕ.sc": ("attach", "h.sc", OnBase(partial(hwair, style, "ƕ.sc", "h.sc"), "h.sc", ("u.sc",))),
        "Ⱶ": ("attach", "H", OnBase(partial(half_h, style, "Ⱶ"), "H", ("F",))),
        "ⱶ.sc": ("attach", "h.sc", OnBase(partial(half_h, style, "ⱶ.sc"), "h.sc", ("f.sc",))),
        "ⱶ": ("attach", small_en, OnBase(partial(half_h, style, "ⱶ"), small_en, ("f.sc",))),
        # from the capital: the Bold Italic's ɑ.sc turned had its foot's slope on top
        "ɒ.sc": ("enlarge", "uni2C70", ("O", "o.sc")),
    }


# Ȝ ȝ Ƿ ƿ ⱷ ⱸ and the small caps ȝ ƿ (2026-12-22, the designer: proofs/2026-12/
# p11-latin-yogh-wynn-2026-12-22.pdf), one table per style. yogh: where 3 is cut on its
# lower bowl, the tail's tip from 3's left edge, its depth and thickness;
# wynn: where the bowl's thinning side meets the stem, its thickness there
# (capital, small); notch: e cut where its end is this high, the cup's
# width, its hairline and its bottom's thickness, how high it ends, the room
# after it
OLD_LETTERS = {
    "Regular": {"yogh": (411, 60, -330, 46), "Ƿ": (90, 52), "ƿ": (-50, 48), "notch": (165, 310, 50, 62, 230, 70)},
    "Italic": {"yogh": (500, 20, -330, 46), "Ƿ": (90, 54), "ƿ.sc": (66, 48), "ƿ": (-50, 48), "notch": (165, 290, 46, 58, 230, 30)},
    "Bold": {"yogh": (411, 60, -330, 54), "Ƿ": (90, 60), "ƿ": (-50, 56), "notch": (175, 340, 60, 76, 240, 70)},
    "BoldItalic": {"yogh": (520, 20, -330, 54), "Ƿ": (90, 62), "ƿ": (-50, 56), "notch": (175, 320, 58, 74, 240, 30)},
}


def _heading(up, base, y, side):
    """dx per unit down of the last stroke's left (0) or right (1) edge at y"""
    import derive

    return (derive.stems_at(up, base, y - 0.5)[-1][side] - derive.stems_at(up, base, y + 8)[-1][side]) / 8.5


def _sweep(start, lean, end, slope, a=0.55, b=0.5):
    """the handles and end of a curve from start, heading down and `lean`
    aside, to end at `slope`"""
    (x0, y0), (x1, y1) = start, end
    down, across = a * (y0 - y1), b * (x0 - x1)
    return (x0 + lean * down, y0 - down), (x1 + across, y1 + slope * across), (x1, y1)


def yogh(style, up):
    """Ȝ: 3, as high as O, as far as its lower bowl's right side, from there a tail
    thinning to the left under the line"""
    import derive

    y, tip, depth, t = OLD_LETTERS[style]["yogh"]
    left = derive.ink_bounds(up, "three")[0]
    xi, xo = derive.stems_at(up, "three", y)[-1]
    x = left + tip
    outer = _sweep((xo, y), _heading(up, "three", y, 1), (x, depth), 0.20, 0.41 if "Bold" in style else 0.46)
    inner = _sweep((xi, y), _heading(up, "three", y, 0), (x, depth + t), 0.24)
    tail = [(xi + 9, y + 9), (xo - 9, y + 9), (xo, y), outer, (x, depth + t), (inner[1], inner[0], (xi, y))]
    k = round((derive.ink_bounds(up, "O")[3] - 4) / derive.ink_bounds(up, "three")[3], 4)
    whole = (0, 0), (k, k, 0, 0)
    return ("c", [], [("three", ((-BIG, y, BIG, BIG), (-BIG, -BIG, (left + xi) / 2, 605)), *whole), ("poly", tail, *whole)],
            round(k * up["three"].width))


def wynn(style, ch, base, foot, up):
    """Ƿ ƿ: P (p) with its bowl run thinning down to the stem; Ƿ's foot as
    deep as p's"""
    import derive

    meet, t = OLD_LETTERS[style][ch]
    box = derive.ink_bounds(up, base)
    k = {"P": 1, "p.sc": 0.725}.get(base)
    italic = base == "p" and "Italic" in style
    low = 300 * k if k else -300 if italic else meet - 60
    l, r = derive.stems_at(up, base, low)[0]
    # the bowl's right side, where it is furthest out
    y = max(range(round(0.4 * box[3]), round(0.8 * box[3]), 4), key=lambda v: derive.stems_at(up, base, v)[-1][1])
    xi, xo = derive.stems_at(up, base, y)[-1]
    end = r - 12
    slope, *bend = (0.5, 0.45, 0.4) if k else (0.3, 0.6, 0.55)  # the bowl's own curvature carried on
    outer = _sweep((xo, y), _heading(up, base, y, 1), (end, meet), slope, *bend)
    inner = _sweep((xi, y), _heading(up, base, y, 0), (end, meet + t), slope + 0.06, *bend)
    bowl = [(xi + 9, y + 9), (xo - 9, y + 9), (xo, y), outer, (end, meet + t), (inner[1], inner[0], (xi, y))]
    cuts = [(r, 90 * k if k else low, BIG, y)]
    pieces = [("poly", bowl, *WHOLE)]
    if italic:  # the stem's edge one line from above its foot to where the counter is furthest left
        c, at = min((derive.stems_at(up, base, v)[0][1], v) for v in range(250, 500, 2))
        cuts = [((c + xi) / 2, low, BIG, y)]
        pieces = [("clear", [(r, low), (c, at), (BIG, at), (BIG, low)], *WHOLE),
                  ("poly", [(l + 40, low), (r, low), (c, at), (l + 40, at)], *WHOLE), *pieces]
    if foot:
        at = 200 * k
        cuts.append((-BIG, -BIG, BIG, at))
        pieces += [(base, (-BIG, -BIG, BIG, at), (0, 0), (1, 1, 0, foot)),
                   ("poly", [(l, at + 1), (r, at + 1), (r, at - 1 + foot), (l, at - 1 + foot)], *WHOLE)]
    return ({"P": "c", "p": "x"}.get(base, "s"), cuts, pieces, up[base].width)


def tailless_phi(up):
    """ⱷ: φ from its left side over the top to its right, one curve under both bowls"""
    import math

    def round_from(p, handle, length):
        d = math.dist(p, handle)
        return tuple(round(a + (b - a) * length / d, 1) for a, b in zip(p, handle))

    def segments(contour, start):
        points = [*contour.points[start:], *contour.points[:start + 1]]
        out, handles = [(points[0].x, points[0].y)], []
        for p in points[1:]:
            handles.append((p.x, p.y))
            if p.type:
                out.append(tuple(handles) if len(handles) == 3 else handles[-1])
                handles = []
        return out

    body, counter = up["phi"].contours
    nodes = [i for i, p in enumerate(body.points) if p.type]
    ring = segments(body, min(nodes, key=lambda i: body.points[i].x))
    ends = [q[-1] if isinstance(q[0], tuple) else q for q in ring]
    right = max(range(len(ends)), key=lambda i: ends[i][0])
    low = [e for e in ends if -60 < e[1] < 10]
    mx, my = sum(e[0] for e in (min(low), max(low))) / 2, min(e[1] for e in low)
    (lx, ly), (rx, ry) = ends[0], ends[right]
    down, back = ring[right + 1][:2]
    if ends[right + 1] == max(low):  # one curve to the tail (the italics): its own handles
        back = (back[0], my)
    else:
        down, back = round_from((rx, ry), down, 0.55 * (ry - my)), (mx + 0.56 * (rx - mx), my)
    under = [(down, back, (mx, my)),
             ((mx - 0.58 * (mx - lx), my), round_from((lx, ly), ring[-1][1], 0.55 * (ly - my)), (lx, ly))]
    first = next(i for i, p in enumerate(counter.points) if p.type)
    return ("x", [], [("poly", [*ring[:right + 1], *under], *WHOLE), ("clear", segments(counter, first), *WHOLE)],
            up["phi"].width)


def notched_e(style, up):
    """ⱸ: e's end met by a small cup, a notch between them"""
    import derive

    high, w, h, t, top, room = OLD_LETTERS[style]["notch"]
    box = derive.ink_bounds(up, "e")
    xc = next(x for x in range(round(box[0] + 0.6 * (box[2] - box[0])), round(box[2]))
              if derive.vertical_runs(up, "e", x)[0][1] >= high)
    y0, y1 = derive.vertical_runs(up, "e", xc)[0]
    y0, y1 = round(y0, 1), round(y1, 1)
    foot, xm, xr = box[1], xc + 0.48 * w, xc + w
    cup = [(xc - 1, y1), (xc - 1, y0), (xc, y0), ((xc + 0.1 * w, y0 - 0.6 * (y0 - foot)), (xc + 0.26 * w, foot), (xm, foot)),
           ((xm + 0.34 * w, foot), (xr, 0.3 * top), (xr, top)), (xr - h, top),
           ((xr - h, 0.45 * top), (xm + 0.24 * w, foot + t), (xm, foot + t)),
           ((xc + 0.3 * w, foot + t), (xc + 0.12 * w, y1 - 0.5 * (y1 - foot - t)), (xc, y1))]
    return ("x", [(xc, -BIG, BIG, 370)], [("poly", cup, *WHOLE)], round(xr + room))


def old_letter_recipes(style):
    """{ch: recipe} of a style's Ȝ ȝ Ƿ ƿ ⱷ ⱸ and the small caps ȝ ƿ"""
    dep = -461 if "Italic" in style else -612
    return {
        "Ȝ": ("attach", "space", OnBase(partial(yogh, style), "three", ("O",))),
        "ȝ": ("enlarge", "uni021C", ("O", "o", -430, 890)),
        "Ƿ": ("attach", "P", OnBase(partial(wynn, style, "Ƿ", "P", dep), "P")),
        "ƿ": ("attach", "p", OnBase(partial(wynn, style, "ƿ", "p", 0), "p")),
        "ⱷ": ("attach", "space", OnBase(tailless_phi, "phi")),
        "ⱸ": ("attach", "e", OnBase(partial(notched_e, style), "e")),
        "ȝ.sc": ("enlarge", "uni021C", ("O", "o.sc")),
        # the Italic's enlarging makes the stem 18 heavier than p.sc's
        "ƿ.sc": ("attach", "p.sc", OnBase(partial(wynn, style, "ƿ.sc", "p.sc", -334), "p.sc")) if style == "Italic"
        else ("enlarge", "uni01F7", ("O", "o.sc")),
    }


# Ƅ ƅ Ƣ ƣ ƪ ƺ ƾ and the small caps ƅ ƣ (2026-12-22, the designer: proofs/2026-12/
# p11-latin-tone-six-oi-2026-12-22.pdf), one table per style.
# ƅ: ь's stem cut away over the first height, the rest over the second, b's
# ascender from the third; Ƣ ƣ: the light between the two stems; loop: ƪ's
# ring, its width, height and left side's thickness; ezh: ƺ, where ʒ's bowl is
# cut, how far right of ʒ's left edge the new bowl comes, its thickness and at
# what height, the connector's height and thickness, the curl's left side from
# ʒ's left edge, its thickness; bar: ƾ's, left and right of the stem
LAST_B = {
    "Regular": {"ƅ": (400, 640, 1000), "Ƣ": 250, "ƣ": 215, "loop": (540, 560, 118),
                "ezh": (400, 736, 190, 180, -75, 56, 20, 150), "bar": (150, 170)},
    "Italic": {"ƅ": (300, 570, 1000), "Ƣ": 250, "ƣ": 200, "loop": (510, 550, 112),
               "ezh": (230, 719, 165, 50, -125, 52, 20, 130), "bar": (150, 170)},
    "Bold": {"ƅ": (400, 640, 1000), "Ƣ": 240, "ƣ": 200, "loop": (640, 600, 190),
             "ezh": (400, 836, 295, 180, -75, 74, 0, 215), "bar": (150, 170)},
    "BoldItalic": {"ƅ": (330, 570, 1000), "Ƣ": 230, "ƣ": 190, "loop": (610, 590, 180),
                   "ezh": (230, 837, 250, 62, -125, 70, 20, 195), "bar": (140, 160)},
}


def _curve(nodes):
    """a "poly" piece's points through (x, y, heading in degrees), each arc's
    handles after Hobby (METAFONT's), an arc of a circle where it can be one"""
    import math

    out = [nodes[0][:2]]
    for (x0, y0, d0), (x1, y1, d1) in zip(nodes, nodes[1:]):
        chord, along = math.dist((x0, y0), (x1, y1)), math.atan2(y1 - y0, x1 - x0)
        a, b = math.radians(d0) - along, along - math.radians(d1)
        a, b = (math.remainder(v, math.tau) for v in (a, -b))
        b = -b
        f = math.sqrt(2) * (math.sin(a) - math.sin(b) / 16) * (math.sin(b) - math.sin(a) / 16) * (math.cos(a) - math.cos(b))
        c, d = (math.sqrt(5) - 1) / 2 * math.cos(a), (3 - math.sqrt(5)) / 2 * math.cos(b)
        c1, d1_ = (math.sqrt(5) - 1) / 2 * math.cos(b), (3 - math.sqrt(5)) / 2 * math.cos(a)
        r, s = chord * (2 + f) / (1 + c + d) / 3, chord * (2 - f) / (1 + c1 + d1_) / 3
        out.append(((x0 + r * math.cos(math.radians(d0)), y0 + r * math.sin(math.radians(d0))),
                    (x1 - s * math.cos(math.radians(d1)), y1 - s * math.sin(math.radians(d1))), (x1, y1)))
    return out


def tone_six_cap(up):
    """Ƅ: Ь, its top serif on the left only, as b's"""
    import derive

    r = derive.stems_at(up, "uni042C", 1000)[0][1]
    return ("c", [(r, 1100, BIG, BIG)], [], up["uni042C"].width)


def tone_six(style, up):
    """ƅ: ь's bowl and foot under b's ascender"""
    import derive

    low, over, high = LAST_B[style]["ƅ"]
    l, r = derive.stems_at(up, "uni044C", low)[0]
    bl, br = derive.stems_at(up, "b", high)[0]
    r = l + br - bl
    return ("x", [(-BIG, low, l + 100, BIG), (-BIG, over, BIG, BIG)],
            [("b", (-BIG, high, BIG, BIG), (bl, 0), (1, 1, l, 0)),
             ("poly", [(l, low - 1), (r, low - 1), (r, high + 1), (l, high + 1)], *WHOLE),
             ("counter", (-BIG, 0, BIG, over), *WHOLE)], up["uni044C"].width)


def oi(style, ch, base, depth, up):
    """Ƣ ƣ: Ɑ (q) on the baseline, a hairline from its top to a second stem
    going down to p's depth"""
    import derive

    light = LAST_B[style][ch]
    cap = ch == "Ƣ"
    l, r = derive.stems_at(up, base, 300 if cap else 5)[-1]
    foot = "H" if cap else base
    fl, fr = derive.stems_at(up, foot, 300 if cap else -200)[0]
    a, b = r + light, r + light + fr - fl
    top = 1434 if cap else 884
    y0 = derive.vertical_runs(up, "H", derive.ink_bounds(up, "H")[0] + 30)[-1][0] - 1434
    if cap:
        # the bowl's end carried level into the stem, no foot
        cuts = [(r, -BIG, BIG, 1200), (r, 1200, BIG, BIG)]
        right = b + up["H"].width - derive.stems_at(up, "H", 300)[-1][1]
        end = b + derive.ink_bounds(up, "H")[2] - derive.stems_at(up, "H", 300)[-1][1]
        mid = (fr + derive.stems_at(up, "H", 300)[-1][0]) / 2
        pieces = [("H", (-BIG, -BIG, mid, 200), (fl, 0), (1, 1, round(a, 1), depth)),
                  ("poly", [(a, 199 + depth), (b, 199 + depth), (b, top), (a, top)], *WHOLE),
                  ("rect", (l, 0, r, 60), *WHOLE)]
    else:
        cuts = [(l - 60, -BIG, BIG, 0), (-BIG, -BIG, BIG, -40)]
        right, end = b + up[base].width - fr, b
        pieces = [(base, (-BIG, -BIG, BIG, -40), (fl, 0), (1, 1, round(a, 1), 0)),
                  ("poly", [(a, -41), (b, -41), (b, top), (a, top)], *WHOLE)]
    pieces.append(("rect", (r - 20 if cap else derive.stems_at(up, base, 850)[-1][0], top + y0, end, top), *WHOLE))
    return ("c" if cap else "x", cuts, pieces, round(right))


def esh_loop(style, up):
    """ƪ: ʅ's stem and tail, run up into a ring on the left, as high as ʃ"""
    import derive

    w, h, side = LAST_B[style]["loop"]
    y = 200
    l, r = derive.stems_at(up, "uni0285", y)[0]
    top = derive.ink_bounds(up, "uni0283")[3]
    hair = 46 if "Bold" not in style else 56
    left, mid = r - w, r - 0.52 * w
    ym = top - 0.5 * h
    ring = _curve([(r, ym - 20, 90), (mid, top, 180), (left, ym, -90), (mid - 6, top - h, 0), (l + 20, top - h + 0.17 * h, 40)])
    cl, cr = left + side, l
    cx = (cl + cr) / 2
    hole = _curve([(cr, ym, 90), (cx, top - hair, 180), (cl, ym, -90), (cx, top - h + hair, 0), (cr, ym, 90)])
    return ("x", [(-BIG, y, BIG, BIG)],
            [("poly", [(l, y - 1), (r, y - 1), *ring, (l, top - h + 0.2 * h)], *WHOLE), ("clear", hole, *WHOLE)],
            up["uni0285"].width)


def ezh_tail(style, up):
    """ƺ: ʒ's top, a smaller bowl run back to the left under it and round into
    ʅ's tail"""
    import math

    import derive

    y, right, thick, ym, py, link, curl, side = LAST_B[style]["ezh"]
    xi, xo = derive.stems_at(up, "uni0292", y)[-1]
    left, low = derive.ink_bounds(up, "uni0292")[:2]
    right += left
    down = [math.degrees(math.atan2(-1, _heading(up, "uni0292", y, s))) for s in (0, 1)]
    # ʅ's tail from its lowest point on
    tail = up["uni0285"]
    ty = derive.ink_bounds(up, "uni0285")[1]
    tx = next(p.x for c in tail for p in c.points if p.type and p.y == min(q.y for q in c.points if q.type))
    t = derive.vertical_runs(up, "uni0285", tx)[0]
    k = 0.78  # ʅ's tail, its ball clear of the connector
    hair = k * (t[1] - t[0])
    rise = math.degrees(math.atan2(derive.vertical_runs(up, "uni0285", tx + 2)[0][1] - t[1], 2))  # its upper edge's there
    cx = left + curl + 0.5 * (right - left)
    bend = 205
    lx, ly = left + curl, low + 0.52 * (py - low)
    px = 0.45 * left + 0.55 * right  # the connector's middle
    dx, dy = link / 2 * math.sin(math.radians(bend)), -link / 2 * math.cos(math.radians(bend))
    outer = [(xo, y, down[1]), (right, ym, -90), (px - dx, py - dy, bend), (lx + side, ly - 10, -90), (cx, low + hair, rise)]
    inner = [(cx, low, 180), (lx, ly, 90), (px + dx, py + dy, bend - 180), (right - thick, ym, 90), (xi, y, down[0] + 180)]
    return ("x", [(-BIG, -BIG, BIG, y - 60 if y > 300 else y - 120), (xi - 40, -BIG, BIG, y)],
            [("poly", [(xi + 9, y + 9), (xo - 9, y + 9), *_curve(outer), *_curve(inner)], *WHOLE),
             ("uni0285", (tx - 1, -BIG, BIG, 0), (tx, ty), (k, k, round(cx, 1), low))],
            round(right + up["uni0292"].width - derive.ink_bounds(up, "uni0292")[2]))


def barred_inverted(style, up):
    """ƾ: ʖ with t's bar"""
    import derive

    a, b = LAST_B[style]["bar"]
    l, r = derive.stems_at(up, "uni0296", 1000)[0]
    y0, y1 = derive.vertical_runs(up, "t", derive.ink_bounds(up, "t")[0] + 40)[-1]
    return ("x", [], [("rect", (l - a, y0, r + b, y1), *WHOLE)], up["uni0296"].width)


def last_b_recipes(style):
    """{ch: recipe} of a style's Ƅ ƅ Ƣ ƣ ƪ ƺ ƾ and the small caps ƅ ƣ"""
    dep = -461 if "Italic" in style else -612
    return {
        "Ƅ": ("attach", "uni042C", OnBase(tone_six_cap, "uni042C")),
        "ƅ": ("attach", "uni044C", OnBase(partial(tone_six, style), "uni044C", ("b",))),
        "Ƣ": ("attach", "uni2C6D", OnBase(partial(oi, style, "Ƣ", "uni2C6D", dep), "uni2C6D", ("H",))),
        "ƣ": ("attach", "q", OnBase(partial(oi, style, "ƣ", "q", dep), "q", ("H",))),
        "ƪ": ("attach", "uni0285", OnBase(partial(esh_loop, style), "uni0285", ("uni0283",))),
        "ƺ": ("attach", "uni0292", OnBase(partial(ezh_tail, style), "uni0292", ("uni0285",))),
        "ƾ": ("attach", "uni0296", OnBase(partial(barred_inverted, style), "uni0296", ("t",))),
        "ƅ.sc": ("enlarge", "uni0184", ("O", "o.sc")),
        "ƣ.sc": ("enlarge", "uni01A2", ("O", "o.sc")),
    }


# Ỻ ỻ Ỽ ỽ Ỿ ỿ and their small caps (2026-12-22, the designer: proofs/2026-12/
# p11-latin-middle-welsh-2026-12-22.pdf), one table per style. Ỻ ỻ: how
# far the second letter stands from the first; bar: ỻ's, left and right of the
# stems. Ỽ ỽ: the ink's width, the upper end's x and height, the bowl's right
# side's height, its tip (x, y), all from the left edge. Ỿ ỿ: where the base is cut, the
# loop's foot, top, width (left of the
# diagonal), left side's thickness, where the diagonal starts to bend, how far
# right and at what height the hairline ends
WELSH = {
    "Regular": {"Ỻ": 400, "ỻ": 450, "bar": (130, 130),
                "Ỽ": (1035, 975, 1450, 535, 650, 950), "ỽ": (895, 850, 1496, 505, 540, 885),
                "ỽ.sc": (795, 755, 1052, 390, 505, 655),
                "Ỿ": (760, -16, 450, 350, 120, 330, 230, 130), "ỿ": (260, -630, -190, 330, 100, -270, 230, -440),
                "ỿ.sc": (560, -12, 335, 270, 100, 225, 180, 95)},
    "Italic": {"Ỻ": 370, "ỻ": 430, "bar": (130, 130),
               "Ỽ": (975, 930, 1450, 420, 500, 965), "ỽ": (830, 795, 1496, 385, 400, 900),
               "ỽ.sc": (745, 705, 1052, 305, 390, 665),
               "Ỿ": (760, -16, 430, 350, 115, 350, 230, 130), "ỿ": (20, -481, -90, 420, 95, -60, 170, -330),
               "ỿ.sc": (560, -12, 325, 270, 96, 265, 180, 95)},
    "Bold": {"Ỻ": 500, "ỻ": 540, "bar": (130, 130),
             "Ỽ": (1150, 1090, 1450, 535, 735, 875), "ỽ": (990, 930, 1496, 505, 615, 835),
             "ỽ.sc": (885, 835, 1052, 390, 585, 615),
             "Ỿ": (800, -16, 460, 410, 180, 310, 250, 130), "ỿ": (290, -630, -190, 380, 155, -270, 240, -440),
             "ỿ.sc": (610, -12, 345, 330, 145, 225, 190, 95)},
    "BoldItalic": {"Ỻ": 470, "ỻ": 520, "bar": (130, 130),
                   "Ỽ": (1080, 1025, 1450, 420, 560, 890), "ỽ": (930, 885, 1496, 385, 460, 850),
                   "ỽ.sc": (840, 795, 1052, 305, 455, 625),
                   "Ỿ": (790, -16, 440, 410, 170, 350, 240, 130), "ỿ": (20, -485, -80, 460, 150, -60, 180, -330),
                   "ỿ.sc": (600, -12, 335, 320, 140, 265, 190, 95)},
}


def _rounds(nodes):
    """_curve, an ellipse's quarter where it turns from level to upright or
    back: a narrow counter's side would bend in"""
    out = [nodes[0][:2]]
    for a, b in zip(nodes, nodes[1:]):
        if a[2] % 90 == b[2] % 90 == 0 and (a[2] - b[2]) % 180:
            out.append(_quarter(*a[:2], *b[:2], a[2] % 180 == 0, 0.58))
        else:
            out += _curve([a, b])[1:]
    return out


def _flat(points):
    return [q for p in points for q in (p if isinstance(p[0], tuple) else (p,))]


def _ribbon(nodes, t):
    """a "poly" piece's points of a stroke t thick through (x, y, heading in degrees)"""
    def side(s):
        return [(x - s * t / 2 * math.sin(math.radians(d)), y + s * t / 2 * math.cos(math.radians(d)), d) for x, y, d in nodes]
    return [*_curve(side(1)), *_curve([(x, y, d + 180) for x, y, d in reversed(side(-1))])]


def double_l(style, ch, first, base, up):
    """Ỻ I and L, ỻ l and l on common serifs, ỻ with a bar through both at ħ's height"""
    import derive

    dx = WELSH[style][ch]
    pieces = [(base, (-BIG, -BIG, BIG, BIG), (0, 0), (1, 1, dx, 0))]
    if ch == "ỻ":
        y, t = MARKS[style]["bar"][:2]
        l, r = derive.stems_at(up, base, y)[0]
        a, b = WELSH[style]["bar"]
        pieces.append(("rect", (round(l - a, 1), y - t / 2, round(r + dx + b, 1), y + t / 2), *WHOLE))
    return ("c" if ch == "Ỻ" else "x", [], pieces, up[base].width + dx)


def welsh_v(style, ch, base, up):
    """Ỽ ỽ: 6 with its bowl open at the top, on O's (o's) strokes"""
    import derive

    (left, low, *_), thick, hair = derive.strokes(up, base)
    w, xe, top, yr, xt, yt = WELSH[style][ch]
    right, cx = left + w, left + 0.52 * w
    yl = 0.40 * top
    end = (0.36 if "Bold" in style else 0.46) * thick  # the upper end, cut: heavier than a hairline (the designer)
    inside, tx, ty = right - 0.84 * thick, left + xt, yt

    def away(x, y, ex, ey, upright):
        """the heading at (x, y) of an arc on to (ex, ey), upright there: a
        little less than a circle's, so that it never bends in"""
        chord = math.degrees(math.atan2(ey - y, ex - x))
        return chord - 0.8 * math.remainder(upright - chord, 360)

    # the bowl's tip blunt and round, no spike (the designer)
    e = 0.15 * thick
    out, into = away(tx, ty, right, yr, -90) + 180, away(tx, ty, inside, yr - 10, -90)
    for _ in range(4):  # each arc from where the round end stops
        a, b = out - 90, into + 270
        tip = [(tx + e * math.cos(math.radians(d)), ty + e * math.sin(math.radians(d)), d + 90) for d in (a, (a + b) / 2, b)]
        out, into = away(*tip[0][:2], right, yr, -90) + 180, away(*tip[-1][:2], inside, yr - 10, -90)
    outer = [(left + xe, top, away(left + xe, top, left, yl, -90)), (left, yl, -90), (cx, low, 0), (right, yr, 90), *tip]
    x, y = left + xe + 0.2 * end, top - end
    inner = [(*tip[-1][:2], into), (inside, yr - 10, -90), (cx, low + hair, 180), (left + thick, yl, 90),
             (x, y, away(x, y, left + thick, yl, -90) + 180)]
    return ("c" if ch == "Ỽ" else "s" if ch.endswith(".sc") else "x", [(-BIG, -BIG, BIG, BIG)],
            [("poly", [*_rounds(outer), *_rounds(inner)[1:]], *WHOLE)], round(right + 0.9 * left))


def looped_y(style, ch, base, up):
    """Ỿ ỿ: Y's (y's) arms, the thin one run down round a loop on its left
    and back across itself, a hairline"""
    import derive

    y0, low, high, w, side, bend, out, yend = WELSH[style][ch]
    hair = derive.strokes(up, {"Ỿ": "O", "ỿ": "o"}.get(ch, "o.sc"))[2]
    runs = [derive.stems_at(up, base, y) for y in (y0, y0 + 60)]
    l, r = runs[0][-1]
    ml = (runs[1][-1][0] - l) / 60
    mr = (runs[1][-1][1] - r) / 60
    m = (ml + mr) / 2
    cuts, pieces = [(-BIG, -BIG, BIG, y0)], []
    if ch == "ỿ" and "Italic" in style:  # two stems: only the second cut, the first one's foot kept
        cuts = [(-BIG, -BIG, BIG, -60), (l - 20, -BIG, BIG, y0)]
    else:  # the thick arm run on into the thin one
        (a, b), (a1, b1) = runs[0][0], runs[1][0]
        ka, kb = (a1 - a) / 60, (b1 - b) / 60

        def meet(x, k):
            t = (l - x) / (k - ml)
            return x + k * t, y0 + t
        p, q = meet(a, ka), meet(b, kb)
        pieces.append(("poly", [(a - ka, y0 + 1), (b + kb, y0 + 1), q, (q[0] + 25, q[1]), (p[0] + 25, p[1]), p], *WHOLE))
    yb = bend
    xc = (l + r) / 2 + m * (yb - y0)
    ym = (low + high) / 2
    xm = xc + m * (ym - yb)
    a, b = xm - w, xm - w + side  # the loop's left side
    down = [(x + k * (yb - y0), yb, math.degrees(math.atan2(-1, -k))) for x, k in ((r, mr), (l, ml))]
    # the loop's end as thick as the diagonal (the italics' ỿ has a stem there), all along
    t = 1.1 * hair if ch == "ỿ" and "Italic" in style else (r - l) / math.hypot(1, m)
    # the counter's lowest and highest points between that side and the diagonal
    foot, head = (b + 0.45 * (xc - (r - l) / 2 + m * (y - yb) - b) for y in (low + hair, high - t))
    outer = [down[0], (xm - 0.52 * w, low, 180), (a, ym, 90), (head, high, 0)]
    inner = [(head, high - t, 180), (b, ym, -90), (foot, low + hair, 0), (*down[1][:2], down[1][2] + 180)]
    p0, p1, p2, p3 = _flat(_curve([(head, high - t / 2, 0), (xm + out, yend, -38)]))
    u = 0.42  # its node inside the diagonal: halfway it came on its edge, a crumb
    mid = [(1 - u) ** 3 * a + 3 * u * (1 - u) ** 2 * b + 3 * u * u * (1 - u) * c + u ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)]
    dx, dy = ((1 - u) ** 2 * (b - a) + 2 * u * (1 - u) * (c - b) + u * u * (d - c) for a, b, c, d in zip(p0, p1, p2, p3))
    turn = math.degrees(math.atan2(dy, dx))
    pieces += [("poly", [(l + ml, y0 + 1), (r + mr, y0 + 1), *_rounds(outer), *_rounds(inner)], *WHOLE),
               ("poly", _ribbon([(*p0, 0), (*mid, turn), (*p3, -38)], t), *WHOLE)]
    return ("c" if ch == "Ỿ" else "s" if ch.endswith(".sc") else "x", cuts, pieces, up[base].width)


def welsh_recipes(style):
    """{ch: recipe} of a style's Ỻ ỻ Ỽ ỽ Ỿ ỿ and the small caps ỻ ỽ ỿ"""
    return {
        "Ỻ": ("attach", "I", OnBase(partial(double_l, style, "Ỻ", "I", "L"), "I", ("L",))),
        "ỻ": ("attach", "l", OnBase(partial(double_l, style, "ỻ", "l", "l"), "l")),
        "Ỽ": ("attach", "O", OnBase(partial(welsh_v, style, "Ỽ", "O"), "O")),
        "ỽ": ("attach", "o", OnBase(partial(welsh_v, style, "ỽ", "o"), "o")),
        "Ỿ": ("attach", "Y", OnBase(partial(looped_y, style, "Ỿ", "Y"), "Y", ("O",))),
        "ỿ": ("attach", "y", OnBase(partial(looped_y, style, "ỿ", "y"), "y", ("o",))),
        "ỻ.sc": ("enlarge", "uni1EFA", ("O", "o.sc")),
        "ỽ.sc": ("attach", "o.sc", OnBase(partial(welsh_v, style, "ỽ.sc", "o.sc"), "o.sc")),
        "ỿ.sc": ("attach", "y.sc", OnBase(partial(looped_y, style, "ỿ.sc", "y.sc"), "y.sc", ("o.sc",))),
    }


def q_tail(l, r, t, y_cut, depth, bold=False, rsb=0):
    """ɋ Ɋ ɋ.sc (2026-12-22): q's stem, from where it stands alone under the
    bowl's crotch (cut higher, the bowl's end was cut open), into the
    retroflex tail; q's own descender and foot away"""
    return ([(l - 4, -BIG, BIG, y_cut), (-BIG, -BIG, BIG, -100)],
            [("poly", didot_retroflex_poly(l, r, y_cut + 10, 0, depth, 1.0, bold), (0, 0), (1, 1, 0, 0))],
            round(r + (366 if bold else 352) + rsb))


def hooked_q(style, ref, y_cut, rsb):
    """derive "hookcap"'s band for Ɋ (ref O) and ɋ.sc (o.sc): q without its
    descender brought to ref's weight and height, its stem to H's or h.sc's,
    then q_tail no deeper than ɋ's (Charis). The Italic's flat top, thinned
    to a point by the enlarging, q's share of the stem again (the designer:
    "a bit aggressive"): its width, how much lower, the notch beside the bowl."""
    small = ref == "o.sc"
    top = ((66, 14, 12) if small else (78, 34, 14)) if style == "Italic" else None
    return ("s" if small else "c", "o", ref, (-16, 1040 if small else 1434), ("n", "h.sc" if small else "H"), top,
            partial(q_tail, y_cut=y_cut, depth=402 if "Italic" in style else 420, bold="Bold" in style, rsb=rsb))

def didot_esh_curl_stroke(y_join=80, **kw):
    """Stroke callback wrapping didot_esh_curl_pieces so Italic/BoldItalic
    measure uni0283's live stem (l, r) at y_join before sidebearing shifts."""
    def _build(l, r, t):
        cuts = [(-BIG, -BIG, BIG, y_join)]
        pieces = didot_esh_curl_pieces(l, r, y_join=y_join, **kw)
        return cuts, pieces
    return _build


def palatal_tail_stroke(x_cut, cut_top=None, cuts=None, **kw):
    """Stroke callback wrapping palatal_tail so generated styles measure (y, t)
    from their own base's hairline at x_cut (across=True, pick=0)."""
    def _build(l, r, t):
        y = round((l + r) / 2, 1)
        if cuts is not None:
            cs = list(cuts)
        elif cut_top is None:
            cs = []
        else:
            cs = [(x_cut, -BIG, BIG, cut_top)]
        _, _, pieces = palatal_tail(x_cut, y, t, **kw)
        return cs, pieces
    return _build


def didot_chevron_poly(direction, cx, cy, w, h, t):
    """Crisp 7-point geometric chevron matching Myia's less/greater: exact
    perpendicular arm thickness t, flat mitered tip (no needle), perpendicular
    open ends, outer bounding box [cx - w/2, cx + w/2] x [cy - h/2, cy + h/2]."""
    import math

    # Build canonical left-pointing chevron centred at (0, 0) with box (bw, bh)
    bw, bh = (w, h) if direction in ("left", "right") else (h, w)
    hh = bh / 2
    th0 = math.atan2(hh, bw)
    dx = bw - (t / 2) * math.sin(th0)
    dy = hh - (t / 2) * math.cos(th0)
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    x_tip = -bw / 2
    d_tip = (t / 2) / ux
    x_in = x_tip + (t / 2) / uy
    pts = [
        (x_tip, -d_tip),
        (x_tip, d_tip),
        (x_tip + dx - (t / 2) * uy, dy + (t / 2) * ux),
        (x_tip + dx + (t / 2) * uy, dy - (t / 2) * ux),
        (x_in, 0.0),
        (x_tip + dx + (t / 2) * uy, -dy + (t / 2) * ux),
        (x_tip + dx - (t / 2) * uy, -dy - (t / 2) * ux),
    ]
    if direction == "left":
        out = [(cx + x, cy + y) for x, y in pts]
    elif direction == "right":
        out = [(cx - x, cy + y) for x, y in pts]
    elif direction == "up":
        out = [(cx + y, cy - x) for x, y in pts]
    elif direction == "down":
        out = [(cx - y, cy + x) for x, y in pts]
    else:
        raise ValueError(f"unknown chevron direction: {direction}")
    return [(round(x, 1), round(y, 1)) for x, y in out]


def didot_cross_poly(cx, cy, size, t):
    """Exact 12-point 45-degree diagonal cross polygon with perpendicular arm
    width t and outer bounding box [cx - size/2, cx + size/2] x [cy - size/2, cy + size/2]."""
    import math

    s = t / math.sqrt(2)
    h = s / 2
    r = size / 2 - h
    pts = [
        (cx, cy + s),
        (cx + r - h, cy + r + h),
        (cx + r + h, cy + r - h),
        (cx + s, cy),
        (cx + r + h, cy - r + h),
        (cx + r - h, cy - r - h),
        (cx, cy - s),
        (cx - r + h, cy - r - h),
        (cx - r - h, cy - r + h),
        (cx - s, cy),
        (cx - r - h, cy + r - h),
        (cx - r + h, cy + r + h),
    ]
    return [(round(x, 1), round(y, 1)) for x, y in pts]


def didot_left_arrow_poly(x_tip, x_end, cy, head_w, head_hh, shaft_t, barb_back=0.835):
    """7-point left arrow polygon matching Myia's uni2190 (←) proportions."""
    ht = shaft_t / 2
    x_barb = x_tip + head_w * barb_back
    x_wing = x_tip + head_w
    pts = [
        (x_end, cy + ht),
        (x_end, cy - ht),
        (x_barb, cy - ht),
        (x_wing, cy - head_hh),
        (x_tip, cy),
        (x_wing, cy + head_hh),
        (x_barb, cy + ht),
    ]
    return [(round(x, 1), round(y, 1)) for x, y in pts]


def spacing_mod_geometric(bold=False):
    """Pure geometric Spacing Modifier Letters (22 glyphs) at the style's
    uniform stroke weight so Bold/BoldItalic keep horizontal and vertical
    bars equal and Italic/BoldItalic slant cleanly from the upright frame."""
    def _rect(x0, y0, x1, y1):
        return ("rect", (round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)), (0, 0), (1, 1, 0, 0))

    def _poly(pts):
        return ("poly", pts, (0, 0), (1, 1, 0, 0))

    def _make(pieces, adv):
        return ("attach", "space", ("x", [], pieces, adv))

    # Stroke weights & advances scaled cleanly for Regular/Italic vs Bold/BoldItalic
    t_arr = 92 if bold else 68
    t_larr = 76 if bold else 58
    t_tack = 88 if bold else 64
    t_cross = 98 if bold else 72
    t_dep = 102 if bold else 76
    t_eq = 92 if bold else 68
    t_cor = 98 if bold else 72
    t_shf = 94 if bold else 68
    t_la = 88 if bold else 64

    w_ah = 840 if bold else 800       # ˂ ˃
    w_av = 780 if bold else 740       # ˄ ˅
    w_lav = 540 if bold else 500      # ˯ ˰
    w_lah = 580 if bold else 540      # ˱ ˲
    w_tk = 600 if bold else 560       # ˔ ˕ ˖
    w_cr = 720 if bold else 680       # ˟
    w_dp = 680 if bold else 640       # ˪ ˫
    w_eq = 700 if bold else 660       # ˭
    w_co = 580 if bold else 540       # ˹ ˺ ˻ ˼
    w_sh = 820 if bold else 780       # ˽ ˾
    w_la = 980 if bold else 960       # ˿

    tk_l, tk_r = (80, w_tk - 80)
    tk_cx = w_tk / 2
    tk_b, tk_t = (246, 646)
    tk_cy = (tk_b + tk_t) / 2

    dp_l, dp_r = (100, w_dp - 100)
    dp_b, dp_t = (160, 724)
    dp_cy = (dp_b + dp_t) / 2

    eq_l, eq_r = (80, w_eq - 80)

    co_l, co_r = (80, w_co - 80)
    hi_b, hi_t = (860, 1360)
    lo_b, lo_t = (-220, 280)

    sh_l, sh_r = (80, w_sh - 80)
    sh_b, sh_t = (-320, -60)

    return {
        # Raised arrowheads (U+02C2-02C5)
        "˂": _make([_poly(didot_chevron_poly("left", w_ah / 2, 1130, 620, 560, t_arr))], w_ah),
        "˃": _make([_poly(didot_chevron_poly("right", w_ah / 2, 1130, 620, 560, t_arr))], w_ah),
        "˄": _make([_poly(didot_chevron_poly("up", w_av / 2, 1140, 560, 580, t_arr))], w_av),
        "˅": _make([_poly(didot_chevron_poly("down", w_av / 2, 1140, 560, 580, t_arr))], w_av),
        # Low arrowheads (U+02EF-02F2)
        "˯": _make([_poly(didot_chevron_poly("down", w_lav / 2, -270, 340, 340, t_larr))], w_lav),
        "˰": _make([_poly(didot_chevron_poly("up", w_lav / 2, -270, 340, 340, t_larr))], w_lav),
        "˱": _make([_poly(didot_chevron_poly("left", w_lah / 2, -270, 380, 300, t_larr))], w_lah),
        "˲": _make([_poly(didot_chevron_poly("right", w_lah / 2, -270, 380, 300, t_larr))], w_lah),
        # Tacks and plus (U+02D4-02D6), harmonised with ˗ (U+02D7) at y=446
        "˔": _make([_rect(tk_l, tk_b, tk_r, tk_b + t_tack),
                    _rect(tk_cx - t_tack / 2, tk_b, tk_cx + t_tack / 2, tk_t)], w_tk),
        "˕": _make([_rect(tk_l, tk_t - t_tack, tk_r, tk_t),
                    _rect(tk_cx - t_tack / 2, tk_b, tk_cx + t_tack / 2, tk_t)], w_tk),
        "˖": _make([_rect(tk_l, tk_cy - t_tack / 2, tk_r, tk_cy + t_tack / 2),
                    _rect(tk_cx - t_tack / 2, tk_b, tk_cx + t_tack / 2, tk_t)], w_tk),
        # Cross accent (U+02DF)
        "˟": _make([_poly(didot_cross_poly(w_cr / 2, 1170, 480, t_cross))], w_cr),
        # Yin/Yang departing tone marks (U+02EA-02EB)
        "˪": _make([_rect(dp_l, dp_b, dp_l + t_dep, dp_t),
                    _rect(dp_l, dp_b, dp_r, dp_b + t_dep)], w_dp),
        "˫": _make([_rect(dp_l, dp_b, dp_l + t_dep, dp_t),
                    _rect(dp_l, dp_cy - t_dep / 2, dp_r, dp_cy + t_dep / 2)], w_dp),
        # Unaspirated (U+02ED): high short equals
        "˭": _make([_rect(eq_l, 960, eq_r, 960 + t_eq),
                    _rect(eq_l, 1240 - t_eq, eq_r, 1240)], w_eq),
        # High/low tone corner brackets (U+02F9-02FC)
        "˹": _make([_rect(co_l, hi_b, co_l + t_cor, hi_t),
                    _rect(co_l, hi_t - t_cor, co_r, hi_t)], w_co),
        "˺": _make([_rect(co_r - t_cor, hi_b, co_r, hi_t),
                    _rect(co_l, hi_t - t_cor, co_r, hi_t)], w_co),
        "˻": _make([_rect(co_l, lo_b, co_l + t_cor, lo_t),
                    _rect(co_l, lo_b, co_r, lo_b + t_cor)], w_co),
        "˼": _make([_rect(co_r - t_cor, lo_b, co_r, lo_t),
                    _rect(co_l, lo_b, co_r, lo_b + t_cor)], w_co),
        # Shelf and open shelf (U+02FD-02FE)
        "˽": _make([_rect(sh_l, sh_b, sh_r, sh_b + t_shf),
                    _rect(sh_l, sh_b, sh_l + t_shf, sh_t),
                    _rect(sh_r - t_shf, sh_b, sh_r, sh_t)], w_sh),
        "˾": _make([_rect(sh_l, sh_b, sh_r, sh_b + t_shf),
                    _rect(sh_l, sh_b, sh_l + t_shf, sh_t)], w_sh),
        # Low left arrow (U+02FF)
        "˿": _make([_poly(didot_left_arrow_poly(70, w_la - 70, -250,
                                                290 if bold else 260,
                                                190 if bold else 170, t_la))], w_la),
    }


@dataclass(frozen=True)
class ShiftMark:
    """Measure `glyph`'s live ink bounds in the current style's upright frame,
    optionally clip left/right half at its horizontal centre, scale by `scale`,
    centre horizontally in `advance`, and place vertically by `y_bot` or `y_mid`."""

    glyph: str
    advance: float
    scale: float = 1.0
    y_bot: float | None = None
    y_mid: float | None = None
    y_top: float | None = None
    dx: float = 0.0
    clip_half: str | None = None  # "left" or "right"

    def __call__(self, up, source=None, name=None):
        import derive

        x0, y0, x1, y1 = derive.ink_bounds(up, self.glyph)
        cx = (x0 + x1) / 2
        if self.clip_half == "right":
            clip = (cx, -BIG, BIG, BIG)
            px = (cx + x1) / 2
        elif self.clip_half == "left":
            clip = (-BIG, -BIG, cx, BIG)
            px = (x0 + cx) / 2
        else:
            clip = (-BIG, -BIG, BIG, BIG)
            px = cx
        if self.y_bot is not None:
            py, ty = y0, self.y_bot
        elif self.y_top is not None:
            py, ty = y1, self.y_top
        else:
            py, ty = (y0 + y1) / 2, self.y_mid
        piece = (self.glyph, clip, (round(px, 1), round(py, 1)),
                 (self.scale, self.scale, round(self.advance / 2 + self.dx, 1), round(ty, 1)))
        return ("x", [], [piece], self.advance)


@dataclass(frozen=True)
class DoubleMark:
    """Two copies of `glyph` (matching hungarumlaut's pitch) scaled and centred
    horizontally in `advance`, bottom at `y_bot`."""

    glyph: str
    advance: float
    pitch: float
    scale: float = 0.90
    y_bot: float = 550

    def __call__(self, up, source=None, name=None):
        import derive

        x0, y0, x1, _ = derive.ink_bounds(up, self.glyph)
        cx = (x0 + x1) / 2
        half = self.pitch * self.scale / 2
        mid = self.advance / 2
        clip = (-BIG, -BIG, BIG, BIG)
        pieces = [
            (self.glyph, clip, (round(cx, 1), round(y0, 1)),
             (self.scale, self.scale, round(mid - half, 1), round(self.y_bot, 1))),
            (self.glyph, clip, (round(cx, 1), round(y0, 1)),
             (self.scale, self.scale, round(mid + half, 1), round(self.y_bot, 1))),
        ]
        return ("x", [], pieces, self.advance)


@dataclass(frozen=True)
class RaisedColon:
    """Modifier letter raised colon (U+02F8): two copies of the style's own
    period centred horizontally in `advance` (or period's width), bottom dot
    bottom at y_bot and top dot top at y_top."""

    y_bot: float = 480
    y_top: float = 1434
    advance: float | None = None

    def __call__(self, up, source=None, name=None):
        import derive

        x0, y0, x1, y1 = derive.ink_bounds(up, "period")
        cx = (x0 + x1) / 2
        w = self.advance if self.advance is not None else up["period"].width
        clip = (-BIG, -BIG, BIG, BIG)
        pieces = [
            ("period", clip, (round(cx, 1), round(y0, 1)), (1, 1, round(w / 2, 1), round(self.y_bot, 1))),
            ("period", clip, (round(cx, 1), round(y1, 1)), (1, 1, round(w / 2, 1), round(self.y_top, 1))),
        ]
        return ("x", [], pieces, w)


def spacing_mod_mark_recipes(bold=False):
    """Callable-band recipes for the 13 mark-derived Spacing Modifier Letters
    (Italic, Bold, BoldItalic), measuring each style's own unslanted marks."""
    dw = 40 if bold else 0
    return {
        "ʾ": ("attach", "space", ShiftMark("ring", 440 + dw, scale=1.14, y_bot=920, clip_half="right")),
        "ʿ": ("attach", "space", ShiftMark("ring", 440 + dw, scale=1.14, y_bot=920, clip_half="left")),
        "˒": ("attach", "space", ShiftMark("ring", 440 + dw, scale=1.10, y_mid=442, clip_half="right")),
        "˓": ("attach", "space", ShiftMark("ring", 440 + dw, scale=1.10, y_mid=442, clip_half="left")),
        "ˍ": ("attach", "space", ShiftMark("macron", 740 + dw, scale=1.0, y_mid=-216)),
        "ˎ": ("attach", "space", ShiftMark("grave", 460 + dw, scale=0.90, y_bot=-440)),
        "ˏ": ("attach", "space", ShiftMark("acute", 460 + dw, scale=0.90, y_bot=-440)),
        "˴": ("attach", "space", ShiftMark("grave", 460 + dw, scale=0.90, y_bot=550)),
        "˵": ("attach", "space", DoubleMark("grave", 700 + dw, pitch=295 if bold else 286, scale=0.90, y_bot=550)),
        "˶": ("attach", "space", ShiftMark("hungarumlaut", 700 + dw, scale=0.90, y_bot=550)),
        "˷": ("attach", "space", ShiftMark("tilde", 720 + dw, scale=0.90, y_mid=-188)),
        "ˬ": ("attach", "space", ShiftMark("caron", 680 + dw, scale=0.90, y_bot=-440)),
        "˸": ("attach", "space", RaisedColon(y_bot=480, y_top=1450 if bold else 1434,
                                             advance=576 if bold else None)),
    }


def didot_circle_poly(cx, cy, r):
    """4-point cubic circle centred at (cx, cy) with radius r and exact extrema."""
    k = 0.5523 * r
    return [
        (round(cx, 1), round(cy - r, 1)),
        ((round(cx + k, 1), round(cy - r, 1)),
         (round(cx + r, 1), round(cy - k, 1)),
         (round(cx + r, 1), round(cy, 1))),
        ((round(cx + r, 1), round(cy + k, 1)),
         (round(cx + k, 1), round(cy + r, 1)),
         (round(cx, 1), round(cy + r, 1))),
        ((round(cx - k, 1), round(cy + r, 1)),
         (round(cx - r, 1), round(cy + k, 1)),
         (round(cx - r, 1), round(cy, 1))),
        ((round(cx - r, 1), round(cy - k, 1)),
         (round(cx - k, 1), round(cy - r, 1)),
         (round(cx, 1), round(cy - r, 1))),
    ]


def didot_tone_c_poly(side, x0, x1, y0, y1, t):
    """Uniform-stroke sideways U (⊂ for side='left', ⊃ for side='right') for
    Chinese corner tone marks (U+A700-A707), with exact cubic semicircles and
    flat vertical caps."""
    k = 0.5523
    cy = (y0 + y1) / 2
    ro = (y1 - y0) / 2
    ri = ro - t
    xc = x0 + ro
    pts = [
        (x1, y1),
        (xc, y1),
        ((xc - k * ro, y1), (x0, cy + k * ro), (x0, cy)),
        ((x0, cy - k * ro), (xc - k * ro, y0), (xc, y0)),
        (x1, y0),
        (x1, y0 + t),
        (xc, y0 + t),
        ((xc - k * ri, y0 + t), (x0 + t, cy - k * ri), (x0 + t, cy)),
        ((x0 + t, cy + k * ri), (xc - k * ri, y1 - t), (xc, y1 - t)),
        (x1, y1 - t),
    ]
    if side == "right":
        mx = x0 + x1

        def flip(pt):
            return (round(mx - pt[0], 1), round(pt[1], 1))

        out = []
        for item in pts:
            if isinstance(item[0], tuple):
                out.append((flip(item[0]), flip(item[1]), flip(item[2])))
            else:
                out.append(flip(item))
        return out
    out = []
    for item in pts:
        if isinstance(item[0], tuple):
            out.append(tuple((round(p[0], 1), round(p[1], 1)) for p in item))
        else:
            out.append((round(item[0], 1), round(item[1], 1)))
    return out


def didot_diag_bar_poly(cx, cy, length, t, angle_deg=45):
    """Exact 4-point rotated rectangle centred at (cx, cy) with perpendicular
    width t and flat perpendicular ends."""
    import math

    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    nx, ny = -uy, ux
    hl, ht = length / 2, t / 2
    pts = [
        (cx - hl * ux - ht * nx, cy - hl * uy - ht * ny),
        (cx + hl * ux - ht * nx, cy + hl * uy - ht * ny),
        (cx + hl * ux + ht * nx, cy + hl * uy + ht * ny),
        (cx - hl * ux + ht * nx, cy - hl * uy + ht * ny),
    ]
    return [(round(x, 1), round(y, 1)) for x, y in pts]


def modifier_tone_geometric(bold=False, tone_bar_dx=0.0, include_tone_bars=True):
    """Pure geometric Modifier Tone Letters (U+A700-A71A, 27 glyphs):
    Chinese tone corner marks (꜀-꜇), dotted and left-stem Chao tone bars
    (꜈-꜖, harmonized with tone_bars.py's ˥-˩), and Chinantec marks (ꜗ-ꜚ).
    `tone_bar_dx` offsets ꜈-꜖ horizontally in the upright frame before Bold
    Italic's shear about XH/2 so they land on the exact y=0 slant of ˥-˩."""
    def _rect(x0, y0, x1, y1):
        return ("rect", (round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)), (0, 0), (1, 1, 0, 0))

    def _poly(pts):
        return ("poly", pts, (0, 0), (1, 1, 0, 0))

    def _make(pieces, adv):
        return ("attach", "space", ("x", [], pieces, adv))

    out = {}

    # 1. Chinese tone corner marks (U+A700-A707): harmonized with ˹ ˺ ˻ ˼
    w_cn = 540 if bold else 500
    t_cn = 96 if bold else 74
    t_cb = 90 if bold else 70
    cx0, cx1 = (70, w_cn - 70) if bold else (60, w_cn - 60)
    lo_y0, lo_y1 = (-195, 195) if bold else (-180, 180)
    hi_y0, hi_y1 = (1070, 1460) if bold else (1099, 1459)
    gap_cb = 100 if bold else 110
    inset_cb = 24
    for ch, side, y0, y1, yang in (
        ("꜀", "left", lo_y0, lo_y1, False),
        ("꜁", "left", lo_y0, lo_y1, True),
        ("꜂", "left", hi_y0, hi_y1, False),
        ("꜃", "left", hi_y0, hi_y1, True),
        ("꜄", "right", hi_y0, hi_y1, False),
        ("꜅", "right", hi_y0, hi_y1, True),
        ("꜆", "right", lo_y0, lo_y1, False),
        ("꜇", "right", lo_y0, lo_y1, True),
    ):
        pieces = [_poly(didot_tone_c_poly(side, cx0, cx1, y0, y1, t_cn))]
        if yang:
            bx0 = cx0 + inset_cb if side == "left" else cx0
            bx1 = cx1 if side == "left" else cx1 - inset_cb
            by1 = y0 - gap_cb
            pieces.append(_rect(bx0, by1 - t_cb, bx1, by1))
        out[ch] = _make(pieces, w_cn)

    # 2. Dotted & left-stem Chao tone bars (U+A708-A716), matching tone_bars.py
    if include_tone_bars:
        w_tb = 560
        if bold:
            tb_l, tb_r, tb_b, tb_t, tb_w = (105, 499, -4, 1438, 140)
            dot_r, dot_gap = (95, 96)
        else:
            tb_l, tb_r, tb_b, tb_t, tb_w = (120, 484, 0, 1434, 98)
            dot_r, dot_gap = (76, 130)
        dx = tone_bar_dx
        # Right-stem x = [tb_r - tb_w, tb_r]; left-stem exact mirror in w_tb
        rs_x0, rs_x1 = (tb_r - tb_w + dx, tb_r + dx)
        ls_x0, ls_x1 = (w_tb - tb_r + dx, w_tb - tb_r + tb_w + dx)
        lbar_x1 = w_tb - tb_l + dx
        dot_rx = rs_x0 - dot_gap - dot_r
        dot_lx = ls_x1 + dot_gap + dot_r
        dot_step = ((tb_t - dot_r) - (tb_b + dot_r)) / 4
        bar_step = (tb_t - tb_b - tb_w) / 4
        for i in range(5):
            dy_c = (tb_t - dot_r) - i * dot_step
            by0 = round(tb_t - tb_w - i * bar_step)
            out[chr(0xA708 + i)] = _make([
                _rect(rs_x0, tb_b, rs_x1, tb_t),
                _poly(didot_circle_poly(dot_rx, dy_c, dot_r)),
            ], w_tb)
            out[chr(0xA70D + i)] = _make([
                _rect(ls_x0, tb_b, ls_x1, tb_t),
                _poly(didot_circle_poly(dot_lx, dy_c, dot_r)),
            ], w_tb)
            out[chr(0xA712 + i)] = _make([
                _rect(ls_x0, tb_b, ls_x1, tb_t),
                _rect(ls_x0 + tb_w / 2, by0, lbar_x1, by0 + tb_w),
            ], w_tb)

    # 3. Chinantec tone marks (U+A717-A71A): shared dot radius with ꜈-꜑
    t_ch = 126 if bold else 92
    r_ch = 95 if bold else 76
    gap_ch = 75 if bold else 90
    # ꜗ (U+A717) DOT VERTICAL BAR
    w_17 = 530 if bold else 480
    span_17 = 2 * r_ch + gap_ch + t_ch
    x_dot_17 = (w_17 - span_17) / 2 + r_ch
    x_bar_17 = x_dot_17 + r_ch + gap_ch
    out["ꜗ"] = _make([
        _poly(didot_circle_poly(x_dot_17, 1220, r_ch)),
        _rect(x_bar_17, 940, x_bar_17 + t_ch, 1500),
    ], w_17)
    # ꜘ (U+A718) DOT SLASH
    w_18 = 660 if bold else 620
    off_18 = (t_ch / 2 + (80 if bold else 90) + r_ch) / 1.41421356
    out["ꜘ"] = _make([
        _poly(didot_diag_bar_poly(w_18 / 2, 1220, 560, t_ch, 45)),
        _poly(didot_circle_poly(w_18 / 2 - off_18, 1220 + off_18, r_ch)),
    ], w_18)
    # ꜙ (U+A719) DOT HORIZONTAL BAR
    w_19 = 740 if bold else 700
    hb_l, hb_r = (80, w_19 - 80) if bold else (70, w_19 - 70)
    hb_y0 = 1020 if bold else 1040
    hb_y1 = hb_y0 + t_ch
    out["ꜙ"] = _make([
        _rect(hb_l, hb_y0, hb_r, hb_y1),
        _poly(didot_circle_poly(w_19 / 2, hb_y1 + gap_ch + r_ch, r_ch)),
    ], w_19)
    # ꜚ (U+A71A) LOWER RIGHT CORNER ANGLE
    out["ꜚ"] = _make([
        _rect(hb_l, hb_y0, hb_r, hb_y1),
        _rect(hb_r - t_ch, hb_y0, hb_r, 1450 if bold else 1440),
    ], w_19)

    return out


def modifier_tone_mark_recipes(bold=False, italic=False):
    """Callable-band recipes for the 3 exclamation-derived Modifier Tone
    Letters (U+A71D-A71F: ꜝ ꜞ ꜟ), measuring each style's own unslanted
    exclam / exclamdown. In slanted styles, horizontal compensation keeps the
    raised/low ink optically centred inside its advance box."""
    adv = 500 if bold else 440
    return {
        "ꜝ": ("attach", "space", ShiftMark("exclam", adv, scale=0.58, y_bot=650,
                                            dx=-45 if italic else 0)),
        "ꜞ": ("attach", "space", ShiftMark("exclamdown", adv, scale=0.58, y_bot=535,
                                            dx=-30 if italic else 0)),
        "ꜟ": ("attach", "space", ShiftMark("exclamdown", adv, scale=0.58, y_top=180,
                                            dx=120 if italic else 0)),
    }


def didot_double_bar_pieces(l, r, y1, y2, over=190, t=56):
    """Two horizontal crossbars across stem [l, r] at y1 and y2 (𝼋 𝼌)."""
    x0, x1 = round(l - over, 1), round(r + over, 1)
    ht = t / 2.0
    return [
        ("rect", (x0, round(y1 - ht, 1), x1, round(y1 + ht, 1)), (0, 0), (1, 1, 0, 0)),
        ("rect", (x0, round(y2 - ht, 1), x1, round(y2 + ht, 1)), (0, 0), (1, 1, 0, 0)),
    ]


def didot_double_bar_stroke(y1, y2, over=190, t=56):
    """Stroke callback wrapping didot_double_bar_pieces so Italic/Bold/BI
    measure their own live stem [l, r]."""
    def _build(l, r, _t):
        return [], didot_double_bar_pieces(l, r, y1, y2, over=over, t=t)
    return _build


def didot_exclam_retroflex_pieces(cx, w_stem=105, y_cap_top=226, y_base=0,
                                  depth=420, sx=0.72, bold=False):
    """Rounded top cap + Didot retroflex hook for 𝼊 (U+1DF0A), replacing
    exclam's bottom dot while staying aligned under the upper stroke."""
    k = 0.5523
    l = round(cx - w_stem / 2.0, 1)
    r = round(cx + w_stem / 2.0, 1)
    rx = w_stem / 2.0
    ry = round(w_stem * 0.52, 1)
    y_join = round(y_cap_top - ry, 1)
    y_ov = round(y_join - 24, 1)
    cap = [
        (l, y_ov),
        (l, y_join),
        ((l, round(y_join + k * ry, 1)),
         (round(cx - k * rx, 1), round(y_cap_top, 1)),
         (round(cx, 1), round(y_cap_top, 1))),
        ((round(cx + k * rx, 1), round(y_cap_top, 1)),
         (r, round(y_join + k * ry, 1)),
         (r, y_join)),
        (r, y_ov),
    ]
    return [
        ("poly", cap, (0, 0), (1, 1, 0, 0)),
        ("poly", didot_retroflex_poly(l, r, y_join + 4, y_base, depth, sx=sx, bold=bold),
         (0, 0), (1, 1, 0, 0)),
    ]


def _trill_half_wave_right(x0, x_c, y_top, y_dip, hair, t_cusp, overlap=16):
    """Right descending half of arch 1 from horizontal apex x0 into vertical
    cusp stem centered at x_c (bottom at y_dip)."""
    k = 0.5523
    x_cl = round(x_c - t_cusp / 2.0, 1)
    x_cr = round(x_c + t_cusp / 2.0, 1)
    y_in = y_top - hair
    dx_o = x_cr - x0
    dy_o = y_top - y_dip
    dx_i = x_cl - x0
    dy_i = y_in - y_dip
    return [
        (round(x0 - overlap, 1), round(y_top, 1)),
        (round(x0, 1), round(y_top, 1)),
        ((round(x0 + k * dx_o, 1), round(y_top, 1)),
         (x_cr, round(y_dip + k * dy_o, 1)),
         (x_cr, round(y_dip, 1))),
        (x_cl, round(y_dip, 1)),
        ((x_cl, round(y_dip + k * dy_i, 1)),
         (round(x0 + k * dx_i, 1), round(y_in, 1)),
         (round(x0, 1), round(y_in, 1))),
        (round(x0 - overlap, 1), round(y_in, 1)),
    ]


def _trill_full_arch(x_l, x_r, y_top, y_dip, hair, t_left, t_right):
    """Complete smooth Didot trill arch spanning from left cusp center x_l to
    right cusp center x_r, with vertical feet at y_dip and hairline top y_top."""
    k = 0.5523
    xl_o = round(x_l - t_left / 2.0, 1)
    xl_i = round(x_l + t_left / 2.0, 1)
    xr_i = round(x_r - t_right / 2.0, 1)
    xr_o = round(x_r + t_right / 2.0, 1)
    xm_o = round((xl_o + xr_o) / 2.0, 1)
    xm_i = round((xl_i + xr_i) / 2.0, 1)
    y_in = y_top - hair
    dy_o = y_top - y_dip
    dy_i = y_in - y_dip
    return [
        (xl_o, round(y_dip, 1)),
        ((xl_o, round(y_dip + k * dy_o, 1)),
         (round(xm_o - k * (xm_o - xl_o), 1), round(y_top, 1)),
         (xm_o, round(y_top, 1))),
        ((round(xm_o + k * (xr_o - xm_o), 1), round(y_top, 1)),
         (xr_o, round(y_dip + k * dy_o, 1)),
         (xr_o, round(y_dip, 1))),
        (xr_i, round(y_dip, 1)),
        ((xr_i, round(y_dip + k * dy_i, 1)),
         (round(xm_i + k * (xr_i - xm_i), 1), round(y_in, 1)),
         (xm_i, round(y_in, 1))),
        ((round(xm_i - k * (xm_i - xl_i), 1), round(y_in, 1)),
         (xl_i, round(y_dip + k * dy_i, 1)),
         (xl_i, round(y_dip, 1))),
    ]


def _trill_half_wave_left(x_c, x_p, y_top, y_dip, hair, t_cusp, overlap=16):
    """Left ascending half of Wave 3 from vertical cusp stem centered at x_c
    (bottom at y_dip) up to horizontal apex x_p (joining native f right arch+ball)."""
    k = 0.5523
    x_cl = round(x_c - t_cusp / 2.0, 1)
    x_cr = round(x_c + t_cusp / 2.0, 1)
    y_in = y_top - hair
    dx_o = x_p - x_cl
    dy_o = y_top - y_dip
    dx_i = x_p - x_cr
    dy_i = y_in - y_dip
    return [
        (x_cl, round(y_dip, 1)),
        ((x_cl, round(y_dip + k * dy_o, 1)),
         (round(x_p - k * dx_o, 1), round(y_top, 1)),
         (round(x_p, 1), round(y_top, 1))),
        (round(x_p + overlap, 1), round(y_top, 1)),
        (round(x_p + overlap, 1), round(y_in, 1)),
        (round(x_p, 1), round(y_in, 1)),
        ((round(x_p - k * dx_i, 1), round(y_in, 1)),
         (x_cr, round(y_dip + k * dy_i, 1)),
         (x_cr, round(y_dip, 1))),
    ]


def didot_feng_trill_pieces(x0, x_c1, x_c2, x_p3, y_top=1512, y_dip=1375,
                            hair=48, t_cusp=76, base="uni02A9"):
    """Double-arch Didot trill continuation over ʩ (U+1DF00 𝼀): attaches
    horizontally at f's top apex x0, forms two cusps at x_c1 and x_c2 with
    smooth hairline arches, and finishes with the style's own native f top-right
    arch and teardrop ball transplanted from `base` at apex x_p3."""
    r_cusp = round(t_cusp / 2.0, 1)
    return [
        ("poly", _trill_half_wave_right(x0, x_c1, y_top, y_dip, hair, t_cusp),
         (0, 0), (1, 1, 0, 0)),
        ("poly", didot_circle_poly(x_c1, y_dip, r_cusp),
         (0, 0), (1, 1, 0, 0)),
        ("poly", _trill_full_arch(x_c1, x_c2, y_top, y_dip, hair, t_cusp, t_cusp),
         (0, 0), (1, 1, 0, 0)),
        ("poly", didot_circle_poly(x_c2, y_dip, r_cusp),
         (0, 0), (1, 1, 0, 0)),
        ("poly", _trill_half_wave_left(x_c2, x_p3, y_top, y_dip, hair, t_cusp),
         (0, 0), (1, 1, 0, 0)),
        (base, (round(x0 + 4, 1), 1150, BIG, BIG), (round(x0, 1), round(y_top, 1)),
         (1, 1, round(x_p3, 1), round(y_top, 1))),
    ]


def didot_smooth_curl_pieces(l, r, y_join, y_bot=-360, y_top=-40, rx_left=225,
                             x_exit_dx=175, y_exit=-360, hair=54, t_left=110,
                             t_exit=96, overlap=60):
    """Smooth Didot bottom loop + crossing exit tail (𝼌 𝼍): places the loop's
    top apex inside the stem [l, r] and keeps the exit tail's inner wall at or
    right of l so the inner oval counter is a single smooth ellipse with zero
    pinch or corner in Italic, Bold, and Bold Italic."""
    k = 0.5523
    w_st = r - l
    x_lo = round(l - rx_left, 1)
    x_li = round(x_lo + t_left, 1)
    x_bot = round((x_lo + l) / 2.0 + w_st * 0.15, 1)
    ym = round((y_bot + y_top) / 2.0, 1)
    x_top = round(l + w_st * 0.42, 1)
    ry_b = y_join - y_bot
    ry_bi = y_join - (y_bot + hair)
    ry_lo_b = ym - y_bot
    ry_lo_t = y_top - ym
    ry_li_b = ym - (y_bot + hair)
    ry_li_t = (y_top - hair) - ym
    y_st = round(y_join + overlap, 1)
    x_top_end = round(r - 4, 1)

    p_loop = [
        (round(l, 1), y_st),
        (round(r, 1), y_st),
        (round(r, 1), round(y_join, 1)),
        ((round(r, 1), round(y_join - k * ry_b, 1)),
         (round(x_bot + k * (r - x_bot), 1), round(y_bot, 1)),
         (x_bot, round(y_bot, 1))),
        ((round(x_bot - k * (x_bot - x_lo), 1), round(y_bot, 1)),
         (x_lo, round(ym - k * ry_lo_b, 1)),
         (x_lo, ym)),
        ((x_lo, round(ym + k * ry_lo_t, 1)),
         (round(x_top - k * (x_top - x_lo), 1), round(y_top, 1)),
         (x_top, round(y_top, 1))),
        (x_top_end, round(y_top, 1)),
        (x_top_end, round(y_top - hair, 1)),
        (x_top, round(y_top - hair, 1)),
        ((round(x_top - k * (x_top - x_li), 1), round(y_top - hair, 1)),
         (x_li, round(ym + k * ry_li_t, 1)),
         (x_li, ym)),
        ((x_li, round(ym - k * ry_li_b, 1)),
         (round(x_bot - k * (x_bot - x_li), 1), round(y_bot + hair, 1)),
         (x_bot, round(y_bot + hair, 1))),
        ((round(x_bot + k * (l - x_bot), 1), round(y_bot + hair, 1)),
         (round(l, 1), round(y_join - k * ry_bi, 1)),
         (round(l, 1), round(y_join, 1))),
    ]
    # Keep exit inner edge >= l + 12 so it never slices the inner oval counter
    x_ex_o = round(max(r + x_exit_dx, l + 12 + t_exit), 1)
    x_ex_i = round(x_ex_o - t_exit, 1)
    x_ex_top = round(l + w_st * 0.35, 1)
    dx_o = x_ex_o - x_ex_top
    dy_o = y_top - y_exit
    dx_i = x_ex_i - x_ex_top
    dy_i = (y_top - hair) - y_exit
    p_exit = [
        (round(x_ex_top - 4, 1), round(y_top, 1)),
        (x_ex_top, round(y_top, 1)),
        ((round(x_ex_top + k * dx_o, 1), round(y_top, 1)),
         (x_ex_o, round(y_exit + k * dy_o, 1)),
         (x_ex_o, round(y_exit, 1))),
        (x_ex_i, round(y_exit, 1)),
        ((x_ex_i, round(y_exit + k * dy_i, 1)),
         (round(x_ex_top + k * dx_i, 1), round(y_top - hair, 1)),
         (x_ex_top, round(y_top - hair, 1))),
        (round(x_ex_top - 4, 1), round(y_top - hair, 1)),
    ]
    return [("poly", p_loop, (0, 0), (1, 1, 0, 0)),
            ("poly", p_exit, (0, 0), (1, 1, 0, 0))]


def didot_s_curl_pieces(x_att, y_bot, t_bot, x_lo, x_exit_out, y_top=320,
                        y_exit=-60, t_left=105, t_hair=52, t_exit=96):
    """Smooth Didot lower loop + crossing tail for 𝼎 (U+1DF0E, inverted glottal
    stop with curl): preserves the base's full lower-bowl width out to `x_lo`,
    arches cleanly to `y_top`, and crosses sharply through the lower-right wall
    to exit at `(x_exit_out, y_exit)`."""
    k = 0.5523
    x_li = round(x_lo + t_left, 1)
    y_bo = round(y_bot - t_bot / 2.0, 1)
    y_bi = round(y_bot + t_bot / 2.0, 1)
    ym = round((y_bo + y_top) / 2.0, 1)
    x_top = round((x_lo + x_att) / 2.0 + 35, 1)
    # Loop from horizontal bottom at x_att -> left outer x_lo -> top apex x_top
    p_loop = [
        (round(x_att + 12, 1), y_bo),
        (round(x_att, 1), y_bo),
        ((round(x_att - k * (x_att - x_lo), 1), y_bo),
         (round(x_lo, 1), round(ym - k * (ym - y_bo), 1)),
         (round(x_lo, 1), ym)),
        ((round(x_lo, 1), round(ym + k * (y_top - ym), 1)),
         (round(x_top - k * (x_top - x_lo), 1), round(y_top, 1)),
         (x_top, round(y_top, 1))),
        (round(x_top + 12, 1), round(y_top, 1)),
        (round(x_top + 12, 1), round(y_top - t_hair, 1)),
        (x_top, round(y_top - t_hair, 1)),
        ((round(x_top - k * (x_top - x_li), 1), round(y_top - t_hair, 1)),
         (x_li, round(ym + k * ((y_top - t_hair) - ym), 1)),
         (x_li, ym)),
        ((x_li, round(ym - k * (ym - y_bi), 1)),
         (round(x_att - k * (x_att - x_li), 1), y_bi),
         (round(x_att, 1), y_bi)),
        (round(x_att + 12, 1), y_bi),
    ]
    # Crossing exit tail sweeping smoothly through lower-right wall to (x_exit_out, y_exit)
    x_ex_o = round(x_exit_out, 1)
    x_ex_i = round(x_ex_o - t_exit, 1)
    dx_o = x_ex_o - x_top
    dy_o = y_top - y_exit
    dx_i = x_ex_i - x_top
    dy_i = (y_top - t_hair) - y_exit
    p_exit = [
        (round(x_top - 8, 1), round(y_top, 1)),
        (x_top, round(y_top, 1)),
        ((round(x_top + k * dx_o, 1), round(y_top, 1)),
         (x_ex_o, round(y_exit + k * dy_o, 1)),
         (x_ex_o, round(y_exit, 1))),
        (x_ex_i, round(y_exit, 1)),
        ((x_ex_i, round(y_exit + k * dy_i, 1)),
         (round(x_top + k * dx_i, 1), round(y_top - t_hair, 1)),
         (x_top, round(y_top - t_hair, 1))),
        (round(x_top - 8, 1), round(y_top - t_hair, 1)),
    ]
    return [("poly", p_loop, (0, 0), (1, 1, 0, 0)),
            ("poly", p_exit, (0, 0), (1, 1, 0, 0))]


def didot_turned_y_belt_pieces(l1, r1, l5, r5, bold=False):
    """Belt loop for 𝼆 (U+1DF06, turned y with belt) as a seamless continuation
    of the right thick leg of uni028E curving CCW into an open upper-left Didot
    loop and sweeping right-and-slightly-up across the stem (as Charis 𝼆)."""
    sl_l = (l5 - l1) / 400.0
    sl_r = (r5 - r1) / 400.0

    # Tuck start deeply inside the right leg so union leaves zero step/offset
    y0 = 560.0
    xL0 = l5 + sl_l * (y0 - 500.0) + 3.0
    xR0 = r5 + sl_r * (y0 - 500.0) - 3.0

    ul_len = math.hypot(sl_l, 1.0)
    ulx, uly = sl_l / ul_len, 1.0 / ul_len
    ur_len = math.hypot(sl_r, 1.0)
    urx, ury = sl_r / ur_len, 1.0 / ur_len

    t_top = 60.0 if bold else 48.0
    t_bot = 60.0 if bold else 48.0
    t_left = 122.0 if bold else 94.0
    t_bar = 64.0 if bold else 50.0

    y_top = 1135.0 if bold else 1110.0
    y_bot = 755.0 if bold else 760.0
    y_mid = (y_top + y_bot) / 2.0
    x_left = 48.0 if bold else 68.0
    x_peak = x_left + (188.0 if bold else 178.0)
    x_bot = x_peak + 18.0

    ang = math.radians(0.0)
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux

    x_exit = 855.0 if bold else 800.0
    bar_len = (x_exit - x_bot) / ux
    ex_bot_x = x_bot + bar_len * ux
    ex_bot_y = y_bot + bar_len * uy
    ex_top_x = ex_bot_x + t_bar * nx
    ex_top_y = ex_bot_y + t_bar * ny

    x_bot_in = x_bot + t_bot * nx
    y_bot_in = y_bot + t_bot * ny

    k = 0.5523
    y1_r = 760.0 if bold else 775.0
    xR1 = r5 + sl_r * (y1_r - 500.0)
    y1_l = 755.0 if bold else 770.0
    xL1 = l5 + sl_l * (y1_l - 500.0)

    dy_ro = y_top - y1_r
    h_ro1 = dy_ro * 0.56
    p_ro1 = (xR1 + urx * h_ro1, y1_r + ury * h_ro1)
    p_ro2 = (x_peak + (xR1 - x_peak) * 0.52, y_top)

    y_top_in = y_top - t_top
    dy_ri = y_top_in - y1_l
    h_ri2 = dy_ri * 0.56
    p_ri1 = (x_peak + max(58.0, (xL1 - x_peak) * 0.52), y_top_in)
    p_ri2 = (xL1 + ulx * h_ri2, y1_l + uly * h_ri2)

    rx_o = x_peak - x_left
    ry_ot = y_top - y_mid
    ry_ob = y_mid - y_bot

    x_left_in = x_left + t_left
    rx_i = x_peak - x_left_in
    ry_it = y_top_in - y_mid
    ry_ib = y_mid - y_bot_in

    h_bo = k * (x_bot - x_left)
    p_bo1 = (x_left, y_mid - k * ry_ob)
    p_bo2 = (x_bot - h_bo * ux, y_bot - h_bo * uy)

    h_bi = k * max(45.0, (x_bot_in - x_left_in))
    p_bi1 = (x_bot_in - h_bi * ux, y_bot_in - h_bi * uy)
    p_bi2 = (x_left_in, y_mid - k * ry_ib)

    ov = 45.0
    ob_x, ob_y = x_bot + ov * ux, y_bot + ov * uy
    ot_x, ot_y = x_bot_in + ov * ux, y_bot_in + ov * uy

    def _r(p):
        return (round(p[0], 1), round(p[1], 1))

    poly_loop = [
        _r((xR0, y0)),
        _r((xR1, y1_r)),
        (_r(p_ro1), _r(p_ro2), _r((x_peak, y_top))),
        (_r((x_peak - k * rx_o, y_top)), _r((x_left, y_mid + k * ry_ot)), _r((x_left, y_mid))),
        (_r(p_bo1), _r(p_bo2), _r((x_bot, y_bot))),
        _r((ob_x, ob_y)),
        _r((ot_x, ot_y)),
        _r((x_bot_in, y_bot_in)),
        (_r(p_bi1), _r(p_bi2), _r((x_left_in, y_mid))),
        (_r((x_left_in, y_mid + k * ry_it)), _r((x_peak - k * rx_i, y_top_in)), _r((x_peak, y_top_in))),
        (_r(p_ri1), _r(p_ri2), _r((xL1, y1_l))),
        _r((xL0, y0)),
    ]
    poly_bar = [
        _r((x_bot, y_bot)),
        _r((ex_bot_x, ex_bot_y)),
        _r((ex_top_x, ex_top_y)),
        _r((x_bot_in, y_bot_in)),
    ]
    return [("poly", poly_loop, (0, 0), (1, 1, 0, 0)),
            ("poly", poly_bar, (0, 0), (1, 1, 0, 0))]


def didot_s_cross_curl_pieces(x_att, y_bot, y_bot_in, x_lo, y_top, x_exit_out,
                              y_exit, t_left, t_top, t_exit, peak_ratio=0.51):
    """Single clean analytic Didot curl ribbon for 𝼞 (U+1DF1E, s with curl):
    preserves s's full lower width and curves clockwise across s's lower-right
    belly with a short crisp exit tail just below the baseline (as Charis 𝼞)."""
    k = 0.5523
    x_peak = round((x_lo + x_att) * peak_ratio, 1)
    y_mid_o = (y_bot + y_top) / 2.0
    y_top_in = y_top - t_top
    x_lo_in = x_lo + t_left
    y_mid_i = (y_bot_in + y_top_in) / 2.0
    x_start = x_att + 8.0

    ang_ex = math.radians(-58.0)
    ex_dx, ex_dy = math.cos(ang_ex), math.sin(ang_ex)
    ex_o_x = x_exit_out
    ex_o_y = y_exit + 0.18 * t_exit
    ex_i_x = x_exit_out - 0.90 * t_exit
    ex_i_y = y_exit - 0.24 * t_exit

    dx_eo = ex_o_x - x_peak
    dy_eo = y_top - ex_o_y
    p_eo1 = (x_peak + dx_eo * 0.60, y_top)
    p_eo2 = (ex_o_x - dy_eo * 0.42 * ex_dx, ex_o_y - dy_eo * 0.42 * ex_dy)

    dx_ei = ex_i_x - x_peak
    dy_ei = y_top_in - ex_i_y
    p_ei1 = (ex_i_x - dy_ei * 0.42 * ex_dx, ex_i_y - dy_ei * 0.42 * ex_dy)
    p_ei2 = (x_peak + max(45.0, dx_ei * 0.58), y_top_in)

    def _r(p):
        return (round(p[0], 1), round(p[1], 1))

    rx_bo = x_att - x_lo
    ry_bo = y_mid_o - y_bot
    rx_to = x_peak - x_lo
    ry_to = y_top - y_mid_o

    rx_bi = x_att - x_lo_in
    ry_bi = y_mid_i - y_bot_in
    rx_ti = x_peak - x_lo_in
    ry_ti = y_top_in - y_mid_i

    poly_curl = [
        _r((x_start, y_bot)),
        _r((x_att, y_bot)),
        (_r((x_att - k * rx_bo, y_bot)), _r((x_lo, y_mid_o - k * ry_bo)), _r((x_lo, y_mid_o))),
        (_r((x_lo, y_mid_o + k * ry_to)), _r((x_peak - k * rx_to, y_top)), _r((x_peak, y_top))),
        (_r(p_eo1), _r(p_eo2), _r((ex_o_x, ex_o_y))),
        _r((ex_i_x, ex_i_y)),
        (_r(p_ei1), _r(p_ei2), _r((x_peak, y_top_in))),
        (_r((x_peak - k * rx_ti, y_top_in)), _r((x_lo_in, y_mid_i + k * ry_ti)), _r((x_lo_in, y_mid_i))),
        (_r((x_lo_in, y_mid_i - k * ry_bi)), _r((x_att - k * rx_bi, y_bot_in)), _r((x_att, y_bot_in))),
        _r((x_start, y_bot_in)),
    ]
    return [("poly", poly_curl, (0, 0), (1, 1, 0, 0))]


def ring_curl(base, tail, w_tail, right, y_top, y_side, y_exit, hair, t, cuts, at=0):
    """ɕ ʑ's band: didot_ring_curl_pieces on the base's bottom stroke where
    it is level, at its lowest node (the rightmost; `at` right of it), and
    everything counted from there: tail, right, cuts (x, height); on a base
    lower than c (ʗ) the heights go down with it."""
    def _measure(up):
        import derive

        nodes = [p for c in up[base].contours for p in c.points if p.type]
        low = min(p.y for p in nodes)
        x0 = round(max(p.x for p in nodes if p.y <= low + 2) + at, 1)
        dy = 0
        if base != "c" and base != "z":
            dy = low - min(p.y for c in up["c"].contours for p in c.points if p.type)
        lo, hi = (round(v, 1) for v in derive.vertical_runs(up, base, x0)[0])
        return ("x", [(x0 + dx, -BIG, BIG, y + dy) for dx, y in cuts],
                didot_ring_curl_pieces(x0, lo, hi, x0 + tail, w_tail, x0 + right,
                                       y_top + dy, y_side + dy, y_exit + dy, hair, t, over=2))
    return AttachBand(_measure)


def c_curl(style, base="c"):
    """ɕ's ring on c, 𝼏's on ʗ"""
    return {"Italic": ring_curl(base, 30, 92, 334, 300, 150, -200, 48, 76, [(0, 400)]),
            "Bold": ring_curl(base, -143, 150, 337, 370, 180, -330, 60, 125, [(0, 400)], at=31),
            "BoldItalic": ring_curl(base, -39, 158, 364, 345, 170, -200, 58, 112, [(0, 400)])}[style]


@dataclass(frozen=True)
class AttachBand:
    """Generic callable attach band: invokes `fn(up)` to measure live bases in
    `up` and return derive.attach's `(frame, cuts, pieces[, width])`."""

    fn: object

    def __call__(self, up, source, name):
        return self.fn(up)


@dataclass(frozen=True)
class ExtG:
    """Latin Extended-G's measures in one style (latin_ext_g_recipes)."""
    bold: bool
    italic: bool
    w_stem: float
    sx: float
    y_bot: float
    ry_r: float
    rx_p: float
    ry_p: float
    p_depth: float
    bar_t: float
    bar_over: float
    hair_p: float


def _vrun_mid(up, base, x, pick=0):
    import derive
    runs = derive.vertical_runs(up, base, x)
    y0, y1 = runs[pick]
    return round((y0 + y1) / 2.0, 1), round(y1 - y0, 1)


def _rising(up, base, x):
    """(y, width across, degrees) of the exit stroke rising through x: a
    hook leaving along it at its hairline, not across its taller
    vertical run (the Bold Italic's 𝼓 𝼕 𝼚 swelled there, 2026-12-20)"""
    import derive
    y0, _ = _vrun_mid(up, base, x - 10)
    y1, _ = _vrun_mid(up, base, x + 10)
    yc, t = _vrun_mid(up, base, x)
    a = math.atan2(y1 - y0, 20)
    # the fillet from 25 u back along the underside (_under_fillet)
    xf = x - 25
    b0, bf, b1 = (derive.vertical_runs(up, base, xf + d)[0][0] for d in (-10, 0, 10))
    under = (xf, round(bf, 1), round((b1 - b0) / 20, 3))
    return yc, round(t * math.cos(a), 1), round(math.degrees(a), 1), under


def _bottom_min_x(up, base, x_lo=-BIG, x_hi=BIG, y_hi=BIG):
    pts = [(p.x, p.y) for c in up[base] for p in c
           if p.type is not None and x_lo <= p.x <= x_hi and p.y <= y_hi]
    x_mn, _ = min(pts, key=lambda t: t[1])
    return round(x_mn, 1)


def _feng_trill(wt, up):
    import derive
    bb = up["uni02A9"].getBounds(up)
    y_top = round(bb.yMax, 1)
    runs_top = derive.stems_at(up, "uni02A9", y_top - 18)
    x0 = round((runs_top[0][0] + runs_top[0][1]) / 2.0, 1)
    x_end = round(bb.xMax, 1)
    hair = 56 if wt.bold else 48
    t_cusp = 84 if wt.bold else 72
    y_dip = round(y_top - (148 if wt.bold else 137), 1)
    if wt.bold and not wt.italic:
        # Smooth round Didot teardrop arch+ball for Bold (avoiding Bold f/r's
        # slightly flattened/angular ball face)
        k = 0.5523
        r_b = 100.0
        y_b = round(y_top - 148.0, 1)
        x_bc = round(x_end - r_b, 1)
        x_p3 = round(x_end - 220.0, 1)
        span = x_p3 - x0
        x_c1 = round(x0 + span * 0.34, 1)
        x_c2 = round(x0 + span * 0.68, 1)
        r_cusp = round(t_cusp / 2.0, 1)
        # Outer arch from (x_p3, y_top) seamlessly into right tangent (x_end, y_b),
        # inner arch from (x_p3, y_top - hair) into ball center-left
        dx_o = x_end - x_p3
        dy_o = y_top - y_b
        y_in = y_top - hair
        x_bi = round(x_bc - r_b * 0.45, 1)
        arch_r = [
            (round(x_p3 - 14, 1), round(y_top, 1)),
            (x_p3, round(y_top, 1)),
            ((round(x_p3 + k * dx_o, 1), round(y_top, 1)),
             (x_end, round(y_b + k * dy_o, 1)),
             (x_end, y_b)),
            (x_bi, y_b),
            ((x_bi, round(y_b + k * (y_in - y_b), 1)),
             (round(x_p3 + k * (x_bi - x_p3), 1), round(y_in, 1)),
             (x_p3, round(y_in, 1))),
            (round(x_p3 - 14, 1), round(y_in, 1)),
        ]
        pieces = [
            ("poly", _trill_half_wave_right(x0, x_c1, y_top, y_dip, hair, t_cusp),
             (0, 0), (1, 1, 0, 0)),
            ("poly", didot_circle_poly(x_c1, y_dip, r_cusp),
             (0, 0), (1, 1, 0, 0)),
            ("poly", _trill_full_arch(x_c1, x_c2, y_top, y_dip, hair, t_cusp, t_cusp),
             (0, 0), (1, 1, 0, 0)),
            ("poly", didot_circle_poly(x_c2, y_dip, r_cusp),
             (0, 0), (1, 1, 0, 0)),
            ("poly", _trill_half_wave_left(x_c2, x_p3, y_top, y_dip, hair, t_cusp),
             (0, 0), (1, 1, 0, 0)),
            ("poly", arch_r, (0, 0), (1, 1, 0, 0)),
            ("poly", didot_circle_poly(x_bc, y_b, r_b),
             (0, 0), (1, 1, 0, 0)),
        ]
        return ("x", [(round(x0 - 1, 1), 1150, BIG, BIG)], pieces)
    # Measure native f top-right arch+ball width from uni02A9 (above y=1150)
    f_right = max(p.x for c in up["uni02A9"] for p in c if p.y > 1150)
    f_half_w = f_right - x0
    x_p3 = round(x_end - f_half_w, 1)
    span = x_p3 - x0
    x_c1 = round(x0 + span * 0.34, 1)
    x_c2 = round(x0 + span * 0.68, 1)
    return ("x", [(round(x0 - 1, 1), 1150, BIG, BIG)],
            didot_feng_trill_pieces(x0, x_c1, x_c2, x_p3, y_top=y_top,
                                    y_dip=y_dip, hair=hair, t_cusp=t_cusp,
                                    base="uni02A9"))


def _sc_l_belt(wt, up):
    import derive
    l, r = derive.stems_at(up, "uni029F", 440)[0]
    bt = 64 if wt.bold else 52
    tl = 104 if wt.bold else 82
    rx, ry = (205, 145) if wt.bold else (155, 122)
    y_bar = 440
    xs = round(l + 55, 1)
    return ("x", [], [
        ("curl", {"at": ("pt", xs, y_bar, bt), "dir": 180, "turn": "cw",
                  "r": (rx, ry), "sweep": 195, "ball": round(bt / 2), "t": (tl, bt), "lead": 0},
         (0, 0), (1, 1, 0, 0)),
        ("rect", (round(xs - 10, 1), round(y_bar - bt / 2, 1), round(r + 255, 1), round(y_bar + bt / 2, 1)),
         (0, 0), (1, 1, 0, 0)),
    ])


def _turned_y_belt(wt, up):
    import derive
    l1, r1 = derive.stems_at(up, "uni028E", 100)[1]
    l5, r5 = derive.stems_at(up, "uni028E", 500)[1]
    return ("x", [], didot_turned_y_belt_pieces(l1, r1, l5, r5, bold=wt.bold))


def _s_curl(wt, up):
    import derive
    bb = up["s"].getBounds(up)
    x_att = _bottom_min_x(up, "s", x_lo=250)
    yc, t_bot = _vrun_mid(up, "s", x_att)
    y_bot_s = yc - t_bot / 2.0
    y_bot_in = yc + t_bot / 2.0
    if wt.italic and wt.bold:
        cuts = [(-BIG, -100, 390.0, 362.0), (-BIG, -100, x_att, 140.0)]
    elif wt.italic:
        cuts = [(-BIG, -100, 315.0, 355.0), (-BIG, -100, x_att, 140.0)]
    elif wt.bold:
        cuts = [(-BIG, -100, x_att, 322.0)]
    else:
        cuts = [(-BIG, -100, x_att, 345.0)]
    _, r_outer150 = derive.stems_at(up, "s", 150)[-1]
    if wt.italic and wt.bold:
        x_lo, t_l, t_t, t_e, y_t, ex_dx, y_e, pr = round(bb.xMin + 24, 1), 126.0, 56.0, 88.0, 290.0, 52.0, -46.0, 0.51
    elif wt.italic:
        x_lo, t_l, t_t, t_e, y_t, ex_dx, y_e, pr = round(bb.xMin + 8, 1), 92.0, 46.0, 66.0, 300.0, 28.0, -45.0, 0.51
    elif wt.bold:
        x_lo, t_l, t_t, t_e, y_t, ex_dx, y_e, pr = round(bb.xMin - 2, 1), 128.0, 58.0, 88.0, 308.0, 52.0, -48.0, 0.52
    else:
        x_lo, t_l, t_t, t_e, y_t, ex_dx, y_e, pr = round(bb.xMin - 10, 1), 94.0, 48.0, 66.0, 315.0, 38.0, -45.0, 0.51
    return ("x", cuts, didot_s_cross_curl_pieces(
        x_att, y_bot_s, y_bot_in, x_lo, y_t, round(r_outer150 - ex_dx, 1),
        y_e, t_l, t_t, t_e, peak_ratio=pr))


def _esh_double_bar_curl(wt, up):
    import derive
    l_bar, r_bar = derive.stems_at(up, "uni0283", 450)[0]
    y_join = 80 if wt.italic else -80
    l_c, r_c = derive.stems_at(up, "uni0283", y_join)[0]
    w = 923 if (wt.bold and wt.italic) else 842 if wt.bold else 790
    pieces = (didot_esh_curl_pieces(l_c, r_c, y_join, **ESH_CURL["Bold" * wt.bold + "Italic" * wt.italic])
              + didot_double_bar_pieces(l_bar, r_bar, 350, 560, over=wt.bar_over, t=wt.bar_t))
    return ("x", [(-BIG, -BIG, BIG, y_join)], pieces, w)


def _turned_t_curl(wt, up):
    import derive
    y_cross = max(range(-80, 260, 10),
                  key=lambda y: sum(b - a for a, b in derive.stems_at(up, "uni0287", y)))
    y_probe = y_cross - 80
    runs = derive.stems_at(up, "uni0287", y_probe)
    if not runs:
        runs = derive.stems_at(up, "uni0287", y_cross + 80)
    l, r = runs[0]
    y_join = y_cross - (100 if (wt.bold and not wt.italic) else 90)
    y_top = y_cross - (70 if (wt.bold and not wt.italic) else 55)
    y_bot_c = y_top - (330 if not wt.italic else 300)
    hair_c = 62 if wt.bold else 52
    tl = 142 if wt.bold else 102
    te = 128 if wt.bold else 92
    rx_l = 240 if wt.bold else 210
    ex_dx = 175 if (wt.bold and wt.italic) else 195 if wt.bold else 180 if wt.italic else 160
    w_t = round(up["uni0287"].width + (45 if wt.bold else 20)) if wt.italic else None
    pieces = didot_smooth_curl_pieces(l, r, y_join, y_bot=y_bot_c, y_top=y_top,
                                      rx_left=rx_l, x_exit_dx=ex_dx, y_exit=y_bot_c,
                                      hair=hair_c, t_left=tl, t_exit=te)
    return ("x", [(-BIG, -BIG, BIG, y_join)], pieces, w_t) if w_t else (
           "x", [(-BIG, -BIG, BIG, y_join)], pieces)


def _inv_glottal_curl(wt, up):
    import derive
    bb = up["uni0296"].getBounds(up)
    x_att = _bottom_min_x(up, "uni0296")
    yc, t = _vrun_mid(up, "uni0296", x_att)
    # Preserve ʖ's full lower-curve width out to its left wall at y=150
    runs150 = derive.stems_at(up, "uni0296", 150)
    x_lo = round(runs150[0][0], 1) if runs150 else round(bb.xMin, 1)
    x_right = round(runs150[-1][1], 1) if runs150 else round(bb.xMax, 1)
    tl = 136 if wt.bold else 98
    th = 60 if wt.bold else 52
    te = 128 if wt.bold else 92
    y_top_c = 300 if wt.bold else 290
    return ("x", [(-BIG, -100, x_att, 460)],
            didot_s_curl_pieces(x_att, yc, t, x_lo=x_lo,
                                x_exit_out=round(x_right + (55 if wt.bold else 40), 1),
                                y_top=y_top_c, y_exit=-30, t_left=tl,
                                t_hair=th, t_exit=te))


def _l_fishhook(wt, up):
    import derive
    l_l, l_r = derive.stems_at(up, "l", 700)[0]
    # Measure r's main vertical stem at y=300 (single stem in all styles,
    # avoiding italic r's left entry serif at y=500..700)
    r_l, r_r = derive.stems_at(up, "r", 300)[0]
    r_bb = up["r"].getBounds(up)
    dx = round(l_r - r_r, 1)
    r_cut = round(r_r - 20, 1)
    y_cut = 480
    w = round(r_bb.xMax + dx + (40 if not wt.italic else 65))
    return ("x", [], [("r", (r_cut, y_cut, BIG, BIG), (r_r, 0), (1, 1, l_r, 0))], w)


def _ezh_compound_retroflex(wt, base, keep_pick):
    def _fn(up):
        import derive
        x_keep = round(derive.stems_at(up, base, 200)[keep_pick][1], 1)
        # Match ᶚ (uni1D9A)'s exact attachment offset relative to ʒ's bottom min
        dx = _bottom_min_x(up, base) - _bottom_min_x(up, "uni0292")
        x_ezh_ref = 480 if (wt.bold and wt.italic) else 640 if wt.bold else 440
        x_att = round(x_ezh_ref + dx, 1)
        if wt.italic and not wt.bold and base == "uni026E":
            # 𝼅: at ʒ's own bottom (its horizontal tangent), approved 2026-12-20
            x_att = _bottom_min_x(up, base)
        yc, t = _vrun_mid(up, base, x_att)
        rx_ez = 115 if wt.bold else 78
        ry_ez = 94 if (wt.bold and wt.italic) else 92 if wt.bold else 68
        yb = -870 if (wt.bold and wt.italic) else -845 if wt.bold else -830
        hd = 260 if (wt.bold and wt.italic) else 265 if wt.bold else 255
        if wt.italic:
            # In Italic/BI ɮ and ʤ, ʒ's bottom ball sits below y=-30; keep
            # cut strictly below -30 so d/l and ʒ's upper/mid body are untouched
            cuts = [(-BIG, -BIG, x_att, -30)] if base == "uni026E" else [(round(x_keep - 180, 1), -BIG, x_att, -30)]
        else:
            left_pad = 165 if base == "uni02A4" else 65
            cuts = [(x_keep, -BIG, x_att, 160), (round(x_keep - left_pad, 1), -BIG, round(x_keep + 2, 1), 0)]
        # 𝼅 Italic (raw: unscaled, it swelled +27%) and 𝼙 Bold Italic: no
        # ball at the turn (approved Option B, 2026-12-20)
        plain = wt.italic and (base == "uni02A4" if wt.bold else base == "uni026E")
        return retroflex_tail(x_att, yc, t, "left", w_stem=wt.w_stem, rx_in=rx_ez,
                              ry_in=ry_ez, y_bot=yb, hook_depth=hd, sx=wt.sx,
                              bold=wt.bold, cuts=cuts,
                              ball=0 if plain else None,
                              lead=2 if plain and not wt.bold else 3,
                              raw=plain and not wt.bold)
    return _fn


def _long_r_retroflex(wt, up):
    import derive
    if wt.italic:
        # Measure the long vertical leg right at the join height y=220
        # (pick=-2 is the main stem, pick=-1 is the exit curl) so there is 0 step/recess
        runs = derive.stems_at(up, "uni027A", 220)
        l, r = runs[-2]
        cuts = [(round(l + 2, 1), -BIG, BIG, 218), (round(r + 2, 1), -BIG, BIG, 460)]
        return ("x", cuts, [
            ("poly", didot_retroflex_poly(l, r, 235, -20, 382, sx=0.80, bold=wt.bold),
             (0, 0), (1, 1, 0, 0)),
        ])
    l, r = derive.stems_at(up, "uni027A", 1000)[0]
    cuts = [(round(l - 2, 1), -BIG, BIG, 100)]
    return ("x", cuts, [
        ("poly", didot_retroflex_poly(l, r, 120, -60, 360, sx=0.80, bold=wt.bold),
         (0, 0), (1, 1, 0, 0)),
    ])


def _exclam_retroflex(wt, up):
    # Keep exclam's native bottom dot completely intact; drop retroflex hook
    # straight down from the center of the dot
    dot_c = min(up["exclam"], key=lambda c: min(p.y for p in c))
    xs = [p.x for p in dot_c]
    ys = [p.y for p in dot_c]
    cx = round((min(xs) + max(xs)) / 2.0, 1)
    cy = round((min(ys) + max(ys)) / 2.0, 1)
    l = round(cx - wt.w_stem / 2.0, 1)
    r = round(cx + wt.w_stem / 2.0, 1)
    w = 640 if wt.bold else 560
    return ("x", [], [
        ("poly", didot_retroflex_poly(l, r, round(cy + 15, 1), 0,
                                      402 if wt.italic else 420, sx=wt.sx, bold=wt.bold),
         (0, 0), (1, 1, 0, 0)),
    ], w)


def _i_stroke_retroflex(wt, up):
    import derive
    if wt.italic:
        # Option B (2026-12-20): on the exit stroke, no ball; the Italic's raw
        _, r_st = derive.stems_at(up, "uni0268", 100)[0]
        if wt.bold:
            x_att = round(r_st + 60, 1)
            yc, t, rise, under = _rising(up, "uni0268", x_att)
            return retroflex_tail(x_att, yc, t, "right", w_stem=150, rx_in=92,
                                  ry_in=86, y_bot=-402, hook_depth=260, sx=0.72,
                                  bold=True, cuts=[(x_att, -BIG, BIG, 380)],
                                  ball=0, rise=rise, under=under)
        x_att = round(r_st + 50, 1)
        yc, t = _vrun_mid(up, "uni0268", x_att)
        return retroflex_tail(x_att, yc, t, "right", w_stem=wt.w_stem, rx_in=70,
                              ry_in=wt.ry_r, y_bot=wt.y_bot, hook_depth=255, sx=wt.sx,
                              bold=False, cuts=[(x_att, -BIG, BIG, 360)],
                              ball=0, raw=True)
    # Bold: out on the right foot serif (Option B, 2026-12-20)
    _, r = derive.stems_at(up, "uni0268", 200)[-1]
    x_att = round(r + 85, 1)
    yc, t = _vrun_mid(up, "uni0268", round(r + 25, 1))
    return retroflex_tail(x_att, yc, t, "right", w_stem=wt.w_stem, rx_in=92, ry_in=84,
                          y_bot=-420, hook_depth=270, sx=wt.sx, bold=True,
                          cuts=[(round(x_att + 2, 1), -BIG, BIG, 100)], ball=0)


def _o_retroflex(wt, up):
    import derive
    l, r = derive.stems_at(up, "o", 200)[0]
    l_drop = round(l - (8 if wt.bold else 12), 1)
    return ("x", [], [
        ("poly", didot_retroflex_poly(l_drop, round(l_drop + wt.w_stem, 1), 220, 0,
                                      402 if wt.italic else 420, sx=wt.sx, bold=wt.bold),
         (0, 0), (1, 1, 0, 0)),
    ])


def _tesh_retroflex(wt, up):
    # Attach at the EXACT lowest horizontal tangent of ʃ's bottom hook
    x_att = _bottom_min_x(up, "uni02A7")
    yc, t = _vrun_mid(up, "uni02A7", x_att)
    rx_sh = 125 if wt.bold else 78
    ry_sh = 94 if wt.bold else 68
    yb = -885 if (wt.bold and wt.italic) else -935 if wt.bold else -825
    hd = 255 if (wt.bold and wt.italic) else 210 if wt.bold else 240
    sx_sh = 0.70 if wt.bold else 0.66
    return retroflex_tail(x_att, yc, t, "left", w_stem=wt.w_stem, rx_in=rx_sh,
                          ry_in=ry_sh, y_bot=yb, hook_depth=hd, sx=sx_sh,
                          bold=wt.bold, cuts=[(-BIG, -BIG, x_att, -150)])


def _c_retroflex(wt, up):
    band = didot_c_hook(*c_hook_measure(up, wt.w_stem), wt.w_stem, wt.y_bot, wt.sx, bold=wt.bold)
    # sloped, the hook hangs within c's width: c's advance (the recipe's
    # own counted the hook again, 231 u off the next letter in the Italic)
    return band + (up["c"].width,) if wt.italic else band


def _foot_palatal(wt, base):
    def _fn(up):
        import derive
        if wt.italic:
            if base == "uni027E":
                l, r = derive.stems_at(up, base, 100)[0]
                if wt.bold:
                    # BI ɾ: keep native foot serif uncut, attach hook on right serif (r + 75)
                    yc, t = _vrun_mid(up, base, round(r + 25, 1))
                    return palatal_tail(round(r + 75, 1), yc, t, w_stem=wt.w_stem,
                                        rx_in=92, ry_in=wt.ry_p, y_bot=wt.y_bot,
                                        hook_depth=wt.p_depth, sx=wt.sx, bold=True,
                                        x_from=round(r - 30, 1), ball=0)
                # Italic ɾ: cut right serif tip and turn smoothly down
                x_att = round(r + 35, 1)
                yc, t = _vrun_mid(up, base, x_att)
                return palatal_tail(x_att, yc, t, w_stem=wt.w_stem, rx_in=wt.rx_p,
                                    ry_in=wt.ry_p, y_bot=wt.y_bot, hook_depth=wt.p_depth,
                                    sx=wt.sx, bold=False,
                                    cuts=[(round(x_att + 2, 1), -BIG, BIG, 120)])
            # ɬ: right of l's stem on the exit curve (as ᶅ); ɹ: right of
            # its main right stem (runs[-2] at y=100). Option B
            # (2026-12-20): no ball; the Italic's raw, the Bold Italic's
            # along the rising exit stroke
            _, r_st = derive.stems_at(up, base, 100)[0 if base == "uni026C" else -2]
            ell = base == "uni026C"
            if wt.bold:
                x_att = round(r_st + (65 if ell else 50), 1)
                yc, t, rise, under = _rising(up, base, x_att)
                return palatal_tail(x_att, yc, t, w_stem=wt.w_stem, rx_in=92,
                                    ry_in=wt.ry_p, y_bot=wt.y_bot, hook_depth=wt.p_depth,
                                    sx=wt.sx, bold=True, ball=0, rise=rise, under=under,
                                    cuts=[(x_att, -BIG, BIG, 380 if ell else 480)])
            x_att = round(r_st + (40 if ell else 25), 1)
            yc, t = _vrun_mid(up, base, x_att)
            return palatal_tail(x_att, yc, t, w_stem=wt.w_stem, rx_in=70,
                                ry_in=wt.ry_p, y_bot=wt.y_bot, hook_depth=wt.p_depth,
                                sx=wt.sx, bold=False, ball=0, raw=True, lead=0,
                                cuts=[(x_att, -BIG, BIG, 360 if ell else 480)])
        # Bold upright: attach cleanly out on right foot serif, measuring (yc, t) live
        # (𝼓 𝼕 Option B, 2026-12-20, as 𝼖)
        l, r = derive.stems_at(up, base, 200)[-1]
        x_att = round(r + (70 if base == "uni027E" else 85), 1)
        yc, t = _vrun_mid(up, base, round(r + 25, 1))
        return palatal_tail(x_att, yc, t, w_stem=wt.w_stem, rx_in=92,
                            ry_in=wt.ry_p, y_bot=-420, hook_depth=wt.p_depth,
                            sx=wt.sx, bold=True,
                            cuts=[(round(x_att + 2, 1), -BIG, BIG, 100)], ball=0)
    return _fn


def _bridge_palatal(wt, base, y_stem, pick=-1):
    def _fn(up):
        import derive
        l, r = derive.stems_at(up, base, y_stem)[pick]
        x_from = round(r - min(75, (r - l) * 0.45), 1)
        # Clear stem/belly edge r by ~115 u with left edge of palatal ball
        ball_reach = round(wt.w_stem / 2.0 + 366 * wt.sx, 1) if wt.bold else round(wt.w_stem / 2.0 + 352 * wt.sx, 1)
        x_att = round(r + 115 + ball_reach - wt.rx_p, 1)
        width = None
        if base == "uni02A7":
            # ʧ has negative rsb (esh overhang); ensure palatal stem fits inside advance
            width = round(x_att + wt.rx_p + wt.w_stem / 2.0 + (75 if wt.bold else 60))
        # 𝼒 Bold Italic: no ball (Option B, 2026-12-20)
        return palatal_tail(x_att, round(wt.hair_p / 2, 1), wt.hair_p,
                            w_stem=wt.w_stem, rx_in=wt.rx_p, ry_in=wt.ry_p,
                            y_bot=wt.y_bot, hook_depth=wt.p_depth, sx=wt.sx,
                            bold=wt.bold, x_from=x_from, width=width,
                            ball=0 if wt.bold and wt.italic and base == "uni02A4" else None)
    return _fn


def latin_ext_g_recipes(bold=False, italic=False):
    """Self-measuring recipes for Latin Extended-G (U+1DF00-1DF1E, 25 non-
    mirror/turn glyphs excl. 𝼉 which follows each style's ʈ). Every attachment
    reads its live base geometry in `up` so Italic/Bold/BoldItalic stay immune
    to sidebearing shifts."""
    wt = ExtG(
        bold, italic,
        w_stem=150 if (bold and italic) else 148 if bold else 92 if italic else 105,
        sx=0.72 if bold else 0.68 if italic else 0.70,
        y_bot=-402 if italic else -420,
        ry_r=88 if (bold and not italic) else 78 if bold else 64 if italic else 68,
        rx_p=80 if (bold and italic) else 78 if bold else 60 if italic else 65,
        ry_p=78 if (bold and italic) else 76 if bold else 60 if italic else 64,
        p_depth=320 if (bold and italic) else 330 if bold else 310 if italic else 320,
        bar_t=68 if bold else 56,
        bar_over=190 if bold else 168,
        hair_p=60 if (bold and italic) else 54 if bold else 48,
    )
    return {
        "𝼀": ("attach", "uni02A9", AttachBand(partial(_feng_trill, wt))),
        "𝼄": ("attach", "uni029F", AttachBand(partial(_sc_l_belt, wt))),
        "𝼆": ("attach", "uni028E", AttachBand(partial(_turned_y_belt, wt))),
        "𝼋": ("attach", "uni0283", Stroke("uni0283", 450, didot_double_bar_stroke(350, 560, over=wt.bar_over, t=wt.bar_t), pick=0, frame="x")),
        "𝼌": ("attach", "uni0283", AttachBand(partial(_esh_double_bar_curl, wt))),
        "𝼍": ("attach", "uni0287", AttachBand(partial(_turned_t_curl, wt))),
        "𝼎": ("attach", "uni0296", AttachBand(partial(_inv_glottal_curl, wt))),
        "𝼏": ("attach", "uni0297", c_curl("Bold" * bold + "Italic" * italic, "uni0297")),
        "𝼞": ("attach", "s", AttachBand(partial(_s_curl, wt))),
        "𝼑": ("attach", "l", AttachBand(partial(_l_fishhook, wt))),
        "𝼅": ("attach", "uni026E", AttachBand(_ezh_compound_retroflex(wt, "uni026E", 0))),
        "𝼈": ("attach", "uni027A", AttachBand(partial(_long_r_retroflex, wt))),
        "𝼊": ("attach", "exclam", AttachBand(partial(_exclam_retroflex, wt))),
        "𝼙": ("attach", "uni02A4", AttachBand(_ezh_compound_retroflex(wt, "uni02A4", 1))),
        "𝼚": ("attach", "uni0268", AttachBand(partial(_i_stroke_retroflex, wt))),
        "𝼛": ("attach", "o", AttachBand(partial(_o_retroflex, wt))),
        "𝼜": ("attach", "uni02A7", AttachBand(partial(_tesh_retroflex, wt))),
        "𝼝": ("attach", "c", AttachBand(partial(_c_retroflex, wt))),
        "𝼒": ("attach", "uni02A4", AttachBand(_bridge_palatal(wt, "uni02A4", 0, -1))),
        "𝼓": ("attach", "uni026C", AttachBand(_foot_palatal(wt, "uni026C"))),
        "𝼔": ("attach", "eng", AttachBand(_bridge_palatal(wt, "eng", 100, -1))),
        "𝼕": ("attach", "uni0279", AttachBand(_foot_palatal(wt, "uni0279"))),
        "𝼖": ("attach", "uni027E", AttachBand(_foot_palatal(wt, "uni027E"))),
        "𝼗": ("attach", "uni02A7", AttachBand(_bridge_palatal(wt, "uni02A7", 0, -1))),
        "𝼘": ("attach", "uni0292", AttachBand(_bridge_palatal(wt, "uni0292", 0, -1))),
    }


# Ȣ ȣ (2026-12-20, the designer's option A4 of proofs/2026-12/p11-ou-a1-round-open-2026-12-20.pdf):
# the style's 8 (Ȣ: eight, ȣ: eightoldstyle), its top hairline cut open, each
# end running into a drop with a round end hanging into the gap. The gap and
# the ball (a radius, as a share of the case's stem: I, l) are the style's;
# the 8 stretched about its top so its bowl overshoots as the case's round
# letter (O, o), not as the figure (8 -16 to O's -28, the old-style 8 -23 to o's -16)
OU = {"uni0222": ("eight", "I", "O", 240, 0.32), "uni0223": ("eightoldstyle", "l", "o", 195, 0.355)}
OU_LEAD = 0.3    # the stroke's top runs on this many radii past the neck into the ball's top
OU_THROUGH = 1.4  # the cut runs on across the stroke this share of its width past the underside
OU_K = 0.55      # handles, of the span they cross


def _arc(c, r, a0, a1):
    """Cubic segments of a circle from angle a0 to a1 (degrees), split at the
    axes so every extreme is a node."""
    lo, hi = sorted((a0, a1))
    axes = [m * 90 for m in range(math.ceil(lo / 90), math.floor(hi / 90) + 1) if lo < m * 90 < hi]
    cuts = [a0, *(axes if a1 > a0 else axes[::-1]), a1]
    segs = []
    for u, v in zip(cuts, cuts[1:]):
        ru, rv = math.radians(u), math.radians(v)
        h = 4 / 3 * math.tan((rv - ru) / 4) * r
        p0 = (c[0] + r * math.cos(ru), c[1] + r * math.sin(ru))
        p1 = (c[0] + r * math.cos(rv), c[1] + r * math.sin(rv))
        segs.append(((p0[0] - h * math.sin(ru), p0[1] + h * math.cos(ru)),
                     (p1[0] + h * math.sin(rv), p1[1] - h * math.cos(rv)), p1))
    return segs


def ou_ball(sgn, top, under, r):
    """One ball terminal of Ȣ ȣ (the designer, 2026-12-20: the stroke
    thickening into a ball, aligned with the stroke): the 8's top hairline,
    cut at the neck top = (x0, y0, slope), runs straight on along its tangent
    into the ball's top; the ball's centre is a radius below that tangent,
    OU_LEAD radii past the neck. The ball runs round through the gap side
    and its bottom to its back, then the piece closes inside the stroke
    behind the neck: the 8's own underside meets the ball in one crossing,
    as on f and c (a swell curve to an underside point read across the
    stroke folded back on the steep sides, ȣ's right ball came off). `under`
    (x, y, slope) is where the neck's normal leaves the stroke's underside. Every extreme a node (the ball's
    arcs split at the axes). Returns (points, the ball's centre)."""
    x0, y0, s0 = top
    xq, yq, _ = under
    a = math.atan(s0)
    ca, sa = math.cos(a), math.sin(a)

    def turned(dx, dy):  # an offset from the neck in the stroke's frame (its top level)
        return (x0 + dx * ca - dy * sa, y0 + dx * sa + dy * ca)
    c = turned(-sgn * OU_LEAD * r, -r)
    a0 = 90 + math.degrees(a)  # where the top's tangent touches the ball
    a1 = a0 + sgn * 270  # its back, pointing along the stroke away from the gap
    arcs = _arc(c, r, a0, a1)
    # inside the stroke: half way across it, behind the neck (the 8 is cut
    # across the stroke at the neck, open_eight_pieces)
    ix = (x0 + xq) / 2 + sgn * OU_LEAD * r * ca
    iy = (y0 + yq) / 2 + sgn * OU_LEAD * r * sa

    def p(x, y):
        return (round(x, 1), round(y, 1))
    pts = [p(x0, y0), p(*turned(-sgn * OU_LEAD * r, 0))]
    pts += [tuple(p(*q) for q in seg) for seg in arcs]
    pts.append(p(ix, iy))
    return pts, c


def open_eight_pieces(sides, r, base, pivot, sy):
    """derive.attach's (cuts, pieces) for Ȣ ȣ: the 8 (a piece stretched by sy
    about the height pivot), its top taken out between the two necks across
    the stroke (along each neck's normal: a vertical cut sliced along the
    old-style 8's steep side), and a ball terminal (ou_ball) on each side
    (sgn, top, under): the neck's point on the 8's top and where its normal
    leaves the underside, each (x, y, slope)."""
    pieces = [(base, (-BIG, -BIG, BIG, BIG), (0, pivot), (1, sy, 0, pivot))]
    (_, (lx, ly, _), (lux, luy, _)), (_, (rx, ry, _), (rux, ruy, _)) = sorted(sides, key=lambda q: q[0])
    k = OU_THROUGH
    clear = [(lx, ly), (round(lx + (lux - lx) * k, 1), round(ly + (luy - ly) * k, 1)),
             (round(rx + (rux - rx) * k, 1), round(ry + (ruy - ry) * k, 1)), (rx, ry),
             (rx, pivot + 200), (lx, pivot + 200)]
    pieces.append(("clear", clear, (0, 0), (1, 1, 0, 0)))
    for sgn, top, under in sides:
        pieces.append(("poly", ou_ball(sgn, top, under, r)[0], (0, 0), (1, 1, 0, 0)))
    return [(-BIG, -BIG, BIG, BIG)], pieces


def _edge_slope(glyph, x, y):
    """dy/dx of the glyph's curve through (x, y), read off the curve itself
    (a slab's ink bounds were 2 degrees off at ȣ's neck)."""
    best = None
    for c in glyph.contours:
        pts = list(c.points)
        on = [i for i, q in enumerate(pts) if q.type]
        for k, i in enumerate(on):
            j = on[(k + 1) % len(on)]
            seg = [pts[(i + m) % len(pts)] for m in range((j - i) % len(pts) + 1)]
            if len(seg) != 4:
                continue
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = ((q.x, q.y) for q in seg)
            for n in range(401):
                t = n / 400
                u = 1 - t
                bx = u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3
                by = u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3
                d = math.hypot(bx - x, by - y)
                if best is None or d < best[0]:
                    dx = 3 * (u * u * (x1 - x0) + 2 * u * t * (x2 - x1) + t * t * (x3 - x2))
                    dy = 3 * (u * u * (y1 - y0) + 2 * u * t * (y2 - y1) + t * t * (y3 - y2))
                    best = (d, dy / dx if dx else 0.0)
    return best[1]


def open_eight_measure(up, name):
    """Ȣ ȣ's band on the style's own 8 (`up`, the recipes' upright frame), read
    as the piece will stand: stretched by sy about its top."""
    import derive

    base, case, round_letter, gap, share = OU[name]
    r = round(share * derive.strokes(up, case)[1], 1)
    b = up[base].getBounds(up)
    g = up[base]
    ink = derive.to_path(up, g)

    def run(x):
        return derive.vertical_runs(up, base, x)[-1]

    # the top's middle: the highest point of the outer curve
    cx = max(range(round(b.xMin), round(b.xMax)), key=lambda x: run(x)[1])
    pivot = round(run(cx)[1])
    floor = derive.ink_bounds(up, round_letter)[1]
    sy = round((pivot - floor) / (pivot - b.yMin), 4)

    def stretched(x, y, s):
        return (round(x, 1), round(pivot + (y - pivot) * sy, 1), round(s * sy, 4))

    def top(x):
        y = run(x)[1]
        return x, y, _edge_slope(g, x, y)

    def under(x0, y0, s0):
        """where the neck's normal leaves the stroke's underside (on the steep
        side a vertical line runs down the whole bowl)"""
        a = math.atan(s0)
        nx, ny = math.sin(a), -math.cos(a)
        lo, hi = 1.0, 1.0
        while ink.contains((x0 + nx * hi, y0 + ny * hi)):
            lo, hi = hi, hi + 4
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ink.contains((x0 + nx * mid, y0 + ny * mid)) else (lo, mid)
        x, y = x0 + nx * lo, y0 + ny * lo
        return x, y, _edge_slope(g, x, y)

    sides = []
    for sgn in (1, -1):
        x0 = cx + sgn * (gap / 2 + r)
        for _ in range(8):  # the neck moved until the ball's gap side stands at the gap
            t = top(x0)
            c = ou_ball(sgn, stretched(*t), stretched(*under(*t)), r)[1]
            x0 += cx + sgn * (gap / 2 + r) - c[0]
        t = top(x0)
        sides.append((sgn, stretched(*t), stretched(*under(*t))))
    return ("x", *open_eight_pieces(sides, r, base, pivot, sy))


def open_eight_recipes():
    """Ȣ ȣ in every style, each on that style's own 8 (OU)."""
    return {chr(int(n[3:], 16)): ("attach", OU[n][0], AttachBand(lambda up, n=n: open_eight_measure(up, n)))
            for n in OU}


def _meet(p, q):
    """Where two lines meet, each (a point, another point on it)."""
    (x0, y0), (x1, y1) = p
    (x2, y2), (x3, y3) = q
    a, b = (x1 - x0) / (y1 - y0), (x3 - x2) / (y3 - y2)
    y = (x2 - x0 + a * y0 - b * y2) / (a - b)
    return x0 + a * (y - y0), y


def _loop(right, left, top, lean, side, foot, back, thick):
    """An open loop hanging from two strokes that cross: (its outside from
    the crotch right of the crossing round to the one left of it, its counter).

    right, left, top: the crotches right and left of the crossing and the
    counter's upper end; lean: dx per unit down of the stroke that comes down
    to the right, and of the one down to the left; side, foot, back: the
    outside's extremes right, below and left; thick: the stroke there."""
    (xr, yr), (xb, yb), (xl, yl) = side, foot, back
    tr, tb, tl = thick
    down, up = lean

    def ring(start, end, r, b, l):
        """From start round r, b, l to end; every extreme a node."""
        (rx, ry), (bx, by), (lx, ly) = r, b, l
        h, k = start[1] - ry, end[1] - ly
        return [((start[0] + down * 0.36 * h, start[1] - 0.36 * h), (rx, ry + 0.36 * h), r),
                ((rx, ry - 0.56 * (ry - by)), (bx + 0.54 * (rx - bx), by), b),
                ((bx - 0.54 * (bx - lx), by), (lx, ly - 0.56 * (ly - by)), l),
                ((lx, ly + 0.36 * k), (end[0] + up * 0.36 * k, end[1] - 0.36 * k), end)]

    counter = ring(top, top, (xr - tr, yr), (xb - 0.12 * (tr - tl), yb + tb), (xl + tl, yl))
    return ring(right, left, side, foot, back), [top, *counter]


def latin_gamma(serifs, thick, thin, width, side, foot, back, strokes, dx=0):
    """ɣ: v's arms and serifs, crossing below the baseline into an open loop
    (the designer, 2026-12-26, proofs/2026-12/ipa-forms-trial-2026-12-26.pdf;
    it was the Greek γ). thick, thin: the left and right edge of each of v's
    strokes, as (upper end, lower end); dx: from v as saved to v as the recipes
    meet it, before the cut of the spacing."""
    (a, b), (c, d) = thick, thin
    (x0, x1, y0, y1), (x2, x3, y2, y3) = serifs

    def lean(line):
        (p, q), (r, s) = line
        return (r - p) / (q - s)

    outside, counter = _loop(_meet(b, d), _meet(a, c), _meet(a, d), (lean(b), lean(c)), side, foot, back, strokes)
    outline = [(x0, y0), (x0, y1), (x1, y1), (x1, y0), b[0], _meet(b, c), c[0], (x2, y2), (x2, y3), (x3, y3), (x3, y2),
               d[0], _meet(b, d), *outside, a[0]]
    return ("attach", "v", ("x", [(-BIG, -BIG, BIG, BIG)], [("poly", outline, (0, 0), (1, 1, dx, 0)),
                                                            ("clear", counter, (0, 0), (1, 1, dx, 0))], width))


def rams_horn(horns, right, left, top, lean, width, side, foot, back, strokes, dx=0):
    """ɤ: two horns crossing into an open loop on the baseline (as ɣ, 2026-12-26;
    it was a small γ). horns: the outline from the left crotch over the horns
    to the right one."""
    outside, counter = _loop(right, left, top, lean, side, foot, back, strokes)
    return ("attach", "o", ("x", [(-BIG, -BIG, BIG, BIG)], [("poly", [left, *horns, right, *outside], (0, 0), (1, 1, dx, 0)),
                                                            ("clear", counter, (0, 0), (1, 1, dx, 0))], width))
