"""LaTeX places the marks where HarfBuzz does.

LuaLaTeX has a shaper of its own (Renderer=Node, its default), XeLaTeX and
Renderer=HarfBuzz use HarfBuzz: the same page from the three is compared as
an image, a pixel's rounding apart. The width of a line, which is all that
was compared before, says nothing of a mark."""

import shutil
import subprocess

import pytest
from PIL import Image, ImageChops, ImageFilter

LINES = ["ʃ́ θ̃ ʔ̃ ä̂ ĩ̂ t͡ʃ d͡ʒ k͜p u͜ɪ̯ t͡ɬ̃", "ɨ́ ʝ̃ ị́ į́ í̥ ◌͡◌ Ǻ̃ ŋ̩ ɖ̥ β́ ɛ̃́ ɔ̰",
         r"{\addfontfeatures{Letters=SmallCaps}б́ ф́ þ̃ ŋ̃ ş̣ ʒ̥ į́ ɨ́ ñ}", "ᾱ́ ἄ ῧ é̄ T̃o V́a fi̊ AVATAR 1987"]
ENGINES = {"node": ("lualatex", "Renderer=Node"), "harfbuzz": ("lualatex", "Renderer=HarfBuzz"), "xelatex": ("xelatex", "")}

pytestmark = pytest.mark.skipif(
    not all(shutil.which(p) for p in ("lualatex", "xelatex", "pdftoppm")), reason="needs lualatex, xelatex, pdftoppm")


def page(folder, name, engine, options, lines=LINES):
    body = "\n\n".join(rf"\noindent {line}" for line in lines)
    (folder / f"{name}.tex").write_text(
        "\\documentclass{article}\n\\usepackage{fontspec}\n"
        "\\usepackage[paperwidth=17cm,paperheight=10cm,margin=1cm]{geometry}\n"
        f"\\setmainfont{{font.otf}}[Path=./,{options}]\n\\pagestyle{{empty}}\n"
        f"\\begin{{document}}\\fontsize{{26}}{{54}}\\selectfont\n{body}\n\\end{{document}}\n", encoding="utf-8")
    run = subprocess.run([engine, "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
                         cwd=folder, capture_output=True, text=True, timeout=400, check=False)
    assert run.returncode == 0, run.stdout[-2000:]
    assert "Missing character" not in (folder / f"{name}.log").read_text(encoding="utf-8", errors="replace")
    subprocess.run(["pdftoppm", "-r", "150", "-gray", "-png", "-singlefile", f"{name}.pdf", name], cwd=folder, check=True)
    return Image.open(folder / f"{name}.png").convert("L")


def apart(a, b):
    """The box of the ink in one picture with none within a pixel in the
    other, or None."""
    out = Image.new("L", a.size, 0)
    for one, other in ((a, b), (b, a)):
        ink = one.point(lambda v: 255 if v < 90 else 0)
        near = other.filter(ImageFilter.MinFilter(3)).point(lambda v: 255 if v > 170 else 0)
        out = ImageChops.lighter(out, ImageChops.darker(ink, near))
    return out.getbbox()


@pytest.fixture(scope="module")
def folder(ufo_path, tmp_path_factory):
    from font_builds import compiled_variant

    out = tmp_path_factory.mktemp("latex")
    shutil.copyfile(compiled_variant(ufo_path, "release_otf"), out / "font.otf")
    return out


def test_marks_stand_alike_in_every_engine(folder):
    pages = {name: page(folder, name, *how) for name, how in ENGINES.items()}
    for name in ("node", "xelatex"):
        box = apart(pages["harfbuzz"], pages[name])
        assert box is None, f"{name}: set otherwise than HarfBuzz at {box} (pixels at 150 dpi)"


def test_a_mark_out_of_place_is_seen(folder):
    good = page(folder, "good", *ENGINES["harfbuzz"])
    bad = page(folder, "bad", "lualatex", "Renderer=HarfBuzz,RawFeature={-mark;-mkmk}")
    assert apart(good, bad)
