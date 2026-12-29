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


def test_the_controls(setter, monkeypatch):
    """each is found where the system lets go of it, none where it lets go of nothing"""
    assert platform_shaping.seen(setter, "ot") == {"marks": True, "kerning": True, "ligatures": True}
    whole = platform_shaping.Setter.set
    monkeypatch.setattr(platform_shaping.Setter, "set", lambda self, shaper, text, features, language: whole(self, shaper, text, {}, language))
    assert not any(platform_shaping.seen(setter, "ot").values())


def test_a_blind_comparison_fails(ufo_path, monkeypatch, capsys):
    from font_builds import compiled_variant

    font = str(compiled_variant(ufo_path, "release_otf"))
    monkeypatch.setattr("sys.argv", ["platform_shaping.py", "coretext", font])
    monkeypatch.setattr(platform_shaping, "compare", lambda setter, shaper: (1, []))
    monkeypatch.setattr("sys.stdout.reconfigure", lambda **_: None, raising=False)
    for controls, code in (({"marks": False, "kerning": True}, False), ({"marks": False, "kerning": False}, True)):
        monkeypatch.setattr(platform_shaping, "seen", lambda setter, shaper, c=controls: c)
        with pytest.raises(SystemExit) as stop:
            platform_shaping.main()
        assert bool(stop.value.code) is code
        out = capsys.readouterr().out
        assert "all the same: marks" in out and ("BLIND" in out) is code


def test_the_known_differences(setter):
    """each line is of a text that is set, and lets nothing else through"""
    texts = {(",".join(sorted(k if v else "-" + k for k, v in f.items())), language, text)
             for text, f, language in platform_shaping.cases(setter.characters())}
    for system in ("coretext", "directwrite"):
        listed = platform_shaping.known(system)
        assert listed
        assert not {k for k in listed if not k[2].startswith("*U+")} - texts
    entry = {"text": "a\u0342", "features": {}, "language": "en"}
    assert platform_shaping.is_known(entry, platform_shaping.known("coretext"))
    assert not platform_shaping.is_known(entry, platform_shaping.known("directwrite"))
    assert not platform_shaping.is_known({**entry, "text": "a\u0301"}, platform_shaping.known("coretext"))


def test_directwrite_is_asked_for_what_it_drops():
    assert platform_shaping.asked({"smcp": True}, "directwrite") == {"kern": True, "liga": True, "calt": True, "smcp": True}
    assert platform_shaping.asked({"kern": False}, "directwrite")["kern"] is False
    assert platform_shaping.asked({}, "directwrite") == {} and platform_shaping.asked({"smcp": True}, "coretext") == {"smcp": True}


def test_only_what_is_not_known_fails(ufo_path, monkeypatch, capsys):
    from font_builds import compiled_variant

    font = str(compiled_variant(ufo_path, "release_otf"))
    monkeypatch.setattr("sys.argv", ["platform_shaping.py", "coretext", font])
    monkeypatch.setattr("sys.stdout.reconfigure", lambda **_: None, raising=False)
    monkeypatch.setattr(platform_shaping, "seen", lambda setter, shaper: {"kerning": True})
    entry = {"features": {}, "language": "en", "kind": "across"}
    for text, code in (("a\u0342", False), ("a\u0301", True)):
        monkeypatch.setattr(platform_shaping, "compare", lambda setter, shaper, t=text: (1, [{**entry, "text": t}]))
        with pytest.raises(SystemExit) as stop:
            platform_shaping.main()
        assert bool(stop.value.code) is code
        assert f"{int(code)} set otherwise" in capsys.readouterr().out
