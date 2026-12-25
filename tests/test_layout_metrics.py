"""The line height, the common glyphs' widths and the kerning between them
stay as recorded (README.md, "Versions and layout stability";
scripts/layout_metrics.py)."""

import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import layout_metrics as metrics  # noqa: E402
from baseline_support import style_data  # noqa: E402


@pytest.fixture(scope="module")
def recorded(ufo_path):
    return json.loads(style_data("layout-metrics.json", ufo_path).read_text(encoding="utf-8"))


def test_layout_unchanged(ufo, ufo_path, recorded):
    found = metrics.changes(recorded, ufo)
    assert not found, (f"{len(found)} changes to what documents are laid out with (from 1.000 on only with a new "
                       "major version; before it, update_test_data.py --metrics): " + "; ".join(found[:20]))


def test_common_glyphs_held(ufo, recorded):
    """The set is not empty of what it is for: each kind README names."""
    for name in ("space", "one", "period", "a", "Aacute", "alpha", "uni0436", "a.sc", "f_f_h", "oneoldstyle", "one.tf"):
        assert name in ufo, name
        assert name in recorded["widths"], name
    assert "uni0283" not in recorded["widths"]  # esh: rare


def test_a_change_is_found(ufo, recorded):
    """A width, a pair, a group's member, the line height and a glyph taken
    away are each found; a new glyph and a rare one's width are not."""
    font = copy.deepcopy(ufo)
    assert metrics.changes(recorded, font) == []
    font.newGlyph("brandnew").width = 500
    font["uni0283"].width += 10
    assert metrics.changes(recorded, font) == []
    font["n"].width += 1
    font.kerning["n", "o"] = font.kerning.get(("n", "o"), 0) - 7
    font.info.openTypeHheaAscender += 1
    del font["one.tf"]
    found = metrics.changes(recorded, font)
    assert {f.split(":")[0] for f in found} == {"width", "kerning", "line height", "glyph gone"}
    assert len([f for f in found if f.startswith("kerning: n o ")]) == 1


def test_recording_closed_from_1_000():
    class Info:
        versionMajor = 1

    class Font:
        info = Info

    assert not metrics.may_record({"major": 1}, Font)
    assert metrics.may_record({"major": 0}, Font)
    Info.versionMajor = 2
    assert metrics.may_record({"major": 1}, Font)
