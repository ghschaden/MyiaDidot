"""The construction manifest: how each derived letter of a style is made.

    python scripts/construction.py [STYLE ...]     (make construction [STYLE=Bold])
    python scripts/construction.py --check [STYLE ...]

Written to build/construction/STYLE.json, nothing under sources/. For every
recipe letter of the style: the recipe as it was used (char, op, base, band,
measured bands as their numbers), the route by which the letter came to its
outline, the operations in order, and a fingerprint (built_from.py: outline,
width, anchors) of the letter and of each glyph
it was made with (reads), so that a manifest older than the sources is told.

    route "recipe"    built by the recipe; "steps" lists what was done
          "components"  set of other glyphs, as they stand in the style
          "drawn"     drawn by hand and kept (drawn.py), the recipe unused
          another     why or how the generator made it otherwise

    steps  ink GLYPH; box x0 y0 x1 y1; line p0 p1 thickness; transform (the
           six numbers of the matrix); union, difference, intersection (of
           the two shapes last made); embolden ax ay; component GLYPH matrix;
           transplant (the Regular's added part moved to the Italic's base)...

Generated styles (evidence "generator"): the generator runs whole into a
scratch UFO with construction_log on and notes what it does. The run must
give the glyphs as they stand in sources/, or no manifest is written.
The Regular (evidence "replay"): its letters are kept as saved, so each
recipe is run again aside; "agrees" is the overlap (0 to 1) of what it makes
with the letter as saved: well under 1, the letter was drawn on by hand since.

The numbers are the recipe's frame: upright, as spaced before respace.py. A
step says what was done, not that its outline survives unchanged:
scripts/quality/derived.py UFO --manifest JSON checks the ink against it.
"""

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
from pathlib import Path

import ufoLib2

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "quality")]
import construction_log  # noqa: E402
import derive  # noqa: E402
from built_from import fingerprint  # noqa: E402
from derived import Outline, _best_iou  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/construction"
FORMAT = "myiadidot-construction-v1"
SOURCE_OF = {"Italic": "Regular", "Bold": "Regular", "BoldItalic": "Italic"}
STYLES = ("Regular", *SOURCE_OF)
BANDS = {"x", "c", "s"}  # in a band the zone (x-height, capitals, small caps), not the letter


def ufo(style):
    return ROOT / f"sources/MyiaDidot-{style}.ufo"


