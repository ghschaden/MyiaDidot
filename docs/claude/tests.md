# Tests are the safety net

Moved from CLAUDE.md (its ground rules apply).

- `make test` runs on every commit via the pre-commit hook
  (`make setup` installs it) and in GitHub Actions. With `make reproduce`, allow several minutes for validation. Tests run
  against the exact staged tree in a private workspace.
  The checks run detached, once per state of the tree: if a commit times
  out anyway, run the same commit again; it waits for the run in progress
  or takes its result (a failure too, without rerunning; `MYIA_RECHECK=1`
  forces a new run). Results and logs: `.git/myia-checks/`.
- The hook's `make reproduce` makes again only the styles without a
  proof (`scripts/stale.py unproven`, `check_reproducible.py STYLE ...`;
  none: skipped), 2026-11-21. A style has one when a plain `make generate`
  made it and nothing it read or wrote has changed since: each style's proof in
  `build/stale/stamp.json` is a digest of its inputs (its source UFO, all
  of scripts/, the Makefile's variables and the rules that make the styles
  (`stale.makefile_part`; its other targets are not read, 2026-12-25), pyproject.toml, uv.lock, .python-version, the
  toolchain with FontForge) and of the UFO it wrote (accepted.py's review
  marks left out). The inputs are recorded when the run begins (`stale.py
  begin`; the Bold Italic's once the Italic is written) and compared at its
  end: one edited meanwhile gives no proof, and the hook makes that style
  again (2026-12-25; `make reproduce` likewise). No proof after `KEEP_DRAFTS` or a `MYIA_*` switch that
  is not one that only steers; after `STYLES=` the styles not made keep
  their proofs, which hold while scripts/ and their source are unchanged
  (a hand fix in the Italic: the Bold Italic alone is made again; a
  generator change: all three). Given up: the check that two runs
  agree (the designer's decision, 2026-11-21). `FULL_REPRODUCE=1 git
  commit ...` runs `make reproduce` regardless.
- After a change to the Regular, `make check-regular` first (a minute or
  two): its generated parts made again (scripts/regular_steps.py: the
  STEPS of tests/test_generated_current.py, then nfd_compose.py, on a copy
  in build/regular-steps/ whose differing files are written back only when
  all passed: a failed or stopped run leaves the Regular as it was) and the
  tests but the generated styles' own. `make test`, `make check-regular`
  and the hook list the 30 slowest tests at the end of their output. Only then `make generate`, and
  after reviewing the baselines commit: the hook runs `make test` and
  `make reproduce` on the staged tree, so they need not be run by hand
  as well (2026-11-14: a batch took six 25-minute rounds, five of them
  failing on what the Regular alone showed).
  Where the steps leave the Regular as it was, `check-regular` leaves out
  `test_regular_generated_parts_current`, which would run the same steps on
  the same files again (`build/regular-steps-current`; every other run has it).
- `make generate` works in a copy too (`scripts/generate_copy.py`,
  2026-12-25): the four UFOs are copied to `build/generate/`, the generators
  read and write there (`--out`), and the styles made and the drafts store
  are written back at the end. A failed or stopped run leaves `sources/` as
  it was. If a UFO to be replaced was edited meanwhile, nothing is written
  back and the edit stays.
- The hook runs pytest without `-x`: a failing commit lists every
  failure, so one round of baselines takes them all. The hook's cache key
  (`rerun_plan.py tree-key`, 2026-12-04) hashes only test-relevant paths
  (`sources/`, `tests/`, `scripts/`, `skills/`, `tools/git-hooks/`, build
  files, `OFL.txt`, `FONTLOG.txt` existence, and the path list under
  `docs/` and `proofs/`), so editing `FONTLOG.txt`, `TODO.md` or existing
  docs after a pass reuses the cached pass. A commit whose tree
  differs from one the hook already checked (same HEAD, same toolchain)
  only under `tests/data/`, standalone test modules, `docs/`/`proofs/` paths
  (which select `tests/test_accepted.py`), or non-test prose runs just what
  that diff can change (`tools/git-hooks/rerun_plan.py`, T11, T11b); a data
  file no module names, deleting `FONTLOG.txt`, a shared test helper, or
  `MYIA_RECHECK=1` runs everything.
- A passing `check_reproducible.py` in the hook (or `make reproduce`) records
  the proven styles into `build/stale/stamp.json` (`stale.py record-proof`,
  2026-12-04), so subsequent commits on unchanged inputs skip re-proving them.
- The proof that lets the hook skip `make reproduce` (`stale.py
  unproven`) reads a style's source as `ufo_digest` does, without the
  acceptances `accepted.py` writes after a run: accepting the Italic's
  glyphs no longer unproves the Bold Italic made from them (2026-11-22;
  it had cost every such commit a Bold Italic reproduce). It does read
  `tests/data/nfd-exceptions.txt`, the one data file the generators
  read.
- scripts/ enters the proof via `stale.style_scripts_digest` (and the stamp's
  generator hashes via `build_support.code_bytes`, T8, 2026-11-27; scoped per
  style 2026-12-03): each style's proof hashes only the generator modules,
  `finalization.PASSES` modules, and `scripts/data/` files that can reach that
  style, with Python files as their syntax tree without docstrings, so editing
  comments, docstrings, or unrelated diagnostic/review scripts keeps the proof
  and skips `make reproduce`. `build_support.toolchain()` runs `fontforge
  -version` under `LC_ALL=C` and hashes `stdout` only (ignoring localized
  stderr warnings), so proofs and caches agree across shells. Compiled test
  fonts (`scripts/font_builds.py`) are cached under
  `$XDG_CACHE_HOME/myiadidot/compiled` (`MYIA_COMPILED_CACHE`), shared by
  `validate_snapshot.py` runs. Default concurrency is `JOBS=6` / `MYIA_JOBS=6`, `make generate` normalizes only the
  generated UFOs in parallel, and `tests/test_only.py` runs 3 combined sample
  `--only` runs (tier 2) on every commit while the 25 single-glyph runs
  (tier 3) run on `make only-check`, CI, or pre-commit when `only.py`,
  `only_run.py`, or a generator's `main()` changes.
- The post-commit hook rebuilds the proofs (`make proof`) in the
  background after commits touching sources, scripts or proofs/: the
  commit built is in `build/proofs/built-from`, the output in
  `build/proofs/refresh.log`. Look there before building proofs by hand.
- What they hold: UFO integrity, composites in sync with anchors, NFC and NFD
  rendering the same ink (with precomposed glyphs removed from cmap so
  HarfBuzz cannot recompose), coverage ratchet, golden shaping corpus
  (`tests/data/shaping-corpus.txt`: real text in 56 languages, every
  feature alone and combined; tests/test_corpus.py wants a case for each
  feature and language system the fonts have), a digest over more than 2M shaped strings per style,
  fontbakery with an allowlist, and outlines gone wrong
  (`scripts/glyph_lint.py`: specks, twists, pinholes, slivers, notches,
  steps, ledges; on the drawn contours, `scripts/degenerate.py`: zero
  segments, lined-up corners not smooth, stubs; and `cross`: a single
  contour crossing itself, resolved for generated upright Bold outlines by
  `make_bold.uncross`) and design quality (`scripts/quality/checks.py`: smooth
  nodes, kinks, extremes, steps on the outline (a short straight jog
  between edges running on the same way: a tail or hook set beside its
  stroke, which the raster lint misses), wobbles (the Bold and Bold
  Italic: a curve bending back for a short stretch more often than in
  its source glyph), whole units, alignment zones, stem weights, the
  italic's slant, accent gaps, the Bold's widths, and derived letters
  against their recipe's base, `scripts/quality/derived.py`: base kept,
  stem, whole advance, an italic one made from the roman (`--json` for
  other tools: measures, findings, outline hashes); glyphs darker or
  lighter than their kind, `scripts/quality/strokes.py`: each main stroke
  against n/o, H/O, h.sc/o.sc, ±10 %; `quality*.txt`, regenerate
  with `update_test_data.py --quality`) against each style's known findings (`glyph-lint*.txt`; regenerate
  with `update_test_data.py --lint`). derive.py, make_italic.py and
  make_bold.py clean specks, twists, pinholes, steps and ledges from what they
  make; `glyph_lint.py UFO --fix` does it for drawn glyphs. The zero
  segments and unsmooth corners are mended exactly where every style is
  written (derive.py, smallcaps.py, style_write.finalize) and held at none;
  `degenerate.py UFO --fix` for drawn glyphs.
- Core Text (macOS) and DirectWrite (Windows): `scripts/platform_shaping.py` compares them with
  HarfBuzz glyph by glyph on GitHub's runners (`.github/workflows/platforms.yml`, started by hand
  under Actions, or by a change to either file); `tests/test_platform_shaping.py` tests the comparison here.
  What a system may set otherwise: `tests/data/platform-known.txt`, with its reason; the run is red
  for anything else.
- The fonts given out and the engines (2026-12-25): `tests/test_release_fonts.py`
  builds the release's OTF, TTF and WOFF2 (`build_font.py`) and wants the
  shaping of the tests' own OTF (`font_builds.py`); `tests/test_latex_marks.py`
  compares a page of marks from LuaLaTeX (both renderers) and XeLaTeX;
  `tests/test_mark_kerning.py` holds an accent clear of the hook before it;
  `tests/test_mark_anchors.py` puts the common marks on every letter;
  `tests/test_linguistic_text.py` reads the corpus lines under "Linguistics".
- The outline lint's findings are kept per glyph (`scripts/lint_cache.py`,
  2026-12-25; `~/.cache/myiadidot/lint.sqlite`), keyed by its decomposed
  outline, its own points, the lint's code and the toolchain: a commit
  lints the glyphs it changed. `MYIA_RECHECK=1` and CI lint all.
- The slowest per-style results are kept too (`scripts/result_cache.py`,
  2026-12-28; `~/.cache/myiadidot/results`): the release's fonts
  (`test_release_fonts.py`), the nearest distances (`test_nearest.py`,
  `test_quote_letters.py`), the full corpus's digest, fontbakery's failures.
  The key: the inputs' contents, the code that makes the result with all it
  imports, the toolchain. A module left out of a key (`Code.skip`) is held
  unused by `tests/test_result_cache.py`; the compiled test fonts' key has the
  same list. The lists of known findings are judged anew each time.
  `MYIA_RECHECK=1` and CI measure all.
- On GitHub pytest runs on four processes, and `make reproduce` finds the
  strokes of earlier runs. A run by hand (Actions >
  tests > Run workflow) strokes everything anew: before a release.
- Needles and small S (`tests/test_needles.py`,
  `scripts/quality/needles.py`, 2026-12-25): an outline coming back within
  4 units of itself 30 units from a tip (a spike of ink, a slit of white; on
  the merged ink), in every style; a curve bending back by 2-25 degrees over
  8-60 units, in the Regular and the Italic (the bolds' are `checks.wobbles`,
  against their source). Lists `needles*.txt`, all `candidate` as first
  found; `update_test_data.py --needles --ufo UFO`.
- After a pull that changed the Italic or the stroker, the post-merge hook
  strokes the changed Bold Italic letters in the background
  (`tools/git-hooks/fill-strokes`, lowest priority, 2 processes; output:
  `build/fill-strokes.log`), so the next `make generate` finds them in the
  stroke cache. Computed on this machine, not copied from the other.
- Runs turning unlike their source's (`tests/test_curvature.py`,
  `scripts/quality/curvature.py`): the Bold's and the Bold Italic's runs
  whose radius leaves its trend against the Regular's or the Italic's,
  per glyph against `curvature-Bold.txt` and `curvature-BoldItalic.txt`
  (all accepted from the sheets 2026-11-27; regenerate with
  `update_test_data.py --curvature`); about 20 s. In the same test file,
  extremes whose curvature jumps across the node (1.5x and more, where
  the source has none near: `curvature.extremes`, 2026-12-10) against
  `curvature-extremes-Bold.txt` and `-BoldItalic.txt` (the findings as
  found, open: the stroker's fit cannot meet both curvatures within
  G2_ERR at an extreme; written by the same `--curvature`).
- Forms against the references (`tests/test_reference_sides.py`,
  `scripts/quality/reference_sides.py`, T12): on drawn shapes, a hook
  grown the other side than every reference's is found, the same side
  not; a form drawn mirrored is found, a reference symmetric in itself
  never counts; italics measured deslanted, every font at 1000 units;
  small caps read from features.fea. No reference fonts, no list.
- Letters and figures meeting the signs beside them
  (`tests/test_collisions.py`, `scripts/quality/collisions.py`): every
  pair with less than kern_clear.CLEAR of white across, kerned or not,
  against `collisions*.txt` ("left right white  # date reason"); a new
  pair fails, a fixed one fails until its line is deleted, one more than
  4 units worse fails. A line is added by hand with a dated reason.
  In the same file, the guard's result (kern_clear.guard, measured as it
  measures): `test_guard_keys_kept` (a group pair the source style kerns
  with a guarded member stays a key, or the members keep GUARD) and
  `test_guard_white_held` (every guarded letter keeps GUARD in the pairs
  the guard walks; no list, no tolerance).
- Exception lists in `tests/data/*.txt` only shrink: a test fails when an
  entry is no longer needed. Fixing an entry = deleting its line.
- T9's status word: every line of `quality*.txt`, `glyph-lint*.txt`, `needles*.txt` and
  `hint-zones*.txt` opens its reason with `designed` (the designer's
  verdict: the form as meant), `accepted` (a known fault tolerated: sub-pixel,
  a trade-off) or `candidate` (not judged yet; `update_test_data.py` gives
  new lines this word). A verdict turns the word, in place. `scripts/status.py
  --long` counts the open ones per style and kind; `test_status_words` holds
  every line to a word.
- A small cap drawn to its capital's distinctive stroke profile may carry
  `org.myiadidot.caseReference` (currently ɣ.sc → Ɣ in the two italics).
  The reference must be its actual Unicode capital. Stroke diagnostics
  compare the capital/H proportion at small-cap weight; zone diagnostics
  inherit the capital's relative overshoot. The tag records construction,
  not a diagnostic exemption: wrong weights/heights still fail, as held by
  `tests/test_case_reference.py`.
- When a test fails: find the cause first (`make regress` diffs shaping
  against HEAD; `scripts/nfd_debug.py UFO CHARS` shows NFC vs NFD). Only for
  an intended change, regenerate baselines with
  `scripts/update_test_data.py` (review the complete JSON report and
  pass its SHA-256 to `--accept-report`; the plugin may ask for approval) and
  say in the commit what changed and why.
- Never commit with `--no-verify` unless explicitly asked to.
- Recipe bands (2026-11-27): tests/test_recipe_bands.py holds each family
  of `scripts/recipe_bands.py` to its rule; the tails' stems run straight
  from the line's top to -40 within 3 units (ɳ exempt: n's leg tapers;
  ɖ read on its right edge only, d's bowl meets the left). The Italic's
  (2026-11-29): the same, and each tail's stem as wide as its base's
  within 3 (its small caps' had stood 4-8 wider).
  Family 2, the Cyrillic descenders (2026-11-29): followed along the
  line's lean (җ's read off ж's leg, lean "leg"), and the stroke just
  below the cut as wide as the leg at the cut (HEAD's Қ Җ stood 7-10
  narrower, җ pinched 6-8).
  Family 4, the run-on stems (recipe_bands.Run, 2026-11-30): the run-on
  stands on the glyph's own stem read above or below it in the same glyph
  (RUNS: the two heights, Ꞵ's Italic taper), each edge within 3 (HEAD's
  Italic Ꞵ 7-8 off, Ʝ leaning 5, the Bold Italic's ƃ narrowing 6);
  test_runs_listed keeps every Run recipe in RUNS.
- Contour direction (2026-11-24): tests/test_winding.py holds every style
  to the Regular's (outsides clockwise, counters counter-clockwise, each
  contour by its depth; `scripts/winding.py UFO ...` lists what winds
  against it). The generators turn their output before saving
  (winding.orient in style_write.write and smallcaps); a glyph drawn by
  hand or a script that writes a UFO directly must wind so too.

## What a page shows (2026-12-26)

- `test_spacing_kinds.py`: whole kinds of characters and the word space against the
  references (`spacing_audit.kinds_outside`; lists `spacing-kinds*.txt`,
  `update_test_data.py --kinds --ufo UFO`). Single pairs are not held.
- `test_letters_differ.py`: letters drawn alike are in `SAME` with why; `OPEN` and
  `OPEN_ITALIC` hold those still to be drawn apart.
- `test_line_height.py`, `test_sign_heights.py` (`CANDIDATE`: found, not judged),
  `test_hairlines.py`, `test_feature_pairs.py`.
- `test_plain_text.py`: the build step of `mark_anchors.py` leaves text without loose
  marks alone, by comparison with `font_builds`' variant `plain_otf`, compiled without
  it. The shaping report cannot show this: both its sides have the present step.

## The layout metrics (2026-12-25)

`tests/test_layout_metrics.py` holds what README ("Versions and layout
stability") keeps fixed from 1.000 on: the line height, the common
glyphs' widths and the kerning between them, against
`tests/data/layout-metrics*.json`. `scripts/layout_metrics.py` says which
glyphs are common. The kerning is compared as it falls on two glyphs, so
moving a value between groups and exceptions is no change. An intended
change before 1.000: `update_test_data.py --metrics --ufo UFO` lists what
it records; read the list. From 1.000 on it refuses changes until
`versionMajor` goes up. A new common glyph is held only once recorded.
