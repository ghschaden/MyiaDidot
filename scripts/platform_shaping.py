"""Core Text and DirectWrite set the fonts as HarfBuzz does.

    python scripts/platform_shaping.py coretext FONT ... [--report FILE]     # on macOS
    python scripts/platform_shaping.py directwrite FONT ... [--report FILE]  # on Windows

macOS's own applications shape text with Core Text, Word and many Windows
programs with DirectWrite; everything else here is tested with HarfBuzz.
HarfBuzz can hand a text to either system (its shapers "coretext" and
"directwrite", in uharfbuzz's packages for macOS and Windows), so each text is
set twice, by the system and by HarfBuzz, and the glyphs and their places are
compared. Run on GitHub's machines by .github/workflows/platforms.yml.

The texts: the cases of tests/data/shaping-golden.json (languages, IPA, small
caps, figures, features), every character, every decomposed letter, every mark
on some letters, and the pairs of the plain letters of the three scripts.

Compared: which glyphs have ink, in order, and how far each stands from the
one before it. How a system divides a place between advance and offset, and
what it does with glyphs without ink, are its own affair; so is a mark with no
letter before it, which is left out. Once a feature is asked for, DirectWrite
drops the kerning, the ligatures and the contextual forms (2026-12-29: 38 texts
of the Regular): it is asked for them by name (ALWAYS). What a system may set
otherwise is in tests/data/platform-known.txt, with its reason; the run fails
on anything else. Before that marks,
kerning and ligatures are switched off, one after the other, for the system
alone: one of them at least has to be found, or the comparison is blind and
fails, whatever it says. Those a system does not let go of are named
(DirectWrite keeps the marks, 2026-12-28). A system that is not there is an
error, never a pass.

Not seen by this: what a program does around the system's shaping (Word turns
kerning and ligatures off unless asked), its choice of features, its drawing.
"""

import argparse
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests" / "data" / "shaping-golden.json"
KNOWN = ROOT / "tests" / "data" / "platform-known.txt"
TOLERANCE = 3  # units of 2048 to the em: the systems place in fractions of a unit, rounded
LETTERS = ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
           "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρςστυφχψω",
           "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя")
BASES = "aeiounEOɛɔαωиА"
MARKED = "t͡ʃ ä̂ ɛ̃́ ἄ̄"  # loses its marks' places without mark and mkmk
CONTROLS = {"marks": (MARKED, ("mark", "mkmk")), "kerning": ("AVATAR To", ("kern",)), "ligatures": ("office fifty", ("liga",))}

ALWAYS = ("kern", "liga", "calt")  # on unless switched off


def cases(characters):
    """(text, features, language) of what is set, no case twice"""
    seen = {}
    for key in json.loads(GOLDEN.read_text(encoding="utf-8")):
        text, features, language = key.rsplit(" | ", 2)
        features = {f.lstrip("-"): not f.startswith("-") for f in features.split(",") if f}
        seen[text, tuple(sorted(features.items())), language or "en"] = None
    marks = [c for c in characters if unicodedata.category(c) == "Mn"]
    plain = list(characters)
    plain += [unicodedata.normalize("NFD", c) for c in characters]
    plain += [b + m for b in BASES if b in characters for m in marks]
    plain += [a + b for script in LETTERS for a in script for b in script]
    for text in plain:
        if not unicodedata.category(text[0]).startswith("M"):
            seen[text, (), "en"] = None
    return [(text, dict(features), language) for text, features, language in seen]


def known(shaper, path=KNOWN):
    """{(features, language, text)} the system may set otherwise"""
    rows = [line.split("  #")[0] for line in path.read_text(encoding="utf-8").splitlines() if not line.startswith("#")]
    fields = [[f.strip() for f in row.split(" | ")] if " | | " not in row else
              [f.strip() for f in row.replace(" | | ", " |  | ").split(" | ")] for row in rows if row.strip()]
    return {(features, language, chr(int(text[2:], 16)) if text.startswith("U+") else text)
            for system, features, language, text in fields if system == shaper}


def is_known(entry, listed):
    text, features = entry["text"], ",".join(sorted(k if v else "-" + k for k, v in entry["features"].items()))
    letter_and_mark = f"*U+{ord(text[1]):04X}" if len(text) == 2 else None
    return any((features, entry["language"], t) in listed for t in (text, letter_and_mark))


def asked(features, shaper):
    """The features as the system has to be asked for them."""
    return {**dict.fromkeys(ALWAYS, True), **features} if features and shaper == "directwrite" else features


