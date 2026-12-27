"""The construction manifest (scripts/construction.py): it says how a letter
is made, only listens while it is made, and is refused once it is stale."""

import json
import sys

import pytest
import ufoLib2
from conftest import ROOT, SOURCES

sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts/quality")]
import construction
import construction_log
import derive
from derived import as_made, derived, outline_hash

REGULAR = SOURCES / "MyiaDidot-Regular.ufo"
ONLY = {"uni019C", "uni0289"}  # Ɯ on U, ʉ on u


@pytest.fixture
def made():
    entries = construction.replay(ufoLib2.Font.open(REGULAR), ONLY)
    return construction.manifest("Regular", ufoLib2.Font.open(REGULAR), entries, "replay")


def test_the_twin_and_the_bar_are_told(made):
    assert json.loads(json.dumps(made)) == made
    twin, bar = made["glyphs"]["uni019C"], made["glyphs"]["uni0289"]
    assert (twin["op"], twin["base"], twin["route"]) == ("twin", "U", "recipe")
    assert [s[0] for s in twin["steps"]] == ["ink", "box", "difference", "ink", "transform", "union"]
    assert twin["steps"][4][5] > 0  # the second U moved right
    assert set(twin["reads"]) == {"U"}
    assert [s[0] for s in bar["steps"]] == ["box", "ink", "union"]
    assert set(bar["reads"]) == {"u"}  # not the band "x", the x-height


def test_the_same_sources_give_the_same_manifest(made):
    again = construction.replay(ufoLib2.Font.open(REGULAR), ONLY)
    assert construction.manifest("Regular", ufoLib2.Font.open(REGULAR), again, "replay") == made


def test_a_changed_base_makes_it_stale(made):
    font = ufoLib2.Font.open(REGULAR)
    assert construction.stale(made, font) == []
    font["U"].width += 1
    assert construction.stale(made, font) == ["uni019C"]
    with pytest.raises(ValueError):
        construction.stale({"format": "another"}, font)


def test_listening_changes_no_outline():
    def twin():
        font = ufoLib2.Font.open(REGULAR)
        derive.build(font, "Ɯ", "twin", "U", 1000, "_twin")
        return outline_hash(font, "_twin")

    silent = twin()
    construction_log.begin()
    construction_log.start("_twin", "Ɯ", "twin", "U", 1000)
    listened = twin()
    assert construction_log.end()["_twin"]["steps"]
    assert listened == silent


def test_derived_checks_the_recipes_as_used(made):
    font = ufoLib2.Font.open(REGULAR)
    found, metrics = derived(font, REGULAR, made=as_made(made))
    assert not found
    assert set(metrics) == ONLY


def test_the_mended_recipes_give_the_saved_letters():
    """ɓ ɗ ɦ ƙ: the hook on the stem, not on the bowl's top beside it;
    ₹ ₪ ɮ Ә Ɣ ә.sc: as they were redrawn or finished since. Not Ɩ, drawn
    2026-12-27 on an even stem."""
    mended = {"uni0253", "uni0257", "uni0266", "uni0199",
              "uni20B9", "uni20AA", "uni026E", "uni04D8", "uni0194", "uni04D9.sc"}
    entries = construction.replay(ufoLib2.Font.open(REGULAR), mended)
    assert set(entries) == mended
    assert {n: e["agrees"] for n, e in entries.items() if (e["agrees"] or 0) < 0.98} == {}
