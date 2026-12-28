"""scripts/result_cache.py: a kept result is used only where nothing that
decides it has changed, and what its key leaves out is really not used."""

import json
import subprocess
import sys

import pytest
import result_cache
from conftest import ROOT, SOURCES
from result_cache import FINISH, PAIRS, RELEASE, SHAPING, Code

# run in a fresh interpreter: the project's files it opens, sources/ too
AUDIT = """
import json, os, sys
root, seen = sys.argv[1] + os.sep, set()
def hook(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.abspath(os.fsdecode(args[0]))
        if path.startswith(root) and not path.startswith(root + ".venv"):
            seen.add(os.path.relpath(path, root))
sys.addaudithook(hook)
sys.path[:0] = [root + "scripts", root + "scripts/quality"]
{run}
print("SEEN" + json.dumps(sorted(seen)))
"""
FINISH_RUN = """
import mark_anchors, ufoLib2
mark_anchors.finish(ufoLib2.Font.open(sys.argv[2]))
"""
PAIRS_RUN = """
import nearest, quote_letters, spacing_audit
from pathlib import Path
font = spacing_audit.Font(sys.argv[2])
assert nearest.gap(font, "Tu") and nearest.gap(font, "nn", (nearest.SC, nearest.SC)) and quote_letters.gap(font, "(l")
# the judgement whole, on some pairs, our own font in the references' place
nearest.references = quote_letters.references = lambda style: [Path(sys.argv[2])] * 4
some = dict(list(nearest.items(font.b.cmap).items())[::400])
nearest.items = lambda cmap: some
nearest.findings("Regular", sys.argv[2], floor=1000)
quote_letters.OTHERS = (("AB", False, 4), ("д", True, 3))
quote_letters.findings("Regular", sys.argv[2])
"""
SHAPING_RUN = """
import itertools, shaping_baselines
from font_shaping import Shaper
shaper = Shaper(sys.argv[2])
corpus = shaping_baselines.full_corpus
shaping_baselines.full_corpus = lambda cmap: itertools.islice(corpus(cmap), 2000)
shaping_baselines.full_digest(shaper, shaper.cmap)
"""


def opened(run, path):
    done = subprocess.run([sys.executable, "-I", "-B", "-c", AUDIT.replace("{run}", run), str(ROOT), str(path)],
                          capture_output=True, text=True, timeout=600, check=False)
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(done.stdout.rsplit("SEEN", 1)[1])


def unkeyed(found, code, inputs=()):
    """The files opened that are neither code's modules nor inputs."""
    known = result_cache.modules(code)
    out = []
    for name in found:
        module = name.rsplit("/", 1)[-1].split(".")[0]
        if not (name.endswith((".py", ".pyc")) and module in known) and not name.startswith(tuple(inputs)):
            out.append(name)
    return out


@pytest.mark.parametrize("style", ["Regular", "Italic"])  # an upright draws its short forms, an italic has them
def test_finishing_a_font_uses_only_what_its_key_holds(style):
    ufo = SOURCES / f"MyiaDidot-{style}.ufo"
    inputs = [str(ufo.relative_to(ROOT))] if ufo.is_relative_to(ROOT) else []
    found = opened(FINISH_RUN, ufo)
    assert any("mark_anchors" in f for f in found)
    assert not unkeyed(found, FINISH, inputs)
    assert result_cache.modules(FINISH).keys() <= result_cache.modules(RELEASE).keys()


@pytest.mark.parametrize("run, code, inputs", [(PAIRS_RUN, PAIRS, ["tests/data/common-pairs.txt"]), (SHAPING_RUN, SHAPING, [])],
                         ids=["pairs", "shaping"])
def test_a_measurement_uses_only_what_its_key_holds(run, code, inputs):
    from font_builds import compiled_variant

    found = opened(run, compiled_variant(SOURCES / "MyiaDidot-Regular.ufo", "test_otf"))
    assert any(code.entries[0] in f for f in found)
    assert not unkeyed(found, code, inputs)


@pytest.fixture
def made(tmp_path, monkeypatch):
    monkeypatch.setattr(result_cache, "directory", lambda: tmp_path / "results")
    monkeypatch.delenv("MYIA_RECHECK", raising=False)
    return []


def test_a_value_is_kept_until_something_changes(made, tmp_path, monkeypatch):
    font = tmp_path / "font"
    font.write_text("one")

    def get(kind="x", code=SHAPING, more="a"):
        return result_cache.value(kind, code, [font, more], lambda: made.append(1) or {"n": [len(made), None, "ł"]})

    assert get() == get() == {"n": [1, None, "ł"]}
    get("y"), get(code=Code(("respace",))), get(more="b")
    assert len(made) == 4
    font.write_text("two")
    get()
    assert len(made) == 5
    monkeypatch.setattr(result_cache, "toolchain", lambda: {"python": "other"})
    get(), get()
    assert len(made) == 6
    monkeypatch.setenv("MYIA_SOMETHING", "1")
    get()
    assert len(made) == 7
    monkeypatch.setenv("MYIA_RECHECK", "1")
    get(), get()
    assert len(made) == 9


def test_changed_code_is_another_key(tmp_path, monkeypatch):
    (tmp_path / "quality").mkdir()
    (tmp_path / "one.py").write_text("def f():\n    import two\n")
    (tmp_path / "quality" / "two.py").write_text("x = 1\n")
    monkeypatch.setattr(result_cache, "SCRIPTS", tmp_path)
    code, seen = Code(("one",)), []
    for text in ("x = 1\n", "x = 1  # a comment\n", "x = 2\n"):
        (tmp_path / "quality" / "two.py").write_text(text)
        seen.append(result_cache.key("k", code, []))
    assert seen[0] == seen[1] != seen[2]
    assert result_cache.modules(Code(("one",), frozenset({"two"}))).keys() == {"one"}
    with pytest.raises(ValueError):
        result_cache.modules(Code(("three",)))


def test_a_failure_or_a_damaged_entry_is_not_kept(made):
    def fail():
        raise RuntimeError

    with pytest.raises(RuntimeError):
        result_cache.value("x", SHAPING, [], fail)
    with pytest.raises(RuntimeError):
        result_cache.files("f", SHAPING, [], ["a"], lambda out: fail())
    assert result_cache.value("x", SHAPING, [], lambda: 1) == 1
    next(result_cache.directory().glob("*.json")).write_text('{"kind"')
    assert result_cache.value("x", SHAPING, [], lambda: 2) == 2

    def write(out):
        made.append(1)
        (out / "a").write_text("font")

    path, = result_cache.files("f", SHAPING, [], ["a"], write)
    assert result_cache.files("f", SHAPING, [], ["a"], write) == [path] and len(made) == 1
    path.write_text("fon")
    path, = result_cache.files("f", SHAPING, [], ["a"], write)
    assert path.read_text() == "font" and len(made) == 2
