"""Marks typed after a letter stand clear of it (scripts/mark_anchors.py).

test_composites.py compares a precomposed letter with its decomposition, and
so sees only the combinations Unicode has a code point for. Here every letter
takes the common marks, accented letters a second one, and pairs of letters
the tie bars (2026-12-25: ʃ́ θ̃ ʔ̃ ran through the letter, ä̂ ĩ̂ on each other,
t͡ʃ d͡ʒ through the ascenders, and no test said so).
"""

import math
import unicodedata
from functools import cache

import pathops
import pytest
from conftest import DATA
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from mark_anchors import SMALL_SIGN, TOUCH
from mark_forms import LOST

ONE = "\u0301\u0303\u0302\u0308\u0304\u0325\u0329\u0330\u0323\u0331\u0324\u032c\u032f"
FIRST, SECOND = "\u0303\u0308\u0304\u0306\u0301\u0302\u030c", "\u0301\u0302\u0300\u030c\u0303\u0304"
BELOW = "\u0325\u0329\u0330\u0323"
TIES = ("ã͡ĩ é͡á á͡ɪ́ d̥͡ʒ̊ t͡ɬ̃ n̩͡m̩ ŋ̊͡m̊ ʈ͡ʂ ɖ͡ʐ q͡χ ɡ͡ɣ b͡β t͡θ d͡ð b͡v u͜ɪ̯ o͜ʊ̯ k͜p ɡ͜b ɖ͜ʐ t̪͜s̪ n̩͜m̩ t͜q t͟s k͟p "
        "\u25cc\u0361\u25cc \u25cc\u035c\u25cc").split()
TIED = "tdkɡpbqnŋmaeoszʈɖcɟʃf", "ʃʒpbfvsztdkɪʊimɬɮχ"


@pytest.fixture(scope="module")
def ink(ttfont, shaper):
    glyphs = ttfont.getGlyphSet()

    @cache
    def path(name, dx, dy):
        out = pathops.Path()
        glyphs[name].draw(TransformPen(out.getPen(glyphSet=glyphs), (1, 0, 0, 1, dx, dy)))
        return out

    def last_mark_touches(text, features=None):
        """Whether the last mark of text meets what stands before it."""
        x, placed = 0, []
        for name, advance, dx, dy in shaper.shape(text, features):
            placed.append((path(name, x + dx, dy), advance))
            x += advance
        marks = [p for p, advance in placed if not advance]
        if len(placed) < 2 or not marks:
            return False
        mark = marks[-1]
        rest = [p for p, _ in placed if p is not mark]
        a = mark.bounds
        return any(b[0] < a[2] and a[0] < b[2] and b[1] < a[3] and a[1] < b[3]
                   and abs(pathops.op(p, mark, pathops.PathOp.INTERSECTION).area) > TOUCH
                   for p in rest if (b := p.bounds) is not None)

    return last_mark_touches


def known(style):
    """Accepted: "STYLE LETTER U+MARK  # reason" (LETTER.sc: its small cap)"""
    lines = (DATA / "marks-on-letters.txt").read_text(encoding="utf-8").splitlines()
    rows = [line.split("#")[0].split() for line in lines]
    return {(r[1], r[2]) for r in rows if r and r[0] == style}


def test_a_mark_clears_every_letter(ink, shaper, ufo_path):
    letters = [chr(u) for u in shaper.cmap if u < 0x2000 and unicodedata.category(chr(u)) in ("Ll", "Lu", "Lo")]
    found = {(c, f"U+{ord(m):04X}") for c in letters for m in ONE if ink(c + m)}
    held(found, {k for k in known(ufo_path.stem.removeprefix("MyiaDidot-")) if ".sc" not in k[0]})


def held(found, listed):
    assert not found - listed, "a mark through its letter: " + " ".join(f"{c} {m}" for c, m in sorted(found - listed))
    assert not listed - found, f"mended (delete the lines in marks-on-letters.txt): {sorted(listed - found)}"


