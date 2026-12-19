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
    return [
        (l, y_top),
        (r, y_top),
        (r, round(y_base - 119 * sy, 1)),
        ((r, round(y_base - 268 * sy, 1)), (round(r + 20 * sx, 1), round(y_base - 374 * sy, 1)), (round(r + 110 * sx, 1), round(y_base - 374 * sy, 1))),
        ((round(r + 172 * sx, 1), round(y_base - 374 * sy, 1)), (round(r + 196 * sx, 1), round(y_base - 333 * sy, 1)), (round(r + 196 * sx, 1), round(y_base - 279 * sy, 1))),
        ((round(r + 196 * sx, 1), round(y_base - 262 * sy, 1)), (round(r + 191 * sx, 1), round(y_base - 230 * sy, 1)), (round(r + 186 * sx, 1), round(y_base - 208 * sy, 1))),
        ((round(r + 181 * sx, 1), round(y_base - 187 * sy, 1)), (round(r + 177 * sx, 1), round(y_base - 160 * sy, 1)), (round(r + 177 * sx, 1), round(y_base - 144 * sy, 1))),
        ((round(r + 177 * sx, 1), round(y_base - 92 * sy, 1)), (round(r + 210 * sx, 1), round(y_base - 69 * sy, 1)), (round(r + 253 * sx, 1), round(y_base - 69 * sy, 1))),
        ((round(r + 305 * sx, 1), round(y_base - 69 * sy, 1)), (round(r + 352 * sx, 1), round(y_base - 108 * sy, 1)), (round(r + 352 * sx, 1), round(y_base - 195 * sy, 1))),
        ((round(r + 352 * sx, 1), round(y_base - 332 * sy, 1)), (round(r + 245 * sx, 1), round(y_base - depth, 1)), (x_bot, round(y_base - depth, 1))),
        ((x_h1, round(y_base - depth, 1)), (l, round(y_base - 246 * sy, 1)), (l, round(y_base + 48 * sy, 1))),
    ]


def retroflex_tail(x, y, t, side, w_stem=140, rx_in=120, ry_in=90, y_bot=-420,
                   hook_depth=260, sx=0.80, bold=False, cuts=(), width=None):
    """Retroflex tail (2026-12-18): a 90° turn down from the base's hairline
    (x, y, thickness t) to the right (cw) or left (ccw) into an upright stem of
    width w_stem, ending in didot_retroflex_poly (no curl ball-to-ring tooth)."""
    if side == "right":
        d_in, t_in, xs = 0, "cw", x + rx_in
    else:
        d_in, t_in, xs = 180, "ccw", x - rx_in
    y_stem_top = round(y - ry_in + 6, 1)
    y_base = y_bot + hook_depth
    pad = (56 if bold else 48) * (hook_depth / 420.0)
    if y_base + pad > y_stem_top - 4:
        y_base = round(y_stem_top - 4 - pad, 1)
        hook_depth = max(120.0, y_base - y_bot)
    l, r = round(xs - w_stem / 2, 1), round(xs + w_stem / 2, 1)
    pieces = [
        ("curl", {"at": ("pt", x, y, t), "dir": d_in, "turn": t_in,
                  "r": (rx_in, ry_in), "sweep": 90, "ball": min(40, round(t * 0.8)),
                  "t": (w_stem, t)}, (0, 0), (1, 1, 0, 0)),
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
                 x_from=None):
    """Palatal hook tail (2026-12-18): optional horizontal bridge from x_from
    to x, then a 90° cw turn down from the base's hairline (x, y, thickness t)
    into an upright stem of width w_stem, ending in didot_palatal_poly."""
    xs = x + rx_in
    y_stem_top = round(y - ry_in + 6, 1)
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
    pieces.extend([
        ("curl", {"at": ("pt", x, y, t), "dir": 0, "turn": "cw",
                  "r": (rx_in, ry_in), "sweep": 90, "ball": min(40, round(t * 0.8)),
                  "t": (w_stem, t)}, (0, 0), (1, 1, 0, 0)),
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


def didot_fishhook_top(l, r, y_bot, y_top, sx=0.80, bold=False, overlap=40):
    """Top-left Didot fishhook rising straight out of stem [l, r] at y_bot up to
    y_top (vertical mirror of didot_palatal_poly): straight vertical stem at bottom,
    smooth taper into a Didot teardrop ball curling left at top."""
    depth = y_top - y_bot
    raw = didot_palatal_poly(l, r, y_top=depth + overlap, y_base=depth, depth=depth, sx=sx, bold=bold)

    def flip(pt):
        return (pt[0], round(y_top - pt[1], 1))

    out = []
    for item in raw:
        if isinstance(item[0], tuple):
            out.append((flip(item[0]), flip(item[1]), flip(item[2])))
        else:
            out.append(flip(item))
    return out


def didot_esh_curl_pieces(l, r, y_join, y_bot=-328, y_top=40, rx_left=240,
                          x_exit_dx=175, y_exit=-330, hair=54, t_left=110,
                          t_exit=96, overlap=60):
    """Smooth Didot bottom loop + crossing tail for ʆ (U+0286): leaves stem
    [l, r] vertically at y_join with exact stem width (0 step), tapers around
    an open loop and crosses back through the stem into a tapered exit tail."""
    k = 0.5523
    x_bot = round(l - rx_left * 0.48, 1)
    x_lo = round(l - rx_left, 1)
    x_li = round(x_lo + t_left, 1)
    ym = round((y_bot + y_top) / 2, 1)
    x_top = round((x_lo + r) / 2 - 10, 1)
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
         (x_ex_o, round(y_exit + k * dy_o, 1)),
         (x_ex_o, round(y_exit, 1))),
        (x_ex_i, round(y_exit, 1)),
        ((x_ex_i, round(y_exit + k * dy_i, 1)),
         (round(x_top + k * dx_i, 1), round(y_top - hair, 1)),
         (x_top, round(y_top - hair, 1))),
        (round(x_top - 4, 1), round(y_top - hair, 1)),
    ]
    return [("poly", p_loop, (0, 0), (1, 1, 0, 0)),
            ("poly", p_exit, (0, 0), (1, 1, 0, 0))]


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
