"""Set kerning pairs from a table of absolute values (docs/claude/spacing.md, point 6).

    python scripts/kern_set.py UFO TABLE [--dry-run] [--no-clear]
    python scripts/kern_set.py UFO --set "W o -60" --set "W a -20" [--dry-run]

Each line in TABLE is:
    LEFT RIGHT VALUE [exception]

Rules (docs/claude/spacing.md, "Kerning groups", points 2, 5, 6):
- Every entry is an absolute value (increments are never applied to resolved values).
- Each glyph resolves to its kerning group key (public.kern1.* / public.kern2.*),
  or stays a glyph name if ungrouped (or if `exception` is explicitly marked).
- Two lines resolving to the same key pair with different values refuse the whole
  round (prevents compounding on shared keys like W o / W e / W c).
- A glyph that is not its group's model is flagged; with `exception`, it writes a
  glyph-level exception and refuses values tighter than its group pair unless
  `--allow-tighter` is given.
- Accented right-side groups (public.kern2.agrave following public.kern2.a;
  public.kern2.egrave following public.kern2.c) shift by the same delta as their
  base group (unless explicitly set in the same round) and are never left tighter
  than the base group.
- kern_clear.undo() runs before applying edits, and kern_clear.clear() runs
  afterwards (unless --no-clear).
"""

import argparse
import sys
from pathlib import Path

import ufoLib2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import italic_kerning as K  # noqa: E402
import kern_clear  # noqa: E402

ACCENT_GROUPS = (
    ("public.kern2.a", "public.kern2.agrave"),
    ("public.kern2.c", "public.kern2.egrave"),
)


def group_maps(font):
    m1, m2 = {}, {}
    for gname, members in font.groups.items():
        if gname.startswith("public.kern1."):
            for m in members:
                m1[m] = gname
        elif gname.startswith("public.kern2."):
            for m in members:
                m2[m] = gname
    return m1, m2


def parse_lines(lines):
    """Parse table lines -> [(left, right, int_value, is_exception)]."""
    out = []
    for lineno, raw in enumerate(lines, 1):
        body = raw.split("#", 1)[0].strip()
        if not body:
            continue
        parts = body.split()
        if len(parts) not in (3, 4):
            raise ValueError(f"line {lineno}: expected 'LEFT RIGHT VALUE [exception]', got {raw!r}")
        left, right, val_s = parts[:3]
        exc = False
        if len(parts) == 4:
            if parts[3] != "exception":
                raise ValueError(f"line {lineno}: 4th token must be 'exception', got {parts[3]!r}")
            exc = True
        try:
            val = int(val_s)
        except ValueError as err:
            raise ValueError(f"line {lineno}: non-integer value {val_s!r}") from err
        out.append((left, right, val, exc))
    return out


def resolve_round(font, entries, allow_tighter=False):
    """Validate and resolve a round of (left, right, value, is_exception) entries.

    Returns (resolved_dict {(k1, k2): val}, notes [str]).
    Raises ValueError on unknown glyphs/keys, duplicate conflicting keys,
    or tighter-than-group exceptions (unless allow_tighter=True).
    """
    m1, m2 = group_maps(font)
    resolved = {}
    sources = {}
    notes = []

    for left, right, val, exc in entries:
        for side, tok in ((1, left), (2, right)):
            if tok.startswith(f"public.kern{side}."):
                if tok not in font.groups:
                    raise ValueError(f"unknown kerning group {tok!r}")
            elif tok not in font:
                raise ValueError(f"unknown glyph {tok!r}")

        g1 = left if left.startswith("public.kern1.") else m1.get(left)
        g2 = right if right.startswith("public.kern2.") else m2.get(right)
        model1 = K.representative(font, g1) if g1 else left
        model2 = K.representative(font, g2) if g2 else right

        non_model_l = (not left.startswith("public.kern1.")) and g1 is not None and left != model1
        non_model_r = (not right.startswith("public.kern2.")) and g2 is not None and right != model2

        if exc:
            k1 = left if non_model_l else (g1 or left)
            k2 = right if non_model_r else (g2 or right)
            if not (non_model_l or non_model_r):
                notes.append(f"note: {left} {right} marked exception, but both are models/ungrouped -> ({k1}, {k2})")
            else:
                notes.append(f"exception: {left} {right} -> ({k1}, {k2}) = {val}")
            # check point 2: exception never tighter than its group pair
            parent_key = (g1 or left, g2 or right)
            if not allow_tighter and parent_key != (k1, k2):
                parent_val = resolved.get(parent_key, font.kerning.get(parent_key, 0))
                if val < parent_val:
                    raise ValueError(
                        f"exception ({k1}, {k2}) = {val} is tighter than group pair {parent_key} = {parent_val} "
                        "(spacing.md point 2; pass --allow-tighter to override)"
                    )
        else:
            k1 = g1 or left
            k2 = g2 or right
            if non_model_l or non_model_r:
                notes.append(
                    f"non-model: {left} {right} resolved to group key ({k1}, {k2}) "
                    f"(models: {model1}, {model2})"
                )

        key = (k1, k2)
        if key in resolved and resolved[key] != val:
            raise ValueError(
                f"conflicting values for key {key}: {sources[key]} set {resolved[key]}, "
                f"but '{left} {right}' asks {val}"
            )
        resolved[key] = val
        sources[key] = f"{left} {right}"

    return resolved, notes


