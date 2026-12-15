# Plan to the 0.900 release and after

Next: T7 is done (2026-12-13); Phase 8, Phase 2 Regular kerning & sidebearings, Phase 5 remaining Italic glyphs + `Ψ Υ Ѵ` ball alignment, and T12 (`reference_sides.py`) are complete (2026-12-12, FONTLOG). Before starting Phase 9 (screen and print proof), work through the remaining open pre-Phase-9 items below in order, starting with **3a. the italics' small caps too dark** (left: the recorded list entries, the lost accepted marks, the text sheet beside the Bold), then **4. Remaining long-tail glyph, recipe, and weight cleanups (Phases 6–8 leftovers)**.

## Open tasks before Phase 9

Audited 2026-12-12 against `TODO.md`, `FONT-DESIGN.md`, the UFOs, and `tests/data/`. (Deferred / post-Phase-9 items stay in their sections below: T1 `sync_check.py` drop on 2026-12-22, T8 pre-push tiers waiting for batched pushes, T10 `build/` cleanup & Phase 10 release, Phase 11 coverage, shelved Bold Italic stroker direction.)

1. [x] **Phase 2: remaining Regular kerning pairs and sidebearing audit** (done 2026-12-12, FONTLOG; `proofs/2026-12/kerning-phase2-regular-2026-12-12.pdf`):
       - Sidebearings (`G` +30 RSB, `quotesingle` -40/-40, `ƴ` +50 RSB), 81 absolute Regular kerning pairs across Families B–F (`W/V/Y`, `Æ/J`, caps, lowercase, `Þ/ƒ/ƴ`), cursive `ƒ` overrides preserved in Italic/Bold Italic, and `kern_clear.py` `qCurveTo` fix for `Built.clearance()`.
       - Cleared 198 Latin kerning outliers across all four styles (`latin-pairs*.txt`: Regular 122 → 35, Bold 134 → 84, Italic 83 → 43, Bold Italic 50 → 29; remaining entries are mostly `alike_outliers` `Ɐ/Ʌ/Ʋ/Ɓ/Ɔ` + `Ľ’`). Italic `kern-accent-Italic.txt` (`uni1EA6`) stays in long-tail cleanup.
2. [x] **Phase 5 remaining unredrawn Italic glyphs + Italic `Ψ Υ Ѵ` ball alignment** (done 2026-12-12, FONTLOG; `proofs/2026-12/phase5-italic-remaining-2026-12-12.pdf`):
       - Redrew Italic `Euro` (Option B: left bar tips `-40 u`, `31 -> 29` nodes; Bold Italic `Euro` follows with `0` steps), `$` (`56 -> 50`), `0` (`10`, exact measure + deferred from `early_kept` in `make_italic.py`), `™` (`53`), `ℵ` (`40 -> 33`), plus Bold Italic `ℵ` (`37 -> 34`, retiring Bold Italic `aleph.py` / `ITALIC_BOLD_BY_POINTS` / `ITALIC_BOLD_FIT_AS_IS` and `symbol_joins` BI pass). Confirmed Italic `I` (`italic_i.install`, `16` nodes, `0` issues).
       - Confirmed Italic `Ψ Υ Ѵ` and Bold Italic `Ψ Υ` already carry Regular `Ѵ`'s ball (`0ee2e0265`, 2026-12-07); smoothed Bold Italic `Ѵ` (`uni0474`) inner-top ball pocket (`78 u` hairline) to match Bold Italic `Ψ`/`Υ` and marked drawn.
3. [x] **T12: Forms against the references (`scripts/quality/reference_sides.py`)** (done 2026-12-12, FONTLOG; `proofs/2026-12/t12-reference-sides-review-2026-12-12.pdf`, `t12-mends-{trial,r2,r3,r4,r5}-2026-12-12.pdf`):
       - Re-ran `reference_sides.py --sheet` across all four styles and resolved all 89 candidates with the designer (89 → 46: Regular 20 → 9, Italic 28 → 15, Bold 22 → 9, BoldItalic 19 → 13; 0 small caps): mended middle tildes (`ᵬ ᵭ ᵱ ɫ Ɫ ᵮ ᵰ ᵲ ᵳ ᵴ ᵵ`), Italic/BI retroflex tails (`ɖ ɭ ɳ` with continuous one-way Didot hooks), hooks & curls (`Ƴ Ɠ ƴ Ɲ ƈ`), and direct-curl belt loops (`ɬ Ɬ`); retired 5 `drawn` overrides (`Bold Ɠ ƈ`, `Italic Ɲ`, `BI Ɲ ɳ`); recorded dated design verdicts keeping `ƚ ⱦ ғ ʄ`, upright `ф`, and Italic `Δ`/`∆` (correcting the 2026-11-27 contrast note).
3a. [ ] **Next: the italics' small caps too dark** (the designer, 2026-12-13; mostly done 2026-12-14, FONTLOG): the stem measure fixed (h.sc 191 -> 170), m n u v w x y z drafted again (v w n y kept from the 2026-12-09 hand-mended forms, lightened), o.sc q.sc 17 u lighter, BI x.sc gain 1.6 -> 1.0; small caps against the lowercase Italic 0.93 -> 0.88, Bold Italic 0.88 -> 0.85 (Regular 0.80, Bold 0.78). Left of 3a:
       - **Recorded in the lists to commit, to mend and delete** (the designer agreed 2026-12-14): `stem-lines-Italic/BoldItalic.txt` 19 + 19 new places (knees and offsets: Italic k.sc xi.sc ж ҟ uni043A.sc ᴅ ʙ Ⱶ; BI aogonek.sc d.sc g.sc ɠ.sc hbar.sc lslash.sc oe.sc ƥ.sc xi.sc ᴅ ʙ ʛ), `quality-*` 36 + 45 keys (small kinks of 2-7 degrees on the redrafted derived small caps), `curvature-BoldItalic` 8 runs + 21 extremes, `glyph-lint-BoldItalic` 7, `emboldened-whole-BoldItalic` uni01A5.sc, Italic CFF hint zone 1. Find them with `git diff HEAD~1 -- tests/data` after the commit.
       - 131 Italic and 107 Bold Italic glyphs lost their `accepted` mark (changed, unreviewed): look at them on a sheet and accept again (`accepted.py`). Italic done 2026-12-14 (129 small caps accepted; `f.short ff.short uni0241` still unaccepted, not small caps); Bold Italic done 2026-12-15 (115 accepted, `proofs/2026-12/bi-sc-accept-2026-12-15.pdf`). Left: mend and accept the designer's five Bold Italic faults: `ƴ.sc` bite where the right arm goes into the hook (the drawn lightening of 2026-12-14), `ʀ ʁ` inner top curve of the bowl not round, `ʙ` spurs where the stem meets the top serif (and at the foot), `э.sc` ball's join at the foot (better before 977dc6481).
       - **Done 2026-12-14 (FONTLOG):** n.sc from N in both italics (Bold Italic diagonal +12), s.sc lighter and rounder (Italic drawn; Bold Italic stroked from it 3 degrees further forward), Bold Italic c.sc g.sc t.sc lighter, d.sc's knee, and the followers ꟈ.sc ʛ ƈ.sc mended.
       - **Done 2026-12-14 (FONTLOG): the Bold Italic's small caps lighter**, stroke gain 0.8 (`ITALIC_BOLD_SC_GAIN`; stems 275 -> 254, small caps/lowercase 0.96 -> 0.93 by `dark.py`, the Bold 0.87), i.sc 0.9, t.sc thinner; 39 drawn small caps released, 15 kept and lightened by their thick strokes, ʁ released. The Italic's own small caps (1.02 by the same measure, Regular 0.93) kept as they are: approved by the designer 2026-12-14, and its 129 small caps accepted again (`accepted.py`).
       - **Closed 2026-12-14, not adopted: thinning the italics' hairlines** (to bring the italic small caps to the uprights' 0.93/0.87 of the lowercase's colour). All three ways tried on scratch, written up in `scripts/thin_hairlines.py` (kept untracked as a record, the designer's wish): every node -16 broke the finished letters (extremes, curvature, stem lines, test_redraw), straight hairlines only bought a quarter, the Bold Italic's small-cap hairline gain is only 2-3 units. Their colour against the lowercase is structural (italic lowercase lighter than the Regular's, italic small caps as dark as the Regular's); open design question for after phase 9 whether the italic small caps should be lighter throughout, stems included. Sheets: `proofs/2026-12/hairline-trial-text-2026-12-14.pdf`, `hairline-16-proof-2026-12-14.pdf`.
       - Then judge a text sheet at 10-18 pt beside the Bold, and look again at the Bold Italic's lowercase against the Bold.
