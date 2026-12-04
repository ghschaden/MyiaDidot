"""T2's stage A (docs/claude/only.md): a generator's whole run into scratch
with --out, never into sources/. No generator is run whole here: make
reproduce holds the run's result on every commit, and --out only moves
where it is written."""

import os
import subprocess
import sys
from pathlib import Path

import fontforge_inputs
import only_sheet
import pytest
import scratch_out
import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


@pytest.mark.parametrize("script, target", [("make_bold.py", "MyiaDidot-Bold.ufo"),
                                            ("make_italic.py", "MyiaDidot-Italic.ufo")])
@pytest.mark.parametrize("out", ["sources/x.ufo", "sources/MyiaDidot-Bold.ufo", "sources/drafts/y.ufo"])
def test_out_under_sources_refused(script, target, out, tmp_path):
    before = subprocess.run(["git", "status", "--porcelain", "sources"], cwd=ROOT, capture_output=True, text=True).stdout
    r = subprocess.run([PY, "-I", str(ROOT / "scripts" / script), str(ROOT / "sources/MyiaDidot-Regular.ufo"),
                        str(ROOT / "sources" / target), "--out", str(ROOT / out)],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode != 0 and "under sources/" in r.stderr
    after = subprocess.run(["git", "status", "--porcelain", "sources"], cwd=ROOT, capture_output=True, text=True).stdout
    assert before == after
    assert not (ROOT / out).exists() or out == "sources/MyiaDidot-Bold.ufo"


def test_refused():
    assert scratch_out.refused(ROOT / "sources")
    assert scratch_out.refused(ROOT / "sources/../sources/a.ufo")
    assert scratch_out.refused(ROOT / "build/only/x")  # not a UFO
    assert scratch_out.refused(ROOT / "build/only/MyiaDidot-Bold.ufo") is None


def test_prepare_copies_and_drafts_beside_it(tmp_path, monkeypatch):
    monkeypatch.setattr(fontforge_inputs, "READ_ONLY", False)
    monkeypatch.setattr(fontforge_inputs, "DRAFTS_UFO", fontforge_inputs.DRAFTS_UFO)
    target = tmp_path / "T.ufo"
    font = ufoLib2.Font()
    font.newGlyph("a").width = 500
    font.save(target)
    out = tmp_path / "scratch" / "O.ufo"
    out.mkdir(parents=True)
    (out / "stale.txt").write_text("from an older run")
    assert scratch_out.prepare(target, out) == out.resolve()
    # the drafts go to a copy beside OUT, never to sources/drafts
    assert fontforge_inputs.DRAFTS_UFO == (tmp_path / "scratch" / "O-drafts.ufo").resolve()
    assert (fontforge_inputs.DRAFTS_UFO / "metainfo.plist").exists()
    assert not fontforge_inputs.READ_ONLY
    assert not (out / "stale.txt").exists()
    assert ufoLib2.Font.open(out)["a"].width == 500
    with pytest.raises(SystemExit):
        scratch_out.prepare(target, target)


def test_read_only_store_refuses_a_draft_to_make(monkeypatch):
    """a scratch run never calls FontForge into sources/drafts: asked for a
    draft anew it ends, naming make generate"""
    monkeypatch.setattr(fontforge_inputs, "READ_ONLY", True)
    up = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Italic.ufo")
    with pytest.raises(SystemExit, match="make generate"):
        fontforge_inputs.drafts(up, 0.7, "1/1", redraft=True)


def test_sheet_words():
    w = only_sheet.words(["v"]).split()
    assert w[:2] == ["nvo", "HvO"] and len(w) == 5 and all("v" in x for x in w[2:])
    font = ufoLib2.Font.open(ROOT / "sources/MyiaDidot-Bold.ufo")
    assert only_sheet.characters(font, ["n", "aacute", "f_f"])[:2] == ["n", "á"]


def _run_singles(env=None):
    env = os.environ if env is None else env
    val = env.get("ONLY_SINGLES")
    if val is not None:
        return val.lower() not in ("", "0", "false", "no")
    return env.get("CI", "").lower() == "true"


RUN_SINGLES = _run_singles()
TIER3 = pytest.mark.skipif(
    not RUN_SINGLES,
    reason="tier 3 single-glyph --only checks (run via make only-check, CI, or ONLY_SINGLES=1)",
)

BOLD_SINGLES = [["a"], ["b"], ["O"], ["e"], ["T", "hyphen"], ["gravecomb"]]
BOLD_ITALIC_SINGLES = [["hyphen"], ["a"], ["T"], ["m"], ["uni044C"], ["y"]]
ITALIC_SINGLES = [["hyphen"], ["a"], ["T"], ["m"], ["W"], ["uni044C"], ["y"], ["e"], ["b"],
                  ["Q"], ["uni0442"], ["Alpha"], ["t"]]


def _assert_only_matches_committed(script, source_ufo, target_ufo, asked, tmp_path, timeout=900):
    out = tmp_path / target_ufo
    before = subprocess.run(["git", "status", "--porcelain", "sources", "tests/data"], cwd=ROOT,
                            capture_output=True, text=True).stdout
    r = subprocess.run([PY, "-I", str(ROOT / "scripts" / script), str(ROOT / "sources" / source_ufo),
                        str(ROOT / "sources" / target_ufo), "--only", *asked, "--out", str(out)],
                       capture_output=True, text=True, timeout=timeout)
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-800:]
    assert "come out as committed" in r.stdout
    from check_reproducible import differences

    lines = [ln for ln in differences(ufoLib2.Font.open(out), ufoLib2.Font.open(ROOT / "sources" / target_ufo))
             if ln.startswith("glyph ")]
    assert not lines, lines[:5]
    after = subprocess.run(["git", "status", "--porcelain", "sources", "tests/data"], cwd=ROOT,
                           capture_output=True, text=True).stdout
    assert before == after


