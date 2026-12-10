# Redrawing a core letter (phase 5 and after)

CLAUDE.md's ground rules apply. What this is for: TODO.md, phases 5-8.
The tool: `scripts/redraw.py` (tests/test_redraw.py); the sheet:
`scripts/redraw_sheet.py`; the sweep after an install:
`scripts/redraw_sweep.py`. Pilot of 2026-11-10: n a e o s g of the Italic,
`proofs/2026-11/italic-redraw-pilot-2026-11-10.pdf`.

## What a redraw is

The letter's shape is kept, its nodes are rebuilt. Today's outline is the
target; the tool sets a new node structure on it and fits one cubic
between each two nodes. Nothing is designed: a letter that needs another
shape (n's slant, s's weight) goes back to the designer, see the last
section. The output is a candidate; the review on the sheet decides.

The structure is not copied from the Regular's letter. Only o, and partly
s c, have a Regular counterpart of the same construction (the italic n has
hooks where the roman has serifs). It is derived from the target by the
rules the Regular is drawn to, which gives the Regular's structure where
the letters correspond (o: 4 + 4 nodes) and works the same for the letters
with no counterpart (italic a e f g k v w y z, Greek, Cyrillic). The
Regular's node count is used as a yardstick only.

| node | where | the curve there |
|---|---|---|
| corner | the target turns more than 8 degrees at a node (`CORNER`) | each side keeps its own direction |
| line | the ends of a straight edge | leaves in the line's direction, so a kink there (1-8 degrees) is gone |
| extreme | the curve runs level or upright: true extremes in the font's own frame (the slanted one), found on the curve, not taken from old nodes | level or upright exactly |
| extra | only where one cubic between two of the above is further from the target than the tolerance | the target's direction there |

- A line of 8 units or less between two curves (`SHORT_LINE`: a crotch's
  leftover in n a g) is closed, its ends drawn together.
- An extreme nearer than 12 units (`MIN_SPAN`) to a corner or a line's end
  gets no node; nor one that lies less than 5 units (`BULGE`, checks.py's
  own limit for `extreme`) beyond its neighbouring nodes: a serif's
  bracket leaning over by the slant (H would gain four nodes, b h l one).
- The tolerance is 2 units (`TOL`), for a short curve a hundredth of its
  length but at least 1 (`FINE`, `span_tol`): a ball's neck is held closer
  than a bowl.
- If the redraw comes out with more nodes than the target has, the
  tolerance is widened (x1.4, twice at most) and that result taken when it
  brings the count down within the gate's 4 units; the report's `tol` and
  a remark say so. That is the rules' own widening, the same for every
  glyph and inside the gate (α and λ at 2.8 in the Greek batch); what
  "do not raise `tol` for one glyph" forbids is the spec's `tol`, a
  decision of the session's to get a failing letter through.
- Each curve's two handle lengths are found together on the distance to
  the target (`fit_best`), inside the triangle its two directions make;
  begun from the plain fit and from one long handle and one short, the
  plain fit standing unless another is 0.1 units nearer.
- An extra node is put at the inflection if the span has one, else at the
  old node nearest the worst place, else where the span has made half its
  turn; a span is split twice at most (`DEPTH`).
- Then all handle lengths of a contour are found together so that two
  curves meeting smoothly share one curvature (`fair`), as far as each
  curve stays within one and a half times its tolerance; where that is
  not possible the joint keeps a jump and the report says so. No handle
  is made more than half longer or shorter than its plain fit for it
  (`FAIR_SPAN` 1.5). The
  Regular's own plain letters have jumps of 0.0-0.45 (o: 0.01); the
  Italic's as they are 0.6-0.8.
- Nodes and handles are on whole units. A handle off the axes is rounded
  to the neighbouring whole point that keeps its direction best, so the
  `smooth` check stays quiet.
