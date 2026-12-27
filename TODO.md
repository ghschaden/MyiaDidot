# ROADMAP TOWARDS 1.000 RELEASE

Open work only. Completed history lives in [FONTLOG.txt](FONTLOG.txt), detailed design backlog in [FONT-DESIGN.md](FONT-DESIGN.md), publication steps in [DEVELOPMENT.md](DEVELOPMENT.md), and ground rules in [CLAUDE.md](CLAUDE.md).

## 1.000 release

What stays fixed from 1.000 on: README.md, "Versions and layout stability". New letters come after it (the designer, 2026-12-23): they can be added at any time, widths, kerning and line height cannot change. No new letters and no polish of rare ones until then. In this order:

- [ ] **By hand, with 0.95**: print at the sizes the README names, text at 10–12 pt and footnotes at 9 pt (8 pt is warned against there: no test); the trial book set again with the new build.
- [ ] **Shapers not at hand**: the designer has no InDesign and no macOS. Core Text (macOS) and DirectWrite (Windows, Word) could be tried on GitHub's own runners with the page of `tests/test_latex_marks.py`; InDesign only by a tester of 0.95, and the release notes say it is untested.
- [ ] **0.95 release**, to be tried on real texts for some weeks; then only what that shows.
- [ ] Run full QA (`make qa`, `make udhr`, `make reproduce`, `make precommit`).
- [ ] Update `README.md`, `FONTLOG.txt`, and specimen/CTAN docs with final counts and coverage.
- [ ] Run `make release`, verify on clean machines, tag and publish `v1.000`.

## Left of the quality review of 2026-12-23

Found by eye and against the references on fonts built from `ed9f8bf96`. Mostly the uprights' Theano drawing against the italics' Old Standard one. Done from the same review: `Þ € °`, dashes, maths signs, `Ф` `У`, `ẞ` `ß.sc`, `@` hyphen fraction slash `ª º`, letter colour, `¬`, PANOSE (FONTLOG 2026-12-23). Each wants a trial and a sheet first.

- [ ] **Left of the small-cap signs** (optional): tabular small-cap figures (`tnum` in small caps gives the full-height ones); the Bold Italic slashed zero's nick of a few units where the slash meets the bowl.

## Approved 2026-12-27, still to be carried out

Before 1.000: most change widths or kerning. Drawn as trials: `proofs/2026-12/answers-drawn-trial-2026-12-27.pdf`, **to be judged**.

- [ ] **Cyrillic descenders in the italics** (B1, B2): straight in capitals and small caps, curled in small letters, one depth in both styles (now 270 to 461 units on the small letters, `Қ Җ` 294 to 405).
- [ ] **The iota beside `ᾈ ᾘ ᾨ` and their kind** (B4), as beside `ᾼ ῌ ῼ`: 24 letters a style, their widths change.
- [ ] **The bolds' `+` with a lighter upright** (B4: 176 against its level line's 120), and `±` with it.
- [ ] **`ɴ`'s thin stems in the italics lighter** (B5); **no sliver of d's foot on `ȡ`** (B6), every style.
- [ ] **The Bold Italic's small-cap `N`** has thick uprights and a thinner diagonal, the capital's contrast reversed (on the same sheet, part 3).
- [ ] **Old-style figures `34 43` too close** (the designer): unkerned, `34` 109 to 149 units apart where the middle pair has 155 to 206; the Bold's `32 35 12 52` (35 to 62) and the italics' `44` too, there in the lining figures as well (Bold Italic 19). The uprights' `4` has a foot serif since. Trial of all pairs, both sorts of figures: `proofs/2026-12/figure-pairs-trial-2026-12-27.pdf`, **to be judged**.

## Glyph audit of 2026-12-26

All 2,927 glyphs, outlined and composed, looked at in the four styles beside each other, the doubtful ones enlarged and measured. Sheet with the same numbers: `proofs/2026-12/glyph-audit-2026-12-26.pdf`. A1 to A7, A9 and A10 mended 2026-12-27 as approved, but for what is listed.

**A. To mend** (a fault in the drawing, the mend is plain):

- [ ] **Left of A3 to A7, each by hand**: Regular and Bold `Ꞵ`: the stem steps in at the baseline; Bold `ẝ`: the bar's left end grown into the stem; `ɷ`; `Ɠ.sc`'s hook far over the small caps in the italics; Bold `ϱ` has a Latin o for its bowl, the Regular's is `ρ`'s; the Bold Italic's bar on `ð` twice as heavy as the Italic's.
- [ ] **A8 — joins and balls**: `ʪ` (Regular, Bold) and `ʦ` (both bolds): a spur or blob where s meets the first letter; Bold `ʛ`: ball flat and run into the letter, `Ɠ.sc`'s is round; Bold `Ɲ.sc`: ball tiny; Bold `ⱳ.sc ᴪ`: ball flat; Bold `ʝ`: loop heavy, tail blunt; `ɂ.sc` in the italics: a ledge where the hook meets the stem; `ɬ.sc`: the belt a hairline in the Regular and the Italic, heavy in the bolds.
- [ ] **Left of A9**: Bold `₵ ₲`: the ends of the stroke bend away from it; the Bold Italic's `'` and `ꞌ` with a dent; `Ŀ ŀ.sc` in the italics have a round dot, `ŀ` a slanted one.
- [ ] **Left of A10**: Bold `Ω`: the feet's inner corners flare; Bold Italic `ῼ`: the iota all but touches; `ґ` in the italics is not built on their `г`, its upturn a blunt block; the small caps' figures and `w.sc`'s hairlines (the sheet).

**B. Answered by the designer 2026-12-27**: what is to be done stands above; `°` keeps its o; `Ѳ ѳ є ϟ Ɩ ɩ ρ ϱ` and `ɔ.sc` stay in two traditions. The dot of `ɨ ɉ ʝ ᶖ` was found level with `i`'s, nothing to do.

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
