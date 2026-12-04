"""Resolve the source UFO for a generated style, including scratch trials.

Quality and review tools open a generated UFO alongside its source style
(Regular for Italic/Bold, Italic for BoldItalic). A trial UFO written by
`make only` sits under `build/only/`, which has no Regular (and no Italic
unless an Italic trial was run too). Looking for a sibling first and falling
back to `sources/` handles both committed and scratch UFOs, while an explicit
`source` argument overrides both.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"
SOURCE_OF = {"Italic": "Regular", "Bold": "Regular", "BoldItalic": "Italic"}


def _family_and_style(path):
    stem = Path(path).stem
    if "-" in stem:
        prefix, style = stem.rsplit("-", 1)
        return prefix, style
    return "MyiaDidot", stem


def source_of(path, source=None, *, styles=SOURCE_OF, sources_dir=None):
    """Return the source UFO path for a generated style, or None for Regular.

    Prefers an explicit `source`, then a sibling in `Path(path).parent` (so a
    scratch BoldItalic beside a scratch Italic reads that scratch Italic), then
    the committed UFO under `sources_dir` (default `sources/`). If neither
    exists on disk, returns the sibling path.
    """
    if source is not None:
        return Path(source)
    p = Path(path)
    prefix, style = _family_and_style(p)
    src_style = styles.get(style)
    if src_style is None:
        return None
    name = f"{prefix}-{src_style}.ufo"
    sibling = p.with_name(name)
    if sibling.exists():
        return sibling
    fallback = (Path(sources_dir) if sources_dir is not None else SOURCES) / name
    if fallback.exists():
        return fallback
    return sibling


def regular_of(path, regular=None, *, sources_dir=None):
    """Return the Regular UFO path for `path` (sibling first, then `sources/`)."""
    if regular is not None:
        return Path(regular)
    p = Path(path)
    prefix, _ = _family_and_style(p)
    name = f"{prefix}-Regular.ufo"
    sibling = p.with_name(name)
    if sibling.exists():
        return sibling
    fallback = (Path(sources_dir) if sources_dir is not None else SOURCES) / name
    if fallback.exists():
        return fallback
    return sibling
