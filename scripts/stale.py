"""What the generated styles would change if they were made again: in seconds.

    python scripts/stale.py                  # glyphs whose source changed since the last generate
    python scripts/stale.py begin [STYLE ...]  # record what a run is about to read (make generate, before each part)
    python scripts/stale.py stamp [STYLE ...]  # record the sources as generated, for those styles (make generate does)
    python scripts/stale.py styles           # the styles a run must make (make generate STYLES=auto)
    python scripts/stale.py proven [STAMP]   # exit 0 if make reproduce would only repeat the last run
    python scripts/stale.py unproven [STAMP] # the styles make reproduce must make again (the hook's)
    python scripts/stale.py record-proof STAMP STYLE ... [--begun]  # record passing reproduce proofs into STAMP
    python scripts/stale.py mark-regular [STATUS]  # record that make check-regular ran on this Regular
    python scripts/stale.py guard            # exit 1 unless they did for the Regular as it is now

`make generate` makes the Italic and Bold from the Regular, then the Bold
Italic from the Italic. At its end the stamp records each source glyph's
fingerprint (built_from.fingerprint: decomposed outline, width, anchors)
and a hash of every generator file. Afterwards:

- a source glyph whose fingerprint differs is stale in the styles made from
  it, and so is every composite that contains it (the fingerprint is
  decomposed): the Regular's for the Italic and Bold, the Italic's for the
  Bold Italic (so a hand fix in a drawn Italic glyph shows up there);
- a changed generator file makes everything possibly stale; the stroke
  cache (stroke_cache.py) decides what a run really redoes.

It does not say what a run will make of them (a glyph marked drawn is kept
as saved); `make reproduce` stays the proof. A source's kerning, groups and
features count as three entries of its own (`@kerning` ...).

The stamp is kept per style, so a run that makes only some styles stamps
only those. `styles` names the styles a run must make: a style whose
source changed, or one of whose generator files did (`REACHES`: which
generator files can change which style, the rest reaching all), and the
Bold Italic whenever the Italic is made (it is made from it).

`guard` is the check `make generate` begins with: the Regular must have
been through `make check-regular` as it now stands (`mark-regular`), unless
SKIP_CHECK is set in the environment.
"""

import hashlib
import json
import os
import plistlib
import re
import sys
from functools import lru_cache
from pathlib import Path

import ufoLib2

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_support import code_bytes  # noqa: E402, F401  (re-exported as stale.code_bytes)
from built_from import fingerprint  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"
DIR = ROOT / "build" / "stale"
STAMP = DIR / "stamp.json"
BEGUN = "begun-{}.json"  # in DIR: what the generate or reproduce in progress began with
REGULAR_MARK = DIR / "regular-checked.json"
FAMILY = "MyiaDidot"

# what a style is made from
SOURCE_OF = {"Italic": "Regular", "Bold": "Regular", "BoldItalic": "Italic"}
GENERATOR_GLOBS = [
    "make_italic.py", "make_bold.py", "smallcaps.py", "derive.py", "stroke*.py", "fair_arcs.py",
    "data_*.py", "drawn.py", "ufo_io.py", "winding.py", "fontforge_inputs.py", "smallcaps_draft.py",
]


