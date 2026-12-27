---
name: optical-review
description: Review the spacing and kerning of Myia Didot as finished PDFs really set it - every pair of neighbouring glyphs read from the PDF, measured against the reference fonts, then judged by eye on word sheets. Use for "check the spacing/kerning in these PDFs", for a review before printing or a release, and for a before-and-after sheet of trial kerning. Not for one glyph's drawing (glyph-review) or for carrying out a decided mend (mend-glyph).
---

# Optical review

The tests judge lists of pairs. This finds what real pages set, rare pairs and
features included, and ends in a short list for the designer's eye. Run from the
repository root; Python is `.venv/bin/python -I`. Scratch goes to
`build/optical-review/<topic>/`. A review changes nothing in `sources/`.

## 1. Is the PDF of this build?

Fonts, proofs and PDF must be of one build (`build/proofs/built-from`, file
dates). The script refuses a PDF whose glyph widths are not those in `fonts/otf`.

## 2. Measure

```sh
.venv/bin/python -I skills/optical-review/scripts/pdf_pairs.py \
  build/optical-review/<topic> build/proofs/text-sizes.pdf build/proofs/samples.pdf
```

Under a minute for the proofs, styles in parallel. Read `STYLE.txt` (`lost`, `touch`,
`outside`, `sides`, `unjudged`); grep `STYLE.tsv` for a pair. Weigh by count.

## 3. Sort before believing

Most lines are no fault. In this order:

1. **`lost`**: the same pair at two distances is the typesetter's doing (a command,
   a hyphenation point or a citation between the letters), not the font's.
2. **`sides` before pairs**: a side off in most of its pairs is a sidebearing.
3. **One pair in the four styles**: a value in one style far from the others' is
   usually a mend that did not reach them, or a kern inherited for another shape
   (an upright's kern in the italics). Look the pair up in the UFO's kerning and in
   `scripts/data_*.py`.
4. **The whole family**: if one pair after a letter is off, measure all its kerned
   pairs, and the same shape in the other scripts.
5. **Already decided?** grep the pair in `tests/data/*pairs*.txt`, `nearest*.txt`,
   `common-signs-known*.txt` and FONTLOG.txt. A decision of the designer stands:
   mention new evidence, do not reopen it by a number.

## Traps of the measure

- Compare like with like. Old-style figures of the references need `pnum` as well
  as `onum`: several default to tabular ones, whose wide 1 makes ours look tight.
  A reference without Bulgarian or Serbian forms, or without small caps, sets
  another letter there; the script leaves it out, and so must you by hand.
- Two references are a hint, five a range. Say how many there were.
- Feet and tails (д ц щ, K R A) and arms (T L) hold letters apart: the average white
  reads loose where the ink is near. Look at `near` too.
- Hyphens, quotes and stops face a letter in few rows: only `near` counts, or
  `scripts/quality/sign_pairs.py`.
- A right average may hide two serifs that touch, and the reverse.

## 4. Look

Never report a pair from its number alone. Set it in real words with a word sheet,
a reference under it, then look at whole pages at reading size, at least one per
language and style concerned:

```sh
.venv/bin/python -I skills/optical-review/scripts/word_sheet.py OUT.pdf SHEET.json
```

The format is in the script's docstring. `OUT.png` can be read back directly.
Never overlap glyphs or rows. If the words look right, drop the pair or
list it as "loose by the measure, right in words".

## 5. Report

Lead with the verdict. Then: worth mending (pairs, styles, how far past the
references' edge, how often, the likely cause), for the designer's eye, not the
font's fault. Say what was looked at and what was only measured, and withdraw a
finding openly when a second measure refutes it.

## 6. A trial, when asked

Copy the UFOs to `build/<topic>/`, change the kerning there, build with
`scripts/build_font.py otf UFO OTF`, and measure the trial fonts again. Offer two strengths where the
eye should choose: the references' nearest edge and their middle. Sheet: now, A, B, a
reference. After the choice the values go into the style's tables
(`docs/claude/spacing.md`), never into a generated UFO.
