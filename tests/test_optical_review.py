"""The optical-review skill reads pairs as a PDF sets them and measures the inks between them."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/optical-review/scripts/pdf_pairs.py"
spec = importlib.util.spec_from_file_location("optical_review_pairs", SCRIPT)
pairs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pairs)

OTF = ROOT / "fonts/otf/MyiaDidot-Regular.otf"


@pytest.fixture(scope="module")
def regular():
    if not OTF.exists():
        pytest.skip("fonts/otf not built")
    return pairs.Font(OTF)


def pdf(path, font, widths_in_units):
    """One line, A V kerned by -100 units, with the widths as LuaTeX writes them or as others do."""
    a, v = (font.order.index(font.cmap[ord(c)]) for c in "AV")
    upem = font.tt["head"].unitsPerEm
    unit = 1 if widths_in_units else 1000 / upem
    wide = [font.tt["hmtx"][font.order[g]][0] * unit for g in (a, v)]
    text = f"BT /F1 10 Tf 1 0 0 1 50 700 Tm [<{a:04x}>{100 * unit}<{v:04x}>]TJ ET"
    objects = ["<</Type/Catalog/Pages 2 0 R>>", "<</Type/Pages/Kids[3 0 R]/Count 1>>",
               "<</Type/Page/Parent 2 0 R/MediaBox[0 0 600 800]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
               f"<</Length {len(text)}>>stream\n{text}\nendstream",
               "<</Type/Font/Subtype/Type0/BaseFont/ABCDEF+MyiaDidot-Regular/Encoding/Identity-H/DescendantFonts[6 0 R]>>",
               ("<</Type/Font/Subtype/CIDFontType0/BaseFont/ABCDEF+MyiaDidot-Regular"
                f"/CIDSystemInfo<</Registry(Adobe)/Ordering(Identity)/Supplement 0>>/W[{a}[{wide[0]}]{v}[{wide[1]}]]>>")]
    out, at = "%PDF-1.5\n", []
    for i, body in enumerate(objects, 1):
        at.append(len(out))
        out += f"{i} 0 obj\n{body}\nendobj\n"
    table = "".join(f"{o:010d} 00000 n \n" for o in at)
    path.write_text(f"{out}xref\n0 7\n0000000000 65535 f \n{table}trailer<</Size 7/Root 1 0 R>>\nstartxref\n{len(out)}\n%%EOF\n")
    return a, v


@pytest.mark.parametrize("widths_in_units", [True, False])
def test_kerning_read_from_the_page(tmp_path, regular, widths_in_units):
    path = tmp_path / "line.pdf"
    key = pdf(path, regular, widths_in_units)
    found = pairs.collect([(path, pairs.placed(path))], OTF.parent, ["Regular"])["Regular"]
    assert list(found) == [key]
    assert abs(next(iter(found[key][0])) + 100) <= 2


def test_nearest_ink(regular):
    """The inks part by what the advance grows; an overlap is negative."""
    advance = regular.advance("H")
    white = regular.nearest("H", "H", advance)
    assert white > 0
    assert regular.nearest("H", "H", advance - white - 30) == pytest.approx(-30, abs=1)
