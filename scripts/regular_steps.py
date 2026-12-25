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

Where STEPS alone leave the UFO as it was, that test's own question is
answered (the same steps on the same files): build/regular-steps-current is
written, and `make check-regular` leaves the test out of its run. Where they
changed something, the test runs: whether they come to rest is not known yet.
"""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from test_generated_current import STEPS  # noqa: E402
from write_back import write_back  # noqa: E402

CURRENT = ROOT / "build" / "regular-steps-current"


def same(a, b):
    return subprocess.run(["diff", "-rq", str(a), str(b)], capture_output=True, check=False).returncode == 0


def main():
    ufo = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sources" / "MyiaDidot-Regular.ufo"
    work = ROOT / "build" / "regular-steps" / ufo.name
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(ufo, work)
    CURRENT.unlink(missing_ok=True)
    normalize = [str(ROOT / ".venv/bin/ufonormalizer"), "-q", "-a", "-m", str(work)]
    current = False
    for script, *args in [*STEPS, ["scripts/nfd_compose.py"]]:
        if script == "scripts/nfd_compose.py":  # (not one of the test's steps)
            subprocess.run(normalize, check=True)
            current = same(ufo, work)
        r = subprocess.run([sys.executable, "-I", str(ROOT / script), str(work), *args],
                           capture_output=True, text=True)
        last = (r.stdout.strip().splitlines() or [""])[-1]
        print(f"{Path(script).name}: {'ok' if r.returncode == 0 else 'FAILED'}  {last[:100]}")
        if r.returncode:
            print(r.stderr[-2000:], file=sys.stderr)
            print(f"{ufo.name} left as it was; the steps' state: {work}", file=sys.stderr)
            return 1
    subprocess.run(normalize, check=True)
    changed = write_back(work, ufo)
    print(f"{changed} files changed in {ufo.name}")
    if current and not changed and ufo == ROOT / "sources" / "MyiaDidot-Regular.ufo":
        CURRENT.touch()
    shutil.rmtree(work)
    return 0


if __name__ == "__main__":
    sys.exit(main())