def test_run_singles_env():
    assert not _run_singles({})
    assert _run_singles({"CI": "true"})
    assert _run_singles({"ONLY_SINGLES": "1"})
    assert not _run_singles({"ONLY_SINGLES": "0", "CI": "true"})


# stage B, tier 2 (docs/claude/only.md): one combined sample run per generated
# style on every commit: what is asked for comes out as the whole run made it,
# and what is read but not asked for comes out as committed.
def test_bold_only_sample_makes_the_glyphs_as_committed(tmp_path):
    _assert_only_matches_committed("make_bold.py", "MyiaDidot-Regular.ufo", "MyiaDidot-Bold.ufo",
                                   [g for grp in BOLD_SINGLES for g in grp], tmp_path, timeout=300)


def test_bold_italic_only_sample_makes_the_glyphs_as_committed(tmp_path):
    _assert_only_matches_committed("make_bold.py", "MyiaDidot-Italic.ufo", "MyiaDidot-BoldItalic.ufo",
                                   [g for grp in BOLD_ITALIC_SINGLES for g in grp], tmp_path, timeout=900)


def test_italic_only_sample_makes_the_glyphs_as_committed(tmp_path):
    _assert_only_matches_committed("make_italic.py", "MyiaDidot-Regular.ufo", "MyiaDidot-Italic.ufo",
                                   [g for grp in ITALIC_SINGLES for g in grp], tmp_path, timeout=900)


# stage B, tier 3 (docs/claude/only.md): each sample glyph asked for alone
# (finds missing edges that a combined closure masks); run via `make only-check`,
# CI, or pre-commit when only.py / only_run.py / a generator's main() changes.
@TIER3
@pytest.mark.parametrize("asked", BOLD_SINGLES)
def test_bold_only_makes_the_glyphs_as_committed(asked, tmp_path):
    _assert_only_matches_committed("make_bold.py", "MyiaDidot-Regular.ufo", "MyiaDidot-Bold.ufo",
                                   asked, tmp_path, timeout=300)


