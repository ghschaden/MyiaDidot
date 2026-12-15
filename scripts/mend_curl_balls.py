"""TODO 4, the Regular's curl balls (2026-12-15): scripted hand fixes on kept derived glyphs.

    python scripts/mend_curl_balls.py [UFO]

UFO: the Regular (default sources/MyiaDidot-Regular.ufo), or the Bold (its ƴ
alone, then marked drawn: see bold()). A RECORD once run:
each edit asserts the points it replaces, so it refuses a glyph that changed.

The corners left by regular_curl.py (FONTLOG 2026-11-24) were thought to be
balls from before derive.curl put the ball on the edge's normal; Ƙ and ⱳ
re-derived today keep them (a circle in a circular ring: the corner is the
union's, where the two touch), so they are mended in place:

  uni0198     Ƙ    1329,1111 (3.2 deg): ball meets the ring, handles put in line
  uni2C73     ⱳ    1591,714 (4.7 deg): the same
  uni01B4     ƴ    the arm's inner edge pinched from 54 to 47 units into the curl
                   (830,810 3.2, 822,786 1.1 and 857,909 10.9 deg; stem-lines offset
                   806,741): one line from 407,-408 at the arm's 70.9 deg, meeting the
                   ring's inner circle where it is tangent (863,906)
  uni01B4.sc  ƴ.sc the enlargement's 14-unit stub at 963,969 (18.3 deg) dropped and
                   the inner join put in line; the outer edge's 1.7 deg at 889,971 one line
"""
import math
import sys
from pathlib import Path

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_joins  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def xy(c):
    return [(p.x, p.y) for p in c.points]


def drop(c, i, old):
    assert (c.points[i].x, c.points[i].y) == old, (i, old)
    del c.points[i]


def snap(g, x, y):
    """the shorter handle of the node at x,y put on the whole-unit point nearest
    the longer one's line, at 0.6-1.6 times its length (a 10-unit handle rounded
    stands up to 5 degrees off: Ƙ, ⱳ)"""
    for c in g:
        P = c.points
        for i, p in enumerate(P):
            if p.type and (p.x, p.y) == (x, y):
                a, b = P[i - 1], P[(i + 1) % len(P)]
                s, l = sorted((a, b), key=lambda h: math.dist((h.x, h.y), (x, y)))
                ux, uy = x - l.x, y - l.y
                n = math.hypot(ux, uy)
                d = math.dist((s.x, s.y), (x, y))
                best = min(((abs(math.atan2((hx - x) * uy - (hy - y) * ux, (hx - x) * ux + (hy - y) * uy)), hx, hy)
                            for hx in range(round(x - 2 * d), round(x + 2 * d) + 1)
                            for hy in range(round(y - 2 * d), round(y + 2 * d) + 1)
                            if 0.6 * d <= math.dist((hx, hy), (x, y)) <= 1.6 * d), key=lambda t: t[0])
                assert math.degrees(best[0]) < 0.6 and n, (g.name, x, y, best)
                s.x, s.y = best[1], best[2]
                return
    raise ValueError(f"{g.name}: no node at {x},{y}")


def bold(path):
    """the Bold ƴ (emboldened whole from the Regular's, data_bold.BOLD_KEEP_WHOLE):
    below the crotch the main stroke's left edge stood near upright from -63 to
    18 and met the thick arm in a 13.6-degree corner at 438,94 (the designer,
    2026-12-15): one curve from the stroke's line (486,-127, 70.3 deg) onto the
    arm's (438,94, 111.3 deg), turning one way as the Bold y's; marked drawn."""
    from ufoLib2.objects import Point
    f = ufoLib2.Font.open(path)
    c = f["uni01B4"].contours[0]
    assert xy(c)[19:26] == [(486, -127), (496, -99), (491, -63), (491, -26), (491, 18), (461, 61), (438, 94)]
    c.points[20:26] = [Point(496, -99), Point(478, -8), Point(438, 94, "curve", smooth=True)]
    # above the crotch: a 0.5-degree bend, 1.2 units off the line to the curl
    drop(c, [p.x for p in c.points].index(806), (806, 757))
    smooth_joins.align(f["uni01B4"], 865, 921, r=2)  # the curl's handle on that line
    f.save()


