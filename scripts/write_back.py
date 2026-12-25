"""A UFO made in a copy put in the place of the one it was made from, only once
the whole run has passed (scripts/regular_steps.py, scripts/generate_copy.py)."""

import filecmp
import os
import shutil
from pathlib import Path


def write_back(work, ufo):
    """Make ufo's files those of work: differing and new files replaced
    whole (written beside, then renamed), files work lacks deleted.
    Returns the number of files written and deleted."""
    n = 0
    for root, _, files in os.walk(work):
        rel = Path(root).relative_to(work)
        (ufo / rel).mkdir(parents=True, exist_ok=True)
        for f in files:
            src, dst = Path(root) / f, ufo / rel / f
            if dst.exists() and filecmp.cmp(src, dst, shallow=False):
                continue
            tmp = dst.with_name(dst.name + ".write-back")
            shutil.copy2(src, tmp)
            tmp.replace(dst)
            n += 1
    for root, _dirs, files in os.walk(ufo, topdown=False):
        rel = Path(root).relative_to(ufo)
        for f in files:
            if not (work / rel / f).exists():
                (Path(root) / f).unlink()
                n += 1
        if not (work / rel).exists():
            Path(root).rmdir()
    return n