STYLES = ["Italic", "Bold", "BoldItalic"]
FINALIZATION_STYLE = {"Italic": "Italic", "Bold": "Bold", "BoldItalic": "Bold Italic"}
STYLE_ENTRIES = {
    "Italic": ("make_italic", "smallcaps", "smallcaps_draft"),
    "Bold": ("make_bold", "smallcaps"),
    "BoldItalic": ("make_bold", "smallcaps"),
}
# generator files that can change only some styles (checked in make_bold.py:
# every use of data_italic's and data_bold_italic's tables, stroke_bold/
# stroke_cache/fair_arcs, italic_inside/italic_kerning/cyrillic_signs,
# and every import from make_italic, is behind its `italic` flag, so the
# upright Bold reads none of them); a file not named reaches every style whose
# entry graph reaches it, else all styles
REACHES = {
    "make_italic.py": {"Italic", "BoldItalic"},
    "data_italic.py": {"Italic", "BoldItalic"},
    "fontforge_inputs.py": {"Italic", "BoldItalic"},
    "smallcaps_draft.py": {"Italic", "BoldItalic"},
    "italic_i.py": {"Italic"},
    "italic_kerning.py": {"Italic", "BoldItalic"},
    "italic_ligatures.py": {"Italic", "BoldItalic"},
    "cyrillic_signs.py": {"Italic", "BoldItalic"},
    "data_bold_italic.py": {"BoldItalic"},
    "italic_inside.py": {"BoldItalic"},
    "light_italic.py": {"BoldItalic"},
    "stroke_bold.py": {"BoldItalic"},
    "stroke_cache.py": {"BoldItalic"},
    "fair_arcs.py": {"BoldItalic"},
    "bold_balls.py": {"Bold"},
    "bold_flags.py": {"Bold"},
    "stem_handles.py": {"Bold"},
    # stroke_bold (BoldItalic) and oldstyle_figures (Bold, BoldItalic) read checks.construction
    "quality/checks.py": {"Bold", "BoldItalic"},
}
# modules imported lazily only for --only, --out, or MYIA_DUMP_FRAME (never
# executed by a plain make generate / make reproduce run); skipping them keeps
# tooling edits from invalidating style proofs and stops make_italic -> only_run
# -> only -> make_bold from pulling Bold modules into Italic's closure
NON_GENERATOR = frozenset({"only", "only_run", "scratch_out", "check_reproducible", "stale"})
# static generator inputs under scripts/data/ read by each style's run
STYLE_DATA = {
    "Italic": ("data/aleph/Italic.glif", "data/italic-i/I.glif", "data/oldstyle-italic/*.glif"),
    "Bold": ("data/aleph/BoldItalic.glif",),
    "BoldItalic": ("data/aleph/BoldItalic.glif", "data/light-italic/*.glif"),
}
EXTRA_FILES = ("kerning.plist", "groups.plist", "features.fea")


def fingerprints(style):
    from build_support import content_hash

    path = SOURCES / f"{FAMILY}-{style}.ufo"
    return dict(_fingerprints(path, content_hash(path)))


@lru_cache(maxsize=16)
def _fingerprints(path, _content):
    """kept by the UFO's content (_content), as _ufo_digest"""
    font = ufoLib2.Font.open(path)
    out = {g.name: fingerprint(font, g.name) for g in font}
    for name in EXTRA_FILES:
        f = path / name
        out["@" + name.split(".")[0]] = hashlib.sha1(f.read_bytes()).hexdigest()[:12] if f.exists() else None
    return out


ENTRIES = ("make_italic", "make_bold", "smallcaps")


def style_script_files(style, root=None):
    """Relative paths under scripts/ that a generator run for style can read:
    its entry modules, its finalization.PASSES modules (dynamically imported),
    their transitive imports (excluding NON_GENERATOR helpers and files REACHES
    confines to other styles), any leaf files (quality/checks.py), and the
    static generator data under scripts/data/ that style reads."""
    import finalization
    import stroke_cache

    root = Path(root) if root else ROOT / "scripts"
    skip = set(NON_GENERATOR) | {f[:-3] for f, reaches in REACHES.items()
                                 if f.endswith(".py") and "/" not in f and style not in reaches}
    entries = list(STYLE_ENTRIES[style])
    fname = FINALIZATION_STYLE[style]
    entries += [stage.module for stage in finalization.PASSES if fname in stage.styles]
    names = {f"{m}.py" for m in stroke_cache.modules(entries, skip=skip)}
    for rel, reaches in REACHES.items():
        if style in reaches and (root / rel).is_file():
            names.add(rel)
    for pattern in STYLE_DATA.get(style, ()):
        for item in root.glob(pattern):
            if item.is_file() and "__pycache__" not in item.parts:
                names.add(str(item.relative_to(root)))
    return sorted(n for n in names if (root / n).is_file())


