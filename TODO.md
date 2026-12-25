# ROADMAP TOWARDS 1.000 RELEASE

Open work only. Completed history lives in [FONTLOG.txt](FONTLOG.txt), detailed design backlog in [FONT-DESIGN.md](FONT-DESIGN.md), publication steps in [DEVELOPMENT.md](DEVELOPMENT.md), and ground rules in [CLAUDE.md](CLAUDE.md).

## 1.000 release

What stays fixed from 1.000 on: README.md, "Versions and layout stability". New letters come after it (the designer, 2026-12-23): they can be added at any time, widths, kerning and line height cannot change. No new letters and no polish of rare ones until then. In this order:

- [ ] **Left of the marks**: stacked marks past the Windows clipping heights (up to 2617 against 2342, down to −1520 against −987).
- [ ] **The tilde and the bar through a tall letter** (`d̴ b̴ t̴`): they stand on the letter's Top, so in the ascender, not at the middle of the x-height; their own anchor since 2026-12-25 (`Through`, `scripts/mark_anchors.py`), its height still to be chosen on a sheet.
- [ ] **Marks on superscript letters and digits** (`ʰ̃ ⁿ̥ 1̅`): none attaches; anchors at build time as the letters' (`scripts/mark_anchors.py`).
- [ ] **Tests still to write**: spacing by kind; letters that must differ (the Italic's `a ɑ`, `ɣ γ`); line height with stacked marks; plain text set as before a change in the build step (the shaping report compiles both sides with the new step); features two and three together; accents, dashes and signs at matching heights in the four styles; the thinnest hairline of superscripts and at footnote size (9 pt).
- [ ] **Spacing the tests do not see**, before 0.95: `test_latin_pairs` judges only pairs that are kerned (`{ɬ` stood tight unseen until it had a kern): the common pairs without a kern too; and a test that holds the kinds' medians of `scripts/quality/spacing_audit.py` (brackets, quotes, stops, dashes, figures), not its single pairs, which are too noisy.
- [ ] **By hand, with 0.95**: print at the sizes the README names, text at 10–12 pt and footnotes at 9 pt (8 pt is warned against there: no test); the trial book set again with the new build.
- [ ] **Shapers not at hand**: the designer has no InDesign and no macOS. Core Text (macOS) and DirectWrite (Windows, Word) could be tried on GitHub's own runners with the page of `tests/test_latex_marks.py`; InDesign only by a tester of 0.95, and the release notes say it is untested.
- [ ] **0.95 release**, to be tried on real texts for some weeks; then only what that shows.
- [ ] Run full QA (`make qa`, `make udhr`, `make reproduce`, `make precommit`).
- [ ] Update `README.md`, `FONTLOG.txt`, and specimen/CTAN docs with final counts and coverage.
- [ ] Run `make release`, verify on clean machines, tag and publish `v1.000`.

## Left of the quality review of 2026-12-23

Found by eye and against the references on fonts built from `ed9f8bf96`. Mostly the uprights' Theano drawing against the italics' Old Standard one. Done from the same review: `Þ € °`, dashes, maths signs, `Ф` `У`, `ẞ` `ß.sc`, `@` hyphen fraction slash `ª º`, letter colour, `¬`, PANOSE (FONTLOG 2026-12-23). Each wants a trial and a sheet first.

- [ ] **Left of the marks on D** (2026-12-25): the Regular's Ꟈ and its small cap (`uniA7C7`, `uniA7C8.sc`; the Bold follows) still have D's old anchors, to the left of the middle.
- [ ] **Left of the small-cap signs** (optional): tabular small-cap figures (`tnum` in small caps gives the full-height ones); the Bold Italic slashed zero's nick of a few units where the slash meets the bowl.

## Verification & proofing follow-ups

- [ ] Screen read: `scripts/quality/smallsize.py` and `hint_zones` at 9–16 px on Windows (ClearType/DirectWrite) and FreeType (new findings only).
- [ ] Clean-machine install of the release archive: OTF in LuaLaTeX and LibreOffice, WOFF2 in a browser.
- [ ] Line-by-line check of the `README.md` features table.
- [ ] Periodic `make qa` and `make udhr` reruns as coverage grows (new findings only).

## Optional glyph & recipe follow-ups

- [ ] **Left of the unjudged findings** (the common letters' 140 judged 2026-12-25): 1,046 lines in `tests/data/quality*.txt` still marked `candidate` (Regular 122, Italic 273, Bold 281, Bold Italic 370), on phonetic, modifier, medievalist and tone signs and `⁵ ⁶`; sort with `scripts/quality/families.py`. Not before 1.000.
- [ ] **Curl/ball/flag polish**: Regular `Ƙ ƴ ⱳ ƴ.sc` curl balls (normal-aligned) and `ʋ`'s ball (designer review first); Bold `Ƙ Ⱳ ⱳ` / `ʝ.sc` joins and `Ƴ` inner curl join (`2.8°`); Bold `æ.sc`/`œ.sc` counter check after `bold_flags`; Bold `2`'s ball (not matched by `bold_balls`); Bold `₡` kink/stub and `S` top-flag bracket.
- [ ] **`derive.tail_path` foot mode**: switch from reading `italicAngle` (`0` in `make_italic`'s upright frame) to `derive.italic()` when adding Italic's own `Ҳ` recipe; fix Bold Italic generator's `Ҳ` if ever released from `drawn`.
- [ ] **Bold `ц.loclBGR.hist` / `щ.loclBGR.hist`**: `2.6°` smooth at tail top (optional; in `derive`'s shared union).
- [ ] **`hook_path` start height**: keep no higher than `f`'s straight top (Bold `ɓ ɗ ɦ` join kinks and `f.short` neck wobble; requires cross-style trial).
- [ ] **Stem brackets at source**: fix lost brackets in `derive.embolden`, `enlarge` with `stems`, and `small_cap_stems` at the source instead of repairing afterwards.
- [ ] **Bowl counters**: bowls with a corner at one end (`B`, `P`, `R` against the stem) and Regular/Bold bowls were not run through `bowl_counters`.
- [ ] **Italic `ƥ`**: ascender is 110 u on `p`'s 166 u stem (left on old base).
- [ ] **Upright recipe bands**: port Regular/Bold recipes to read their bases via `scripts/recipe_bands.py` if upright bases ever move.
- [ ] **Bold Italic minor leftovers**: `bar` family (`ꟈ` 11° wobble, `ү` 2.4° smooth, `ᵽ` 3° wobble) and minor tight inner turns (`ϡ.sc`, `Ⱳ`, `ɍ.sc`) if revisited.
- [ ] **Shelved — Bold Italic stroker direction-independence**: off lines, `test_stroked_the_same_either_way` still varies by contour direction (patches in `build/pending/stroker-direction-*.patch`; tipping points in `ı` and `и`). Reopen only if tipping points cost time in other work.

## Tooling & cleanup

- [ ] **T1**: the month without a sync finding passed on 2026-12-22 and the `CLAUDE.md` rule is gone; left: `scripts/sync_check.py` itself (`tests/test_ufo.py` and the Claude Code plugin still use it) and the conflict check in `make generate`.
- [ ] **T7 — Retire single-glyph repair scripts**: as each target below is drawn and accepted in a style, remove its repair for that style; remove the script and its test once no style needs it (`l_belt` stays as a module for its shared constants). (`FP` = `PASSES` in `scripts/finalization.py`.)

  | script (entry) | called from | styles | glyphs | test | drawn in |
  |---|---|---|---|---|---|
  | `r_hook.round_shoulder` | `make_italic` | It | `r ɽ` | `test_r_hook` | `r` It (skipped) |
  | `bold_dots.finish` | `make_bold` | B BI | dots of `i`/`j` kinds | — | — |
  | `cyrillic_signs.redraw` | `make_italic`, `make_bold` | It BI | `ь ы ъ ь.loclBGR ъ.loclBGR` | `test_cyrillic_signs` | `ь ы ъ` BI (skipped) |
  | `italic_i.install` | `make_italic` | It | `I` | `test_italic_i` | — |
  | `cedilla` | FP | It B BI | Cedilla | `test_cedilla` | — |
  | `t_slash` | FP | BI | `Ⱦ` | `test_t_slash` | — |
  | `sc_feet` | FP | B BI | `m.sc v.sc w.sc k.sc x.sc` | — | — |
  | `j_bar` | FP | BI | `ɉ` | `test_j_bar` | — |
  | `i_bar_dot` | FP | It B BI | `ɨ ɉ ʝ ⁱ ʲ ᶤ` (BI: `ɨ`) | — | — |
  | `symbol_joins` | FP | B | `№` | `test_symbol_joins` | — |
  | `glottal_modifier` | FP | B | `ˀ` | `test_glottal_modifier` | — |
  | `bold_signs` | FP | B | `! ¡ ꜝ ꜞ ꜟ` | — | — |
  | `phi_drawing` | FP | BI | `ɸ` | `test_phi_drawing` | — |
  | `r_hook.finish_shoulders` | FP | It BI | `r ɍ ɹ ɺ ɻ ɾ ᵲ ᵳ` | `test_r_hook` | `r` It |
  | `r_hook.finish_turned_r_top` | FP | BI | `ɺ` | `test_r_hook` | — |
  | `r_hook.finish` | FP | It BI | `ɽ` | `test_r_hook` | — |
  | `l_belt` | FP | It | `ɬ Ɬ` | `test_l_belt` | — |
  | `turned_v` (skips drawn) | FP | It BI | `Ʌ` | — | — |
  | `sc_clearance` (skips drawn) | FP | BI | `ы.sc ψ.sc` | `test_sc_clearance` | — |
  | `upright_aleph.install` | `smallcaps.py` | It B BI | `ℵ ℵ.sc` | — | — |

- [ ] **Left of T12 (runs robust and quicker)**: the slowest tests the runs list (`--durations=30`): `test_only`'s samples (Bold, Bold Italic, Italic), then the shaping digests.
- [ ] **T14 — One-off scripts**: 18 that no script, test or Makefile target names: `draw_oq`, `f_hook`, `p_hook_join`, `italic_long`, `italic_round_sc`, `italic_slashed`, `italic_smallcap_repairs`, `italic_yu_smallcap_repair`, `italic_greek_smallcap_repairs`, `italic_gamma_glottal_smallcaps`, `bold_italic_b_q_smallcaps`, `bold_italic_vw_hook`, `regular_vw_curl`, `hook_reference_candidates`, `g_hook_review`, `italic_ri_review`, `roman_t_dot_review`, `italic_ligature_review`. Look at each and at what the documentation says of it, then remove (git keeps them).
- [ ] **T8**: if pushes become batched, split checks into a fast pre-commit tier (ruff, UFO integrity, reproduction and tests for touched styles) and the full suite on push and CI.
- [ ] **T10**: clear `build/` of stale review folders, logs, and scratch not produced by any target (confirm before deleting).
- [ ] **Left of the optional quality checks**: the first finds of `scripts/quality/needles.py` to judge (`tests/data/needles*.txt`, all `candidate`: 21 needles or slits, among them the Bold `Ɋ`, the Italic `ɖ`, the Bold Italic `ꞯ`; 52 glyphs with a small S in the Regular and the Italic); `<12 u` segment-corner check in `checks.construction`.

## After 1.000: coverage (Phase 11)

Aim: full IPA and Latin coverage matching Charis SIL (currently vs. Charis SIL: Latin 841/980, Phonetic 481/481; see `scripts/coverage_refs.py`). Add each target set to `scripts/coverage.py` before drawing, build Regular first with each style derived from its own final base, and pass collision, kerning-group, and pair tests as each batch lands.

- [ ] **Remaining Latin blocks** (new drawing last):
  - Latin Extended-D and -E (`U+A720–A7FF`, `U+AB30–AB6F`: medievalist, Germanist)
- [ ] **Optional coverage follow-ups**:
  - Unify Regular/Bold `ɠ.sc`/`ʛ` with `u10794`'s rising hook.
  - Align Bold Italic base `ː`/`ˑ` triangles with Bold weight.

## Not planned

- Thinner hairlines in the italic capitals.
- A variable font; non-Slavic Cyrillic; other scripts.
- The four Bold Italic pairs `of`, `Wh`, `it`, `ba` (reopen only on visual evidence).