def test_a_second_mark_clears_the_first(ink):
    texts = [c + a + b for c in "aeiouəɛɔɑʃnyɨæAEO" for a in FIRST for b in SECOND]
    texts += [c + a + b for c in "aeouəɛɔnŋʃmlr" for a in BELOW for b in BELOW[:2] if a != b]
    bad = [t for t in texts if ink(unicodedata.normalize("NFC", t))]
    assert not bad, " ".join(bad)


def test_tie_bars_clear_the_ascenders(ink):
    bad = [a + "\u0361" + b for a in TIED[0] for b in TIED[1] if ink(a + "\u0361" + b)]
    assert not bad, " ".join(bad)


def test_a_tie_bar_clears_the_marks_and_tails_beside_it(ttfont, shaper):
    """mark_forms.py: k͜p u͜ɪ̯ t͡ɬ̃."""
    bad = [t for t in TIES if clashes(ttfont, shaper, t)]
    assert not bad, " ".join(bad)


def test_a_tie_bar_stands_near_its_letter(ttfont, shaper):
    """Over Á ĺ Ґ the bar was raised twice, by its anchor and by its high form
    (2026-12-25: some 1000 units of white)."""
    glyphs, far = ttfont.getGlyphSet(), []

    def box(name):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        return pen.bounds

    for c in (chr(u) for u in shaper.cmap if unicodedata.category(chr(u)) in ("Ll", "Lu", "Lo")):
        if 0xFB00 <= ord(c) <= 0xFB06:
            continue  # the ligatures' own code points: nothing to tie
        for text in (c + "\u0361a", c + "\u0361\u00c1"):
            shaped = shaper.shape(text)
            tie = next(((n, dy) for n, _, _, dy in shaped if n.startswith("uni0361")), None)
            if not tie:
                continue
            top = max(1530, *(box(n)[3] + dy for n, _, _, dy in shaped if n != tie[0] and box(n)))
            if not 0 < box(tie[0])[1] + tie[1] - top <= (220 if text[-1] == "a" else 600):
                far.append(text)
    assert not far, " ".join(far)


def test_marks_through_letters_at_one_height(shaper):
    """d̴ b̴ t̴ stood in the ascender, 530 units over n̴ (2026-12-26)."""
    for mark in "\u0334\u0335":
        at = {c: shaper.shape(c + mark)[1][3] for c in "nadbthklf\u0283\u026c\u03b2"}
        assert set(at.values()) == {at["n"]}, at


def test_an_accent_after_a_mark_through_the_letter(shaper):
    """It stands on the letter, not on the tilde inside it (2026-12-26: ɛ̴́ 430 too low)."""
    for c in "db\u025b\u0259mxf":
        for accent in "\u0301\u0303\u0304":
            if unicodedata.normalize("NFC", c + accent) == c + accent:
                for mark in "\u0334\u0335":
                    assert shaper.shape(c + mark + accent)[2][0::3] == shaper.shape(c + accent)[1][0::3], c + mark + accent


def test_marks_through_letters_are_not_lost(ttfont, shaper):
    """a̴ s̵ lay on the letter's own strokes: the ends stand out, clear of an
    n on both sides; a small cap keeps the plain mark."""
    glyphs = ttfont.getGlyphSet()

    def ink(name, dx=0, dy=0):
        out = pathops.Path()
        glyphs[name].draw(TransformPen(out.getPen(glyphSet=glyphs), (1, 0, 0, 1, dx, dy)))
        return out

    n, wide = shaper.shape("n")[0], 0
    for c in LOST:
        for mark in "\u0334\u0335":
            (letter, width, _, _), (name, _, dx, dy) = shaper.shape(c + mark)
            if c == "a" and ttfont["post"].italicAngle:
                assert "." not in name
                continue
            wide += 1
            placed = ink(name, width + dx, dy)
            plain = ink(shaper.cmap[ord(mark)]).bounds
            assert placed.bounds[2] - placed.bounds[0] >= 0.8 * (plain[2] - plain[0]), name
            for beside in (ink(n[0], -n[1]), ink(n[0], width)):
                assert abs(pathops.op(placed, beside, pathops.PathOp.INTERSECTION).area) < TOUCH, name
    assert wide >= 2 * len(LOST) - 2
    assert "." not in shaper.shape("s\u0335", {"smcp": True})[1][0]


