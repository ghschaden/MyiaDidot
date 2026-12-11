"""corpus_audit.py STYLE [--corpus-dir DIR] [--top-per-lang N] [--out FILE]:
Connect Astra's 15-language occurrence corpus (UD r2.17 inventories) to Fable's
one optical measure (italic_kerning.Built.share + Built.clearance, against the
five references of STYLE; docs/claude/spacing.md).

Cross-language ranking never pools raw counts (treebank sizes differ): each
pair is scored by the sum of its per-language occurrence shares across all
languages where it appears, then ranked by frequency × optical deviation
(|off| * sum_of_shares) so real-world high-frequency defects surface first.
"""

import argparse
import collections
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "quality"))
import italic_kerning as K  # noqa: E402
from pairs import DEFAULT_CORPUS_DIR, measure_pairs, spacing_or_pair  # noqa: E402

ASTRA_NOTED = ("Ko", "We", "he")
NON_LATIN_LANGS = {"el", "el-polytonic", "ru", "sr-Cyrl"}


def _is_latin_or_punct(pair):
    if len(pair) != 2:
        return False
    for c in pair:
        cat = unicodedata.category(c)
        if cat[0] in ("C", "Z"):
            return False
        script = unicodedata.name(c, "?").split()[0]
        if script in ("GREEK", "CYRILLIC", "COPTIC", "HEBREW", "ARABIC", "ARMENIAN"):
            return False
    # Require at least one letter or digit (exclude pure punctuation-punctuation)
    return any(unicodedata.category(c)[0] in ("L", "N") for c in pair)


def load_corpus_shares(corpus_dir=DEFAULT_CORPUS_DIR, top_per_lang=150):
    """Load per-language occurrence shares from Astra's *.characters.json files.

    Returns {pair: {"share_sum": float, "max_share": float, "langs": {lang: share},
                    "raw_total": int, "top_lang": str, "examples": [str]}}.
    """
    if not corpus_dir.exists():
        raise FileNotFoundError(f"Astra corpus inventories not found at {corpus_dir}")
    stats = collections.defaultdict(lambda: {
        "share_sum": 0.0,
        "max_share": 0.0,
        "langs": {},
        "raw_total": 0,
        "top_lang": "",
        "examples": [],
    })
    langs_loaded = []
    for path in sorted(corpus_dir.glob("*.characters.json")):
        lang = path.stem.split(".")[0]
        if lang in NON_LATIN_LANGS:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        total = sum(r.get("count", 0) for r in data)
        if not total:
            continue
        langs_loaded.append(lang)
        taken = 0
        for row in data:
            p = row.get("pair", "")
            if not _is_latin_or_punct(p):
                continue
            cnt = row.get("count", 0)
            sh = cnt / total
            st = stats[p]
            st["share_sum"] += sh
            st["langs"][lang] = sh
            st["raw_total"] += cnt
            if sh > st["max_share"]:
                st["max_share"] = sh
                st["top_lang"] = lang
                st["examples"] = row.get("examples", [])[:2]
            taken += 1
            if taken >= top_per_lang:
                break
    return dict(stats), langs_loaded


def run_audit(style, corpus_dir=DEFAULT_CORPUS_DIR, top_per_lang=150, otf=None):
    stats, langs = load_corpus_shares(corpus_dir, top_per_lang=top_per_lang)
    pair_list = sorted(set(stats) | set(ASTRA_NOTED))
    rows = measure_pairs(style, pair_list, otf=otf)
    for r in rows:
        st = stats.get(r["pair"], {})
        r["share_sum"] = st.get("share_sum", 0.0)
        r["n_langs"] = len(st.get("langs", {}))
        r["top_lang"] = st.get("top_lang", "-")
        r["impact"] = abs(r["off"]) * r["share_sum"]
    sop = spacing_or_pair(rows)
    return rows, sop, langs


