"""scripts/quality/curvature.py's runs measure on drawn shapes: a style that
only adds to every radius (emboldening) reads clean, one whose arc turns
tight then flat where its source turns evenly is found there. And the
generated styles' runs finds against their lists, data/curvature-Bold.txt
and curvature-BoldItalic.txt (accepted from the sheets 2026-11-27): a new
one fails, a gone one too (delete its line, or
scripts/update_test_data.py --curvature --ufo UFO)."""

import sys

import pytest
import ufoLib2
from conftest import ROOT, style_data
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import curvature  # noqa: E402

K = 0.5523  # a quarter circle's handle, over its radius


def ring(radius, cx=600, cy=600, uneven=False):
    """a glyph of one round contour; uneven: its top-left quarter drawn with
    short handles, flat at both ends and tight in the middle"""
    font = ufoLib2.Font()
    g = font.newGlyph("o")
    g.width = 1200
    r, k = radius, K * radius
    quarters = [((cx + r, cy), (cx + r, cy + k), (cx + k, cy + r), (cx, cy + r)),
                ((cx, cy + r), (cx - k, cy + r), (cx - r, cy + k), (cx - r, cy)),
                ((cx - r, cy), (cx - r, cy - k), (cx - k, cy - r), (cx, cy - r)),
                ((cx, cy - r), (cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))]
    if uneven:
        p0, _, _, p3 = quarters[1]
        quarters[1] = (p0, (cx - 0.2 * r, cy + r), (cx - r, cy + 0.2 * r), p3)
    pen = g.getPen()
    pen.moveTo(tuple(round(v) for v in quarters[0][0]))
    for _, a, b, c in quarters:
        pen.curveTo(*(tuple(round(v) for v in p) for p in (a, b, c)))
    pen.closePath()
    return g


def test_one_glyph_against_itself_reads_clean():
    g = ring(400)
    assert curvature.runs(g)
    assert curvature.run_finds(g, ring(400)) == []


def test_offset_alone_reads_clean():
    """every radius 80 units larger: what emboldening does"""
    assert curvature.run_finds(ring(480), ring(400)) == []


def test_uneven_arc_found_in_its_quarter():
    found = curvature.run_finds(ring(480, uneven=True), ring(400))
    assert found
    x, y = max(found, key=lambda f: abs(f["q"]))["at"]
    assert x < 600 and y > 600, (x, y)


def joined(before, node, after, start, end):
    """a glyph whose one smooth join at node meets a curve ending with the
    handles before and one starting with after (and a line back)"""
    font = ufoLib2.Font()
    g = font.newGlyph("j")
    g.width = 1500
    pen = g.getPen()
    pen.moveTo(start)
    pen.curveTo(*before, node)
    pen.curveTo(*after, end)
    pen.closePath()
    return g


def test_a_real_jump_is_a_join():
    """a quarter of radius 400 run on into one of radius 100: 4x, its
    handles long enough that no rounding explains it"""
    g = joined(((0, 221), (179, 400)), (400, 400), ((455, 400), (500, 355)), (0, 0), (500, 300))
    assert [(x, y) for x, y, *_ in curvature.jumps(g)] == [(400, 400)]


def test_a_jump_the_rounding_makes_is_not():
    """Regular nine's 837,876 (2026-12-02): a 5-unit handle, 61x on its
    integer coordinates, anything from 0 within half a unit"""
    g = joined(((830, 760), (837, 871)), (837, 876), ((837, 1191), (772, 1402)), (820, 700), (600, 1402))
    x, y, kb, ka = next(j for j in curvature.joins(g) if j[:2] == (837, 876))
    assert max(abs(kb), abs(ka)) / min(abs(kb), abs(ka)) >= curvature.JUMP
    assert curvature.jumps(g) == []


def test_curvature_runs(ufo, ufo_path):
    source = curvature.source_of(ufo_path)
    if source is None:
        pytest.skip("runs are read against a source style")
    listed = read_list(style_data("curvature.txt", ufo_path).name)
    found = curvature.run_keys(ufo, curvature.opened(source, ufo_path))
    new = {k: v for k, v in found.items() if k not in listed}
    stale = sorted(set(listed) - set(found))
    assert not new, ("curvature runs (python scripts/quality/curvature.py UFO --sheet PDF; if intended: "
                     f"update_test_data.py --curvature): {new}")
    assert not stale, f"curvature runs mended, remove from the list: {stale}"


def test_a_moderate_jump_at_an_extreme_is_found():
    """S's inner top (2026-12-10): radius 400 run on into 190 at a level
    tangent, 2.1x, under the 3x of `jumps`: only `extremes` reads it"""
    g = joined(((0, 221), (179, 400)), (400, 400), ((510, 400), (600, 290)), (0, 0), (600, 100))
    assert curvature.jumps(g) == []
    assert [(x, y) for x, y, *_ in curvature.extremes(g)] == [(400, 400)]


def test_the_same_jump_off_an_extreme_is_not_one():
    g = joined(((0, 221), (179, 330)), (400, 330), ((470, 380), (560, 290)), (0, 0), (600, 100))
    assert curvature.extremes(g) == []


def test_a_jump_the_source_has_too_is_not_found():
    g = joined(((0, 221), (179, 400)), (400, 400), ((510, 400), (600, 290)), (0, 0), (600, 100))
    assert curvature.extreme_finds(g, g) == []
    assert curvature.extreme_finds(g, ring(400))


def test_curvature_extremes(ufo, ufo_path):
    source = curvature.source_of(ufo_path)
    if source is None:
        pytest.skip("extremes are read against a source style")
    listed = read_list(style_data("curvature-extremes.txt", ufo_path).name)
    found = curvature.extreme_keys(ufo, curvature.opened(source, ufo_path))
    new = {k: v for k, v in found.items() if k not in listed}
    stale = sorted(set(listed) - set(found))
    assert not new, ("curvature jumps at extremes (python scripts/quality/curvature.py UFO GLYPH; if intended: "
                     f"update_test_data.py --curvature): {new}")
    assert not stale, f"curvature extremes mended, remove from the list: {stale}"