def small_signs(shaper):
    return [chr(u) for u in sorted(shaper.cmap) if unicodedata.category(chr(u)) in ("Lm", "No")
            and SMALL_SIGN.match(unicodedata.name(chr(u), ""))]


def test_marks_on_digits_and_small_letters(ttfont, shaper):
    """ʰ̃ ⁿ̥ 1̅ ₙ̃: none attached (2026-12-26). The mark stands clear of the ink and
    near it, and over or under it, along the slant."""
    glyphs, slope = ttfont.getGlyphSet(), math.tan(math.radians(-ttfont["post"].italicAngle))

    @cache
    def box(name, lean=0):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(TransformPen(pen, (1, 0, -lean, 1, 0, 0)))
        return pen.bounds

    bad, small = [], small_signs(shaper)
    assert len(small) > 150 and set("ʰⁿ¹₁ₙᵢˀᴺ") <= set(small)
    for texts, features in ((small, None), ("0123456789", None), ("0123456789", {"onum": True}),
                            ("0123456789", {"smcp": True}), ("0123456789", {"tnum": True})):
        for c in texts:
            for m in ONE + "\u0305\u0300\u0307":
                (base, advance, _, _), (mark, _, dx, dy) = shaper.shape(c + m, features)
                (l, low, r, high), (_, foot, _, top) = box(base, slope), box(mark, slope)
                white = foot + dy - high if foot + dy > low else low - top - dy
                sides = box(mark, slope)
                middle = (sides[0] + sides[2]) / 2 + advance + dx - dy * slope
                far = 850 if m == "\u0305" and features else 330  # one height over the old-style and small-cap digits
                if not 20 <= white <= far or not l - 20 <= middle <= r + 20:
                    bad.append(f"{c}{m} {base} {white:.0f} {l:.0f} {middle:.0f} {r:.0f}")
    assert not bad, "; ".join(bad)


def test_no_dot_under_an_accent_on_a_small_letter(shaper):
    kept = [c + m for c in "ⁱʲᶤᶨᵢⱼ" for m in ("\u0301", "\u0303", "\u0325\u0301")
            if c in small_signs(shaper) and shaper.shape(c + m)[0][0] == shaper.cmap[ord(c)]]
    assert not kept, " ".join(kept)


def test_the_overline_stands_at_one_height(ttfont, shaper):
    """One height, so that X̅V̅ and 1̅1̅ join; X̅'s stood a third of the letter to the
    right, b̅'s 530 units over n̅'s."""
    at = {c: shaper.shape(c + "\u0305")[1][3] for c in "AVXILCDM0123456789nxbdhklt"}
    assert len(set(at.values())) == 1, at


def test_the_overline_of_a_small_digit_clears_the_letter_before(ttfont, shaper):
    bad = [t for c in "xanHX" for d in "₁₀₂¹⁰²" if clashes(ttfont, shaper, t := c + d + "\u0305")]
    assert not bad, " ".join(bad)


def clashes(ttfont, shaper, text):
    glyphs, x, placed = ttfont.getGlyphSet(), 0, []
    for name, advance, dx, dy in shaper.shape(text):
        path = pathops.Path()
        glyphs[name].draw(TransformPen(path.getPen(glyphSet=glyphs), (1, 0, 0, 1, x + dx, dy)))
        placed.append((path, advance))
        x += advance
    return any(abs(pathops.op(p, q, pathops.PathOp.INTERSECTION).area) > TOUCH
               for i, (p, a) in enumerate(placed) for q, b in placed[:i] if not (a and b))


