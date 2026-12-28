"""Results of slow, repeatable measurements and builds, kept for the tests.

A result is kept under a hash of everything that decides it: the code (the
modules named and all they import, at any depth, by syntax tree, so comments do
not count), the inputs' contents, the toolchain and the MYIA_* variables that
change a result. Any change to one of them makes it anew; a style nobody
touched, or a commit of a script nothing here imports, costs nothing.

    value(kind, code, inputs, make)          what make() returns, through JSON
    files(kind, code, inputs, names, make)   the files make(directory) writes

code is Code(entries, skip): skip names modules that are imported somewhere but
not on the way of this result. That is a claim, and tests/test_result_cache.py
holds each claim against what a run really loads.

Kept outside the working copy ($XDG_CACHE_HOME/myiadidot/results), so the
commit's snapshot shares them. Only what succeeded is kept; a damaged entry is
made again. MYIA_RECHECK=1 makes everything anew; GitHub starts with none.
"""

import hashlib
import json
import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import NamedTuple

import stroke_cache
from build_support import atomic_output, code_bytes, content_hash, file_lock, json_digest, toolchain

SCRIPTS = Path(__file__).resolve().parent
PRUNE_DAYS = 30


class Code(NamedTuple):
    entries: tuple
    skip: frozenset = frozenset()


# what finishes a font before it is compiled (mark_anchors.finish; the uprights'
# short forms are drawn there, by draft_ligatures)
FINISH = Code(("mark_anchors",), frozenset({
    "common_kerning", "data_bold", "drawn", "draft_vietnamese_marks", "italic_geometry", "italic_kerning", "strokes",
    "derived", "quarter_handles", "make_italic", "glyph_lint", "stroke_cache", "source_ufo", "fontforge_inputs",
    "coverage", "space_figures", "l_belt", "r_hook"}))
RELEASE = Code(("build_font", "ps_hints", "add_stat", "hint_control", *FINISH.entries), FINISH.skip)
PAIRS = Code(("nearest", "quote_letters"), frozenset({"common_kerning", "data_bold", "drawn"}))
SHAPING = Code(("shaping_baselines", "font_shaping"))


def modules(code):
    """{module: hash of its code} of code's entries and what they import, but skip"""
    out, todo = {}, list(code.entries)
    while todo:
        name = todo.pop()
        path = next((p for d in (SCRIPTS, SCRIPTS / "quality") if (p := d / f"{name}.py").exists()), None)
        if name in out or name in code.skip or path is None:
            continue
        out[name] = hashlib.sha256(code_bytes(path)).hexdigest()
        todo += stroke_cache._imports(path.read_bytes())
    missing = [e for e in code.entries if e not in out]
    if missing:
        raise ValueError(f"no such module: {missing}")
    return out


def directory():
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / "myiadidot" / "results"


def key(kind, code, inputs):
    """inputs: paths (hashed by content and name) and plain values"""
    env = {k: v for k, v in os.environ.items() if k.startswith("MYIA_") and k not in stroke_cache.STEERING}
    return json_digest({"kind": kind, "code": modules(code), "toolchain": toolchain(), "env": env,
                        "inputs": [[i.name, content_hash(i)] if isinstance(i, Path) else i for i in inputs]})


def _prune(folder):
    cutoff = time.time() - PRUNE_DAYS * 86400
    for item in folder.iterdir():
        try:
            if item.stat().st_mtime < cutoff:
                shutil.rmtree(item) if item.is_dir() else item.unlink()
        except OSError:
            pass


def value(kind, code, inputs, make):
    path = directory() / f"{key(kind, code, inputs)}.json"
    if not os.environ.get("MYIA_RECHECK"):
        try:
            kept = json.loads(path.read_text(encoding="utf-8"))["value"]
            os.utime(path)
            return kept
        except (OSError, ValueError, KeyError, TypeError):
            pass
    text = json.dumps({"kind": kind, "value": make()}, ensure_ascii=False)
    with atomic_output(path) as temporary:
        temporary.write_text(text, encoding="utf-8")
    _prune(path.parent)
    return json.loads(text)["value"]


def _whole(folder, names):
    try:
        sums = json.loads((folder / "sums.json").read_text(encoding="utf-8"))
        return sorted(sums) == sorted(names) and all(content_hash(folder / n) == sums[n] for n in names)
    except (OSError, ValueError, TypeError):
        return False


def files(kind, code, inputs, names, make):
    """[path of each of names]; make(directory) writes them. Not to be changed by the caller."""
    folder = directory() / key(kind, code, inputs)
    with file_lock(folder.with_name(folder.name + ".lock")):
        if os.environ.get("MYIA_RECHECK") or not _whole(folder, names):
            with tempfile.TemporaryDirectory(prefix=".making-", dir=folder.parent) as work:
                new = Path(work) / "new"
                new.mkdir()
                make(new)
                (new / "sums.json").write_text(json.dumps({n: content_hash(new / n) for n in names}), encoding="utf-8")
                if folder.exists():
                    folder.rename(Path(work) / "old")
                new.rename(folder)
            _prune(folder.parent)
        os.utime(folder)
    return [folder / n for n in names]
