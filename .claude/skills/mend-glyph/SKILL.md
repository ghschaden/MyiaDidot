---
name: mend-glyph
description: Step-by-step procedure for mending one to five Myia Didot glyphs (a recipe edit, a scripted hand fix, a redraw) so that a smaller model gets the project's unwritten rules right. Use for glyph batches whose fault and intended mend are already decided; not for changes to the generators' shared machinery (stroke_bold, global constants, make_bold stages), which stay with Opus.
---

# Mend a glyph (checklist)

Run from the repo root. Python is `.venv/bin/python -I`. CLAUDE.md's ground
rules apply; this is the order of work and the traps that have cost runs.
Stop and report (do not improvise) when a step says so.

## 0. Before touching anything

- Name the glyph's **style** and where it lives: Regular is edited in
  `sources/MyiaDidot-Regular.ufo`; Italic, Bold, Bold Italic are generated:
  change their recipes/constants in `scripts/data_regular.py`,
  `data_italic.py`, `data_bold.py`, `data_bold_italic.py`, or mend the
  Regular. Never edit a generated UFO's glyph unless you mark it drawn
  (step 4).
- Read the glyph's current state: `scripts/drawn.py`/`accepted.py` marks
  (`org.myiadidot.drawn`, accepted), and what is **built from it**
  (`scripts/only.py STYLE GLYPH` prints the closure). Derived letters,
  composites, small caps follow their final base; never mend a follower
  by itself.
- Topic doc to read (only the one that applies, not all): glyphs.md,
  bold.md, italic.md, stroking.md, redraw.md, spacing.md in `docs/claude/`.
- If the fault is shared by a whole family of letters, STOP: that is
  machinery, back to Opus.

## 1. Measure first, in numbers

- Take the number that shows the fault (thickness cut, `checks.py`,
  `glyph_lint.py`, `quality/stem_retreats.py`, `stem_lines.py`,
  `bowl_counters.py`, `curvature.py`, `quality/derived.py`) on the glyph and
  its siblings; write it down: it is the acceptance measure.
- Recipe x-coordinates in `data_regular.py` are in the **pre-cut spacing
  frame**: apply `respace.undo(font)` before measuring bases; y is the
  same in both. A recipe "corrected" to the saved UFO's numbers is
  wrong by the spacing cut.
- In the bolds, bars/slashes added as pieces use the **style's hairline
  weight**, not the Regular's. Never embolden a combined shape whole: base
  and piece apart.
- Compare against the reference fonts as a calibrated range, not a
  target (Charis and Libertinus agreeing against Myia = fix it).

## 2. The mend

- Prefer, in order: a recipe/data-module edit; a scripted fix on the UFO
  (ufoLib2); a redraw (`scripts/redraw.py`, docs/claude/redraw.md).
- Scripted writes: **plain ints** for points (`int(round(v))`; a numpy
  float makes ufonormalizer silently empty the glyph). Copy the glif to
  the scratchpad first; try the script on a UFO copy; check the point
  count after normalizing.
- Curves: scripted brackets must turn one way (cross products of
  successive control legs one sign) with nodes at the extremes it passes;
  an inflection, even 2-3 degrees, is cut into a stub by pathops in the
  followers. A smooth node mid-curve is an "off": refit two cubics as one
  rather than smoothing a kink.
- A straight stem keeps one thickness top to bottom and never steps in at
  the serif; a bowl's inside is two clean curves (redo, do not patch).
- Do not run a generator step alone (space_figures, built_from, and the
  like): out of the pipeline it gives other results. After a local fix, set
  exactly what `make reproduce` reports, or regenerate the whole style.

## 3. Try it small and fast (seconds, scratch UFO)

- `make only STYLE=Italic|Bold|BoldItalic GLYPHS="a b" PARTIAL=1`
  (whole style without PARTIAL, about a minute for the Italic). It writes
  `build/only/` and a sheet `build/only/STYLE-n.pdf`; `sources/` untouched.
- Re-measure with the step 1 numbers on the scratch UFO. checks.py's
  wobble kind runs only on a folder named `...-BoldItalic.ufo` (width:
  `-Bold.ufo`): copy a scratch UFO into `DIR/MyiaDidot-BoldItalic.ufo`.
- A changed capital redrafts its small caps through FontForge; if the
  capital's shape is kept, `git checkout -- sources/drafts` and generate
  with `KEEP_DRAFTS=1`. Reverting an input also needs its drafts glifs
  reverted.
- Marking an Italic glyph drawn makes the Bold Italic's finishing passes
  skip the glyph stroked from it: mend that stroke by hand and mark it
  drawn too.

## 4. Mark and normalize

- A hand-drawn exception in a generated style:
  `.venv/bin/python -I scripts/drawn.py UFO GLYPH --date --why "reason"`.
  A drawn glyph is kept as saved, but what is built on it goes stale
  (`scripts/stale.py` lists it in 2 s): remake the followers.
- `make normalize` right after every UFO change or accept, in the same
  command (the commit hook fails on unnormalized files otherwise).

## 5. Report (the review sheet is for the designer)

- Judge on text at 10-18 pt as well as large glyphs; sheets as **PDF**,
  large, filled, old and new as separate glyphs (no overlay, no node-zoom
  cells, no strips). One sheet with specific questions per glyph and the
  spots marked, so the designer answers once.
- Read few images: numbers first, then one small crop per question. Never
  read a PDF sheet back whole.
- Report: the glyphs, the fault's number before and after, what follows
  from each (closure), the sheet path, and anything that did not behave.

## Never

- `make reimport`, `sfd_export.py`, `postprocess_import.py`; writing
  `sources/upstream/`; `git commit`/`push`; `--no-verify`.
- More than 6 threads in total (`-n 6`, `JOBS`/`MYIA_JOBS` at most 6); nothing
  heavy while `make generate` or a commit's checks run.
- Editing make_bold.py/make_italic.py while a `make generate` runs.
- The batch's `make generate`, `make test`, `make reproduce`, baseline
  updates and commits: those are the main session's (font-runner), once
  per 3-5 mends.
