"""The double-dot wide o at its private code points (scripts/private_letters.py):
Unicode gives it no case, so the pair, its small cap and the accents over its
capital hold only by our own table."""

from private_letters import CAPITALS


def names(shaper, text, features=None):
    return [g[0] for g in shaper.shape(text, features, script="Latn", language="en")]


def test_both_cases_give_the_small_cap(shaper):
    for capital, small in CAPITALS.items():
        want = [f"u{ord(small):X}.sc"]
        assert names(shaper, small, {"smcp": True}) == want
        assert names(shaper, capital, {"c2sc": True}) == want
        assert names(shaper, capital, {"smcp": True}) == [f"u{ord(capital):X}"]


def test_the_capital_takes_the_capitals_accents(shaper):
    for capital, small in CAPITALS.items():
        assert names(shaper, capital + "\u0303")[1] == "tildecomb.cap"
        assert names(shaper, small + "\u0303")[1] == "tildecomb"
