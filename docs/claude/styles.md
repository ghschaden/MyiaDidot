# Generated styles: Bold, Bold Italic, Italic

Moved from CLAUDE.md (its ground rules apply).

- The Italic, Bold and Bold Italic are generated: change them only through
  the Regular or their generators (a recipe, a constant in make_italic.py /
  make_bold.py), never by editing or scripting the generated UFO alone, or
  the next run undoes it. `make reproduce` (≈40 s) reruns the generators
  into build/reproduce/ and lists whatever would change; run it before
  committing changes to the generated styles. In the Italic, the Bold and
  the Bold Italic a glyph marked with `scripts/drawn.py` (lib
  org.myiadidot.drawn: date, why, its source letter's fingerprint; the one
  mark, docs/claude/drawn.md) is put back as saved by make_italic, by
  make_bold (before the derived letters are built from it, and after
  finishing) and by smallcaps; `drawn.py UFO` lists them and flags those
  whose Regular or Italic letter changed since. A style's marks never pass
  to the style made from it (make_bold strips the Italic's). Use it for
  a finished letter whose remaining fault is its own (
  2026-11-03: global repairs of the stroker moved hundreds of letters to
  fix a few); leave faults many letters share to the generator.
- **Bold** (`sources/MyiaDidot-Bold.ufo`) is generated from the Regular by
  `scripts/make_bold.py` (then `smallcaps.py` on it, `make normalize`):
  rerun it after changes to the Regular until the Bold has reviewed edits
  of its own. Tests and baselines are per style (`style_data` in
  tests/conftest.py: `shaping-golden-Bold.json` ...;
  `update_test_data.py --ufo sources/MyiaDidot-Bold.ufo`). Derived letters
  are made of the Bold's own base where the source letter is its base
  turned or mirrored, or keeps all of it (`follow_bases`): emboldened
  whole, their junctions thicken unlike the base's strokes. Letters that
  attach a scaled-down glyph (ɬ Ꞁ's ring, ⁂) take it at the weight of its
  scale (`attached_small`). Those that cut their base (hooks, Ц's tail)
  are made again by their recipe from the Bold's own glyphs (`rederive`;
  what recipes draw by number at the Bold's stems and hairlines,
  derive.STROKE_KEY), kept where the result stays close and clean; recipes
  that miss in the Bold are reviewed exceptions (BOLD_KEEP_WHOLE,
  ITALIC_BOLD_KEEP_WHOLE). A hook cut placed at the source's foot-serif
  top is raised to the Bold's taller serif (`serif_top`); a result close
  to the emboldened letter but set wider or narrower keeps that letter's
  side bearings around its new outline. Before it is judged, a rebuilt
  letter loses the specks its cut leaves apart (drop_specks) and has the
  pinholes filled where the emboldened letter has ink (fill_pinholes). The paragraphos ⸏ ⸐ ⸑ are emboldened as marks.
  Neighbouring serifs that emboldening brings into a partial join (a notch
  over a hair-thin joint: the Bold Italic's v.sc w.sc Π Ш, ʌ.sc's feet)
  are kept apart, their tips shortened in the source (part_serifs); in the
  upright Bold serifs facing each other across a counter keep the gap's
  share of it (keep_gaps: `docs/claude/bold.md`, B1); serifs
  joined over their whole height (x.sc's inner feet, by bridge) stay joined.
  Letters are emboldened by stroke weight (`derive.embolden_by_weight`:
  thick strokes +AX across in any direction, hairlines only AY; a node's
  weight from its edge's thickness, junctions take the thick stroke's;
  corners between straight edges where the moved edges meet), so the
  contrast is a Didot bold's. Glyphs made small (superiors, numerators,
  modifier letters, ª º: `small_glyphs`) at their scale; marks plainly
  (MARK_AX). Each glyph's side space is then fitted optically to the white
  the earlier emboldening gave it (`optical_fit` against `embolden`'s
  result), so the spacing and kerning tuned on it hold; Greek/Cyrillic pairs
  still off go into BOLD_KERNING / ITALIC_BOLD_KERNING (final values: add to
  what the pair had). Where emboldening by weight leaves a slit, the
  weighted `embolden_simple` is taken if it has fewer faults. In the Bold
  only (the Bold Italic's not yet reviewed): that way keeps smooth nodes
  smooth (keep_smooth), and by weight a short edge running on into a curve
  takes the curve's weight (runs_on: ƒ's stem under its bar). In both: a
  fitted curve that bends both ways where its source bent one way has
  its handles moved toward its nodes' as far as takes that out
  (keep_bends; BOLD_FIT_AS_IS / ITALIC_BOLD_FIT_AS_IS opt a letter out).
  The closed rounds o O 0 (OVALS) are then refitted from the lighter
  style's curves to the emboldened box and ink area (`oval`).
  The slashed rounds Ø ø ø.sc (SLASHED) are their round so made plus
  their slash as one bar emboldened apart (`slashed`), spaced as the round.
- **Bold Italic** (`sources/MyiaDidot-BoldItalic.ufo`) is generated from the
  Italic by the same script: `make_bold.py sources/MyiaDidot-Italic.ufo
  sources/MyiaDidot-BoldItalic.ufo` (then `smallcaps.py` on it, `make
  normalize`); it works in the upright frame (deslanted by the italic
  angle). Rerun it after changes to the Italic. Its own tweaks:
  ITALIC_SIDEBEARINGS / ITALIC_ANCHOR_NUDGE in data_bold_italic.py. Its letters
  are emboldened by their strokes, not by weight (`stroke_bold.py`,
  2026-10-28, the review; the results kept from run to run by
  `stroke_cache.py`, keyed by the outline, the arguments, the source of
  stroke_bold and all it imports, the packages and MYIA_* settings, in
  ~/.cache/myiadidot: about 9 of make generate's 11 minutes otherwise;
  MYIA_STROKE_CACHE=0 strokes everything afresh): each stroke section's weight, smoothed
  along the outline between crotches, moves it out (ITALIC_AX across a
  stem, ITALIC_HAIR across a hairline, AY up and down; a shallow diagonal,
  z's spine, weighed nearer the horizontal and gaining up and down too,
  away from the zones), no side further than a quarter of the white in
  front of it (a loop's eye stays open); redrawn with the Italic's own
  segments (one cubic per curve, its extremes kept), so the curves are as
  few and round as the Italic's; two curves meeting smoothly share one
  curvature (G2, stroke_bold.G2: each within 3 units of its own fit, else
  left so; a curve into a line is not made straight there); serif brackets move whole, keeping their
  radius; a crotch between two lines is where the moved lines meet. A
  curve running smoothly into a line, split short just before it (the
  cleaning's cut at an extreme; under BLEND_SHORT, 40 units), takes on
  the line's weight towards it over BLEND (120) units where the two would
  move over BLEND_STEP (4) units apart (`Strokes.blend`, 2026-10-29,
  Codex's review: y's descender met its inner line in a sideways step,
  that line's mean weight lowered by the crotch above it; not short
  curves between two lines, no blend lines those up); in such a
  glyph the short piece is joined into its curve, and a leftover merged
  at a line's end leaves the curve along the line (`rejoined(short=)`:
  one curve into the line, as the Italic draws it). A glyph takes the
  blend only if it removes a sideways step and leaves none new or worse
  (`steps`: the edge followed unit by unit along its length, turning out
  STEP_TURN, 20 degrees, or more and back to its course within a short
  stretch; the same however the curves are cut), no bend new (`bends`:
  each cubic's inflections found exactly, around a contour's start too),
  slanted back and rounded none of the quality checks' findings new or
  worse (`findings`), and keeps what it must (`guarded`, 2026-10-29,
  Codex's memo): the outline unmoved (OUTSIDE, a unit) but in the
  declared zone (`zone`: within REGION times ax of the source's points
  blended and of where `rejoined(short=)` joined, and along the arcs
  there, which fair_arcs refits whole, within its LIMIT), the same
  contours, turns and nesting, none crossing, the bounds moved only in
  the zone, and across the strokes there (`sections`: a ray into the
  ink meeting a facing side) the ink no narrower or wider than without
  by over WIDTH units, its width rising and falling no more often, no
  less white in front; nothing to measure there is a failure. Else it
  stays exactly as drawn without (MYIA_BLEND_LOG=file lists the
  verdicts and why). Findings are compared
  one by one (`compared`: by kind and place, each the other's nearest
  within NEAR units, bends BEND_NEAR, not by node), so a wobble taken
  away cannot pay for a kink added; one matched ambiguously counts as
  new. tests/test_stroke_steps.py holds the letters' old steps
  (tests/data/steps-before-BoldItalic-*.glif, from dc373511) found and
  gone and n h u v w o free of steps, and the knees and dents
  (tests/data/{knee,dent}-before-*, from 10ddbcdc) the same;
  tests/test_stroke_gate.py the guards on constructed outlines, the
  controls never blended, љ refused (its knee goes, a wobble comes), and
  the finished letters, the knees and dents too, against what they were
  but for the changes declared there (y's DotBelow, Ɯ's advance and
  joint). A knee (KNEE_TURN, 2026-10-29,
  the review: u's inner stem ran into its bowl with a shoulder,
  18 degrees finished, и ш щ џ ų with it): a curve beside a line whose
  fit bends back though the source's turns one way (Strokes.draw finds
  them), where a step of KNEE_TURN (8) degrees is left within KNEE_NEAR
  units of it in the stroked outline; the glyph is stroked again with
  that curve blended into its line whatever its length (over KNEE_BLEND,
  240 units: 120 kinked u at its line once rounded) and judged by the
  same gate at that turn (refused, MYIA_BLEND_LOG says why: f_h f_f_h
  u.sc ² ʸ Ɠ љ Қ Ѫ). `rejoined(short=)` joins a short curve into its
  line only within REGION times ax of where blend acted (2026-10-29: ц's
  tail, joined so though no blend was there, overshot its extreme 16
  units instead of 11, and the gate refused its knee; ш щ's middle feet
  back as before the knee). Each knee taken (and one found beside it:
  ш щ's middle stem) is then drawn as the Italic turns there
  (`knee_turned`, KNEE_QUARTER, 2026-10-29, the review: blended
  only, the edge still went inward before turning, and turned too
  tight): seen slanted, from the line's end to upright, then a quarter
  46 units wide (at a downstroke of 160; 30 and 38 tried) and 1.48 times
  that high round onto the bowl's own curve, a level node at the
  counter's bottom, the rest of the bowl as it was. An arc leaving an
  upright stem's line into a hook whose weight fades faster than it turns
  (the entry strokes, u n and their families, and the feet's exit hooks,
  2026-11-09) is kept turning one way from the line's end, its shift given
  back where the edge runs along it (`Strokes.one_way`, ONE_WAY_*;
  `embolden_by_strokes(one_way=False)` to compare); the knees, found first, are left out. Last,
  each whole arc of the cleaned outline (corner to corner) is refitted
  fair (`fair_arcs.py`, 2026-10-28, the review;
  `embolden_by_strokes(fair=False)` to compare): curvature continuous, changing gently (by its relative change,
  so tight inner turns stay tight), rising from nothing out of a line (the
  curve next to it split in two, only fading towards the line), no new
  bends; serif brackets (up to three curves under 120 units between
  lines) held as drawn; an arc taken only within LIMIT (6) units; the
  cleaning's leftover curves under 8 units merged first (`rejoined`).
  ITALIC_BOLD_ROOTS: letters whose hairline leaves its crotch heavier
  (k 0.7, the choice made: its arm was a thin wedge at the stem).
  make_bold pins numpy and OpenBLAS to AVX2 (the solves the same on CI).
  Run in
  a pool of JOBS processes. Spaced as by weight (that letter's optical
  fit), so the stems stand where they did, then cut less than the Bold
  (BOLD_ITALIC_CUT: ITALIC_LOOSER, -5: 5 units a side tighter since 2026-11-01,
  lowercase +8.6 % of the Italic; tests holding
  fixtures at the Bold's cut move them by conftest.respaced). ITALIC_BOLD_HEAVIER: letters
  given more gain (z). ITALIC_BOLD_BY_POINTS keeps by weight the letters
  whose later repairs match that outline's points (dollar, ℵ, ™); ø's
  slash bar too (`slashed`'s bar). The slashed letters (Ⱥ Ȼ Ⱦ ...) are
  rebuilt by their recipe on the stroked base (ITALIC_BOLD_REBUILD; Ɯ
  too, U twinned: its own stroked stem, unioned with U's, crossed it in
  a step; ʉ, the bar on u's turned knees, the bar as emboldened, 56 + AY,
  by its own recipe: `bar_shape` takes a thickness), a
  rebuilt letter cleaned (glyph_lint.fix) before it is judged, and where
  its base runs on smoothly from a curve into a line its handle put back
  in line after slanting back (`in_line`: rounded in the upright frame
  first, ʉ's stem under its bar turned 3.7 degrees); Ⱳ is not
  joined to its W after (ITALIC_BOLD_UNJOINED). OVALS and r's shoulder
  roundings (by-weight repairs) are not applied to it.
- **Italic** (`sources/MyiaDidot-Italic.ufo`) is generated by
  `scripts/make_italic.py` from Old Standard Italic (Kryukov, OFL; source
  pinned in `sources/oldstand/`, converted once into
  `sources/oldstand/OldStandard-Italic.ufo`: `make oldstand`) plus the
  Regular: Old Standard's letters zone-scaled to Myia's metrics, Myia's
  marks and features sloped 15.2°, composites rebuilt; the letters' thick
  strokes made heavier (WEIGHT, CAP_WEIGHT: `weight_thick`) as they are
  taken, so all made of them is built from the weighted letter, never
  weighted whole (only a letter enlarged to the other case, made of the
  unweighted glyphs, gets its case's weight after: `enlarged`). Its W
  (uncrossed, of two narrowed Vs: `redraw_w`) and a (the bowl lighter:
  `lighten_a`) are redrawn from Old Standard's before anything is made of
  them. What Old Standard
  lacks is made in an upright frame (derive.py recipes, their drawn strokes
  at the weighted stems (`recipe_scale`), transplants from
  the Regular (the part at the Italic's stems,
  measured on n and H), FontForge small caps (raw drafts stored in
  `sources/drafts/Italic-smallcaps.ufo` with a hash of their inputs:
  only a changed capital is drafted again, `--redraft` drafts all; without
  FontForge, as in CI, a stale draft stops the run: `fontforge_inputs.py`),
  fitted old-style figures); the
  extra ligatures (fb ft ſt ct ...) are rebuilt from the final italic bases
  by italic_ligatures.py in the shared style writer. The same recipes run
  on Bold Italic's final bases; keep draft_ligatures.py for the Romans.
  The Italic generator runs smallcaps.py itself. It saves with smooth
  rounding (`round_smoothly`) but for ROUND_PLAIN, glyphs whose repairs
  match exact points or whose Bold Italic smoothing harms; check a new
  rounding change in both italic weights. Slanted letters (derived, sloped
  roman, the upright mathematical ones) are split at the extremes the
  slant moves (`shear(..., extremes=True)`, derive.with_extremes, more than
  EXTREME_PAST units past their points); the Bold Italic splits them again
  when it slants back (make_bold.slant_back, also its rederived letters);
  POINT_REPAIRS (ℵ ɬ Ɬ) keep
  their points for their repairs. Lib
  `org.myiadidot.italicSource` says where each glyph came from
  (provenance only; marking a glyph drawn with drawn.py sets it to
  "drawn"); a rerun keeps the glyphs marked drawn and nothing else: a
  cleared draft flag is review status only. Then `make normalize`. Review sheets:
  `drafts-review-Italic.pdf`, `smallcaps-review-Italic.pdf` (and
  `-BoldItalic`), listing the drafts not yet accepted. A style's own
  fontbakery allowances: `tests/data/fontbakery-allow-Italic.txt`.

**Signs keep their lighter style's shape in the bolds** (`scripts/sign_shapes.py`, a finishing pass,
2026-12-27): the bolds' widening made ellipses of discs and rings, and the Bold Italic's making
leaned upright signs back 0.7 degrees. `UPRIGHT` and `EVEN` name the signs set right; a new round,
square or upright sign goes into them.
