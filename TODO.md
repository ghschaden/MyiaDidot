# Plan to the 0.900 release and after

Written 2026-11-10 from an assessment of the four styles (rendered from
`fonts/otf` of 2026-11-09, measured with fontTools and HarfBuzz). This file
holds the order of work and the steps; the detailed design backlog stays in
[FONT-DESIGN.md](FONT-DESIGN.md), publication work in [DEVELOPMENT.md](DEVELOPMENT.md),
finished work in [FONTLOG.txt](FONTLOG.txt). Tick a step when it is done and
logged; delete a phase when all of it is in FONTLOG.

The numbers quoted are the state on 2026-11-10 and are there to be checked
against, not kept up to date.

Ground rules as in CLAUDE.md: the Regular is the master, the other styles
change through their generators, `make reproduce` before every commit,
exception lists only shrink, every visible change goes on a PDF sheet for
review before its baseline is accepted.

## Done 2026-11-20: t's bar centred in all four styles (designer: "do 2"), step D's ƭ ⱦ

- Measured: the bar's centre stood right of the stem's by 27 (Regular), 44
  (Italic), 34 (Bold), 46 (Bold Italic) units; f's bar in the italics +7;
  references -3 .. +50 per mille em. Target +6 units. Method:
  `scripts/tbar_center.py`, only the bar's ends move (stem, tail, advance
  stay: a first attempt that kept the bar-end side bearings narrowed the
  Italic's t by 33 and spoiled the pairs tf tt). Regular t and Italic t by
  point, the stored ƭ ʈ ᵵ ⱦ by band (`--skip-t --glyphs`), the Regular's
  ligatures with t by coordinates (`--ligatures`); the Bold, Italic and
  Bold Italic follow in `make generate`; Bold ƭ (drawn) by centre_band, drawn
  again. Regular shaping unchanged over the full corpus (`make regress`).
- Bold Italic ƭ ⱦ: rebuilt from their recipes (data_bold_italic.py: ƭ hook cut
  1100; ⱦ slash right end 0.80, top 960, 0.88-0.95 left a 55-unit step), the
  join node smoothed (smooth_joins ⱦ and ƭ at 294,164), ƭ's 5.9 degree kink
  mended by hand (handle turned onto the line: drawn). Advances: ƭ 740 -> 791,
  ⱦ 640 -> 663 (their recipes' own spacing).
- Sheets approved by the designer: `proofs/2026-11/t-bar-centred-2026-11-20.pdf`,
  `proofs/2026-11/bolditalic-tbar-hook-2026-11-20.pdf`; baselines accepted
  with the reviewed shaping reports (Bold 3188 strings, Italic 15, Bold
  Italic 40466, all 1-2 units but ⱦ ƭ).
- Not done: `make diffenator` and the pairs sweeps on the three generated
  styles; the Regular's `make regress` is clean.

## Next session (set 2026-11-22, first on the list)

- [x] (committed 2026-11-22, proofs/2026-11/curl-normal-batch3-2026-11-22.pdf) **Start here (handover 2026-11-22, after 875945c8).** The third
      batch, all approved by the designer on sheets in build/pending/:
      the curl ball on the outer edge's normal (curl-normal.patch, to
      scripts/derive.py), ɾ's straight stem (straight_stem.patch, to
      make_italic.py), ɬ's belt edge (l_belt_flatten.patch, to l_belt.py),
      and two lines in data_italic.py: ITALIC_JOINS_SPLIT gains "ү":
      (-130, -30) and "ʔ": (540, 720); ɱ's cuts box (1360, -BIG, BIG, 450)
      becomes (1460, -BIG, BIG, 450). All five apply cleanly to 875945c8
      (tried). NOT the other ɱ patches (hook_cuts, hook_narrow: rejected).
      Still to do before `make generate`: the curl patch reaches the
      generated Bold (Ƭ and others) and Bold Italic (Ƙ Ʋ Ƴ ƴ ʋ Ɦ ɦ.sc and
      its curled IPA descenders), which the designer has not seen. Make a
      scratch run of all three styles from a worktree with the five
      changes (make_italic --out, make_bold Regular -> Bold --out,
      make_bold scratch Italic -> Bold Italic --out; Italic 2 min, Bold 1,
      Bold Italic 10-15), list the glyphs whose outlines differ from the
      committed sources, and put those on sheets for the designer first.
      The Regular is not reached (derive.py keeps reviewed glyphs). Then
      generate, `make regress` and `make diffenator` (every curl), the
      lists, baselines, commit. Also open: ʃ's left edge and tail join;
      the rest of the Italic's recipe singles (families.py --family
      recipe).
      Scratch runs done 2026-11-22 (worktree, all three styles, `--out`):
      the Italic and Bold sheets approved by the designer (Bold: Ƭ ʂ ʐ,
      the ball of ʂ ʐ smaller). The curl patch also reached the Cyrillic
      descenders (data_italic.descender draws them with derive.curl): a
      notch where the ball runs back into its stroke (Italic Җ Қ, Bold
      Italic Җ җ Қ ң, a spike in Җ) and a sharp tip on the Bold Italic's
      ʋ. The designer: keep the old ball there. derive.curl takes
      `normal=False` (the ball on the parametric angle, as before), set
      by descender() and by the Bold Italic's ʋ Қ Җ җ қ ң recipes. Checks
      on the scratch Italic: kinks 289 -> 274, smooth 72 -> 67, steps
      25 -> 22; new: ɽ.sc ʈ.sc 2.9 degrees at y -225 (expected), ʝ.sc
      1.4, ˁ Ɦ smooth 2.3-2.5, ү slant 19.5 -> 21.1, ɾ ᵳ one step of 55
      left at the foot (were two of 67-69 and kinks). ң's 4.3-degree
      kink in the first run was from the new ball: gone with normal=False
      (ң and every Italic descender as committed; ү ұ change by ү's band).
      The Bold Italic's sheet approved but Ɠ and Ƈ (the designer: the
      hook's stroke at the very edge of the terminal, as in the Italic):
      their stroke 60 and 70 further right (data_bold_italic.py; tried
      at 55-90 and 134: less left a shelf of the terminal beside the
      stroke, more a step on its left edge), which left a 6.5-degree kink
      where the stroke meets the curl (1500): ITALIC_BOLD_JOINS Ƈ
      1440-1520, Ɠ 1470-1520 (Ɠ at 1440 cut the curl off its stroke, and
      neither checks nor lint saw it: look at every faired join).
      Still open from this batch: ɽ.sc ʈ.sc's 2.9-degree corner at -225
      (3.9 in the Bold Italic), ɾ ᵳ's step of 52-55 at the foot, ү's
      slant 21.1, ʝ.sc ˁ Ɦ ƴ.sc small corners.

- [x] (committed 2026-11-22: ɓ ƙ ɦ ɰ ɗ ɠ ƴ ʃ Ƙ; Italic 12 quality lines off,
      Bold Italic 1, ɰ's slant listed; shaping: ɗ 11 narrower (its hook's
      right end, approved), Ƙ Ƴƙ pairs -6; Bold Italic shaping unchanged.
      Generated once, ɗ grew a kink from ɓ's new top, so ɗ ɠ ƴ ʃ Ƙ were
      added and generated again, the curl patch kept for its own batch)
      Uncommitted in the working copy, for the next batch (one `make
      generate`, then commit; CLAUDE.md "The cycle"):
      ɰ in data_italic.py (ɥ's piece at 480, not 493; ITALIC_JOINS
      250-650; tried with `make only`: the kink gone, lint clean; its
      "slant 17.7" is checks.slant reading the crotch diagonals, as m n u
      ɯ already listed: list it with that reason), and scripts/stale.py +
      docs/claude/tests.md (the proof reads the source without
      acceptances; nfd-exceptions.txt in PROOF_FILES). Sonnet's ɰ report:
      build/pending/turnedm-report.md.
- [x] (in 57ce3b2a) Approved by the designer 2026-11-22 on the full-letter sheet
      (build/pending/curl-normal-full.pdf): into the next batch with ɗ ɠ.
      derive.curl's ball on the outer edge's normal
      (build/pending/curl-normal.patch, sheet build/pending/c.png): Ʈ 7.4
      and Ɽ 4.3 degree corners gone, ɖ's hidden 4.1 too, but ɽ.sc ʈ.sc
      get a 2.9 degree corner; every curl in all styles: `make regress`,
      `make diffenator` first. Or left.
      Joined in the batch (2026-11-22): ɓ ƙ ɦ, f's top on the stem, a
      2.4-2.9 degree corner at about 950: ITALIC_JOINS_SPLIT 880-1020
      (the plain fair_joins thinned the stems from the foot); tried with
      `make only`, checks and lint clean, sheet build/only/Italic-ɓ.pdf.
- [x] Next family for Sonnet (read-only, as build/pending/attach-*.md):
      the Italic's remaining `recipe` singles (families.py --style Italic
      --family recipe; ɓ ƙ ɦ ɰ done in the batch above).
      Diagnosed 2026-11-22 (build/pending/recipe-singles-report.md,
      pictures in build/pending/singles/); the batch, approved by the
      designer on build/only/Italic-uni0267.pdf: derive.fair_joins takes
      the arriving tangent at the band's entry (ɧ's kink, ɳ's smooth;
      only these two of its 20 users change); ʃ a second split band at
      the tail (-110, -80; ITALIC_JOINS_SPLIT takes several); ƴ
      ITALIC_CORNERS (628, 40); в.loclBGR a handle 3 units; ₮'s bars
      centred on the Italic's stem (400-900; the designer: "not
      centered" at the Regular's 560); ɬ Ɬ out of POINT_REPAIRS (their
      extremes split); derive.relevel for data_italic.RELEVEL (ɧ Ɯ ƹ ʊ
      ˁ ɬ: rounding of short handles). Left: Ⱦ's shelf under the slash,
      ɾ's foot slab (a symmetric slab added a step to the Bold Italic's
      ɾ ᵳ), ʃ's two 1.5-degree seam nodes, ʝ (designed).
- [ ] Open, a decision for the designer with its own run and review:
      derive.relevel over the whole Italic (Sonnet's experiment,
      build/pending/singles/relevel_all_italic.py): smooth 67 -> 1, but
      464 nodes in 241 glyphs move 1-2 units and every Bold Italic glyph
      stroked from them; taken 2026-11-22 for six letters only.
      Run again 2026-12-01 on HEAD 2ef043f3 (worktree, make_italic with
      relevel at put for every glyph, the Bold Italic stroked from that
      Italic, both --out; checks, lint and the hinting tests' measure on
      both): the premise is gone. The Italic's list has 26 smooth lines
      now, not 67, and relevel at put reaches 8 of them (the small caps'
      and others' are made after put). 124 Italic glyphs change (handles
      1-3 units; ʛ ɠ.sc ð.sc restructured), 38 Bold Italic glyphs. Clean
      gains, nothing new in either style: Ƭ ɯ.sc ɲ.sc ϟ.sc u.sc.horn
      (5 smooth lines), and ɸ Ʝ's two `style` lines go. Not clean: ƹ
      (CFF top884 again, as on 2026-11-22), ʛ (smooth turns kink; Bold
      Italic extreme), ʉ.sc (Bold Italic restructured 65 -> 95 points, a
      3.7 kink), ξ.sc (Bold Italic kink 6.0 at 517,649), ʉ ʋ (lint notch 31
      at 721,367); Bold Italic new wobbles on ɮ (17 degrees at 1003,29) and
      a worse ᶶ kink. The other ~110 changed glyphs move no finding.
      Proposed: the five clean letters (and ɸ Ʝ if their sheet agrees)
      added to data_italic.RELEVEL, the whole-Italic pass dropped.
      Sheet of the Bold Italic's changes: proofs/2026-12/relevel-trial-bolditalic-2026-12-01.pdf.
- [x] (in the 2026-11-22 commit) Next batch, the same hook family: ɗ (line node 817,980 at the cut,
      5.0 degrees) and ɠ (784,800 at the cut, 1.7) into
      ITALIC_JOINS_SPLIT, bands kept above the bowl's join to the stem
      (837-884): about 940-1020 and 770-840. Try with `make only` first.
      Tried 2026-11-22 (build/pending/d-g-hook-trial.pdf): ɠ 770-840
      clean, the letter unchanged but the join. ɗ is built from ɓ
      (make_italic.build_own, DHOOK_CUT 1000): with ɓ's split alone its
      corner grew (6.0, and 3.6 at 989,1000); ɗ 940-1040 with it clean
      (900-1060 and 950-1010 too). --only must name ɓ with ɗ, or the run
      builds ɗ from the wrong top. ɗ's hook a few units fuller.
      Approved by the designer 2026-11-22: into the next batch.
- [x] (in the 2026-11-22 commit: ƴ ʃ, Ƙ at dir 48) With them, read from the checks (2026-11-22):
      Ƙ (1243,1251, 7.8 degrees) and ƴ (948,760, 7.5) break where the
      curl starts (`at` y 1250 / 760), not at the ball, so the curl
      patch leaves them: the arm's direction in the upright frame
      against the recipe's `dir` (51, 90), or a split band about
      1200-1300 / 710-810. ʃ: four corners of 1.1-3.3 degrees on both
      edges at 900-920, f's top on the stem as in ɓ (split band about
      860-960), and 158,-100 (4.3) where ȷ's tail is put on (cut -80).
      Tried 2026-11-22 (build/pending/curl-starts-esh-trial.pdf,
      approved by the designer): ƴ split 710-810 clean; ʃ split
      860-960 mends the right edge (left 280,900 / 286,920 and the tail's
      158,-100 stay). Into the next batch. Ƙ: split 1200-1300 mends the
      arm but straightens the stem's right edge and drops its serif
      bracket (same height): not taken; mend it by the recipe's `dir`
      (51) set to the arm's angle in the upright frame instead.
      Tried: dir 42/45/48 leave no finding (54: 5.4, 57: 3.4 degrees);
      48 on build/pending/K-hook-dir48.pdf: stem untouched, the curl
      turned a little down; the shoulder where arm meets curl (top
      edge) still visible on the sheet; approved by the designer
      2026-11-22 at 48: into the next batch.
- [x] (in 57ce3b2a) Approved by the designer 2026-11-22 (build/pending/ue-glottal-trial.pdf),
      for the batch with the curl patch: ITALIC_JOINS_SPLIT ү (-130, -30)
      (kink 423,-80 gone; slant reads 21.1 not 19.5, invisible) and
      ʔ (540, 720) (kink 610,687 and smooth 521,577 gone, 19 nodes to 16).