def format_audit(style, rows, sop, langs, limit=40):
    actionable = [r for r in rows if r["off"] and r["cl_agree"]]
    by_impact = sorted(actionable, key=lambda r: (-r["impact"], -abs(r["off"])))
    by_off = sorted(actionable, key=lambda r: r["off"])
    noted = {r["pair"]: r for r in rows if r["pair"] in ASTRA_NOTED}

    lines = [
        f"=== Corpus × Share Kerning Audit: {style} ===",
        f"Languages ({len(langs)}): {' '.join(langs)}",
        (
            f"Measured: {len(rows)} pairs ({sum(r['measure'] == 'share' for r in rows)} share, "
            f"{sum(r['measure'] == 'clear' for r in rows)} clearance); "
            f"outside range with C+L agreement: {len(actionable)}"
        ),
        "",
        "Astra Session 01/02 noted pairs (current built OTF):",
        f"  {'pair':5} {'meas':5} {'myia':>6} {'refs':>13} {'off':>7} {'kern->':>7} {'share_sum':>9}",
    ]
    for p in ASTRA_NOTED:
        if p in noted:
            r = noted[p]
            sk = "" if r["suggest_kern"] is None else f"{r['suggest_kern']:+d}"
            lines.append(f"  {p:5} {r['measure']:5} {r['myia']:6.3f} "
                         f"{r['low']:6.3f}..{r['high']:<6.3f} {r['off']:+7.3f} {sk:>7} {r['share_sum']:9.4f}")
        else:
            lines.append(f"  {p:5} (unmeasured)")

    lines.append(f"\nTop {min(limit, len(by_impact))} actionable pairs by frequency × deviation (impact):")
    lines.append(f"  {'pair':5} {'meas':5} {'langs':>5} {'top':>4} {'share%':>7} "
                 f"{'myia':>6} {'refs':>13} {'off':>7} {'kern->':>7} {'impact':>8}")
    for r in by_impact[:limit]:
        sk = "" if r["suggest_kern"] is None else f"{r['suggest_kern']:+d}"
        lines.append(
            f"  {r['pair']:5} {r['measure']:5} {r['n_langs']:5d} {r['top_lang']:>4} "
            f"{100 * r['share_sum']:6.2f}% {r['myia']:6.3f} "
            f"{r['low']:6.3f}..{r['high']:<6.3f} {r['off']:+7.3f} {sk:>7} {1000 * r['impact']:8.3f}"
        )

    lines.append("\nWorst 15 actionable pairs by raw deviation (off):")
    for r in by_off[:15]:
        sk = "" if r["suggest_kern"] is None else f"{r['suggest_kern']:+d}"
        lines.append(f"  {r['pair']:5} {r['measure']:5} {r['off']:+7.3f} (kern-> {sk:>4}, "
                     f"langs={r['n_langs']}, top={r['top_lang']}, share={100 * r['share_sum']:.2f}%)")

    if sop:
        lines.append("\nSpacing or pair on corpus pairs ([SPACING] = >=6 and >=2/3 off same way):")
        lines.append(f"  {'ch':3} {'side':6} {'partners':8} {'n':>3} {'tight':>5} {'loose':>5} {'med_off':>8} {'sb_delta':>8}")
        for t in sop[:25]:
            tag = " [SPACING]" if t["flagged"] else ""
            d = f"{t['delta']:+d}" if t["flagged"] else "-"
            lines.append(f"  {t['letter']:3} {t['side']:6} {t['partner_case']:8} "
                         f"{t['n']:3d} {t['tight']:5d} {t['loose']:5d} {t['median_off']:+8.3f} {d:>8}{tag}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("style", choices=K.ALL_STYLES)
    ap.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS_DIR)
    ap.add_argument("--top-per-lang", type=int, default=150)
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--otf", help="override Myia OTF path")
    ap.add_argument("--out", help="write report to FILE")
    a = ap.parse_args()

    rows, sop, langs = run_audit(a.style, corpus_dir=a.corpus_dir,
                                 top_per_lang=a.top_per_lang, otf=a.otf)
    text = format_audit(a.style, rows, sop, langs, limit=a.limit)
    print(text, end="")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
