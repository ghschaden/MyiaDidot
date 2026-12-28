"""The small-cap signs (smallcaps.build_signs): both features give them, the
figure features asked for beside them win, the quotes stay as they are."""

import pytest
from smallcaps import FIGURES, SIGNS

TEXT = "&?!¿¡()[]{}0123456789"


def names(shaper, text, *features, **kw):
    return [g[0] for g in shaper.shape(text, dict.fromkeys(features, True), **kw)]


@pytest.mark.parametrize("feature", ("smcp", "c2sc"))
def test_signs_are_small(shaper, feature):
    got = names(shaper, TEXT, feature)
    assert len(got) == len(TEXT) and all(n.endswith(".sc") for n in got), got
    assert not [n for n in names(shaper, "“”‘’", feature) if n.endswith(".sc")]
    assert names(shaper, "1?", feature, language="tr") == names(shaper, "1?", feature)


@pytest.mark.parametrize("feature", ("onum", "tnum", "sups", "frac"))
def test_a_figure_feature_keeps_its_figures(shaper, feature):
    assert names(shaper, "10/2", "smcp", feature) == names(shaper, "10/2", feature)


def test_heights(ufo):
    height = ufo.lib["org.myiadidot.smallcapHeight"]
    for name in ("ampersand", "question", "exclam", *FIGURES):
        b, full = ufo[f"{name}.sc"].getBounds(ufo), ufo[name].getBounds(ufo)
        scale = height / ufo.info.capHeight
        assert abs(b.yMin - full.yMin * scale) <= 6 and abs(b.yMax - full.yMax * scale) <= 6, (name, b)
    for name in ("question", "exclam"):  # ¿ ¡ stand on the baseline
        b, t = ufo[f"{name}.sc"].getBounds(ufo), ufo[f"{name}down.sc"].getBounds(ufo)
        assert abs(t.yMin - (height - b.yMax)) <= 1 and abs(t.yMax - (height - b.yMin)) <= 1
    assert all(f"{n}.sc" in ufo for n in SIGNS)


def test_n_with_apostrophe_is_two_small_caps(shaper):
    """ŉ is ʼn in one character: small caps set the two (it stayed lowercase until 2026-12-28)"""
    assert names(shaper, "ŉ", "smcp") == names(shaper, "ʼn", "smcp") == ["uni02BC", "n.sc"]
    assert names(shaper, "ŉ") == ["napostrophe"]