def names_in(value):
    """every string within a band or a step"""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from names_in(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from names_in(v)


def manifest(style, font, entries, evidence):
    """entries (construction_log's, plain) with their glyphs' fingerprints in font,
    the style as saved. The same sources give the same manifest."""
    cmap = {u: g.name for g in font for u in g.unicodes}
    hashes = {}

    def hashed(name):
        if name not in hashes:
            hashes[name] = fingerprint(font, name)
        return hashes[name]

    glyphs = {}
    for name, entry in entries.items():
        if name not in font:
            continue
        entry = dict(entry, base=derive.resolve(cmap, entry["base"]))
        if entry["route"] == "carried over" and font[name].components and not font[name].contours:
            entry["route"] = "components"
            entry["steps"] = construction_log.plain(
                [["component", c.baseGlyph, *c.transformation] for c in font[name].components])
        used = set(names_in([step[1:] for step in entry["steps"]]))
        reads = {entry["base"], *(set(names_in(entry["band"])) - BANDS), *used, *entry.pop("reads", ())}
        glyphs[name] = {**entry, "fingerprint": hashed(name),
                        "reads": {n: hashed(n) for n in sorted(reads - {name}) if n in font}}
    return {"format": FORMAT, "style": style, "evidence": evidence,
            "italic_angle": font.info.italicAngle or 0, "glyphs": glyphs}


def stale(made, font):
    """The glyphs of a manifest that are not in font as it describes them:
    themselves changed, or one they were made with."""
    if made.get("format") != FORMAT:
        raise ValueError(f"not a {FORMAT} manifest: {made.get('format')}")
    now = {}

    def changed(name, was):
        if name not in now:
            now[name] = fingerprint(font, name) if name in font else None
        return now[name] != was

    return sorted(n for n, e in made["glyphs"].items()
                  if changed(n, e["fingerprint"]) or any(changed(b, h) for b, h in e["reads"].items()))


def replay(font, only=None):
    """The Regular's recipes run again aside (font: its own copy, changed
    by this), as {glyph: entry}."""
    from built_from import Tracker
    from respace import undo

    undo(font)
    cmap = {u: g.name for g in font for u in g.unicodes}
    out = {}
    for ch, op, source, band in derive.RECIPES:
        name = derive.resolve(cmap, ch)
        if name not in font or (only and name not in only):
            continue
        source, tmp = derive.resolve(cmap, source), f"_replay.{name}"
        order, categories = font.glyphOrder, dict(font.lib.get("public.openTypeCategories", {}))
        tracker = Tracker(font)
        construction_log.begin()
        try:
            if callable(band):
                band = band(tracker, font, tmp)
            construction_log.start(name, ch, op, source, band)
            construction_log.done(name, derive.build(tracker, ch, op, source, band, tmp))
            made, saved = Outline(font, tmp), Outline(font, name)
            agrees = _best_iou(made, saved) if made.bounds and saved.bounds else None
        except Exception as e:  # noqa: BLE001 (a recipe that no longer runs on its base: said)
            construction_log.start(name, ch, op, source, band)
            construction_log.ENTRIES[name]["route"] = f"the recipe no longer runs ({type(e).__name__}: {e})"
            agrees = None
        finally:
            entry = construction_log.end().get(name)
            if tmp in font:
                del font[tmp]
            font.glyphOrder = order
            font.lib["public.openTypeCategories"] = categories
        out[name] = construction_log.plain({**entry, "agrees": agrees, "reads": sorted(tracker.read - {tmp})})
    return out


def run(style):
    """The generator's whole run into build/construction, its notes returned
    as entries; the scratch UFO must be the style as it stands."""
    scratch, notes = OUT / f"MyiaDidot-{style}.ufo", OUT / f"{style}-notes.json"
    notes.unlink(missing_ok=True)
    generator = "make_italic.py" if style == "Italic" else "make_bold.py"
    log = OUT / f"{style}.log"
    with log.open("w") as out:
        def python(*args, **env):
            subprocess.run([sys.executable, "-I", *map(str, args)], check=True, stdout=out,
                           stderr=subprocess.STDOUT, env={**os.environ, **env})

        try:
            python(ROOT / "scripts" / generator, ufo(SOURCE_OF[style]), ufo(style), "--out", scratch,
                   MYIA_CONSTRUCTION=str(notes))
            if style != "Italic":  # (make_italic runs it itself)
                python(ROOT / "scripts/smallcaps.py", scratch)
        except subprocess.CalledProcessError:
            raise RuntimeError(f"{style}: the generator failed, see {log}") from None
    entries = json.loads(notes.read_text())
    notes.unlink()
    new, saved = ufoLib2.Font.open(scratch), ufoLib2.Font.open(ufo(style))
    differ = sorted(n for n in {g.name for g in new} | {g.name for g in saved}
                    if n not in new or n not in saved or fingerprint(new, n) != fingerprint(saved, n))
    if differ:
        raise RuntimeError(f"{style}: {len(differ)} glyphs come out otherwise than in sources/ (make generate "
                           f"first); no manifest: {' '.join(differ[:20])}")
    return saved, entries


def make(style):
    """The style's manifest written; what to say of it returned."""
    if style == "Regular":
        font, entries = ufoLib2.Font.open(ufo(style)), replay(ufoLib2.Font.open(ufo(style)))
    else:
        font, entries = run(style)
    made = manifest(style, font, entries, "replay" if style == "Regular" else "generator")
    path = OUT / f"{style}.json"
    path.write_text(json.dumps(made, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    built = sum(e["route"] == "recipe" for e in made["glyphs"].values())
    return f"{path.relative_to(ROOT)}: {len(made['glyphs'])} derived letters, {built} built by their recipe"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("styles", nargs="*", metavar="STYLE", help=" ".join(STYLES))
    ap.add_argument("--check", action="store_true", help="the manifests there against sources/, none written")
    args = ap.parse_args()
    if bad := set(args.styles) - set(STYLES):
        ap.error(f"no style {' '.join(sorted(bad))} ({' '.join(STYLES)})")
    OUT.mkdir(parents=True, exist_ok=True)
    styles = list(dict.fromkeys(args.styles)) or STYLES
    failed = False
    if args.check:
        for style in styles:
            path = OUT / f"{style}.json"
            old = stale(json.loads(path.read_text()), ufoLib2.Font.open(ufo(style))) if path.exists() else None
            print(f"{style}: " + ("no manifest" if old is None else f"stale: {' '.join(old)}" if old else "current"))
            failed |= old is None or bool(old)
        return failed
    # each reads only sources/. The Italic and the Bold side by side (a core
    # each, as make generate runs them), the Bold Italic, a pool itself, after
    together = [s for s in styles if s != "BoldItalic"]
    with concurrent.futures.ProcessPoolExecutor(max_workers=3) as pool:
        for said in pool.map(make, together):
            print(said, flush=True)
    if "BoldItalic" in styles:
        print(make("BoldItalic"))
    return failed


if __name__ == "__main__":
    sys.exit(main())
