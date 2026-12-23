"""New italic ligatures follow same-style bases and existing language policy."""
from copy import deepcopy

import pytest
from degenerate import mend_font
from fontTools.pens.recordingPen import RecordingPen
from glyph_lint import INK_KINDS, lint_glyph
from italic_ligatures import F_LIGATURES, LONGS, NAMES, make
from quality.checks import construction
from respace import sides_off


@pytest.fixture(autouse=True)
def _rounded_as_generated(request, monkeypatch):
    """the ligatures made again rounded as their generator rounds them:
    make_bold turns derive's smooth rounding of joined curves off in the
    Bold Italic (derive.ROUNDING)"""
    if "ufo" in request.fixturenames:
        import derive

        ufo = request.getfixturevalue("ufo")
        monkeypatch.setattr(derive, "ROUNDING", derive.Rounding(joined=ufo.info.styleName != "Bold Italic"))


def plain(font):
    """a copy without the Italic's LOWER_SIDES, as the generator builds the ligatures"""
    font = deepcopy(font)
    sides_off(font)
    return font


def outline(glyph):
    pen = RecordingPen()
    glyph.draw(pen)
    return pen.value


def test_italic_ligatures_are_reproducible_and_clean(ufo):
    if not ufo.info.italicAngle:
        pytest.skip("italic construction")
    ufo = plain(ufo)
    trial = deepcopy(ufo)
    assert set(make(trial)) == set(NAMES)
    mend_font(trial, NAMES)  # as the writer does after the finishing passes
    for name in NAMES:
        glyph = ufo[name]
        assert outline(trial[name]) == outline(glyph), name
        assert trial[name].width == glyph.width > 0, name
        assert trial[name].anchors == glyph.anchors, name
        assert not construction(glyph), (name, construction(glyph))
        assert not lint_glyph(ufo, glyph, INK_KINDS), (name, lint_glyph(ufo, glyph, INK_KINDS))
        assert len(glyph.anchors) == len(name.split("_")) - 1, name
    for name in set(ufo.keys()) - set(NAMES):
        assert trial[name] == ufo[name], name
    make(trial)
    mend_font(trial, NAMES)
    for name in NAMES:
        assert trial[name] == ufo[name], name


def test_ligatures_follow_their_final_base(ufo):
    if not ufo.info.italicAngle:
        pytest.skip("italic construction")
    ufo = plain(ufo)
    trial = deepcopy(ufo)
    for contour in trial["b"].contours:
        for point in contour.points:
            if point.x > 600 and point.y < 800:
                point.x += 20
    make(trial)
    mend_font(trial, NAMES)
    for name in ("f_b", "f_f_b", "longs_b", "longs_longs_b"):
        assert outline(trial[name]) != outline(ufo[name]), name
    for name in set(NAMES) - {"f_b", "f_f_b", "longs_b", "longs_longs_b"}:
        assert trial[name] == ufo[name], name


def test_th_is_its_t_where_it_is_t(ufo):
    """T_h keeps T's own nodes, exactly, from the left foot round the
    bracket and beak and down the stem (italic_ligatures.keep_base: made
    upright and slanted back, the Bold Italic's came 2 units off and split,
    a 4.2x curvature jump at 363,1041 that T has not; 2026-12-02)"""
    if not ufo.info.italicAngle:
        pytest.skip("italic construction")
    th = {(p.x, p.y, p.type) for c in ufo["T_h"].contours for p in c.points}
    stem = max(p.x for c in ufo["T"].contours for p in c.points if p.type and p.y < 200 and p.x < 800)
    left = [(p.x, p.y, p.type) for c in ufo["T"].contours for p in c.points if p.x <= stem]
    assert left and [p for p in left if p not in th] == []


def test_new_ligature_feature_and_language_policy(shaper):
    def names(text, features=None, language="en"):
        return [g[0] for g in shaper.shape(text, features, language=language)]

    for name in F_LIGATURES:
        text = name.replace("_", "")
        assert names(text) == [name], text
        assert name not in names(text, {"liga": False}), text
        assert name not in names(text, language="de"), text
    for name, _ in LONGS:
        text = name.replace("longs", "ſ").replace("_", "")
        assert names(text) == [name], text
        assert name not in names(text, {"liga": False}), text
        if text.endswith("i"):
            assert name not in names(text, language="tr"), text
        else:
            assert names(text, language="de") == [name], text
    for text in ("ct", "st"):
        assert names(text) == list(text)
        assert names(text, {"dlig": True}) == ["_".join(text)]
    assert names("ſi", language="tr") == ["longs", "i"]
    # no fi in Turkish (the dot); the short f keeps the hook off it (test_f_short)
    assert names("fi", language="tr") == ["f.short", "i"]
    assert names("ffi") == ["ffi"]
    assert names("ffl") == ["ffl"]


def test_arch_ligatures_have_even_peak_curvature(ufo):
    """italic_ligatures.arch keeps the full hairline while avoiding the
    (la/ra)^2 curvature jump at the arch underside peak (2026-12-04)."""
    if not ufo.info.italicAngle:
        pytest.skip("italic construction")
    from quality import curvature

    for name in ("t_h", "c_t", "s_t", "s_p"):
        arch_jumps = [(x, y, r) for x, y, r, *_ in curvature.jumps(ufo[name]) if y > 1250]
        assert not arch_jumps, (name, arch_jumps)
