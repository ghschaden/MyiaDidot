"""scripts/generate_copy.py and write_back.py: sources/ is written only by a
run that has made every style, and never over an edit made meanwhile."""

import generate_copy
import pytest
import ufoLib2


@pytest.fixture
def tree(tmp_path, monkeypatch):
    monkeypatch.setattr(generate_copy, "ROOT", tmp_path)
    monkeypatch.setattr(generate_copy, "SOURCES", tmp_path / "sources")
    monkeypatch.setattr(generate_copy, "WORK", tmp_path / "build" / "generate")
    for path in [*map(generate_copy.name, generate_copy.STYLES), generate_copy.DRAFTS]:
        font = ufoLib2.Font()
        for name in "ab":
            font.newGlyph(name).width = 500
        (tmp_path / "sources" / path).parent.mkdir(parents=True, exist_ok=True)
        font.save(tmp_path / "sources" / path)
    generate_copy.begin()
    return tmp_path


def width(path, glyph="a"):
    return ufoLib2.Font.open(path)[glyph].width


def make(tree, style, drop=None):
    """a generator's run: the style's copy changed"""
    path = tree / "build" / "generate" / generate_copy.name(style)
    font = ufoLib2.Font.open(path, lazy=False)
    font["a"].width = 600
    if drop:
        del font[drop]
    font.save(path, overwrite=True)


def files(tree):
    return {p.relative_to(tree): p.read_bytes() for p in (tree / "sources").rglob("*") if p.is_file()}


def test_only_the_styles_made_are_written(tree):
    make(tree, "Bold", drop="b")
    make(tree, "Italic")
    assert width(tree / "sources" / generate_copy.name("Bold")) == 500  # not before the end
    assert generate_copy.finish("Bold") == 0
    bold = ufoLib2.Font.open(tree / "sources" / generate_copy.name("Bold"))
    assert bold["a"].width == 600 and "b" not in bold
    assert not list((tree / "sources" / generate_copy.name("Bold")).rglob("b.glif"))  # its file gone too
    assert width(tree / "sources" / generate_copy.name("Italic")) == 500
    assert not (tree / "build" / "generate").exists()


def test_the_drafts_go_with_the_italic(tree):
    drafts = generate_copy.drafts_for(tree / "build" / "generate" / generate_copy.name("Italic"))
    font = ufoLib2.Font()
    font.newGlyph("a").width = 700
    font.save(drafts)
    assert generate_copy.finish("Italic") == 0
    assert width(tree / "sources" / generate_copy.DRAFTS) == 700


def test_an_edit_made_meanwhile_is_kept(tree, capsys):
    make(tree, "Bold")
    make(tree, "BoldItalic")
    path = tree / "sources" / generate_copy.name("BoldItalic")
    font = ufoLib2.Font.open(path, lazy=False)
    font["b"].width = 444
    font.save(path, overwrite=True)
    before = files(tree)
    assert generate_copy.finish("Bold", "BoldItalic") == 1  # neither: they are one run
    assert files(tree) == before
    assert "changed while it ran" in capsys.readouterr().err


def test_a_style_not_made_writes_nothing(tree):
    import shutil

    make(tree, "Bold")
    shutil.rmtree(tree / "build" / "generate" / generate_copy.name("BoldItalic"))
    before = files(tree)
    assert generate_copy.finish("Bold", "BoldItalic") == 1
    assert files(tree) == before
