# Quality principles (learned the hard way)

Moved from CLAUDE.md (its ground rules apply).

- Build a derived glyph from its base in the same style, after that base is
  final; order generator stages so bases come first, and know what is
  already transformed (the italic ɗ from the Regular's d; italic small caps
  derived before the italic small caps existed; kept glyphs weighted twice).
  (Enforced in the Regular: derive.py records a fingerprint of every glyph a
  recipe read, lib `org.myiadidot.builtFrom`; tests/test_built_from.py fails
  when one changed since: rebuild, or look and `scripts/built_from.py UFO
  GLYPH --accept`.)
- Never embolden or weight a combined shape whole: junctions thicken unlike
  the base (Ⱦ's stem eaten, ɬ's ring closed). Process the base and the
  added piece apart (the piece at the weight of its scale), then join.
  (Enforced: the generators record the derived letters they leave whole, and
  why, in lib `org.myiadidot.emboldenedWhole`; tests/test_emboldened.py holds
  them to `emboldened-whole-STYLE.txt`; `update_test_data.py --emboldened`.)
- One source of truth per decision: where two settings must agree
  (composites and anchors/GPOS), generate one from the other. (Enforced:
  the Regular's generated parts are as their scripts make them now,
  tests/test_generated_current.py reruns derive, smallcaps, adjust_accents,
  stacking and space_figures on a copy.)
- Generated styles change only through their generators (enforced: `make
  reproduce` in the pre-commit hook).
- Check glyphs against each other, not only one by one: against their base
  (derived.py), their kind (strokes.py: n/o, H/O, h.sc/o.sc) and their
  other encoding (NFC/NFD), and styles against the Regular (enforced:
  glyphs, code points, categories, kerning groups, anchors,
  tests/test_styles_agree.py, `styles-agree-STYLE.txt`). Per-glyph lint
  passed every one of today's faults. Weight belongs to the context: old-style figures to the
  lowercase, lining to the capitals.
- Reference fonts are a range, not a target, and calibrated: ask whether
  Greek sets as Myia's own Latin does, not as Garamond does (greek_pairs.py
  shifts by the style's Latin offset). Charis and Libertinus agreeing
  against Myia: fix it. (Enforced where the references are installed:
  tests/test_greek_pairs.py, `greek-pairs*.txt`, a listed pair may not get
  further off; `update_test_data.py --greek`.) Not for Cyrillic, where
  Charis and Libertinus are the outliers and Old Standard, Kryukov's own
  Didot Cyrillic, sides with Myia: there no frequent pair may fall outside
  all four references' range (tests/test_cyrillic_pairs.py,
  `cyrillic-pairs*.txt`, `update_test_data.py --cyrillic`).
- After a change that should touch only some glyphs, scripts or pairs,
  sweep for side effects: `make diffenator` (diffenator2's word lists over
  every script, against `VISUAL_REF`) writes
  `build/visual/diffenator-summary.txt` (tables, changed glyphs, words per
  script, the pairs behind them in units). Hand it to the font-measure
  agent with what the change was meant to do; it reports what falls
  outside. Its pairs are a sample of its word lists, not every pair.
- Read `make regress` before accepting a new baseline: one composition rule
  once changed 1098 strings where a few were meant. (Enforced:
  `update_test_data.py --golden/--digest` writes a complete JSON report of
  the strings that differ from HEAD; changed shaping needs that report's
  digest via `--accept-report`. `--expect-changes N` only checks the count.)
- Metadata fails silently: glyph categories (enforced: combining marks are
  marks, tests/test_recipes.py), glyph order, lookup order (enforced: the
  compiled lookup order per style, `lookups*.txt`, tests/test_lookups.py;
  read the diff, then `update_test_data.py --lookups`). Code points look
  alike (enforced: recipes make target characters or their case pairs;
  glyph names and code points agree, tests/test_ufo.py; U+A780 was typed
  for U+A7AD).
