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

## Approved 2026-12-27, to be carried out

- [ ] **Brackets, the small `її`, letters drawn as Latin ones** (`proofs/2026-12/brackets-yi-latin-twins-trial-2026-12-27.pdf`): all three parts, the Latin letters moving with their twins.
- [ ] **The trial mends of A1 to A7, A9, A10** (`proofs/2026-12/glyph-mends-trial-2026-12-27.pdf`), all of them. Then the mends still to draw, on a second sheet.
- [ ] **B1 to B6, the designer's answers**: Cyrillic descenders in the italics straight in capitals and small caps, curled in small letters, one depth in both; the iota beside `ᾈ ᾘ ᾨ` and their kind as beside `ᾼ`; the bolds' `+` with a lighter upright; `ɴ`'s thin stems in the italics lighter; no sliver of d's foot on `ȡ`; the dot of `ɨ ɉ ʝ ᶖ` as high as `i`'s; `ʁ` at the x-height as `ʀ`. `°` keeps its o; `Ѳ ѳ є ϟ Ɩ ɩ ρ ϱ ɔ.sc` stay.
- [ ] **Question, forms to choose from** (`proofs/2026-12/forms-to-choose-2026-12-27.pdf`): `~ ‿ ∅ Ϗ`, the flags of `ƃ ƌ`, the foot of old-style and superior `4`.
- [ ] **Old-style figures `34 43` too close** (the designer): unkerned, `34` 109 to 149 units apart where the middle pair has 155 to 206; the Bold's `32 35 12 52` (35 to 62) and the italics' `44` too. A trial for all old-style pairs, after the foot of `4` is decided.

## Glyph audit of 2026-12-26

All 2,927 glyphs, outlined and composed, looked at in the four styles beside each other, the doubtful ones enlarged and measured. Sheet with the same numbers: `proofs/2026-12/glyph-audit-2026-12-26.pdf`. Nothing mended yet. **Trial mends of A1 to A7, A9 and A10, to be judged: `proofs/2026-12/glyph-mends-trial-2026-12-27.pdf`** (black now, green the trial). Not yet drawn, each by hand: `Ꞵ ẝ ɷ` (A3), `Ɠ.sc`'s hook and Bold `ϱ` (A5, A6), `ð`'s bar (A7), all of A8, `₵ ₲`, the dent of `'` and the dots of `Ŀ ŀ` (A9), `Ω`'s feet, `ῼ`, `ґ` and the figures and hairlines (A10). The letters of ordinary text came through clean in all four styles; what was found is in signs, small caps (`m v w x`), `Ø ð Ł`, and rarer Greek, Cyrillic, African and phonetic letters. What changes a width or a side (A1, A2, B4) belongs before 1.000, the rest can come after.

**A. To mend** (a fault in the drawing, the mend is plain):

