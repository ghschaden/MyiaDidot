"""Compare Myia Didot's encoded coverage against Charis SIL and Libertinus Serif.

    .venv/bin/python -I scripts/coverage_refs.py [FONT] [--style Regular]
    .venv/bin/python -I scripts/coverage_refs.py --missing "Phonetic Ext"
    .venv/bin/python -I scripts/coverage_refs.py --plus ᶏᶐᶑᶒᶓᶔᶕᶖᶗᶘᶙᶚ
    .venv/bin/python -I scripts/coverage_refs.py --all-blocks

FONT may be a .ufo (default: sources/MyiaDidot-{style}.ufo), .otf/.ttf, or a
cmap.txt file. Reference fonts are read from the pinned REFDIR when present,
falling back to system installs under /usr/share/fonts.
"""

import argparse
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/quality"))

try:
    from common import REFDIR
except ImportError:
    REFDIR = ROOT / "build/references"

FALLBACK_REFS = {
    "Charis": "/usr/share/fonts/TTF/CharisSIL-{style}.ttf",
    "Libertinus": "/usr/share/fonts/libertinus/LibertinusSerif-{style}.otf",
}
PIN_REFS = {
    "Charis": "CharisSIL-{style}.ttf",
    "Libertinus": "LibertinusSerif-{style}.otf",
}

# (group, block_name, start, end)
BLOCKS = [
    # Latin
    ("Latin", "Basic Latin", 0x0020, 0x007E),
    ("Latin", "Latin-1 Supplement", 0x00A0, 0x00FF),
    ("Latin", "Latin Extended-A", 0x0100, 0x017F),
    ("Latin", "Latin Extended-B", 0x0180, 0x024F),
    ("Latin", "Latin Ext Additional", 0x1E00, 0x1EFF),
    ("Latin", "Latin Extended-C", 0x2C60, 0x2C7F),
    ("Latin", "Latin Extended-D", 0xA720, 0xA7FF),
    ("Latin", "Latin Extended-E", 0xAB30, 0xAB6F),
    # IPA & phonetic
    ("Phonetic", "IPA Extensions", 0x0250, 0x02AF),
    ("Phonetic", "Spacing Mod Letters", 0x02B0, 0x02FF),
    ("Phonetic", "Phonetic Extensions", 0x1D00, 0x1D7F),
    ("Phonetic", "Phonetic Ext Sup", 0x1D80, 0x1DBF),
    ("Phonetic", "Superscripts & Subs", 0x2070, 0x209F),
    ("Phonetic", "Modifier Tone Letters", 0xA700, 0xA71F),
    ("Phonetic", "Latin Extended-F", 0x10780, 0x107BF),
    ("Phonetic", "Latin Extended-G", 0x1DF00, 0x1DFFF),
    # Combining marks
    ("Marks", "Combining Diacriticals", 0x0300, 0x036F),
    ("Marks", "Combining Diac Ext", 0x1AB0, 0x1AFF),
    ("Marks", "Combining Diac Sup", 0x1DC0, 0x1DFF),
    ("Marks", "Combining Half Marks", 0xFE20, 0xFE2F),
    # Greek & Cyrillic
    ("Greek", "Greek and Coptic", 0x0370, 0x03FF),
    ("Greek", "Greek Extended", 0x1F00, 0x1FFF),
    ("Cyrillic", "Cyrillic", 0x0400, 0x04FF),
    ("Cyrillic", "Cyrillic Supplement", 0x0500, 0x052F),
    ("Cyrillic", "Cyrillic Extended-A", 0x2DE0, 0x2DFF),
    ("Cyrillic", "Cyrillic Extended-B", 0xA640, 0xA69F),
    # Symbols & punctuation
    ("Symbols", "General Punctuation", 0x2000, 0x206F),
    ("Symbols", "Currency Symbols", 0x20A0, 0x20CF),
    ("Symbols", "Letterlike Symbols", 0x2100, 0x214F),
    ("Symbols", "Number Forms", 0x2150, 0x218F),
    ("Symbols", "Arrows", 0x2190, 0x21FF),
    ("Symbols", "Math Operators", 0x2200, 0x22FF),
    ("Symbols", "Geometric Shapes", 0x25A0, 0x25FF),
    ("Symbols", "Supplemental Punct", 0x2E00, 0x2E7F),
    ("Symbols", "Alphabetic Pres Forms", 0xFB00, 0xFB4F),
]

