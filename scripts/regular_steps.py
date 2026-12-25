"""The Regular's generated parts made again in place: the scripts of
tests/test_generated_current.py's STEPS, in its order, then
nfd_compose.py and the normalizer; what `make check-regular` runs before
the Regular's tests (docs/claude/tests.md).

    python scripts/regular_steps.py [UFO]

One list: STEPS is the test's own, so the sequence run here is the one
the test holds the Regular to.

The steps run on a copy (build/regular-steps/); only once all of them and
the normalizer have passed are the files that differ written back, each
replaced whole, and the files the steps removed deleted. A failing or
interrupted run leaves the UFO as it was (2026-12-25: an interrupted
in-place run had left three small caps between two steps). As the test
shows, the steps make the same on a copy as in place.
"""

import filecmp
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from test_generated_current import STEPS  # noqa: E402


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
            tmp = dst.with_name(dst.name + ".regular-steps")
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


def main():
    ufo = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sources" / "MyiaDidot-Regular.ufo"
    work = ROOT / "build" / "regular-steps" / ufo.name
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(ufo, work)
    for script, *args in [*STEPS, ["scripts/nfd_compose.py"]]:
        r = subprocess.run([sys.executable, "-I", str(ROOT / script), str(work), *args],
                           capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [""])[-1]
        print(f"{Path(script).name}: {'ok' if r.returncode == 0 else 'FAILED'}  {last[:100]}")
        if r.returncode:
            print(r.stderr[-2000:], file=sys.stderr)
            print(f"{ufo.name} left as it was; the steps' state: {work}", file=sys.stderr)
            return 1
    subprocess.run([str(ROOT / ".venv/bin/ufonormalizer"), "-q", "-m", str(work)], check=True)
    print(f"{write_back(work, ufo)} files changed in {ufo.name}")
    shutil.rmtree(work)
    return 0


if __name__ == "__main__":
    sys.exit(main())