- [ ] **A1 — Bold Italic, upright signs lean back 0.7°**: `| ¦ ‖ ⟦ ⟧ 〚 〛 「 」 ⸢ ⸣ ⸤ ⸥ ⸀–⸇ ⸋ ⁜ ↑ ↓ ↕ ꜛ ꜜ ■ □ ▪ ▫ ▶ ▷ ◀ ◁`, the metrical signs `⏗ ⏘ ⏙`, `⁺ ₊`, `.notdef`, the letters inside `© ® Ⓓ ⓐ`. One cause: `make_bold.tx` widens by `KX` in the unslanted frame, so an upright line tilts by tan 15.2° × (KX − 1); only `÷ ±` are excepted (`UPRIGHT_COMPOSITES`). Widen what stands upright in the Italic without unslanting it. First of all: one mend for some 60 glyphs.
- [ ] **A2 — Bold and Bold Italic, round and square signs widened**: `•` (1.23 and 1.29 wide to 1 high), `●` (1.13), the dot of `ʘ` (1.37, 1.17), `■ ▪` oblong, the ring of `®` (Bold 1.12), the inside of `⊗` (Bold 0.90). Scale them evenly. The italics' full stop is 6 % wider than high.
- [ ] **A3 — stems that lean, taper or step**: Bold `ү ұ` (1.3 to 2.6°; Regular 0.3 to 0.8°), `ɿ` (1.1 to 2.6°), `ʮ` (left stem 2°), Bulgarian `ж` (0.5 to 1.3°), `¶` (left stem 1.5°), historical `Щ` (all three stems 0.6° a side); `m.sc`'s thin left stem a wedge (both bolds and the Italic); Regular and Bold `Ꞵ`: the stem steps in at the baseline; Bold `ẝ`: the bar's left end grown into the stem; `ɷ` in the Italic and both bolds: a step at each side half way up.
- [ ] **A4 — modifiers in another form than their letter**: Italic `ᶼ` (straight z, `ʐ` and the Bold Italic's `ᶼ` the curved one), Italic `ᶹ` (the roman form slanted), `ʵ` in both italics (a top serif `ɻ` has not).
- [ ] **A5 — hooks of one kind at several heights**: `ɓ ɗ ɦ ƙ` reach 1512; `ƥ` 1309 in both italics and 1471 in the Bold, `ɠ ʠ` 1471 in the Bold, `ʄ` 1309 in the italics against `ʃ`'s 1512 (1442 in the uprights). `Ɠ.sc`'s hook rises far over the small caps in the italics, not in the uprights.
- [ ] **A6 — built on another base than their kind**: `қ.sc` has the Latin K's straight arms in all four styles, as `ⱪ.sc`, so that the two are one glyph to the eye; `к.sc қ Қ` curl (FONTLOG 2026-12-17 meant it on `к.sc`). `θ.sc` has a plain bar, `Θ` a serifed one: it looks as `ө.sc`. Bold `ϱ` has a Latin o for its bowl, the Regular's is `ρ`'s.
- [ ] **A7 — strokes through letters, their weight**: the Bold Italic's bars on `ð` and `Ł` are twice as heavy as the Italic's and as its own `ł`'s. (Strokes of different length are no fault: the designer, 2026-12-27.)
- [ ] **A8 — joins and balls**: `ʪ` (Regular, Bold) and `ʦ` (both bolds): a spur or blob where s meets the first letter; Bold `ʛ`: ball flat and run into the letter, `Ɠ.sc`'s is round; Bold `Ɲ.sc`: ball tiny; Bold `ⱳ.sc ᴪ`: ball flat; Bold `ʝ`: loop heavy, tail blunt; `ɂ.sc` in the italics: a ledge where the hook meets the stem; `ɬ.sc`: the belt a hairline in the Regular and the Italic, heavy in the bolds.
- [ ] **A9 — signs**: Bold `₵ ₲`: the ends of the stroke bend away from it; `‟` in both bolds: its two marks run together, and U+0314 and `ʽ` have a flatter, wider head than U+0313; `'` and `"` in the italics a third shorter than in the uprights and than `ꞌ`, the Bold Italic's with a dent (`ꞌ` too); `Ŀ ŀ.sc` in the italics have a round dot, `ŀ` a slanted one; `ː ˑ`: the Bold's larger by the designer's wish (2026-12-08), the Bold Italic's were not made to follow.
- [ ] **A10 — baseline, feet, heights**: `Ξ ξ.sc` in the italics go under the baseline, 240 and 174 units, the uprights' stand on it; Bold `Ω ξ.sc`: the feet's inner corners flare; `ℵ` in the italics has the height of `ℵ.sc`; Bold Italic `ῼ`: the iota all but touches; `ґ` in the italics is not built on their `г`, its upturn a blunt block; `.notdef` is an empty box in the italics, one with a question mark in the uprights; the round small-cap figures of the italics stand 19 units under the letters, the Bold's 8; the hairlines of `w.sc` (33 to 50) are the thinnest of the small caps in every style, `v.sc x.sc` near it in the uprights.

**B. Questions for the designer** (a family in several forms; which is meant?):

- [ ] **B1, B2 — Cyrillic descenders in the italics**: `ң қ ҷ җ Қ Җ` end in a ball hook, `Ң Ҷ Ҳ Ц Щ` and most small caps in a straight tail, `ц щ` in a curl, `җ.sc` in a thin curl, `ҳ` in a small one; and the depth of `Қ Җ` is not the Italic's in the Bold Italic (405 and 355 against 294). One ending for the capitals and small caps, one for the small letters? Suggested: straight and curled.
- [ ] **B3 — uprights and italics of two traditions**: `Ϗ ϗ.sc` (tail with a ball / with a serif), `Ѳ ѳ є` (waved bar / plain), `ϟ`, `~` (plain / with balls), `‿` (short arc / long), `∅` (slashed zero / slashed circle), `Ɩ ɩ` (teardrop / stem), `ɔ.sc` in the italics (another ending than `Ɔ`), `ρ` and `ϱ` alike in the italics. Which of them should agree? Suggested: `~ ‿ ∅ Ϗ`, the rest as they are.
- [ ] **B4 — `ᾼ ῌ ῼ` have their iota beside them, `ᾈ–ᾏ ᾘ–ᾟ ᾨ–ᾯ` below**, in every style: which? Suggested: beside in all. **`+`** in both bolds: upright 176, level line 120 (Regular 108 and 96): lighter? **`°`** is a small old-style o with thick and thin sides, tilted back in the uprights: a ring, as `˚`? **Old-style `4` and `⁴`** of the uprights have no foot serif, `4` and the italics' have one: on purpose?
- [ ] **B5 — IPA small capitals**: `ʁ` has the small caps' height, 1040, all others (`ʀ ʙ ʜ ɪ ɴ ʏ ɢ`) the x-height; kept so on 2026-12-14 as `r.sc` turned. Still? And `ɴ` in the italics has heavy thin stems.
- [ ] **B6 — curls and flags of one kind**: the flags of `ƃ` and `ƌ` end pointed, notched or in a ball by style; `ȡ` keeps a sliver of d's foot beside its curl in every style. One form each? And the dot of `ɨ ɉ ʝ ᶖ` stands 10 to 19 units lower than `i`'s in every style: on purpose?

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