- No curve bends the other way at one end: after the rounding a handle
  that reaches past the point where the curve's two directions meet is
  drawn back a unit at a time, to a third of its length at most
  (`one_bend`; the notes say "a handle shortened by N"; 1-6 units is the
  rounding's, more deserves a look at the overlay there). The Regular has no such curve in a-z A-Z, Old Standard's
  Italic 16.
- Width, anchors, lib, contour order and direction are kept.

## The steps for a batch

One style, about 20 letters, nothing written to `sources/` before step 6.

1. Fit:

       .venv/bin/python -I scripts/redraw.py sources/MyiaDidot-Italic.ufo \
           build/redraw/BATCH.ufo a b c ... --json build/redraw/BATCH.json

   One line a glyph: nodes before -> after, the Regular's count, the
   distance from the target, the worst curvature jump before -> after,
   the gate's verdict. About 12 s a letter, on one core (the tool sets
   numpy's threads to one: they took six cores and were no faster). Exit status 1 if any glyph
   fails the gate or is refused.
2. Read the lines. `candidate`: go on. `FAIL` or `[look: ...]`: next
   section. The notes of each glyph (kinks made smooth, lines closed,
   extra nodes and why, joints left with a jump) are in the JSON under
   `notes`; read them for every glyph, they say what changed.
3. Correct the structure where needed in
   `scripts/data/redraw-STYLE.json` (read by default; the format is in
   redraw.py's docstring: `extra`, `drop`, `corner`, `smooth`, `keep`,
   `line`, `tol` per glyph name) and fit again. The spec is the record of every decision
   that is not the rules': keep it in the repository.
4. Sheet (PDF, for the designer):

       .venv/bin/python -I scripts/redraw_sheet.py proofs/NAME-DATE.pdf "a b c ..." \
           --col "Old Standard=sources/oldstand/OldStandard-Italic.ufo" \
           --col "today=sources/MyiaDidot-Italic.ufo" \
           --col "redrawn=build/redraw/BATCH.ufo" \
           --over today,redrawn --words "words made of the batch's letters"

   Node views (a ringed node is a smooth one off the extremes: what the
   gate remarks), the overlay today red / redrawn black, 144 pt filled,
   words at 24 and 12 pt. For the Bold or Bold Italic the first column is
   the style it is made from. Look at the sheet yourself before handing
   it over: render one row (`pdftoppm -r 110 -png`, crop) and compare the
   overlay where the report names its worst place.
5. Review by the designer. Nothing is installed without it.
6. Install the accepted ones (the plugin asks before writing into a
   generated style: that is this step):

       .venv/bin/python -I scripts/redraw.py sources/MyiaDidot-Italic.ufo \
           build/redraw/BATCH.ufo a b c ... --install --date DATE --review proofs/NAME-DATE.pdf

   It replaces the contours, marks the Italic's glyph "drawn"
   (org.myiadidot.italicSource, so make_italic keeps it) and records the
   redraw in lib org.myiadidot.redrawn (date, review, the fingerprint of
   what it replaced, the old source mark, the tolerance). A glyph failing
   the gate is not installed. In the Bold and Bold Italic mark it with
   `scripts/drawn.py` as well (until T6 makes one mark of the three).
   The record's `source` is the mark the glyph had: make_italic reads it
   (`origin`), since a redrawn Old Standard letter still carries the
   weight added to those. `--install` saves the UFO as ufoLib2 writes it
   (as drawn.py and accepted.py do): `make normalize` follows in step 7.
7. Then as TODO.md's phase 5 says, by the agents: `make normalize`, `make
   generate` (the derived letters, small caps and the Bold Italic follow),
   `scripts/sync_check.py`, `make reproduce`, and the sweep, before any
   test is read:

       .venv/bin/python -I scripts/redraw_sweep.py sources/MyiaDidot-Italic.ufo \
           --rev REV --json build/redraw/sweep-Italic.json > build/redraw/sweep-Italic.txt

   (REV: the commit before the install; with staged work beside it,
   `$(git write-tree)`; the same for the Bold Italic; 80 s a style.) It
   lists every glyph that differs with the distance its outline moved,
   in units, and its advance, by kind: redrawn, composite, other. Read
   it against "What may move" below; everything flagged (!) gets an
   answer, a cause or a place on the sheet for the designer. Only then
   `make test`: `make regress` and `make diffenator` for what the sweep
   does not see (shaping, rendering); lines that fall away deleted from
   `tests/data/quality-*.txt`; `accepted.py` for the letters; shaping
   baselines with the report's digest; FONTLOG.
8. A second sheet for the designer, of what followed: the Bold Italic's
   redrawn letters before | after (the first column the Italic), and
   every glyph of either style the sweep flags for its outline. The
   accepted glyphs that changed are accepted anew from it, not before.

## What may move after an install

Measured on the pilot (n a e o s g; `build/redraw/sweep-*.txt`).

| | Italic | Bold Italic |
|---|---|---|
| the redrawn letters | up to the fit's distance (3.1) | much more where two sides meet at a narrow angle: n's crotch 49 units shallower, g 22, a 10; advances by 1-7 |
| their composites | as their letter; advance unchanged | as their letter |
| letters derived from one (ɲ ɳ ɠ ʂ ɸ) | as the base, 1-3 units; advance unchanged | as the base |
| letters that read one as a measure | 1-2 units, advance 1-5 (0.3 %) | 2-8 units |
| small caps FontForge drafts from a capital that moved | anything: ʝ.sc's eye 31 units | follows |

- **The measure letters** are read by recipes that never use their
  outline: o for the stems and hairlines every recipe stroke is scaled
  to (`derive.strokes`, `recipe_scale`) and for every enlarged letter (Ɩ
  Ɣ Ꞷ ɢ ʙ ...), n and H for the small caps' stem, O and o.sc beside
  them. A redraw moves such a measure by a few tenths of a unit (o's
  stem 172.4 -> 173.0), and about 40 letters follow by a unit. Redraw the
  measure letters in as few batches as possible (o and n are done; O H
  with the capitals), and expect the "other" kind then.
- **A capital that moved by a unit is drafted anew by FontForge** (its
  fingerprint in sources/drafts/*/lib.plist), and a new draft can differ
  by tens of units in a detail. Each such small cap goes on the second
  sheet.
- **The Bold Italic's crotches.** Where the Italic's two sides meet at
  7-9 degrees, the place the emboldened sides cross moves by 15-20 units
  for each degree. Closing a crotch's short line (n: 6 units) turned the
  sides by 1.9 degrees; the Italic's crotch moved 3 units, the Bold
  Italic's 49. Not a fault of the stroke, and not to be tuned away: the
  designer sees both on the second sheet and says which crotch stays.
  If the old one: `"keep": [[416, 452]]` in the spec leaves the short
  line open, the sides' directions as they were (tried on n: 67.5 and
  60.6 degrees as before, 27 nodes).
- Anchors altogether: a derived letter or an alias takes a kept base's
  anchors as that base was saved, with what later stages set on it
  (Cyrillic у: DotBelow 396 -> 897, y's own; ʈ ƭ: t's Dotaccent; ʉ ʋ).
  Flagged as "anchors N"; check the base's own anchor is the one meant.
- Horn anchors: a derived letter copies its base's anchors when it is
  built; from a kept o it gets o's own Horn (744,759), found on the
  Italic's outline, not the Regular's sloped one (763,774) that stood
  there before `horn_stage`. About 20 letters, none with a horn in use;
  the sweep flags them as "anchors 34".

Not expected, and each one a fault to find before going on: an advance
changing by more than 5 units; a composite's advance changing at all;
anything of the "other" kind moving more than its base did, in a letter
that is not on the list above.

## The gate, as numbers

`redraw.gate` (constants at the top of redraw.py). A failure stops the
install; a remark is looked at on the sheet.

| | limit | kind |
|---|---|---|
| distance from the target, both ways, after rounding | 4 units (`DEV`) | failure |
| `checks.construction` on the result (smooth, kink, extreme, step, grid) | none | failure |
| a curve bending the other way at one end (`bent_back`) | none | failure |
| bounds | moved by 1 unit at most (zones, overshoots kept) | failure |
| ink area | within 1 % | failure |
| extra nodes that are not at an inflection or from the spec | none | remark |
| curvature jump at a smooth node | 0.5 (`JUMP`), or the target's worst if that was more | remark |
| nodes | not more than before (more: an extreme that had no node, K's 859,62 from the quality list, or a shape one curve does not hold) | remark |
| tolerance | widened for this glyph | remark |
| nodes against the Regular's counterpart | 4 more at most | remark |

TODO.md's gate for a core letter adds what the tool cannot say: no entry
in the style's quality list (after step 7), and accepted at 144 pt beside
the Regular and in words at text size.

The jump: |k0 - k1| / max(|k0|, |k1|, 1/1500), the curvatures either side
of the node: 0 one curvature, 1 one side straight, 2 an inflection in the
node. A jump of 1 where a round runs into a nearly straight stretch (a's
bowl into the stem at 581,174) is the letter's design and stays a remark.

## The pilot's results (2026-11-10)

| | nodes | Regular | from the target | jump before -> after | what changed |
|---|---|---|---|---|---|
| n | 27 -> 26 | 25 | 2.8 | 0.82 -> 0.54 | crotch line closed; 1 kink smooth; the arch keeps its old node at 550,607 |
| a | 23 -> 20 | 25 | 3.1 | 0.71 -> 0.60 | crotch line closed; 1 kink smooth; bowl keeps 199,649 and 562,291 |
| e | 16 -> 15 | 13 | 2.2 | 0.64 -> 0.18 | three old nodes kept as extras |
| o | 10 -> 9 | 8 | 2.5 | 0.71 -> 0.16 | the inner flank keeps 587,252 |
| s | 23 -> 21 | 23 | 2.5 | 1.84 -> 0.43 | 5 kinks smooth (both list entries gone); necks without their inflection nodes |
| g | 27 -> 22 | 33 | 2.7 | 1.60 -> 0.38 | crotch line closed; outer bowl onto its extremes |

Read with them:

- The letters were close to the Regular's economy already; the gain in
  these six is in kinks, short lines and curvature, not in the count. The
  count falls where Old Standard has nodes in the diagonals (b d p q h m
  u and the capitals carry most of the Italic's 1410).
- "Extremes only" (tolerance 6, the sheet's fourth column) reaches the
  Regular's counts (o 8, e 12, n 25) at 3-5 units from the target: a and
  e then fail the gate's 4 units. The old nodes kept as extras are the
  price of keeping Old Standard's shapes to 2 units. Whether those 3-5
  units are a loss is the designer's to say on the sheet; with a yes the
  default tolerance goes up, not the letters one by one.
- The fit moves every curve a little (1-3 units): on the overlay the red
  shows at s's necks and lower ball, at g's bowl. That is the fairing
  taking the curvature jumps out; at 144 pt it is under 0.2 pt.

### The whole alphabet, fitted but not reviewed (2026-11-10)

To find the cases before the batches do: a-z (dotlessi, uni0237 for i j)
and A-Z, `build/redraw/alphabet.txt` (not kept in git; 2 min 15 s). All
52 pass the gate.

| | nodes | Regular | kinks made smooth | extras | furthest from target | jump, median |
|---|---|---|---|---|---|---|
| a-z | 610 -> 564 | 541 | 28 | 38 | 3.1 | 0.82 -> 0.43 |
| A-Z | 662 -> 663 | 542 | 33 | 23 | 3.7 | 0.40 -> 0.15 |

- TODO.md's "Italic 1410 / 1172 against 924 / 816" counts handles with
  the nodes. On-curve nodes: Italic 576 + 662 against the Regular's 518 +
  542 (i j as they are, composites in both): 11 % and 22 % more, not half
  as many again. The capitals' surplus is serifs and brackets (corners
  and line ends, which a redraw keeps), not nodes in curves: a redraw
  does not bring A-Z nearer the Regular's count. What it removes there
  is 33 kinks and the curvature jumps.
- Fitted again the same evening with the guard against curves bending
  back (`build/redraw/alphabet2.txt`): the same counts; 23 letters had a
  handle shortened; 51 pass. q is refused: its stem's right edge is one
  curve of 617 units from 419,-364 to 582,229 whose end directions and
  chord allow no curve of one bend (the start leaves 0.4 degrees outside
  the chord: Old Standard's own S). The `extra` node proposed here for
  the batch did not do it; what did is under "Faults seen" (a stem's
  edge drawn as a curve).
- With a remark for the count or the tolerance: v K O Q T X (one or two
  nodes more: extremes that had none, O Q's flanks), A S V Y Z (tolerance
  widened). O and Q are the ones to look at first: Old Standard's italic
  O is not four curves a contour.

## Faults seen and their fixes

- **The handles cross at a short curve** (first version): without bounds
  the least squares gave a loop. Fixed in the tool: handles stay inside
  the triangle their directions make (`handle_bounds`).
- **One curvature forced at every node moved curves 3-6 units**: the
  first fairing was all or nothing and gave up. Fixed: a joint's weight
  is halved while a curve beside it is over its limit, so each joint gets
  as near one curvature as its tolerance allows.
- **A ball's neck redrawn as one curve between two uprights** (s, g's
  ear): within 2 units, yet a small shape read differently. Fixed by
  `span_tol` (short curves held closer). If a neck still looks changed on
  the sheet: `"extra": [[x, y]]` at its inflection.
- **A curvature jump measured between two flat edges** counted like one
  in a tight round: measured against 1/1500 where both are flatter.
- **A corner of 5-8 degrees that is meant** (a chamfer, a calligraphic
  break) is made smooth by the rules: `"corner": [[x, y]]`. The notes
  list every kink made smooth with its angle; anything over 5 degrees
  deserves a look at the overlay.
- **A short line that is meant** (over 8 units it stays; a's 5-unit
  chamfer between a curve and the stem's line stays too, since only a
  line between two curves is closed).
- **An extreme the letter is better without** (a hook's end 15 units
  from a corner, a node 13 units from another): `"drop": [[x, y]]`, and
  check the `extreme` finding does not come back (5 units of bulge).

- **A curve bent 1 degree the wrong way before its bend** (n's
  809,649, where the stem's line runs into the counter's top; e, g; 23 of
  the 52 alphabet candidates): fitted, the second handle ended at the
  point where the line and the upright meet; rounding the nodes moved
  that point 2 units and left the handle past it. Nothing to see in the
  Italic; Skia cut the curve there in every letter built on n (a stub of
  5 units in ɳ), and the Bold Italic's stroke stepped aside (n failed
  test_stroke_steps, a control letter). Fixed in the tool (`one_bend`)
  and in the gate (`bent_back`); tests/test_redraw.py holds every
  redrawn letter to it.
- **Advances 32 narrower in 30 derived letters** (ɲ ɳ ɠ ʂ ɸ ɵ ...): the
  first drawn base letters. make_italic kept a drawn letter as saved,
  cut, and cut what was built on it again. Fixed in make_italic: kept
  glyphs stand uncut through its stages and are put back as saved after
  `respace` (and before the swapped side bearings: ɘ takes e's).
- **Ꞷ 87 narrower, the enlarged small caps 12**: `weight_of` knew only
  the marks "Old Standard", "derived", "small cap draft" as carrying the
  added weight; o, marked drawn, was measured with it. Fixed:
  `make_italic.origin` reads the mark the redraw recorded. And taking
  the weight off again moves nodes, a round between them follows: on
  o's four extremes it took 8.2 units off where Old Standard's nodes
  lost 9.6. A redrawn letter read for a measure has its curves halved
  first (`reweight(fine=True)`): 163.3 against 162.6.
- **A recipe that leaned on a kink of its base**: ɳ's descender was
  faired into the stem up to its top because n had a kink of 1.3
  degrees at 682,361, which made that node part of the run
  (`derive.fair_joins`: nodes turning 1-25 degrees). Redrawn smooth, the
  node ended the curve: 10 degrees of turn in 40 units, a corner. Fixed
  in the recipe: `ITALIC_JOINS_THROUGH` (min_turn 0). ɱ will need it
  when m is redrawn: check it in the sweep (ɱ unmoved today), and any
  other `ITALIC_JOINS` letter whose base is in the batch.
- **A mark's corner out of the letter by 0.3 units** (ȩ: the cedilla's
  top corner at 317,30, glyph_lint "step"): e's inner edge moved under
  it. Fixed on the letter: a Cedilla anchor on the drawn e, 2 units
  lower (344,-2). Look for the same wherever a composite's mark is sunk
  into its letter (ç ş ţ, ogoneks, horns): `glyph_lint.py UFO` on the
  composites of the batch.
- **A stem's edge drawn as a curve** (q, 2026-11-11: the left edge
  below the bowl, 419,-364 to 582,227, one cubic with its first handle
  on the node, 0.9 units off its chord; refused, no curve of one bend).
  An `extra` node where the run seems to end leaves a curve of 580 units
  that is straight but for a degree, and that one bends the other way
  first (gate: `bent_back`). It is a line: `"line": [[419, -364]]` in
  the spec takes the curve leaving that node as the line between its
  ends, and refuses if the curve is more than the tolerance (2 units)
  off it. The bracket then runs into the line's direction; the crotch's
  4-unit line stays (between a line and a curve, as a's chamfer). Look
  for the same in the descenders of Greek and Cyrillic (ρ φ р ф) before
  trying anything else on a "refused: no curve of one bend".
- **A spec's point refused as "the outline is 57 units away"** though
  it lies on the outline: the spec was given to every contour of the
  glyph, and the counter refused what named the outer contour. Fixed in
  the tool (`spec_by_contour`: each point goes to the contour nearest
  to it). The pilot never met it: none of its six needed a spec.
- **A small quarter-turn come out square** (2026-11-11, found only
  after the install: f's inner hook, the exit tips of h m u w, ȷ's
  hook, z, k): one handle at the corner its two directions make, the
  other 3-8 units long. Inside the tolerance, passing the gate; the
  only sign was the remark "curvature jump 1.0 (the target's worst
  0.74)". The fairing had given the curve's shape up to meet a flat
  neighbour's curvature of nought. Fixed in the tool (`FAIR_SPAN`). A
  jump that comes out *higher* than the target's is never a remark to
  pass on: look at that curve's handles before the sheet is made. What
  found it was a recipe (ɾ, made of f's hook) moving 25 units in the
  sweep.
- **Handles crossing on a near-straight span** (2026-12-02, the
  Italic's д.sc draft, its inner stem 395,876 to 401,760, both ends
  straight down). Where the ends are nearly parallel `handle_bounds`
  allows each handle two chords; the fit gave 58 and 116 and the
  fairing 85 and 128 on a chord of 116, the handles past each other,
  the curve stalling halfway: straight on the page, and the Bold
  Italic's stroke made a 20x join of it (wobbles of 105 and 84
  degrees). Mended in the tool: `uncrossed` cuts both back in
  proportion (SHARE holds) so that along the chord they reach no
  further than it, in `fit_best` and `fair`, and a crossed plain fit
  does not stand (test_a_near_straight_span_keeps_its_handles_apart).
  On all 146 drafts it acted in seven: д.sc, its kin л.sc љ.sc (the
  same stem, handles up to 17 units) and э.sc (the other crossed
  curve) refitted into the store; ж.sc and ŋ.sc moved 1-3 units by
  the fairing alone and gained Bold Italic wobbles, so they keep their
  fits of 2026-11-23 (a redraft refits them); ø.sc unchanged. Sheet:
  proofs/2026-12/sc-fit-uncrossed-2026-12-02.pdf.
- **The same quarter turn, where the plain fit is already square**
  (2026-11-16, the Italic's raw small-cap drafts: x.sc's inner
  brackets, a handle of 3 units and the other at the corner; 11 of 133
  drafts, longtail.md, family 3). `FAIR_SPAN` holds the fairing to the
  plain fit, not the plain fit to a shape. Mended in the tool
  2026-11-23: `fit_best` holds neither handle under `SHARE` (0.15) of
  the other, and a lopsided plain fit does not stand; where the target
  turns that tightly the span comes out past its tolerance and is split
  (test_a_quarter_turn_is_not_fitted_square). Only a handle leaving a
  smooth node (`extreme`, `extra`) is held: at a corner a short handle
  is how the corner is drawn (t.sc's bar end, held too, was split and
  its short piece bent back). `fair` keeps the same
  share (it may move a handle by `FAIR_SPAN`, and took uogonek.sc's
  14/95 down to 6/64). On the eleven drafts with such a curve and the
  trial's twelve: x.sc's bracket 6/99 -> 14/95 at the same distance,
  the 1.0 jumps of b ψ ϡ з Қ x gone, all still through the gate;
  uogonek.sc 2.1 -> 2.9 units off. Not from this mend, the same with
  the fitter before it on the drafts of 2026-11-22: q.sc's two extra
  nodes 13 units apart at the tail (843,748 and 847,735, a jump of
  1.59), j.sc's jump of 1.0 at 199,134.
  All 146 drafts (docs/claude/fable/sc-drafts-fit-2026-11-23.txt): 140
  through the gate (133 on 2026-11-16), the six failures the drafts' own
  steps and bounds (ɑ ʀ ђ ћ ⱥ ⱦ); no lopsided curve at a smooth node
  (the drafts hold 36), jump remarks 15. `scripts/pilot/sc_draft_fit.lopsided`
  still names what is left before a sheet.
- **Hint zones**: the Bold Italic's G and Ɠ sit 4/64 px off their bottom
  zone at 35 ppem though neither outline moved (test_hint_zones). The
  cause is not traced yet (`scripts/quality/hint_zones.py FONT`): do
  that before `--hinting`.
- **A knee the Bold Italic's gate no longer finds** (2026-11-12, и ц ш
  щ): redrawn, they took u's knee exactly, and the stroked outline there
  is no longer a step (what the gate finds a knee by) but a curve with
  both handles on its end: a bend, and the knee repair refused for "no
  step gone" (u's had been mended by hand, drawn 2026-11-11). Fixed in
  the recipe: `data_bold_italic.ITALIC_BOLD_KNEES` names the knee curves
  (contour, segment of the Italic's outline: `strokes.found`'s keys);
  for them the gate asks no step gone and judges bends at the knee, after
  the knee is turned. Not for a foot that is no u-knee: м's right stem
  turned so came out a straight diagonal.
- **A curve's handles made long by the redraw** (м's right stem into its
  foot, 53 units for 23): within the tolerance, smooth, one way; the
  stroked edge then bends there and the gate refused the blend that took
  away м's two steps. Mended in the Italic: the handles shortened on the
  same directions (850,218 and 859,251). A handle rounded to the
  shallower side of the line it meets bends back (0.12 degrees): put it
  on the steeper side.
- **A `line` in the spec that changes the Bold Italic's weight** (λ: the
  leg's line run on to 551,1022 as a line): the Italic unchanged, the
  Bold Italic's leg 10-28 units lighter on its outer edge, increasingly
  upward (stroke weight 246 -> 236, 0.88); in the stroker's own output,
  why not traced. Mended in the Italic: the short line made a
  curve again, its handles on the line's and the next curve's
  directions (546,987 and 549,1008): 246 again. A `line` entry that runs
  on from a long stroke: compare the Bold Italic's weight before | after.
- **A redrawn base no longer finished in the Bold Italic** (ж к):
  `italic_contours` finished only letters marked "Old Standard", and the
  redraw marks them drawn; the Bold Italic's ж kept a 1.8 degree kink at
  its leg's foot. Fixed: the mark read through `make_italic.origin`.
- **Seen in the Greek and Cyrillic batch, cause not traced**: Ɩ's tail tip
  moved 87 units (sweep, Italic 754,485; Bold Italic 90); the Bold
  Italic's γ 23 and ρ 11 units wider; the tool's own gaps
  (`bent_back` at an inflection node it made, a spec point on a handle
  crashing) are in `open-for-fable.md`.

- **A spec `extra` on a node the structure already has** (Italic β at
  192,-531, the place its gate's bend-back names; 2026-11-14): it made a
  span of no length and the fit crashed ("operands could not be
  broadcast"). Now refused by name ("has a node there already", within 3
  units). A bend-back the gate names at a node is in the curve leaving it,
  not in the node: an extra node does not mend it (what does: the next
  entries, and "When the gate fails").
- **The triangle never held** (found 2026-11-15 on the six Greek letters
  the batch left: β η φ χ ψ μ). `handle_bounds` had the sign of its second
  length wrong, so for every curve of one bend "the directions do not
  meet ahead" and the handles were free to twice the chord. The least
  squares then put a handle past the meeting point wherever the target's
  end ran flatter than the node's direction (a curve arriving at a line's
  end, at an inflection's node, at an extreme), and `one_bend` took it
  back afterwards, 16 units at most: most likely the 23 "handles shortened" of the
  alphabet were this, not the rounding, and so were η's and ψ's
  bend-backs at inflection nodes, β's and φ's "0.03 degrees" and η's
  4.4 units at 421,369 once the handle was drawn back 50. Fixed in the
  tool: the sign; `one_bend` goes on to a third of the handle. With the
  triangle the shortenings in the six are 1-6 units. The generators'
  callers of `fit_cubic` keep the old bounds (`triangle=False`): see
  "Open" below.
- **A hook with one long handle and one short** (χ's four: 554,142 with
  handles of 392 and 94 units; φ's bowls): `fit_cubic` finds the points'
  places on the curve and the two lengths in turn, which creeps along a
  flat valley and stops far short (154 and 141; a thousand rounds reach
  214). The curve was then 3-6 units off and split by a "half turn" node
  it did not need (χ 18 -> 21 nodes, φ 23 -> 25), or 6.3 units off after
  its handle was drawn back. Fixed in the tool (`fit_best`): χ 18 -> 18
  with no extra, φ 19, ψ 22. A "half turn" extra on a curve that the
  target draws as one curve is the sign to look for should it come back.
- **An extreme the result bulges past** (μ's 731,-23, "extreme ... 5
  units past"): the target's extreme at 596,120 stood under 5 units
  (`BULGE`) beyond its neighbours and got no node; the fitted curve stood
  a unit further out and failed checks.py's `extreme`, which names the
  curve's first node, not the extreme. Fixed in the tool: such an extreme
  gets its node back and the glyph is fitted again (the notes: "the
  extreme x,y keeps its node"); by hand the same is `"bulge": [[x, y]]`
  in the spec, the place taken from the note "no node at the ... extreme
  x,y".
- **The spans' distances in the JSON were set beside the wrong spans**
  (the lines counted in): fixed; each span has `from`, `to`, `dev` now,
  and the gate names a bent curve by both its ends.

## A letter given another shape: f's hook (2026-11-11)

Asked for on the first batch's sheet: the Italic's f with a hook below
"like other italic fs" (Old Standard's ends in a flat cut), in the
f-ligatures too, ſ as it is. Not a redraw, but done with its tools, and
the order is the one to keep for the next such wish:

1. The new shape is made of what the style has, by a script that says
   how (`scripts/f_hook.py`: each flat foot replaced by ȷ's descender,
   its ends set on the f's stem edges), into a scratch UFO; the result
   fitted by redraw.py like any letter (the "target" is the
   construction). Sheet, review, then `--install` (marked drawn; lib
   org.myiadidot.redrawn has "hook").
2. The model letter first: ȷ was in the same batch, so the hook is the
   redrawn ȷ's. The script is run after the batch's install, not before.
3. Then everything that is made of the letter, each looked at in the
   sweep: the made ligatures (f_b ... from fl ffl) and ᵮ took the hook
   by themselves; the long-s ligatures are made of the f-ligatures with
   ſ's stem set in, and had to clear the hook (italic_ligatures.py:
   by its measured reach, all clearings before the stems are set, the
   j's part taken from its own ink contour). ʃ ɾ and the hooks over the
   top take only f's top.
4. The Bold Italic has less room than the Italic. In ff ffi ffl ffj the
   second hook's ball stood 36 units from the first f's tail; emboldened
   they closed on each other, a white island between the stems (and the
   long-s ligature read that island as part of the j). Decided by the
   designer: the second f 50 units further right in the Bold Italic
   (`make_bold.part_ff`, before the emboldening). Whenever a shape
   reaches under or over its neighbour, measure the white in the Bold
   Italic (`derive.stems_at` at a few heights) before its sheet.
5. Open after it: f's kerning was set for a stem without a hook (g j y
   p q before f; phase 1's sweep); the Bold Italic's ſſ ligatures are
   50 wider with their ff.

## After the batch of 2026-11-11: what the tests found

Twenty letters at once met what the pilot's six did not. `make test`
after the fourth run: 27 failing (`build/redraw/g4-failures.txt`). Sort
them so before touching a baseline:

Accept with their reports, once the faults below are mended (the
changes are the approved ones): test_accepted (both italics),
test_quality (both), test_regression golden and digest (both),
test_glyph_lint Italic (four `notch` lines to delete: m ɯ ḿ ṃ),
test_stroke_gate's fixtures for u y ƴ ʎ (advances and anchors by a
unit), test_hinting's zones.

Faults, each found and mended in its place (2026-11-11, Opus):

- **A drawn Bold Italic letter whose Italic letter moved** (k, drawn
  before; x, drawn 2026-11-11): make_bold puts it back on the new
  letter's side bearings before the derived letters are built
  (`drawn.restore(spaced=True)`), so its aliases, composites and
  ligatures took that width (k 1021, x 1165), and `write` then put it
  back as saved (1022, 1167). `write` restoring spaced as well was
  tried and refused: in a scratch run 40-odd drawn glyphs lost their
  saved spacing (Ƈ +90, ƈ +178, ɟ +106: a drawn shape is not the made
  one, its bounds give other bearings). Mended locally: k and x saved
  on the bearings their derived letters have (k a unit narrower on the
  right, x moved a unit left with its anchors, m a unit narrower on the
  right for ḿ ṃ, found on the next run; outlines otherwise as they
  were), so the two restores agree again. The next drawn letter
  whose Italic letter is redrawn needs the same: after the run, compare
  its width with its alias's (test_aliases_as_wide_as_their_glyph).
- **A kept Italic letter's composite a unit off** (ỵ: dotaccent at 53,
  the rules give 54): make_italic's `y_dot_anchor` ran on the kept y
  while it stood uncut and gave 912 for the saved 897 + 16; ỵ was built
  on that, y then put back as saved. Mended: a kept y keeps its anchor
  as saved (y_dot skipped for it). ý ÿ ŷ ỳ ỷ ỹ ȳ's own DotBelow anchor
  follows y's again (897, was 896). The same in the Bold Italic was this
  one: the Italic's ỵ off its rule, make_bold did not count it as made
  by the rules and never rebuilt it (its dot 47 units into the tail,
  test_y_dot); with the Italic's mended, it is rebuilt (157).
- **Repair scripts' fixtures** (TODO T7): l_belt's fixture for ɬ
  recorded again from the generated outline before `l_belt.finish`
  (it comes from the redrawn l); r_hook's Bold Italic fixture only a
  unit wider (ɽ 885 now; the outline the same). ɽ reaches r_hook in the
  Bold Italic already hooked (from the Italic's finished one), so that
  fixture cannot be recorded by the same probe.
- **u's knee in the Bold Italic** (test_knee_turns_one_way, two bends at
  331,173 and 329,162 upright): a fault under the approved shape, the
  Italic's u is clean there. The redrawn Italic u's knee gives the
  stroker no step of KNEE_TURN, so the knee was not found and
  knee_turned did not run; the stroked knee kept a 52-unit curve with
  both handles on its end and the next curve's handles in an S. Mended
  by hand, marked drawn (only u of the kneed letters met it): the first
  curve taken into the stem's line, the next one's handles set to turn
  one way (within a unit of the approved shape). Its entry's first
  curve had the same S (a 2-unit handle off the line's direction, a
  wobble of 9 degrees at 312,634): its handles set one way, 0.3 units
  from where it was. When и ц ш щ џ are
  redrawn, look for the same before the sheet: if they meet it too,
  it is a family fault and the knee's detection (a bend as well as a
  step) is what to change.
- **The controls v and w** (test_controls_not_blended): with their
  Italic letters redrawn the blend starts on both; v's takes two steps
  away and adds nothing, w stays as drawn. Both approved so: v and w
  left the controls (n h o remain), their verdicts pinned in
  `test_redrawn_v_w_judged_by_the_gate`.
- **ɱ** ("a kind of kink" in the right downstroke): in
  `ITALIC_JOINS_THROUGH` with its band to 520, its inner edge is one
  curve from 1094,153 to the leg's top at 1272,649, turning one way.
  The two nodes on one point at 1069,45 were ȷ's (there with or without
  the run through): put in line by `smooth_joins.ITALIC_JOINS`, the
  pass now run for the Italic too. The Bold Italic's ɱ has two such
  pairs of its own (1045,-155 and 1309,683), older than this batch:
  open.
- **ƴ's dot below** (test_finished_letter_keeps_what_it_was): derived
  from the redrawn y, it takes y's anchor beside the descender (Italic
  396 -> 897, Bold Italic 436 -> 957), declared in the test's ANCHORS.
  No precomposed letter uses it; for the designer to confirm.

The lesson for the next batch: run `make test` on the first generated
state, before the second sheet is made, and sort the failures like
this; the sheet then shows what the mended generators give.

## After the capitals' batch of 2026-11-11: what the first run found

A-Z fitted, all 26 candidates, approved on
`proofs/2026-11/italic-redraw-caps-2026-11-11.pdf`; 23 stay installed. What the
first `make generate` and its sweep showed, before any test was read:

- **FontForge's small caps follow a capital's nodes, not its shape.** 65
  stored drafts were made anew from capitals that had moved by 1-2 units
  and came out otherwise: e.sc 28 wider (E's arms), l.sc t.sc f.sc 12-14
  wider, d.sc's bowl 46 units off, 323 flags in the Italic's sweep.
  Mended in the generators: `make generate KEEP_DRAFTS=1`
  (`make_italic.py --keep-drafts`, `fontforge_inputs.drafts(keep=True)`)
  keeps the stored drafts and records them as made from the capitals as
  they are now; `make reproduce` then agrees without the switch. Step 7
  for a batch with capitals in it: put `sources/drafts/` back as
  committed if a run without the switch has already drafted, then
  generate with it. Never for a capital given another shape. Flags after
  it: 82.
- **I is not redrawn.** `italic_i.install` puts the Italic's I in at the
  very end (its stem 165, an exception to the capitals' 180-184); until
  then the run holds Old Standard's I, and that one is read as the
  capitals' stem: `derive.ball_for` (the balls of the curls on Ɓ Ɗ Ƥ Ɦ Ʋ
  Ƙ Ƴ: 93.7, from the finished I 85.8, the ball 12 units smaller) and
  `greek_cap_room` (Ί and its kind 7 narrower: the finished I stands 7
  further right). Marked drawn, the finished I is there from the start.
  Its redraw gave the same nodes anyway: left as it was. The same
  holds for every letter a late pass installs (`TARGET_SOURCES` in
  italic_contours.py, italic_i.py): look there before a batch.
- **O and Q are not redrawn.** Within the gate (2.8 units), the fit took
  3 units off O's stem at mid height (200.0 -> 197.0: Old Standard's
  flank swells there, two curves a side do not hold it), and O is the
  measure of every enlarged letter: about 40 followed, and Ɩ's tail came
  120 units shorter (its hairline thinned past nothing). Held to the stem
  (tolerance 0.7) O needs 14 nodes for the 10 it has, Q 31 for 27: the
  shape does not want the structure. For the designer: O and Q want
  drawing, not fitting. The gate now needs a line for it: a measure
  letter's stroke (`derive.strokes`) within half a unit (not built).
- The Bold Italic moves more than the Italic, as in the pilot (X 32
  units at its crossing, S 24, G 22): on the second sheet.

`make test` on the third run: 16 failing (`build/redraw/caps3-failures.txt`);
after the mends 11, all of the kind accepted with their reports once the
sheets are seen (test_accepted, test_quality, golden and digest, lookups
of both italics; the Bold Italic's hint zone of Ǥ, 4 units with G's
foot). The faults, 2026-11-12:

- **A redrawn letter is not hand-drawn in the Bold Italic.** The
  Italic's mark `drawn` comes over with the glyph's lib, and the
  finishing passes left the stroked letter alone: X's stem stepped 3.3
  units in at its serif. `stem_joins.hand_drawn`: with redraw.py's record
  beside the mark, the bold styles finish the letter like any other
  (stem_joins, bowl_counters). Side effect, on the sheet: P's bowl redone
  (Ρ Р Ṕ with it), half a unit further from what it was.
- **Thresholds a unit from tipping.** ʁ is r.sc flipped but for its
  bowl's inside (redone in the Italic; r.sc's stands as drafted): 0.985
  of r.sc's spans its own, 0.978 once r.sc moved a unit, under
  follow_bases' 0.98, so the Bold Italic's ʁ was emboldened whole. Its
  own threshold (`data_bold.MOVED_EXACT_FOR`). ө.sc's bar on o.sc: the
  union failed with all four nudges once o.sc stood a unit wider; six
  more tried after them (both ways at once, 0.4 up and down), which only
  a letter that failed the first four reaches.
- **Fixtures and declared changes**: l_belt's Ɬ fixture recorded again
  from the outline `l_belt.finish` is given (L redrawn; the probe: a
  wrapper that runs make_italic.py with `l_belt.finish` wrapped to write
  the glyph out first, the Italic the same after it); test_stroke_gate's
  Ɯ 4 wider on the right with U, which it twins (`WIDTHS`, `BEARINGS`,
  new); the lint line `uni0198 step 1` gone.

The second sheets, seen 2026-11-12: the 23 Bold Italic capitals accepted
as they are; of the followers, these mended (the rest approved). Most
were not the redraw's doing: the sheet showed at 144 pt what had stood so
before, a unit of movement only tipped it.

- **g.sc in the Bold Italic "too fat"**: the Italic's g.sc is G made small
  (ITALIC_SC_RECIPES), so it took the redrawn G's nodes; stroked from
  those, the counter's right side was not moved at all and the spur stood
  303 wide for 246. Made from the Bold Italic's G instead (as n.sc is) it
  stood 293: the capital's spur is as heavy as its bowl, the small cap's
  was not. The former outline put back and marked drawn. The stroker's
  fault on that outline is not found.
- **₵'s bump on C's back, its line bent 15 units**: it was emboldened
  whole (the rounder way). Its own recipe on the Bold Italic's C now
  (`ITALIC_BOLD_RECIPES`), with the bearings it had.
- **₿**: the stubs only outside the B (they stood 65 units into the
  counters under the Italic B's thin bars), nearer each other (Italic 116
  apart for 176, Bold Italic 104 for 154), the Bold Italic's on its own B.
  The Regular's and Bold's are as they were.
- **ы.sc's parts touching, psi.sc's serif on its arms** (Bold Italic):
  `scripts/sc_clearance.py`, a finishing pass; 45 units of white each
  (`tests/test_sc_clearance.py`).
- **у.sc's hook** (Bold Italic): the ball 0.88 of its size, 72 units from
  the stem for 26; by hand, marked drawn.

Then, in their own commits: Ʌ's thin leg (scripts/turned_v.py); the arms
into the hooks of the Bold Italic's Ƙ Ƴ and Ʋ's thickening, chosen from
candidates (proofs/2026-11/bold-italic-hook-arms-2026-11-12.pdf; the reasons at
data_bold_italic.py's recipes, CURL_ARM).

Open, for the designer and the next batch:

- Small caps moved a unit or two though their drafts were kept (o.sc a
  unit wider, c.sc 2, g.sc 3.7), and Ἐ Ἠ's room a unit more than Ἰ's
  (the lookups' failure: Epsilon Eta 187, Iota 186, one value before).
  `as_capitals` weighs each small cap by its capital's main stroke (C
  195.9 -> 196.6, G 199.9 -> 198.5, S 182.9 -> 183.8, R, B, D, P by half
  a unit); o.sc, whose O did not move, is not explained by it: not
  traced. H's and O's measures are as before.
- The Bold Italic's optical fit answers a small move with a larger one:
  R 8 wider (1495 -> 1503), U 4 (its outline moved 2.7), the others a
  unit or two.

## O and Q drawn (2026-11-12)

`scripts/draw_oq.py`, for the Italic's O and Q only, which the fit could
not take (above: the round stem lost 3 units). Not a fit within a
tolerance but a construction with the measures held:

- O: four extremes a contour, today's nodes (bounds, overshoots kept).
  Each curve is the nearest one to today's outline that passes through it
  at mid height (the round stems, both sides, and the counter's width) and
  at the middle of the width (the hairlines, where `derive.strokes` takes
  them), to 0.15 units. Result: 10 -> 8 nodes, round stem 199.97 ->
  200.04, top hairline 78.28 -> 78.37, 3.9 units from today's at its
  worst (the counter's upper left flank, 479,1009), ink area -0.42 %,
  jumps 0.47 at most (today's 0.51).
- Q: its bowl is that O's curves, cut where the tail's corners meet them
  (the corners moved by 3 units at most: 463,74 to 461,71); the tail and
  its loop are redraw.py's candidate for today's Q. Today's Q had a bowl
  of its own (the right extreme at 893 for O's 897, the stem 3 units
  lighter at its mid height): 27 -> 26 nodes, 4.4 units from today's.
- Approved on `proofs/2026-11/italic-O-Q-drawn-2026-11-12.pdf` and installed
  2026-11-12 (`--install`). The script refuses once O or Q is marked
  drawn (it builds from Old Standard's outlines only). It has no test yet.
- **What followed, and is not finished** (working copy uncommitted,
  tests failing until the designer's review; reports in
  `build/redraw/sweep-*.txt`, `oq-late-sweep-*.txt`, `test-OQ*.txt`):
  - The capitals' followers moved as little as meant: Italic Ɵ Ө ʘ 4.5,
    Ɩ Ꞷ Ɣ about 1, the accented O 3.9; Bold Italic O and its composites
    6.2, Q 7.8, Ø 6.3.
  - FontForge drafts o.sc and q.sc 30 units lighter from the new outlines
    (main stroke 120 for 152: fewer nodes), and `as_capitals` then adds
    the weight outward: o.sc 24 wider, n.sc and all measured against o.sc
    after it. Decided by the designer: the Italic's o.sc and q.sc kept as
    accepted, as reviewed drafts (org.myiadidot.smallcapDraft removed;
    since T6, 2026-11-13, marked drawn with the reason in
    org.myiadidot.drawn). They stand on the old O and Q.
  - Still moving after that: the Italic's ꞷ.sc 21.5, ɤ.sc 18.3, ɛ.sc
    18.0, ә.sc/ə.sc 16.4, ɩ.sc 15.3 (advances +8 to +20); the Bold
    Italic's ƭ.sc 54.6, ɛ.sc 40.2, n.sc and its composites 32.6 (at
    537,61, advance -1), ɴ 26.8, ꞷ.sc 26.6, Ɣ 24.0, ə.sc 18.7, ɩ.sc 17.7.
    Traced 2026-11-12, two causes:
    - **The Italic's five: a stand-in o.sc.** Their recipes (`("o",
      "o.sc")` in the band, Ɤ's `("O", "o.sc")`) ran in derive_stage's
      early pass, before the small caps are drafted, and measured the
      Regular's o.sc sloped (1230 wide, stem 198, hairline 45) for the
      draft's (1092, 205, 59). Kept, o.sc stood there early and they were
      built from the real one. Not the FontForge drafts (`make generate
      KEEP_DRAFTS=1` with the store as committed: the same result) and
      not `SC_STROKE_SHORT` (Ɛ Ə's targets unchanged to 0.1). Fixed in
      the generator: `make_italic.sc_late` sends every recipe with a
      small cap in its band to the late pass (the hand list `SC_LATE`
      had g.sc s.sc n.sc є.sc ϟ.sc ѳ.sc ɦ.sc and missed these). With it
      the result is the same whether o.sc is kept or drafted.
    - **The Bold Italic's O: the stroker reads its nodes.** The Italic
      O's measures are unchanged (above); the Bold Italic's, stroked from
      8 nodes for 10, are stem 308.90 -> 312.71 and hairline 84.15 ->
      78.29. ƭ.sc, n.sc (and ɴ from it), Ɣ take O into their enlarge
      bands and follow it. A stroker matter (T4), not this redraw's.
    - The drafts store records the held drafts as made from the new
      capitals (`fontforge_inputs.drafts`, keep), so later runs need no
      `KEEP_DRAFTS`.
  - Sheets of the first run, before o.sc was kept (so they overstate):
    `proofs/2026-11/italic-O-Q-followers-2026-11-12.pdf`,
    `proofs/2026-11/bold-italic-O-Q-followers-2026-11-12.pdf`. HEAD against now,
    after the fix: `proofs/2026-11/italic-O-Q-smallcaps-late-2026-11-12.pdf`,
    `proofs/2026-11/bold-italic-O-Q-followers-late-2026-11-12.pdf`; waiting for
    the designer.
  - The lesson for the gate: a measure letter's redraw is tried through
    `make generate` in a scratch copy before the designer sees its sheet,
    and a capital's redraw is judged with its small cap's draft beside it.
- For another measure letter the same holds: constrain where
  `derive.strokes` measures, then fit what is left free.

## When the gate fails: what to try, in this order

The six Greek letters of 2026-11-15 pass with no spec entry since the
tool's mends above (approved on
`proofs/2026-11/italic-greek-six-redraw-2026-11-15.pdf` and installed
2026-11-15; what followed: "After the six Greek letters", below); the order below is what is left for a letter that
does not. One honest correction of the spec, fitted again; then hand
back or move up a model. Read the JSON first (`notes`, `spans` with
`from`, `to`, `dev`), not the verdict line alone.

1. **"the curve at x,y bends N degrees the other way first (the curve
   from A to B)".** The curve is the one from A to B; x,y is the end it
   bends back at. Never an `extra` at A or B (refused: the node is there).
   - Look in the notes for "A: a handle shortened by N ... and still
     does": its two directions meet behind an end, no cubic of one bend
     joins them.
   - If A and B are both the target's own nodes and the target's curve
     between them is straight within 2 units (a stem's or a descender's
     edge): `"line": [[A]]`.
     Refused as "leaves its chord by N units": it is a real curve, go on.
   - If A or B is a node the tool made ("extra node at ... (inflection /
     old node / half turn)" in the notes): the split is at fault, not the
     curve. One `extra` at the target's own node nearest the middle of
     the stretch the tool split (the old nodes are in the "today" node
     view of the sheet) makes the tool split elsewhere. Not met since the
     mends; if it does not help at once, it is a case for "When the
     method does not cover a case".
2. **"N units off the target at x,y (limit 4)".** Find the span in
   `spans` (the highest `dev`). A handle shortened by more than 6 on that
   span: it is case 1 in disguise, the directions hardly meet; treat it
   so. Else `"extra": [[x, y]]` at the place named. If the excess only
   moves to the next span (χ before the mends: 6.3 -> 4.2 elsewhere),
   the fit is not finding the curve: do not add a second extra, hand it
   up.
3. **"extreme x,y N units past".** The tool has tried the extreme's node
   itself. If the notes have no "no node at the ... extreme" for that
   curve, the extreme lies within 12 units of a corner or a line's end
   (`MIN_SPAN`): `"extra"` at the extreme (its direction there is level
   or upright by itself).
4. **"smooth" or "kink" from checks.py**: a handle of under 3 units next
   to a long one. `"extra"` in the middle of that curve, or, for a kink
   that is meant, `"corner"`.
5. **Bounds or ink area**: never by the spec. The letter has a part the
   structure cannot hold (a hairline's end, a ball): hand back.
6. **"step x,y N units aside"**. With "(the letter's own, there before:
   the shape's, hand back)": the target has the step at that place (a
   bar's end standing out of the letter, the Italic's Euro; it is on the
   style's quality list as a candidate), the redraw kept it faithfully
   and no spec entry is to be tried: hand back, the designer says
   whether the step is meant (then the letter is drawn, not fitted).
   Without it the redraw made the step: a short line the cleaning
   closed or a corner made smooth beside one; read the notes for that
   place, `"keep"` or `"corner"` there, once.

Remarks are not failures, but two of them are read before the sheet:
a jump higher than the target's ("A small quarter-turn come out
square", above: look at that curve's handles), and "more nodes than
before" with "half turn" extras (a hook: above).

## After the six Greek letters of 2026-11-15

Installed, one `make generate`; the Italic's sweep flagged nothing (the
six and their composites 3.6 units at most, в's Bulgarian form 1.6 with
β, „β 2 units looser by kern_clear). The Bold Italic, approved on
`proofs/2026-11/bold-italic-greek-six-followers-2026-11-15.pdf`: μ 15.7 units
(its descender), η 13.6, ψ 10.2 with its advance 13 wider (the optical
fit answering the right bowl: more than "What may move" allows for, and
seen so on the sheet), φ 9.5, β 5.0.

- **A stroked hook 5 units past its end** (the Bold Italic's χ, both
  hooks: 387,884 and 713,-559; the lower one stood on the known list
  since 2026-10-28, the upper one tipped over with this run). The
  Italic's hook has no upright extreme; the stroked one has, by 5 units,
  and no node. Mended on the letter: both curves split at their extreme
  (the shape within 0.2 units), a doubled point at 93,551 dropped,
  marked drawn. Its curve from 93,551 to 387,884 still bends 0.24
  degrees back at its start: the stroker's, not gated in the Bold Italic.
- Lines gone from the known lists: `mugreek kink 1` (Italic), `chi
  extreme 1` and `psi wobble 1` (Bold Italic).

## The rest of the core set fitted dry (2026-11-15)

The Italic's core letters not yet redrawn, fitted into scratch UFOs with
nothing installed, to find what the method does not cover before a
batch meets it: the lining and old-style figures, the basic punctuation
and signs (38), the Greek capitals with outlines of their own (11; the
others are components), the Cyrillic capitals (19), κ π ъ ы ь, ſt st,
ß æ œ ø ð þ, I Æ Œ Ø Ð Þ. 107 glyphs, the table in
`docs/claude/fable/core-dry-2026-11-15.txt` (the JSON reports in
`build/fable/dry/`, not in git; the command is the table's first line).

- **104 are candidates with no spec entry**, Ж (73 -> 62 nodes), the
  asterisk (56 -> 38) and the dollar among them. Nothing new in the
  tool's rules was needed.
- **The old-style 7 and ъ fail by distance** (8.0 units at 635,244; 5.8
  at 554,669) and pass with the one `extra` "When the gate fails", 2,
  prescribes, at the place the verdict names; both entries are in
  `scripts/data/redraw-Italic.json`. In both the tool had split the
  curve at an old node or a half turn far from the worst place, and
  the piece left over still did not hold. With the extra at the worst
  place the tool's own extras fall away and the count is no higher (7:
  25 nodes either way; ъ: 23 -> 22). Should a third and fourth letter
  go the same way, `Target.split` could try the worst place itself when
  the nearest old node is far from it; for two letters in 107 the spec
  entry is the mend, and a change of the rule would want this whole
  run again to see what else it moves.
- **The Euro fails by a step that is its own** (98,616, 58 units aside:
  the bar's end, a candidate on the quality list since 2026-10-27). The
  doc had no case for a `step`; the gate now names such a one ("When
  the gate fails", 6; tests/test_redraw.py) and the letter is handed
  back.
- **Remarks to read before the sheets**, as the section above says: a
  jump higher than the target's on К (1.92 at 1055,1146 against 1.79),
  the old-style 5 (1.81 at 168,-174 against 1.34), % (0.86 against
  0.56), Ø (1.00 against 0.87), ſt, the comma and the exclamation mark
  (by a hundredth); a node more than before on Ц and Щ (the tail's
  extreme); Þ at a tolerance of 3.92 (the rules' widening).
- **Not the fit's to decide, for the batch's session:** ø Ø are a round
  and a slash (the Bold Italic makes them apart, `slashed`), æ œ Æ Œ
  hold two letters: "Hand back", letters built in parts. Δ Λ are
  derived drafts: they pass, but a generated letter is not marked
  drawn for its nodes' sake. ъ ы ь are
  the Italic's own sign drawings and share one bowl: fit the three in
  one batch and compare the bowls on the sheet.

So the remaining batches of phase 5 are Sonnet sessions by the steps
above: figures (20), punctuation and signs (38), capitals Greek and
Cyrillic (30), the rest (19).

Fitted again on a8d52f50 and put on sheets 2026-11-16 (steps 1 to 4;
the verdicts as in the dry run), with family 2's letters outside the
core set: `docs/claude/longtail.md`, family 2, has the sheets and what
the designer is asked on them. Steps 5 to 8 are what is left.

## After the batches of 2026-11-16: figures, signs, capitals, the rest, family 2

The six sheets approved whole; 112 letters installed in one run (all six
batches at once, to regenerate once: the sweep stayed readable, each
fault below had its letter's name on it). What was not installed, and
what the first runs found before any test was read:

- **Only Old Standard's own outlines are installed.** 24 candidates
  carry another source mark and are generated: Δ Λ (derived), the ten
  old-style figures (figure drafts), ъ ы ь (the sign drawings), ſt st
  (made ligatures), æ ‹ › (the Regular's sloped), + = < > (the
  Regular's upright). Marked drawn they would stop following what makes
  them. Before a batch: `org.myiadidot.italicSource` of every name, and
  only "Old Standard" goes to `--install`. The Euro (its own step) and I
  (a late pass installs it) as before.
- **A sign with a repair pass of its own in the Bold Italic is not
  redrawn in the Italic**: `dollar_bars` ("dollar bar geometry
  changed"), `aleph` ("lower tip changed"), `symbol_joins` ("trademark
  changed") find their places by the stroked outline's nodes and stop
  the run. $, ℵ and ™ put back as committed. Before a batch:
  `scripts/finalization.py`'s PASSES, the names in a pass for the Bold
  Italic. To redraw one, its pass is written anew with it: Opus.
- **The zero is a measure letter** (`derive.superior`: the superiors'
  scale and stroke from 0 against ⁰). Redrawn within 2.3 units its top
  hairline was 119.3 for 118.4, and ⁱ ʲ ᶤ's dots (placed by the dots'
  ratio, `i_bar_dot`) moved 6 to 9 units. Put back as committed; with O
  Q H n o on the list of letters that are drawn with their measures
  held, not fitted.
- **A kept Greek capital that takes a breathing** (Ω Υ; the others are
  aliases of Latin letters): `greek_cap_room` moves the capital's
  GreekCap anchor and then the capital in its composites by what it
  measures; the kept capital came into the run with the anchor already
  moved, the composites were set by it, measured as near enough and
  left with the room: Ὠ and its kind 132 wider, Ὑ's 17. Mended in the
  generator: the shift is recorded on the capital
  (`org.myiadidot.greekCapShift`), taken back before the run for a
  kept one (`greek_cap_unshifted`) and used as recorded. The composites
  are as before the redraw.
- **Left for the second sheets** (the Italic's sweep flags only these):
  ɂ 10 units and ˀ 8.8 (ɂ is ʔ enlarged, ʔ made of the redrawn
  question mark, which moved 3), б.sc ƃ.sc 5 units and 4 wider (the
  kept draft weighted by Б's stroke).
- **The Bold Italic moves most where two edges meet at a narrow
  angle**, as in the pilot: π 81 units (the left leg into the bar), §
  46, ŋ 45, џ 44, Ц Щ Д 33 to 36 (the tail's bracket), the asterisk
  25, 7 23. Advances by more than 5: § 8, ʊ 10, џ Ж 6, К Қ 7 narrower.
  џ's knee named in `ITALIC_BOLD_KNEES` as ц's was tried: the blend
  starts and changes nothing (the counter's bottom still 16 units past
  its ends, the width still 6 more); the entry taken out again.
- **љ's verdict in the gate changed** (tests/test_stroke_gate.py): the
  knee blended takes no step away now and adds one; refused as before,
  љ as drawn.
- **Quality lists, before any line is touched**: the Italic 592 -> 514
  (82 lines fall; new: a `smooth` of 2.2 degrees on ʊ ˀ ˁ, ɶ's kinks 2
  -> 3), the Bold Italic 584 -> 566 (32 fall; 12 new, the stroker's on
  the new nodes: wobbles on ‘ ‡ ⁵ я.sc, an `extreme` on џ Ѣ, Ξ's 2 ->
  3, smooth nodes on § 𝔓 ѵ, a kink on ʢ, a step on psi.sc, 3's stroke
  1.15 of its kind). ‘ ⁵ ‡ џ 3 looked at before | after at 144 pt:
  nothing to see at that size; they are on the second sheet.

The second sheets, for the designer:
`proofs/2026-11/bold-italic-after-redraw-phase5-2026-11-16.pdf` (the
103 redrawn letters by how far they moved, then the 27 followers the
sweep flags), `proofs/2026-11/italic-followers-after-redraw-phase5-2026-11-16.pdf`.
Approved whole 2026-11-16: the quality lists updated (the Bold Italic's
new lines kept with their reason, for phase 8), 32 Italic and 33 Bold
Italic glyphs accepted anew, the shaping baselines accepted (no glyph
sequence changed in either style, advances and kerning by 10 units at
most).

## The Bold Italic's own redraw (phase 8, from 2026-12-10)

The same tool on the Bold Italic's stroked outlines, the Italic as the
counterpart (`--regular sources/MyiaDidot-Italic.ufo`), the spec
`scripts/data/redraw-BoldItalic.json`; `--install` marks the glyph drawn
(org.myiadidot.drawn), so it no longer follows the Italic or the stroker.
The lowercase first (FONTLOG 2026-12-10).

- **The stroker's bumps.** Where its one cubic per source curve misses
  the stroked edge (o's bottom, g's bowl, n's shoulder), the fit at 2
  units keeps an extra node at the old one, 2-3.5 units off one curve.
  The designer took a tolerance of the glyph's own that lets one curve
  smooth the bump (o 3.6, n 3.1, g 2.5): set in the spec, shown beside
  the plain fit on the sheet ("smoother"), never without the sheet.
- **Spec fixes for the gate**: a stem's extreme under BULGE whose loss
  moves the bounds (b: `bulge`); an ear one curve cannot hold (f:
  `extra`); a short curve bent back at a serif's bracket (l: `line`).
- **Generators that name nodes.** The Bold Italic's finishing passes
  find some glyphs' nodes by position, and a redraw that removes or
  reshapes the node stops `make generate`: `smooth_joins.JOINS` (five
  entries went: n ᵯ 316,690, ʉ ʋ 919,168, ɯ 1426,194, the stroker's
  short handles there gone with n u m redrawn) and r_hook's landmarks
  (l's top bracket for ɺ). Before the install of a batch, grep these
  tables for the letters and for what is built on them; probe JOINS with
  `make_bold.py --only` and `align` caught (n itself cannot go through
  `--only`: read it in the source).
- **What followed** (the lowercase): n and o are the style's measures,
  so about 120 glyphs move a unit and accepted ones are accepted anew;
  the superscripts are the letter made small (ⁿ's crotch 45 deeper, its
  advance +9); a derived letter can gain a knee where a straight edge of
  the redrawn base meets its own piece (ɳ: n's leg line into the
  descender's curve, mended by hand as one curve).

## Open

- **The Bold Italic's bowls with the triangle.** `bowl_counters.py` fits
  its two curves with `redraw.fit_cubic`, and those were made and
  approved with the wrong bounds. With the right ones nine Bold Italic
  glyphs move (`make reproduce`, 2026-11-15): ® 15 units at 1004,854,
  ꞵ.sc 10, ƃ.sc б.sc ѣ.sc 5, ɍ.sc 4, љ.sc and Ⓓ 3, ʀ 1; the Italic and
  the Bold are unchanged. Left as they are (`fit_cubic(triangle=False)`,
  the default). For Opus: bowl_counters on `triangle=True` in a scratch
  run, the nine on a sheet before | after, the designer says which.
- A measure letter's stroke as a line of the gate (O and Q above): not
  built.

## Hand back to the designer rather than fit

- A glyph with components is refused: redraw its parts (i j: `dotlessi`
  and `uni0237`; the dot is its own glyph), never decompose it.
- The glyph is refused otherwise (an open contour, quadratic curves) or
  fails the gate after one honest correction of its spec ("When the gate
  fails"). Do not raise `tol` for a single glyph in the spec to pass it
  (the tool's own widening for the node count is another matter: the
  rules' list above).
- More than three extras on one contour: the shape does not want the
  structure, it wants drawing.
- The fault is the shape's, not the nodes': an entry of kind slant, zone,
  stroke, weight or accent in the quality list (n's 19.7 degrees, s 0.79
  of its kind's stroke). The redraw keeps those faithfully. A `step`
  the letter had before is the same, but fails the gate, named as the
  letter's own ("When the gate fails", 6).
- Letters built in parts whose parts overlap or touch (Old Standard's 1
  and 4, a bar through a stem): the parts are designed apart; redraw
  after the designer says whether they are merged.
- Letters make_italic changes after taking them from Old Standard
  (`redraw_w`, `lighten_a`, `lean_as`, `finish_bases`, `r_hook`): once
  marked drawn they no longer pass through those steps. For a (lightened)
  and s (leaned) the target already holds the result; say so in the
  review document, and after `make generate` compare the glyph with the
  candidate: it must be identical.
- A drawn Bold Italic glyph whose Italic letter is redrawn (TODO phase 8:
  `scripts/drawn.py UFO` lists them as stale): the drawn fix is judged
  again by the designer, not refitted.
- Anything where the overlay shows a difference you would have to argue
  for. The tool finds candidates; the designer's eye decides.

## When the method does not cover a case

Move the session up a model, solve it, and add the case to "Faults seen"
here with its fix, so the next one does not need to (TODO.md, "Which
model after that").
