"""Lazy compiler variants shared by baseline tools, tests and validation snapshots.

Compiled OTF/TTF variants are strictly content-addressed (SHA-256 of source UFO,
variant, options, toolchain and this helper) and stored outside the working copy
under $XDG_CACHE_HOME/myiadidot/compiled (~/.cache by default, or
MYIA_COMPILED_CACHE), so pre-commit runs inside validate_snapshot.py share
cached builds instead of recompiling every style from scratch.
"""

import os
import shutil
import tempfile
import time
from functools import cached_property
from pathlib import Path

import mark_anchors
import ufo2ft
import ufoLib2
from build_support import atomic_output, content_hash, file_lock, json_digest, toolchain
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
ROOT_SCRIPTS = Path(__file__).resolve().parent
COMPILERS = ("font_builds.py", "mark_anchors.py", "mark_forms.py", "mark_kerning.py", "marks_below.py", "kern_clear.py",
             "draft_ligatures.py")  # their code decides the result
CACHE_DIR = None  # override in tests
PRUNE_DAYS = 30
OPTIONS = {
    "test_otf": ("otf", {"useProductionNames": False, "optimizeCFF": 0}),
    "plain_otf": ("otf", {"useProductionNames": False, "optimizeCFF": 0}),  # without the build step
    "release_otf": ("otf", {}),
    "cff_otf": ("otf", {"removeOverlaps": True}),
    "hint_ttf": ("ttf", {"flattenComponents": True, "removeOverlaps": True}),
}


def cache_dir():
    """Shared compiled-font cache directory (falls back to ROOT/build/cache/compiled)."""
    if CACHE_DIR is not None:
        return Path(CACHE_DIR)
    if setting := os.environ.get("MYIA_COMPILED_CACHE"):
        return Path(setting)
    base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    target = base / "myiadidot" / "compiled"
    try:
        target.mkdir(parents=True, exist_ok=True)
        return target
    except OSError:
        return ROOT / "build/cache/compiled"


def _prune(directory, max_age=PRUNE_DAYS * 86400):
    cutoff = time.time() - max_age
    try:
        entries = list(directory.iterdir())
    except OSError:
        return
    for item in entries:
        if item.suffix not in (".otf", ".ttf", ".lock"):
            continue
        try:
            if item.stat().st_mtime < cutoff:
                item.unlink()
        except OSError:
            pass


def compiled_variant(source, variant):
    """Share only identical compilation settings and source/toolchain bytes."""
    source = Path(source)
    kind, options = OPTIONS[variant]
    digest = content_hash(source)
    key = json_digest({"source": digest, "variant": variant, "options": options,
                       "toolchain": toolchain(), "compiler_helper": [content_hash(ROOT_SCRIPTS / n) for n in COMPILERS]})
    directory = cache_dir()
    path = directory / f"{key}.{kind}"
    with file_lock(path.with_suffix(path.suffix + ".lock")):
        if path.exists():
            try:
                with TTFont(path, checkChecksums=2) as font:
                    font.ensureDecompiled()
                try:
                    os.utime(path, None)
                except OSError:
                    pass
                return path
            except Exception:
                pass  # a truncated cache entry is rebuilt below
        with tempfile.TemporaryDirectory(prefix="myia-compile-") as temp_dir:
            copy = Path(temp_dir) / source.name
            shutil.copytree(source, copy)
            if content_hash(copy) != digest:
                raise RuntimeError("source changed during compilation snapshot; retry")
            font = ufoLib2.Font.open(copy)
            if variant != "plain_otf":
                mark_anchors.finish(font)
            with atomic_output(path) as temporary:
                compiler = ufo2ft.compileOTF if kind == "otf" else ufo2ft.compileTTF
                compiler(font, **options).save(temporary)
                with TTFont(temporary, checkChecksums=2) as built:
                    built.ensureDecompiled()
    _prune(directory)
    return path


class Builds:
    """Only compile the variants selected update flags actually consume."""

    def __init__(self, source, directory):
        self.source, self.directory = source, directory

    @cached_property
    def font(self):
        return ufoLib2.Font.open(self.source)

    @cached_property
    def otf(self):
        return compiled_variant(self.source, "test_otf")

    @cached_property
    def release(self):
        return compiled_variant(self.source, "release_otf")

    @cached_property
    def decomposed(self):
        import unicodedata

        path = self.directory / "decomposed.otf"
        with TTFont(self.otf) as font:
            for table in font["cmap"].tables:
                for cp in list(table.cmap):
                    if len(unicodedata.normalize("NFD", chr(cp))) > 1:
                        del table.cmap[cp]
            font.save(path)
        return path