def test_no_dot_under_an_accent(shaper):
    """Unicode's soft-dotted letters lose their dot under a mark above, a mark
    below between them or not."""
    kept = [c + m for c in "ij\u012f\u0268\u029d\u1ecb\u0456\u0458\u1e2d\u0249" for m in ("\u0301", "\u0303", "\u0325\u0301")
            if shaper.shape(c + m)[0][0] == shaper.cmap[ord(c)]]
    assert not kept, " ".join(kept)


def test_an_accented_dotless_letter_has_its_small_cap(shaper):
    for c in "i\u012f\u0268\u1ecb":
        names = [g[0] for g in shaper.shape(c + "\u0301", {"smcp": True})]
        assert ".sc" in names[0], names


def test_marks_on_small_caps(ink, ttfont, shaper, ufo_path):
    """Clear of the letter, and at the accents' own height over it: without
    their anchor the capital accents stood far above (б́ ф́ as small caps)."""
    glyphs = ttfont.getGlyphSet()

    def top(name):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        return pen.bounds

    bad = set()
    for c in (chr(u) for u in shaper.cmap if u < 0x530 and unicodedata.category(chr(u)) in ("Ll", "Lu")):
        feature = {"smcp" if c.islower() else "c2sc": True}
        plain = shaper.shape(c, feature)
        if len(plain) != 1 or not plain[0][0].endswith(".sc"):
            continue
        for m in "\u0301\u0303\u0304\u0325\u0323\u0331":
            shaped = shaper.shape(c + m, feature)
            if len(shaped) != 2 or shaped[1][1]:
                continue
            above = top(shaped[1][0])[1] + shaped[1][3] - max(top(shaped[0][0])[3], 1040)  # the small caps' height
            if ink(c + m, feature) or m in "\u0301\u0303\u0304" and above > 300:
                bad.add((c + ".sc", f"U+{ord(m):04X}"))
    held(bad, {k for k in known(ufo_path.stem.removeprefix("MyiaDidot-")) if ".sc" in k[0]})


def test_the_marks_stand_over_every_letter(ttfont, shaper):
    """The middle of a mark lies within its letter's ink, both along the
    slant: a mark without an anchor stands beside it."""
    glyphs = ttfont.getGlyphSet()
    slope = math.tan(math.radians(-ttfont["post"].italicAngle))

    @cache
    def sides(name):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        return pen.bounds and (pen.bounds[0], pen.bounds[2])

    letters = [chr(u) for u in shaper.cmap if u < 0x2000 and unicodedata.category(chr(u)) in ("Ll", "Lu", "Lo")]
    letters.remove("ŉ")  # deprecated; its mark stands over the n, past the apostrophe
    loose = []
    for c in letters:
        for m in "\u0303\u0325":
            shaped = shaper.shape(c + m)
            if len(shaped) != 2 or shaped[1][1]:
                continue
            (base, advance, _, _), (mark, _, dx, dy) = shaped
            left, right = sides(base)
            middle = sum(sides(mark)) / 2 + advance + dx - dy * slope
            if not left <= middle <= right:
                loose.append(c + m)
    assert not loose, " ".join(loose)


def test_an_accent_on_a_turned_t_stands_at_the_x_height(ttfont, shaper):
    """As high over ʇ as over ə: it took t's anchors, and floated."""
    acute = [shaper.shape(c + "\u0301")[-1][3] for c in "ʇə"]
    assert abs(acute[0] - acute[1]) <= 5, acute


