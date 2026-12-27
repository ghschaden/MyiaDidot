"""Two and three features at once give a form of the same character.

Asked for together, two features either both act (tabular old-style figures)
or one wins; the character never falls back to its plain form, never turns
into another, and what a third feature adds does not depend on the order in
which a program lists them. The combinations that must both act: BOTH.
"""

import itertools

import pytest

FEATURES = ("c2sc", "case", "dnom", "frac", "hist", "lnum", "numr", "onum", "pnum", "salt", "sinf", "smcp", "ss01",
            "ss02", "ss11", "ss12", "subs", "sups", "tnum", "zero")
CANCEL = {frozenset(("lnum", "onum"))}  # opposites: lining is the default and wins
BOTH = {
    ("onum tnum", "7"): "sevenoldstyle.tf", ("onum zero", "0"): "zerooldstyle.zero",
    ("tnum zero", "0"): "zero.zero.tf", ("smcp zero", "0"): "zero.zero.sc", ("c2sc zero", "0"): "zero.zero.sc",
    ("smcp hist", "ц"): "uni0446.sc.hist", ("c2sc hist", "Ц"): "uni0446.sc.hist",
    ("smcp ss02", "ß"): "s_s.sc", ("c2sc ss02", "ẞ"): "s_s.sc", ("smcp ss01", "ş"): "scommaaccent.sc",
}


@pytest.fixture(scope="module")
def form(shaper):
    known = {}

    def get(ch, features):
        key = ch, frozenset(features)
        if key not in known:
            known[key] = tuple(g[0] for g in shaper.shape(ch, dict.fromkeys(features, True)))
        return known[key]

    return get


@pytest.fixture(scope="module")
def acting(shaper, form):
    """{feature: the characters it changes}"""
    chars = [chr(u) for u in shaper.cmap if u > 0x20]
    return {f: {c for c in chars if form(c, (f,)) != form(c, ())} for f in FEATURES}


def test_two_features(form, acting):
    lost = []
    for f, g in itertools.combinations(FEATURES, 2):
        if frozenset((f, g)) in CANCEL:
            continue
        for ch in acting[f] | acting[g]:
            got = form(ch, (f, g))
            if got == form(ch, ()) or ".notdef" in got or not got:
                lost.append(f"{f}+{g} {ch}")
    assert not lost, f"{len(lost)}: {lost[:20]}"


def test_both_act(form):
    wrong = {k: form(k[1], k[0].split()) for k, name in BOTH.items() if form(k[1], k[0].split()) != (name,)}
    assert not wrong, wrong


def test_three_features(form, acting):
    """The third feature leaves what two gave, or gives what it gives beside
    one of them: nothing that no pair of the three gives, but where all three act."""
    all_three = {("zerooldstyle.zero.tf",)}
    odd = []
    for three in itertools.combinations(FEATURES, 3):
        for ch in set().union(*(acting[f] for f in three)) if len(three) == 3 else ():
            if sum(ch in acting[f] for f in three) < 3:
                continue
            got = form(ch, three)
            pairs = {form(ch, p) for p in itertools.combinations(three, 2)}
            if got not in pairs | all_three or got == form(ch, ()):
                odd.append(f"{'+'.join(three)} {ch}: {got}")
    assert not odd, f"{len(odd)}: {odd[:20]}"


def test_ligatures_beside_other_features(shaper):
    """Small capitals take no ligature; figures' features leave them."""
    def names(text, *features):
        return [g[0] for g in shaper.shape(text, dict.fromkeys(features, True))]

    assert len(names("ffi", "smcp")) == 3 and len(names("ct", "smcp", "dlig")) == 2
    assert names("ffi", "onum", "tnum") == names("ffi") and len(names("ffi")) == 1