def apply_round(font, entries, run_clear=True, allow_tighter=False):
    """Apply a round of kerning edits to font in-place.

    Returns (changes [str], notes [str]).
    """
    kern_clear.undo(font)
    resolved, notes = resolve_round(font, entries, allow_tighter=allow_tighter)
    changes = []
    old_vals = {key: font.kerning.get(key, 0) for key in resolved}

    for key, val in resolved.items():
        old = old_vals[key]
        if val == 0 and not font.info.italicAngle:
            font.kerning.pop(key, None)
        else:
            font.kerning[key] = val
        changes.append(f"set {key[0]} {key[1]}: {old} -> {val}")

    # spacing.md point 5: accented right groups follow base group by same delta,
    # and are never tighter than their base group.
    for base_g, acc_g in ACCENT_GROUPS:
        for (k1, k2), new_base in resolved.items():
            if k2 != base_g:
                continue
            acc_key = (k1, acc_g)
            delta = new_base - old_vals[(k1, k2)]
            if acc_key in resolved:
                # explicitly set in this round: still enforce the invariant
                if resolved[acc_key] < new_base:
                    raise ValueError(
                        f"accented group {acc_key} = {resolved[acc_key]} is tighter than "
                        f"base {(k1, base_g)} = {new_base} (spacing.md point 5)"
                    )
                continue
            if acc_key in font.kerning:
                old_acc = font.kerning[acc_key]
                new_acc = max(old_acc + delta, new_base)
                if new_acc == 0 and not font.info.italicAngle:
                    font.kerning.pop(acc_key, None)
                else:
                    font.kerning[acc_key] = new_acc
                changes.append(f"accent-follow {acc_key[0]} {acc_key[1]}: {old_acc} -> {new_acc}")
            elif new_base < 0:
                # base is negative and accented pair absent -> keep at 0 (>= new_base)
                pass

    if run_clear:
        clear_log = []
        kern_clear.clear(font, clear_log)
        if clear_log:
            notes.append(f"kern_clear: {len(clear_log)} adjustments")
    return changes, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ufo", help="target UFO path")
    ap.add_argument("table", nargs="?", help="table file ('-' for stdin); omit if using --set")
    ap.add_argument("--set", dest="sets", action="append", default=[],
                    help="inline entry 'LEFT RIGHT VALUE [exception]' (repeatable)")
    ap.add_argument("--dry-run", action="store_true", help="validate and print changes without saving")
    ap.add_argument("--no-clear", action="store_true", help="skip kern_clear.clear() after editing")
    ap.add_argument("--allow-tighter", action="store_true", help="permit tighter-than-group exceptions")
    a = ap.parse_args()

    raw_lines = []
    if a.table:
        raw_lines.extend(sys.stdin.read().splitlines() if a.table == "-"
                         else Path(a.table).read_text(encoding="utf-8").splitlines())
    raw_lines.extend(a.sets)
    if not raw_lines:
        ap.error("provide a TABLE file or at least one --set entry")

    entries = parse_lines(raw_lines)
    font = ufoLib2.Font.open(a.ufo)
    try:
        changes, notes = apply_round(font, entries, run_clear=not a.no_clear,
                                     allow_tighter=a.allow_tighter)
    except ValueError as err:
        print(f"kern_set: refused: {err}", file=sys.stderr)
        return 1

    for line in notes:
        print(line)
    for line in changes:
        print(line)
    if not a.dry_run:
        font.save()
        print(f"saved {a.ufo}")
    else:
        print("(dry run: UFO not modified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
