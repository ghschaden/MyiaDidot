"""One letterform, one distance: a Cyrillic or Greek letter drawn as a Latin
one is kerned beside the signs as that is (scripts/kern_twins.py)."""

import kern_clear
import kern_twins


def opened(font, a, b):
    """whether kern_clear.py opened the pair since, or a pair of its groups: it would touch"""
    record = font.lib.get(kern_clear.KEY, {})
    return any(f"{x} {y}" in record for x in (a, kern_twins.group(font, a, 1))
               for y in (b, kern_twins.group(font, b, 2)))


def test_twins_kerned_alike(ufo):
    off = [f"{a} {b}: {v}, the Latin letter's {w}" for (a, b), v, w in kern_twins.differing(ufo)
           if not opened(ufo, a, b)]
    assert not off, f"run scripts/kern_twins.py (the Regular) or make generate: {off}"


def test_a_twin_kerned_apart_is_found(ufo):
    twin = next(t for t, _, right in kern_twins.alike(ufo) if right)
    pair, before = (twin, "period"), dict(ufo.kerning)
    try:
        ufo.kerning[pair] = kern_twins.value(ufo, *pair) + 55
        assert pair in [p for p, *_ in kern_twins.differing(ufo)]
        kern_twins.apply(ufo)
        assert pair not in [p for p, *_ in kern_twins.differing(ufo)]
    finally:
        ufo.kerning.clear()
        ufo.kerning.update(before)


def test_a_descender_takes_the_low_quotes_kern_alone(ufo):
    """„р as „p, and „и of р's group left where it stood"""
    cmap, before = {u: g.name for g in ufo for u in g.unicodes}, dict(ufo.kerning)
    er, i = cmap[ord("р")], cmap[ord("и")]
    try:
        was = kern_twins.value(ufo, "quotedblbase", i)
        kern_twins.put(ufo, "quotedblbase", er, was + 55)
        assert kern_twins.value(ufo, "quotedblbase", er) == was + 55
        assert kern_twins.value(ufo, "quotedblbase", i) == was
    finally:
        ufo.kerning.clear()
        ufo.kerning.update(before)
