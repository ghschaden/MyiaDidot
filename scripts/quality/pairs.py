"""pairs.py STYLE [--pairs "..."] [--corpus] [--out FILE]: Latin pair spacing
by the one measure (docs/claude/spacing.md, "One measure for Latin kerning").

Each pair is measured by italic_kerning.Built.share (white as set with kerning
on, over the pair's case-matched plain rhythm: n n, H H, H n, n H) against the
five references of STYLE (Bodoni Moda, Libre Bodoni, EB Garamond, Libertinus,
Charis). Pairs with fewer than MIN_ROWS facing rows (e.g. ’ s) fall back to
Built.clearance (nearest ink-to-ink distance over the rhythm's).

Verdict (spacing.md step 4): outside the range of at least three references
AND both Libertinus and Charis lie on the references' side of Myia.

Also prints the "Spacing or pair" per-letter table (spacing.md): a letter
whose partners of one case on one side are off the same way in at least 2/3
of cases (six at least) signals a sidebearing adjustment rather than pairs.
"""

import argparse
import collections
import itertools
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import italic_kerning as K  # noqa: E402
from common import MYIA, TEXTS  # noqa: E402

DEFAULT_CORPUS_DIR = ROOT / "build" / "udhr"


def corpus_pairs(top=300):
    """Top frequent Latin-letter pairs from the built-in corpus + textpages."""
    corpus = " ".join(TEXTS.values()) + " " + (ROOT / "proofs" / "textpages.tex").read_text(encoding="utf-8")
    big = collections.Counter()
    for w in corpus.split():
        w = "".join(c for c in w if c.isalpha() and unicodedata.name(c, "").startswith("LATIN"))
        for a, b in itertools.pairwise(w):
            big[a + b] += 1
    return [p for p, _ in big.most_common(top)]


def language_pairs(cache=DEFAULT_CORPUS_DIR):
    """{language code: Counter of its pairs of neighbouring characters}: the
    Declaration of Human Rights in the languages of udhr_book.py that are
    written in Latin letters (missing texts are fetched into cache)."""
    from udhr_book import LANGS, NS, fetch

    out = {}
    for code, _babel, _name in LANGS:
        root = ET.parse(fetch(code, cache)).getroot()
        text = " ".join(p.text for p in root.iter(f"{NS}para") if p.text)
        letters = [c for c in text if c.isalpha()]
        if 2 * sum(unicodedata.name(c, "").startswith("LATIN") for c in letters) > len(letters):
            out[code] = collections.Counter(a + b for w in text.split() for a, b in itertools.pairwise(w))
    return out


def frequent_pairs(cache=DEFAULT_CORPUS_DIR, per_lang=80):
    """The most frequent pairs of each of those languages."""
    return sorted({p for count in language_pairs(cache).values() for p, _ in count.most_common(per_lang)})


def default_pairs(style):
    """The upright's kerned Latin pairs plus the 300 most frequent corpus pairs."""
    base_style = K.UPRIGHT.get(style, style)
    upright = ufoLib2.Font.open(ROOT / "sources" / f"MyiaDidot-{base_style}.ufo")
    return sorted(set(K.latin_pairs(upright)) | set(corpus_pairs(300)))


def measure_pairs(style, pair_list, otf=None):
    """Measure every pair in pair_list by Built.share (fallback Built.clearance).

    Returns list of dicts with keys:
      pair, measure ('share'|'clear'), myia, low, high, median, n_refs,
      off (signed distance past range, 0 if inside), cl_agree (bool),
      suggest_kern (int or None: target kerning to reach nearer edge).
    """
    otf_path = Path(otf) if otf else Path(MYIA.format(style))
    myia = K.Built(str(otf_path))
    refs = [K.Built(str(p)) for p in K.references(style)]
    rows = []
    for pair in pair_list:
        if len(pair) != 2:
            continue
        s = myia.share(pair)
        kind = "share"
        if s is not None:
            got = {f.name: x for f in refs if (x := f.share(pair)) is not None}
        else:
            s = myia.clearance(pair)
            kind = "clear"
            if s is None:
                continue
            got = {f.name: x for f in refs if (x := f.clearance(pair)) is not None}
        if len(got) < 3:
            continue
        vals = list(got.values())
        lo, hi, med = min(vals), max(vals), statistics.median(vals)
        off = s - hi if s > hi else s - lo if s < lo else 0.0
        cl = bool(off) and K.cl_agrees(s, got, off)
        suggest = None
        if off and kind == "share":
            edge = hi if off > 0 else lo
            cases = K.Built.pair_cases(pair)
            rhy = myia.rhythm_white(cases)
            w0 = myia.pair_white(pair, kern=False)
            if rhy and w0 is not None:
                v = round(edge * rhy - w0)
                suggest = 0 if abs(v) < K.DROP else v
        rows.append({
            "pair": pair,
            "measure": kind,
            "myia": s,
            "low": lo,
            "high": hi,
            "median": med,
            "n_refs": len(got),
            "off": off,
            "cl_agree": cl,
            "suggest_kern": suggest,
            "rhythm": myia.rhythm_white(K.Built.pair_cases(pair)) if kind == "share" else None,
        })
    return rows


