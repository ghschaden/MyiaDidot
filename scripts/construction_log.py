"""What a generator does to each derived letter, noted while it does it.

Off (every call returns at once) unless MYIA_CONSTRUCTION names a file or
`begin` was called; it only listens and never changes an outline.
scripts/construction.py turns the notes into the construction manifest.

    seen    a recipe the generator comes to: its letter, op, base, band
    start   its building begins, op, base and band as they are really used
    step    one operation (derive.py's primitives call it), in order
    done    the letter built so is the one the style takes
    write   the notes saved, with how the letters not built so were made
"""

import json
import os
from pathlib import Path

PATH = os.environ.get("MYIA_CONSTRUCTION")
ENTRIES = {} if PATH else None  # {glyph: entry}; None: off
_current = None  # the entry being built


def begin():
    """The log on and empty (scripts/construction.py's replay, the tests)."""
    global ENTRIES, _current
    ENTRIES, _current = {}, None


def end():
    """The entries noted; the log off again."""
    global ENTRIES, _current
    found, ENTRIES, _current = ENTRIES, None, None
    return found


def seen(name, ch, op, base, band):
    global _current
    if ENTRIES is not None:
        _current = None
        ENTRIES.setdefault(name, {"char": ch, "op": op, "base": base, "band": band, "route": None, "steps": []})


def start(name, ch, op, base, band):
    global _current
    if ENTRIES is not None:
        _current = ENTRIES[name] = {"char": ch, "op": op, "base": base, "band": band, "route": None, "steps": []}


def step(kind, *args):
    if _current is not None:
        _current["steps"].append([kind, *args])


def done(name, glyph):
    """glyph: as built, before it is slanted and spaced"""
    global _current
    if ENTRIES is not None:
        for c in glyph.components:
            step("component", c.baseGlyph, *c.transformation)
        ENTRIES[name]["route"] = "recipe"
        _current = None


def plain(v):
    """v as JSON holds it: tuples as lists, floats to a thousandth, a
    function by its name."""
    if isinstance(v, dict):
        return {str(k): plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if hasattr(v, "item"):  # numpy's numbers
        v = v.item()
    if isinstance(v, float):
        return round(v, 3)
    return v if v is None or isinstance(v, (str, int)) else f"<{getattr(v, '__name__', type(v).__name__)}>"


def write(routes, drawn=()):
    """The notes saved to PATH. routes: {glyph: how it was made} for the
    letters no recipe built; drawn: the glyphs put back as drawn, whatever
    was built. The steps of a try the generator dropped go with it."""
    if not PATH:
        return
    for name, entry in ENTRIES.items():
        if name in drawn:
            entry["route"] = "drawn"
        elif entry["route"] is None:
            entry["route"] = routes.get(name) or "carried over"
        if entry["route"] != "recipe":
            entry["steps"] = []
    Path(PATH).write_text(json.dumps(plain(ENTRIES), ensure_ascii=False))
