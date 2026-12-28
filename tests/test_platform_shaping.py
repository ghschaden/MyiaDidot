"""scripts/platform_shaping.py, which only GitHub's macOS and Windows can run in
earnest (.github/workflows/platforms.yml): its texts and its comparison."""

import platform_shaping
import pytest


@pytest.fixture(scope="module")
def setter(ufo_path):
    from font_builds import compiled_variant

    return platform_shaping.Setter(compiled_variant(ufo_path, "release_otf"))


def test_the_same_setting_is_no_difference(setter):
    for text, features, language in platform_shaping.cases("aé"):
        one = setter.set("ot", text, features, language)
        assert platform_shaping.difference(one, setter.set("ot", text, features, language)) is None


@pytest.mark.parametrize("text, features, kind", [
    (platform_shaping.MARKED, {"mark": False, "mkmk": False}, ("across", "height")),
    ("AVATAR", {"kern": False}, ("across",)),
    ("office", {"liga": False}, ("glyphs",)),
])
def test_a_feature_missed_is_seen(setter, text, features, kind):
    found = platform_shaping.difference(setter.set("ot", text, {}, "en"), setter.set("ot", text, features, "en"))
    assert found and found[0] in kind


def test_the_golden_cases_are_among_the_texts():
    texts = platform_shaping.cases("a")
    assert ("íj Íjsland ÍJSLAND íj́ Íj́", {}, "nl") in texts
    assert ("office fifty affluent", {"liga": False}, "en") in texts


def test_a_system_that_is_not_there_is_an_error(setter):
    with pytest.raises(RuntimeError):
        setter.set("no such system", "a", {}, "en")