def generator_hashes():
    """the generator files: GENERATOR_GLOBS (smallcaps_draft.py is run by
    FontForge, not imported) and every project module the generators and
    finalization.PASSES import at any depth."""
    names = {p.name for pattern in GENERATOR_GLOBS for p in (ROOT / "scripts").glob(pattern)}
    for s in STYLES:
        names |= {n for n in style_script_files(s) if not n.startswith("data/")}
    return {n: hashlib.sha1(code_bytes(ROOT / "scripts" / n)).hexdigest()[:12]
            for n in sorted(names) if (ROOT / "scripts" / n).is_file()}


def scripts_digest(root=None):
    """scripts/ as a run reads it: every file but those in dot-directories
    (ruff's .ruff_cache, which only the working copy has: with it the proof
    stamped there never held in the hook's snapshot, 2026-11-27) and
    __pycache__, Python by code_bytes"""
    root = Path(root) if root else ROOT / "scripts"
    digest = hashlib.sha256()
    for item in sorted(root.rglob("*")):
        rel = item.relative_to(root)
        if not item.is_file() or "__pycache__" in rel.parts or any(p.startswith(".") for p in rel.parts[:-1]):
            continue
        digest.update(str(rel).encode() + b"\0" + code_bytes(item) + b"\0")
    return digest.hexdigest()


def style_scripts_digest(style, root=None):
    """Digest of only the scripts/ files that style's generator can read,
    Python by code_bytes: editing an unrelated diagnostic, review or
    other-style script keeps this style's proof intact."""
    root = Path(root) if root else ROOT / "scripts"
    digest = hashlib.sha256()
    for rel in style_script_files(style, root):
        digest.update(rel.encode() + b"\0" + code_bytes(root / rel) + b"\0")
    return digest.hexdigest()


# what a style's proof is taken over: a run of the generators made these
# outputs from these inputs (the hook's `proven`, instead of make reproduce)
PROOF_FILES = ("pyproject.toml", "uv.lock", ".python-version",
               # read by make_italic and make_bold (their NFD check)
               "tests/data/nfd-exceptions.txt")
# the targets of the Makefile that make the styles
MAKE_TARGETS = ("generate", "generate-styles", "normalize")
RULE = re.compile(r"([^=#]*?)\s*::?(?![:=])")  # a rule's head, not an assignment (:= ::=)
DRAFTS = SOURCES / "drafts" / "Italic-smallcaps.ufo"


def makefile_part(path=None):
    """What the Makefile contributes to a run: its variables and directives
    (any line outside a recipe that is no rule's head, comments left out) and
    the rules of MAKE_TARGETS, so an edit to the tests' or the proofs' targets
    keeps the proofs (2026-12-25: --durations given to pytest had cost a make
    reproduce of all styles). The whole file if one of the targets is not found."""
    text = Path(path or ROOT / "Makefile").read_text()
    kept, found, ours = [], set(), False
    for line in text.replace("\\\n", " ").splitlines():  # (a line going on after a backslash is one)
        if line.startswith("\t"):
            keep = ours
        elif not line.strip() or line.lstrip().startswith("#"):
            continue
        elif head := RULE.match(line):
            names = set(head.group(1).split()) & set(MAKE_TARGETS)
            found |= names
            keep = ours = bool(names)
        else:
            keep, ours = True, False
        if keep:
            kept.append(line)
    return "\n".join(kept) if found == set(MAKE_TARGETS) else text


