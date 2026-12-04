"""A straight stem runs straight into its joins (scripts/stem_lines.py; the
designer, 2026-12-03, on the Bold Italic's p and w.sc): no knee between
its edge and its serif's flat, no edge out of line across a crotch, no edge
bending off its line before a join.

data/stem-lines.txt (per style, stem-lines-Bold.txt ...) lists what is
known and only shrinks; the bends are candidates for the eye, kept there
as the designer's until looked at.
"""

import importlib.util
import subprocess
from pathlib import Path

import ufoLib2
from conftest import style_data
from fontTools.ufoLib.glifLib import readGlyphFromString
from test_composites import read_list
from ufoLib2.objects import Glyph

ROOT = Path(__file__).resolve().parents[1]
# scripts/stem_lines.py and scripts/quality/stem_lines.py share a basename; load
# both by path so tests that put scripts/quality on sys.path never shadow it.
_core_spec = importlib.util.spec_from_file_location("_stem_lines_core", ROOT / "scripts" / "stem_lines.py")
stem_lines = importlib.util.module_from_spec(_core_spec)
_core_spec.loader.exec_module(stem_lines)
REPORT = ROOT / "scripts" / "quality" / "stem_lines.py"


def _report():
    spec = importlib.util.spec_from_file_location("stem_lines_report", REPORT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def glyph(draw):
    g = Glyph("x")
    pen = g.getPen()
    draw(pen)
    pen.closePath()
    g.width = 600
    return g


def stem_on_foot(pen, knee=None, top_x=100):
    """an upright stem 150 wide from a foot serif (y 0-60) to 700; its left
    edge from 100 up to 700 (at top_x above y 400, a crotch's gap between
    300 and 400 cut into it when top_x is given), into the foot by a
    bracket; knee: a short line (dx, dy) between edge and bracket"""
    pen.moveTo((20, 0))
    pen.lineTo((330, 0))
    pen.lineTo((330, 60))
    pen.lineTo((250, 60))
    pen.lineTo((250, 700))
    pen.lineTo((top_x, 700))
    if top_x != 100:
        pen.lineTo((top_x, 400))
        pen.lineTo((60, 350))
        pen.lineTo((100, 300))
    if knee:
        pen.lineTo((100, 100 + knee[1]))
        pen.lineTo((100 + knee[0], 100))
        pen.curveTo((100 + knee[0], 78), (82, 60), (60, 60))
    else:
        pen.lineTo((100, 100))
        pen.curveTo((100, 78), (82, 60), (60, 60))
    pen.lineTo((20, 60))


def test_a_sound_stem_has_no_finding():
    g = glyph(stem_on_foot)
    assert stem_lines.knees(g) == stem_lines.offsets(g) == stem_lines.bends(g) == []


def test_a_knee_at_the_stems_end_is_found():
    # w.sc 2026-12-03: a 12-unit line turning 14.5 degrees off the edge
    # before the bracket
    g = glyph(lambda pen: stem_on_foot(pen, knee=(-3, 11)))
    found = stem_lines.knees(g)
    assert (100, 111) in [(x, y) for x, y, _ in found]
    assert all(2 < d <= 45 for _, _, d in found)


def test_an_edge_out_of_line_across_a_crotch_is_found():
    # w.sc's middle left edge, 8.9 off above its crotch; 1 off is in line
    assert [(x, y) for x, y, _ in stem_lines.offsets(glyph(lambda pen: stem_on_foot(pen, top_x=108)))] == [(100, 300)]
    assert stem_lines.offsets(glyph(lambda pen: stem_on_foot(pen, top_x=101))) == []
    # in a generated style only where its source is more nearly in line
    off, src_in, src_off = (glyph(lambda pen, t=t: stem_on_foot(pen, top_x=t)) for t in (108, 100.5, 107))
    assert stem_lines.offsets(off, src_in) and not stem_lines.offsets(off, src_off)


def bending(drift):
    """a stem whose left edge (going up from the foot) runs on above 600 by
    three curves near its line, drifting right by drift at the most"""
    def draw(pen):
        pen.moveTo((20, 0))
        pen.lineTo((330, 0))
        pen.lineTo((330, 60))
        pen.lineTo((250, 60))
        pen.lineTo((250, 900))
        pen.lineTo((100 + drift, 900))
        pen.curveTo((100 + drift, 860), (100 + drift, 820), (100 + drift, 780))
        pen.curveTo((100 + drift, 720), (100, 650), (100, 600))
        pen.lineTo((100, 100))
        pen.curveTo((100, 78), (82, 60), (60, 60))
        pen.lineTo((20, 60))
    return glyph(draw)


def test_a_stem_bending_before_its_join_is_found():
    # p 2026-12-03: its left edge 14 off its line from 620 to 790
    assert [(x, y) for x, y, _ in stem_lines.bends(bending(14))] == [(100, 600)]
    assert stem_lines.bends(bending(2)) == []


def test_the_bold_italics_p_and_wsc_before_their_mend():
    """the faults the designer found, as they were before the hand mends of
    2026-12-03 (bd2e2b34^), are found; the glyphs as drawn are clear"""
    def load(glif):
        try:
            data = subprocess.run(["git", "show", f"bd2e2b34^:sources/MyiaDidot-BoldItalic.ufo/glyphs/{glif}"],
                                  cwd=ROOT, capture_output=True, check=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None  # no history (an archive): the synthetic tests above hold
        g = Glyph(glif)
        readGlyphFromString(data, g, g.getPointPen())
        return g

    p, w = load("p.glif"), load("w.sc.glif")
    if p is None or w is None:
        return
    assert (282, 620) in [(x, y) for x, y, _ in stem_lines.bends(p)]
    knees = [(x, y) for x, y, _ in stem_lines.knees(w)]
    assert {(526, 904), (530, 915), (1032, 918)} <= set(knees)
    assert [(x, y) for x, y, _ in stem_lines.offsets(w)] == [(738, 646)]
    head = ufoLib2.Font.open(ROOT / "sources" / "MyiaDidot-BoldItalic.ufo")
    for name in ("p", "w.sc"):
        assert not stem_lines.knees(head[name]) and not stem_lines.offsets(head[name])
    assert not stem_lines.bends(head["p"])


def test_stems_run_straight_into_their_joins(ufo, ufo_path):
    report = _report()
    listed = read_list(style_data("stem-lines.txt", ufo_path).name)
    found = {report.key(*k): m for k, m in report.found(ufo, report.source_font(ufo_path)).items()}
    new = {k: v for k, v in found.items() if k not in listed}
    assert not new, ("stems not straight into their joins (python scripts/quality/stem_lines.py UFO --sheet): "
                     f"{new}")
    stale = sorted(set(listed) - set(found))
    assert not stale, f"mended, remove from the list: {stale}"


def test_update_test_data_stem_lines_preserves_existing_reasons(tmp_path, monkeypatch):
    """scripts/update_test_data.py --stem-lines writes the stem-lines format
    and preserves existing line comments while recording new findings."""
    import sys

    import update_test_data as updater

    ufo_path = tmp_path / "MyiaDidot-Regular.ufo"
    ufo = ufoLib2.Font()
    ufo.layers.defaultLayer.insertGlyph(glyph(lambda pen: stem_on_foot(pen, knee=(-3, 11))), "x")
    ufo.save(ufo_path)
    baseline = tmp_path / "stem-lines.txt"
    baseline.write_text("# header\nknee x 100,111 # kept note\n")
    monkeypatch.setattr(updater, "style_data", lambda *_: baseline)
    monkeypatch.setattr(updater, "read_list", lambda *_: {"knee x 100,111": "kept note"})
    monkeypatch.setattr(sys, "argv", ["update_test_data.py", "--stem-lines", "--ufo", str(ufo_path)])
    updater.main()
    lines = [ln for ln in baseline.read_text().splitlines() if not ln.startswith("#")]
    assert lines == ["knee x 100,111 # kept note", "knee x 97,100 # 15.3"]
