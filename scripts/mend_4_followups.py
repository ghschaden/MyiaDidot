"""TODO 4 follow-ups (2026-12-15): two inner stem sides put on their stems' lines in the Italic.

    python scripts/mend_4_followups.py [--root DIR] [--backup DIR] [--no-mark]

  Italic  uni0438.sc       the diagonal's joins on the stems' inner lines (slope 0.266):
                           280,137 -> 285,137 (left), 924,888 -> 919,888 (right); 5 units each
  Italic  uni0432.loclBGR  the upper counter's wall on b's inner stem line (0.264, it ran 0.242):
                           its top end 542,1355 -> 551,1355, the handles with it

Every glif is copied to the backup directory first; each edit asserts the point it replaces.
Marked drawn (scripts/drawn.py), the old italicSource put back.
"""

import argparse
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
DATE = "2026-12-15"
KEY = "org.myiadidot.italicSource"


def setpt(c, i, old, new):
    p = c.points[i]
    assert (p.x, p.y) == old, (i, (p.x, p.y), old)
    p.x, p.y = int(new[0]), int(new[1])


def i_438sc(g):
    c = g.contours[0]
    setpt(c, 45, (280, 137), (285, 137))
    setpt(c, 19, (924, 888), (919, 888))
    assert (c.points[46].x, c.points[46].y) == (273, 92)
    c.points[46].smooth = True  # the stem's line now runs on into the foot's handle


def i_432bgr(g):
    c = g.contours[2]
    setpt(c, 14, (570, 1365), (575, 1365))
    setpt(c, 15, (551, 1361), (560, 1361))
    setpt(c, 16, (542, 1355), (551, 1355))


MENDS = [("MyiaDidot-Italic.ufo", "uni0438.sc", i_438sc, "the inner stem sides straight past the diagonal's joins"),
         ("MyiaDidot-Italic.ufo", "uni0432.loclBGR", i_432bgr, "the upper counter's wall on b's inner stem line")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT / "sources"))
    ap.add_argument("--backup", default=str(ROOT / "build" / "backup-4-followups"))
    ap.add_argument("--no-mark", action="store_true")
    a = ap.parse_args()
    root, bk = Path(a.root), Path(a.backup)
    bk.mkdir(parents=True, exist_ok=True)
    for ufo, name, fn, why in MENDS:
        path = root / ufo
        font = ufoLib2.Font.open(path)
        g = font[name]
        old_src = g.lib.get(KEY)
        fname = plistlib.loads((path / "glyphs" / "contents.plist").read_bytes())[name]
        shutil.copy2(path / "glyphs" / fname, bk / f"{ufo[:-4]}-{fname}")
        fn(g)
        font.save()
        if not a.no_mark:
            subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "drawn.py"), str(path), name,
                            "--date", DATE, "--why", f"TODO 4 follow-up: {why}"], check=True, cwd=ROOT)
            if old_src is not None:
                f2 = ufoLib2.Font.open(path)
                f2[name].lib[KEY] = old_src
                f2.save()
        print("mended", ufo, name)


if __name__ == "__main__":
    main()