def proof_inputs(style, sources=None):
    """a digest of everything a run of style reads: its source UFO (as
    ufo_digest reads it: the acceptances accepted.py writes after a run left
    out, or accepting the Italic's glyphs unproved the Bold Italic made from
    them and cost the hook a reproduce, 2026-11-22), the scripts/ files that
    can reach this style (style_scripts_digest: blind to comments, docstrings,
    and unrelated diagnostic scripts), the build files and the toolchain."""
    from build_support import content_hash, json_digest, toolchain

    parts = {"source": ufo_digest(Path(sources or SOURCES) / f"{FAMILY}-{SOURCE_OF[style]}.ufo"),
             "scripts": style_scripts_digest(style),
             "files": {n: content_hash(ROOT / n) for n in PROOF_FILES if (ROOT / n).exists()},
             "make": makefile_part(),
             "toolchain": toolchain()}
    if style == "Italic":
        parts["oldstand"] = content_hash(SOURCES / "oldstand")
    return json_digest(parts)


def ufo_digest(path):
    """the UFO's content, without the acceptances accepted.py writes into a
    generated style after its run (glyph lib KEY; the generators carry them
    over, so they are not what a run makes)"""
    from build_support import content_hash

    path = Path(path)
    return _ufo_digest(path, content_hash(path))


@lru_cache(maxsize=16)
def _ufo_digest(path, _content):
    """ufo_digest, kept by the UFO's content (_content, every file of it): a
    changed file is always read anew"""
    from accepted import KEY

    font = ufoLib2.Font.open(path, lazy=False)

    def glyph(g):
        return [g.width, g.height, sorted(g.unicodes),
                [[(p.x, p.y, p.type, p.smooth) for p in c] for c in g.contours],
                [(c.baseGlyph, tuple(c.transformation)) for c in g.components],
                [(a.name, a.x, a.y) for a in g.anchors],
                {k: v for k, v in g.lib.items() if k != KEY}]

    info = Path(path) / "fontinfo.plist"
    blob = json.dumps({"glyphs": {g.name: glyph(g) for g in font}, "order": font.glyphOrder,
                       "lib": dict(font.lib), "kerning": {" ".join(k): v for k, v in font.kerning.items()},
                       "groups": dict(font.groups), "features": font.features.text,
                       "info": plistlib.loads(info.read_bytes()) if info.exists() else None},
                      sort_keys=True, ensure_ascii=False, default=repr)
    return hashlib.sha256(blob.encode()).hexdigest()


def proof_output(style):
    out = ufo_digest(SOURCES / f"{FAMILY}-{style}.ufo")
    return out + (":" + ufo_digest(DRAFTS) if style == "Italic" and DRAFTS.exists() else "")


def plain_run():
    """no switch that makes a run other than make reproduce's"""
    import stroke_cache

    return not os.environ.get("KEEP_DRAFTS") and not [
        k for k in os.environ if k.startswith("MYIA_") and k not in stroke_cache.STEERING]


def regular_hash():
    h = hashlib.sha1()
    for name, fp in sorted(fingerprints("Regular").items()):
        h.update(f"{name}:{fp}\n".encode())
    return h.hexdigest()[:16]


def load():
    """the stamp per style, {style: {"source": fingerprints, "generators": hashes}}
    (a stamp of the older, whole form stands for every style)"""
    if not STAMP.exists():
        return {}
    data = json.loads(STAMP.read_text())
    if "styles" in data:
        return data["styles"]
    return {s: {"source": data["sources"][SOURCE_OF[s]], "generators": data["generators"]} for s in STYLES}


def begin(*styles):
    """Record what the run about to start reads for styles, so the proof given
    at its end (stamp, record_proof) is over what the run began with: an input
    edited while it went gives no proof (2026-12-25: the proof was taken at
    the end only, and vouched for a file the run had not read)."""
    from build_support import atomic_output

    run = "reproduce" if "--reproduce" in styles else "generate"
    # --copy: the source UFOs as the run reads them (generate_copy.py)
    where = [ROOT / "build" / "generate"] if "--copy" in styles else []
    styles = [s for s in styles if s not in ("--reproduce", "--copy")] or STYLES
    unknown = [s for s in styles if s not in STYLES]
    if unknown:
        raise SystemExit(f"stale.py begin: no such style {unknown}")
    begun = {s: proof_inputs(s, *where) for s in styles}
    path = DIR / BEGUN.format(run)
    old = json.loads(path.read_text()) if path.exists() else {}
    with atomic_output(path) as temporary:
        temporary.write_text(json.dumps({**old, **begun}))
    return 0