def w_joins(path):
    """Ⱳ and ⱳ.sc (the second run, 2026-12-15): the ring's inner curve went on
    by a 5-7 unit line and a short curve (3-7 deg corners) into the arm's inner
    edge; both dropped, the curve run straight onto that edge, its handle on it.
    The edge moves under 2 units at its top and stays at the arm's 73.7 deg."""
    f = ufoLib2.Font.open(path)
    edits = (("uni2C72", (1939, 1256), [(1937, 1249), (1935, 1240), (1933, 1232), (1931, 1223)]),
             ("uni2C73.sc", (1485, 908), [(1484, 903), (1482, 897), (1481, 891), (1479, 884)]))
    if f.info.styleName == "Bold":  # the Bold's Ⱳ, made again by the recipe from the Bold W, has the same crumb: marked drawn
        edits = (("uni2C72", (2049, 1258), [(2046, 1249), (2044, 1241), (2042, 1232), (2040, 1223)]),)
    for name, end, old in edits:
        c = f[name].contours[0]
        i = xy(c).index(end)
        assert xy(c)[i + 1:i + 5] == old, (name, xy(c)[i + 1:i + 5])
        del c.points[i + 1:i + 5]
        smooth_joins.align(f[name], *end, r=2)
    f.save()


def v_ball(path):
    """ʋ's ball (drawn 2026-10-27; the designer, 2026-12-15): a circle (486,706 r 78)
    with crumbs where it meets the strokes. Below, 550,661-547,655 (8 deg): the
    quarter 564,706-486,628 drawn again as one circular arc. Inside, 410,727 and a
    crumb to 418,742 (14 and 12 deg): the arc from 408,706 run on to 417,742, where
    the circle's tangent is the hairline's 62.7 deg, and the hairline leaves it smooth."""
    from ufoLib2.objects import Point
    f = ufoLib2.Font.open(path)
    g = f["uni028B"]
    c = g.contours[0]
    assert xy(c)[22:41] == [(564, 706), (564, 689), (559, 674), (550, 661), (549, 659), (549, 657), (547, 655),
                            (532, 639), (510, 628), (486, 628), (443, 628), (408, 663), (408, 706), (408, 713),
                            (409, 720), (410, 727), (412, 732), (414, 737), (418, 742)]
    c.points[34:41] = [Point(408, 706, "curve", smooth=True), Point(408, 718), Point(411, 731),
                       Point(417, 742, "curve", smooth=True)]
    c.points[23:31] = [Point(564, 663), Point(529, 628)]
    smooth_joins.align(g, 417, 742, r=2)
    f.save()


def main(path):
    part = {"w": w_joins, "v": v_ball}.get(sys.argv[2] if len(sys.argv) > 2 else None)
    if part:
        return part(path)
    if "Bold" in str(path):
        return bold(path)
    f = ufoLib2.Font.open(path)
    smooth_joins.align(f["uni0198"], 1329, 1111, r=2)
    snap(f["uni0198"], 1329, 1111)
    smooth_joins.align(f["uni2C73"], 1591, 714, r=2)
    snap(f["uni2C73"], 1591, 714)

    c = f["uni01B4"].contours[0]
    assert xy(c)[61:65] == [(857, 909), (830, 810), (822, 786), (806, 741)]
    drop(c, 64, (806, 741))
    drop(c, 63, (822, 786))
    drop(c, 62, (830, 810))
    c.points[61].x, c.points[61].y = 863, 906
    smooth_joins.align(f["uni01B4"], 863, 906, r=2)

    g = f["uni01B4.sc"]
    c = g.contours[0]
    drop(c, 35, (963, 969))
    drop(c, 6, (889, 971))
    smooth_joins.align(g, 965, 983, r=2)
    smooth_joins.align(g, 905, 1002, r=2)
    f.save()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "sources/MyiaDidot-Regular.ufo")