@TIER3
@pytest.mark.parametrize("asked", BOLD_ITALIC_SINGLES)
def test_bold_italic_only_makes_the_glyphs_as_committed(asked, tmp_path):
    _assert_only_matches_committed("make_bold.py", "MyiaDidot-Italic.ufo", "MyiaDidot-BoldItalic.ufo",
                                   asked, tmp_path, timeout=900)


@TIER3
@pytest.mark.parametrize("asked", ITALIC_SINGLES)
def test_italic_only_makes_the_glyphs_as_committed(asked, tmp_path):
    _assert_only_matches_committed("make_italic.py", "MyiaDidot-Regular.ufo", "MyiaDidot-Italic.ufo",
                                   asked, tmp_path, timeout=900)


def test_a_measure_cannot_be_asked_for_in_a_run():
    r = subprocess.run([PY, "-I", str(ROOT / "scripts/make_bold.py"), str(ROOT / "sources/MyiaDidot-Regular.ufo"),
                        str(ROOT / "sources/MyiaDidot-Bold.ufo"), "--only", "zero"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode != 0 and "measure" in (r.stdout + r.stderr)


def test_the_equivalence_check_can_fail(tmp_path):
    """tier 4: a glyph read but not asked for that comes out unlike the
    committed makes the run end with 2 and list it (an edge the graph lacks,
    or a pass that looks at glyphs it is not told to)"""
    import only_run

    def font(width_b):
        f = ufoLib2.Font()
        f.info.unitsPerEm = 2048
        for name, width in (("a", 500), ("b", width_b)):
            g = f.newGlyph(name)
            g.width = width
            pen = g.getPen()
            pen.moveTo((0, 0))  # clockwise, as the run winds what it saves
            pen.lineTo((100, 100))
            pen.lineTo((100, 0))
            pen.closePath()
        return f

    target, work, out = tmp_path / "T.ufo", tmp_path / "w" / "W.ufo", tmp_path / "o" / "O.ufo"
    font(600).save(target)
    work.parent.mkdir()
    font(650).save(work)
    ctx = only_run.Context(tmp_path / "S.ufo", target, out, {"a"}, {"a", "b"}, work, False)
    assert ctx.finish() == 2
    work.parent.mkdir()  # (finish removed the work folder)
    font(600).save(work)
    ctx2 = only_run.Context(tmp_path / "S.ufo", target, out, {"a"}, {"a", "b"}, work, False)
    assert ctx2.finish() == 0


def test_every_stored_draft_is_fitted_or_named_raw():
    """family 3 (longtail.md): each raw draft has its fit recorded, a fitted
    one beside it in the layer `fitted`, a raw one with the gate's reason"""
    store = ufoLib2.Font.open(fontforge_inputs.DRAFTS_UFO)
    status = store.lib[fontforge_inputs.FIT_KEY]
    layer = store.layers[fontforge_inputs.FITTED_LAYER]
    assert set(status) == set(store.keys())
    for name, why in status.items():
        assert (why == "fitted") == (name in layer), name
        assert why == "fitted" or why.startswith("raw: "), name
    assert set(layer.keys()) <= set(store.keys())


def test_a_new_draft_is_fitted_when_stored(monkeypatch):
    store = ufoLib2.Font()
    for name in ("a.sc", "b.sc"):
        g = store.newGlyph(name)
        g.width = 600
    calls = []

    def fake(glyph):
        calls.append(glyph.name)
        if glyph.name == "b.sc":
            return None, "raw: a step, the draft's own"
        new = ufoLib2.objects.Glyph(glyph.name)
        new.width = 601
        return new, "fitted"

    monkeypatch.setattr(fontforge_inputs, "fit_draft", fake)
    fontforge_inputs.fit_store(store, ["a.sc", "b.sc", "gone.sc"])
    assert calls == ["a.sc", "b.sc"]
    assert store.lib[fontforge_inputs.FIT_KEY] == {"a.sc": "fitted", "b.sc": "raw: a step, the draft's own"}
    layer = store.layers[fontforge_inputs.FITTED_LAYER]
    assert list(layer.keys()) == ["a.sc"] and layer["a.sc"].width == 601