def begun(run="generate"):
    """{style: the inputs its run began with}, taken once: a later stamp
    without a run of its own finds none"""
    path = DIR / BEGUN.format(run)
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    path.unlink()
    return data


def stamp(*styles):
    proof = "--no-proof" not in styles
    styles = [s for s in styles if s != "--no-proof"] or STYLES
    unknown = [s for s in styles if s not in STYLES]
    if unknown:
        raise SystemExit(f"stale.py stamp: no such style {unknown}")
    DIR.mkdir(parents=True, exist_ok=True)
    data, code = load(), generator_hashes()
    prints = {src: fingerprints(src) for src in {SOURCE_OF[s] for s in styles}}
    proof = proof and plain_run()
    started, moved = begun(), []
    for s in styles:
        data[s] = {"source": prints[SOURCE_OF[s]], "generators": code}
        if proof:
            inputs = proof_inputs(s)
            if started.get(s) == inputs:
                data[s]["proof"] = {"inputs": inputs, "output": proof_output(s)}
            else:
                moved.append(s)
    STAMP.write_text(json.dumps({"styles": data}))
    print(f"stamped {', '.join(styles)}: {sum(len(v) for v in prints.values())} source entries, "
          f"{len(code)} generator files" + ("" if proof else " (no proof: not a plain run)"))
    if moved:
        print(f"no proof for {', '.join(moved)}: an input changed while the run went, or its start was not "
              "recorded (stale.py begin); the commit checks make it again")


def record_proof(stamp_path, *styles):
    """Record passing check_reproducible.py proofs for styles into stamp_path
    without clobbering other styles or non-proof fields. With --begun (make
    reproduce, in the working copy; the hook's snapshot cannot change) only
    where the inputs are still those `begin --reproduce` recorded."""
    from build_support import atomic_output

    started = begun("reproduce") if "--begun" in styles else None
    styles = [s for s in styles if s != "--begun"]
    styles = [s for s in styles] or STYLES
    unknown = [s for s in styles if s not in STYLES]
    if unknown:
        raise SystemExit(f"stale.py record-proof: no such style {unknown}")
    if not plain_run():
        return 0
    path = Path(stamp_path)
    data = {}
    if path.exists():
        try:
            raw = json.loads(path.read_text())
            data = raw.get("styles", {}) if "styles" in raw else {}
        except (OSError, ValueError):
            data = {}
    code = None
    for s in styles:
        inputs = proof_inputs(s)
        if started is not None and started.get(s) != inputs:
            print(f"no proof for {s}: an input changed while make reproduce went")
            continue
        entry = dict(data.get(s, {}))
        if "source" not in entry:
            entry["source"] = fingerprints(SOURCE_OF[s])
        if "generators" not in entry:
            code = code if code is not None else generator_hashes()
            entry["generators"] = code
        entry["proof"] = {"inputs": inputs, "output": proof_output(s)}
        data[s] = entry
    with atomic_output(path) as temporary:
        temporary.write_text(json.dumps({"styles": data}))
    return 0


def unproven(stamp_path=None, say=print):
    """the styles a plain make generate did not make, from inputs exactly as
    they are here, into what they still are: those make reproduce must make
    again (each style's proof on its own; FULL_REPRODUCE: all). The hook
    runs this in its snapshot of the staged tree, with the working copy's
    stamp."""
    path = Path(stamp_path) if stamp_path else STAMP
    if os.environ.get("FULL_REPRODUCE"):
        say("proven: FULL_REPRODUCE set")
        return list(STYLES)
    if not path.exists():
        say("proven: no stamp")
        return list(STYLES)
    data = json.loads(path.read_text()).get("styles", {})
    out = []
    for s in STYLES:
        p = data.get(s, {}).get("proof")
        if not p:
            say(f"proven: {s} has no proof (not made by a plain make generate since)")
        elif p["inputs"] != proof_inputs(s):
            say(f"proven: {s}: its inputs changed since it was made")
        elif p["output"] != proof_output(s):
            say(f"proven: {s} is not what make generate wrote")
        else:
            say(f"proven: {s} is exactly what make generate made from these inputs")
            continue
        out.append(s)
    return out