class Setter:
    """Sets a text with one of HarfBuzz's shapers."""

    def __init__(self, path):
        self.face = hb.Face(hb.Blob.from_file_path(str(path)))
        self.font = hb.Font(self.face)
        self.unit = self.face.upem / 2048
        self.inked = {}

    def characters(self):
        return [chr(u) for u in sorted(self.face.unicodes)]

    def ink(self, glyph):
        if glyph not in self.inked:
            box = self.font.get_glyph_extents(glyph)
            self.inked[glyph] = bool(box and box.width and box.height)
        return self.inked[glyph]

    def set(self, shaper, text, features, language):
        """[(glyph, x, y)] of the glyphs with ink, and the line's length"""
        buffer = hb.Buffer()
        buffer.add_str(text)
        buffer.guess_segment_properties()
        buffer.language = language
        hb.shape(self.font, buffer, features, shapers=[shaper])  # an error where it is missing
        pen, out = 0, []
        for info, place in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True):
            if self.ink(info.codepoint):
                out.append((info.codepoint, (pen + place.x_offset) / self.unit, place.y_offset / self.unit))
            pen += place.x_advance
        return out, pen / self.unit


def difference(one, other):
    """What the system (other) does otherwise than HarfBuzz (one): a kind and
    where, or None"""
    (glyphs, length), (found, found_length) = one, other
    if [g[0] for g in glyphs] != [g[0] for g in found]:
        return "glyphs", None
    last = (0, 0)
    for i, ((_, x, y), (_, fx, fy)) in enumerate(zip(glyphs, found, strict=True)):
        if abs((fx - last[1]) - (x - last[0])) > TOLERANCE:
            return "across", i
        if abs(fy - y) > TOLERANCE:
            return "height", i
        last = (x, fx)
    if abs((found_length - last[1]) - (length - last[0])) > TOLERANCE:
        return "length", len(glyphs)
    return None


def seen(setter, shaper):
    """{control: whether the system without it is found to set the text otherwise}"""
    return {name: difference(setter.set("ot", text, {}, "en"), setter.set(shaper, text, dict.fromkeys(off, False), "en")) is not None
            for name, (text, off) in CONTROLS.items()}


def compare(setter, shaper):
    """(cases set, [the ones set otherwise]) for one font"""
    texts, found = cases(setter.characters()), []
    for text, features, language in texts:
        ours, theirs = setter.set("ot", text, features, language), setter.set(shaper, text, asked(features, shaper), language)
        what = difference(ours, theirs)
        if what:
            name = setter.font.glyph_to_string
            found.append({"text": text, "codepoints": " ".join(f"{ord(c):04X}" for c in text), "features": features,
                          "language": language, "kind": what[0], "glyph": what[1],
                          "harfbuzz": [(name(g), round(x), round(y)) for g, x, y in ours[0]] + [round(ours[1])],
                          shaper: [(name(g), round(x), round(y)) for g, x, y in theirs[0]] + [round(theirs[1])]})
    return len(texts), found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shaper", choices=("coretext", "directwrite"))
    ap.add_argument("fonts", nargs="+", type=Path)
    ap.add_argument("--report", type=Path, help="everything set otherwise, as JSON")
    ap.add_argument("--show", type=int, default=20)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    report, blind, new, listed = {}, False, False, known(args.shaper)
    for path in args.fonts:
        setter = Setter(path)
        controls = seen(setter, args.shaper)
        blind |= not any(controls.values())
        total, every = compare(setter, args.shaper)
        for f in every:
            f["known"] = is_known(f, listed)
        found = [f for f in every if not f["known"]]
        new |= bool(found)
        report[path.name] = every
        kinds = ", ".join(f"{n} {kind}" for kind, n in Counter(f["kind"] for f in found).most_common())
        print(f"{path.name}: {total} texts, {len(found)} set otherwise by {args.shaper}{': ' + kinds if kinds else ''}"
              f" (and {len(every) - len(found)} known)")
        if kept := [name for name, found_out in controls.items() if not found_out]:
            print(f"    switched off, but set by {args.shaper} all the same: {', '.join(kept)}")
        # the sentences first (they come first): they say most
        for f in found[:args.show]:
            features = ",".join(k if v else "-" + k for k, v in f["features"].items())
            print(f"    {f['kind']:7} {f['text'][:60]!r} {features} {f['language']}")
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if blind:
        print(f"BLIND: nothing switched off in {args.shaper} was found, so what is above proves nothing")
    sys.exit(blind or new)


if __name__ == "__main__":
    main()
