"""The copy `make generate` works in: sources/ is written only once every
style has been made (2026-12-25; until then each generator wrote its UFO in
place, and a run stopped or failing left one style new, another old, or a
style without its small caps).

    python scripts/generate_copy.py begin          # the four UFOs copied to build/generate/
    python scripts/generate_copy.py finish STYLE ...  # those styles written back, and the drafts store

The generators read the copies and write there (`--out`,
scripts/scratch_out.py), so an edit to sources/ during the run is not read
half way. `finish` writes nothing if a UFO it would replace has changed since
`begin` (an acceptance, a glyph marked drawn): the run did not read that, and
would undo it.
"""

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_support import content_hash  # noqa: E402
from scratch_out import drafts_for  # noqa: E402
from write_back import write_back  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"
WORK = ROOT / "build" / "generate"
STYLES = ("Regular", "Italic", "Bold", "BoldItalic")
DRAFTS = "drafts/Italic-smallcaps.ufo"


def name(style):
    return f"MyiaDidot-{style}.ufo"


def state():
    """a hash of each UFO a run may replace, as it is in sources/"""
    paths = [name(s) for s in STYLES[1:]] + [DRAFTS]
    return {p: content_hash(SOURCES / p) if (SOURCES / p).exists() else None for p in paths}


def begin():
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    before = state()
    for style in STYLES:
        if (SOURCES / name(style)).exists():
            shutil.copytree(SOURCES / name(style), WORK / name(style))
    (WORK / "begun.json").write_text(json.dumps(before))
    return 0


def finish(*styles):
    made = {name(s): WORK / name(s) for s in styles}
    if "Italic" in styles and drafts_for(WORK / name("Italic")).exists():
        made[DRAFTS] = drafts_for(WORK / name("Italic"))
    if missing := [p for p, work in made.items() if not (work / "metainfo.plist").exists()]:
        print(f"make generate: not made: {' '.join(missing)}; sources/ left as it was", file=sys.stderr)
        return 1
    before, now = json.loads((WORK / "begun.json").read_text()), state()
    if edited := [p for p in made if before[p] != now[p]]:
        print(f"make generate: sources/ changed while it ran ({' '.join(edited)}): nothing written back, the "
              f"edit kept. What was made is in {WORK.relative_to(ROOT)}/; run make generate again", file=sys.stderr)
        return 1
    for p, work in made.items():
        (SOURCES / p).mkdir(parents=True, exist_ok=True)
        print(f"{p}: {write_back(work, SOURCES / p)} files changed")
    shutil.rmtree(WORK)
    return 0


if __name__ == "__main__":
    sys.exit({"begin": begin, "finish": finish}[sys.argv[1]](*sys.argv[2:]))