- Geometry operations need verifying: Skia's union fails on coinciding
  curves (check the result row by row), differences leave slivers (filter
  by area), transformations leave fractions (round to whole units).
- Do not copy single glyphs between UFOs: aliases keep stale widths,
  composites point at other versions. Regenerate whole styles. (Enforced:
  aliases are as wide as their glyph, tests/test_built_from.py,
  `alias-widths*.txt`.)
- The tools find candidates; the designer's eye decides. Make review sheets
  (`make strokes`, `make proof`), and put designed exceptions (ξ, 7) on the
  known lists rather than "fixing" them. Record the acceptance of
  a glyph with `scripts/accepted.py UFO GLYPH --date --review DOC` (lib
  `org.myiadidot.accepted`, with the glyph's fingerprint): it freezes
  nothing, the generators carry it over (style_write.write, smallcaps.py),
  and tests/test_accepted.py fails when the glyph changes after: look
  again, accept anew. In the Italic the draft flags mean "made anew by the
  generator"; clearing one freezes the glyph (make_italic.reviewed), so do
  not clear them to record acceptance. `accepted.py UFO --drafts` lists the
  drafts not yet accepted.

- A straight stem is one thickness from top to bottom and never steps in
  where it meets its serif (the designer, 2026-11-10, on the Bold Italic
  ᴅ: "not in D, not ever"; B D T and every letter with such a stem). A
  bracket may only widen the stem. Wherever a letter is brought to weight
  the stem's edge moves and the bracket's nodes stay (derive.embolden,
  enlarge, small_cap_stems, the strokes): so the generated styles' last
  finishing pass redraws every such join as one fillet
  (`scripts/stem_joins.py`, sc_feet.fillets); a glyph kept as drawn is
  mended where it is drawn. `scripts/quality/stem_retreats.py UFO`
  lists them; tests/test_stem_joins.py holds all four styles to none.
  Nor does it kink or drift on its way into a join (the designer,
  2026-12-03, on the Bold Italic's p and w.sc, mended by hand):
  `scripts/stem_lines.py` finds a knee (a corner over 2 degrees between
  the edge and its serif's flat, a line under 16 counted with the
  bracket), an offset (two near-parallel lines of one edge, one beyond
  the other across a crotch or a bar, 1.5 to 12 units out of line; in a
  generated style only where its source, the Regular for the Bold and
  Italic, the Italic for the Bold Italic, is more nearly in line by 1.5)
  and a bend (a stem's edge run on by curves within 12 degrees, their end
  within 6 of the line, over 60 units, drifting more than 4 off it:
  candidates for the eye, as p's left edge 14 off from 620 to 790).
  `scripts/quality/stem_lines.py UFO --sheet` lists and rings them;
  tests/test_stem_lines.py holds each style to its list
  (tests/data/stem-lines*.txt, 2026-12-03: Regular 39, Italic 469, Bold
  80, Bold Italic 508), which only shrinks.
- A bowl's inside between two flats (D Ь Ы Ъ Б, their small caps) is
  two curves: level out of the flats, upright through its widest point
  (the designer, 2026-11-10: "the insides of curves, e.g. in D, are not
  good"; the small-cap D's ran into a tight shoulder, straight down to a
  corner, and out in a diagonal). The italic small caps are FontForge's
  drafts and the Bold Italic's their strokes: neither draws a counter,
  and a refit within a tolerance keeps the fault. `scripts/bowl_counters.py`
  redoes them, the last finishing pass of the Italic and Bold Italic;
  drawn glyphs by name; a bowl's outside too, but only where it is
  broken (a corner between two curves, a curve bending back). Д's kind (a counter 15 units and more from any
  two curves) it leaves and names.
- A base letter kept as drawn stands in the generator's stages as the
  generated one would at that stage: uncut where the others are uncut,
  known as carrying its weight (make_italic's `origin`, the kept glyphs
  around `respace`; 2026-11-10: the first drawn bases came with 30
  derived letters cut twice). After marking a base drawn, sweep
  (`scripts/redraw_sweep.py`).
