"""Kerning-group invariants (docs/claude/spacing.md, "Kerning groups", points 2, 5, 6).

1. Accented right-side groups (public.kern2.agrave beside public.kern2.a,
   public.kern2.egrave beside public.kern2.c) are never tighter than their
   base group in any style. Pre-existing violations live in
   tests/data/kern-accent*.txt (lists that only shrink).
2. No glyph-level member exception is tighter than its parent group pair,
   except documented hand-table entries (BOLD_KERNING, ITALIC_KERNING,
   ITALIC_BOLD_KERNING), these on accented letters at the plain letters'
   value (common_kerning.accented: Š m as S m), the letters a common pairs' table
   names themselves (Væ) or for one shape alone ("„Ъ=") and Catalan small-cap l·l (l.sc periodcentered).
3. Unit tests for scripts/kern_set.py (key resolution, conflict refusal,
   accented-group delta + floor propagation, tighter-exception refusal).
"""

import copy
import string
import sys

import pytest
import ufoLib2
from conftest import DATA, ROOT, UFO_PATHS, style_data

sys.path.insert(0, str(ROOT / "scripts"))
import common_kerning
import kern_clear
import kern_set
from smallcaps import SMALLCAP_PAIRS


def read_accent_list(path):
    """{(left_key, base_group, acc_group)} from tests/data/kern-accent*.txt."""
    out = set()
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        fields = line.split("#", 1)[0].split()
        if fields:
            out.add(tuple(fields))
    return out


def style_of(ufo_path):
    return ufo_path.stem.rsplit("-", 1)[1]


def test_accent_lists_named_as_the_styles():
    names = {style_data("kern-accent.txt", p).name for p in UFO_PATHS}
    assert {p.name for p in DATA.glob("kern-accent*.txt")} <= names


def test_accented_groups_no_tighter_than_base(ufo_path):
    """Point 5: for every left key, accented right group >= base right group."""
    font = ufoLib2.Font.open(ufo_path)
    found = {}
    for base_g, acc_g in kern_set.ACCENT_GROUPS:
        lefts = {l for (l, r) in font.kerning if r in (base_g, acc_g)}
        for left in sorted(lefts):
            vb = font.kerning.get((left, base_g), 0)
            va = font.kerning.get((left, acc_g), 0)
            if va < vb:
                found[(left, base_g, acc_g)] = (vb, va)

    path = style_data("kern-accent.txt", ufo_path)
    listed = read_accent_list(path)
    new = {k: v for k, v in found.items() if k not in listed}
    fixed = sorted(listed - set(found))
    assert not new, (f"accented kerning group tighter than base group in {ufo_path.name} "
                     f"(docs/claude/spacing.md point 5): {new}")
    assert not fixed, f"kern-accent entries fixed in {ufo_path.name}, delete from {path.name}: {fixed}"


def _allowed_tighter(style):
    """Documented tighter-than-group member exceptions per style."""
    from data_bold import BOLD_KERNING
    from data_bold_italic import ITALIC_BOLD_KERNING
    from data_italic import ITALIC_KERNING

    # Catalan small-cap l·l: periodcentered shares colon's group for punctuation only
    allowed = {("l.sc", "periodcentered")}
    if style == "Bold":
        allowed |= set(BOLD_KERNING)
    elif style == "Italic":
        allowed |= set(ITALIC_KERNING)
    elif style == "BoldItalic":
        allowed |= set(ITALIC_BOLD_KERNING) | set(ITALIC_KERNING)
    return allowed