- [x] (in 57ce3b2a) Tried 2026-11-22, to the designer (build/pending/fishhook-r-trial.pdf):
      ɾ ITALIC_JOINS_SPLIT (100, 300): kinks 272,157 (3.0) and 140,254
      (7.9) gone, 20 nodes to 19; its two steps are the foot slab's ends
      (design, to be listed so). The designer: the stem still jogs (the
      crossbar's band redrawn), make it straighter. So instead, no band:
      make_italic.straight_stem at the end of fishhook (build/pending/straight_stem.patch;
      re-made from this note if lost): each edge from
      the foot (y 50) straight up on the tangent of the first smooth node
      or curve above, the redraw's line nodes dropped; foot 68 -> 83 and
      237 -> 251, 20 nodes to 15, kinks gone, one slab-end step left.
      Sheet build/pending/fishhook-r-straight.pdf, approved by the
      designer 2026-11-22: into the batch with the curl patch.
      ɬ: a split band 720-800 changes nothing. The cause: l_belt.finish's
      union leaves the ring's arc 3 units past the l's right edge between
      bar and ring (smooth 390,760, 4.4 degrees). Tried: l_belt.flatten_stem
      (build/pending/l_belt_flatten.patch), nodes between two on the l's
      edge dropped, within attachment_band only (without it, it also
      flattened the l's own curve at its top, 1407-1431): 6 nodes on the
      right edge 724-796 become a line, Ɬ unchanged, checks and lint
      clean. Sheet build/pending/l-belt-trial.pdf, approved by the
      designer 2026-11-22: into the batch with the curl patch.

## Next session (set 2026-11-19)

- [x] (mended 2026-11-20: smooth_joins.hook_ball; the second ball's leftmost node was missing, a corner and lobe; ff ffi ffl f_f_j, followers refit) The Bold Italic's `f_f_i` ligature (glyph `ffi`) has a
      strange lower hook in its second f. Look at it on a sheet beside `ffl`, `ffj` and the
      single `fi` in the Bold Italic and the Italic; where `ffi` is made in this style is not
      yet looked up (draft_ligatures' f ligatures, or the Italic's carried through
      make_bold). `make only STYLE=BoldItalic GLYPHS="ffi" PARTIAL=1` makes a trial in
      seconds. Part of the Bold Italic's review (build/bi-review/).
- [x] (approved by the designer 2026-11-20) The Bold Italic's review sheet, `build/bi-review/bi-sheet.pdf` (`scripts/quality/bi_sheet.py`; the colour table beside it, `bi_colour.py`): no more candidates. Bold Italic review done.
- [x] (built 2026-11-20 as scripts/only_glyph.py, docs/claude/only.md; Ƈ Ɠ checked, other families not) `generate(glyph)`: make the throwaway `scripts/only_glyph_draft.py` (2026-11-19) a
      tool, `scripts/only_glyph.py`: `generate(name, style,
      recipe_overrides=None)` builds one recipe glyph (attach, bar, curl,
      hook) on the finished base of its style in seconds, with its sheet,
      to a scratch UFO. It is stage B of `docs/claude/only.md`, the
      common case only: no stroker, no whole-font passes. What it must
      do as make_bold's `rederive` does: set `make_bold.SLANT` from the
      Italic's angle (a global that main() sets, else the base is not
      deslanted), deslant a copy of the style, `derive.build`,
      `drop_specks`, `fix`, `slant_back`. A test that it gives the
      full run's outline for known glyphs (Ƈ Ɠ ƈ and others) decides
      whether a family may use it. A dependency table says which
      glyphs a recipe needs (its base, the strokes' reference o).
      Why: the full Bold Italic run takes 10-15 minutes, a trial of
      Ƈ Ɠ's cut took 1.5 seconds this way.
- [x] (done 2026-11-20, 932e1c4f) Ƈ Ɠ in the Bold Italic (step D): recipe moved to the wider C G
      (x +145/+148, cut from x - 10 above 1320, stroke from 1290,
      data_bold_italic.py), drawn marks dropped; regenerating and the
      tests were the open step at the end of 2026-11-19 (uncommitted):
      test_quality (Ɠ smooth 2.2 degrees at 1242,111, Ƈ's step),
      test_accepted, golden and digest baselines to accept with a
      review. Then step D's rest: u m, the BI's drawn letters. (ɖ ɳ ɠ ɧ looked at 2026-11-20 against their bases, saved and regenerated by only_glyph.py: the saved drawn ones match the wider d n ɡ ɦ and are cleaner; the regenerated recipes notch at the stem/leg joins. Left as they stand, nothing installed; the designer's eye to confirm.)

## Assessment in short

- Regular: release quality. Lowercase stems 164, hairlines 48 (of 2048):
  a text Didot. Even colour at 9-12 pt.
- Italic: sound, about 5 % lighter and 5 % narrower than the Regular; the
  longest quality list (735 entries, 215 kinks, 126 unsmooth joins), mostly
  inherited from Old Standard, and all of it passes on to the Bold Italic.
- Bold: sound. Stems x1.59, hairlines x1.15.
- Bold Italic: usable at text size, the weakest above about 48 pt (638
  entries: 115 wobbles, 88 kinks).
- The faults a reader meets first are not in the drawing: kerning copied
  from the upright into the italics, common pairs unkerned, punctuation
  collisions, loose tabular figures in running text.

## While Fable is available

Access to Fable ends soon (noted 2026-11-10); after that the work is done
on Opus and Sonnet, with the Haiku agents for the loops. So Fable's
sessions go, in this order, to what the later phases cannot do without
and a smaller model is least likely to get right: the methods, their
tools, and written specifications exact enough to be carried out
without it. Each item ends in a file in the repository, not in a
conversation. Nothing here waits for phases 0-4; those run beside it on
the other models. One item per session.

- [x] F1. Phase 5's method and tool (the pilot). The fitter that redraws
      an outline onto a given node structure; n a e o s g on the sheet
      (Old Standard | today | redrawn, node views, 144 and 12 pt); the
      review. Left behind: the tool with its tests, and
      `docs/claude/redraw.md`: the method step by step, how the node
      structure is chosen for a letter with no Regular counterpart
      (italic a e f g k v w y z, Greek, Cyrillic), the gate as numbers,
      the faults seen in the pilot and their fixes, what to hand back to
      the designer rather than fit. Written so that a batch of 20 is a
      Sonnet session.
      Done 2026-11-10: tool (`scripts/redraw.py`, `redraw_sheet.py`,
      `redraw_sweep.py`, tests/test_redraw.py), method
      (`docs/claude/redraw.md`, with "What may move after an install"
      and the pilot's faults). n a e o s g installed in the Italic,
      marked drawn; the Bold Italic's six and what followed approved by
      the designer on the sheets (the Bold Italic n's shallower crotch
      with them), accepted anew, the quality lists and shaping
      baselines taken with their reports' digests. Left open: the
      Bold Italic's hint zones for G and Ɠ at 35 ppem moved by 4/64 px
      though neither outline did; taken into the baseline, the cause
      not traced. The node counts quoted under phases 5-8 include
      handles, see redraw.md.
- [x] F2. Phase 3's mechanism: italic kerning from the white the italic
      shapes leave. The measure (which heights, how overhangs and
      entries count), the prototype, the sheet of 30-40 pairs against
      today's and the references, the decision. Left behind: the script,
      its test, the rule in docs/claude/spacing.md, and the list of
      what stays a hand exception and why.
      Done 2026-11-11: measure, rule, prototype and test
      (`scripts/italic_kerning.py`, tests/test_italic_kerning.py); the
      rule, the count against the references and the hand exceptions
      in docs/claude/spacing.md ("The italics' Latin kerning"). The
      computed values approved by the designer on
      `proofs/2026-11/italic-kerning-2026-11-11.pdf`
      (`scripts/italic_kerning_sheet.py`), nothing tightened past the
      upright; one wish: K y slightly tighter in the italics, a hand
      exception (spacing.md says why the rule cannot give it). Left for
      phase 3 (Opus): the rule into the generators as spacing.md
      describes, K y on its sheet, the Latin pairs test.
- [x] F3. A map of the stroking for those who change it later:
      `docs/claude/stroking.md` on `stroke_bold.py` and `fair_arcs.py`:
      the stages in order, what each constant does and what moved when
      it was changed (from FONT-DESIGN.md's record), the invariants a
      change must keep, how to test one (which sheets, which counts),
      the known dead ends not to try again. With it T4 decided switch
      by switch (settled or experiment), so that carrying it out is
      Opus work.
      Done 2026-11-11, reading and writing only (nothing run, no
      source changed): `docs/claude/stroking.md`. T4 decided there:
      ten switches settled (deleted, their values constants; with them
      make_bold's `MYIA_STROKE_OUT`, which T4's list left out), two
      kept as diagnostic arguments (the fairing, one way), the logs as
      environment; the order of carrying out and its proofs. Open
      points left there for T4's session: why `CORNER_OWN` ships at 2
      though its comment argues for 1 (γ's loop to be looked at), the
      first stroking pass that only finds knees, the stroking's work
      of 2026-10-29 missing from FONT-DESIGN.md and FONTLOG.txt.
- [x] F4. Phase 7's analysis, ahead of its drawing: the core set
      measured Regular | Bold | Old Standard Bold (counter area,
      aperture, join thickness, ball size, width gain), and from it
      what the Bold should change, per family, as numbers and as a
      trial on a e s g n o for review. Left behind: the measuring
      script, the table, the family rules proposed for make_bold, and
      in the same document how those measures carry to the Bold Italic
      (phase 8's fourth step), which cannot be tried until then.
      Written 2026-11-11, the trial open: `docs/claude/bold.md`
      (`scripts/quality/bold_targets.py`). The Bold lies inside the
      references' range in most measures and on the open side where
      it leaves it: proposed are B1 (serif gaps keep their share of
      the counter: n m h v w X Y K M), B2 (KX 1.04 | 1.02 | 1.00 to be
      seen), B3 (capital rounds inward), B4 (r's ball); joins not
      thinned. The Bold Italic's arches are the reverse: counters 24 %
      narrow. The trial sheet is made (B1 at KX 1.04, B1 with KX
      1.00, beside today's and Old Standard Bold):
      `proofs/2026-11/bold-trial-2026-11-11.pdf`. Reviewed 2026-11-11: B1
      taken and carried out (make_bold.keep_gaps); B2, B3, B4 not.
- [x] F5. T3's cause: why the runner splits ae.sc ǽ.sc ǣ.sc fl ſl
      otherwise and lands K's point on the other side of .5; the fix
      made, or specified to the line if it needs a run on the runner to
      confirm.
      Narrowed 2026-11-13, then stopped by the designer (not worth more
      time): it is not rounding at .5 nor our code. The rerun differs on
      every AMD runner with AVX-512 visible (EPYC 9V74, 9V45: 20 of 20)
      and on no other (EPYC 7763, Intel Xeons with AVX-512: 22 of 22), so
      a library picks its code by vendor and AVX-512 past arithmetic.py's
      pins; OpenBLAS (or its libgfortran) the likeliest, the stroking's
      numbers pass through it. A tolerance would not cover it (w 3 units,
      segment counts). `scripts/arith_probe.py` and the by-hand workflow
      probe.yml compare 15 stroking jobs under five pin settings. Its run
      of 2026-11-13 (43431515933): on the Intel runners and the 7763 all
      four pinned settings match this machine 15/15; on the 9V74 and 9V45
      every setting 1/15, OpenBLAS's generic kernels, numpy at its
      baseline and glibc without AVX-512 included. So no environment pin
      can fix it; what is left (libgfortran, OpenBLAS's LAPACK, the
      hardware itself) is not worth the chase. CI's reproduce step now
      only warns on AMD runners with AVX-512 and fails as before on the
      others (test.yml). Closed.
- [x] F6. Specifications for the engineering Opus will do, one page
      each in DEVELOPMENT.md or beside the code: T2 (`--only`: how the
      dependency closure is taken from builtFrom, what state a partial
      run may not touch, the equivalence test), T5 (which tables move
      where, in which order, the proof that nothing changed), T6 (the
      one key, the migration of the three present marks, what the
      generators read), phase 1's sweep (the pair sets, the measure of
      white, the list's format).
      T2's page written 2026-11-11: `docs/claude/only.md` (the
      closure from six sources, builtFrom being one and only in the
      Regular; measures such as o refused; the state; the check each
      run makes; the tests in tiers). Read from the code, nothing run:
      the timing it asks for first was not taken. T5, T6 and phase
      1's sweep are still to write (Opus, as below).
      Phase 1's sweep written 2026-11-11: `docs/claude/collisions.md`
      (the pair sets taken from the font, white measured as kern_clear
      measures it, the list's format and its test, the order). Read
      from the code, nothing run.
      T6's page written 2026-11-13: `docs/claude/drawn.md` (the key
      `org.myiadidot.drawn` in all three styles, italicSource kept as
      provenance only, draft flags review status only, make_bold
      stripping the source's marks, the four commits and the
      equivalence check). Read from the code and the UFOs, nothing
      changed.
      T5's page written 2026-11-13: `docs/claude/tables.md` (four data
      modules by style, what moves by kind and what stays, the
      generators re-exporting for the pilots and shape-grammar, the
      four commits, each proven by every line moved, every value equal
      and `make reproduce`). Read from the code, nothing changed.
      With it F6 is complete.
- [x] (in the 2026-11-22 commit: data_italic's ɱ box at x0 1460; the
      trial sheets in build/pending/ since cleared) Tried 2026-11-22, to the designer (build/pending/m-hook-trial.pdf):
      ɱ's step 1278,200 (35 units): derive.hook_path measured the leg at
      the cut before the recipe's `cuts` box took m's exit flare off, so
      ȷ's descender was set 35 wider than the leg (44 at cut 250, 52 at
      300). build/pending/hook_cuts.patch measures after the boxes (only
      ɱ passes boxes: no other letter can change). Step gone, edge runs
      on smoothly; but the whole tail is scaled across with it, so the
      descender and its curl come out narrower than before.
      Second option (build/pending/m-hook-keepwidth.pdf,
      build/pending/hook_narrow.patch): the piece placed as before, then
      drawn in to the leg's width at the cut and widening back to its
      own over 300 units below (smoothstep); the step gone, the curl and
      tail exactly as committed. NARROW_RUN 150 also clean, 220 left a
      4.4 kink at 1265,89. The designer: both very bad, steps in the
      stroke. The real fault: the `cuts` box (1360, -BIG, BIG, 450) sliced
      the leg flat at 450 (a 37-77 unit shoulder) and left it about 100
      wide below (m's stem ~165), the 35 at 200 only its consequence.
      Mend: the box moved clear of the leg, x0 1460 (the exit stroke's tip
      lies 1493-1600, the leg at most 1423 at 450 in the box's frame); the
      hook code unchanged, no patch. One contour, checks and lint clean,
      advance 1532 kept. build/pending/m-hook-fullleg.pdf, approved by the
      designer 2026-11-22: into the batch with the curl patch.
- [ ] F7. If sessions remain: phase 5's first two batches done on Fable
      (the rest of a-z, then A-Z), to find the cases redraw.md does not
      yet cover while the model that wrote it is still there; and the
      Italic against the Regular measured for phase 6's sheet.
      First batch (the rest of a-z) done 2026-11-11 and committed: b c d
      h ı ȷ k l m p q r t u v w x y z redrawn, f with a hook below and its
      ligatures; the faults the tests found mended (docs/claude/redraw.md,
      "After the batch of 2026-11-11": ỵ, the drawn k x m's widths, the
      repair scripts' fixtures, u's knee and entry by hand, v w out of the
      controls, ɱ joined through its leg), the five sheets rendered anew,
      baselines accepted. Open from it, for the designer: the sheets as
      rendered after the mends; the Bold Italic's ff-ligatures at 100 not
      yet seen; ſſj to look at again; ƴ's dot below now beside its
      descender as y's; 73 Italic and 76 Bold Italic glyphs accepted as
      followers of the redrawn letters without a sheet of their own (lists
      in the commit); the Bold Italic's ɱ's two doubled nodes (older).
      Second batch (A-Z) done 2026-11-12 and committed: 23 capitals
      redrawn (I O Q not: redraw.md), ⱳ's arm, the Bold Italic's capitals
      accepted, the followers' faults mended (redraw.md, "The second
      sheets, seen 2026-11-12"). Open from it, for the designer: the
      mends as rendered (proofs/2026-11/bold-italic-followers-mended-2026-11-12.pdf,
      proofs/2026-11/italic-followers-mended-2026-11-12.pdf: g.sc ǥ.sc ₵ ₿ ы.sc
      psi.sc у.sc Ʌ; their accepted marks withdrawn until seen); O and Q
      want drawing.
      The Bold Italic's hooks of Ƙ Ƴ Ʋ (and ƙ.sc ƴ.sc ʋ.sc) done
      2026-11-12, chosen on proofs/2026-11/bold-italic-hook-arms-2026-11-12.pdf:
      Ƙ Ƴ version C, Ʋ version D (make_bold.CURL_ARM).
      O and Q drawn 2026-11-12 (`scripts/draw_oq.py`), approved and
      installed; not committed: small caps moved after it, the causes
      traced and the Italic's mended in the generator (`sc_late`,
      docs/claude/redraw.md, "O and Q drawn"); waiting for the
      designer's review of the late sheets, then baselines and commit.
      (Approved and committed 2026-11-12, 4fc4b058.)
      The open reviews closed 2026-11-14: the mended followers accepted
      (Ʌ in both italics; the Bold Italic's ₵ ₿ ы.sc psi.sc ǥ.sc) but the
      Italic's ₿, back to the Regular's sloped (its own recipe withdrawn);
      on `proofs/2026-11/f7-open-reviews-2026-11-14.pdf` the Bold Italic's
      ff-ligatures, ſſj and ƴ's dot below approved, у.sc's right arm
      drawn straight into its serif; the Bold Italic's ɱ given ŋ's right
      stroke and hook (`proofs/2026-11/bold-italic-m-hook-2026-11-14.pdf`, B).

- [x] F8. Outside the plan, 2026-11-15, after the brief's three items
      (redraw's gaps, phase 6's measure, the kerning measure: all in
      their documents):
      the rest of the Italic's core set fitted dry (107 glyphs: 104
      candidates as they are, the old-style 7 and ъ with one spec entry
      each, the Euro handed back for a step of its own, which the gate
      now names: `docs/claude/redraw.md`, "The rest of the core set
      fitted dry"); so phase 5's remaining batches are Sonnet's.
      The quality lists sorted by where each line is mended
      (`scripts/quality/families.py`, `docs/claude/longtail.md`): the
      families for phases 6-8 with their mends and the order. Mended on
      the way: the zone check measured the italics' lowercase from x's
      exit hook (23 lines gone from each italic list). Left by it, in
      longtail.md's order: the marks' extremes in make_italic (Opus, 65
      lines), the Italic's lighter ascender stems onto phase 6's sheet,
      the small caps' fit at drafting as a trial, the Bold's extremes
      after the designer's word.
      2026-11-16: the first two done. The marks pass through
      `with_extremes` in make_italic (quality-Italic.txt 624 -> 592
      lines, quality-BoldItalic.txt 613 -> 584; the Bold Italic's marks
      moved by up to 2 units, its Hook lost a stray node: longtail.md,
      family 1). The long stems are measured (`italic_measures.py`,
      `long stem` rows; italic.md, "The long stems"): Old Standard's
      drawing, inside the range, a question for the sheet.
      2026-11-23: the small caps' fit done (longtail.md, family 3):
      redraw holds a handle's share at smooth nodes, the Italic's
      small caps come from their fitted drafts (139 of 146), approved
      on the movers' sheets; the Bold Italic's new wobbles (19 small
      caps) wait for phase 8.

Budget (2026-11-12): F1 to F4 are done, of F6 the pages for T2 and
phase 1's sweep, of F7 both batches. The limits now:

- The week's Fable allowance: 91 % used, 9 % left, renewed Sunday
  2026-11-15 10:00. After the renewal there is one 5-hour window on
  Fable, on that Sunday, and then access ends.
- The weekly limit over all models: 49 % used; the 51 % left lapse on
  Sunday 10:00.
- The full reset is taken and used.

So the plan has three parts.

Thursday to Saturday, on Opus and Sonnet: what Fable wrote is carried
out, to find where its specifications and methods fail while Fable can
still mend them. Each session writes its gaps to
`docs/claude/open-for-fable.md`: the case, what the document said,
what was missing. In this order:

- Sonnet: one batch of phase 5 outside a-z and A-Z (Greek or Cyrillic
  italics, where no Regular counterpart gives the node structure), by
  `docs/claude/redraw.md`. The test of whether a batch is a Sonnet
  session.
- Opus: phase 3, the rule into the generators as
  `docs/claude/spacing.md` describes, K y, the Latin pairs test (done
  2026-11-12; the gap found, the guard lost with a dropped pair, in
  spacing.md and open-for-fable.md).
- Opus: T4 by `docs/claude/stroking.md`, with its three open points
  (done 2026-11-12: the open points answered there).
- Opus: T2 by `docs/claude/only.md` or phase 1's sweep by
  `docs/claude/collisions.md`; both were read from the code with
  nothing run, so they are the likeliest to be wrong somewhere
  (the sweep done 2026-11-13; its two gaps in open-for-fable.md).
- Opus, after these: F5 (with the runner, or the tolerance alone and
  the split glyphs listed as known), F6's pages for T5 and T6. Neither
  needs Fable.

Before Sunday, the designer's review of what is open under F7, since
what is rejected after Sunday goes to Opus: the two sheets of mended
followers of 2026-11-12, the Bold Italic's ff-ligatures at 100, ſſj,
ƴ's dot below, and whether O and Q are drawn by hand or by Fable.

On Fable:

- With the 9 % of this week, one item at most, reading and writing
  only, nothing run and no sheet: the specification of phase 6's
  measure (the Italic against the Regular: what is measured, the
  sheet, the gate), the last part of F7 and the only method still
  without a document. Opus writes the script from it.
- The window on Sunday, in this order: the methods mended from
  `docs/claude/open-for-fable.md`; what the designer's review
  rejected; O and Q, if they are Fable's.

How these sessions are run, so that they do not go the way of F1's:

1. Files before sheets: the rule and the script are written and
   committed before a sheet is rendered, so that a session that runs
   out leaves the mechanism behind.
2. The loops off Fable: pair measurements, the reference fonts'
   numbers, rendering the sheets, `make test` and `make reproduce` go
   to font-measure and font-runner. Before a session an Explore agent
   gathers what it needs from the sources and the history into one
   file, and Fable reads that.
3. One review round per item: what is rejected after it is written
   down as an open point for Opus, not worked through on Fable.

### Which model after that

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

## Phase 0: close the present state

Model: Sonnet; the CI step with F5.

- [x] Commit the staged Bold Italic m-family work (m т ɯ ᵯ ɰ ɱ ſh, proof
      `proofs/2026-11/bold-italic-m-family-2026-11-10.pdf`); let the hook finish.
      (In 120800ac.)
- [x] `scripts/sync_check.py`: no "(conflicted)" copies, no lost glyphs.
      (Clean 2026-11-13, before and after the rebuild.)
- [x] CI green (T3 in the tooling track): `make reproduce` fails on GitHub's runner since cb9b7dac
      (12 Bold Italic glyphs: K Κ Ķ Ǩ Ḱ Ḳ Ḵ at (1193, 1170), ae.sc ǽ.sc
      ǣ.sc, fl, ſl). First choice: make the rounding deterministic where a
      point lands on .5 and where the segment splits; second: a one-unit
      tolerance in `scripts/check_reproducible.py`. (DEVELOPMENT.md)
      Closed with F5 (a078bce4): neither, the cause is AMD runners with
      AVX-512; CI's reproduce step only warns there.
- [x] Rebuild all formats (`make fonts`): `fonts/ttf` and `fonts/webfonts`
      are of 2026-10-26, the OTFs of 2026-11-09. Rebuilt 2026-11-13.
- [x] `make test` and `make qa` on the rebuilt fonts; note the state here
      as the starting line for the phases below.
      Starting line, 2026-11-13 (at 1ad1969e): `make test` 466 passed,
      9 skipped. `make qa` failed first on fontbakery's
      transformed-components in the italic TTFs: т.loclSRB's bar is the
      macron stretched x1.84 (make_italic.serbian_bars), the TTFs of
      10-26 predated it. Mended in the build, not the UFO: the unhinted
      TTF decomposes transformed components (fontmake's
      DecomposeTransformedComponentsFilter; only that glyph changes, the
      same outline). Then fontbakery 0 FAIL; WARN, OTF and TTF alike:
      ligature carets (2), unreachable glyphs (4), spacing marks in the
      mark class (4), post.italicAngle (1), math sign widths (2), no soft
      hyphen (4); TTF only: contour counts (4). Reports
      `build/qa/fontbakery-{otf,ttf}.md`.

## Phase 2: missing kerning

Model: Sonnet, the measuring by font-measure.

Unkerned today in every style (advance difference 0): `Ty` `Tw` `A“` `“A`
`L“` `7.` `’s` `Kr` `Ra` `Gi` `»W`. `Ty` `Tw` `A“` leave visible holes.

- [x] Inventory (2026-11-13): 336 requested pairs measured against Charis
      and Libertinus (gap over n n, a scratch script after pairs.py:
      build/quality/pairs-requested-Regular.txt) and again with
      italic_kerning's share (white over the case's own rhythm, the
      measure of the italic rule and test_latin_pairs). The two disagree
      in direction for R v w y, R O Q, A“ A", 7. 1. 1, and W v w: no pair
      was set on one measure alone.
- [~] Set in the Regular by group (2026-11-13), absolute values, where both
      measures and the references agree: A ’ ” -272 to -132; V a -160 to
      -112, V o c e d -192 to -162 (V à V è with them), V v w -40 (new);
      W given its own left group (public.kern1.W, split from V's, V's pairs
      copied): W a -20, W o c e d -60, W à 0, W è -36, W u -22, W g -80;
      Y v w -170 to -110, Y y -152 to -105. The italics follow by the rule,
      no hand exception needed. Left open for the designer (sheet:
      `proofs/2026-11/kerning-phase2-2026-11-13.pdf`, last pages of each style):
      - spacing, not pairs: ' and ” are loose before every stem capital
        (H B D E N P, by about 0.1 of the rhythm), G is tight before every
        lowercase (n o a e i): sidebearings of ' ” and G, not D or i pairs;
      - (which measure decides: spacing.md, "One measure for Latin
        kerning", 2026-11-15: the share, confirmed the same day by
        `scripts/quality/pair_measures.py`; its tools are Opus's, then
        these are Sonnet's)
      - the measures disagree: R v w y, R O Q, A“ A", L“ “A, 7. 1. 1,
        W v w p q m (gap measure: too loose; share: in range or tight);
      - T y w v (T's x-height serif on its right arm), T u p z m n r (the
        gap measure asks +250 to +400, which is T's bar, not the pair);
      - guillemets: «A »W T» «T «V »V «Y »Y (Charis and Libertinus differ);
      - W before capitals and punctuation, measured for the first time
        once W had its own group: W, WA WJ WO WÆ Wj tight in the Regular
        and the italics (tests/data/latin-pairs-*.txt list them); the share
        asks 140-340 units, too much to set unseen;
      - 41 pairs without shared ink height (quote before or after a round
        lowercase, ’ s): need an ink-to-ink measure;
      - K R X before rounds and v w y beyond the R ones: not set.
- [x] Sheet of words per family, four styles:
      `proofs/2026-11/kerning-phase2-2026-11-13.pdf`; `make diffenator` and
      `make regress` read, shaping baselines accepted with the report's
      digest (2026-11-13).

- [x] `Üb` (the designer, 2026-11-13, on the pangram page of samples.pdf,
      "Falsches Üben von Xylophonmusik"): looks bad in almost any style;
      the diaeresis touches the b's ascender in the italics, and it is not
      good in the Regular and Bold either. Look at Ü and the other
      capitals with diaeresis, acute and the like before an ascender
      (Üb Üd Üf Üh Ük Ül Ó… and the Greek and Cyrillic kin), by
      `make collisions`' measure and by eye, in all four styles; mend
      through the guard/kern_clear route, not by hand in a generated style.
      Done 2026-11-13: not the accent but U's top serif before b's (Ub as
      Üb), and every capital with a top serif before an ascender: the
      italics' serifs met (U J N V W Y b: 1-3 units), the Bold's U b had
      28 (H b 96). kern_clear.ascender_entries + ASCENDER_CLEAR 60, measured
      every way above the x-height (spacing.md); Italic U b +72, V +82,
      Y +98, Bold U b +34, N +40, the Regular only V W Y +2 (its U b keeps
      87). Before | after and candidates 30/40/60:
      `proofs/2026-11/ascender-clearance-2026-11-13.pdf`. Open:
  - [x] the Regular's U b keeps 87 units (H b 120): the designer found it
        "not good" too; a looser ASCENDER_CLEAR (80-120) would reach it,
        and V W Y with it (see the sheet's candidates).
        Decided 2026-11-14: 87 stays, ASCENDER_CLEAR stays 60 (sheet of
        60/80/100/120: `proofs/2026-11/ascender-clearance-regular-2026-11-14.pdf`).
  - [x] the italics' Į (Iogonek) stands about 160 units right of I at
        the same advance (bounds 131..1097 against -29..923): a glyph
        fault; the rule now gives it about +200 before every ascender.
        Done 2026-11-13: Old Standard's own Į stood 84 right of its I
        (the only precomposed letter so); make_italic sets it on I
        (data_italic.OS_SHIFT, I's anchors: TopCap 709 -> 680). Į b +36
        (I b +28), Bold Italic +18; į.sc with it. Sheet
        `proofs/2026-11/iogonek-italics-2026-11-13.pdf`.
  - [x] the same family below: capitals before accented lowercase (U ȉ,
        T ï, Ví): the lowercase accent over the capital's serif, which
        neither this rule nor the sweep measures.
        Done 2026-11-13: about 550 pairs a style came within 20 units,
        nearly all a narrow i/ι under a wide mark (ȉ ǐ ĭ ῖ ἶ ϊ ΐ);
        against Charis and Libertinus Myia is in range but for the
        Bold's N ǐ 8, U ǐ 0 (both 90-130). kern_clear.accent_entries,
        ACCENT_CLEAR 40 (GUARD's white), measured every way above the
        x-height: Regular N ǐ +32, H ȉ +104, Γ ῖ +22; Bold U ǐ +72.
        Sheet with candidates 20/40/60:
        `proofs/2026-11/accent-clearance-2026-11-13.pdf`; the designer chose 40
        (2026-11-14). Left open, found on the way:
    - [x] f before accented i (fî in French "fît", fï fì fǐ): the hook
          meets the mark in the upright styles (0 units); Charis touches
          too, Libertinus substitutes f.short. A contextual f, not kerning.
          Done 2026-11-14 (the designer chose the contextual f): f.short
          ff.short, the hook x0.6 (0.7/0.5 looked the same at reading
          sizes: `proofs/2026-11/f-short-candidates-2026-11-14.pdf`), calt
          caltShortF before every Latin lowercase letter f comes within
          40 of (î 184, ï 82, ľ 83 now); ǐ ĭ ȉ kerned apart (ȉ +146).
          Left: f.short takes f's glyph kerning only through kern_clear
          (t f -45 is not t f.short).
    - [x] pinyin ǖ ǚ ǜ Ǖ Ǚ Ǜ are missing (Ǘ ǘ are there): composites
          (not in scripts/coverage.py's TARGET, as it turned out). Done
          2026-11-14 with the batch of phase 11's composed letters.

- [x] `Wo` (the designer, 2026-11-13): the gap looks too big. W's own
      group (3017a0aa, W apart from V) set W o/e/c at -60 (Bold -62) from
      V's -192 (Wa -160 -> -20). Nearest ink, units at Myia's cap height:
      Regular W o 395 (V o 392; Libertinus 342, Charis 389, Old Standard
      396), Italic 439 (Libertinus 291, Charis 364: both tighter), Bold
      407 (353, 384), Bold Italic 437 (331, 363). The italics are loose by
      the reference rule; the upright's look is W's open area, which
      nearest ink does not see: a sheet of W o e a at -60/-100/-140 to
      choose on.
      Chosen 2026-11-14 on `proofs/2026-11/w-lowercase-2026-11-14.pdf`: W c -140,
      W a -80, W u -80 (the Bold x1.04, the italics by the rule).
      The italics keep the rule's values though W u (and the Bold Italic's
      W c) come out tighter than the five reference italics
      (proofs/2026-11/w-italics-2026-11-14.pdf; latin-pairs lists).

- [x] Qu (dlig Q_u), the tail below the O: a redesign asked of Fable
      (2026-11-14: steeper neck, the swash leaving level at the crotch,
      thinning to a hairline needle; with and without an upturned end),
      set beside the present one on `proofs/2026-11/qu-tail-2026-11-14.pdf`. The
      designer kept the present tail (QU_TAIL unchanged).

## Phase 3: the italics' own kerning

Model: the mechanism is F2; after it Opus for the test, Sonnet for the sheets and exceptions.

The Italic carries the Regular's values unchanged (`Av` −128, `To` −108,
`Wa` −160, `Ye` −204 in both), the bolds the same x1.04, though the italic
letters are another design with other sidebearings and overhangs. Greek
and Cyrillic are already measured per style; Latin is not.

- [x] Measure: `scripts/quality/pairs.py Italic` and `BoldItalic`
      calibrated by each style's own n n / H H, as `greek_pairs.py` does;
      list the Latin pairs outside the references' range.
      Done 2026-11-14 (`make pairs` on fonts rebuilt from a694d018's
      sources; every pair outside the range, with its distance:
      build/quality/pairs-rows-STYLE.txt). 294 frequent lowercase pairs.
      What it shows is spacing, not missing kerns:
      - Italic: nothing past 0.15 n-gaps. About 100 pairs (o e p r w v
        against stems and rounds) sit 0.00-0.05 under the references'
        lowest, all in one direction: n n is a little loose for the
        rest of the lowercase, a matter of sidebearings, not pairs.
      - Bold Italic: the same uniform tightness, deeper (to -0.11), and
        three letters of their own: t sits right in its advance (left
        tight: it dt -0.16, nt mt lt -0.12; right loose: tn +0.15, tr
        +0.10, tu ti +0.08); f's left is tight (df -0.29, nf -0.23, of
        -0.18); r's right is tight (rh -0.17, ra -0.10). Th (-0.85) is
        the measure's blind spot (T's stem, not its bar), as in phase 2.
      - Bold, and the Regular it comes from: t's right loose (Bold tn
        +0.15, tu ty +0.13, tt +0.14; Regular among the loosest: kt tM
        at ty tw tz tr tn).
      Proposed, for a sheet before any change: t's sidebearings in the
      Regular (the Bold follows), and t f r in the Bold Italic's
      generator data; the italics' n against the rest of the lowercase
      left for phase 6 (the Italic's harmonisation).
- [x] Decide the mechanism before the values (one source of truth;
      decided 2026-11-11, F2: docs/claude/spacing.md; to carry out:
      the rule into make_italic.py and make_bold.py, K y by hand; done
      2026-11-12, K y -30, approved on
      proofs/2026-11/italic-kerning-in-generators-2026-11-12.pdf): the
      Regular's kerning scaled per pair by the white the italic shapes
      actually leave (computed), with `ITALIC_KERNING` and
      `ITALIC_BOLD_KERNING` holding only reviewed exceptions. A design
      decision to settle on a sheet of 30-40 pairs first.
- [x] Re-proof the Bold Italic's hand-set positive kerns in
      `ITALIC_BOLD_KERNING` (`scripts/make_bold.py`, about line 940): they
      predate or straddle the stroked outlines. `G r` +121 leaves a clear
      gap in "Größe"; look also at `g a` +89, `u f` +92, `i f` +75,
      `a y` +67, `a f` +66, `w a` +57, `v a` +50. Delete those the stroked
      letters no longer need.
      Done 2026-11-14: each measured with and without its value (share
      against five reference italics, pairs.py's gap against three); the
      designer chose on `proofs/2026-11/bold-italic-hand-kerns-2026-11-14.pdf`:
      G r 90, a y dropped, f t -30, u t 60. Kept: w a g a i f a f v a u f
      R e (still needed on both measures), g h +43 (still a little tight),
      f r -95 (the measures disagree).
- [x] Add a Latin pairs test like tests/test_greek_pairs.py: a listed
      pair may not get further off. Done 2026-11-12:
      tests/test_latin_pairs.py, the italics against five reference
      italics (italic_kerning.outside), lists latin-pairs-Italic.txt and
      -BoldItalic.txt (all too tight; `update_test_data.py --latin`).
- [ ] Sheets, `make diffenator`, baselines.

## Phase 4: figures

Model: Opus for the default's change in space_figures.py, Sonnet for the rest.

- [x] Decide the default: today lining and tabular, so dates and numbers
      in running text set loose, most of all in the italics. Recommended:
      proportional lining by default, `tnum` for tables (a change in
      `scripts/space_figures.py`'s generated block and in README's feature
      table; old documents reflow, so before 0.900 or never).
      Decided 2026-11-14 by the designer: proportional, as the Didot kin
      (GFS Didot, Bodoni Moda, Libre Bodoni; Charis, Libertinus, EB
      Garamond and Old Standard default to tabular). The default glyphs
      are the proportional ones (the .pf gone), zero.tf ... the tabular
      ones, centred in the 0's width (the Regular's tabular 1 7 5 moved
      15-27 units from where they were drawn in the cell). The optical fit
      left the 1's and 4's foot serifs outside the advance (11 41 fused,
      H1 touched; so under pnum since it was made): a floor across the
      foot band, I's mean side, chosen on
      `proofs/2026-11/figures-feet-2026-11-14.pdf` (Regular 1 629 -> 876, 4 852 ->
      936, 2 +32). Sheet of the change: `proofs/2026-11/figures-proportional-2026-11-14.pdf`.
- [x] Italic lining figures against the italic capitals: `1` stem 188
      against `n` about 175 across; they read darker than the words
      around them in lowercase text. Measured 2026-11-14 (deslanted, at
      mid-height): the italic n is 191 now, the 1 188, H 183 (1/H 1.03,
      references 0.94-1.00; 1/n 0.99, references 0.96-1.25); the Bold
      Italic's 1/H 1.00 as every reference. The 1 stands with the
      capitals at their weight; nothing to change. What read as dark was
      where it stood: right of the letters (next item).
- [x] The lining figures' sides (2026-11-14): measured as pairs against
      seven references (`scripts/quality/figure_pairs.py STYLE`), what
      looked like missing kerning was spacing: equal optical sides set
      the figures 0.2 H-gaps tighter than every reference and the open
      sides (4's left, 7) too close. Each side now the 0's base plus
      `data_regular.FIGURE_SIDES`, chosen on
      `proofs/2026-11/figures-sides-2026-11-14.pdf` (Regular: rhythm 0.90 ->
      1.09, references' median 1.10; every side within 20 units). The
      Bold's drawn 4 refitted by hand to the same rule.
- [x] Per-style figure sides (2026-11-14): the Regular's table, over
      the 0's, left the italics' figures about 95 units right of their
      letters (judged upright the italic letters stand left in their
      advance; Italic 0 o 0.46 H-gaps, references' median 0.75, 1 H 0.78
      against 1.21, H 1 1.36 against 1.19), which figure-figure pairs
      cannot see. `figure_pairs.py` has an absolute fit now (pair gaps
      over the cap height, figures beside H O n o too); the italics take
      a table each over the H's (`data_italic.ITALIC_FIGURE_SIDES`,
      `data_bold_italic.BOLD_ITALIC_FIGURE_SIDES`), every side within 2
      units of the fit. "Bold Italic tighter than every reference" was
      its loose capitals (H H 0.32 of the cap height, references
      0.22-0.25): over the cap height its figures were in range. The foot
      floor dropped for these tables (the designer, on
      `proofs/2026-11/figures-italics-2026-11-14.pdf`): it held the 1 and 4
      23-58 units wider than the fit; the feet stay 125 units or more
      apart. Left: the Bold Italic's capitals' own spacing (H H 0.32)
      for phase 3's or a later look; the Regular and Bold could take the
      same over-the-H rule (it would move the Bold's 2, whose foot the
      per-side floor would push 22).
- [x] Figure kerning after the sides (2026-11-14), in the Regular (the
      Bold x KX, the italics by their rule): 5 1 -65, 5 7 -60, 5 2 -45,
      7 1 -50, 7 3 -40, 7 before . , -70, 2 before . , -35 (`figure_pairs.py`'s
      rest, the period's against the other figures': Myia's period
      stands looser after every figure, -38 to -57 of the references'
      median, a matter of its own). The Italic's 7 1 (-47 by the rule)
      and 2 , (-35) fell just outside the reference italics: hand values
      -5 and -38 in ITALIC_KERNING; the Bold Italic's 7 1, unkerned, is
      listed in latin-pairs-BoldItalic.txt (tight only over its loose
      H H). The en dash before 3 and 5 measures
      near but looks as GFS Didot's: left. Old-style figures (`--osf`):
      no case, the references' own forms disagree; the Regular's are
      reviewed drawings (2026-11-09).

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
      - [x] everything pushed; no git worktree left; the validation
            lock unaffected (the working copy did not move). Done
            2026-11-22.
      - [x] the folder excluded from the sync, in place (2026-11-22).
            The leftover "(conflicted)" copies outside the UFOs (one in
            `.git`, four in `.ruff_cache`) deleted; `sync_check.py`
            clean, `git fsck` sound.
      - [ ] `sync_check.py` and the conflict check in `make generate`
            kept until a month has passed without a finding
            (2026-12-22), then dropped, CLAUDE.md's rule with them.
- [x] T2. A fast loop for single glyphs: `make_bold.py` and
      `make_italic.py` take whole UFOs only (the Bold Italic about 5 min
      40 s).
      Specified 2026-11-11 (F6): `docs/claude/only.md`, to carry out
      in its order. Its step 0 comes first: the runs timed with the
      stroke cache warm, which this figure predates; under a minute
      each, `--out` (the whole run into scratch) and the sheet are all
      of T2, and the closure below is not built.
      Step 0 and stage A done 2026-11-13. Timed on copies, cache warm,
      with the validation lock held (seconds; "changed": one node of n
      moved in the Regular and the Italic):

      | run | warm | changed |
      |---|---|---|
      | make_italic (with its smallcaps.py) | 58 | 59 |
      | make_bold Regular → Bold, smallcaps.py | 40 + 5 | 40 + 5 |
      | make_bold Italic → Bold Italic, smallcaps.py | 65 + 22 | 71 + 22 |

      The Bold Italic over a minute, so profiled (cProfile, 95 s
      under it): `kern_clear.clear` 30 s (16 of them redrawing each
      glyph's path for every pair), make_bold's slit check
      (`glyph_lint.notch_findings`) 19 s, `write` 12 s, `optical_fit`
      7 s, `space_figures` 6.5 s, `rederive` 6 s; no stroking (cached).
      kern_clear now draws each glyph once and only moves it:
      20 → 12 s in each italic generator, the kerning and its record
      identical in all four styles to HEAD's. Stage A built: `--out`,
      `make only`, `scripts/only_sheet.py`, tests/test_only.py; `make
      only STYLE=Bold` 45 s and the Bold Italic's run, both 0
      differences from sources/. Stage B (the closure) not begun: the
      Bold Italic's ~80 s are a whole-font pass each (the slit check,
      smallcaps.py's 22 s, write), not one glyph's work, so caching
      those passes is likely the smaller step; for the designer to
      decide whether 80 s is fast enough.
      Decided 2026-11-13 by the designer: fast enough for now; T2 ends
      at stage A, the closure (stage B, `--only`) and the passes'
      caches not built unless the loop becomes the bottleneck.
      - [ ] `--only GLYPH ...`: those glyphs and what is built from them
            (lib `org.myiadidot.builtFrom` names the dependencies),
            written to a scratch UFO under `build/`, never to
            `sources/`;
      - [ ] a sheet straight from it (source style | committed | new,
            with node views, 144 pt and words at 12 pt), one command;
      - [ ] a test that `--only` gives the same outlines as the whole
            run for a sample of glyphs, so the preview cannot drift from
            the build.
      - [x] (built 2026-11-21: fontforge_inputs.redirect_drafts,
            scratch_out.drafts_for; `--only Ƥ` redrafts ƥ.sc into the
            scratch store, sources/drafts untouched) (found 2026-11-21, phase 6 step D) `make_italic.py --only
            --out` stops when a glyph asked for has small caps drafted
            from it (fontforge_inputs.READ_ONLY: "small-cap drafts to
            make again ... a scratch run does not write
            sources/drafts/Italic-smallcaps.ufo"). Ɓ Ɗ Ƥ (ɓ.sc ɗ.sc
            ƥ.sc) and Ƈ Ɠ (ƈ.sc ɠ.sc) each took a full `make generate`
            for what `--only` does in seconds. Let a scratch run draft
            into a scratch copy of the drafts store (under `--out`),
            sources/drafts untouched, so these letters can be tried
            with `--only` as well.
      - [x] (built 2026-11-21 per style, not per glyph: the hook makes
            again only the styles without a proof, stale.py unproven,
            check_reproducible.py STYLE ...; per glyph not begun)
            (2026-11-21) The commit's `make reproduce` for a small
            change: check only the glyphs whose dependencies changed
            (`org.myiadidot.builtFrom`, built_from.py), once a test
            shows such a partial check finds what the full run finds;
            the full run stays for generator-wide changes and before a
            release. Until then the full run is the safe one. (The hook
            already skips docs-only commits and runs `make reproduce`
            only for sources/ and scripts/.) On a machine with more
            cores, MYIA_JOBS set per machine above 4.
      - [ ] (not built, 2026-11-21: make_bold reads data_italic's tables
            itself, so every data_italic change reaches the Bold Italic
            anyway; it would help only for a Regular change the Italic
            does not pass on) (2026-11-21) `make generate` skips the Bold Italic when
            nothing it reads changed: after the Italic's stage,
            `stale.py` compares the Italic's fingerprints and the bold
            generator's files with the last stamp. The stamp covers
            neither kerning nor features, which make_bold also reads:
            put them in it first, or a changed kerning always runs the
            stage. (Phase 6 step D, Ɓ Ɗ Ƥ: the Bold Italic came out
            unchanged after its whole stage.)
      - [x] (built 2026-11-21: `make generate STYLES=auto`, stale.py's
            per-style stamp and REACHES, tests/test_stale.py;
            docs/claude/commands.md) `make generate STYLES=...`, chosen from what
            changed: data_italic.py or make_italic.py → Italic and Bold
            Italic; data_bold.py → Bold; data_bold_italic.py → Bold
            Italic; derive.py, shared modules or a Regular glyph → all.
            Every step D run rebuilt the upright Bold, which none of its
            changes could reach, sharing the cores with the Italic.
      - [x] (built 2026-11-21: stale.py's proof and `proven`, the hook's
            run-checks; docs/claude/tests.md; the designer took the
            trade) (2026-11-21) The commit's `make reproduce` right after a
            `make generate` on the same inputs: `generate` records a
            hash of the UFOs it wrote beside its stamp; when sources,
            generator files and the generated UFOs all still match, the
            hook takes that run as the proof instead of making the
            styles again. Lost: the check that two runs agree (nearly
            always so on one machine); kept by a full reproduce before
            a push or on another machine (T3).
- [x] T3. (closed with F5, 2026-11-13: the cause is AMD runners with AVX-512, no pin or tolerance covers it; CI's reproduce warns there) Reproduction across machines (phase 0's CI step, here in
      full). Recommended: a one-unit tolerance on point coordinates in
      `scripts/check_reproducible.py` (a unit is 1/2048 em), node
      counts and structure still exact; the segment split of ae.sc
      ǽ.sc ǣ.sc fl ſl made deterministic, since a tolerance cannot
      cover a differing node count. The alternative, the generators in
      a pinned container locally and in CI, only if the tolerance
      hides a real difference.
- [x] T4. The experiment switches out of `scripts/stroke_bold.py` (14
      environment reads: `MYIA_G2`, `MYIA_G2_LINES`, `MYIA_FAIR`,
      `MYIA_ONE_WAY`, `MYIA_BLEND`, `MYIA_SPLIT`, `MYIA_CORNER_*` ...):
      a variable left set in a shell changes the generated font
      silently. Decided switch by switch 2026-11-11 (F3):
      `docs/claude/stroking.md`, "T4: the switches, decided", with
      the code change for each and the order; to carry out as written.
      - [x] each one: settled (delete the switch and the dead branch)
            or still an experiment (an explicit argument of the
            function, set by a pilot script);
      - [x] kept as environment: only what does not change outlines
            (`MYIA_JOBS`, `MYIA_STROKE_CACHE`, the logs);
      - [x] `check_reproducible.py` refuses to run with an unknown
            `MYIA_*` variable set.
      Done 2026-11-12: ten switches and make_bold's `MYIA_STROKE_OUT`
      deleted, `fair` and `one_way` keyword-only arguments of
      `embolden_by_strokes`, `stroke_cache.KNOWN` the one list, `make
      reproduce` unchanged; `tests/test_stroke_switches.py`.

### Alongside the phases

- [ ] Checks for what the designer found by eye on 2026-11-27 (asked: "do
      all of those"). Done with the tails commit: `make_bold.finish_recipe`,
      the passes after a recipe's build, shared by rederive and only_glyph
      (the trial had lacked smooth_curves); the dumped frame stamped with
      its source's digest and the generator files' hashes
      (`make_bold.frame_stamp`), only_glyph warning by name what changed;
      `recipe_bands.Tail` refusing a run that is no stem (0.6-1.4 of o's);
      `tests/test_recipe_bands.py`, the tails' rule (the stem straight from
      the line's top to -40 within 3 units: HEAD failed Ʈ ɖ ɽ.sc ʈ.sc Ɽ, and
      it found ɻ's cut box trimming the stem). A generic check of every
      recipe's stems against its base was tried and dropped (bowls taken
      for stems, columns running on into curls): each family's test
      instead, as it moves to bands.
      Open, in order:
      1. [x] (done 2026-11-27: `scripts/degenerate.py`, moved from
         quality/; `mend` in derive.py, smallcaps.py and
         make_bold.finalize, `--fix` run once on the four UFOs for the
         drawn glyphs (35 Regular, 53 Italic, 23 Bold, 74 Bold Italic),
         each mend proven to draw the same segments; glyph_lint's kinds
         zero, unsmooth (held at none) and stub (the sliver of this note,
         renamed: glyph_lint has a sliver; listed). Every generated style
         came out as HEAD plus the mends, nothing else (scratch runs
         compared glyph by glyph), once make_bold.rederive counts only the
         ink's kinds (glyph_lint.INK_KINDS): with all kinds its fault count
         chose other builds for Ƙ ɭ Ⱳ ⱳ ц щ.loclBGR and ƴ. Uncovered:
         ʈ.sc's zero segment hid a 5-degree kink at 500,48 (quality list,
         for the retroflex tails' next pass)) `scripts/quality/degenerate.py` (built, not wired): zero-length
         segments, lined-up nodes not marked smooth, curves under 16 units
         between corners. On HEAD: Regular 48 glyphs, Italic 90, Bold 59,
         Bold Italic 138 (T's 732,1352 among them). The first two are mended
         exactly (no visible change): a finishing pass in the generators and
         `--fix` for the Regular, then the lint holds them at zero; slivers
         into glyph_lint as a kind with its list (some are drawn serif
         corners). One commit, `make diffenator` over all four styles.
      2. [x] (runs built 2026-11-27: `curvature.py` reads each run turning one way
         (lines inside, an inflection ends it) as radius per 10 degrees against
         the source's run, log((r+100)/(r_src*sx+100)) off its straight trend
         by 0.7 listed; tests/test_curvature.py; `--sheet`. Bold Italic 108
         finds in 89 glyphs (the T family among the first ten: 738,1352, r 79
         against 441), Bold 96 in 79; sheets
         build/quality/curvature-{BoldItalic,Bold}.pdf; all accepted by the
         designer 2026-11-27, now baselines curvature-Bold.txt and
         -BoldItalic.txt that only shrink, tests/test_curvature.py)
         `scripts/quality/curvature.py` (prototype): curvature jumps at
         smooth joins (none in T: stroke_bold refits G2) and flat spots
         inside a curve (T's long bracket piece 0.43 inside against 2.48 at
         its ends; the Italic's 2.4 at most). Per curve it lists 395 Bold
         Italic glyphs and, filtered by turn, loses T (its flat piece hardly
         turns: the turning crowded into its neighbours). Next: read a
         whole smooth run (bracket to stem) and compare its curvature
         profile with the source's run; sheet of the top finds for the
         designer before any list.

- [ ] One sheet of the 36 italic composites whose parts keep the
      Regular's vertical offsets (`: ;`, `÷ ±`, inferiors, denominators)
      for the designer (`docs/claude/collisions.md`, its last section);
      nothing moves without it. The low quotes `„ ‚`, found with them,
      are done (2026-11-16: `ITALIC_STANDS_AS`, FONTLOG).
- [x] The guard's result held by a test (specified 2026-11-16:
      `docs/claude/collisions.md`, its last section). Opus or Sonnet:
      the kept-keys and held-white assertions in
      `tests/test_collisions.py` (no font change), then `guard`
      measuring positive pairs too (kerning changes: its own commit).
      The unkerned pairs under GUARD are counted there by kind; the
      families among them wait for the designer to name them.
      The two assertions done 2026-11-16 (`test_guard_keys_kept`,
      `test_guard_white_held`; strict, no list: the pairs short of
      GUARD were kern_clear's Ink entries, collisions.md). The positive
      pairs done 2026-11-16 (collisions.md: ogonek before j's kind, ζ
      before the breathing capitals, loosened only). The families of
      point 2 wait for the designer.
- [x] T5. Data apart from machinery in `derive.py`, `make_italic.py`,
      `make_bold.py` (about 2,900 lines each; make_bold 62 module-level
      tables beside 40 functions, a dozen imports inside functions
      around circular dependencies). Recipes, kerning tables,
      sidebearings, keep-whole and rebuild lists into data modules per
      style (Python, the aligned tables kept by hand as now), the
      machinery importing them. One generator at a time, each move a
      commit that `make reproduce` shows changes nothing. Before
      phase 3 for the kerning tables, before phase 7 for make_bold's
      recipes.
      Specified 2026-11-13 (F6): `docs/claude/tables.md`, to carry out
      in its order (after T6, whose page cites these files by line).
      Left by it for later: the cycle of functions between make_italic
      and make_bold (a module of what both use, its own proof).
      Done 2026-11-13 in four commits (make_bold, derive, make_italic,
      the imports and pointers): `scripts/data_regular.py`,
      `data_italic.py`, `data_bold.py`, `data_bold_italic.py`, each move
      proven by every line moved, every value equal and `make reproduce`;
      `tests/test_data_modules.py`. derive went before make_italic (its
      BIG); what else differed is at the end of tables.md.
- [x] T5b. The cycle of functions between the generators: make_italic's
      top-level import of make_bold's `mark_like`, `redraw`, `write`,
      `WHOLE_KEY`, make_bold's function-local imports of make_italic's
      functions (`round_corner`, `straighten_run`, `build_own`,
      `level_gain`, `capital_width`, `uncrossed`, `recipe_scale`,
      `serbian_bars`, `serbian_gje`). A module of what both use, a
      machinery move with its own proof (docs/claude/tables.md).
      Done 2026-11-27: make_bold's write path (`WHOLE_KEY`, `mark_like`,
      `redraw`, `refit_horns`, `round_smoothly`,
      `separate_breve_grave_stacks`, `finalize`, `write`) moved verbatim
      into `scripts/style_write.py`; make_italic imports it and no longer
      make_bold, make_bold imports make_italic's nine functions and
      `SOURCE_KEY` at the top. One way now, no cycle. Proven as T5 was
      (docs/claude/tables.md, "T5b").
- [x] T6. One mark for "drawn and kept": today the Italic's
      `org.myiadidot.italicSource` = "drawn", the bolds'
      `org.myiadidot.drawn`, and a cleared draft flag freezes an Italic
      glyph too. With about 250 drawn core glyphs a style: one key, one
      tool (`scripts/drawn.py` for all three styles, date and reason),
      the generators reading only that; docs/claude/quality.md and
      CLAUDE.md follow. Before phase 5's first batch is marked.
      Specified 2026-11-13: `docs/claude/drawn.md`. Done 2026-11-13:
      the Italic's 114 kept glyphs carry `org.myiadidot.drawn`,
      make_bold strips the source's marks, every reader goes through
      `drawn.is_drawn`; what differed from the page is at its end.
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
      | r_hook.fair_bold_stem | make_bold, FP | B | r ɽ | test_r_hook | - |
      | bold_dots.finish | make_bold | B BI | dots of i/j kinds | - | - |
      | y_dot.y_dot_anchor | make_italic, make_bold | It BI | y | test_y_dot | y It (skipped) |
      | cyrillic_signs.redraw | make_italic, make_bold | It BI | ь ы ъ ь.loclBGR ъ.loclBGR | test_cyrillic_signs | - |
      | italic_i.install | make_italic | It | I | test_italic_i | - |
      | cedilla | FP | It B BI | Cedilla | test_cedilla | - |
      | t_slash | FP | BI | Ⱦ | test_t_slash | - |
      | sc_feet | FP | B BI | m.sc v.sc w.sc k.sc x.sc | - | - |
      | j_bar | FP | BI | ɉ | test_j_bar | - |
      | i_bar_dot | FP | It B BI | ɨ ɉ ʝ ⁱ ʲ ᶤ (BI: ɨ) | - | - |
      | dollar_bars, dollar_drawing | FP | BI | $ | test_dollar_* | - |
      | aleph | FP | B BI | ℵ | test_aleph | - |
      | symbol_joins | FP | B BI | № ™ | test_symbol_joins | - |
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
      - [x] Scripts run once whose result is kept in the UFOs, called by
            nothing (no generator, Makefile target, tool or test):
            kept as records, decided by the designer 2026-11-27, each
            marked "RECORD, not part of the build" at the head of its
            docstring: p_hook_join, italic_smallcap_repairs,
            italic_yu_smallcap_repair, italic_gamma_glottal_smallcaps,
            italic_greek_smallcap_repairs, bold_italic_b_q_smallcaps,
            hook_reference_candidates, regular_hook, regular_curl,
            f_hook, w_hook, bold_neck, italic_slashed, italic_long,
            italic_round_sc, tbar_center, draw_oq. (test_p_hook_join and
            test_italic_smallcap_repairs read the glyphs in the UFO, not
            the scripts: they stay.) A new one-off script gets the same
            mark when its result is accepted.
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
- [x] T11. (built 2026-11-22: tools/git-hooks/rerun_plan.py, docs/claude/tests.md; pytest without -x) The hook re-checks baselines only: a commit whose tree
      differs from one that passed only in `tests/data/*` runs the
      baseline tests (quality, lint, accepted, golden shaping, digest,
      hint zones), not the whole suite and `make reproduce` again
      (2026-11-22: accepting baselines after `make test` made the hook
      run everything a second time, some 15 minutes a cycle). Before T8,
      and much smaller.
- [x] T11b. (asked by the designer 2026-11-29; built 2026-11-29) The same shortcut for a
      commit that differs from a checked tree only in test modules
      (`tests/*.py`): rerun the earlier failures and the changed modules,
      not the whole suite. A test module changes neither the fonts nor
      another module's outcome; `tests/conftest.py` and any helper other
      modules import, or anything outside `tests/`, still run everything.
      Found 2026-11-29: the T12 italics commit failed one case
      (test_stroke_gate, the Bold Italic ʎ), the fix was one line in that
      module, and the hook ran the full suite again. In
      tools/git-hooks/rerun_plan.py, with tests/test_rerun_plan.py.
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
- [ ] T12. Forms against the references, systematically (asked by the
      designer 2026-11-24, after Ɦ's hook was found curled the wrong way,
      right over the counter onto the right stem, where Charis, Noto Serif,
      DejaVu, Fira and our own italics curl it left). A tool,
      `scripts/quality/reference_sides.py`, that lists candidates for a
      sheet; the designer decides each one (the reference rule: Charis and
      Libertinus agreeing against Myia = change, with the memory's
      exceptions).
      Built 2026-11-27 (renumbered from a second T11):
      `scripts/quality/reference_sides.py`, `tests/test_reference_sides.py`,
      docs/claude/commands.md. Read from the UFOs, all four styles against
      the same style of Charis and Libertinus, deslanted, every font at
      1000 units; the system's Noto Serif (not pinned) stands in only where
      one of the two lacks the letter, never outvoting their agreement.
      Two measures: the prototype's (build/pending/refside.py: a recipe
      letter's growth past its base's box per side, and its lean), and a
      raster test for every letter, figure and symbol (32 px in its own
      box against each reference drawn, mirrored, upside down, turned;
      flagged when nearer every reference's transform by 0.03 and within
      0.30 of it). Small caps through features.fea and the references'
      smcp/c2sc: 258 judged by the raster test, none flagged; no recipe
      small cap has two references (Libertinus and Noto lack them).
      `--sheet`: a PDF per style, five candidates a page, Myia then the
      references, the base in grey. About 10 s for all four styles.
      First run (2026-11-27): Regular 26, Italic 35, Bold 26, Bold Italic
      24 candidates (`build/quality/reference-sides-STYLE.txt` and .pdf).
      Families: middle tildes ᵬ-ᵵ ᵳ ɫ Ɫ (the references' tilde out left
      or right where ours stays inside), bars and strokes ɉ ᵽ ƚ ғ Ⱦ ⱦ,
      hooks and curls Ɠ Ƴ ƴ ƈ Ɲ Ɓ Ƥ ƭ ʄ, the Italic's retroflex tails ɖ ɭ ɳ
      (ours inside the base's width, the references' out right), ʂ (our hook out
      left), Ʝ (tail far lower), ɬ Ɬ ɞ ʘ ɸ, the Italic's turned ʍ ʎ, Ʒ
      (not below the line in the Italic), currency lines ₦ ₱ ₮ ₸ ₽ ₿ (the
      lean: weak). Raster: Italic Δ ∆ (thick stroke on the left; the
      references' on the right), Bold ф (stem far below, little above);
      noise it is known for: Italic ѵ, Bold Ƭ ǫ, Regular λ ƛ, Bold Italic
      ꭓ (a point or stem off centre the other way reads as mirrored).
      The box stays coarse (ǂ against a deslanted |; Ɦ was caught for a
      muddy reason before its mend).
      Still to do: the candidates sorted with the designer from the
      sheets: design (dated verdict, kept), or mended in the recipe; then,
      if the verdicts make it worth it, the accepted ones as a list that
      only shrinks, as the curvature runs.
      - [x] The Regular's 26, the designer 2026-11-27/29 (sheets
            build/pending/t12-regular-forms.pdf, t12-regular-J-crossed-tail.pdf,
            t12-generated-styles.pdf, t12-J-fifth-round.pdf, Myia before
            and after beside Charis, Libertinus, Noto): 19 kept
            as drawn (the middle tildes ɫ ᵭ ᵮ ᵱ ᵲ ᵵ ᵳ, ƚ, ⱦ, ɜ ɞ ₦ ₿ Ɠ ƈ ү ǂ,
            ƛ λ); 7 mended in data_regular.py and remade by
            scripts/t12_regular_forms.py: ɉ's bar longer, centred; ᵽ's
            bar across the bowl at bar height; Ⱦ's slash out above the top
            (its step gone); ƴ's hook top level with the serif (884); Ɲ a
            curl at N's hairline, bigger; ɬ's ring 0.43 (a bump in the
            stem's right edge); Ʝ one stroke as Charis, the stem running
            at full width into a loop about the size of J's hook, on over
            and down across the stem, the tail tapering to the baseline
            (five rounds: J with a stroke, I with a foot and a low o, a
            loop narrower than the stem were refused). ɲ.sc follows; ʝ.sc
            drawn the same way on j.sc (enlarged, its counter closed). The drawn Bold ƴ Ɲ
            ɲ.sc and Bold Italic ʝ.sc released to follow. The Bold
            (data_bold.py, 2026-11-29): Ʝ and ʝ.sc their own recipes on
            the Bold J and j.sc, the stem at full width into the loop
            (emboldened or enlarged, the loop's counter closed to a slit), ɲ.sc its own on n.sc (Ɲ's hairline
            curl; enlarged from the emboldened Ɲ its hook pinched), ᵽ
            rebuilt on the Bold p (joined from the Regular's, the bar
            stood 58 past the bowl, a step; kinks in the split counter).
            Their numbers in rederive's frame, 19 right of the saved
            font. The Italic's and Bold Italic's ɉ ᵽ ƴ Ɲ Ʝ are their own
            recipes, untouched: for their own sorting (below). Ʝ's baseline:
            Charis and Aporetic keep it on the line with their J, Noto and
            Fira hang it below with theirs; Myia's J is on the line.
      - [x] The generated styles, the designer 2026-11-29 (run again after
            the Regular's generate: Italic 34, Bold 23, Bold Italic 24;
            sorted by the Regular's verdicts, build/pending/t12_sort.py,
            sheets proofs/2026-11/t12-STYLE-sorted-2026-11-29.pdf: A the
            Regular's "kept", same letter; B the Regular mended it; C the
            family of a "kept"; D the raster noise; E new). A, C, D kept
            as drawn; the Bold's B (ƴ Ɲ ɬ Ɬ) follows the Regular; the
            Italic's ɖ ɭ ɳ kept (the tails' verdict of 2026-11-26); the
            Bold's ƹ ф and the Italic's ɸ Ƴ ʘ no difference on the sheet;
            the Bold Italic's ɸ ғ ƭ Ɓ Ƴ Ƥ ʄ go with the Italic's. Mended
            (sheet proofs/2026-11/t12-italics-mends-2026-11-29.pdf),
            in data_italic.py unless named: ᵽ the Regular's bar across the
            bowl (the Bold Italic's recipe the same); Ⱦ the Bold Italic's
            slash out above the top (1560); ʍ ʎ the Regular's turned
            letters sloped (KEPT_SLOPED; the drawn Bold Italic ʍ released);
            Ʒ (Ƹ Ǯ ʒ.sc follow) the part under the diagonal 240 down along
            it (make_italic.lower_along, LOWER_ALONG); ʂ s's stroke turning
            down into a stem hooking right, ʐ's stem and hook (its start
            30, the hairline scale making it s's 38: at 36 a step on both
            edges, the designer); Ɲ the Regular's bigger curl at the thin
            stem; Ʝ the Regular's one stroke at the Italic's stem (0.865).
            Joins faired: ITALIC_JOINS_SPLIT Ɲ ʂ Ʝ, ITALIC_BOLD_JOINS ʂ Ʝ.
            Refused: Δ ∆ mirrored (Old Standard's heavy left side to the
            right): "deltas do not look good", kept as committed. ʝ not
            touched (the Regular's lowercase keeps the crossed tail).
            Left: the Bold Italic Ʝ's 16-unit stub in its closed counter
            (522,194; down to 150 with tiny 24 it went, but the loop's
            foot ran 14 past its extreme).

### Tools the phases need (made in their phase, listed here to see them together)

- [x] Collision sweep over unkerned pairs, with its test: phase 1
      (2026-11-13).
- [x] Latin pairs test per style, as Greek and Cyrillic have: phase 3
      (the italics; 2026-11-12).
- [x] Italic kerning computed from the white the italic shapes leave:
      phase 3 (2026-11-12).
- [ ] The fitter that redraws an outline onto a given node structure:
      phase 5's pilot.
- [ ] Node-economy check for the core sets: a core letter's node count
      against its counterpart's (the Regular's; for the Bold Italic the
      Italic's), nodes off extremes and corners listed; a test with a
      list that only shrinks, once the first batch has passed: phase 5.
- [ ] Display-size sheets (72 and 144 pt, style beside its source, node
      views): T2's sheet, used in phases 5-8.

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

## Phase 5: the Italic's core set redrawn

Model: pilot and tool are F1; batches Sonnet by docs/claude/redraw.md, Opus where it refuses a letter.

Everything fixed here is fixed twice (the Bold Italic is made from it), so
it comes before any further hand work on the Bold Italic.

- [ ] Pilot (F1): n a e o s g redrawn to the gate (shape kept, nodes rebuilt:
      extremes, corners, one curve per quadrant where the Regular has
      one), on a sheet Old Standard | today | redrawn, with node views
      and at 144 and 12 pt. Go on only if the redrawn are preferred.
- [ ] Settle the tool on the pilot: a fitter that takes today's outline
      as the target and the Regular's node placement as the structure
      (as `scripts/pilot/strokes_fit.py` does for strokes), its output a
      candidate for the hand, not the result.
- [ ] Batches of about 20, by frequency: the rest of a-z; A-Z; figures
      and punctuation; Greek lowercase; Cyrillic lowercase; the
      capitals of both. Each batch: sheet, corrections, mark drawn
      (italicSource "drawn"), `accepted.py`.
- [ ] After each batch: `make generate` so the derived letters and small
      caps follow; `make reproduce`; `make diffenator`; delete the lines
      that fall away from quality-Italic.txt and quality-BoldItalic.txt;
      shaping baselines with the report's digest.
- [ ] Spacing kept: a redrawn letter keeps its advance and optical sides
      unless the review says otherwise (derived_spacing.py to check).

## Stems and bowls (the designer's two rules of 2026-11-10)

"A straight line of the same thickness from the top to the bottom in
the stem, in B, in D, in T, in all letters that have such a stem", no
stem stepping in where it meets the serif, "not in D, not ever"; and
"the insides of curves, e.g. in D, are not good. Redo this."
docs/claude/quality.md has both rules with what enforces them.

- [x] Stems. `scripts/stem_joins.py`: a join (curves between a serif's
      flat and a stem's edge) retreats when the outline goes more than 2
      units into the ink past the edge run on; `mend` redraws it as one
      fillet (sc_feet.fillets). Found 2026-11-10: Regular 0, Bold 0,
      Italic 12 glyphs (13 joins, to 10 units), Bold Italic 39 (57
      joins, to 27: ы.sc all eight, ᴅ, ɶ, oe.sc, the old-style 1 and
      4, A, d). Now the last-but-one finishing pass of the three
      generated styles; the two drawn Bold Italic glyphs (ʏ, Ҳ) mended
      where they are. All four styles at none
      (tests/test_stem_joins.py, no list).
- [x] Bowls. `scripts/bowl_counters.py`: a counter's run of curves
      between two level flats redone as two curves through its widest
      point, the handle lengths fitted to the run as it was, no handle
      further than 0.9 of the way to the corner. The last finishing
      pass of the Italic (43 glyphs, 1-6 units) and the Bold Italic (37,
      to 11); the drawn ones by name (Italic ɓ.sc ɗ.sc ʀ.sc; Bold
      Italic b.sc d.sc ƥ.sc ɓ.sc ɗ.sc ʀ.sc ʙ ꟈ.sc, to 10 units).
      A bowl's outside is redone the same way only where it is broken
      (a corner between two of its curves, a curve bending back): ы.sc's
      came to a point of 15 degrees at its widest, and the Italic's
      small-cap bowls (d.sc ᴅ ь.sc ъ.sc б.sc ѣ.sc p.sc þ.sc ф.sc, 17
      glyphs, 1.5-5 units) had corners where FontForge drafted them.
      Outsides that run smoothly into Old Standard's diagonal are left.
- [x] The designer's eye on both (approved 2026-11-10):
      `proofs/2026-11/bold-italic-stems-counters-2026-11-10.pdf`,
      `proofs/2026-11/italic-stems-counters-2026-11-10.pdf` (before | now,
      node views, overlay, 144 pt). To say there: whether the bowls
      are round enough (the shoulder's squareness is the 0.9), and
      whether the outsides that still run into a diagonal at the lower
      right as Old Standard's do (D, the Bold Italic's drawn d.sc) are
      to be made round as well. ы.sc's bowl overlaps the second stem
      by a few units at its widest, as before: a spacing matter.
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
- [x] The acceptances and baselines, with F1's (2026-11-10).

## Phase 6: the Italic harmonised with the Regular, and its long tail

Model: Opus for the comparison and family faults, Sonnet for the lists.

- [ ] (Specified and measured: `docs/claude/italic.md`, 2026-11-15,
      `scripts/quality/italic_measures.py`; its first run's findings
      are there, nearly all of them the Regular's side. The sheet is
      Opus's, the choice among the five proposals the designer's;
      with them the question of the long stems, 2026-11-16: l t f and
      the ascenders and descenders an eighth lighter than n's stem, as
      Old Standard's, or brought to it.)
      The sheet built 2026-11-17 (`scripts/italic_sheet.py`,
      `proofs/2026-11/italic-against-regular-2026-11-17.pdf`): the
      measures unchanged since the first run. The designer's round
      the same day: all five proposals taken, and the long stems
      brought to n's, as one family across Latin, Greek and Cyrillic.
      The order of work (A balls, thin strokes, overshoots; B the
      bowls; C ascenders and long stems together; D what follows):
      `docs/claude/italic.md`, "The designer's round".
- [ ] A. r c balls, v w thin strokes (italic.md): candidates on
      proofs/2026-11/italic-harmonise-a-2026-11-17.pdf, for the
      designer; then install, generate, sweep, second sheet. The
      overshoots moved to C (a zone the whole Italic shares).
      Rebuilt on the Italic after B and C, approved and installed
      2026-11-26 (proofs/2026-11/italic-step-a-2026-11-26.pdf; r 819 ->
      804, c 808 -> 800, v w thinner, all four marked drawn). The
      followers mended (ɻ ɺ moved with ɹ's stem; the Bold Italic's ү on
      its own v, ұ smoothed: italic.md, "Step A installed"); sheet
      proofs/2026-11/italic-step-a-followers-2026-11-26.pdf. ɻ's tail
      straight-sided and its hook rounder in both italics (the
      designer's round; proofs/2026-11/bolditalic-rhook-round-2026-11-26.pdf).
      Left: ɺ's Italic kink, 3.4 degrees at 481,764: r's redrawn neck,
      turned, leans ɹ's stem below the cut 17.7 degrees against l's
      15.3, and no offset of l's top takes it (italic.md). Mended in r's
      neck (italic_harmonise.py's blend) or by a taper from ɹ's stem
      into l's, as ɻ's was; not visible at text sizes.
- [ ] The Bold Italic's `bar` family (docs/claude/longtail.md family 6:
      Ǥ ǥ ғ ө ᵽ ɍ ʢ ұ ꟈ, 15 lines; read 2026-11-26 on HEAD 3eb2cc78):
      not one cause. ɍ's 11-degree wobble at 323,810 sits on a run of
      short curves (334,787 -> 321,810) as ұ's did, which
      ITALIC_BOLD_SMOOTH_CURVES (derive.smooth_curves after the rebuild)
      mended: try ɍ there first. ǥ ꟈ ө have short curves, but not at
      their listed places (splits at extremes on the x-height and
      baseline); ᵽ ʢ have none. Render the nine at their places and
      sort the lines back to their recipes.
      Done 2026-11-26 (sheets proofs/2026-11/bolditalic-bar-family-,
      bolditalic-gbar-longer-, bolditalic-ue-descender-2026-11-26.pdf,
      approved): the one cause was that ɍ Ǥ ǥ ғ ө ꟈ were stroked whole
      from the Italic's barred letter; now the bar on the Bold Italic's
      own base (ITALIC_BOLD_REBUILD), ғ's bar join smoothed
      (ITALIC_BOLD_SMOOTH_CURVES), ǥ's bar 40 longer on the right (its
      own recipe, the designer). ұ's kink was ү's: ү's descender
      split-faired (ITALIC_BOLD_JOINS), p's foot serif 40 shorter on the
      right under ү (derive.descend's `shorten`, the designer). ʢ had no
      line left; ᵽ's 3-degree wobble is on p's own node, left. Left:
      ꟈ's 11-degree wobble (the union cuts d's curve into three 20-40
      unit curves, longer than smooth_curves merges); ү's 2.4-degree
      smooth at 523,496 (fair_joins redraws the glyph rounded in the
      upright frame: a handle moved a unit); the Bold Italic's p keeps
      its long right serif.
- [ ] The Italic's recipe singles, 2026-11-26 (families.py --style Italic
      --family recipe: 11 lines). Done (sheets
      proofs/2026-11/italic-J-crossed-tail-2026-11-26.pdf and
      italic-upsilon-curl-edges-2026-11-26.pdf, approved): Ʝ's stem line
      ended at -250 where its curl starts, not 12 past it (6.3-degree
      kink at 597,-262 gone); ʋ by derive.curl's new `edges` (each edge
      of the ring its own ellipse, tangent to its own edge of the stem:
      u's stem is 148 wide there and narrows upward, the recipe's
      120-unit ring started 14 inside each edge, the redraw pulled the
      stem in 4-6 and left a 4.5-degree kink; tried and refused: a split
      band 650-760 thickened the stem to 201, `dir` 85 left a 62-unit
      hairline spur, 88 small curves and a smooth). The other curls (Ɽ Ʈ
      ɦ ƴ ...) might take `edges` where their stems narrow: measure first.
      ɮ's 3.2-degree kink at 335,600 (and 1.2 at 237,260): no later pass
      trims it. The recipe's numbers were the stem before step C (163-304
      in the upright frame, 141 wide), and l is 150-317 since; respace's
      shift of -16 hid it (traced line by line through make_italic.main).
      The same stale stem in ɭ ʈ (retroflex 116 -> 140) and ƃ (the cut at
      173 shaved 23 off b's stem), and in the Bold Italic's own ʈ (238 on
      a 274 stem). Done 2026-11-26 (sheets
      proofs/2026-11/italic-stepc-stems-, bolditalic-stepc-stems-,
      bolditalic-retroflex-l-t-2026-11-26.pdf, approved): data_italic's
      boxes on l's, t's, b's stem edges, ZH_DX 150 -> 163 (ʒ as far from
      the wider stem as before: at 150 the Bold Italic closed a counter
      between stem, bar and diagonal; ɮ 13 wider); the Bold Italic's ɭ on
      its own recipe (no longer emboldened whole: its ball ran into the
      stem) and ʈ on t's stem, both with ɽ's curl scaled to 274 (a tighter
      curl, 172/150 ball 135, left a 26-degree corner where ball meets
      ring), both in ITALIC_BOLD_REBUILD (the closeness test had quietly
      kept ʈ whole); their advances 617 -> 785, 720 -> 836 (approved).
      Left: ƥ (drawn) keeps p's old stem, 143 against 167: step D. A
      sweep for the rest (each recipe on b d h k p q þ l t ſ f ß ƒ, its
      stem against its base's) found no other.
      ʛ (enlarge, 737,63 3.7 degrees) left: the family looked at
      2026-11-24. ɺ ɾ ʃ Ⱦ ʝ ƹ Ɦ: known, see above.
- [ ] B. The bowls of n o d p q (b a g h m u) and O wider (italic.md):
      scripts/italic_bowls.py, proofs/2026-11/italic-bowls-b-2026-11-17.pdf
      and its running-text page; approved and installed 2026-11-17 with
      C G Q D. Generated, followers placed (italic.md, "What
      followed"); the second sheet (the Bold Italic, the followers)
      approved 2026-11-18, baselines accepted. `redraw_sweep.py`,
      `make diffenator`, `make pairs`, italic_sheet.py run again
      2026-11-18 (sheet approved). Ø ø widened with O o, installed
      2026-11-18 (italic.md, "What followed"). Left, to phase 8: o.sc q.sc
      ø.sc widened with the Bold Italic's o.sc (italic.md; the script
      is `scripts/italic_round_sc.py`).
- [ ] C. The long stems measured across the three scripts, then
      weighted to n's stem, with the ascenders raised to the
      Regular's 4 % over the capitals and the overshoots set to the
      Regular's (lowercase -16, capitals -28 and 1462), in one install.
- [ ] D. The ligatures, derived letters and drawn Bold Italic glyphs
      on the moved bases; the Italic's ą ǫ ų Ǫ (ǭ Ǭ) not yet widened
      with a o u O, ď's caron and advance not moved with d (italic.md,
      "What followed"); the Italic's ø.sc (Ø's small cap) is kept as drawn beside the
      narrow o.sc (Ø ø themselves are done).
      Done 2026-11-21 (italic.md, "ſ and the f-ligatures"): ſ and the drawn
      f-ligatures raised and weighted as f was in step C, the Bold Italic's k
      on the new Italic k; a sweep of every glyph whose base moved in B or C
      while it did not (6eecb101^ against HEAD) found nothing else but marks
      below, which hang from anchors. The tail joins of ɭ ʈ ң ҷ and the cap-height
      curl of Ɓ Ɗ Ƥ, the joins of ƃ Ƈ Ɠ mended 2026-11-21
      (italic.md). Left of D: the derived letters'
      entries below.
      The 2026-11-21 sweep compared glyphs that stayed while their base
      moved; a recipe regenerated with stale numbers moves too, and slipped
      past it (ɮ ɭ ʈ ƃ, mended 2026-11-26 above). A stem sweep 2026-11-26
      (each recipe glyph's stem against its base's, 50-unit steps; Italic
      and the Bold Italic's own recipes) leaves three drawn glyphs on old
      bases: the Italic's ƥ (p's stem 143 against 167, both edges), the
      Bold Italic's ɳ (left stem 202 against n's 276 at y 500) and ⱳ (w's
      right foot edge 10-16 in at y 50-150), both drawn 2026-11-08.
      One sheet Regular beside Italic, measured and seen: ball terminals
      (c a f r y against the Regular's), serif length and thickness,
      hairlines, colour (about 5 % lighter) and width (about 5 %
      narrower), x-height overshoots. What reads as another typeface is
      changed in the core set; the italic capitals' contrast stays
      (declined 2026-10-21, 2026-11-02).
- [ ] The retroflex tails as one family (2026-11-26, the designer: "more of
      a unified look"; sheet proofs/2026-11/tail-family-2026-11-26.pdf,
      measured by a scratch script: the stem at 300, the tail's stroke at
      -60, depth, reach, the ball as the largest circle, the counter).
      The rule the styles already keep, nowhere written: the ball as
      heavy as the tail's stroke (0.98-1.10). The Regular and Bold are one
      family (depth 420, reach 2.2 / 1.46 stems, the tail 4-10 % under
      the stem); ɻ's small ball is its own, the Regular's Ʈ shallower
      (312) with a heavier ball (1.37). The Italic: ɖ ɳ ɽ taper to 83-90
      % of the stem, ɭ ʈ carry the whole 166 (since a4f413cb) with the
      recipe's ball 141 (0.85); ɽ's tail is 420 deep against the others'
      275: r_hook.finish (a finishing pass) puts the roman's tail on it,
      scaled to r's stem and sloped, "the U turn and rounded upright
      terminal requested for the italics" (the designer, about
      2026-10-24, bb3d7802), in both italics. So the italics' tails are
      two designs: ɽ's roman U turn, and the recipe curl with a ball for
      ɖ ɭ ɳ ʈ ɻ and the capitals. For the designer: all of them as ɽ's,
      ɽ back to the curl, or ɽ apart on purpose. The designer read the
      sheet and left the Italic as it is.
      Done 2026-11-26 in the Bold Italic (sheet
      proofs/2026-11/bolditalic-retroflex-d-n-2026-11-26.pdf, approved):
      ɖ and ɳ released from drawn (2026-11-08/09, made on the old d and n:
      ɖ's ball 0.51 of its tail, a kink where its stem met the serif; ɳ's
      recipe 52 left of n's leg since step B and its exit cut slicing the
      leg) and made by their recipes as ɭ ʈ: the tail straight on from
      the stem at the cut, ɽ's curl scaled to it; ɖ 950 -> 1209, ɳ 1119 ->
      1190 wide. ɳ's 2.0-degree kink at 887,787 (a handle a unit off n's
      smooth node after fair_joins) mended 2026-11-26 in the working copy,
      not yet generated: ITALIC_BOLD_SMOOTH_CURVES ɳ (770, 800), the
      handle 888 -> 887, the node smooth, lint and checks clean. The
      Bold Italic's depths (ɽ 420, ɻ 322, ɭ ʈ 339, ɖ 343, ɳ 312, Ɽ Ʈ 350,
      ɽ.sc ʈ.sc 332) spread because its curls' radii scale with each
      stroke; the Italic keeps one set (110/100) and one depth (275, ɻ
      291, Ɽ Ʈ 307, small caps 284), the Bold the Regular's exactly.
      Two options tried with `make only` (sheet
      proofs/2026-11/bolditalic-tail-depths-2026-11-26.pdf, for the designer): A, the
      Italic's depths, each curl started higher by the difference (the
      line's end and the curl's `at`, -150 + 31..68), the curl as scaled;
      B, ɖ ɳ to ɭ ʈ's 339 (+4, -27). Both lint-clean; B leaves the checks
      as they are, A moves the small caps' and capitals' join lines by
      0.2-0.4 degrees and adds a 2.2-2.8 degree smooth at the curl's
      start on the small caps' other edge. ɽ (420) stays apart in both.
      The designer took A (2026-11-26): installed in data_bold_italic.py;
      ɽ.sc ʈ.sc's curl starts split-faired (ITALIC_BOLD_JOINS, -130..-70,
      ɽ.sc's up to 130: the shorter tail met r.sc's stem at 120 1.1
      degrees off its slant; their old 2.1-2.4 degree smooth lines gone
      too; make_bold's second fairing pass now takes a suffixed key).
      Quality list: ɳ kink, ɽ.sc ʈ.sc smooth off.
      The way to keep it (proposed to the designer 2026-11-26): recipes
      that read their base's stem instead of copying numbers (as
      make_bold.lezh_band); one set of tail and curl constants per style;
      the family measure as a test; family sheets.
- [ ] Recipes that read their bases, family by family (the designer
      2026-11-26: "do the same thing to other families of letters"). About
      60 recipes in the two italics copy a base's numbers (a stem's centre
      and width, a curl's start, radii, cut boxes on stem edges) and go
      stale when the base moves (step C: ɮ ɭ ʈ ƃ, found only by a sweep).
      The mechanism: a callable band, `band(up, source, name)`, called by
      make_bold.rederive and only_glyph._recipe (make_italic's recipe loop
      for the Italic's own), measuring with derive.stems_at in the recipes'
      upright frame; one set of curl constants per style in its data
      module, the exceptions named per letter. Each family one commit, a
      pure refactor: the new bands checked number by number against the
      copied ones in the frame rederive meets (a MYIA_DUMP_FRAME copy), the
      fonts unchanged (`make reproduce`); a measured value that differs is
      a stale number found, on a sheet for the designer before it lands.
      Then a test per family against its rule (depth, ball as heavy as the
      stroke). Drafted 2026-11-26 in build/pending/tails/ (git-ignored:
      tails.py the band, tails_entries.py the nine Bold Italic entries,
      tails_check.py the number-by-number check against a dumped frame;
      depth_sheet.py and variant.py made the depth sheet; to be rewritten
      from this note if lost). Order:
      1. Retroflex tails (ɖ ɭ ɳ ʈ ɻ Ɽ Ʈ ɽ.sc ʈ.sc): Italic 11
         (data_italic.retroflex), Bold Italic 9. A `Tail` band
         (scripts/tails.py): the base's stem measured at a height where it
         runs straight (not a serif's bracket), the line from `top` down
         to where the curl must start so the tail reaches its depth (the
         ring's lowest point is b + t_h / 2 below the start, b the vertical
         radius, t_h the hairline across), the curl the style's reference
         scaled to the stem (Bold Italic: Ʈ's, 195/170 at 290, hairline 60,
         ball half the stroke), cut boxes counted from the stem's centre.
         Depth: the Bold Italic's read from the Italic's glyph; the
         Italic's a constant (275, ɻ 291, Ɽ Ʈ 307, small caps 284).
         Exceptions: ɻ's own curl (165/145), Ɽ on Ʈ's curl unscaled, the
         small caps' (180/155, hairline 55), ɳ's hairline 50.
         2026-11-27, the Bold Italic's nine, in the working copy (not
         generated, not committed): scripts/recipe_bands.py (Tail),
         data_bold_italic's entries as Tail bands, make_bold.rederive and
         only_glyph call a callable band (STROKE_KEY set to (1, 1) first);
         only_glyph's small caps no longer crash on ord(). The draft's pick
         was wrong for n d ɹ (-1 is the exit hairline; the leg is 1). Not a
         pure refactor: the copied centres were 3-21 units off the stems
         (Ʈ 692 against 711, ʈ.sc 538.5 / 558, ɽ.sc 332.5 / 353.5, Ɽ 429 /
         438.5, ɖ 827 / 812, ɻ 554.75 / 558.5, ʈ ɭ 5-6; ɳ right), measured on
         built glyphs, and the build pulled each stem onto its line: Ʈ Ɽ
         ʈ.sc leaned 8-10 units below the cut, ɽ.sc's left edge bulged 40-60
         (since 4008878b's band -130..130). Scratch runs HEAD and new (full
         Bold Italic, --out, frame dumped to build/only_glyph/): only the
         nine differ (advances ɖ +1 ɭ +5 ɳ -1 ɻ +8 ʈ +6 ʈ.sc +18), every stem
         on its base's edges; lint clean; checks kink 67 -> 61, base 4 -> 3
         (ɻ's 55 % gone), new: ʈ ɭ extreme 5 at y 57 (the ring's handles),
         ʈ.sc smooth 2.8 at -89; ʈ.sc's curl kink at -221 3.9 -> 4.7 (the
         curl's own, outside any join band: tried -180..130, none moves it).
         Sheet for the designer: proofs/2026-11/bolditalic-tails-measured-2026-11-27.pdf.
         Then: make generate, baselines, commit; the Italic's eleven after.
         Approved by the designer 2026-11-27. With it: ʈ ɭ's curl sliver
         merged (ITALIC_BOLD_SMOOTH_CURVES -135..-105), ɻ's arm cut 10
         units clear of the stem (it trimmed the stem 12 units, a kink at
         400; found by the new test).
         The Italic's tails, audited on HEAD: Ʈ Ɽ ʈ ɭ straight within 2
         units, ɽ.sc ʈ.sc 3-4: their Tail refactor nearly pure.
         2026-11-29, the Italic's nine of eleven in the working copy (not
         generated, not committed): data_italic's Tail entries (CAP_TAIL,
         LOWER_TAIL, SC_TAIL: radii by size, the curl starting at -150,
         Tail's new `start`), make_italic.derive_stage calls a callable
         band; measured in derive_stage's own frame (MYIA_DUMP_ITALIC_FRAME,
         after each pass: ɹ and the small caps are made there). ɖ ɳ keep
         retroflex(): a taper's foot, placed. Found stale: ʈ.sc's tail 16
         wider than t.sc's stem, ɽ.sc's 11 and 2.5 left (both stood 4-8
         wider when built; a kink and a lint stub each, gone); ɭ ʈ's ball 58,
         half step C's old 116 stem, now 70; Ʈ Ɽ the copied width 3 over; ɻ's
         arm cut 6 into ɹ's stem (its right edge 2-4 in all the way up), now
         10 clear, as the Bold Italic's. Scratch runs HEAD and new: only
         these seven differ (ɻ advance -1), depths unchanged (the Bold
         Italic reads them); tests/test_recipe_bands.py: the Italic's tails
         straight and as wide as their bases (HEAD fails ʈ.sc ɽ.sc ɻ).
         Sheet: proofs/2026-11/italic-tails-measured-2026-11-29.pdf;
         approved by the designer 2026-11-29 (ɭ ʈ's ball 70 with it), generated
         and committed. Family 1 done in both italics; next, family 2.
      2. Cyrillic descenders (2026-11-29, approved by the designer,
         generated and committed): Tail turning left (lean, dir, sweep, run_on, ball_of,
         ball_min, normal, lead). Italic ң ҷ қ җ Қ Җ (ҳ keeps its numbers:
         x's thin diagonal, no stem), Bold Italic Қ Җ җ ң (қ drawn, kept).
         Each leg read where it runs straight, the line from the cut (н's
         leg turns into its exit below 250: read at 260, cut at 250 in
         both italics). Stale found: the Italic's Қ Җ stood 9 and 6 units
         narrower than their legs below the cut (a step in), ҷ ң 4 and 3,
         җ 6; the Bold Italic's copied centres 4-24 units off its legs
         (hidden by derive.build drawing onto the base's nodes), ң's
         copied lean 3 on an upright leg.
         With it, first (the designer: A), the ball join (derive.curl,
         normal False): the ball on the parametric angle crossed the
         ring's outer edge (kinks of 3-4 degrees, a stub by the cut end on
         every descender); now tangent to it 3-45 degrees before the end,
         nearest the parametric centre; the family's ball half the stroke
         (0.48 in the Italic: the ball grazed the inner edge, kinks). The
         Bold Italic's ʋ keeps the old placement ("parametric").
         Exceptions: the Bold Italic's Җ keeps its ball 134, sweep 155
         and the parametric placement (half the stroke closed the eye; a
         ball under half the stroke, tangent, touched the outer edge alone:
         a sliver, and wobbles of 58-70 degrees once merged), its two
         smooth_joins ball entries 17 right with its leg, its line begun at
         the cut and the corner there faired (ITALIC_BOLD_JOINS 170..240,
         a 6-degree wobble); ң's ring starts
         where the line ends (lead 0: the edges touched, a sliver).
         Scratch runs HEAD and new: Italic 7 glyphs differ, advances kept;
         lint 51 -> 45 (six ball stubs), checks no new line; Bold Italic 4
         differ (ң advance 1047 -> 1035: its right side now 10 under the
         Italic's as н's, was 2 over; җ +1), lint 130 -> 127, wobbles Қ 4 ->
         1, ң 6 -> 1, no new line. Approved by the designer 2026-11-29 but
         for җ ("the kink on the cut needs to get better"): ж's right leg is
         a diagonal bending towards its foot, a straight descender met it
         at 200 with a corner of 11-17 degrees, ITALIC_CORNERS rounded it
         into a pinch of 6-8. Now (both italics) cut at 320, where the leg
         still runs straight, the line at the leg's own slope (Tail lean
         "leg": its centre 80 higher) and the curl heading as the line
         (dir "line"): width even (Italic 136, Bold Italic 221), edges
         turning under 1 degree, the Italic's three stubs gone;
         ITALIC_CORNERS and ITALIC_RUNS for җ gone. The line's square top,
         tilted with its lean, left a wedge of white under the level cut
         (5-10 units deep): Tail adds a piece on the line's own edges with
         a level top (begun higher instead, the curl's start took a
         sliver). In the Italic the line runs on up into the bar (430):
         ж's leg between the cut and the bar, 3 units off the line, read to
         stem_joins as a stem retreating under a serif, which made the
         bar's underside an 85-unit fillet ("the horizontal bar should not
         thicken towards the right end"). It leans 4.3 degrees
         (Bold Italic 5.4), not 2; an S-bend into an upright descender
         (the designer's suggestion) was the other way; this one was
         accepted. Baselines: the Bold Italic's ң advance (3124 strings)
         and 43 marks on Қ 5 right (its anchors 3 off К's, HEAD's 2 the
         other way). Family 2 done; next, family 3 (the grafts: ɧ ɱ ɰ).
         Sheet:
         proofs/2026-11/descenders-measured-2026-11-29.pdf.
      The rest, sorted 2026-11-29 from the recipe tables alone (what each
      copies from its base; each family checked in the frame before its
      work starts: some numbers may be design constants, not copies).
      Order by what goes stale when a base moves: 3, 4, 5, then 7, 6, 8.
      3. Grafts, one letter's part placed on another: ɧ ɱ ɰ (drafted
         2026-11-26, build/pending/tails/), likely also ɺ (l at +253 on
         ɹ), ɮ (ʒ at +163, ZH_DX), ɞ (o at -20 / -100), ǁ (_clickbar at
         +230) and the Bulgarian ь ю ж в (.loclBGR: b, l, beta at fixed
         offsets): x-offsets between two stems, cut boxes.
         2026-11-30, ɧ ɰ (the designer: B for ɧ, generated and
         committed): recipe_bands.Graft (the base's stem read at the cut,
         the piece's where it runs straight, the piece scaled across to the
         base's, cuts and advance counted from the base stem's centre);
         data_italic ɧ ɰ, data_bold_italic ɰ; test_graft_on_its_stem (HEAD
         fails all three). Stale found: the Italic's ɧ stood 34 left of ɦ's
         leg (ȷ 405 / ɦ 661 copied before step B), the leg bending into it;
         ɰ's descender unscaled in the Italic (156 under a 149 stem, its
         left edge 15 out, the "slant 17.7" line), 0.92 in the Bold Italic
         (242 under 214; now 0.80); both ɰ's second cut inside ɯ's stem
         (Italic 11 units, Bold Italic 2-5 and a 1.9-degree kink at 600):
         now 10 clear. ɧ's taper (made for the old position) kept: the leg
         10-14 wider than ɦ's at 300-400 (the designer, 2026-11-30: "B is
         clearly better", over A, the leg thinning as ɦ's). ɧ's hook: the union splits ȷ's curve at its inflection
         (-331), the halves rounded 1-4.3 degrees apart by where the piece
         lands between units: ITALIC_JOINS_SPLIT ɧ (-350, -310) faired.
         Scratch runs (Italic, then Bold Italic from it): only ɧ ɰ and the
         Bold Italic's ɰ differ, advances and anchors kept; lint unchanged;
         checks lose ɰ's slant and kink lines, gain none. Sheet:
         build/pending/grafts/grafts-measured-2026-11-30.pdf, for the
         designer: B approved 2026-11-30. Not touched: the Bold Italic's ɧ ɱ
         (drawn and kept, 2026-11-08 / 11-14: their recipes unused), the
         Italic's ɱ (the hook recipe reads m's last stem itself; only a cut
         in the gap copied). ɺ measured, left for the designer: ɹ's stem
         is a wedge (142 at its top in the Italic, 244 in the Bold
         Italic), l's ascender 167 / 275; at +253 the Bold Italic's l
         stands 40 out on the left and 10 in on the right, the Italic's 11
         and 14 out. Read on the right edge, or scaled to ɹ's stem? ɧ ɰ
         generated and committed 2026-11-30 (proofs/2026-11/grafts-measured-2026-11-30.pdf).
         ɺ (2026-11-30, the designer: l's stem as wide as ɹ's at the cut,
         over l's own width; sheet approved, generated and committed):
         Graft `above` and `scale` "trim" (l at its own size on ɹ's left
         edge, its plain right edge cut to ɹ's width: scaled, l's serif
         came 55 shorter and r_hook.finish_turned_r_top no longer met its
         bracket). Ascender 143 from the cut up (was a waist, 153 at 800
         to 167), the Bold Italic's 242 (258 -> 273, 40 out); the 3.4-degree
         kink at 764 gone; the 2.4-degree corner at the cut (ɹ's left
         edge leans past the slant) rounded, ITALIC_CORNERS ɺ (850, 40,
         turns from 1.5; ITALIC_JOINS faired it from far below, the stem 25
         fuller). r_hook's bracket corner within 8 (lands 6 off on the
         thinner stem). The Bold Italic's ɺ, emboldened from the Italic's,
         tested on its own stem at the cut (EMBOLDENED_GRAFTS): it stands
         10 left of its ɹ in the same advance, as before (its spacing; not
         touched). Sheet: proofs/2026-11/turned-r-long-leg-measured-2026-11-30.pdf.
         The rest (2026-11-30, measured in derive_stage's frame; sheet
         approved by the designer, generated and committed):
         ɮ and ǁ read their bases, a pure refactor (both identical):
         data_italic.lezh_band (l's stem edges at 400, ʒ ZH_BACK 154 left
         of the right edge; ZH_DX gone), clicks_band (the bar's width read,
         CLICK_GAP 120 between). ɞ: nothing copied (the join at 400/440
         and o's shift are design). ь.loclBGR ъ.loclBGR: their recipes are
         only their frame's, cyrillic_signs.py redraws both after them.
         в.loclBGR: b is its own base. ю.loclBGR ж.loclBGR: Graft as ɺ
         (l at its own size on the stem's left edge, trimmed to its width
         at the cut). Stale found: the copied +122 and +553 set l's 167 on
         stems of 139 and 141, the ascenders widening from the cut to 165;
         now 140 and 141 straight. The Bold Italic's ж (its own recipe, a
         piece widening ж's 227 into l's, 267 at 1300) made the same way,
         228 straight; its ю (emboldened from the Italic's) 233 straight,
         was 243 to 273, its two wobbles at the cut (4, 9 degrees) gone,
         advance 1458 -> 1454. test_graft_on_its_stem holds the four
         (EMBOLDENED_GRAFTS gains ю.loclBGR; OWN_STEM: the Bold Italic's ж
         stands 5 right of ж). Sheet:
         proofs/2026-11/bgr-ascenders-measured-2026-11-30.pdf.
         Family 3 done; next, family 4.
      4. Stems run on with a rect or polygon: Ꞵ (B's stem 290-476 down to
         -480), ƥ (p's stem 296-397 up to 1150), ʄ, Ʝ (J's stem 607-787),
         Ƒ (F's stem tapering into its tail: perhaps a Tail), ƃ (b's stem
         and ascender: found stale 2026-11-26); Ꞵ ʄ in the Bold Italic too.
         2026-11-30 (sheet approved by the designer, generated and committed:
         proofs/2026-11/runon-stems-measured-2026-11-30.pdf):
         recipe_bands.Run (the base's stem edges read where it runs straight,
         the recipe a function of them: data_italic run_b_bar run_b_serif
         run_j_loop run_dotless_j_hook, data_bold_italic run_b_serif);
         make_bold.rederive and only_glyph call a source's measured band
         too (at the strokes scale; before, it failed in derive.build and
         the glyph went emboldened whole). Measured in derive_stage's frame:
         ƃ ʄ pure (Italic identical); the Bold Italic's Ꞵ pure (identical).
         Stale found: the Italic's Ꞵ run-on 290-476 on B's 303-483 (6 out at
         the cut in print, 7 in below); Ʝ's stem, loop and stroke 17 left
         of J's (faired by ITALIC_JOINS_SPLIT into a lean; on the straight
         stem its lower band pinched the counter to a slit: both bands gone;
         the loop's inner edge left a 13-unit stub, ITALIC_SMOOTH_CURVES
         Ʝ (150, 190), a new table, applied in derive_stage; the rect from
         139, the curl's start, not 140: a 1-unit crumb); the Bold Italic's
         ƃ, rederived from the Italic's recipe, cut 16 into its stem by the
         copied 150 (narrowing 266 -> 255 at the top), now 269 straight, its
         bar 570 from the stem's left edge. Ʝ.sc ꞵ.sc follow (advances ʝ.sc
         -3/+5, ꞵ.sc +3/+3, the Bold Italic's Ʝ +6). Lint: the Bold Italic's
         Ʝ ꞵ.sc stubs gone, none new. Checks (scratch): ƃ's kink, ʝ.sc's
         smooth, Ʝ's base line gone; new in the Bold Italic: Ʝ smooth 2.3
         at 447,72, ʝ.sc kink 1.7 at 729,302, ꞵ.sc kink 2.8 at 82,87.
         ƥ Ƒ are drawn in the Italic (kept, their recipes unused): left as
         they were. The Italic's drawn ƥ has its ascender 110 wide on p's
         stem of 166 (the Regular's and Bold's at p's full stem; the Bold
         Italic's drawn one 218 of 270): for the designer.
         The designer, on the sheet: ʝ.sc's tail after the hook too short in
         the Bold Italic (10 units past the widened stem, Ʝ's 58): its own
         recipe there, recipe_bands.RunOn (its square end found, each edge
         run on 50 along its own tangent: square to the end, the edges broke
         by 6 degrees), below the baseline (-26; chosen over a flatter
         stroke ending on it); 51 past the stem, advance 926 -> 923, a 1.2
         degree kink listed. Baselines: quality-BoldItalic +3 -3, Italic -2,
         lint BoldItalic -2; 5 Bold Italic pairs before ƃ loosened 4-10 by
         kern_clear (its bar 16 further left). Family 4 done; next, family 5.
      5. Hooks on a terminal or arm, a line and a curl: Ƈ Ɠ (the line at
         1230 / 1279, 36 wide, on C's and G's terminal), ƈ ƈ.sc, Ƭ (T's
         arm), ⱳ Ⱳ (w's and W's arm), Ɲ (N's first stem); both italics.
         2026-11-30 (sheets approved by the designer, generated and
         committed: proofs/2026-11/hooks-measured-2026-11-30.pdf):
         recipe_bands.Stroke (the base's stroke read at a height, or
         upward across a bar; the recipe a function of its edges:
         data_italic spur_terminal hook_c_top bar_t_left bar_t_left_sc
         hook_n_stem hook_w_arm, data_bold_italic spur_terminal bar_t_left
         bar_t_left_sc). Pure: Ƈ ƈ (Italic), Ƈ Ɠ Ƭ (Bold Italic); Ɠ 1 unit,
         Ƭ 1.5 (Italic). Stale found: the Italic's Ɲ 16 left of N's stem and
         4 wider; Ⱳ 16 left of W's arm and 20 wider (77 copied, drawn at 98
         under recipe_scale); both carried into the Bold Italic. ⱳ drawn in
         both italics, ƈ in the Bold Italic: not read. The designer, on the
         sheets: Ⱳ's hook level with the serifs (1434) and fuller, as the
         Regular's (Italic 160/150, ball 75; the Regular's Ⱳ raised too,
         its curl from 1260, its top 1432: at 1434 the Bold's stood 3 over;
         begun 10 degrees back, lead: a stub of the level cut); Ɲ's hook the Regular's size (170/330); Ƭ's
         run-on at the bar's own thickness (79 on 69 stepped under it);
         ƭ.sc built on t.sc (Italic and its own Bold Italic recipe; not
         FontForge's draft: its arm ran 38 longer; NO_TRANSPLANT, or the
         Regular's was grafted on t.sc); ɲ.sc Ɲ enlarged (H -> h.sc), its
         hook cut and drawn again (ITALIC_REHOOK, the designer's variant D
         of four: enlarge swelled it into a lump, shut in the Bold Italic).
         test_hook_on_its_stroke (HEAD fails the Italic's Ɲ Ⱳ Ƭ ƭ.sc ɲ.sc,
         the Bold Italic's Ɲ Ⱳ ɲ.sc). Mended after the first generate:
         Ɠ's spur 29 in from G's terminal edge, Ƈ's 30 (one offset moved
         Ɠ 1 unit, FontForge redrafted ɠ.sc and ʛ kinked 6.4); the Italic's
         Ⱳ and ɲ.sc curls begun back (lead), Ⱳ's curl join faired
         (ITALIC_JOINS_SPLIT 1270-1360), ɲ.sc's line run on into its curl
         (a crumb), its ball's join smoothed (80-130; up to the right
         stem's top the Bold Italic's wobbled 7). Baselines: quality
         Regular +1 (Ⱳ smooth 2.1), Italic +2 -2 (Ƭ smooth 2.2, ɲ.sc smooth
         2.6; their zones gone), Bold +1 (ⱳ.sc smooth 2.2), Bold Italic -1;
         lint Bold -1, Bold Italic -1; shaping: Ⱳ's advance (Regular 2280
         -> 2321), Ɲ Ƭ in the Bold Italic. Family 5 done; next, family 6.
         Follow-up 2026-12-01: ⱳ.sc's hook up to its serifs as Ⱳ's in both
         italics (Italic: Ⱳ's construction at 0.725, hook_w_arm_sc; Bold
         Italic its own on its w.sc, the Italic's shut its hook; its join
         band kept right of w.sc's stem bracket: fair_joins x0). Advances
         Italic 1379 -> 1441, Bold Italic 1484 -> 1561; kink 1.0 at the
         arm's cut accepted. Sheet: proofs/2026-12/wsc-hook-serifs-2026-12-01.pdf.
      6. Top hooks on capitals' stems: Ɓ Ɗ Ƥ (the Italic copies B's stem
         as a point, 365, 166 wide; the Bold Italic finds it by height,
         only its cut boxes copied, 291), Ɦ.
         2026-12-01 (sheet approved by the designer, generated and
         committed: proofs/2026-12/top-hooks-measured-2026-12-01.pdf):
         recipe_bands.Stroke on the base's stem at 1280 (data_italic
         hook_stem_top, hook_stem_top_whole; data_bold_italic
         hook_stem_top, hook_h_stem_top, hook_h_stem_top_sc). Measured in
         derive_stage's frame: B's stem 298-478 (centre 388, 180 wide),
         the copied ring 365 / 166 (B before step C): 16 out on the left,
         the stem leaning 5 out into it from 400 up; Ɦ's 164 on H's 180,
         the stem narrowing 4 a side into it. Now the ring on the stem at
         its width (the hook's upright side 14 fuller), the cut a unit
         inside the left edge (Ɦ: 700, the whole stem curled). The Bold
         Italic's (their 166 curl kept: design, at 287 the eye closed)
         read only their cuts: pure (no outline changed; ɦ.sc's right cut
         in whole units, h.sc's edge 494.7). Scratch runs: the Italic's Ɓ
         Ɗ Ƥ Ɦ ƥ.sc ɦ.sc differ (ƥ.sc +1, ɦ.sc +6), the Bold Italic's ɦ.sc
         anchors only (6-9 right, with the Italic's); lint unchanged,
         checks lose Ɦ's smooth 2.3. test_top_hook_on_its_stem (HEAD
         fails the Italic's four by 4-6). Family 6 done; next, family 7.
      7. Curls at the baseline of c z s: ɕ ʑ ʐ ʂ, both italics (the
         terminal's position and the stroke under it).
         2026-12-01 (sheet approved by the designer:
         proofs/2026-12/curls-measured-2026-12-01.pdf): recipe_bands.Stroke
         on the base's bottom stroke read upward (across, pick 0) where the
         curl leaves it (data_italic loop_c loop_z hook_z hook_s,
         data_bold_italic loop_c loop_z hook_z). Stale found: the Italic's ʐ
         copied z's width (117) unscaled, drawn 138, centred 9 low: its
         turn's inner edge 21 under z's, a nub at the corner (now z's own
         thickness, centre 44); the Bold Italic's ɕ loop centred at 10 on
         c's -9..42, its outer edge 7 under c's; its ʐ 21 low and 26 thin,
         a sag of 11 under z's before the turn, but marked drawn
         (2026-11-08): kept, its recipe reads z for when it is not (the
         designer: leave it). ʑ: the polygon's root on z's edges at the cut
         (copied 8 below, 26 under the Bold Italic's top): under the tail.
         ʂ pure in the Italic; the Bold Italic's, rebuilt from the Italic's
         recipe on its own s (7 higher), got its stem's top from the turn's
         end (a fixed -70 left a sliver). Kept as design (the designer):
         the Italic ɕ's loop hairline (64 on c's 41: a point at the
         counter's lower right). test_curl_on_its_bottom_stroke (HEAD fails
         the Italic's ʐ, the Bold Italic's ɕ). Family 7 done; next, family 8.
      8. Currency strokes: ₮ ₸ ₵ ₲ ₡ ₿ ₩ ₫ ₴ (stem centres and letter
         extents; ₮ "centred on the Italic's stem, 650").
         2026-12-01 (measured: proofs/2026-12/currency-measured-2026-12-01.pdf;
         the designer's rules on it; before/after:
         currency-measured-after-2026-12-01.pdf): recipe_bands.Lines (the
         base's edges read at heights, or its ink bounds; data_italic
         tugrik_bars tenge_line cent_line colon_slashes won_bars dong_line
         bitcoin_stubs, data_bold_italic the same but won_bars). Stale
         found: ₮'s bars 16 left of T's stem (Italic), 25 (Bold Italic: marked
         drawn 2026-11-08 and kept, its recipe reads T for when it is not);
         the Regular's ₵ 20 left of C's middle (its comment's 126-1314 was
         the spaced frame, the numbers respace's undo frame; ₲ was right):
         now 708-772, the Bold's follows. Rules (the designer): ₸'s line 14
         past each end of T's arm as the Regular's (Italic was flush, Bold
         Italic 9 and 7 short); ₵ and ₲ one offset right of the letter's
         middle (back at 700 to top terminal), Italic 91 (were 94, 89), Bold
         Italic 112, as its ₲ comes out of the Italic's emboldened (were
         133, 110); ₩'s bars on W's ink, 24 past each side (were 4 and 54;
         the Bold Italic, emboldened, 23 and 19); ₫'s line from the bowl's
         back (were 8 inside, the Bold Italic 34) to 7 past the foot. The
         Bold Italic's ₸ ₫ their own recipes now (emboldened whole their
         lines grew less than the letter), at their old thicknesses (72,
         76), advances and letters' places kept (ITALIC_SIDEBEARINGS 17/17,
         24/22). ₡ ₿ pure (read, no outline changed). ₴ left: an attach on
         space, the S mirrored, consistent. The Regular's ₩ ₫ ₸ unchanged.
         test_currency_strokes_on_their_base, test_cent_lines_share_their_offset
         (HEAD fails all six). Baselines: quality Bold Italic +1 -2 (₲'s
         smooth node moved, 2.3 at 1233,1352; ₸'s step gone); lint and the
         other styles' lists unchanged; no advance changed. Sheet approved
         by the designer. Family 8 done.
      Probably nothing to read: the curl recipes that find their stroke
      by height already (Ƙ Ʋ Ƴ ƴ ʋ ⱳ.sc ɦ.sc ɠ.sc; only their cut boxes'
      x copied), the bars and slashes (ǥ ɉ ʉ ұ ᵽ, Ⱦ ⱦ ȼ.sc: they measure
      their stems; ratios and heights are design), the turned and
      enlarged forms (ɥ ɯ ɹ, ɴ ɦ.sc). Singles: ʝ ƛ (a diagonal across j,
      λ), ǂ (the click's bars).
- [x] The Bold Italic's tone letters are not bold (the designer,
      2026-11-29, build/proofs/samples.pdf p. 6, the IPA line's last four
      signs: ˥˦˧˨˩, U+02E5-02E9): their bars stand as thin as the
      Italic's. Done 2026-12-01. Measured (proofs/2026-12/tone-letters-weight-2026-12-01.pdf):
      the Regular's already light, stem and tick 64 = 0.58 of its bar `|`
      (Charis 0.92, Noto Serif 1.10; Libertinus has none), and make_bold,
      which weights stems by their weight but gives every horizontal the
      hairline's +8, made the bolds' ticks thinner than their stems (94 /
      72). The designer chose Charis's ratio: stem and tick of one weight,
      Regular 98 (0.91 of `|`), Bold 140 (0.87), the italics their
      uprights slanted (Italic 0.99 of its lighter `|`, Bold Italic 0.94),
      the ticks evenly spaced (proofs/2026-12/tone-letters-charis-ratio-2026-12-01.pdf,
      approved). scripts/tone_bars.py draws them from one table
      (draft_ipa_marks.py reads it); the Regular's redrawn, the Italic
      generated, the Bold's and Bold Italic's drawn and marked drawn.
      Not done: Charis joins adjacent tone letters into one contour glyph
      (a ligature per sequence); Myia sets them side by side.
- [ ] The Bold Italic's c_t and s_t: the ligatures' connecting hairline
      too fine, it reads as interrupted (the designer, 2026-11-29). To be
      made as heavy as the style's hairlines (see how the stroker takes the
      arch from c and s to the t, and the Italic's c_t s_t against it).
      Seen again on s_t by the designer 2026-12-01 (proofs/2026-12/reweight-followers-2026-12-01.pdf),
      beside the heavier s of the reweight: "hairline too weak".
- [ ] Weights to the references' range (family 5's stroke clusters,
      2026-12-01). The clusters' letters measured in the references with
      the check's own measure (build/logs/stroke-refs-*.tsv): Regular 13
      inside the range, 23 lighter and 13 heavier than every reference,
      23 with under two; Italic 32, 24, 18, 43. Trial on single glyphs
      (proofs/2026-12/weight-trial-2026-12-01.pdf) and in text
      (weight-trial-text-2026-12-01.pdf, italic-a-weight-2026-12-01.pdf);
      the designer: the reweighted text better, "especially as at 12 pt";
      not δ (the measure reads a stroke weight_thick cannot reach: +90 to
      move it, the top turned heavy), not the Italic 3, not the old-style
      3 8 (lighten_figures.py's weight kept). First batch, by
      scripts/reweight.py (lib org.myiadidot.reweighted, side bearings
      kept, composites along): Regular α ρ φ ψ thick strokes +22 +45 +48
      +28; Italic s +28, 6 -31, a's bowl +20 (of lighten_a's 40; colour
      0.95 -> 1.01 of n, references 0.97-1.07), the three marked drawn
      again. Found in the Bold (the designer: "remove the problem in bold
      ψ, reopen bold φ on top left"): weighted whole, φ's white between
      the left loop's terminal and the stem went 67 -> 39 (the Bold's
      closed), its stem met its foot at the bowl with a corner (a notch in
      the Bold), and ψ's thick right terminal went 22 out past its thin
      arm (the shoulder data_bold names). reweight.KEEP fades the weight
      out there (φ the gap 120-320 and the foot 40-480, ψ the terminal
      60-230), φ +48 for what the fades take (stroke 0.97 of n, gap 62);
      Bold φ the rounder way (data_bold.BOLD_ROUNDER: no slit left to
      find by weight). Bold φ gap 29 (HEAD 33), ψ's wobble gone.
      Batch 2 (2026-12-01): every remaining line of the summary measured
      again at HEAD and sorted in three. (a) Reachable and kept as saved
      (Regular master, Italic drawn): the trial
      proofs/2026-12/weight-trial-batch2-2026-12-01.pdf and its text sheet
      weight-trial-text-batch2-2026-12-01.pdf, all approved by the
      designer; taken: Regular Σ +31, Ɩ +37, ϟ +20, Ϟ +53, G -17, Ɠ
      -20, ω -25, ϖ -22, ϡ -53; Italic q -17, β -34, ω -17, 2 -39, З -22,
      Э -56 (marked drawn again; q relevelled after, a 2.1-degree break
      from rounding). Σ and З faded out
      at their serifs (reweight.KEEP): weighted whole, Σ's left tip lost
      its vertical cut and its right spur leaned (the Bold: a 2.9-degree
      kink, a bracket 5 past), З's bottom serif join ran 5 left past its
      end (the Bold Italic stroked a knot of nodes there) and its small cap
      split the top join at 4.8 degrees. Dropped after the first generate:
      the small ones (0.04 of the ratio each, too little to see), each of
      which brought a new finding where a generator read it: ℓ +6 (the
      Bold's loop 18 past its stem), W +10 (the Bold Italic's bracket
      wobble), ѵ +8 and ĸ +13 (Bold Italic extremes), к +11 (the Bold
      Italic's drawn қ no longer on it: 20% kept), p -11 (stubs where s_p
      ү ᵱ ᵽ join its edges, ұ's 20-degree wobble). ꞷ rebuilt too (derive's
      alias of ω, 1300 -> 1275 with ω): left at its old width, its offset
      no longer the cut's, so make_italic no longer took it for an alias
      and gave the Italic ꞷ the Regular's raw anchors (marks over it 176
      left, found in the shaping report). Not followed, as drawn in their
      styles (drawn.stale lists them; for the designer's eye): the Bold's
      Ɩ Ϟ Ɠ, the Italic's Σ G ϖ Ϟ ϟ. Ǥ ₲
      Ꞷ ꞷ.sc rebuilt by derive.py on the new G and ω (Ǥ ₲ reproduce HEAD
      exactly from HEAD's G; Ꞷ ꞷ.sc had drifted up to 12 units from their
      recipe, and the rebuild drops their kink and smooth lines):
      proofs/2026-12/reweight-batch2-derived-2026-12-01.pdf. Approved but
      withdrawn on the checks: ǥ (+34 made its stem 192 against g's 161;
      the reference measure read another stroke, g is in range) and ǀ ǁ ǂ
      (-18 left them 90 against the bar's 108 they are built from: if the
      clicks are dark, the bar `|` is the place, a question for the
      designer). (b) Beyond weight_thick (|amount| 80 or more, as δ):
      Regular Ɣ ζ ξ τ ϑ ς ϛ γ э є ℵ, Italic Ɣ ʐ ƹ z ẞ ℵ Ɲ ŋ.sc: by eye,
      a measure reading the wrong stroke or a letter to redraw. (c)
      Generated, a reweight in the UFO undone by the generators: Regular
      x.sc s.sc g.sc (smallcaps), Italic ʂ Ҳ Ʒ ʄ I 0 ɉ ɟ ʝ n.sc ʁ and the
      drafts x.sc w.sc v.sc z.sc: each in its recipe or fit; қ follows к.
- [ ] The Italic's x.sc: a bump on the right side of the left lower serif
      (the designer, 2026-12-01, seen on proofs/2026-12/weight-trial-2026-12-01.pdf).
      In the committed glyph: the hairline's foot bulges out at about
      368,120-140 (341,158 -> 368,119 -> 363,89, handles 339,150 / 367,137:
      an S where the bracket should run one way into the serif). x.sc is a
      small-cap draft fitted in family 3 (2026-11-23, accepted, lib
      org.myiadidot.accepted), so the fit's input or the fit is the place,
      not the generated UFO. Look at the Bold Italic's x.sc (accepted the
      same day) and the other fitted drafts with this foot (k.sc, the
      sc_feet row above) for the same bulge; no check found it.
- [ ] The Bold Italic's T: the bracket under the left arm is not round (the
      designer, 2026-11-27, seen on Ʈ). stroke_bold makes it four curves
      from the Italic's two (redrawn 2026-11-11): 732,1352 a corner with a
      zero-length line after it, 601,1315 and 512,1242 close together, and
      512 -> 363,1041 nearly straight (handles on the chord), so the turn
      crowds under the arm; the right bracket is one curve and round. No
      check sees it (tangents continuous; nothing measures how evenly a
      curve turns). Mend locally: the left bracket redrawn as two curves on
      the Italic's node structure at the Bold Italic's weight, T marked
      drawn; Ʈ Ţ Ť Ț Ƭ Ⱦ ₮ follow at the next generate. Sheet first.
      Worth a sweep afterwards: other Bold Italic brackets stroked into
      short curves with a long flat one (a curvature-evenness measure).
      2. Cyrillic descenders (Қ Җ җ қ ң ҷ ҳ): Italic 8
         (data_italic.descender), Bold Italic 5. The same `Tail`, curling
         left (cw), the stroke possibly leaning (x0 != x1), descender's
         run-on (`on`) and normal=False kept. Measured 2026-11-26: the
         same fault as the tails. The Italic keeps one depth (270, Қ Җ
         294: every curl starts at -150 on fixed radii per family), the
         Bold the Regular's (356, 458); the Bold Italic spreads (ң 316, ҷ
         308, қ 308, җ 312, Қ 350, Җ 355, ҳ 287), its radii copied per
         letter. Drafted (tails_entries.py): the Italic's six and the Bold
         Italic's five as exact refactors (start -150, radii as copied);
         audited 2026-11-27 in the frame: not exact, the Bold Italic's five
         copied lines stand left of their legs (Қ -11, Җ -17, җ -24, қ -16,
         ң -8 and 11 too wide), the build pulling the legs 5-10 at the cut;
         К's and Ж's legs are diagonals: the band must measure the lean too;
         the Italic's depth for the Bold Italic (rule A) a second, visible
         step for the designer's sheet. ҳ's diagonal stays numbers.
      3. Grafts, a piece of another letter scaled onto a stem (ɧ ɱ ɰ, in
         both italics: "251 / 241", "centred at 714.5"): both stems
         measured, as make_italic.build_own's ɗ already does. Drafted
         2026-11-26 (tails.py `Graft`, tails_entries.py: the Bold Italic's
         ɧ ɱ ɰ, the Italic's ɧ ɰ; the Italic's ɱ is a hook recipe). ɰ's
         cuts and clip are placeholders until measured in the frame; the
         Italic ɧ's taper keeps its absolute x (550-720). The module's
         name at install: scripts/recipe_bands.py (Tail and Graft), not
         tails.py.
      4. Curls off a stem's top or arm (Ɓ Ɗ Ƥ Ɦ ɦ.sc Ƙ Ʋ Ƴ ƴ ʋ ɠ.sc;
         Italic about 10, Bold Italic 11): derive.curl's `at` ("y", ...)
         already measures the start; only the cut boxes copy stem edges
         (Ɓ: "290, a unit inside the stem"): boxes counted from the
         measured run.
      5. Hooks off a terminal (ƈ Ƈ Ɠ Ƭ ƈ.sc) and the z/c curls (ʐ ʑ ɕ):
         placed on terminals, harder to measure than a stem. Last; perhaps
         left as numbers with a test that flags them when the base moves.
      6. Bars (ʉ ǥ ɉ ұ ᵽ): mostly the designer's choices (height, reach),
         not copies: left.
      The Regular's and Bold's recipes copy numbers the same way; finished
      and on bases that hardly move: after the italics.
- [x] (2026-11-26) The Italic's ҳ had a white crack right across its
      descender where the curl starts (607,-165: the outline ran 65 units
      in along the stroke's square end and back; no check or lint saw
      it): heading at 303, its curl's dir, descender() gave it no run-on
      and the line's end and the ring's start met a fraction of a unit
      apart. descender's `on` = 4 for ҳ alone (12 gave ң ҷ a kink).
- [ ] The Bold Italic's њ has a zero-width needle at 686,195-256 on the
      bowl's left edge. A detector for these (an on-curve point whose two
      neighbours leave it within 8 degrees, both arms over 15 units) found
      it and ҳ's crack; the rest it lists are crotches and tapered ends (m
      n и ш, ct st, §, ђ.sc), so it needs the arms on the outline, not the
      handles, before it can go into glyph_lint.
      Curls against `edges` (the mend of ʋ): each curl's stroke at its
      start against t at the style's scale (lowercase 1.19, capitals
      1.11-1.13): all within 2 units but ɽ (stem 146 -> 135 into the
      curl, ring 142; no line) and ҳ; nothing for `edges` yet.
- [ ] The derived letters, once their bases are final: the kink, smooth
      and extreme entries left in quality-Italic.txt, by family (a
      recipe's fault in the recipe, a letter's in the letter).
      `superior` smooth done 2026-11-22 (italic.md, "The superiors
      rounded smoothly"): 9 lines gone; the Bold Italic's ʷ ᵒ ᵘ ᶶ ⁿ, stroked from them, refitted (no finding, ʷ ᵒ ±1). Left
      (families.py --style Italic --family recipe): `attach` kink 6 (ɭ ɰ
      ʈ Ɽ Ⱳ Ꞵ, Ɽ's 7.4 degrees the largest), `attach` step 5 (ƃ ɖ ɧ ɳ
      ʝ), and singles by recipe (Sonnet).
      The Regular's `enlarge` family looked at 2026-11-24 (039bd942): no
      fault shared in the operation itself; ɢ ʛ's smooth node at 710,23
      (2.6 degrees, from enlarge's scaling of g.sc's 0.6) made smooth in
      the Regular's glyphs by smooth_joins.align (not in JOINS: that list
      runs on the Bold Italic only), Bold follows; 251 -> 249 lines. Left
      of the family: ɢ ʛ's step at 701,304 (design), and the lines that
      are the bases' own (Ɛ ɣ ɩ ɤ ʊ: one-letter faults, kinks and
      strokes of the 2026-10-16 start list). only_glyph.generate now
      applies ITALIC_JOINS/ITALIC_BOLD_JOINS/RUNS/CORNERS as rederive
      does (the Ƈ Ɠ test failed on a fresh frame dump without it).
      The t-bar sweep (diffenator + pairs, 2026-11-24, against 3b88d906,
      mixed with 23 later commits): t-family as expected in all four. The
      t-bar commit alone (c461b1de against its parent, by the sources): only
      t, its ligatures (c_t f_t f_f_t longs_t longs_longs_t s_t t_h t_t),
      ƭ ʈ ᵵ ṫ ⱦ and, in the Bold Italic, tcaron tcommaaccent ț ṭ ṱ ẗ and s_p
      (advance +1, an outline change: looked at when the Bold Italic's
      ligatures are next; not the t-bar's design); Italic and Bold Italic
      kerning.plist (19 and 168 values: the t pairs, and the Greek group
      pair sigma-mugreek -21 -> -22, the whole of σμ -1). ʐm +11/+14 is
      ʐ's advance (Italic 785->796, Bold 775->789; no kern pair in either);
      the Bold Italic's GDEF carets (+1..+4) follow its ligatures' advances.
      The Regular's `attach` family done 2026-11-24
      (`scripts/regular_attach.py`, sheet
      proofs/2026-11/regular-attach-2026-11-24.pdf, approved): no shared
      cause, a node each. Ʈ and ⁂ made again (Ʈ's ball by today's curl;
      ⁂ from the asterisk, whose four 2.3-degree seams were aligned), Ɲ's
      tail top moved onto N's edge lines, the rest smooth_joins.align
      (ʑ Ʝ ɮ Ϗ ɞ ʐ, Ʈ's stem into the curl); ɲ.sc ʝ.sc ϗ.sc, enlarged from
      Ɲ Ʝ Ϗ, made again on them (ɲ.sc ʝ.sc clean, ϗ.sc 3 lines to 2: a
      1.9-degree join of two lines at 677,541 and 935,-293's 2.6, which
      align does not move); ʐ's kerning against b h k l 24 -> 26
      (check-regular's kern step, its tail moved). Lines: Regular 18 gone,
      2 new (count keys); Bold 4 gone, 3 new; Italic 1 gone; Bold Italic 1
      and 1. The Bold's ʝ.sc: its smooth 2.5 at 111,-377 now a kink 3.8
      (113,-377; width 900 -> 904): the Regular's join there is now in
      line, the emboldening turns line and handle apart (HEAD's 1.7 off
      the other way hid it); left for phase 7. Re-deriving alone (a scratch
      run) mended only Ʈ's ball. Left: ɮ 828,540 (1.0, two lines), the
      steps of ɝ ₹ Ɑ (design), ɞ's zone and base lines. **ɮ's recipe is
      stale**: run again, it sets ʒ apart from the l (ʒ moved since); the
      kept glyph is right, the recipe to be brought to it before ɮ is
      ever made again.
      The Regular's `hook` family done 2026-11-24
      (`scripts/regular_hook.py`, sheets proofs/2026-11/regular-hook-2026-11-24.pdf
      and H-hook-left-trial-2026-11-24.pdf, approved): two shared causes,
      mended in the kept glyphs (ɓ ɗ ƙ ɦ ɧ no longer match their recipes:
      ɓ re-derived would be 1865 wide, not 1110). The join: hook_path takes
      the hook from f above 954, where f's straight stem ends, a 2.1-3.2
      degree corner on the stem (ɓ ɗ ƙ ɦ ɧ ɖ); f's 22-unit handles at
      648,1334 (1.2 degrees by rounding) scaled to 2.4 (Ɓ Ɗ Ƥ Ƒ). Ɦ turned
      the other way (the designer): its hook curled right onto the right
      stem and read "HA"; every reference and our italics curl it left; now
      Ɗ's recipe, the serif's right half kept (advance 1540 -> 1880, ɦ.sc
      1161 -> 1430). Quality: 8 lines gone, 7 hidden corners mended.
      Found on the way: **checks.construction skips a node beside a
      duplicate** (a zero-length line, `if not la or not lb`): 7 corners
      in the Regular's hook letters were hidden so, 3 more elsewhere
      (Italic ƙ 611,207 1.5; Bold Italic ж.sc 1185,321 smooth 2.6, ө.sc
      807,800 smooth 4.8). Collapse duplicates in the check (new lines,
      dated), or glyph_lint flags duplicates.
      Left in the Bold, the next batch (not approved 2026-11-24): the
      Bold's Ɦ ɦ.sc keep their drawn marks of 2026-11-07 (an aperture
      repair for the old right-curling hook), so they still curl right.
      Made from the new Regular (marks released, build/pending/bold-H-hook-left.pdf)
      the designer saw two faults, both of the Bold's hook family, not of
      Ɦ: (1) the inner curve: the Bold f's neck under its ball has a handle
      38 units past it (703,1456; the Regular's 646,1464), f's listed wobble
      663,1365 and extreme 665,1383, carried by rederive into Ɓ Ɗ Ƥ Ɦ ɓ ɗ ƙ
      ɦ ɧ ƥ.sc (their wobble and extreme lines): mend the Bold f's neck by
      hand (drawn), sheet of the whole family; (2) the stem not straight:
      f's stem widening into its top, mirrored, leans the stem's outer edge
      out from y 1000 (627 -> 572 by 1300; the Regular 634 -> 540, seen and
      approved there): keep the stem's edge straight up to where the hook
      turns, as make_italic.straight_stem for ɾ, on Ɓ Ɗ Ƥ Ɦ alike. Then
      release the two marks and generate. Also open: hook_path itself
      starting the piece no higher than f's straight top (the Bold's ɓ ɗ ɦ
      join kinks of 3.7-5.2 degrees, made by rederive; it changes the
      italics' hooks too: its own trial).
      Done 2026-11-24 (sheet proofs/2026-11/bold-hook-neck-stem-2026-11-24.pdf,
      approved by the designer): (1) the neck, in f, longs and ʃ alike
      (each emboldened on its own, the same fault), by hand
      (`scripts/bold_neck.py`, drawn): the node at the ball's side 5
      left, the arch's inner top at the Regular's share (621 -> 602), its
      handles at the Regular's shares; extreme and wobble gone, carried
      into the f/ſ ligatures and the hook letters. (2) the stem: make_bold
      straight_hook_stem, data_bold.BOLD_STRAIGHT_HOOK (Ɓ Ɗ Ƥ Ɦ straight to
      1100; 1050 and 1150 shown, the designer saw no difference in weight
      and took the middle). Ɦ ɦ.sc released (hook left, from the Regular).
      Found in the generate: ƥ.sc ɦ.sc, emboldened from the Regular's,
      brought the neck fault back (ɦ.sc 13 past): now enlarged from the
      Bold's Ƥ Ɦ (BOLD_REBUILD), ƥ.sc left with a 2.7-degree smooth at
      930,970 (a 23-unit handle's rounding, listed); f_b f_h f_k and their
      ff/ſ/ſſ forms: draft_ligatures.f_ligature cut the letter in at 1250,
      above fl's straight stem (1168): a 1.9-degree corner, 2.4 with the
      rounder arch; the Bold's now cut at FL_ARCH in_foot. Left: f.short's
      own smaller neck wobble (562,1398; a reviewed draft). hook_path
      starting no higher than f's straight top (the Bold's ɓ ɗ ɦ joins)
      still open.
      The Regular's `curl` family done 2026-11-24 (`scripts/regular_curl.py`,
      sheet proofs/2026-11/regular-curl-2026-11-24.pdf, approved): one
      shared cause, mended in the kept glyphs. On a diagonal stroke the
      ring meets edges not parallel to `dir`: the outer join's first
      handle 2-5 degrees off the edge line (Ƙ Ƴ ƴ Ⱳ ⱳ, Ƴ's a corner of
      4.8), the inner join crumbs of 4-13 units turning 10-27 degrees,
      hidden from checks.construction by their shortness (Ƴ ƴ Ⱳ ⱳ), and
      on Ƙ a 14-unit notch on the arm's upper edge (the ring starting 10
      inside it). Handles put in line, crumbs dropped, Ƙ's ring start
      moved onto the arm's line. ʋ's stem edge bent in 3 units below 60:
      straight at 926. ƙ.sc ƴ.sc ⱳ.sc made again. Scratch: Regular 7
      lines gone (with ƴ.sc's 3.6 kink), none new. derive.curl itself
      unchanged: a recipe made again would bring the joins back (the
      italics' curls are their recipes', not touched). Like the
      duplicates above, **checks.construction does not see corners
      between segments under about 12 units**. ⱳ.sc made again came out
      with a 3.1-degree corner beside its ball (1725,837, an 11-unit
      handle: hidden in the Regular, a wobble in the Bold): aligned in
      the script's small-caps step.
      The Bold: Ƴ followed (its 5.0 kink gone, with ƴ.sc's 3.5); its ƴ ʋ
      are drawn, its Ƙ Ⱳ ⱳ made by the Bold's own curl recipes: the same
      join faults there (Ƙ 1401,1111, Ⱳ 1943,1120, ⱳ 1318,700 and
      1671,715), for phase 7.
      Left of the family, older and also hidden (short segments): where
      the ball meets the ring's outer edge, 3-5 degree corners on Ƙ
      (1329,1111), ƴ (1164,714), ⱳ (1591,714), ƴ.sc (1163,807): their
      balls are from before derive.curl put the ball on the edge's normal
      (2026-11-22). Made again on today's curl (as Ʈ was) they would
      lose them but bring back the joins mended here: re-derive, then
      regular_curl.py on the new coordinates, on a sheet. ʋ's own ball
      (drawn 2026-10-27) has corners of 8-14 degrees at 550,661 and
      410,727-418,742: a look by the designer first.
      Next of the Regular's operations: see families.py (`ezh`, `bar`,
      `superior`, `stretch`).
      The joins batch done 2026-11-22 (italic.md, "The recipe joins"):
      ɭ ʈ Ⱳ Ꞵ ƃ ɳ ɧ ɖ. Left: ɰ (ɥ's descender 2.3 degrees past the slant:
      set it at the slant, then fair), Ɽ Ʈ ɖ's curl balls (derive.curl
      places the ball on the ring's parametric angle, not the outer edge's
      normal: a 4-7 degree corner with unequal radii in every style; a
      shared change, `make regress` and `make diffenator` first, or left),
      ɱ's ledge (made by `hook`, which has no taper), ʝ designed (its
      crossbar's square end), ɧ's 271,955 from ɦ.
- [x] (2026-11-24, scripts/regular_signs.py) ! looked much fatter and
      darker than ?, ¡ than ¿ (the designer). ink(!)/ink(?) is 0.72-0.88 in
      every reference and 0.78/0.77 in our italics (their signs from Old
      Standard, 2026-11-16); the Regular had 1.04, the Bold 1.08: Theano's
      ? a round head on a hairline stem (239k against the Didots'
      281-332k). Option B of build/pending/exclam-question-options-2026-11-24.pdf
      chosen (proofs/2026-11/exclam-question-B-2026-11-24.pdf): ! ? ¡ ¿
      from Old Standard Regular's OTF, scaled to the cap height (2.014),
      its side bearings and own ¡ ¿, turned to the Regular's clockwise
      contours, redrawn onto clean nodes (redraw.py, dev 2.5-3.0); ratio
      0.75. Their kerning is kern_clear's own (undone and measured again).
- [x] (2026-11-24, same batch) ʔ made on the new ?: by `nodot` it ended
      in Old Standard's teardrop. Now derive.glottal_stem: the ?'s head
      lifted to O's top (every reference's ʔ reaches its H or above; ɂ
      ɂ.sc then on their zones), cut where the stroke heads down, a neck
      of two curves continuing its edges into a straight stem; in the
      Regular ı's stem and foot serif (Charis, Libertinus, Noto Serif,
      DejaVu, Cambria have one), in the Italic a plain stem at the same
      weight (164, was 112; the designer: no serif in the italic), the
      Bold from its own ? and ı (BOLD_REBUILD). Followers made again: Ɂ ʕ
      ʡ ʢ ɂ ɂ.sc ˀ ˁ; ˀ now from ʔ as ˁ from ʕ (from ɂ it stood at 1149
      against ˁ's 1469). The foot serifs (the designer asked whether they
      are of one kind): the Regular's are flat hairline slabs, one size per
      kind (capitals 592 wide, 192 over, 53 thick; lowercase 448, 142, 49;
      small caps 398, 117, 48; superiors 273, 79, 37); ʔ ʕ ʡ ʢ have the
      lowercase's and ˀ the superiors' to the unit; ɂ ɂ.sc, scaled from
      ʔ, had 85 and 103 over and lighter stems: now ʔ's head scaled and
      seated on ı's and ɪ's own stem and serif (glottal with enlarge). Sheets: proofs/2026-11/glottal-serif-trial-2026-11-24.pdf,
      proofs/2026-11/glottal-batch-2026-11-24.pdf (approved but ʢ, whose
      stem the bar interrupted: the contour direction, below).
