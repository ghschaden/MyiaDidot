"""The Bold Italic's stroke cache (scripts/stroke_cache.py) keeps a result
only under the exact job and code that made it.

`make reproduce` checks a run from the cache against the saved styles; this
checks the key: every module stroke_bold reads is in it, any change to the
job or the code gives another key, and the cache can be turned off.
"""

import stroke_cache


def test_modules_cover_the_stroker():
    mods = stroke_cache.modules()
    # stroke_bold's own imports only: stroke_geom stays a leaf so derive.py
    # and the rest of the generators do not invalidate all 821 strokes
    assert {"stroke_bold", "fair_arcs", "stroke_geom"} <= set(mods)
    assert "derive" not in mods
    assert "make_bold" not in mods


def test_code_key_covers_checks_and_ignores_comments(tmp_path, monkeypatch):
    (tmp_path / "quality").mkdir()
    (tmp_path / "stroke_bold.py").write_text('"""doc."""\ndef f():\n    return 1  # a\n')
    (tmp_path / "quality" / "checks.py").write_text('def c():\n    return 2\n')
    monkeypatch.setattr(stroke_cache, "SCRIPTS", tmp_path)
    base = stroke_cache.code_key()
    # comments and docstrings alone keep the key
    (tmp_path / "stroke_bold.py").write_text('"""other."""\ndef f():\n    return 1  # b\n')
    assert stroke_cache.code_key() == base
    # editing quality/checks.py (dynamically imported by stroke_bold.findings) changes it
    (tmp_path / "quality" / "checks.py").write_text('def c():\n    return 3\n')
    assert stroke_cache.code_key() != base


def test_round_trip_and_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("MYIA_STROKE_CACHE", str(tmp_path / "s.sqlite"))
    monkeypatch.delenv("MYIA_BLEND_LOG", raising=False)
    cache = stroke_cache.Cache()
    job = ("a", [("moveTo", ((0.1, 2.0),)), ("closePath", ())], (56.0, 30, False))
    twin = ("a.alt", job[1], job[2])  # drawn alike: shares the result
    other = ("a", job[1], (56.0000001, 30, False))
    assert cache.get([job]) == {}
    cache.put([job], {"a": [("moveTo", ((1.5, 2.25),))]})
    assert cache.get([job, twin, other]) == {"a": [("moveTo", ((1.5, 2.25),))],
                                             "a.alt": [("moveTo", ((1.5, 2.25),))]}
    cache.put([other], {"a": None})  # a failure is kept as one
    assert cache.get([other]) == {"a": None}
    code = cache.code
    monkeypatch.setenv("MYIA_SOMETHING_NEW", "4")  # outside STEERING: keyed
    assert stroke_cache.code_key() != code
    monkeypatch.setenv("MYIA_JOBS", "1")  # only steers the run
    monkeypatch.delenv("MYIA_SOMETHING_NEW")
    assert stroke_cache.code_key() == code
    cache.close()


def test_off(monkeypatch):
    monkeypatch.setenv("MYIA_STROKE_CACHE", "0")
    assert stroke_cache.Cache().db is None
    monkeypatch.setenv("MYIA_STROKE_CACHE", "")
    monkeypatch.setenv("MYIA_BLEND_LOG", "/dev/null")
    assert stroke_cache.Cache().db is None