def test_marks_stand_at_the_letters_middle(ttfont, shaper):
    """Along the slant: a mark below a capital or its small cap within 8 % of
    the letter's width (D's stood 11 to 17 % to the left, the italics' B 11),
    a second accent over a letter drawn with its first within 5 % of the
    x-height (the italics' Ǻ̃: 26). The designer saw both, 2026-12-25."""
    glyphs, slope = ttfont.getGlyphSet(), math.tan(math.radians(-ttfont["post"].italicAngle))

    def off(text, features=None):
        """the last mark's middle from the letter's, and the letter's width"""
        x, spans = 0, []
        for name, advance, dx, dy in shaper.shape(text, features):
            pen = BoundsPen(glyphs)
            glyphs[name].draw(TransformPen(pen, (1, 0, -slope, 1, x + dx - dy * slope, 0)))
            spans.append((pen.bounds[0], pen.bounds[2]))
            x += advance
        assert len(spans) == 2, text
        (a, b), (c, d) = spans
        return (c + d - a - b) / 2, b - a

    bad = []
    for c in "ABDEHIKLMNORSTUVWXYZ":
        for text, features in ((c + "\u0329", None), (c.lower() + "\u0329", {"smcp": True})):
            by, width = off(text, features)
            if abs(by) > 0.08 * width:
                bad.append(f"{text} {'small cap ' if features else ''}{100 * by / width:+.0f} % of its width")
    for text in ("Ǻ\u0303", "Ǻ\u0302", "ǘ\u0303"):
        by, _ = off(text)
        if abs(by) > 0.05 * ttfont["OS/2"].sxHeight:
            bad.append(f"{text} {100 * by / ttfont['OS/2'].sxHeight:+.0f} % of the x-height")
    assert not bad, "; ".join(bad)


def test_rarer_marks_stand_over_the_capitals(ttfont, shaper):
    """E̍ O̍ (Taiwanese), the contour tones: they lay in the letter (2026-12-29),
    and each as far over it as the capital accents."""
    glyphs, slope = ttfont.getGlyphSet(), math.tan(math.radians(-ttfont["post"].italicAngle))

    def box(name):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(TransformPen(pen, (1, 0, -slope, 1, 0, 0)))
        return pen.bounds

    for c in "AEOMИƐƆ":
        foot = {}
        for m in "\u030d\u0312\u0313\u0314\u033d\u1dc0\u1dc1\u1dc4\u1dc5\u1dc6\u1dc7\u1dc8\u1dc9":
            (base, advance, _, _), (mark, _, dx, dy) = shaper.shape(c + m)
            (l, _, r, top), (ml, low, mr, _) = box(base), box(mark)
            foot[m] = low + dy
            assert 40 < low + dy - top < 200, c + m
            assert l < (ml + mr) / 2 + advance + dx - dy * slope < r, c + m
        assert max(foot.values()) - min(foot.values()) <= 12, (c, foot)


def test_horn_cedilla_and_ogonek_join_the_letter(ttfont, shaper):
    """ɛ̨ ɔ̨ o̧ a̛: on the letter, touching it, as on ǫ ç ơ; none had an anchor (2026-12-29)."""
    glyphs = ttfont.getGlyphSet()

    def ink(name, dx=0, dy=0):
        out = pathops.Path()
        glyphs[name].draw(TransformPen(out.getPen(glyphSet=glyphs), (1, 0, 0, 1, dx, dy)))
        return out

    bad = []
    for text in [c + "\u031b" for c in "aeinɛɔαωиbAENИƐ"] + [c + "\u0328" for c in "nɛɔəʌmƐƆ"] + [c + "\u0327" for c in "aoɛɔOƐ"]:
        placed, x = [], 0
        for name, advance, dx, dy in shaper.shape(text):
            placed.append(ink(name, x + dx, dy))
            x += advance
        if len(placed) != 2 or abs(pathops.op(*placed, pathops.PathOp.INTERSECTION).area) < TOUCH:
            bad.append(text)
    assert not bad, " ".join(bad)


def test_the_marks_unicode_replaces(ttfont, ufo_path):
    """U+0343, U+0344: HarfBuzz never hands them to the font, Core Text and DirectWrite do."""
    import ufoLib2

    text = ufoLib2.Font.open(ufo_path).features.text
    assert "sub uni0343 by uni0313;" in text and "sub uni0344 by uni0308 acutecomb;" in text
    assert text.index("lookup ccmpReplacedKoronis") < text.index("lookup ccmpComposeAsDrawn")


def test_the_solidus_through_a_sign(shaper):
    assert 0x338 in shaper.cmap and [g[0] for g in shaper.shape("=\u0338")] == ["notequal"]
