"""glyph_lint.lint, each glyph's findings kept from run to run.

The outline lint rasterises every glyph of every style (the slowest of the
quality tests), though a commit changes few of them. What lint_glyph finds
depends on the glyph's decomposed outline, its own contours' points, the
kinds asked for and the code alone, so its findings are kept under a key of:

- the outline as lint_glyph draws it, components decomposed (exactly, by
  repr), and the points of its own contours with their types and smooth
  flags (degenerate.py reads those);
- the kinds;
- the source of glyph_lint.py and the project modules it imports but
  derive.py (imported by glyph_lint.fix only, which is not run here);
- the versions of Python and every installed package.

A SQLite file outside the working copy, as the stroke cache's
(stroke_cache.py; $XDG_CACHE_HOME/myiadidot/lint.sqlite), shared by the
hook's snapshots. MYIA_RECHECK=1 reads nothing from it; CI has none. If the
file cannot be used, everything is linted.
"""

import hashlib
import importlib.metadata
import json
import os
import platform
import sqlite3
import time
from pathlib import Path

import glyph_lint
import stroke_cache
from fontTools.pens.recordingPen import DecomposingRecordingPen

PRUNE_DAYS = 30


def path():
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / "myiadidot" / "lint.sqlite"


def code_key():
    packages = sorted((d.metadata["Name"] or "", d.version) for d in importlib.metadata.distributions())
    mods = sorted(stroke_cache.modules("glyph_lint", skip={"derive"}).items())
    return hashlib.sha256(repr((mods, packages, platform.python_version())).encode()).hexdigest()


def glyph_key(code, font, glyph, kinds):
    rec = DecomposingRecordingPen(font)
    glyph.draw(rec)
    own = [[(p.x, p.y, p.type, p.smooth) for p in c.points] for c in glyph.contours]
    return hashlib.sha256(repr((code, sorted(kinds), rec.value, own)).encode()).hexdigest()


def _open():
    file = path()
    try:
        file.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(file, timeout=60)
        db.execute("CREATE TABLE IF NOT EXISTS lint (key TEXT PRIMARY KEY, found TEXT, used REAL)")
        return db
    except (OSError, sqlite3.Error):
        return None


def lint(font, names=None, kinds=glyph_lint.KINDS):
    """glyph_lint.lint(font, names, kinds)"""
    names = list(names or sorted(font.keys()))
    db = _open()
    if db is None:
        return glyph_lint.lint(font, names, kinds)
    try:
        code = code_key()
        keys = {name: glyph_key(code, font, font[name], kinds) for name in names}
        kept = {}
        rows = sorted(set(keys.values())) if not os.environ.get("MYIA_RECHECK") else []
        for i in range(0, len(rows), 500):
            part = rows[i:i + 500]
            kept.update(db.execute(f"SELECT key, found FROM lint WHERE key IN ({','.join('?' * len(part))})", part))
        new, found = {}, {}
        for name in names:
            key = keys[name]
            if key in kept:
                hits = [tuple(f) for f in json.loads(kept[key])]
            else:
                hits = glyph_lint.lint_glyph(font, font[name], kinds)
                new[key] = json.dumps(hits)
            if hits:
                found[name] = hits
        now = time.time()
        with db:
            db.executemany("INSERT OR REPLACE INTO lint VALUES (?, ?, ?)", [(k, v, now) for k, v in new.items()])
            db.executemany("UPDATE lint SET used = ? WHERE key = ?", [(now, k) for k in kept])
            db.execute("DELETE FROM lint WHERE used < ?", (now - PRUNE_DAYS * 86400,))
        return found
    except (sqlite3.Error, ValueError):  # a file gone wrong: as if there were none
        return glyph_lint.lint(font, names, kinds)
    finally:
        db.close()
