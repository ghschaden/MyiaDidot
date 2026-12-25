"""scripts/lint_cache.py: what glyph_lint finds, kept only under the exact
outline, kinds and code that gave it."""

import copy

import glyph_lint
import lint_cache
import pytest
from conftest import style_data
from test_composites import read_list


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(lint_cache, "path", lambda: tmp_path / "lint.sqlite")
    monkeypatch.delenv("MYIA_RECHECK", raising=False)
    run = []
    whole = glyph_lint.lint_glyph
    monkeypatch.setattr(glyph_lint, "lint_glyph", lambda font, g, kinds=glyph_lint.KINDS: run.append(g.name) or whole(font, g, kinds))
    return run


def test_finds_what_the_lint_finds(ufo, ufo_path, cache):
    known = sorted({k.split()[0] for k in read_list(style_data("glyph-lint.txt", ufo_path).name)})[:20]
    listed = known + sorted(set(ufo.keys()) - set(known))[::150]
    expected = glyph_lint.lint(ufo, listed)
    assert set(known) <= set(expected)  # (some findings to keep, where the style has any)
    assert lint_cache.lint(ufo, listed) == expected
    cache.clear()
    assert lint_cache.lint(ufo, listed) == expected
    assert cache == []  # all kept


def test_any_change_is_linted_again(ufo, cache, monkeypatch):
    font = copy.deepcopy(ufo)
    names = ["n", "o"]
    lint_cache.lint(font, names)
    cache.clear()
    p = next(p for p in font["n"].contours[0].points if p.type)
    p.x += 1
    lint_cache.lint(font, names)
    assert cache == ["n"]
    cache.clear()
    p.smooth = not p.smooth
    lint_cache.lint(font, names)
    assert cache == ["n"]
    cache.clear()
    lint_cache.lint(font, names, glyph_lint.INK_KINDS)
    assert cache == names
    cache.clear()
    monkeypatch.setenv("MYIA_RECHECK", "1")
    lint_cache.lint(font, names)
    assert cache == names
    monkeypatch.delenv("MYIA_RECHECK")
    cache.clear()
    monkeypatch.setattr(lint_cache, "code_key", lambda: "other code")
    lint_cache.lint(font, names)
    assert cache == names


def test_a_broken_file_is_no_cache(ufo, cache):
    lint_cache.path().write_text("not a database, and long enough to be read as one" * 40)
    assert lint_cache.lint(ufo, ["n"]) == glyph_lint.lint(ufo, ["n"])
