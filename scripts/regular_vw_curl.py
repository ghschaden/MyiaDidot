"""RECORD, not part of the build (as regular_curl.py, mend_curl_balls.py): run
once on the Regular after ⱱ ⱳ are derived again, then make normalize.

    python scripts/regular_vw_curl.py [UFO]
    python scripts/regular_vw_curl.py --bold [UFO]     then drawn.py on both

ⱱ (new, 2026-12-21) and ⱳ: the curl leaving v's and w's right arm at 752
(data_regular.py), its top level with the serifs' 884 (the designer,
2026-12-21: from 700 it stood at 832). ⱳ derived again lost the mends of
regular_curl.py and mend_curl_balls.py; ⱱ, from the same recipe, has the
same three faults, mended the same way:

  1. the outer join, the ring's handle 2-4 degrees off the arm's edge line
     (ⱱ 741,752 3.7; ⱳ 1260,752 2.1): put in line (regular_curl step 1)
  2. the inner join, crumbs of 1-4 units turning 6-20 degrees after the
     ring's end (ⱱ 791,750; ⱳ 1309,748): dropped, the node in line and
     smooth (regular_curl step 2)
  3. the ball meeting the ring (ⱱ 1089,766 1.2; ⱳ 1609,766 4.7): the short
     handle snapped onto the long one's line (mend_curl_balls.snap)

The Bold (--bold, the designer 2026-12-21: "mend them") makes ⱱ ⱳ from the
recipe on its own v w, so the same three faults come back there (outer
797,752 4.1 and 1337,752 3.2; the crumbs and a 4-unit stub after 853,752
and 1392,749; the ball 1150,767 1.7 and 1690,767 1.4): mended the same
way, then marked drawn (scripts/drawn.py), as the Bold ƴ (mend_curl_balls).

Each place is asserted as a node, so the script refuses a glyph that changed.
"""
import sys
from pathlib import Path

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_joins  # noqa: E402
from mend_curl_balls import snap  # noqa: E402
from regular_attach import node  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUTER = {"uni2C71": (741, 752), "uni2C73": (1260, 752)}
INNER = {"uni2C71": (791, 750), "uni2C73": (1309, 748)}
BALL = {"uni2C71": (1089, 766), "uni2C73": (1609, 766)}
BOLD_OUTER = {"uni2C71": (797, 752), "uni2C73": (1337, 752)}
BOLD_INNER = {"uni2C71": (853, 752), "uni2C73": (1392, 749)}
BOLD_BALL = {"uni2C71": (1150, 767), "uni2C73": (1690, 767)}
INNER_CRUMB = 16  # regular_curl.INNER_CRUMB
BOLD_CRUMB = 18  # the Bold ⱱ's last crumb ends 16.2 units from the join


def smooth(g, x, y):
    c, i = node(g, x, y)
    c.points[i].smooth = True


def main(path, outer=OUTER, inner=INNER, ball=BALL, reach=INNER_CRUMB):
    font = ufoLib2.Font.open(path)
    for name in outer:
        g = font[name]
        x, y = outer[name]
        smooth_joins.align(g, x, y)
        smooth(g, x, y)
        x, y = inner[name]
        smooth_joins.crumbs(g, x, y, reach)
        smooth_joins.align(g, x, y)
        smooth(g, x, y)
        x, y = ball[name]
        snap(g, x, y)
        smooth(g, x, y)
    font.save()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--bold"]
    if "--bold" in sys.argv:
        main(args[0] if args else ROOT / "sources/MyiaDidot-Bold.ufo", BOLD_OUTER, BOLD_INNER, BOLD_BALL, BOLD_CRUMB)
    else:
        main(args[0] if args else ROOT / "sources/MyiaDidot-Regular.ufo")
