"""The fonts given out set text as the fonts the tests look at.

The tests compile their own OTF (font_builds.py); the release's OTF, TTF and
WOFF2 are made by build_font.py, with hinting, overlaps removed and production
names. A step left out of one of the two paths would pass every other test.
"""

import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest
import result_cache
from conftest import ROOT
from font_shaping import Shaper
from fontTools.ttLib import TTFont
from shaping_baselines import golden_cases

MARKS = "ʃ́ θ̃ ä̂ t͡ʃ k͜p u͜ɪ̯ t͡ɬ̃ ɨ́ ʝ̃ ị́ į́ í̥ ◌͡◌ Ǻ̃ ŋ̩̊ ɖ̥".split()
FEATURES = ({}, {"smcp": True}, {"c2sc": True, "smcp": True}, {"onum": True}, {"tnum": True}, {"kern": False})


def build(kind, source, out):
    run = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/build_font.py"), kind, str(source), str(out)],
                         capture_output=True, text=True, timeout=900, check=False)
    assert run.returncode == 0, run.stderr[-2000:]
    return out


def differences(tested, released):
    """What the released font sets otherwise: characters, texts."""
    def run(shaper, text, features, language=None):
        return [glyph[1:] for glyph in shaper.shape(text, features, language=language)]

    if tested.cmap.keys() != released.cmap.keys():
        return ["the characters: " + " ".join(f"U+{u:04X}" for u in sorted(tested.cmap.keys() ^ released.cmap.keys()))]
    cases = [(chr(u), f, None) for u in tested.cmap for f in ({}, {"smcp": True}) if unicodedata.category(chr(u)) != "Cc"]
    cases += [(t, f, None) for t in MARKS for f in FEATURES] + golden_cases()
    return [f"{t} {sorted(f)}" for t, f, lang in cases if run(tested, t, f, lang) != run(released, t, f, lang)]


def release(ufo_path, out):
    """The release's fonts of a UFO, made in out as make otf, ttf and woff2 do."""
    name = ufo_path.stem
    build("otf", ufo_path, out / f"{name}.otf")
    (out / "unhinted").mkdir()
    build("unhinted", ufo_path, out / "unhinted" / f"{name}.ttf")
    build("ttf", out / "unhinted" / f"{name}.ttf", out / f"{name}.ttf")
    build("woff2", out / f"{name}.ttf", out / f"{name}.woff2")
    # HarfBuzz reads no WOFF2: the same tables unpacked
    font = TTFont(out / f"{name}.woff2")
    font.flavor = None
    font.save(out / "from-woff2.ttf")


@pytest.fixture(scope="module")
def released(ufo_path):
    names = [f"{ufo_path.stem}.otf", f"{ufo_path.stem}.ttf", "from-woff2.ttf"]
    return result_cache.files("release", result_cache.RELEASE, [Path(__file__), ufo_path], names, lambda out: release(ufo_path, out))


def test_release_fonts_set_text_as_the_tested_font(shaper, released):
    for path in released:
        found = differences(shaper, Shaper(path))
        assert not found, f"{path.name}: {len(found)} set otherwise: {found[:20]}"


def test_a_missing_build_step_is_found(shaper, ufo_path, tmp_path):
    """The comparison sees a font compiled without the marks' anchors."""
    import ufo2ft
    import ufoLib2

    path = tmp_path / "bare.otf"
    ufo2ft.compileOTF(ufoLib2.Font.open(ufo_path), useProductionNames=False, optimizeCFF=0).save(path)
    assert any("ʃ́" in found for found in differences(shaper, Shaper(path)))
