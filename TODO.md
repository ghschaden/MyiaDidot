# ROADMAP TOWARDS 1.000 RELEASE

Open work only. Completed history lives in [FONTLOG.txt](FONTLOG.txt), detailed design backlog in [FONT-DESIGN.md](FONT-DESIGN.md), publication steps in [DEVELOPMENT.md](DEVELOPMENT.md), and ground rules in [CLAUDE.md](CLAUDE.md).

## First: quality (review of 2026-12-23)

Found by eye and against the references on fonts built from `ed9f8bf96`. Mostly the uprights' Theano drawing against the italics' Old Standard one. Done from the same review: `Þ € °`, dashes, maths signs, `Ф` `У` (FONTLOG 2026-12-23). Each wants a trial and a sheet first.

- [ ] **`ẞ` `ß.sc`**: two constructions, round-topped in the uprights, with a pointed top and diagonal in the italics: choose one (`ẞ`'s weight: below).
- [ ] **Small-cap signs**: `& ? ! ¿ ¡ ( ) [ ]`, quotes and figures have no small-cap forms and stay at full size in `smcp`/`c2sc` text.
- [ ] **Signs that differ between uprights and italics**: `@` (bottom -400 / -35), the fraction slash (-16 / -326, so `½` and its kind), the hyphen (flat / wavy, near a tilde), `ª º` (underlined in the italics only).
- [ ] **Letter colour** (`scripts/quality/colour.py`, past the references' range; judge on text sheets at 10–18 pt): Bold Italic `y` (1.05, range 0.70–0.82) `k g h ß T` dark; Italic `f l k` dark; Bold `g` light (0.75, range 0.88–0.93).
- [ ] **`¬`**: the Bold Italic's is still heavier than the Bold's (ink 205 against 180), left out of the maths signs of 2026-12-23.
- [ ] **PANOSE**: the same in all four styles (weight 6, letterform 2): set the bolds' weight, the italics' letterform, and check the contrast digit.
- [ ] **Unjudged findings**: 1,137 lines in `tests/data/quality*.txt` are still marked `candidate` (Regular 159, Italic 298, Bold 295, Bold Italic 385); many inherited, sort with `scripts/quality/families.py`.

## Next: coverage (Phase 11)

Aim: full IPA and Latin coverage matching Charis SIL (currently vs. Charis SIL: Latin 841/980, Phonetic 481/481; see `scripts/coverage_refs.py`). Add each target set to `scripts/coverage.py` before drawing, build Regular first with each style derived from its own final base, and pass collision, kerning-group, and pair tests as each batch lands.

- [ ] **Remaining Latin blocks** (new drawing last):
  - Latin Extended-D and -E (`U+A720–A7FF`, `U+AB30–AB6F`: medievalist, Germanist)
- [ ] **Optional coverage follow-ups**:
  - Unify Regular/Bold `ɠ.sc`/`ʛ` with `u10794`'s rising hook.
  - Align Bold Italic base `ː`/`ˑ` triangles with Bold weight.

## Verification & proofing follow-ups

- [ ] Screen read: `scripts/quality/smallsize.py` and `hint_zones` at 9–16 px on Windows (ClearType/DirectWrite) and FreeType (new findings only).
- [ ] Clean-machine install of the release archive: OTF in LuaLaTeX and LibreOffice, WOFF2 in a browser.
- [ ] Line-by-line check of the `README.md` features table.
- [ ] Periodic `make qa` and `make udhr` reruns as coverage grows (new findings only).

## Optional glyph & recipe follow-ups

- [ ] **Capitals looser than every reference beside a hyphen** (measured 2026-12-22 as `scripts/quality/sign_pairs.py` does, thousandths of the em past the range; its `PAIRS` do not list them yet). Worst first; Greek mostly against EB Garamond and Libertinus only:
  - Italic: `Δ-` 40, `-Х -Χ` 35, `-Ћ -Ђ` 33, `Х- Χ-` 30, `-X -Σ` 29, `Ζ-` 26, `Щ- -Ζ` 22, `Ц-` 21, `-Я` 20, `Ф- Φ-` 16, `-Э` 14, `Ћ- Λ-` 13, `-Ч Ђ-` 11.
  - Bold Italic: `Δ-` 62, `-Я` 27, `-Ч` 25, `Ђ- -Ζ` 19, `-X -Х -Χ` 18, `-Ж` 16, `-Ε` 13.
  - Uprights: Regular `С-` 19; Bold `-Ζ` 19, `-Е -Ε` 17.
- [ ] **Regular `ẞ` weight** (reflagged by the designer 2026-12-20): looks heavier than the text around it? Measures match `B` (stem 208, lower bowl 224 against 232, hairlines 46–57 against 52–60, ink/box 0.384 against 0.395); `quality.txt` still has `uc 299 against 222 (1.35, darker)`, approved 2026-12-15 (which stroke it reads not traced). Judge on a text sheet at 10–18 pt beside `B S H`.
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

- [ ] **T8**: if pushes become batched, split checks into a fast pre-commit tier (ruff, UFO integrity, reproduction and tests for touched styles) and the full suite on push and CI.
- [ ] **T10**: clear `build/` of stale review folders, logs, and scratch not produced by any target (confirm before deleting).
- [ ] **Optional quality checks**: needle detector (outline geometry, not handles) and S-inflection detector (with length threshold) in `glyph_lint`; `<12 u` segment-corner check in `checks.construction`.

## 1.000 release

- [ ] Run full QA (`make qa`, `make udhr`, `make reproduce`, `make precommit`).
- [ ] Update `README.md`, `FONTLOG.txt`, and specimen/CTAN docs with final counts and coverage.
- [ ] Run `make release`, verify on clean machines, tag and publish `v1.000`.

## Not planned

- Thinner hairlines in the italic capitals.
- A variable font; non-Slavic Cyrillic; other scripts.
- The four Bold Italic pairs `of`, `Wh`, `it`, `ba` (reopen only on visual evidence).
