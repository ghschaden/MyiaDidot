"""Every quote and bracket beside every letter, small and in small caps
(scripts/quality/quote_letters.py): within the references' distances and level with
the letters of its shape, but for the known ones in data/quote-letters*.txt
("pair  # off N: why", "kin" before one that stands apart from its kind, + loose)."""

import os
import sys
from pathlib import Path

import pytest
import result_cache
from conftest import ROOT, style_data
from test_common_signs import judge
from test_composites import read_list

sys.path.insert(0, str(ROOT / "scripts" / "quality"))


def test_quotes_beside_letters(otf_path, ufo_path):
    import quote_letters

    try:
        style = Path(ufo_path).stem.split("-", 1)[-1]
        ranged, kin = result_cache.value("quote_letters", result_cache.PAIRS, [style, otf_path, *quote_letters.references(style)],
                                         lambda: quote_letters.findings(style, otf_path))
    except FileNotFoundError:
        if os.environ.get("MYIA_REQUIRE_REFERENCES") == "1":
            pytest.fail("required references missing; provision pinned inputs first")
        pytest.skip("references missing (build/refs/, scripts/quality/fetch_refs.py)")
    found = ranged | {f"kin {p}": off for p, off in kin.items()}
    new, worse, fixed = judge(found, read_list(style_data("quote-letters.txt", ufo_path).name))
    assert not new, f"outside the references' distances or apart from their kind, units: {new}"
    assert not worse, f"further off than listed (listed, now): {worse}"
    assert not fixed, f"now in range, remove from the list: {fixed}"