def proven(stamp_path=None):
    """exit 0 if no style is unproven (make reproduce would only repeat the run)"""
    return 1 if unproven(stamp_path) else 0


def changed(a, b):
    return sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))


def styles():
    """the styles a run must make, in STYLES' order (all without a stamp)"""
    data, code = load(), generator_hashes()
    by_style = {s: set(style_script_files(s)) for s in STYLES}
    prints, need = {}, set()
    for s in STYLES:
        if s not in data:
            need.add(s)
            continue
        files = changed(code, data[s]["generators"])
        if any(s in REACHES.get(f, {st for st, fs in by_style.items() if f in fs} or set(STYLES)) for f in files):
            need.add(s)
            continue
        src = SOURCE_OF[s]
        if src not in prints:
            prints[src] = fingerprints(src)
        if changed(prints[src], data[s]["source"]):
            need.add(s)
    if "Italic" in need:
        need.add("BoldItalic")
    print(" ".join(s for s in STYLES if s in need))
    return 0


def report():
    if not STAMP.exists():
        print("no stamp yet: it is written at the end of the next make generate "
              "(python scripts/stale.py stamp records the sources as they are now)")
        return 0
    data, code, prints = load(), generator_hashes(), {}
    total = 0
    for s in STYLES:
        if s not in data:
            print(f"{s}: never stamped")
            total += 1
            continue
        files = changed(code, data[s]["generators"])
        src = SOURCE_OF[s]
        if src not in prints:
            prints[src] = fingerprints(src)
        diff = changed(prints[src], data[s]["source"])
        total += len(diff) + len(files)
        print(f"{src} -> {s}: {len(diff)} source entries changed since it was made"
              + (f"; generator files changed: {' '.join(files)}" if files else "") + (":" if diff else ""))
        if diff:
            shown = diff if len(diff) <= 60 else diff[:60] + [f"... {len(diff) - 60} more"]
            print("  " + " ".join(shown))
    if not total:
        print("nothing stale: make generate would change nothing")
    return 0


def mark_regular(status="0"):
    DIR.mkdir(parents=True, exist_ok=True)
    REGULAR_MARK.write_text(json.dumps({"regular": regular_hash(), "passed": status == "0"}))
    print("the Regular is marked as checked" + ("" if status == "0" else " (with failures: review them)"))


def guard():
    if os.environ.get("SKIP_CHECK"):
        print("SKIP_CHECK set: the Regular's check is not required")
        return 0
    if REGULAR_MARK.exists():
        mark = json.loads(REGULAR_MARK.read_text())
        if mark.get("regular") == regular_hash():
            if not mark.get("passed"):
                print("note: make check-regular had failures on this Regular; generating on the "
                      "strength of their review")
            return 0
    print("make generate: the Regular has changed since `make check-regular` last ran "
          "(or it never did). Run it first (a minute or two), or set SKIP_CHECK=1.")
    return 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    rest = sys.argv[2:]
    sys.exit({"report": report, "begin": lambda: begin(*rest), "stamp": lambda: stamp(*rest) or 0, "styles": styles, "proven": lambda: proven(*rest),
              "record-proof": lambda: record_proof(*rest),
              "unproven": lambda: print(" ".join(unproven(*rest, say=lambda m: print(m, file=sys.stderr)))) or 0,
              "mark-regular": lambda: mark_regular(*rest) or 0, "guard": guard}[cmd]())