- [x] Contour direction: nothing checks it. The Regular winds every glyph
      clockwise; Old Standard's CFF outlines wind the other way, and the
      new ? took that direction until ʡ ʢ's bar, merged across ʔ's stem
      (derive.merged: one path, nonzero winding), cancelled against it and
      left a hole (2026-11-24, mended in regular_signs.py). The generated
      styles already hold glyphs winding counter-clockwise (2026-11-24,
      before this batch): Italic 20 (the old-style figures, n.sc s.sc ɴ
      ...), Bold 73 (ƃ Ɔ Ǝ ƛ Ɯ Ɲ Ʈ Ʊ Ƹ ƹ ǝ ...), Bold Italic 90. One cause
      found: make_bold's TRANSFORMS (a mirrored letter moved from its
      Bold base: ʕ Ɔ Ǝ ...) mirror the base without turning its contours
      (the Bold's and Bold Italic's ʕ wind counter-clockwise; the Bold
      Italic's ʢ, its bar merged across that ʕ, had a hole). For the
      batch, derive.merged turns a piece that winds against its letter
      (no change where they agree).
      Done 2026-11-24: `scripts/winding.py` (the check, each contour by
      its depth; tests/test_winding.py, every style) and its orient(),
      called last before saving in make_bold.write (the Italic's writer
      too) and smallcaps. The second cause, the larger: pathops' simplify
      and op return counter-clockwise outers by default, so every
      pathops result saved without draw_path's turn wound the other way
      (Ⱥ Ȼ ∅ ⊗ ฿ ...; Bold ʝ and Bold Italic ɨ ᶤ wound both ways, the
      body made, the dot kept). One place for all, not each site turned.
      Side effect: the Bold Italic, stroked from Italic glyphs now wound
      clockwise, came out a few units otherwise (the old-style figures,
      s.sc, ϟ.sc, є.sc); ж ж.loclBGR җ worse (the middle stem narrowing
      into its foot): kept as at 522505e2, turned, and marked drawn.
- [x] (2026-11-25: lines meeting straight one edge, a6395703; ж ж.loclBGR
      җ released, stroked with an even middle stem, approved on
      proofs/2026-11/zhe-released-2026-11-25.pdf; the rest below.)
      The Bold Italic's stroker depends on contour direction: the same
      Italic letter wound the other way strokes a few units otherwise
      (its passes walk the contour in order: crotches, rigid, one_way,
      blend). Now that every input winds clockwise this no longer varies
      between runs, but ж's middle stem (wound clockwise) narrows into its
      foot. Find the pass that does it; then release ж ж.loclBGR җ
      (drawn.py --release) in the Bold Italic.
      **In progress (2026-11-24 night, uncommitted in the working copy:
      scripts/stroke_bold.py; `make generate` run, log build/gen_edges.log).**
      Found: stage i, the node positions. A node between two lines turning
      under CORNER (28) was moved by the leaving line's weight, so the
      arriving line became a wedge, which one by the contour's direction.
      ж: its middle stem's left edge is two lines 0.4 degrees apart at
      595,36 (a 36-unit line at the foot): as wound now a flare 221 -> 230
      at the foot, reversed (the saved ж) a taper 232 -> 220. Fairing,
      one_way, blend play no part. Change: `edges()` and EDGE_TURN 3:
      lines under 3 degrees are one edge, one weight (samples' mean);
      turning more, each line parallel by its own weight, the node where
      they cross (mitre), unless the crossing takes more than EDGE_KEEP
      0.5 of either line (it would fold: λ), then the two weights' mean.
      Scratch trial (scratchpad edge_trial.py, against the old module):
      ж even 222 -> 220; W's thin diagonal no longer a wedge thickening into
      its serif (today up to ~25 units at its top); λ's thick diagonal less
      thinned at its top (mean at the guarded node); Z ʈ small; Y ф ү n h o
      unchanged. Sheet for the designer:
      build/pending/bolditalic-line-edges-trial-2026-11-24.pdf (Italic |
      today | new; W and λ were approved as they are on 2026-11-20: the
      designer decides). Next: what moved in the generate (git diff
      --stat sources/, `make diffenator`, the Bold Italic counts before |
      after as docs/claude/stroking.md "How to test a change"), a sheet of
      every letter that moved, then the designer; ж ж.loclBGR җ released
      only after (still marked drawn, so the generate keeps them). Also
      add a test (tests/test_stroke_steps.py): ж's stem stroked both
      ways the same, edges() on a toy contour.
      Generated 2026-11-25 (exit 0; only ɂ's known recipe failure): the
      Bold Italic alone moved, 35 glyphs and kerning.plist: W Z ʒ ƛ Ɲ ǆ.sc
      ǳ.sc ɭ ɮ ɲ.sc ɺ ɻ ʃ я җ.sc қ.sc ү ұ ᵘ ᶶ ẑ.sc ẓ.sc ẕ.sc ₡ ₩ ₹ Ɀ ⱳ.sc
      Ʞ w.sc z.sc ź.sc ž.sc ż.sc ζ (uni1D52D, uni1D58, uni1DB6: see
      the names). λ and ʈ not among them (drawn or rebuilt in this style).
      Left after it: n h o ф still differ by direction by 785-3260 units²
      of area (another stage, likely the sampling along each segment from
      its start node, as the wobble check had).
      Checked 2026-11-25: `make reproduce` clean; stroke tests pass, with
      two new ones in tests/test_stroke_steps.py (edges() on a toy
      contour; ж W Z stroked from the Italic either way differ at most
      1000/1650/250 units², was 3194/13185/1236: a ratchet, only shrinks).
      Counts before | after (Bold Italic): kink 79|80 (gone ɻ 2, Ʝ;
      new ү ұ ᵘ ᶶ, 1.0-2.5 degrees), wobble 138|139 (new я 623,265 5 deg;
      ұ's two became one at 178,-375 49 deg), smooth 58|56 (ұ's two gone),
      extreme, step, corners, lint, strokes unchanged; g2 jumps 1092|1090
      (ɻ's 32 gone). Largest moves: W Ⱳ 52 (the thin diagonal's top now
      turns at 1047,1190 into its bracket), ɮ 75 (handles), ₡ 43,
      z.sc and its composites 25 (the diagonal's foot node). Sheet of all
      35: build/pending/bolditalic-line-edges-moved-2026-11-25.pdf
      (Italic | HEAD | new, zoom on the nodes moved). Waiting for the
      designer; ұ's 49-degree wobble and я's new one to look at first.
      Not run: make diffenator (git diff of sources/ already lists all
      that moved: the Bold Italic's 35 glyphs and 2 kerning pairs).
      Designer 2026-11-25: all approved but ɻ, "a big step in the downward
      stroke": the Italic's too (ɹ's stem flares into its bowl, 50 wider
      than the tail at the cut). Mended in data_italic's ɻ recipe: a left
      "taper" piece. Generated with it (only ɻ moved in the Italic; the
      Bold Italic the same 35 and „ɻ's kern dropped); ɻ Bold Italic: kinks
      3.7+2.1 -> 1.2 deg, a new smooth 2.5 deg at 485,-136 (tail into
      curl). Sheet build/pending/rhook-taper-2026-11-25.pdf; then
      baselines, commit, release ж ж.loclBGR җ.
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
- [x] (2026-11-25) rejoined merged the cleaning's pieces into one cubic
      unchecked: π's left leg 91 units off what was stroked (a straight
      wedge for the Italic's curved foot), д.sc 39, į 34, and a node's
      anchor 0.02 units further flipped it. REJOIN_ERR 2: a run is merged
      only within 2 units of its pieces, else cut at its middle and each
      half tried. Bold Italic: 439 glyphs moved (40 by 10+ units), sheet
      build/pending/bolditalic-rejoin-guard-2026-11-25.pdf; the designer
      chose this (option 1) over a 12-unit guard for the gross ones only.
      Quality: 20 lines gone (t.sc kink and smooth, ʈ.sc ⱦ.sc ꟈ kinks, π
      extreme, 12 wobbles), 37 new: the merge had smoothed over small
      bends in the stroked pieces. The joins blend asks for (its short
      curves, `asked`) are merged as before (else м's step came back).
      ө.sc's bar union needed wider nudges (make_bold, ±0.4 x, ±0.6 y).
      test_stroked_the_same_either_way now measures the largest distance
      in units (XOR read ж 9866 units² for 0.97 units).
- [x] Bold Italic ᵽ's descender (designer, 2026-11-25, on
      proofs/2026-11/bolditalic-p-bar-bowl-2026-11-25.pdf): the foot serif
      does not look good (its left bracket gone, a flat corner where p has
      a round one), a knee on the stem's left edge just above the serif,
      and the bar not centred on the stem (longer to the left). All three
      in HEAD's too; the Bold Italic's p is clean, so it is ᵽ's making:
      the bar low (Regular recipe ("ᵽ", "bar", "p", ("x", -290)), as
      sloped in the Italic) comes so near the foot serif at this weight
      that the union with p loses the bracket. Look at the Italic's ᵽ as
      well (its bar also longer left); then the bar's height and centre
      in the recipe or the italic's band, ᵽ.sc alike; sheet.
      (2026-11-26: the bracket and the knee mended, not by the bar: the
      bracket is drawn by stem_joins at finalize, which took a stem's
      edge only as one line STEM 200 long, and ᵽ's below the bar is 45;
      a stem cut by a bar now counts (stem_joins._through_bar), ᵽ's
      foot is p's, Ң mended alike; sheet
      proofs/2026-11/bolditalic-barred-stem-feet-2026-11-26.pdf.
      Left for the designer: the centre. Along the bar, from the stem's
      edges at the same height, the Bold Italic's is 143 left, 154
      right; the Italic's 168 | 168 (the Regular's 142 | 168, cut at p's
      ink on the left). Against the foot serif, which stands out further
      right than left, the bar's centre is 19 units left of the serif's
      (Italic 17): the likely "longer to the left". Move the bar right
      to the serif's centre, or keep it on the stem? ᵽ.sc not measured
      (its bar on the bowl, at 260). ұ (uni04B1) loses ү's left foot
      bracket the same way but is not mended by this: its stem's edge
      above the bar stands 5 units out of line with the edge below (a
      step at the bar itself); see ұ apart.)
      (Done 2026-11-26, the designer: move the bar. The Italic's recipe
      centres it over the serif, (150, 185) out; the Bold Italic's ᵽ and
      ұ are their bar on the finished p and ү (ITALIC_BOLD_REBUILD), as
      ʉ ɉ: ᵽ joined to p had its bowl's curve split by the union (a
      2.5-degree kink), ұ stroked whole its step at the bar. stem_joins
      reads a barred edge's pieces against their chord (ұ's 90 and 136
      units, a degree apart by rounding): ұ.sc and the superior 4 mended
      with it. Sheet
      proofs/2026-11/bolditalic-p-bar-centred-u-bar-feet-2026-11-26.pdf.
      The upright ᵽ left as it is, its bar 142 | 168.)
- [x] (2026-11-26: not in the pieces: the guard itself. apart's fixed
      sample counts left gaps of 8-13 units on a long curve and read
      sound merges as strays (α's, 0.7 units off, as 6.7), so the
      cleaning's cuts at inflections and extremes were kept and fair_arcs
      bent the curve there. rejoined now measures with strays, about one
      unit between samples, point to polyline; REJOIN_ERR 2 still refuses
      π's 91 and д.sc's 38. 35 of the guard's 36 quality lines gone, 178
      glyphs moved, n.sc ɴ's left foot on the Italic's diagonal again, ɶ
      ƭ.sc cleaner; new lines in ꟈ ʞ.sc ө.sc җ.sc ſh ﬀb n.sc ʽ я ᵳ; ж
      stroked 2.93 units apart by direction, as with no guard. ʝ's tail
      bar run on 90 to the right in the same batch. Sheets
      proofs/2026-11/bolditalic-rejoin-dense-2026-11-26.pdf,
      bolditalic-jcrossedtail-2026-11-26.pdf. Left: ʲ's and ч's wobbles,
      in the stroked pieces.)
      The 25 wobbles (4-6 degrees) and 9 smooth lines the rejoin guard
      showed in the Bold Italic (α ψ ɐ ʈ.sc Ʊ м ф ч щ ʔ ʕ ɶ џ ɦ @ ...,
      quality-BoldItalic.txt dated 2026-11-25): bends in the stroked
      pieces themselves, one family; find the stage that makes them (the
      pieces before the cleaning, then fair_arcs) and mend it there.
- [x] (2026-11-24: each contour read clockwise, by its area, and its
      lobes grouped round from a break or a change of sign;
      tests/test_quality.py test_wobbles_read_either_way. All four styles:
      the same findings with every contour reversed or begun elsewhere.
      Bold +ɮ ѳ.sc ∅ ⸎, -a ą ɐ ʉ; Bold Italic +‛ u.sc.horn ә.sc Ө ө, -ß ᵃ;
      ѳ.sc ∅ u.sc.horn Ө were missed either way, their lobe split at the
      start; the gone ones were 3.1-4.9 degrees, one way only)
      The wobble check depends on contour direction
      (scripts/quality/checks.py, reversals): it samples a contour at
      fixed steps from its start, in its direction, and groups the turns
      into lobes without wrapping round, so the same outline read
      backwards finds other wobbles near the thresholds (2026-11-24: the
      Bold's quality list gained 6 wobbles and lost 1 with only its
      directions turned; HEAD's Bold Italic 7 read backwards had two).
      Make it the same either way (e.g. sample from a fixed point, wrap
      the lobes round, or take both directions), then accept the lists
      once with that as the reason.
- [x] (2026-11-25: ɂ's own Italic band; the Bold Italic's kept whole as
      ʔ, approved) make_italic prints "recipe failed: ɂ (glottal): glottal_stem:
      uni0294 crosses 967 4 times, not 2" (make generate, 2026-11-24,
      after 522505e2); the Italic's ɂ stays as saved. Find why the
      Italic ʔ is crossed four times at 967 (the head's cut height) and
      make the recipe run again.
      Found 2026-11-25: not ʔ's shape. make_italic.build_own took every
      `glottal` op as the Italic's ʔ (ITALIC_GLOTTAL on its source), so
      the Regular's new ɂ recipe ran ʔ's cut on ʔ itself. Now build_own
      leaves a banded glottal to derive.build, and data_italic gives ɂ
      its own band (ITALIC_GLOTTAL_SMALL: ʔ scaled to o, its head lifted
      to 884, a plain stem of 164 as ʔ's, no serif). The committed ɂ was
      still the sloped Regular's, with ı's foot serif. `make only`:
      checks and lint clean, 22 nodes to 15. Sheet
      build/pending/italic-glottal-small-2026-11-25.pdf, approved by the
      designer. Generated: only ɂ moved (Italic 645 -> 644, Bold Italic
      715 -> 720). The Bold Italic's rebuild from its own ʔ strays (the
      band's stem is the Italic's 164): kept whole as its ʔ
      (ITALIC_BOLD_KEEP_WHOLE, one line more in emboldened-whole,
      accepted by the designer). Open: a Bold Italic band for ɂ (and ʔ)
      at its own stem weight, to build both from the Bold Italic's ?.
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

- [ ] Sheet Regular | Bold | Old Standard Bold for the core set, and
      measure per letter: counter area, aperture, join thickness where
      arches and bowls meet stems, ball size, width gain (rounds against
      straights).
- [ ] Pilot on a e s g n o: counters and apertures opened, joins
      thinned, balls in proportion; review at 144 and 12 pt against
      today's.
- [ ] If a correction recurs in a family (all arch joins, all balls), it
      goes into make_bold as a rule for that family; what is one
      letter's stays a hand fix marked drawn.
- [ ] Batches as in phase 5; then the long tail: wobbles (134) and kinks
      (78) by family, the 11 letters still emboldened whole
      (`emboldened-whole-Bold.txt`) each a recipe at the Bold's weight
      or a recorded decision.
- [ ] Marked "to review" in FONT-DESIGN.md: the hooks' inner corners
      after stem_handles (J ȷ ɽ ɳ Œ), the middle tildes' weight.

## Phase 8: the Bold Italic

Model: Opus by F3's map and F4's measures; Sonnet for batches and the drawn glyphs' comparison.

No further hand fixes before phase 5 is through: a glyph marked drawn
does not follow the Italic, so each would be redone.

- [ ] Before phase 5 changes the Italic: list the 53 drawn Bold Italic
      glyphs with what was fixed in each (FONTLOG, the review documents),
      so each can be judged again against its regenerated version.
- [ ] After each phase-5 batch: regenerate, and compare stroked-from-
      clean against today's on a sheet; checks.py counts (wobble, kink,
      smooth) per batch, to see what the clean input alone gives.
- [ ] For each drawn glyph whose Italic base changed: regenerated beside
      drawn; keep the better, redo the fix on the new outline if still
      needed, or drop the mark.
- [ ] What the Bold decided in phase 7 carried over as measures, not
      outlines: counter and aperture gain, join thinning, ball size,
      width gain, set as the stroking's parameters or family rules where
      they are a family's.
- [ ] Core set finished by hand to the gate (against the Italic's node
      counts), batches as in phase 5, at 72 and 144 pt beside the Italic.
- [ ] The exits and entries: Codex's audit found the stroked exits much
      lighter than the by-weight ones (n's 178 -> 48); settle their
      weight in words at text size on the clean letters.
- [ ] Its own spacing after the letters are final: sides by
      derived_spacing.py and evenness.py, then phase 3's kerning for
      this style again.
- [ ] Open from FONT-DESIGN.md if still there after regeneration: ⱳ.sc's
      kinks at the curl; ᵘ ⁿ's 32-degree corner; 𝑙 to smooth; the 8
      letters emboldened whole; the step candidates (₿ ǥ ɉ bar ends, ₡ ₹
      ₮, ꞁ ɑ.sc ⱦ.sc) and the 2026-11-09 verdicts not yet carried out
      (ɉ's bar, ɝ's hook, Italic Ⱦ's top, ₮'s bars, Bold ǥ ₿).

## Phase 9: screen and print proof

Model: Sonnet and the agents; the reading is the designer's.

- [ ] Before phase 5 (decided 2026-11-22): the Italic's colour alone,
      a small printed sample of Regular and Italic paragraphs at 9-12 pt
      (from `proofs/textpages.tex`): accept the Italic about 5 % lighter
      or raise `make_italic.py` WEIGHT a step, so that phase 5 redraws
      on the final weight.
- [ ] Along phases 5-8: `make qa`, `make udhr` and the screen checks
      below rerun now and then, new findings only (no reading).
- [ ] After phase 8, once: printed text pages (`proofs/textpages.tex`) at 9, 10, 11, 12 pt in
      the four styles, mixed roman/italic/bold paragraphs, in German,
      French, Greek, Russian, Vietnamese; read for colour between styles
      (the Italic about 5 % lighter than the Regular: accept or raise
      `make_italic.py` WEIGHT a step, on this evidence only).
- [ ] Screen: `scripts/quality/smallsize.py` and hint_zones at 9-16 px
      on Windows (ClearType/DirectWrite) and FreeType; the remaining
      `hint-zones*.txt` entries have verdicts, so only new findings count.
- [ ] `make udhr` read through once per script for stray pairs.
- [ ] `make qa` (fontbakery) clean but for the allow-lists.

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
- [x] Letters that compose from existing glyphs: Ẁ ẁ Ẃ ẃ Ẅ ẅ Ỳ ỳ, the
      Irish dotted Ḃ ḃ Ḟ ḟ Ṁ ṁ Ṗ ṗ, Ǆ-ǌ, ḁ ḉ ḝ.
      Done 2026-11-14, before the release at the designer's wish: 86 of the
      88 Latin letters Charis has that compose from Myia's glyphs (Ǖ-ǜ Ǟ-ǡ
      Ǵ ǵ, the inverted breve and double grave ones, Ḃ-ẙ, ẛ on ſ with f's
      anchors) and the 12 digraphs Ǆ-ǌ Ǳ-ǳ (composites.DIGRAPHS: two
      letters at their kerning; kern_groups.ALIKE; smallcaps ǆ.sc ...).
      Left: the 32 Cyrillic ones (ӑ ӓ ӛ ...: outside basic Cyrillic).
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