4. [ ] **Remaining long-tail glyph, recipe, and weight cleanups (Phases 6–8 leftovers)**:
       - **Regular:** (`ɮ`'s kink went with the ezh mend; `ɤ ʊ` kept as stored, 2026-12-13, FONTLOG) `Ƙ ƴ ⱳ ƴ.sc` curl balls re-derived onto edge normal; `ʋ` ball review; `ɢ ʛ ɝ ₹ Ɑ` steps and `Ɛ ɣ ɩ ɤ ʊ` base lines; remaining Regular operations (`ezh`, `bar`, `superior`, `stretch`).
       - **Italic and Bold Italic `в.loclBGR`** (2026-12-13): b's rounded foot shows its stem leaning 0.259 against b's 0.269 (the β top's stem ends 7.7 left of b's line at 1287; stem-lines bend 22.2 at 147,480, listed); the Bold Italic's drawn в.loclBGR is stale (its Italic changed) and keeps b's old corner at the foot: round it as the Bold Italic b, re-mark.
       - **Italic:** (`ƥ` done 2026-12-13 with `ɓ`'s hook, FONTLOG) re-check remaining open `quality-Italic.txt` lines (`recipe` 8, `letter` 7, `kept` 6, `smallcap` 14, `marks` 3: `ɰ Ɽ Ʈ ɖ ɱ ʝ ɧ`).
       - **Bold:** reviewed 2026-12-13 on `proofs/2026-12/bold-list-regular-vs-bold-2026-12-13.pdf`: all approved or mended (`ɮ ʒ` lozenge and lower curve, `₴` bars, `f.short` kept); nothing left.
       - **Bold Italic:** `bar` leftovers (`ꟈ` 11° wobble, `ү` 2.4° smooth, `ᵽ` 3° wobble — re-check after `p` redraw); remaining minor curvature joins (`ϡ.sc`, `Ⱳ`, `ɍ.sc`, contrast-change joins).
       - **Cross-style:** remaining weight-to-reference outliers (`(b)` beyond `weight_thick`, `(c)` generated reweights, clicks `ǀ ǁ ǂ`). (The `drawn.stale` audit is done in all three styles, 2026-12-13, FONTLOG.)
5. [x] **T7: Retire finished repair scripts** (done 2026-12-13, FONTLOG): `y_dot` and `test_y_dot` retired (no output change, `make reproduce` clean). Left of T7: `r_hook.finish_shoulders`, `cyrillic_signs`, `sc_clearance`, `sc_feet` each still serve undrawn targets; they go with the last of them (table under Tooling track).
6. [ ] **T9 & quality-list housekeeping**:
       - Add status words (`designed`, `accepted`, `candidate`) to `tests/data/quality-*.txt` + `scripts/status.py`, and dated verdicts for remaining design entries (`W` diagonals, `i`/`j` dot gaps, `ξ`, `7`, and already-reviewed Phase 6–8 items) so only true candidates remain before Phase 9.
       - Optional pre-Phase-9 lint improvements: needle/S detector in `glyph_lint` and `<12 u` corner check in `checks.construction`.

### Completed Phase 7–8 archive note

Phase 8 is complete (2026-12-10: C S G done, the curvature jumps at extremes and the class kerning against G closed; the core set by hand is complete: lowercase 2026-12-10, Latin capitals 2026-12-11, figures + punctuation/f-ligatures 2026-12-11, Italic & Bold Italic `f`/`f`-ligatures upper-stem alignment 2026-12-11, Greek + Cyrillic 2026-12-11, Bold Italic entries/exits text-size review & C3 long-downstroke trim 2026-12-11, Bold Italic spacing and kerning + accented-group floor across all four styles 2026-12-12, FONTLOG); phase 7's long tail, the Bold's next family from
`scripts/quality/families.py --style Bold --names` (the `letter` family
done 2026-12-06; the hook kinks and ɕ ʑ ₺ Ɽ done 2026-12-07; the
`recipe` attach kinks ɸ Ϗ and the Bulgarian locl forms and the `recipe kink` Ezh letters ʒ ɮ ɤ done 2026-12-07; the `recipe step` and `recipe stroke` lines reviewed and ɝ ᶶ ₿ mended 2026-12-07; the `parent smallcap zone` flat serif tops done 2026-12-07 in the Regular; the `parent letter zone` lines judged 2026-12-07, all verdicts, ƒ kept; the `parent kept zone` lines judged 2026-12-07, ɉ.sc made again from j.sc and the bar; the `parent smallcap stroke` and `kept stroke` lines judged 2026-12-07, all approved; the `parent smallcap zone` lines (j.sc ȷ.sc ɉ.sc ʝ.sc ϳ.sc ј.sc ß.sc ⱦ.sc) put on the zone 2026-12-07; the `parent smallcap kink` and `smooth` lines judged and mended 2026-12-07; the `parent smallcap step` lines judged 2026-12-07 (ⱥ.sc's slash end mended); the `parent recipe`/`kept`/`letter` smooth and kink lines judged 2026-12-07 (approved; ʒ.sc's middle made one element and its tail node smooth); the `parent letter stroke` lines judged 2026-12-08; the `parent recipe` zone/smooth/wobble lines judged 2026-12-08, ʸ's pocket mended; the `verdict recipe` stem/zone/width lines Ⱥ ƥ ɠ ⋮ approved 2026-12-08; the `verdict recipe width` modifier letters ɻ ʲ ˡ ᵋ ᶤ ⁱ approved 2026-12-08; the `verdict smallcap zone` m.sc v.sc w.sc approved 2026-12-08; the `verdict letter accent` Ǿ ẗ approved 2026-12-08; the `verdict kept stroke` 8 s θ approved 2026-12-08; the `verdict smallcap stem` and `stroke` ⱦ.sc z.sc done 2026-12-08 (ⱦ.sc's slash, t.sc's arms in the Bold Italic); the `verdict letter stroke` S ε ν ο φ ϕ ψ ρ ϙ approved 2026-12-08; the `verdict letter width` lines judged 2026-12-08 (π ο ˌ ː ˑ ′ mended); the Bold's own `smallcap` lines judged 2026-12-08 (ψ.sc ɉ.sc к.sc л.sc љ.sc mended); the Bold's `kept` lines judged 2026-12-08 (4 𝔐 𝔓 mended, the rest approved as drawn); the Bold's own `letter` lines judged 2026-12-08 (Υ ⸎ mended); the Bold's `base` lines judged 2026-12-08 (ʂ C c.sc Ȼ ȼ.sc mended); the Bold's `recipe` lines judged 2026-12-08 (Ƙ Ƴ and the Regular's Ƭ mended, the rest approved as drawn); the Bold is through; next the Bold Italic's long tail from `families.py --style BoldItalic` (`smallcap` judged 2026-12-09, ϲ.sc ʝ.sc ϗ.sc ϡ.sc mended, the rest approved; ϡ.sc's extreme at 649,38 left; its own `letter` and `recipe` families judged 2026-12-08, 42b2e64e6; `verdict` judged 2026-12-08, ɸ's serifs made symmetric in all four styles; `ligature` judged 2026-12-09, all 12 lines approved as drawn; `kept` judged 2026-12-09, all 14 lines approved as drawn; `marks` judged 2026-12-09, all 8 lines approved as drawn; the `parent` lines still open (`base` and `smallcap` judged 2026-12-09, see above; `parent letter stroke` judged 2026-12-09, tbar 𝔖 𝔭 ϟ mended; `parent letter slant` judged 2026-12-09, 𝑙 mended; `parent letter zone` judged 2026-12-09, л м љ mended; `parent smallcap zone` judged 2026-12-09, all 21 lines approved as drawn; `parent recipe zone` judged 2026-12-09, ʊ mended, the rest approved as drawn; `parent recipe stroke` judged 2026-12-09, ʝ made as Ʝ in all four styles and the Bold Italic's җ cracked leg mended, the rest approved, `parent kept stroke`, `parent smallcap stroke` and `parent ligature stroke` judged 2026-12-09, all approved, which ends the `parent` stroke lines; `parent kept zone` judged 2026-12-09, all 16 approved as drawn, next `parent letter`/`recipe` remaining kinds; left: л's top hook at 719,771, 28 degrees, not flagged; Bold Italic φ.sc ф.sc ө.sc mended 2026-12-10 (ӽ.sc is not in the Bold Italic), Қ ᵘ ᶶ too; Җ has Қ's jog at 944,-237 (not flagged) and the Italic's Қ too; 𝑙's foot in both italics has a step (designer 2026-12-09, one mend tried and taken back); `parent recipe slant` judged 2026-12-09; `parent` step, kink, style, extreme, smooth judged 2026-12-09, ɾ ᵳ ₹ mended; `parent kept`/`smallcap` slant, `marks` and `smallcap` kink, smooth, step judged 2026-12-09, ℓ in three styles, the hook marks, ʊ.sc and θ.sc mended (θ.sc now o.sc squeezed with a bar in both italics); `parent marks` zone/accent (Mu mu ɩ М i j) and `parent kept weight` (k) judged 2026-12-10 on `pair_sheet.py` sheets, all approved as drawn (the designer: M's all good): the numbers equal the Italic's, which carries the same findings; the Bold Italic's `parent` lines are through, as are its other families, so the Bold Italic's long tail is judged in full; before, what `families.py --style BoldItalic --family parent` still lists)) (`verdict`, `smallcap`, `kept`, `letter` and `base` are done, and `recipe` too, ɞ redesigned 2026-12-08 in all four styles (ɛ's arm shortened, ɜ from ɛ); `ligature` done 2026-12-08 in the Bold)).

Written 2026-11-10 from an assessment of the four styles (rendered from
`fonts/otf` of 2026-11-09, measured with fontTools and HarfBuzz). This file
holds the order of work and the steps; the detailed design backlog stays in
[FONT-DESIGN.md](FONT-DESIGN.md), publication work in [DEVELOPMENT.md](DEVELOPMENT.md),
finished work in [FONTLOG.txt](FONTLOG.txt). A step that is done moves to
FONTLOG (an entry, and the step itself to its appendix of finished steps);
this file holds only what is still to do.

The numbers quoted are the state on 2026-11-10 and are there to be checked
against, not kept up to date.

Ground rules as in CLAUDE.md: the Regular is the master, the other styles
change through their generators, `make reproduce` before every commit,
exception lists only shrink, every visible change goes on a PDF sheet for
review before its baseline is accepted.

## Which model

- Opus: engineering across files with the design settled, and anything
  in the generators' shared machinery: T2, T4-T6, T8, phases 1 and 3's
  tools and tests, phase 7's family rules, phase 8's parameters, a
  letter the method refuses.
- Sonnet: bounded work against a written method and a check: phase 2's
  pairs, the batches of phases 5-8 (fit, sheet, mark, lists), T7's
  inventory, T9, T10, README and release.
- Haiku (font-runner, font-measure): every run and every report.
- A session starts on the smaller model and moves up only when the
  method does not cover the case; then the method's document gets the
  case added, so the next one does not need to.

## Phase 2: missing kerning

Done (2026-11-13 first pass; 2026-12-12 remaining Regular pairs & sidebearings, `proofs/2026-12/kerning-phase2-regular-2026-12-12.pdf`, FONTLOG). All old Phase 2 items (`Ty..Tr`, `A“..“A`, `R v/w/y/O/Q`, `7. 1.`, guillemets, `W` before caps/punctuation, `’s` via `Built.clearance()`, `G` / `'` / `ƴ` sidebearings, `Æ/J/Þ/ƒ`) are resolved or verified in range across the 5 references; 198 `latin-pairs*.txt` entries cleared across all four styles.

## Tooling track

Beside the phases, from a reading of the tooling on 2026-11-10 (not
timed anew: durations are the project's own notes). What stays as it is:
reproduction on every commit, exception lists that only shrink,
baselines accepted by a reviewed report's digest, acceptance with
fingerprints, pinned references and Unicode data. T1-T4 before phase 5,
whose hundreds of small iterations they make cheap and safe; T5-T10
alongside, each when the phase that needs it comes up.

### Before phase 5

- [ ] T1. The working copy out of the synced folder: git is the sync. A
      UFO is thousands of small files; the "(conflicted)" copies and
      lost glyph files `scripts/sync_check.py` looks for come from
      syncing them.
      - [ ] `sync_check.py` and the conflict check in `make generate`
            kept until a month has passed without a finding
            (2026-12-22), then dropped, CLAUDE.md's rule with them.

### Alongside the phases

- [x] One sheet of the 36 italic composites whose parts keep the
      Regular's vertical offsets (`: ;`, `÷ ±`, inferiors, denominators)
      for the designer (`docs/claude/collisions.md`, its last section);
      nothing moves without it. The low quotes `„ ‚`, found with them,
      are done (2026-11-16: `ITALIC_STANDS_AS`, FONTLOG).
      - **Done (2026-12-11):** Designer approved Option B (`15.2°` full italic
        slant) on `proofs/2026-12/italic-vertical-composites-2026-12-11.pdf`:
        implemented `ITALIC_SLANT_COMPOSITES` / `slant_composites()` in
        `scripts/data_italic.py` & `scripts/make_italic.py` (`: ; ; ꞉ ·`,
        `⁖–⁞` along `SLANT`, inferiors and `.dnom` shifted left `0.72×`,
        `⅐` kept in place; Bold Italic follows via `tx_offset`, with
        `UPRIGHT_COMPOSITES = {"divide", "plusminus"}` in `scripts/make_bold.py`
        keeping `÷` and `±` strictly `0.0°` upright to match `+` and `−`).
- [ ] T7. The repair scripts retired as their glyphs are drawn: about
      25 scripts patch single generated glyphs at fixed points
      (`dollar_bars` `dollar_drawing` `j_bar` `l_belt` `t_slash`
      `y_dot` `phi_drawing` `r_hook` `aleph` `p_hook_join` `cedilla`
      ...), each with its test. When a glyph they repair is drawn and
      accepted in a style, the repair for that style goes, and script
      and test when no style needs them. A list of them with the glyphs
      and styles each serves comes first (from make_bold's and
      make_italic's call order).
      The list (2026-11-27, read from the code; FP = the PASSES table
      of `scripts/finalization.py`, run by `make_bold.finalize` from
      `write` in every generated style; the Regular runs none of them).
      Drawn marks then: Italic 267, Bold 25, Bold Italic 56. None can go
      yet: every target is undrawn in some style it serves.

      | script (entry) | called from | styles | glyphs | test | drawn in |
      |---|---|---|---|---|---|
      | r_hook.round_shoulder | make_italic | It | r ɽ | test_r_hook | r It (skipped) |
      | ~~r_hook.fair_bold_stem~~ (retired 2026-12-04, superseded by `stem_handles` vaulted G2 arch fairing) | — | B | r ɽ | test_r_hook | - |
      | bold_dots.finish | make_bold | B BI | dots of i/j kinds | - | - |
      | ~~y_dot.y_dot_anchor~~ (retired 2026-12-13, y drawn in It and BI) | — | It BI | y | ~~test_y_dot~~ | y It BI |
      | cyrillic_signs.redraw | make_italic, make_bold | It BI | ь ы ъ ь.loclBGR ъ.loclBGR | test_cyrillic_signs | ь ы ъ BI (skipped) |
      | italic_i.install | make_italic | It | I | test_italic_i | - |
      | cedilla | FP | It B BI | Cedilla | test_cedilla | - |
      | t_slash | FP | BI | Ⱦ | test_t_slash | - |
      | sc_feet | FP | B BI | m.sc v.sc w.sc k.sc x.sc | - | - |
      | j_bar | FP | BI | ɉ | test_j_bar | - |
      | i_bar_dot | FP | It B BI | ɨ ɉ ʝ ⁱ ʲ ᶤ (BI: ɨ) | - | - |
      | ~~dollar_bars, dollar_drawing~~ (retired 2026-12-11, Bold Italic $ drawn onto clean nodes) | — | BI | $ | ~~test_dollar_*~~ | $ BI |
      | ~~aleph~~ (retired 2026-12-13, Bold ℵ drawn 2026-12-06; BI retired 2026-12-12) | — | B | ℵ | test_aleph (tests upright_aleph, stays) | ℵ B BI |
      | symbol_joins | FP | B (BI pass retired 2026-12-12) | № (™ BI retired) | test_symbol_joins | ™ BI |
      | glottal_modifier | FP | B | ˀ | test_glottal_modifier | - |
      | bold_signs | FP | B | ! ¡ | - | - |
      | phi_drawing | FP | BI | ɸ | test_phi_drawing | - |
      | r_hook.finish_shoulders | FP | It BI | r ɍ ɹ ɺ ɻ ɾ ᵲ ᵳ | test_r_hook | r It |
      | r_hook.finish_turned_r_top | FP | BI | ɺ | test_r_hook | - |
      | r_hook.finish | FP | It BI | ɽ | test_r_hook | - |
      | l_belt | FP | It | ɬ Ɬ | test_l_belt | - |
      | turned_v (skips drawn) | FP | It BI | Ʌ | - | - |
      | sc_clearance (skips drawn) | FP | BI | ы.sc ψ.sc | test_sc_clearance | - |
      | upright_aleph.install | smallcaps.py | It B BI | ℵ ℵ.sc | - | - |

      `l_belt` stays as a module either way (make_bold imports its
      `attachment_band`, make_italic its TARGETS). Only turned_v and
      sc_clearance read `drawn.is_drawn`; the others patch and
      make_bold's `drawn.restore` puts a drawn glyph back afterwards in
      the bolds (the Italic's write path not traced). Passes over many
      glyphs, not fixed points, left out: oldstyle_figures,
      stem_handles (no test), draft_ligatures, smooth_joins, stem_joins,
      bowl_counters, italic_ligatures, italic_contours.
      - [ ] As a glyph above is drawn and accepted in a style: its
            repair for that style goes; the script and its test when no
            style needs it.
- [ ] T8. (narrowed 2026-11-27, the designer: option 1; pushes follow
      nearly every commit, so a pre-push tier would only move the run.
      Done: the reproduce proof blind to comments and docstrings, and
      mended, since it had never held in the hook: stale.scripts_digest,
      docs/claude/tests.md. The tiers below wait for batched pushes.)
      Checks in tiers, once T3 has CI green and trusted: the
      pre-commit hook a fast tier (ruff, UFO integrity, reproduction
      and tests of the styles the staged files touch), the full suite
      before push and in CI. Not before: today the hook is the only
      run that counts.
- [ ] T9. A status word per line in `tests/data/quality-*.txt`,
      `glyph-lint-*.txt`, `hint-zones*.txt` (about 2,100 entries):
      `designed`, `accepted`, `candidate`, before the free-text reason;
      `scripts/status.py` reports the open count per style and kind.
      With phase 6's verdicts, which fill it in.
- [ ] T10. The records in order (DEVELOPMENT.md's publication items,
      phase 10): FONT-DESIGN.md back to open tasks only (done 2026-11-15: 529 -> 96
      lines, the history in FONTLOG's appendix); the dated proofs (185) now in `proofs/2026-10/` and `proofs/2026-11/`
      with `proofs/INDEX.md`, links updated (2026-11-15); the review
      documents (81) in `docs/2026-10/` and `docs/2026-11/` with
      `docs/INDEX.md`, every link rewritten, the 256 in the UFOs' acceptance
      and drawn records too (2026-11-27); the agents' and commits' logs
      under `build/logs/` (2026-11-27). Still to do: `build/` cleared of
      what no target makes any more; the designer: nothing deleted for
      the moment (2026-11-27; inventory: 39 entries used, 53 old review
      work folders, 886 logs and scratch named nowhere).
- [x] T12. Forms against the references (asked by the designer
      2026-11-24; tool built 2026-11-27, `scripts/quality/reference_sides.py`;
      **done 2026-12-12**, FONTLOG): triaged all 89 candidates on
      `proofs/2026-12/t12-reference-sides-review-2026-12-12.pdf`, mended
      middle tildes, Italic/BI retroflex tails, hooks/curls (`Ƴ Ɠ ƴ Ɲ ƈ`),
      and belt loops (`ɬ Ɬ`) across `t12-mends-{trial,r2,r3,r4,r5}-2026-12-12.pdf`
      (89 → 46: Regular 9, Italic 15, Bold 9, BoldItalic 13; 0 small caps),
      and recorded dated design verdicts keeping `ƚ ⱦ ғ ʄ`, upright `ф`,
      and Italic `Δ`/`∆`. Kept `reference_sides.py` as a candidate-sheet
      tool (no shrink-only gate requested).

## Phases 5-8: the three other styles to the Regular's standard

Why they lag (measured 2026-11-10, nodes of a-z / A-Z): Regular 924 / 816;
Bold 922 / 816, the same count as the Regular in 51 of 52 letters; Italic
1410 / 1172; Bold Italic 1506 / 1247, the same count as the Italic in 18
of 52. The Bold has the Regular's structure and lacks a drawn bold's
decisions; the Italic's Old Standard outlines carry half as many nodes
again, and the kinks and unsmooth joins sit at those; the Bold Italic
inherits that and adds its own. Marked drawn today: Italic 12, Bold 24,
Bold Italic 53 glyphs, of a-z and A-Z two (Bold Italic).

The way: in each style the core set is drawn and kept (marked drawn,
accepted), the generators make the long tail from those final bases.
Core set, about 250 glyphs a style: a-z, A-Z, lining and old-style
figures, basic punctuation, the f-ligatures, Greek and Cyrillic lowercase
and capitals of the basic alphabets.

The gate for a core letter: nodes only at extremes and true corners, the
count within a few of the Regular's counterpart (where the design has
one); no entry in the style's quality list; accepted at 144 pt beside the
Regular and in words at text size.

Decided by the designer 2026-11-22: 0.900 waits for these phases, and
the font is proofed once, complete (phase 9 after phase 8). No one but
the designer uses it yet, so the reflow a redrawn core brings costs
nothing outside, and a printed proof made before 5-8 would have to be
read again. Two things are taken early instead: the Italic's colour
(phase 9's first step, as a small print sample, before phase 5 redraws
the Italic on a weight that might change) and phase 9's automated parts
(`make qa`, `make udhr`, the screen checks) run along the way, to catch
regressions while the styles are redrawn. (The earlier recommendation,
0.900 after phases 0-4 and 9, set aside.)

The order as it went: phase 5 (the Italic's core set redrawn) 2026-11-10
to 11-16; phase 6's harmonisation (steps A-D) on the redrawn letters,
2026-11-17 to 11-26; the italics' recipes made to read their bases,
2026-11-27 to 12-01. Open now, side by side: phase 6's long tail, phase 7,
and phase 8's hand work on the Bold Italic. (Corrected 2026-12-01: a note
of the same day, written on the belief that phase 5 had not started, put
phase 6 before it and moved the Bold Italic's T to phase 8 on that
ground.)

## Phase 5: the Italic's core set redrawn

Done 2026-11-10 to 11-16 (FONTLOG; the method, the gate and the faults
met in `docs/claude/redraw.md`): the pilot n a e o s g, b-z, A-Z (O and Q
drawn, `scripts/draw_oq.py`), the Greek and Cyrillic lowercase, β η φ χ ψ
μ, the figures, signs and the Greek and Cyrillic capitals.

- [x] Remaining core glyphs settled 2026-12-12 (FONTLOG,
      `proofs/2026-12/phase5-italic-remaining-2026-12-12.pdf`): `I` confirmed
      clean via `italic_i.install` (`16` nodes, `0` issues); `Euro` (Option B,
      bars `-40 u`), `$`, `0` (deferred from `early_kept` in `make_italic.py`),
      `™`, and `ℵ` redrawn onto clean nodes and marked drawn (Bold Italic `ℵ`
      redrawn alongside, retiring Bold Italic `aleph.py` and `symbol_joins` BI
      pass). The generated ones (old-style figures, Δ Λ, æ, ſt st, ъ ы ь) follow
      their bases.

## Stems and bowls (the designer's two rules of 2026-11-10)

"A straight line of the same thickness from the top to the bottom in
the stem, in B, in D, in T, in all letters that have such a stem", no
stem stepping in where it meets the serif, "not in D, not ever"; and
"the insides of curves, e.g. in D, are not good. Redo this."
docs/claude/quality.md has both rules with what enforces them.

- [ ] Left as they are, named by the tool: Д and д.sc (the counter no
      bowl: 27-53 units from any two curves). Not looked at: bowls with
      a corner at one end (B's two, P's and R's against the stem are
      taken only where both ends are flats), and the Regular and Bold
      (the tool would move the Regular's P by 3.6 units, the Bold's
      r.sc p.sc by 4-5: not asked for, not done).
- [ ] Where the stems' brackets are lost (derive.embolden moving an
      edge off its bracket, enlarge with `stems`, small_cap_stems) is
      not mended at the source: the pass repairs the result. Worth
      doing when T5 takes derive.py apart.

## Phase 6: the Italic harmonised with the Regular, and its long tail

Model: Opus for the comparison and family faults, Sonnet for the lists.

- [x] Left of the Bold Italic's `base` family (looked at 2026-12-09; sheet
      `proofs/2026-12/bolditalic-base-family-2026-12-09.pdf`): ɯ.sc's wobble
      mended (2026-12-09); ж.sc and җ.sc (U+0436, U+0497) left-top arm redrawn
      on 2026-12-11 (candidate B1, `proofs/2026-12/bi-zhe-sc-trial-2026-12-11.pdf`
      and `proofs/2026-12/bi-zhe-sc-weight-2026-12-11.pdf`): clean 2-node
      sweeping S (108–111 u matching the right arm's weight) out of a shallow
      crotch (595,529) into the bar (756,564), inner ball double-node merged,
      and җ.sc rebuilt cleanly from ж.sc (183 pts, 0 stubs, 0 reversals; both
      marked drawn and accepted). The other 20 `base` lines were approved as
      they are.
- [ ] Left of the Bold Italic's `bar` family (done 2026-11-26, FONTLOG):
      ꟈ's 11-degree wobble (the union cuts d's curve into three 20-40
      unit curves, longer than smooth_curves merges); ү's 2.4-degree
      smooth at 523,496 (fair_joins redraws the glyph rounded in the
      upright frame: a handle moved a unit); ᵽ's 3-degree wobble, on p's
      own node; the Bold Italic's p keeps its long right serif.
- [ ] Drawn glyphs left on old bases (the stem sweep of 2026-11-26): the
      Italic's ƥ (its ascender 110 wide on p's stem of 166; the Regular's
      and Bold's at p's full stem, the Bold Italic's drawn one 218 of
      270); the Bold Italic's ⱳ was reviewed 2026-12-04 and kept drawn
      (the curl recipe still thins its right upstroke; FONTLOG). ʛ
      (enlarge, 737,63, 3.7 degrees): left, the family looked at 2026-11-24.
- [ ] The Regular's and Bold's recipes copy their bases' numbers as the
      italics' did; the italics' eight families read their bases since
      2026-11-27 to 12-01 (`scripts/recipe_bands.py`: Tail, Graft, Run,
      Stroke, Lines; FONTLOG). The upright styles' are finished and on
      bases that hardly move: after the italics, if at all. Probably
      nothing to read in the italics: the curl recipes that find their
      stroke by height already (Ƙ Ʋ Ƴ ƴ ʋ ⱳ.sc ɦ.sc ɠ.sc; only their cut
      boxes' x copied), the bars and slashes (ǥ ɉ ʉ ұ ᵽ, Ⱦ ⱦ ȼ.sc: they
      measure their stems; ratios and heights are design), the turned and
      enlarged forms (ɥ ɯ ɹ, ɴ ɦ.sc). Singles: ʝ ƛ (a diagonal across j,
      λ), ǂ (the click's bars).
- [ ] Left of the weights to the references' range (two batches done
      2026-12-01, FONTLOG; the measure in build/logs/stroke-refs-*.tsv):
      (b) beyond weight_thick (|amount| 80 or more, as δ): Regular Ɣ ζ ξ
      τ ϑ ς ϛ γ э є ℵ, Italic Ɣ ʐ ƹ z ẞ ℵ Ɲ ŋ.sc: by eye, a measure reading
      the wrong stroke or a letter to redraw. (c) Generated, a reweight in
      the UFO undone by the generators: Regular x.sc s.sc g.sc
      (smallcaps), Italic ʂ Ҳ Ʒ ʄ I 0 ɉ ɟ ʝ n.sc ʁ and the drafts x.sc w.sc
      v.sc z.sc: each in its recipe or fit; қ follows к. For the
      designer: ǀ ǁ ǂ (-18 left them 90 against the bar's 108 they are
      built from: if the clicks are dark, the bar `|` is the place), and
      the drawn glyphs that did not follow (drawn.stale: the Bold's Ɩ Ϟ Ɠ,
      the Italic's Σ G ϖ Ϟ ϟ).
- [ ] A needle detector for glyph_lint (an on-curve point whose two
      neighbours leave it within 8 degrees, both arms over 15 units): it
      found the Bold Italic's њ (mended 2026-12-01) and ҳ's crack; the
      rest it lists are crotches and tapered ends (m n и ш, ct st, §,
      ђ.sc), so it needs the arms on the outline, not the handles, before
      it can go into glyph_lint. Beside it, an S detector (a run turning
      against both neighbours, each over 8 degrees, corners by geometry:
      the session's scratch inflections.py, 2026-12-01) found x.sc's foot
      and the Bold Italic к.sc's; the rest it lists at HEAD are 1-unit
      wiggles at the small caps' stem brackets (ƚ.sc ɫ.sc ƭ.sc ʈ.sc ң.sc
      ұ.sc ɓ.sc ɗ.sc) and joins it should not count (ж.sc э.sc ø.sc):
      worth a threshold on length before it is a check.
      Curls against `edges` (the mend of ʋ): each curl's stroke at its
      start against t at the style's scale (lowercase 1.19, capitals
      1.11-1.13): all within 2 units but ɽ (stem 146 -> 135 into the
      curl, ring 142; no line) and ҳ; nothing for `edges` yet.
- [ ] The derived letters' entries left in quality-Italic.txt, by family
      (a recipe's fault in the recipe, a letter's in the letter;
      families.py --style Italic --family recipe): on 2026-11-22 `attach`
      kink 6 (ɭ ɰ ʈ Ɽ Ⱳ Ꞵ, Ɽ's 7.4 degrees the largest), `attach` step 5
      (ƃ ɖ ɧ ɳ ʝ), and singles by recipe. Count again first: the recipe
      families of 2026-11-27 to 12-01 remade most of these.
      Left of the joins batch (2026-11-22, italic.md, "The recipe
      joins"), to look at again for the same reason: ɰ (ɥ's descender
      2.3 degrees past the slant), Ɽ Ʈ ɖ's curl balls, ɱ's ledge (made by
      `hook`, which has no taper), ʝ designed (its crossbar's square end),
      ɧ's 271,955 from ɦ.
- [ ] Left of the Regular's families (2026-11-24, FONTLOG): the steps of
      ɢ ʛ (701,304) and ɝ ₹ Ɑ (design: a dated verdict); the bases' own
      lines (Ɛ ɣ ɩ ɤ ʊ); ɮ 828,540 (1.0, two lines) and ɞ's zone and base
      lines. **The Regular's ɮ recipe is stale**: run again, it sets ʒ
      apart from the l; brought to the kept glyph before ɮ is made again.
      The balls of Ƙ (1329,1111), ƴ (1164,714), ⱳ (1591,714), ƴ.sc
      (1163,807), from before derive.curl put the ball on the edge's
      normal: 3-5 degree corners; re-derive, then regular_curl.py on the
      new coordinates, on a sheet. ʋ's own ball (drawn 2026-10-27, corners
      of 8-14 degrees at 550,661 and 410,727-418,742): the designer's look
      first. Next of the Regular's operations: families.py (`ezh`, `bar`,
      `superior`, `stretch`).
- [ ] checks.construction's remaining blind spot (2026-11-24; coincident
      duplicates and zero-length handles now collapsed in `checks.check()`,
      2026-12-04): corners between segments under about 12 units are not seen.
- [ ] hook_path starting the piece no higher than f's straight top (the
      Bold's ɓ ɗ ɦ join kinks of 3.7-5.2 degrees, made by rederive; it
      changes the italics' hooks too: its own trial). With it f.short's
      own smaller neck wobble (562,1398; a reviewed draft).
- [ ] (Shelved 2026-11-25 with the designer: every glyph winds the same
      way since 2026-11-24, so the direction does not vary between runs;
      ᵽ's descender, the rejoin guard's wobble family and the phase 6/7
      letters first. Taken up again only if the tipping points below cost
      time in other work.)
      The Bold Italic's stroker still depends on contour direction off
      lines: n h o stroked from the Italic wound the other way differ by
      3259/1814/785 units² (ж W Z, the lines, by 959/1584/226 now;
      tests/test_stroke_steps.py test_stroked_the_same_either_way holds
      those). Likely the sampling along each segment from its start node
      (as the wobble check had). Measure with the scratch trial (stroke a
      glyph and its reverse, XOR area) per stage before changing any.
      Found 2026-11-25 (not the sampling: the samples are the same points
      either way; every cause is a node's own sample taken by one side):
      A one_way walked back started a sample into the curve (`aside`
      carried the 2-unit step); B a node turning under CORNER offset on
      the leaving segment's normal (Italic o 231,8, an 8-degree corner no
      list names); C a crotch's leaving side weighed by the node's sample,
      crossing() one sample short on it; D a line's mean took its start
      node's sample; E the crotch's sample smoothed with the leaving run
      only; F rigid/crotches gated on sample tangents (W's left bracket
      0.991 | 1.005 of its limit: 22 units); G join_curvature node by node
      and fit_g2's start order. A-F with E for every corner (sample out of
      smoothing and cap) and G: n 10.2 -> 0.6 units, W 22 -> 0.25, m 3.7 ->
      0.8, ж 2.9 -> 0.25, o 1.1 -> 0.26 apart by direction; y 2.5 left, its
      blend gate flipping (steps() and findings() read by direction).
      Kept aside (git stash "stroker direction fixes A-F", patch
      build/pending/stroker-direction-AF.patch; with E for every corner and
      G: stroker-direction-full.patch): they moved 1495 glyphs,
      π 92 ı 47 by D's 0.001 change of weight tipping rejoined (below) and
      fair_arcs' LIMIT. Next, after the rejoin guard: apply A-F, scratch
      run, list moves (they should be fractions now), sheet; then G.
      Tried 2026-11-25 on the guard (stash "stroker direction fixes A-F on
      the rejoin guard", build/pending/stroker-direction-AF-on-guard.patch;
      the test's ratchet line there still says PENDING): W 20.6 -> 0.59
      units, n 10.2 -> 0.88 by direction, but still 1480 glyphs moved, 65
      by 10+. Tipping points found and mended (committed): ᵽ's union with
      p (a shared counter came out of no area, the cleaning dropped it:
      make_bold.gained) and sc_clearance.psi's splice (cut ψ.sc's left
      arm on an outline stroked a little otherwise: LOST_MAX). Left: ı and
      its family (the cleaning's node structure, 49 | 52 points, so the
      fairing fits other nodes: 5442 units² from 35 before fairing), и
      (the blend gate's `guarded` flips: "swollen 289 -> 568"), and the
      rest of the 65 (ᵽ 272 was the union, ψ.sc 440 the splice).
- [ ] Design entries (W's diagonals, i/j dot gaps, ξ, 7) get a dated
      verdict in the list, so what remains are all real candidates.
- [ ] Zone and slant entries (123 and 66): sorted into families first; a
      family fault goes into the generator, single letters wait.
      (Sorted 2026-11-15: `docs/claude/longtail.md`, family 5's
      clusters; the same page for the kinks and smooth entries above.)

## Phase 7: the Bold's core set finished by hand

Model: the analysis is F4; Opus for family rules in make_bold, Sonnet for batches.

Its outlines are the Regular's, moved: the work is the decisions, not the
nodes. Old Standard Bold (`make oldstand`) is Kryukov's own emboldening
and the calibrated reference; the Regular's node structure is kept, so
the Bold stays point for point comparable.

Begun (FONTLOG): the sheet and the measures per letter are F4's
(2026-11-11, from "While Fable is available"; `docs/claude/bold.md`,
`scripts/quality/bold_measures.py`, `bold_targets.py`,
`proofs/2026-11/bold-trial-2026-11-11.pdf`); of its rules B1 carried out
(make_bold.keep_gaps), B2 B3 B4 declined; the hook batch (2026-11-24:
f ſ ʃ's neck drawn, Ɓ Ɗ Ƥ Ɦ's stems straight); the pilot on a e s g n o
done (2026-12-04, `proofs/2026-12/bold-pilot-2026-12-04.pdf`, FONTLOG:
round balls, slender e tip, balanced s and heavier o, G2 inner arch on n);
and the pilot's family rules carried out (2026-12-04,
`proofs/2026-12/bold-family-rules-2026-12-04.pdf`, FONTLOG: vaulted
proportional G2 inner-arch fairing in `stem_handles.py` retiring
`r_hook.fair_bold_stem`, round ball terminals in `bold_balls.py` across
`c f r y j` and `upsilon.sc`, releasing `n f longs uni0283` from `drawn`);
and Batch 1 (remaining lowercase `b-z`, 2026-12-04,
`proofs/2026-12/bold-lc-batch1-2026-12-04.pdf`, FONTLOG: B1 `keep_gaps`
extended for fused/shifted/shallow-V serif gaps and run before `rounder`,
fixing `k`, `x`, Cyrillic `ч ш щ ҷ ҳ`, and peers; `c`, `t`, `z`, `y` drawn,
`b d p q` kept at 281 u, rest approved — lowercase `a-z` complete).

- [ ] If another correction recurs in a family, it goes into make_bold as a
      rule for that family; what is one letter's stays a hand fix marked
      drawn. (So far B1, the serif gaps, and `bold_flags`, the flags at
      1.3 times the Regular's tip, Batch 2, 2026-12-06; the Cyrillic balls in
      `bold_balls`, Batch 3, 2026-12-06; the Cyrillic capitals' and the
      figures' balls, Batch 4, 2026-12-06.)
- [ ] Left of the core batches (Batch 4 done 2026-12-06, FONTLOG): the
      long tail: wobbles (134) and kinks
      (78) by family. The letters emboldened whole done 2026-12-06
      (FONTLOG): ɟ ʄ ɻ Ƴ own recipes, Ʋ Ɲ the Regular's; the seven left
      (`emboldened-whole-Bold.txt`: ɡ ɥ ǂ ƴ ɺ, Bulgarian ъ в) kept by the
      designer's verdict.
      - Left of the `letter` family (quarter handles done 2026-12-06,
        FONTLOG; its sheet's three, Ψ Υ with Ѵ's ball, ϑ υ ŧ, done the
        same day): the Italic's Ψ Υ Ѵ and the Bold Italic's Ψ Υ got Ѵ's ball
        on 2026-12-07 (`0ee2e0265`), and Bold Italic Ѵ's inner-top ball pocket
        was smoothed on 2026-12-12 (`phase5-italic-remaining-2026-12-12.pdf`); of the
        node tidies (done 2026-12-06, FONTLOG: Hook ẞ 8 ⁸ 3 þ ² ϵ ℵ ξ 𝑙 𝔐 𝔓
        𝔖, with ¢ made of c and the Bold $'s bars straight; the ripples
        after them redrawn 2026-12-06, FONTLOG: η ѳ ϑ 𝑙, 𝔭 𝔐 𝔓's balls
        lozenges) ©'s wobble is the C's beak; з э є's valley, ͙'s corners,
        ⸎'s stripe end are the check's own; 𝔐 𝔓's swellings at their joins
        (wobbles) kept by the designer.
      - Left of the turned r's ball (ɺ's done 2026-12-06, FONTLOG): Ƴ's
        2.8-degree smooth at the curl's inner join (1126,1150): `dir`
        does not reach the curl's first handle and `edges` makes a corner
        at the ball; a mend inside `derive.curl`'s start, or by hand.
      - Dense interior counters (2026-12-05, `specimen.pdf` p. 3): `%` `‰`
        `Æ` `Œ` `æ` `œ` approved as generated on Batch 4's sheet (the rings
        of % keep 0.996 of the Regular's counter); left: `æ.sc` `œ.sc`
        (`oe.sc` counter `437 -> 365` u, `ae.sc` `270 -> 231` u before
        `bold_flags` thinned their `E`-half flags, not measured since).
      - Left of Batch 4 (2026-12-06, FONTLOG): 2's ball (another node
        structure, not found by `bold_balls`) left as emboldened, not
        measured against 3 5 6 9's rounded ones; Υ Ψ's arm wobbles, Ξ's light bars,
        Щ's tail extreme approved as generated, to look at with the long
        tail.
      - Left of Batch 2 (2026-12-06, FONTLOG): ɮ's ʒ placed by its flag's
        right edge (`make_bold.lezh_band`), so ɮ follows any change to that
        flag's weight (33 units wider with `bold_flags`); ₡'s kink and stub
        and the bracket of S's top flag (curvature runs, S and its forms, ₴)
        accepted with the rule, to look at again; the Bold Italic's N J
        held at -32 by an exception while its pairs are measured against
        the Bold's J (ITALIC_BOLD_KERNING), to go when the Bold Italic is
        spaced again.