GROUPS = ["Latin", "Phonetic", "Marks", "Greek", "Cyrillic", "Symbols"]


def load_cmap(path: Path) -> set[int]:
    if path.suffix == ".txt":
        out = set()
        for line in path.read_text().splitlines():
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            tok = s.split()[0]
            if tok.upper().startswith("U+"):
                tok = tok[2:]
            out.add(int(tok, 16))
        return out
    if path.is_dir() or path.suffix == ".ufo":
        import ufoLib2

        ufo = ufoLib2.Font.open(path)
        return {u for g in ufo for u in g.unicodes}
    return set(TTFont(path, lazy=True).getBestCmap() or ())


def find_ref(name: str, style: str, system: bool = False) -> Path | None:
    if not system:
        pinned = REFDIR / PIN_REFS[name].format(style=style)
        if pinned.exists():
            return pinned
    fb = Path(FALLBACK_REFS[name].format(style=style))
    return fb if fb.exists() else None


def fmt_pair(have: set[int], ref: set[int]) -> str:
    if not ref:
        return f"{'—':^17s} "
    hit = len(have & ref)
    pct = 100.0 * hit / len(ref)
    return f"{hit:4d}/{len(ref):<4d} ({pct:5.1f}%)"


def fmt_glyph(cp: int) -> str:
    ch = chr(cp)
    return f"◌{ch}" if unicodedata.category(ch).startswith("M") else ch


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("font", nargs="?", help="Myia Didot .ufo, .otf/.ttf, or cmap.txt")
    ap.add_argument("--style", default="Regular", choices=("Regular", "Italic", "Bold", "BoldItalic"))
    ap.add_argument("--plus", default="", help="Extra characters to include as a what-if preview")
    ap.add_argument("--include-target", action="store_true", help="Include all scripts/coverage.py TARGET sets")
    ap.add_argument("--missing", metavar="BLOCK", help="List missing chars in blocks matching BLOCK (case-insensitive)")
    ap.add_argument("--ref", default="either", choices=("charis", "libertinus", "both", "either"),
                    help="Which reference(s) define 'missing' for --missing (default: either)")
    ap.add_argument("--names", action="store_true", help="Print Unicode names with --missing")
    ap.add_argument("--all-blocks", action="store_true", help="Also count code points outside listed blocks")
    ap.add_argument("--system-refs", action="store_true", help="Use /usr/share/fonts instead of pinned build/refs")
    args = ap.parse_args()

    font_path = Path(args.font) if args.font else ROOT / f"sources/MyiaDidot-{args.style}.ufo"
    myia = load_cmap(font_path)
    if args.include_target:
        import coverage

        for gs in coverage.TARGET:
            myia.update(coverage.unicodes(gs))
    if args.plus:
        myia.update(ord(c) for c in args.plus)

    refs = {}
    for name in ("Charis", "Libertinus"):
        p = find_ref(name, args.style, system=args.system_refs)
        if p is None:
            sys.exit(f"missing reference font for {name} ({args.style})")
        refs[name] = (p, load_cmap(p))

    charis_p, charis = refs["Charis"]
    lib_p, libert = refs["Libertinus"]
    both = charis & libert
    either = charis | libert

    extra_note = ""
    if args.include_target:
        extra_note += " +TARGET"
    if args.plus:
        extra_note += f" +{len(set(args.plus))} preview"
    print(f"Myia:       {font_path} ({len(myia)} encoded{extra_note})")
    print(f"Charis:     {charis_p} ({len(charis)} encoded)")
    print(f"Libertinus: {lib_p} ({len(libert)} encoded)\n")

    if args.missing:
        needle = args.missing.lower()
        ref_map = {"charis": charis, "libertinus": libert, "both": both, "either": either}
        target_ref = ref_map[args.ref]
        matched = [b for b in BLOCKS if needle in b[1].lower() or needle in b[0].lower()]
        if not matched:
            sys.exit(f"no block matching {args.missing!r}")
        for _grp, name, lo, hi in matched:
            miss = sorted(u for u in target_ref if lo <= u <= hi and u not in myia)
            if not miss:
                print(f"{name}: 0 missing (ref={args.ref})")
                continue
            print(f"{name} ({len(miss)} missing, ref={args.ref}):")
            if args.names:
                for u in miss:
                    tag = ("C" if u in charis else ".") + ("L" if u in libert else ".")
                    print(f"  U+{u:05X} [{tag}] {fmt_glyph(u)}  {unicodedata.name(chr(u), '?')}" if u > 0xFFFF
                          else f"  U+{u:04X}  [{tag}] {fmt_glyph(u)}  {unicodedata.name(chr(u), '?')}")
            else:
                print("  " + " ".join(fmt_glyph(u) for u in miss))
        return

    # Group summary table
    hdr = f"{'Group':22s} {'Myia':>5s}  {'vs Charis':>18s}  {'-C':>4s}  {'vs Libertinus':>18s}  {'-L':>4s}  {'-C∩L':>4s}"
    print(hdr)
    print("-" * len(hdr))
    for grp in GROUPS:
        rngs = [(lo, hi) for g, _, lo, hi in BLOCKS if g == grp]
        mg = {u for u in myia if any(lo <= u <= hi for lo, hi in rngs)}
        cg = {u for u in charis if any(lo <= u <= hi for lo, hi in rngs)}
        lg = {u for u in libert if any(lo <= u <= hi for lo, hi in rngs)}
        print(f"{grp:22s} {len(mg):5d}  {fmt_pair(mg, cg):>18s}  {len(cg - mg):4d}  "
              f"{fmt_pair(mg, lg):>18s}  {len(lg - mg):4d}  {len((cg & lg) - mg):4d}")
    print("-" * len(hdr))
    print(f"{'ALL ENCODED':22s} {len(myia):5d}  {fmt_pair(myia, charis):>18s}  {len(charis - myia):4d}  "
          f"{fmt_pair(myia, libert):>18s}  {len(libert - myia):4d}  {len(both - myia):4d}")
    print(f"  (Myia-only vs Charis: {len(myia - charis)}, vs Libertinus: {len(myia - libert)}, "
          f"vs either: {len(myia - either)})\n")

    # Per-block table
    bhdr = f"{'Block':22s} {'Range':11s} {'Myia':>5s}  {'vs Charis':>18s}  {'-C':>4s}  {'vs Libertinus':>18s}  {'-L':>4s}  {'-C∩L':>4s}"
    print(bhdr)
    print("-" * len(bhdr))
    listed = set()
    for _grp, name, lo, hi in BLOCKS:
        mb = {u for u in myia if lo <= u <= hi}
        cb = {u for u in charis if lo <= u <= hi}
        lb = {u for u in libert if lo <= u <= hi}
        listed.update(mb | cb | lb)
        if not (mb or cb or lb):
            continue
        rng = f"{lo:04X}–{hi:04X}"
        print(f"{name:22s} {rng:11s} {len(mb):5d}  {fmt_pair(mb, cb):>18s}  {len(cb - mb):4d}  "
              f"{fmt_pair(mb, lb):>18s}  {len(lb - mb):4d}  {len((cb & lb) - mb):4d}")
    if args.all_blocks:
        mo, co, lo_ = myia - listed, charis - listed, libert - listed
        print("-" * len(bhdr))
        print(f"{'Other blocks':22s} {'(misc)':11s} {len(mo):5d}  {fmt_pair(mo, co):>18s}  {len(co - mo):4d}  "
              f"{fmt_pair(mo, lo_):>18s}  {len(lo_ - mo):4d}  {len((co & lo_) - mo):4d}")


if __name__ == "__main__":
    main()
