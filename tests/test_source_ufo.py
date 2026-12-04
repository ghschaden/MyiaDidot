"""Shared source-UFO resolution for committed and scratch (`build/only/`) UFOs."""

import importlib.util
import sys
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import drawn  # noqa: E402
import source_ufo  # noqa: E402
from quality import checks, curvature, derived  # noqa: E402


def _stem_lines_report():
    spec = importlib.util.spec_from_file_location(
        "stem_lines_report", ROOT / "scripts" / "quality" / "stem_lines.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _empty_ufo(path, *, angle=0, weight=400):
    f = ufoLib2.Font()
    f.info.unitsPerEm = 2048
    f.info.italicAngle = angle
    f.info.openTypeOS2WeightClass = weight
    f.save(path)
    return path


def test_source_of_sibling_fallback_and_override(tmp_path):
    sources = tmp_path / "sources"
    scratch = tmp_path / "only"
    sources.mkdir()
    scratch.mkdir()
    reg = _empty_ufo(sources / "MyiaDidot-Regular.ufo")
    it = _empty_ufo(sources / "MyiaDidot-Italic.ufo", angle=-15.2)
    explicit = _empty_ufo(tmp_path / "custom.ufo")

    # Scratch Bold with no sibling Regular falls back to sources/
    bold = _empty_ufo(scratch / "MyiaDidot-Bold.ufo", weight=700)
    assert source_ufo.source_of(bold, sources_dir=sources) == reg
    assert source_ufo.regular_of(bold, sources_dir=sources) == reg

    # Scratch BoldItalic without sibling Italic falls back to sources/Italic
    bi = _empty_ufo(scratch / "MyiaDidot-BoldItalic.ufo", angle=-15.2, weight=700)
    assert source_ufo.source_of(bi, sources_dir=sources) == it
    assert source_ufo.regular_of(bi, sources_dir=sources) == reg

    # Scratch BoldItalic WITH sibling Italic prefers the sibling trial Italic
    scratch_it = _empty_ufo(scratch / "MyiaDidot-Italic.ufo", angle=-15.2)
    assert source_ufo.source_of(bi, sources_dir=sources) == scratch_it

    # Explicit source overrides both
    assert source_ufo.source_of(bi, source=explicit, sources_dir=sources) == explicit
    assert source_ufo.regular_of(bi, regular=explicit, sources_dir=sources) == explicit

    # Regular itself has no source_of
    assert source_ufo.source_of(reg, sources_dir=sources) is None


def test_all_five_tools_work_on_scratch_bold_without_sibling_regular(tmp_path):
    """A scratch Bold UFO (as `make only STYLE=Bold` writes under build/only/)
    has no sibling Regular UFO; checks, curvature, stem_lines, drawn and
    derived must fall back to sources/ rather than crashing or silently skipping."""
    bold_path = _empty_ufo(tmp_path / "MyiaDidot-Bold.ufo", weight=700)
    italic_path = _empty_ufo(tmp_path / "MyiaDidot-Italic.ufo", angle=-15.2)
    regular_committed = ROOT / "sources" / "MyiaDidot-Regular.ufo"

    assert drawn.source_of(bold_path) == regular_committed
    assert curvature.source_of(bold_path) == regular_committed

    sl = _stem_lines_report()
    assert sl.source_font(bold_path) is not None

    # checks.check() runs wobble + width without FileNotFoundError
    font = ufoLib2.Font.open(bold_path)
    assert checks.check(font, bold_path, kinds=("wobble", "width")) == {}

    # derived.derived() finds committed Regular for a scratch Italic
    it_font = ufoLib2.Font.open(italic_path)
    assert derived.derived(it_font, italic_path) == ([], {})