- [x] Marked "to review" in FONT-DESIGN.md: the hooks' inner corners
      after stem_handles (J ȷ ɽ ɳ Œ), the middle tildes' weight.
      - **Done (2026-12-11):** Signed off on Page 2 of
        `proofs/2026-12/batchC-optional-cleanup-2026-12-11.pdf` (middle-tilde
        union stubs cleared in `derive.py`).
- [ ] From the Regular's `curl` and `attach` families (2026-11-24): the
      Bold's Ƙ Ⱳ ⱳ, made by its own curl recipes, have the join faults
      mended in the Regular (Ƙ 1401,1111, Ⱳ 1943,1120, ⱳ 1318,700 and
      1671,715); the Bold's ʝ.sc kink 3.8 at 113,-377 (the emboldening
      turns line and handle apart where the Regular's join is now in
      line).

## Phase 8: the Bold Italic

Model: Opus by F3's map and F4's measures; Sonnet for batches and the drawn glyphs' comparison.

Order (designer, 2026-12-09), once the `parent recipe slant` batch is
committed:
1. the `sc_feet.fillets` `close` fix below (shared machinery, moves
   small-cap joins: do it before judging the rest of the small-cap lines),
   then `make reproduce` and `make regress`;
2. the rest of phase 7's long tail for the Bold Italic (`families.py
   --style BoldItalic`: `parent recipe`/`letter` step, kink, style, extreme,
   smooth; then `parent kept` and `smallcap` slant, `marks`) and the four
   л's hook (φ.sc ф.sc ө.sc Қ ᵘ ᶶ done 2026-12-10);
3. what the Bold decided carried over as measures (stroking parameters,
   family rules), and the core set by hand and the exits and entries;
4. last, the Bold Italic's own spacing and kerning (letters final first).

Phase 5 is through (2026-11-16), so hand fixes go on here; a glyph marked
drawn does not follow the Italic, so drawn.stale is read after every
change to an Italic base.

- [ ] Left of the T bracket mend (2026-12-02, FONTLOG): the style's
      curvature joins, 236 at 208 places since the rounding tolerance,
      sorted 2026-12-02 (the strongest 60 by eye; the rest by ratio only:
      build/quality/bi-joins-sorted-2026-12-02.txt and .pdf, whole glyph |
      zoom with nodes | the Italic there):
      - terminals and curls, the strongest family: f's ear in the
        ligatures (ﬂ ﬄ 143x at 889,1368 and 1508,1369; ﬁ f_j ﬃ f_f_j
        29-31x; ffi ffl 13x, 8x), f's and j's lower hooks (ϝ 263x, f_j 138x,
        ﬀ ﬂ ﬄ ȷ ɟ ɽ f 10-29x), ɮ's tail 24x, the cedilla 10x, balls and
        flags (Ђ 70x, ƴ.sc 44x, ʸ y W.sc 𝔐 cyrBreve 5 threeoldstyle ϡ.sc
        horn): the stroker's curls against the Italic's, a family for
        stroke_bold or the curl recipes, not one letter at a time;
        - f's ear and lower hooks: done 2026-12-03 (FONTLOG, the stroker's
          input cuts joined).
        - sharpest pinches and cusps (r_min <= 14) and italic arch peaks: done
          2026-12-04 (FONTLOG, proofs/2026-12/bi-curvature-joins-2026-12-04.pdf):
          ϝ, Ђ, s (and s_t, s_p, ʂ, ᵴ), ϛ.sc (beak and lower-stem knee),
          threeoldstyle, cyrBreve, f_j and f_f_j (and longs_j, longs_longs_j)
          mended and marked drawn; italic_ligatures.arch G2-concentric for t_h,
          c_t, s_t, s_p in both italics. Left of the family: minor tight inner
          turns (5 drawn, ϡ.sc, Ⱳ, ɍ.sc) and smooth ball inflections (ɗ, ɮ, ɽ,
          ƴ.sc, ƙ.sc, cedilla: clean at glyph scale).
      - joins inside long strokes where the contrast changes (θ ϑ 6 B.sc
        ɓ.sc ϕ.sc ф.sc Ꞓ ϰ ℵ ж) and crotches (k 723,684, ℵ 924,606): by
        eye on the sheet, most likely design;
      - 36 places a near-straight curve running into a turn (radius 3000
        and more on one side): no fault, the ratio means nothing there.

- [x] s_p's outline moved with the t-bar commit (c461b1de, advance +1):
      verified clean on 2026-12-11 (stems 277/277 match `p`, G2 arch clean,
      0 lint, 0 reversals).
- [x] What the Bold decided in phase 7 carried over as measures, not
      outlines: counter and aperture gain, join thinning, ball size,
      width gain, set as the stroking's parameters or family rules where
      they are a family's.
      - Counter gain: done 2026-12-10 (FONTLOG): per letter the arches
        are inside the references' range, u's counter opened by hand, t
        left. Left: join thinning, ball size, width gain (the capital
        rounds' advance, bold.md item 4) by the same per-letter reading
        before any stroker parameter.
      - Capital rounds' width: O Q Ө ʘ Ø, C and S (with ₡ ₴ Ƈ and their
        followers) done 2026-12-10 (FONTLOG, ITALIC_BOLD_NARROWER; join
        thinning and ball size read and inside the range, e l g inside the
        references' absolute widths); G done too (1756 to 1688, Ɠ remade from
        it, 2026-12-10, FONTLOG). (The stroker's curvature jumps at inner
        extremes and the class kerning against G: closed 2026-12-10,
        FONTLOG.)
- [x] Core set finished by hand to the gate (against the Italic's node
      counts), batches as in phase 5, at 72 and 144 pt beside the Italic.
      - Lowercase done 2026-12-10, Latin capitals done 2026-12-11, figures
        and punctuation/f-ligatures done 2026-12-11, Greek and Cyrillic
        (all 70 glyphs: 31 Greek + 39 Cyrillic) done 2026-12-11 (FONTLOG;
        `redraw.py` on the Bold Italic, spec `scripts/data/redraw-BoldItalic.json`;
        `phi` left-loop gap opened 0.5 -> 60 u; `uni0447` (`ч`) right stem
        straightened collinear with upper stem at constant 239 u width;
        `smooth_joins.JOINS` updated for `uni0442`, `uni043F`, `uni0496`;
        `uni0446`/`uni0449` added to `REDRAWN` in `tests/test_stroke_gate.py`).
      - Done 2026-12-11 (FONTLOG, `proofs/2026-12/italic-f-stem-align-2026-12-11.pdf`):
        Italic and Bold Italic `f` and `f`-ligatures upper-stem alignment across
        the crossbar (`y = 861`).
      - Bold Italic `e` review (2026-12-04, `drawn = None`, compared
        against Bodoni Moda, Libre Bodoni, Latin Modern, EB Garamond,
        Libertinus, Charis SIL, Times BI at matched x-height = 1000;
        proofs in `build/glyph-review/bi-e-compare/`): looks lopsided,
        narrow, and bottom-starved beside `o`/`n` and the Didone refs —
        (1) starved upper-right arch (170 vs 262–294 in Libre Bodoni /
        Bodoni Moda BI, while left bowl is 309 matching `o`'s 311);
        (2) narrowest `e/o` width ratio of all 8 fonts (0.82 vs
        0.87–0.96), producing a tall vertical-slot eye (348 × 402);
        (3) near-Italic crossbar (71, +13 from Italic, vs 91–149 in all
        7 refs, +54 in Bodoni Moda BI); (4) spindly bottom-right belly
        and steeply rising, bluntly chopped exit tail. Direction for
        hand drawing: widen toward `e/o` ≈ 0.88–0.91, weight the
        upper-right arch to ~240–270, thicken the crossbar to ~95–110,
        and add meat/openness through the bottom-right curve and exit.
        - **Done (2026-12-05):** Candidate v2 approved by the designer
          (larger, lower-reaching loop: `w=922`, `e/o` ink `0.90`, arch
          `240–252`, crossbar `100–115` `@xH=1000`, `12` on-curve nodes, `0`
          off-extremes, `0` lint/curvature/construction findings), installed in
          `sources/MyiaDidot-BoldItalic.ufo` and marked `org.myiadidot.drawn`
          (`proofs/2026-12/bi-e-2026-12-05.pdf`); followers (`eacute`..`uni1EC7`,
          `uni0435`/`uni0450`/`uni0451`, `uni0258`, `uni1D49`) rebuilt via
          `make generate STYLES=BoldItalic` (with `make_bold.py` alias/advance
          sync), `node-economy-BoldItalic.txt` dropped `e off 4`, and Bold
          Italic shaping baselines & follower acceptances updated.
- [x] The exits and entries: Codex's audit found the stroked exits much
      lighter than the by-weight ones (n's 178 -> 48); settle their
      weight in words at text size on the clean letters.
      - **Done (2026-12-11):** Reviewed at 9–18 pt against Bodoni Moda 11 BI,
        Libre Bodoni BI, and Myia Bold/Italic (`proofs/2026-12/bi-exits-entries-2026-12-11.pdf`):
        entries (`46–55 u`) and exits (`42–53 u`, `0.17–0.21` of stem) sit
        between the two Didone references and were approved as drawn; the
        designer singled out long downstrokes reading thick (`l t h`, plus
        `k f d`), and approved C3 (`-22 u` on `l t h k f longs` and the 7
        drawn `f`-ligatures `ff fi fl ffi ffl f_j f_f_j`, `t` exit eased
        `-6 u`, `-12 u` on `d`; `b p q j` kept; `proofs/2026-12/bi-lth-thin-trial-2026-12-11.pdf`,
        `bi-longstems-trial-2026-12-11.pdf`, `bi-longstems-followers-2026-12-11.pdf`).
- [x] Its own spacing after the letters are final: sides by
      derived_spacing.py and evenness.py, then phase 3's kerning for
      this style again.
      - **Done (2026-12-12, FONTLOG):** Approved on
        `proofs/2026-12/bi-spacing-kerning-trial-2026-12-11.pdf` and
        `proofs/2026-12/bi-spacing-kerning-r3-2026-12-12.pdf`: 22 drawn
        Bold Italic sidebearings (`g f fi fl ff ffi ffl f_j f_f_j t h y`,
        `comma braceleft braceright exclamdown section`, `uni01AD uni019D`,
        `w.sc y.sc b.sc`), 17 generated `ITALIC_SIDEBEARINGS` (`period`
        `(-35, -25)` keeping `public.kern2.comma` aligned, `questiondown
        paragraph dagger daggerdbl`, `uni0198 uni01B3 uni025A uni0256
        uni01B4 uni01A6 uni01B7 uni0187`, `a.sc e.sc j.sc s.sc`), and
        `ITALIC_BOLD_KERNING` (Latin hand kerns, `NJ 0`, `ƘT`/`ƳT +90`,
        Greek core/optical `ζ` & overlap-free `χ`, Cyrillic `уч -15`);
        plus `spacing.md` point 5 accented-group floor enabled in
        `italic_kerning.compute()` and Regular `v è`/`y è` `-80 -> -50`
        (`kern-accent*.txt` cleared on Regular, Bold, Bold Italic, and down
        to `uni1EA6` guard on Italic; `sc_sides.py 8 -> 0`, `greek_pairs.py
        2 -> 0`, `collisions.py 0`, `kern_touch.py 0` on `ζ`/`χ`).
      - Dense counters & pre-spacing Batch A (done 2026-12-11, FONTLOG,
        `proofs/2026-12/bi-prespacing-batchA-2026-12-11.pdf`): opened counters
        in `ae.sc` (+80 u), `oe.sc` (+68 u), `%` (+24 u) and `‰` (lower-ring
        gap `82 -> 124 u`, +68 u); rebuilt `*` (32 nodes, symmetric Didone
        teardrops) and `⁂` (3 non-colliding asterisks, `5 stubs -> 0`); trimmed
        C3 long-stem stragglers `ƚ` (`uni019A`), `ƭ` (`uni01AD`), `ɮ`
        (`uni026E`) `-22 u` to `252–253 u`; cleaned `ц` (`uni0446`) and `ƛ`
        (`uni019B`, `2 stubs -> 0`).
- [x] Open from FONT-DESIGN.md if still there after regeneration: ⱳ.sc's
      kinks at the curl; ᵘ ⁿ's 32-degree corner; the 8 letters emboldened
      whole; remaining minor step candidates (₹, ꞁ, ɑ.sc).
      - **Done (2026-12-11):** Batch B (`proofs/2026-12/batchB-cross-style-2026-12-11.pdf`:
        `𝑙`, `ɉ`, `ɝ`/`˞`, Bold `₡`, Italic/Bold Italic `※ ⁜ ⸓ ⸖` + Bold
        Italic `⋮`/`◌`; verified already settled: `₿`, Italic `Ⱦ`/`ⱦ.sc`, `₮`)
        and Batch C (`proofs/2026-12/batchC-optional-cleanup-2026-12-11.pdf`:
        `BI ⱳ.sc` kink cleared, `BI ⁿ` exit wobble fixed, `Bo ɡ`/`ɠ` teardrop
        stub cleared and dropped from `emboldened-whole-Bold.txt`, `derive.py`
        middle-tilde union stubs cleared on `Bo ᵯ`/`It ᵯ`/`BI ᵰ`; Page 2
        signed off Bold hooks `J ȷ ɽ ɳ Œ`, Bold middle tildes `ᵬ–ᵳ`, and the
        remaining 7 emboldened-whole letters).

## Phase 9: screen and print proof

Model: Sonnet and the agents; the reading is the designer's.

- [ ] Along phases 6-8: `make qa`, `make udhr` and the screen checks
      below rerun now and then, new findings only (no reading).
- [ ] After phase 8, once: printed text pages (`proofs/textpages.tex`) at 9, 10, 11, 12 pt in
      the four styles, mixed roman/italic/bold paragraphs, in German,
      French, Greek, Russian, Vietnamese; read for colour between styles
      (the Italic's weight is settled: accepted as is, 2026-12-08, the
      designer; `make_italic.py` WEIGHT stays; this read is for the
      other pairs and for faults).
- [ ] Screen: `scripts/quality/smallsize.py` and hint_zones at 9-16 px
      on Windows (ClearType/DirectWrite) and FreeType; the remaining
      `hint-zones*.txt` entries have verdicts, so only new findings count.
- [ ] `make udhr` read through once per script for stray pairs.
- [ ] `make qa` (fontbakery) clean but for the allow-lists.
- [ ] `proofs/specimen.tex` line 110 (2026-12-05): align the Dutch `locl`
      input case (`Íjssel` -> `ÍJssel` in the left English column, matching
      the right Dutch column).

## Phase 10: release 0.900

Model: Sonnet.

- [ ] README: status paragraph, known limitations rewritten to what is
      true after the phases before it, download link.
- [ ] DEVELOPMENT.md's publication items: contributor documentation,
      `sources/README.md`, dated reviews and proofs grouped with an index.
- [ ] `make release`; install the archive on a clean machine (OTF in
      LuaLaTeX and LibreOffice, TTF on Windows, WOFF2 in a browser);
      features table of README tested line by line.
- [ ] Tag v0.900, publish, FONTLOG entry.

## Phase 11: coverage (after the release, FONT-DESIGN.md's order)

Model: Sonnet for composed letters, Opus for new recipes and the manifest.

Aim: full IPA and Latin as wide as Charis SIL's (Latin 654 of 980 code
points, IPA and phonetic 133 of 368).

- [ ] Add the next set to `scripts/coverage.py` TARGET before drawing.
- [ ] ḑ (Livonian; U+1E11) left out of that batch (the designer,
      2026-11-14): on d's Bottom anchor (between bowl and stem) the
      cedilla's square top steps out of the bowl's thin bottom (5-23 units
      in every style); a Cedilla anchor at the bowl's lowest point mends
      the Regular, but the Italic takes its anchors from Old Standard's
      Bottom (data_italic.ANCHOR_SOURCES) and the Bold's bowl still lets
      the corner out. Needs d's own Cedilla anchor in every style and the
      cedilla's top fitted to the bowl. Ḑ waits with it (fontbakery's
      case_mapping: a capital without its lowercase).
- [ ] kern_clear's guard: a guarded letter's exception to a group is set by
      the group's tightest member, so a new tall member loosens all of it:
      with ǟ ǡ in a's group the italics' Ɐ a went from -112 to -78 (Ɐ á æ
      ą ... with it; accepted by the designer 2026-11-14, Ɐ is rare). The
      tall member should take its own exception instead.
- [ ] Letters derived like ɢ ʙ: the Uralic small capitals ᴀ ᴄ ᴆ ᴇ ...;
      then the rest of IPA, extIPA and the phonetic blocks, in the
      Regular first, each style from its own final base.
- [ ] Latin Extended-D and -E (medievalist, Germanist): new drawing,
      last.
- [ ] The construction manifest (base, transform, operations per derived
      letter) named in the shape-grammar handoff, built on `main`, before
      the large derived batches: it makes them checkable.
- [ ] Each batch passes phases 1-3's tests (collisions, kerning groups,
      pairs) as it comes in: that is what those tests are for.

## Not planned

- Thinner hairlines in the italic capitals (declined 2026-10-21 and
  2026-11-02).
- A variable font; non-Slavic Cyrillic; other scripts.
- The four Bold Italic pairs `of` `Wh` `it` `ba` (kept 2026-10-20):
  reopen only on visual evidence.