def test_no_tighter_member_exceptions(ufo_path):
    """Point 2: outside kern_clear and documented hand tables, no member
    exception is tighter than its parent group pair."""
    font = ufoLib2.Font.open(ufo_path)
    clean = copy.copy(font)
    clean.kerning = dict(font.kerning)
    clean.lib = copy.deepcopy(dict(font.lib))
    kern_clear.undo(clean)

    m1, m2 = kern_set.group_maps(clean)
    allowed = _allowed_tighter(style_of(ufo_path))
    # the letters a common pairs' table names themselves, nearer than their group (Væ)
    table = common_kerning.tables()[style_of(ufo_path)][0]
    allowed |= {p for p, d in common_kerning.alone(clean, table).items() if d < 0}
    small = SMALLCAP_PAIRS.get(style_of(ufo_path), {})
    allowed |= {p for p, d in common_kerning.alone(
        clean, small, lambda ch, side: ".sc" if side == 2 or ch.islower() else "").items() if d < 0}
    for (a, b), d in ((p, d) for p, d in table.items() if not p.endswith("=")):
        if d < 0 and (common_kerning.itself(a) or common_kerning.itself(b)):
            allowed |= {(x, y) for x in common_kerning.keys(clean, a, 1) for y in common_kerning.keys(clean, b, 2)}
    bad = []
    plain = {}
    for ch in string.ascii_letters:
        plain |= dict.fromkeys(common_kerning.composed(clean, ch), ch)
    for (left, right), val in sorted(clean.kerning.items()):
        base = (plain.get(left, left), plain.get(right, right))
        if (left, right) in allowed or base in allowed and val == clean.kerning.get(base):
            continue
        l_g = left.startswith("public.kern1.")
        r_g = right.startswith("public.kern2.")
        if l_g and r_g:
            continue
        gl = left if l_g else m1.get(left)
        gr = right if r_g else m2.get(right)
        if (l_g or gl is None) and (r_g or gr is None):
            continue
        parent = (gl or left, gr or right)
        pv = clean.kerning.get(parent, 0)
        if val < pv:
            bad.append(f"({left}, {right}) = {val} < group {parent} = {pv}")
    assert not bad, f"member exceptions tighter than their group (spacing.md point 2): {bad}"


# Unit tests for scripts/kern_set.py

def _toy_font(italic=False):
    f = ufoLib2.Font()
    f.info.xHeight = 900
    f.info.capHeight = 1400
    f.info.italicAngle = -15.0 if italic else 0.0
    for name in ("W", "V", "a", "agrave", "c", "e", "o", "egrave"):
        g = f.newGlyph(name)
        g.width = 600
    f.groups["public.kern1.W"] = ["W"]
    f.groups["public.kern1.V"] = ["V"]
    f.groups["public.kern2.a"] = ["a"]
    f.groups["public.kern2.agrave"] = ["agrave"]
    f.groups["public.kern2.c"] = ["c", "e", "o"]
    f.groups["public.kern2.egrave"] = ["egrave"]
    f.kerning[("public.kern1.W", "public.kern2.c")] = -100
    f.kerning[("public.kern1.W", "public.kern2.egrave")] = -80
    return f


def test_kern_set_refuses_conflicting_shared_keys():
    f = _toy_font()
    entries = kern_set.parse_lines(["W o -60", "W c -40"])
    with pytest.raises(ValueError, match="conflicting values"):
        kern_set.apply_round(f, entries, run_clear=False)


def test_kern_set_resolves_and_follows_accented_group():
    f = _toy_font()
    # W c: -100 -> -60 (+40); W egrave follows: -80 + 40 = -40 (>= -60)
    entries = kern_set.parse_lines(["W o -60", "W c -60"])
    changes, notes = kern_set.apply_round(f, entries, run_clear=False)
    assert f.kerning[("public.kern1.W", "public.kern2.c")] == -60
    assert f.kerning[("public.kern1.W", "public.kern2.egrave")] == -40
    assert any("non-model" in n for n in notes)
    assert any("accent-follow" in c for c in changes)


def test_kern_set_accented_floor_never_tighter_than_base():
    f = _toy_font()
    # Suppose accented was tighter (-120 vs -100); loosening base to -60 (+40)
    # moves accented to max(-120 + 40, -60) = -60 (never tighter than base!)
    f.kerning[("public.kern1.W", "public.kern2.egrave")] = -120
    entries = kern_set.parse_lines(["W c -60"])
    kern_set.apply_round(f, entries, run_clear=False)
    assert f.kerning[("public.kern1.W", "public.kern2.c")] == -60
    assert f.kerning[("public.kern1.W", "public.kern2.egrave")] == -60


def test_kern_set_exception_refuses_tighter_than_group():
    f = _toy_font()
    with pytest.raises(ValueError, match="tighter than group"):
        kern_set.apply_round(f, kern_set.parse_lines(["W o -120 exception"]), run_clear=False)
    # Looser exception succeeds
    kern_set.apply_round(f, kern_set.parse_lines(["W o -40 exception"]), run_clear=False)
    assert f.kerning[("public.kern1.W", "o")] == -40