def spacing_or_pair(rows, min_partners=6, ratio=2 / 3):
    """Per-letter 'spacing or pair' table (docs/claude/spacing.md).

    Groups pairs by (letter, side, partner_case):
      side='right' (letter is left char, tests its right sidebearing)
      side='left'  (letter is right char, tests its left sidebearing)
    Flags a row when n >= min_partners and at least ratio (2/3) are off the same way.
    """
    buckets = collections.defaultdict(list)
    for r in rows:
        if r["measure"] != "share":
            continue
        a, b = r["pair"]
        ca, cb = K.Built.pair_cases(r["pair"])
        buckets[(a, "right", cb)].append(r)
        buckets[(b, "left", ca)].append(r)
    table = []
    for (ch, side, pcase), items in sorted(buckets.items()):
        n = len(items)
        tight = sum(1 for r in items if r["off"] < 0)
        loose = sum(1 for r in items if r["off"] > 0)
        offs = [r["off"] for r in items]
        med_off = statistics.median(offs)
        flagged = n >= min_partners and (tight >= n * ratio or loose >= n * ratio)
        # positive delta = widen sidebearing (when off < 0, pair is too tight)
        rhy = next((r["rhythm"] for r in items if r["rhythm"]), None)
        delta = round(-med_off * rhy) if (flagged and rhy) else 0
        if flagged or (n >= 4 and max(tight, loose) >= 3):
            table.append({
                "letter": ch,
                "side": side,
                "partner_case": pcase,
                "n": n,
                "tight": tight,
                "loose": loose,
                "median_off": med_off,
                "delta": delta,
                "flagged": flagged,
            })
    table.sort(key=lambda t: (not t["flagged"], -max(t["tight"], t["loose"]) / t["n"], -t["n"], t["letter"]))
    return table


def format_report(style, rows, sop):
    share_rows = [r for r in rows if r["measure"] == "share"]
    clear_rows = [r for r in rows if r["measure"] == "clear"]
    outside_all = sorted((r for r in rows if r["off"]), key=lambda r: r["off"])
    actionable = [r for r in outside_all if r["cl_agree"]]
    spread = statistics.pstdev([r["myia"] - r["median"] for r in share_rows]) if share_rows else 0.0

    lines = [
        (
            f"{style}: {len(rows)} pairs ({len(share_rows)} share, {len(clear_rows)} clearance); "
            f"Myia share minus references' median: sd {spread:.3f}"
        ),
        (
            f"  outside references' range: {len(outside_all)} "
            f"({len(actionable)} with Libertinus+Charis agreement): "
            + " ".join(r["pair"] for r in actionable)
        ),
    ]
    tightest = [r for r in outside_all if r["off"] < 0][:15]
    loosest = [r for r in reversed(outside_all) if r["off"] > 0][:15]
    if tightest:
        lines.append("  tightest outside range: " + "  ".join(
            f"{r['pair']} {r['off']:+.3f}{'*' if r['cl_agree'] else ''}" for r in tightest))
    if loosest:
        lines.append("  loosest outside range:  " + "  ".join(
            f"{r['pair']} {r['off']:+.3f}{'*' if r['cl_agree'] else ''}" for r in loosest))
    if actionable:
        lines.append("\nActionable pairs (outside range + Libertinus & Charis agree):")
        lines.append(f"  {'pair':5} {'meas':5} {'myia':>6} {'refs':>13} {'off':>7} {'kern->':>7}")
        for r in actionable:
            sk = "" if r["suggest_kern"] is None else f"{r['suggest_kern']:+d}"
            lines.append(f"  {r['pair']:5} {r['measure']:5} {r['myia']:6.3f} "
                         f"{r['low']:6.3f}..{r['high']:<6.3f} {r['off']:+7.3f} {sk:>7}")
    if sop:
        lines.append("\nSpacing or pair (letter, side, partner case; [SPACING] = >=6 and >=2/3 off same way):")
        lines.append(f"  {'ch':3} {'side':6} {'partners':8} {'n':>3} {'tight':>5} {'loose':>5} {'med_off':>8} {'sb_delta':>8}")
        for t in sop:
            tag = " [SPACING]" if t["flagged"] else ""
            d = f"{t['delta']:+d}" if t["flagged"] else "-"
            lines.append(f"  {t['letter']:3} {t['side']:6} {t['partner_case']:8} "
                         f"{t['n']:3d} {t['tight']:5d} {t['loose']:5d} {t['median_off']:+8.3f} {d:>8}{tag}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("style", choices=K.ALL_STYLES)
    ap.add_argument("--pairs", help="space-separated extra or explicit pairs to measure")
    ap.add_argument("--only", action="store_true", help="measure ONLY --pairs (not default set)")
    ap.add_argument("--corpus", action="store_true", help="include the frequent pairs of the UDHR's languages in Latin letters")
    ap.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS_DIR)
    ap.add_argument("--otf", help="override Myia OTF path")
    ap.add_argument("--out", help="write report to FILE")
    a = ap.parse_args()

    plist = [] if a.only else default_pairs(a.style)
    if a.corpus:
        plist = sorted(set(plist) | set(frequent_pairs(a.corpus_dir)))
    if a.pairs:
        plist = sorted(set(plist) | set(a.pairs.split()))

    rows = measure_pairs(a.style, plist, otf=a.otf)
    sop = spacing_or_pair(rows)
    text = format_report(a.style, rows, sop)
    print(text, end="")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
