# Glyphs: composites, accents, small caps, derived letters, locl

Moved from CLAUDE.md (its ground rules apply).

- Composites are generated: `scripts/composites.py` (anchor-driven, follows
  upstream's accent conventions). After moving an anchor, rerun the builder
  for the affected composites rather than hand-editing offsets. Upstream's
  deliberate special designs are in `SPECIAL` there. The digraphs Ǆ-ǌ Ǳ-ǳ
  (`DIGRAPHS`) and roman numerals Ⅰ-ⅿ (`ROMAN_NUMERALS`, U+2160–U+217F) are
  their NFKC letters side by side (`Builder.sequence`), each at the previous
  letter's advance plus their kerning in that style (as IJ ij); `ROMAN_NUMERALS`
  are rebuilt per style on final widths and kerning (`rebuild_sequences` in
  `make_italic.py` and `make_bold.py`; in the Regular `composites.py
  --rebuild-sequences`, a step of `make check-regular`). Their sides kern as their letters
  (`kern_groups.ALIKE`); digraph small caps are the two small caps so set
  (`smallcaps.py`). Where a precomposed
  letter is drawn otherwise than its decomposition places the marks
  (polytonic Greek, the capital breve), `scripts/nfd_compose.py` composes
  the decomposed form back in ccmp (a generated block in the Regular's
  features.fea); rerun it when the NFD test reports a new mismatch. The
  combining cedilla and ogonek are marks (they were base glyphs, so they
  were never positioned).
- Accent conventions: spacing accents 880 wide centred at x=440; combining
  marks are those shifted −880; lowercase bases carry Top/Acute/Grave/
  Dotaccent (Acute/Grave = Top−20, Dotaccent = Top+20), Bottom/DotBelow,
  Cedilla; capitals carry TopCap and take `.cap` accents; stacking via
  TopMark/_TopMark, computed from ink (`--stack-anchors`).
- Marks below (syllabic, voiceless, dot) hang under a tail they would stand
  on: `scripts/marks_below.py`, before the Regular's composites and in
  `style_write.write` (the drawn glyphs too); `tests/test_marks_below.py`.
- Marks on every letter: the anchors a letter lacks (a second accent, tie bars,
  `TopCap` of the small caps) and the forms beside a mark (`ɨ ʝ ɉ ị ḭ` without
  their dot, the tie bars lower or higher, the tilde and bar through a letter wider) are made at build time only, on the
  compiler's copy: `scripts/mark_anchors.py`, `scripts/mark_forms.py`, called by
  `font_builds.py` and `build_font.py`. Nothing of them is in the UFOs;
  compile through these, not with fontmake on `sources/`. An anchor in the UFO
  wins. `tests/test_mark_anchors.py`; what still touches, with its reason:
  `tests/data/marks-on-letters.txt`.
  Wide marks below (`WIDE`) take `BottomWide`, under a tail they would meet;
  `clear_above` moves a letter's top anchors off its own ink. An anchor on a
  letter marked drawn is kept as saved, whatever `ANCHOR_NUDGE` says: move it in
  that UFO (t, h in the italics), then `make generate` for its composites.
- Marks few languages set on a letter (`mark_anchors.rarer`, 2026-12-29): `Upper` on a
  capital for the marks above without a `.cap` form (`E̍ O̍`, the contour tones), `Horn`, `Cedilla`
  and `Ogonek` on every letter without a tail, placed as on `ơ ư ȩ ą`. U+0342 and U+0345
  have none on Latin letters.
- Digits and the small letters and digits above and below the line (`ʰ̃ 1̅ ₙ̃`):
  `mark_anchors.on_signs`, marks at full size near the small letter's own ink; `ⁱ ʲ ᵢ`
  lose their dot (`.nodot`). The overline has an anchor of its own, `Over`, one
  height on letters, capitals and digits, and a narrower form on small signs.
- An accent after a hook (`ʃɪ̃ fɨ̈ ɗə̃ ʃĩ`): `scripts/mark_kerning.py`, called last
  by `mark_anchors.finish`, so at build time only too. The kern feature gets rules
  by hook, letter and mark (a pair cannot see a mark typed after its letter), an
  accented character its own pair; both leave `kern_clear.ACCENT_CLEAR`. In the
  uprights ʃ and ſ take a short hook there (`uni0283.short`, `longs.short`, made as
  f.short from the finished letter), f and ff theirs. The letters are those of a
  transcription (`kern_clear.TRANSCRIPTION`): with all of them the rules added
  a third to the font. `tests/test_mark_kerning.py`.
- Carets inside ligatures: `draft_ligatures.carets`, last on the Regular and in
  `style_write.write`, for a ligature that has none.
- Small caps: `scripts/smallcaps.py UFO` rebuilds aliases, accented small
  caps, specials, the small signs (`SIGNS`: & ? ! ¿ ¡, brackets, lining
  figures; the quotes stay full size; their lookup stands after the figure
  forms so onum, tnum, frac win), scaled kerning and the generated smcp/c2sc block in
  features.fea (between BEGIN/END markers; never hand-edit it). It never
  overwrites outlines. Drafts from `smallcaps_draft.py` carry lib key
  `org.myiadidot.smallcapDraft`; clear it once a glyph is reviewed. Other
  drafted glyphs (ẞ) carry `org.myiadidot.draft`. Small-cap height is
  1040 (lib `org.myiadidot.smallcapHeight`, chosen after
  comparing 960/1000/1040); small caps take the `.cap` accents at TopCap =
  height + 146. A capital before a small cap is kerned only where a style
  falls outside the references (CAP_SC_KERNING there, final values per
  style from `scripts/quality/capsc_pairs.py STYLE`). To redraft: `smallcaps_draft.py` then `smallcaps.py
  --drafts ... --redraft` (replaces only unreviewed drafts).
- New letters derived from existing ones (same shape, turned, mirrored, with a bar, slash or middle tilde merged in, the Ц tail added, enlarged to capital weight):
  recipes in `scripts/derive.py` (also their small caps, "ɔ.sc"); drafts
  carry `org.myiadidot.draft` and are reviewed in `drafts-review.pdf`.
  A script that redraws a glyph through `derive.draw_path` (a pathops
  merge drawn back) gets every node as a corner: the smooth flags are
  not carried. Put them back where the glyph had them and at the new
  joins whose handles are in line (`scripts/regular_ell.py`, 2026-12-03:
  ℓ's foot hook lost four and the Bold's emboldening, which keeps only
  flagged nodes smooth, turned them into a wobble). An `attach` recipe
  whose parts are scaled can break a short handle by rounding: such a
  character goes in `data_regular.ROUND_SMOOTHLY` (₾). A recipe placed by
  the Regular's numbers can miss a generated style's wider letters: the
  style's own recipe from a shared function with the numbers as
  arguments (`data_regular.lari`: bar weight, advance, join point), and
  the Italic builds it on its own letters only if the character is in
  `data_italic.NO_TRANSPLANT` (otherwise it slants the Regular's).
  The Vietnamese hook and horn, and circumflex + tone marks set side by
  side (ccmp lookup ccmpVietnameseToneMarks; composites.py uses them):
  `scripts/draft_vietnamese_marks.py`; IPA
  diacritics and symbols: `scripts/draft_ipa_marks.py`; arrows, geometric
  shapes, circled letters, and the guillemets as Didot chevrons
  (`--guillemets`): `scripts/draft_symbols.py`; ℓ 𝑙 ℮ ℵ ℶ, and
  𝔐 𝔓 𝔖 𝔭 from Libertinus Math (OFL, credited in OFL.txt and the
  copyright notice): `scripts/draft_letterlike.py`; ligatures ct st
  (dlig), f-ligatures fb fh fk ft (liga) and long-s ligatures (own liga
  lookups) and the short fs f.short ff.short (calt before a mark the
  hook meets; spacing.md): `scripts/draft_ligatures.py`. Hooks: `hook` (f top or ȷ tail
  scaled to the stem) and `curl` (an elliptical ring with a ball, at the
  stroke's own weight) in derive.py; a terminal ball given as None is
  sized as the drawn balls (derive.ball_for: 0.52 of the case's stem, at
  most 0.77 of the curl's radius; the Italic's curls over the top too,
  its tails off a stem keep half their stroke). The Bold Italic draws its
  curls over the top at its weight (data_bold_italic.py ITALIC_BOLD_RECIPES,
  CURL_CAP/CURL_LOW: wider curls, balls as large as leave the counter
  open; ƴ ends in a round cap touching both the curl's edges, ball
  "end", the ring cut between where it touches: a ball half the stroke
  stood a few units into the counter in a dent, 2026-10-29; ʋ is a short
  hook, 105 degrees, ending in a ball of 95 hanging from its outer edge:
  curling on, its ring closed the top on the left stem); rederive builds what follows on the letters it has made again
  (ƈ.sc from the new Ƈ). Shaping in this shell defaults to
  German (locale), which has no f-ligatures: pass `--language=en`.
- IPA (languagesystem latn IPPH, BCP 47 und-fonipa): locl takes a to
  a.ipa (an alias of a; in the italics the roman's two-storey a, sloped:
  data_italic.py ROMAN_GLYPHS) and the accented a's apart onto it, so a stays
  apart from ɑ. Without the tag ɑ is still another letter than the italic's
  own a: the Regular's, sloped (KEPT_SLOPED, 2026-12-26). ɣ is v's arms with
  an open loop, not γ (recipe_bands.latin_gamma), ɤ two horns with one
  (rams_horn); Ɣ Ɤ and the small caps keep the loop open (derive.open_loop,
  data_regular.OPEN_LOOPS; the small bold ones SOURCE_LOOPS). ɐ ᵃ æ θ are the roman's, sloped,
  in the italics (ROMAN_SIGNS).
- Ц ц Щ щ (2026-12-16): a spur under the right stem after Old Standard's
  (`scripts/tse_spur.py`, run once); Theano's swash kept as NAME.hist and
  NAME.sc.hist, reached through `hist` (lookup histCyrillicTail, after the
  small caps and the Bulgarian forms). The letters that copy ц's tail
  (Ң Қ Җ Ҳ Ҷ, their small caps, the Bulgarian ц щ) take the spur through
  derive.py's tail recipes; the Bulgarian ц щ also have .hist forms (band
  "xh": the swash). derive.py never touches a reviewed glyph: after a
  change to Ц ц's tail, delete those letters and derive them again. The
  italics' .hist forms are aliases of their plain letters.
- The construction manifest (`make construction [STYLE=Bold]`,
  `scripts/construction.py`, 2026-12-22): build/construction/STYLE.json says
  of each derived letter how it is made in that style: op, base and band as
  used (measured bands as numbers), the operations in order with their
  matrices, the route (built by its recipe, drawn, or why otherwise), and
  fingerprints of it and of the glyphs it was made with. The generators note it
  themselves (`scripts/construction_log.py`, off unless MYIA_CONSTRUCTION is
  set), in a scratch run that must come out as sources/ stands; the Regular's
  recipes are run again aside, `agrees` well under 1 meaning the saved letter
  is no longer what the recipe makes. `scripts/construction.py --check` tells
  a stale one; `scripts/quality/derived.py UFO --manifest JSON` checks the ink
  against the recipes as used, the bold styles' own too. A new op in derive.py
  built from its path helpers is noted by itself; one drawing with pens alone
  calls `construction_log.step`.
- Localized forms (locl): recipes in derive.py name them "б.loclSRB" (a
  character and its suffix; derive.variant/resolve), aliases of the plain
  letter where only the italic differs (data_italic.py ITALIC_RECIPES,
  ITALIC_LOCL, OS_LOCL: Old Standard's own), so all styles share one
  glyph set and features.fea. Cyrillic locl lookups stand after the small
  caps block (smcp sees the plain letters); Dutch's before ccmp (it adds
  a mark the dotless pass then handles). A new languagesystem must be
  added to every feature that lists its languages (test_lookups.py
  test_languages_keep_script_defaults); their groups: ALIKE in
  kern_groups.py, run after the styles have the glyphs (make generate,
  kern_groups.py, make generate).
- Livonian (languagesystem latn LIV, BCP 47 liv, 2026-12-18): default Ḑ/ḑ
  (U+1E10–U+1E11) use cedilla on d's bowl-bottom Cedilla anchor; lookup
  loclLivonian (before small caps, after loclss01RomanianVariantForms) maps
  Ḑ/ḑ to unencoded comma-below composites uni1E10.loclLIV/uni1E11.loclLIV
  (on Bottom, matching ḍ/ļ/ņ/ț) and Ţ/ţ to uni021A/uni021B. smallcaps.py
  maps the .loclLIV pair to uni1E11.loclLIV.sc; make_bold.py resets all
  three onto their base's final width and Bottom anchor after respace.
- Inherited accents resized at the same weight (the Latin breve):
  `scripts/adjust_accents.py` (idempotent; then `composites.py
  --stack-anchors --rebuild-stacked`).
