# Spacing, kerning, figures

Moved from CLAUDE.md (its ground rules apply).

- Spacing: the Regular's letters were tightened once by `scripts/respace.py`
  (20 a side, Greek lowercase 10, of which 8 were given back after measuring
  Greek pairs; recorded in lib `org.myiadidot.respaced`, a second run
  refuses). Greek spacing and kerning are measured against Greek references
  (GFS Didot, EB Garamond, Libertinus, Charis), calibrated by each style's
  own Latin: `scripts/quality/greek_pairs.py STYLE`; the italics' Greek
  cuts are ITALIC_CUT_GREEK (data_italic.py) and BOLD_ITALIC_CUT_GREEK
  (data_bold_italic.py), their Greek pairs in ITALIC_KERNING, BOLD_KERNING and
  ITALIC_BOLD_KERNING. Cyrillic likewise (`greek_pairs.py STYLE --script
  cyrillic`, against Old Standard, EB Garamond, Libertinus, Charis); the
  Regular's pairs made for the upright д л ѵ are dropped in the italics
  (ITALIC_UNKERNED). Accented letters share their base letter's
  kerning groups, letters shaped like another its groups (ALIKE): both by
  `scripts/kern_groups.py` on the Regular. Where the group's kerning
  would bring the accent too near in any style (Yì, fï, ΤἈ) the letter
  joins guarded (lib `org.myiadidot.kernGuarded`): kern_clear.py gives
  it, per style, exceptions as tight as 40 units of white allow (looser
  than unkerned where even that is too near: the italics' ĽV); then
  kern_clear.py, smallcaps.py. Gaps: `scripts/quality/kern_coverage.py UFO`.
  Reviewed collisions (ą į ų before j, the Bold Italic's AY) are
  loosened to CLEAR units of white by `scripts/kern_clear.py` (PAIRS),
  per style: the generators undo the source's (lib
  `org.myiadidot.kernCleared`) and find their own. Pairs for PAIRS are
  found by `scripts/quality/collisions.py` (`make collisions`): every
  letter and figure beside the closing and opening signs, superiors and
  case forms, kerned or not, by kern_clear's own measure; what is left is
  listed in `tests/data/collisions*.txt` (docs/claude/collisions.md).
  Besides PAIRS, kern_clear.entries() takes every sign beside every
  letter and figure, glyph by glyph so one member's overhang does not
  loosen its group: the opening signs ( [ { „ “ ‘ ¡ ¿ before one, the
  closing ? ! ) ] } ’ ” “ * : ; after one, the case forms beside the
  capitals. A sign keeps more white than CLEAR (kern_clear.clearance,
  chosen on running text 2026-11-13): OPEN_CLEAR 100 after an opening
  sign, MARK_CLEAR 60 before ! ?, CLOSE_CLEAR 40 before the other
  closers, SUPERIOR_CLEAR 60 before a superior figure (a note's number;
  proofs/2026-11/superior-clearance-text-2026-11-13.pdf); ª º after a letter and
  letters against letters keep CLEAR (20). Every capital before an
  ascender letter of its script (kern_clear.ascender_entries: U b, N l,
  Ü h, Н б, Η β; the ascenders by their base letter, so ľ ḷ count and
  ĭ î do not) keeps ASCENDER_CLEAR (60) units of white measured every way
  on the inks above the x-height (Ink.white_above): the top serifs meet
  on a diagonal, b's just above U's, where the measure across has no row
  in common, and foot serifs are left to the spacing (A n as A b). Found
  as Üb on the pangram page (2026-11-13): the italics' serifs met (1-3
  units), the Bold's U b had 28; the value was chosen on running text
  (proofs/2026-11/ascender-clearance-2026-11-13.pdf). Every capital before a
  lowercase letter of its script with a mark or dot above that is no
  ascender (kern_clear.accent_entries: N ǐ, H ȉ, Γ ῖ, Υ ϊ, Ѵ ї) keeps
  ACCENT_CLEAR (40, GUARD's white) by the same measure: a wide mark on a
  narrow i reaches over the capital's serif (the Bold's U ǐ met, Charis
  and Libertinus keep 90-130 there; proofs/2026-11/accent-clearance-2026-11-13.pdf,
  candidates 20/40/60; 40 chosen by the designer 2026-11-14). f before
  a letter whose mark or ascender its hook meets (fî fǐ fä fľ, and fl
  with liga off) is f.short, ff ff.short (calt, caltShortF after the
  ligatures; drawn by draft_ligatures.short_hook: the hook x0.6 about the
  stem's top; the italics' are their f and ff), its class every Latin
  lowercase letter kern_clear.short_f_letters finds within ACCENT_CLEAR
  of f in the Regular or the Bold (tests/test_f_short.py); where a wide
  mark still reaches back over its stem (ǐ ĭ ȉ ǰ) the short f keeps
  ACCENT_CLEAR the same way (short_f_entries; f.short ȉ +146), but not
  before an ascender: the italics' short f is their f, its hook over the
  ascender beside it, and German sets f h, f b unligated (kerned apart,
  the italic Kaufhaus opened 140 units). Its glyph entries take the place of a group
  guard that one member's mark had forced (Ɐ before all of i's group for
  ĭ, U before ẫ for Ư's horn). An entry in two families is measured by
  each in turn, the second from the first's value (Ƙ l: PAIRS, then the
  ascenders). A
  guarded member that a group entry decides gets its own exception where
  the group's value leaves it touching (the Bold's (ɉ, ąɉ). The italics'
  [j (j {j are looser by hand besides (data_italic.ITALIC_KERNING +60). make_bold.py adds the Bold's own cut, make_italic.py
  undoes the Regular's in memory (it is tuned on the old spacing) and
  applies the Italic's; derive.py too builds on the uncut spacing and cuts
  again. It leaves kerning alone. The Bold's figures have a cut of their
  own (data_bold.py BOLD_FIGURE_CUT), then share their mean width
  (tabular_figures; the figure space and dash too). The Italic's letters are made at Old
  Standard's weight and their thick strokes made heavier at the end
  (data_italic.py WEIGHT, make_italic.weight_thick):
  recipe widths are for the weight before that; derived letters that keep
  their whole base are then made of the weighted base (make_bold's
  follow_bases, as in the Bold). Emboldening (derive.embolden)
  keeps smooth nodes smooth and fits the handles; derive.rezone puts flat
  edges it moved back on the zones. The figures are proportional by
  default, lining and old-style alike (2026-11-14, as GFS Didot, Bodoni
  Moda and Libre Bodoni; Charis, Libertinus, EB Garamond and Old Standard
  default to tabular): `scripts/space_figures.py`, run by
  make_bold.py/make_italic.py and on the Regular (check-regular), fits each
  by its shapes: the old-style ones each side as n and o, the lining ones
  each side the 0's optical space plus its own amount
  (`data_regular.FIGURE_SIDES`, 2026-11-14 on
  `proofs/2026-11/figures-sides-2026-11-14.pdf`: equal sides set the figures 0.2
  H-gaps tighter than seven references and the open sides, 4's left and
  the 7, too close; each side to the references' median), with a floor
  (across the foot serifs' band the ink keeps I's mean side, `FOOT`). The
  italics have tables of their own (`data_italic.ITALIC_FIGURE_SIDES`,
  `data_bold_italic.BOLD_ITALIC_FIGURE_SIDES`, 2026-11-14 on
  `proofs/2026-11/figures-italics-2026-11-14.pdf`): each side over the H's on that
  side, no foot floor, fitted by `figure_pairs.py`'s absolute fit (pair
  gaps over the cap height, figures beside H O n o too). Judged upright
  the italic letters stand left in their advance; over the 0's the
  figures stood about 95 units right of them (0 o and 1 H tight, H 1
  loose), which figure-figure pairs cannot show. Over H H the Bold
  Italic's figures looked tight only because its capitals are loose (H H
  0.32 of the cap height, references 0.22-0.25). Figure kerns, in the
  Regular (the Bold by KX, the italics by their rule): 5 before 1 7 2,
  7 before 1 3, 7 and 2 before . , (what the sides leave, against the
  other figures before the period). Makes the tabular `.tf` forms (components, centred in the
  0's width) that tnum gives, and the lnum/pnum/tnum/zero block; make_bold's
  `tabular_figures` sets the figure space and dash to the 0's width. Capital spacing (cpsp): `scripts/cpsp.py` on
  the Regular. Case-sensitive punctuation (case, `.case` glyphs):
  `scripts/case_forms.py`, run by make_bold.py/make_italic.py on what they
  make. Per-style spacing tweaks: data_bold.py BOLD_SIDEBEARINGS,
  data_italic.py ITALIC_SIDEBEARINGS and ITALIC_KERNING; one-off sidebearing
  changes with respace.sidebearings() (it carries composites along).

## The letters' sides (2026-12-23)

`LOWER_SIDES` (data_regular.py), `BOLD_LOWER_SIDES`, `ITALIC_LOWER_SIDES`,
`BOLD_ITALIC_LOWER_SIDES`: units
added left and right by letter a-z, each style its own (the Bold's are not on top
of the Regular's; the Bold Italic's lowercase since the pairs' step below). `respace.side_table` finds the Latin
letters whose side is shaped as one of these (ł as l, ɔ on the left as c on the
right); letters it misses (æ œ) are named in the tables. Composites follow; Greek
and small caps do not.

**The recipes, the drawn glyphs' places and the finishing passes know the letters
without them.** `respace.undo` and `sides_off` take them off (lib
`org.myiadidot.sides`), `sides_on` / `sides_again` put them on: derive.main at
its end, the generators before kern_clear, style_write.write around finalize.
So an x-coordinate for a recipe or pass is read after `sides_off`, and a changed
value goes into the table, never into the UFO. A drawn glyph moved by hand keeps
its place less the table's. `italic_kerning` compares both fonts without them.
Test: tests/test_lower_sides.py.

**The capitals** are in the same tables by A-Z, matched by shape
up to the cap height in all three scripts, since Η Н are made of H and Π И stand
beside them. П Ш Џ keep their right side: it stood 20 nearer than H's already
(the uprights). A letter of the same shape that side_table does not see is named in the
table (К Қ Б of the italics, Ø Œ Θ Э of the Bold Italic), a ligature by
glyph name (T_h, Q_u): list what each capital gained
before generating. A small cap takes its capital pair's kerning scaled, so a capital
pair opened for the new sides opens the small one too, which has not moved: pinned in
`smallcaps.SMALLCAP_KERNING` (ҳ ƙ before h).
Ĳ, the capital digraphs and Ⅰ-Ⅿ (`respace.ROWS`) move each letter by what those
before it gained; in Ή Ἰ and their kind the sign keeps its place and the right side is
the letter's. **When all of a style's capital pairs are off one way, look at
`H H` first**: the share is told over it, and the Bold's wide `H H` made every
kerned pair read tight. How near the straight ones may come is set by the serifs
(`Built.ink_distance("HH")`), not by the white. The share reads T O, D T, L O tight
by T's and L's long arm serifs; their nearest ink is the references'. A rare
member's fault (Ʌ c, Ɔ A, Ʋ c) is never mended through its group's key.

**The frequent pairs** (later on 2026-12-23) were again mostly one side of a letter:
fit the sides first (`n` kept, it is the rhythm), weighted by how often each pair
occurs, then kern what is left. The share is told over `n n`: where that is open (the
Italic) `en nd nt` read tight though their white is in the references' range; look at
the white in thousandths of the em too. Cyrillic а х у к follow the Latin letters: run
the Cyrillic pairs before generating. A kern of the Italic reaches the Bold Italic
scaled: None in `ITALIC_BOLD_KERNING` where not wanted (n t, u s). Small capitals of
the IPA (ɪ ɴ ʜ) match `f`'s left side by chance: (0, 0) in the Bold Italic's table.

## The signs' sides (2026-12-25)

The stops and dashes of the bolds and the italics have entries by glyph name in
the LOWER_SIDES tables, not in the SIDEBEARINGS ones: those are applied after
`italic_kerning`, which computes a pair from its unkerned white and would take a
sidebearing back in every kerned pair. A form with a component at a height
(`endash.case`) needs its own entry; an alias (`uni2010`) follows. Values from
`scripts/quality/spacing_audit.py`; pairs a side sets too tight are kerned back in
the style's kerning table (no more than about 90: a PDF reader takes a larger kern
for a space). The tabular figures are narrower than the 0 by
`ITALIC_TABULAR_NARROWER` and `BOLD_ITALIC_TABULAR_NARROWER`
(`space_figures.tabular_width`).

When a sign's side moves (learned 2026-12-25: `W, Y, v, y,` in the Bold came out too
tight, found by the tests only after a whole generate run):

- Check every group kerned with the sign again: the old kern was fitted to the old
  side, and the two add up.
- Before the long `make generate`, run the strict tests on trial UFOs
  (`MYIA_SOURCES=build/trial`, the four styles; a folder outside the repository fails):
  `tests/test_latin_pairs.py`, `test_collisions.py`, `test_kerning_groups.py` (pairs,
  the low quotes standing as the comma, a member tighter than its group).
- A finding on one member of a kerning group counts for the group (`y...` for `y,`).
- Kern the sign that moved, not its group, where the group has members that stay: the
  colon's holds the Greek raised dot.
- A pair added to BOLD_KERNING is no longer computed for the Bold Italic, which then has the
  Italic's scaled value: give it one in ITALIC_BOLD_KERNING.

- test_latin_pairs judges a rare pair only once it is kerned: `{ɬ`, tight all along, failed
  when it got its first kern.
- With the brackets and quotes (the bolds, the same day): a base pair kerned back (`“a`)
  wants its accented group too (`“à`), and `L’` failed test_latin_pairs though the audit
  passed it. A trial UFO made with `sides_on` on a finished font matches the ligatures' sides
  otherwise than the generators do: give only the changed entries.
- A kind outside the range of two references only: look first at how those two set
  Latin there (Greek beside the slash in the italics read loose; it is as ours and
  theirs are in Latin).

`spacing_audit.py` does not replace them. It looks for whole kinds that are off and is
lenient with a single pair: outside only where white and share agree, and over more
references than the pair test (Old Standard too), whose rhythm is another as well.

## Quotes and hyphens beside capitals (2026-12-22)

A hyphen or a quote faces a capital in too few rows for the share below,
and the collision sweep finds only signs too near: `T-`, `-T` (all styles)
and the italics' `A”` stood looser than every reference, unseen.
`scripts/quality/sign_pairs.py STYLE OTF` measures them (the white between
the two inks' extremes, less that of H beside the sign);
`test_quotes_and_hyphens` holds them in the references' range. Cyrillic
А is kerned as Latin A inside quotes. The
hyphens have groups (public.kern1/2.hyphen: hyphen, U+2010, U+2011). The
values are the references' median, the two uprights together and the two
italics together (the Regular's scaled into the Bold; ITALIC_KERNING, its
hyphens after a capital scaled into the Bold Italic; ITALIC_BOLD_KERNING for the rest,
which italic_kerning computes anew); `-T` `-V` `-W` moved off it to where the share is in range too:
tighter in the Regular, looser in the Italic. Not kerned: dashes and `T:` (the references are divided).

Greek and Cyrillic capitals beside a hyphen: most references leave them
unkerned, so `Т-` stood looser than `T-`, the same shape. They take their
Latin twin's values in each style (Т Τ as T, У Ў Υ as Y, Ѵ as V), and
sign_pairs allows a letter its twin's range too (TWINS). Г Γ have no twin:
brought into the range in the italics, plain in the uprights. Ъ Ћ Ђ, in Т's
group, have an exception of 0 before them; the other letters are plain.

Every other capital of the three scripts is measured too since 2026-12-23,
held to 10 thousandths of the em (MORE_MARGIN) where T V W Y are held to 5;
look-alikes share their Latin twin's range (TWINS). What stood outside is
just inside the range (form A of
`proofs/2026-12/capitals-hyphen-trial-2026-12-23.pdf`; the median set the
italics too tight). The values are by letter in each style's kerning table,
`beside_hyphen({"-S": -23})`, expanded by `scripts/hyphen_pairs.py`; a later
entry of the same table overrides them. The Bold Italic has 0 where the
Italic's scaled value is not wanted. The measure takes the inks' extremes, so
a tail or foot below the hyphen (Є- -Э -Д -Δ) reads as tight: LOW leaves
those out.

The case hyphens (`hyphen.case`, `uni2010.case`, `uni2011.case`, 2026-12-25)
are in the hyphen's kerning groups (the Regular's groups.plist), so they are
kerned as it is; sign_pairs.py measures every hyphen pair again with case
on ("T- case"). Of the references only Libertinus has a case hyphen, and it
kerns it as its plain one. By the nearest white row by row, the raised
hyphen meets the letters where they are widest: P's bowl, Є Э Ч, the
italics' rounds (their case hyphen is moved right for the slant) come
nearer, all within what the plain hyphen's accepted pairs leave (the
italics' -J and Z- at a fifth of H's white). The one exception: before Υ in
the italics it meets the curl the plain one passes under, and is unkerned
there (`beside_case_hyphen` in hyphen_pairs.py).

## Letters of a transcription kept apart (2026-12-22)

The hooks and tails that overhang their advance (data_regular.SPACING) ran
into the next letter: ʈʂ ɳj ʝj, and in the italics y f, g f, q f.
kern_clear's family "transcription" takes every two letters of
TRANSCRIPTION (the plain ones and the IPA's), except after f, and keeps
CLEAR between them; `test_transcription_letters_clear` holds it.

## The italics' Latin kerning (TODO.md F2 / phase 3)

State 2026-11-12: in the generators. make_italic.py and make_bold.py (the
Bold Italic, against the Bold) call `italic_kerning.apply` on the finished
outlines, just before kern_clear; the hand tables go over it. The measure,
rule and prototype: `scripts/italic_kerning.py`, tests/test_italic_kerning.py;
the values approved on `proofs/2026-11/italic-kerning-2026-11-11.pdf`
(`scripts/italic_kerning_sheet.py`; `--before REV` sets an italic at a
revision beside the one in sources/) with nothing tightened past the
upright and one wish, K y (below). The pairs left outside the reference
italics' range are held by tests/test_latin_pairs.py
(tests/data/latin-pairs-Italic.txt, -BoldItalic.txt; only shrink).

**The rule.** An upright pair's kerning says how much white that pair is to
have against the style's plain rhythm; the italic of the same weight
(Italic from Regular, Bold Italic from Bold) gets the kerning that gives
its own shapes the same share of its own rhythm.

- White of a pair: the mean white between the two inks over the rows where
  they face each other (from the higher of their lowest points to the
  lower of their highest), each row counted no further than 0.2 x-heights
  past the pair's near white. The near white is the row at the 20 %
  quantile, not the nearest row: an exit or entry hairline counts by the
  rows it fills, an overhang (f's top, T's bar) by the rows where it faces
  ink. Row distances are the same sloped or upright, so nothing is
  deslanted.
- Rhythm: the same white of n n, H H, H n or n H, by the two letters' case
  (figures and punctuation stand with the capitals).
- Italic value = share x the italic's rhythm - the italic's unkerned white,
  where share = (upright white + upright kerning) / upright rhythm.
- Three limits. No tighter than the upright's value (TIGHTEN = 0). The
  inks no nearer than the upright's pair has them, or than the italic's own
  rhythm has them where that is less. A kerning keeps its sign or goes.
- Group pairs are measured on the group's name-giving glyph; the accented
  members are kern_clear's (guard) afterwards, as now.

**Why no tightening.** The rule alone would close what the slope opens at
the baseline after V Y P F T (V, from -320 to -467, P a from -72 to -178).
The reference italics do not: pairs outside the range of five of them
(Bodoni Moda, Libre Bodoni, EB Garamond, Libertinus, Charis; share as
above, kerning on), of about 215 measured, Italic / Bold Italic: today
81 / 59, all of them too tight; rule with full tightening 60 / 41; half
45 / 33; none 40 / 29. In Bodoni Moda, Libertinus and Charis a pair's share
in the italic is the roman's or a little more (A V 1.39 / 1.48, 1.23 /
1.19, 1.75 / 1.79), which is the rule's premise; Myia's Italic today has
A V at 0.90 against the Regular's 1.19, A T 0.93 / 1.20, A v 0.78 / 1.11.

**What it changes** (build/quality/italic-kerning-STYLE.tsv; `--refs` adds
the references' range). Of 218 Latin pairs in the Italic 132 change by 8
units or more, all looser: the capital A's pairs most (A V -284 to -124,
A Y -295 to -117, A T -180 to -37, A’ -272 to -145), L T L V L Y, the
rounds and P before V Y (O Y -152 to -95, P Y -112 to -14), R and B before
V Y, T before a c (-80 to -46, -108 to -77), and
41 pairs go altogether, mostly lowercase diagonals and k, whose italic
forms are other letters (A v, a y, k c, v e, y and v before comma, b x).
The Bold Italic alike (141 of 229).

**What stays a hand exception** (ITALIC_KERNING, ITALIC_BOLD_KERNING,
applied after the computed values):

| entries | why the rule does not give them |
|---|---|
| Greek, Cyrillic pairs | not computed: measured against their own references per style (greek_pairs.py), with tests that hold them |
| f before i u m p r (-60, Italic) | no pair in the Regular; the italic f's own overhang |
| ƴ before a c e (-120) | tighter than the upright's -40, which TIGHTEN refuses; its hook sets its right side |
| ſ ſſ before c e g q (-80, Bold Italic) | tighter than the Bold's -62; from a proof (2026-11-05) |
| u t, w a, g h, g a, i f, G r, a f, a y, v a, u f, R e (positive), f r, f t (Bold Italic) | no pair in the Bold, or a sign the rule does not turn (a y, v a: it gives 0); phase 3's re-proof decides each |
| small caps (B.sc O.sc ...) | not computed; smallcaps.py |
| K before y, slightly tighter (the review of 2026-11-11, on "Kyoto"; -30 in ITALIC_KERNING since 2026-11-12, the Bold Italic's -31 by KX, to be confirmed on the sheet) | unkerned in all four styles, and the rule would not kern the italics even if the Regular did: the upright K y is the looser one (share 1.69 and 1.75 against the italics' 1.34; the reference italics 1.36-1.98), so a Regular pair goes by its sign. A hand value for both italics, about -30 to start from (the inks are 321 and 333 apart), set on a sheet with K v and K w, which leave the same white |

Deleted when the rule went in (2026-11-12), as it makes them needless: a
before v (-44, the rule -19), v y before c (-10, the rule 0), and
ITALIC_UNKERNED's t t and t f (the rule drops them by sign).

Not carried into the Bold Italic, as today: the Bold's own exceptions
(BOLD_KERNING's Latin: n t, a t, a s, a u, k t, z t, f s, S m, t r, a g,
x t), made for the upright bold shapes. The prototype's table lists them
with a value; the generator is to leave them out.

**In the generators** (2026-11-12). make_italic.py: after
`install_italic_i`, the computed values over the Regular's (opened as saved,
not the respace-undone copy the run reads its offsets from), then
ITALIC_KERNING, ITALIC_UNKERNED, kern_clear. make_bold.py for the Bold
Italic: the Italic's kerning scaled by KX as before, then at the same point
the values computed against the Bold beside the Italic it reads
(`sources/MyiaDidot-Bold.ufo`; check_reproducible.py's snapshot), leaving
out BOLD_KERNING's keys, then ITALIC_BOLD_KERNING (moved there from after
the scaling), kern_clear. So the Bold must be generated before the Bold
Italic, as `make generate` does. Greek, Cyrillic and small-cap pairs keep
their path; the small caps follow the capitals' new values (smallcaps.py).
Pairs the rule does not compute (no rows) keep the Italic's, scaled.
A pair the rule sets plain stays in the kerning at 0, and kern_clear's
guard holds the guarded letters clear under a 0 as under a negative value:
removed, the guard went with it, and the accented members its group pair
had held met their neighbours (ᵬ's tilde 10-14 units into v w y, the Bold
Italic's ổ 48 into ǰ, ồ ǰ and ᵬ ϳ within 8-18; found in the shaping
report, 2026-11-12). Held by a test on the result, not by the step
remembering (collisions.md, "The guard's result held by a test",
specified 2026-11-16): the source style's kerned group pairs with
guarded members stay keys, and the guard's white is measured again at
the end. Where no group pair was ever kerned the guard does not reach,
and phase 1's sweep (signs only) does not either: those pairs are found
by family (the same section, point 2).

**Open.** The quantile and the depth are set by reasoning and by the
count above, not tuned. Pairs that do not face each other (’ before s)
are not measured; there are none among today's Latin pairs. Unkerned
upright pairs are never kerned by the rule, though the italic may need
them (phase 2 gives the Regular its missing pairs first).

## One measure for Latin kerning, upright and italic (2026-11-15)

Decided on Fable from the two measures' construction and checked the
same day by `scripts/quality/pair_measures.py` (the gap with one of its
choices at a time replaced by the share's, all four styles:
build/quality/pair-measures-STYLE.md; "Confirmed" below, which corrects
two of the table's first attributions). The question was open-for-fable.md's "Two pair
measures, no rule which one decides" (phase 2, 2026-11-13) and the Bold
Italic's f r of 2026-11-14.

**The share decides, in all four styles.** A Latin pair is judged by
`italic_kerning`'s share: the pair's white as set (kerning on) over the
plain rhythm of its two cases, Myia's against the reference fonts' for
the same pair (`Built.share`, `outside`). It is the measure the italics'
kerning is computed from and tests/test_latin_pairs.py holds; an upright
pair set by another yardstick would hand the italics a share that
yardstick never looked at. pairs.py's gap is no second judge: it stays
for what it is good at, finding the pairs (below).

**Why the two disagree**: four differences of construction. Which
family goes with which is the run's finding, not the first reading's
(R v w y had been laid to "over", T's pairs to "rows").

| | gap (quality/pairs.py) | share (italic_kerning.py) | what the gap's choice does |
|---|---|---|---|
| over | n n, for every pair | the cases' own rhythm: n n, H H, H n, n H | a capital's pair is told against lowercase spacing. It matters only where a style's capitals stand wider against its lowercase than the references' do: the Bold's H H (a fifth over the references' median and past their highest; the Regular's H n and H H lie within 3 % of the median, the italics' inside the range). Switched alone it settles the Bold's R O, R Q and A" and nothing else |
| rows | baseline to x-height, always | where the two inks face each other, from the higher foot to the lower head | a quote is not seen at all, or by its tail (A“ A" L“ “A: no gap to give). For letters and figures the rows change little by themselves (R v, R O, T u, 7. within a few per cent of the gap as it was) |
| near white | the nearest single row | the row at the 20 % quantile | one row of a serif's or a hairline's tip sets the depth all other rows are cut at; the eye reads the tip by the rows it fills. The largest part of the disagreement: T before lowercase (the foot serif's tip: the gap reads half the references' white, the quantile puts T u p z m n r inside or within 7 % of the range), the Bold's R v w y (R's leg: a fifth too loose by the gap, inside by the quantile), f r in the Bold Italic (f's bar) |
| verdict | 0.15 n-gaps past the references' range, of four fonts or more | past the range of three or more that set the pair | the Bold's 7. is outside only by the gap's own references and margin; on the share's five it is inside by either measure |

So for a sign the gap measures another thing or nothing; for letters
the two differ mostly in the near white, and there the quantile is the
one reasoned for (the italics' rule, above).

**Confirmed** (2026-11-15, the fonts built that day): on R v w y, W v w,
R O Q, 7. 1., A“ A", T u p z m n r (uprights) and f r, R v, W v, R O, T u
(italics), wherever the gap and the share give different verdicts
against the same five references, one switch alone brings the gap to the
share's: the near white for T's pairs, the Bold's R v w y and the
italics' f r and T u; "over" for the Bold's R O, R Q, A" and the Italic's
R O; for A“ only the rows give a number at all. The Regular's T p z m n
r keep 1 to 7 % past the range after the near white's switch where the
share has them inside: the other two choices together. In the Regular as
it stands the two measures agree on R v w y, W v w, R O Q, 7. and 1.
(inside by both): the disagreement of 2026-11-13 there was the gap
against its references' median and its own set of fonts, and phase 2's
pairs have been set since. Both measures call R v too tight in the two
italics (10 to 25 % under the range).

**f r in the Bold Italic** (-95, a hand exception: no pair in the Bold)
goes by the share like every pair in tests/data/latin-pairs-BoldItalic.txt:
inside the reference italics' range it is done; outside, it is set to
the range's nearer edge on the next sheet. The gap's verdict on it is
dropped either way. Measured 2026-11-15: its share is 1.10 against the
references' 1.23 to 1.50, a tenth too tight (the gap had it loose): for
the next sheet.

**Setting a pair** (phase 2's open pairs, on Sonnet):

1. The list: the upright's kerned pairs (`latin_pairs`) and pairs.py's
   300 most frequent of the corpus, and the phase's requested ones: the
   gap script's job is the list, kerned or not.
2. Each pair's share in Myia and in the five references of the style
   (Bodoni Moda, Libre Bodoni, EB Garamond, Libertinus, Charis: the same
   five as the italics').
3. First **spacing or pair** (next paragraph), then the pairs left.
4. A pair is changed when it lies outside the range of the references
   that set it (three at least) **and** Libertinus and Charis both lie on
   the range's side of Myia (the reference-font rule). Inside the range
   nothing is set, whatever a sheet of numbers suggests: that is the
   eye's, on a proof.
5. The value: the range's nearer edge, as kerning = edge x Myia's rhythm
   - Myia's unkerned white; under 8 units (`DROP`) no pair. Never
   nearer than kern_clear's `GUARD`.
6. In the Regular only (the Bold by KX, the italics by the rule), as an
   absolute value per group key; before writing, no two pairs of the
   round on one key; an accented right group (kern2.agrave ...) gets its
   base pair's change and is never left tighter than the base.
7. A sheet of words per family in four styles, `make regress` and `make
   diffenator` read, then tests/data/latin-pairs-*.txt: lines that fall
   away deleted. For the uprights the lists do not exist yet (below).

**Spacing or pair.** Before any pair of a letter is set: that letter's
`off` (the share past the range, signed) over all its partners of one
case on one side, kerned or not. If two thirds of them, six at least,
are off the same way, it is the letter's side bearing: the median `off`
x the rhythm is the change, made in the Regular's side bearing (the
master; this file's first sections for what follows
in the generated styles), on a sheet for the designer, since a side
bearing moves every line of text. The pairs are measured again after
it. Known from phase 2: ' and ” before the stem capitals, G before the
lowercase. A letter with fewer partners off is pairs.

**What the share does not see**, and what is used there:

- Fewer than 8 facing rows (`MIN_ROWS`: a quote before a round
  lowercase, ’ s; 41 of phase 2's pairs): no share. There the measure is
  the nearest ink every way (kern_clear's `Ink`, the collision sweep's
  measure) over the same of the cases' rhythm, against the references:
  a clearance, used only where the share is None, never beside it.
- White deeper than 0.2 x-heights past the near white (W's open side
  before o: the nearest ink said "in range" where the eye said "too
  big"): cut off by `DEPTH`, by design. Such a pair is the eye's:
  candidates on a sheet, the chosen value a hand entry with its date
  (W c a u, 2026-11-14), and it stays out of the reference lists.
- Greek, Cyrillic and small caps: their own tools, as before.

**Built (2026-12-11):**

- `quality/pairs.py`: its list kept (plus `--corpus` for Astra's 15-language UD
  corpus), the gap replaced by `Built.share` with the verdict of step 4, `off`
  and suggested kerning printed; for pairs without a share, `Built.clearance`.
  `make pairs` and `pair_summary.py` read the new measure.
- Per-letter "spacing or pair" table in `quality/pairs.py` (letter, side, case
  of the partners, how many measured, how many off each way, median `off`,
  suggested sidebearing delta when `>= 6` and `>= 2/3` off the same way).
- `tests/data/latin-pairs.txt` (Regular) and `latin-pairs-Bold.txt` (alongside
  `-Italic.txt` and `-BoldItalic.txt`), and `test_latin_pairs` over all four
  styles, widened with `alike_outliers` (`> 0.05` off their group model).
- `scripts/quality/corpus_audit.py`: connects Astra's 15-language UD corpus
  inventories (`MyiaDidot-shapes/build/kerning-corpus/inventories/`) to
  `Built.share` / `Built.clearance`, ranking pairs by per-language occurrence
  share × optical deviation (`impact`).
- (Done 2026-11-15: the confirmations, `scripts/quality/pair_measures.py
  STYLE [--pairs "Rv Tu ..."]`; run it again on a family before setting
  it, since it reads the built fonts.)

## Kerning groups: who sets a key, who is measured, what follows (2026-11-15)

Decided on Fable for the entries of `docs/claude/open-for-fable.md` that
had no answer (phase 2's last three, Üb's "two conventions", "what else
to sweep" and "cross-script groups"). Read from kern_clear.py,
kern_groups.py and the four UFOs' groups and kerning; nothing in
sources/ changed, the tools named at the end do not exist.

**What a group claims.** A kerning group says: on this side these
letters are one shape. Its name-giving glyph is the model
(`italic_kerning.representative`); 53 of the Regular's groups are Latin,
and they are by side, not by base letter (o p ơ in b's right-side group,
d e o in c's left-side one, n in i's).

1. **A key's value comes from its model alone.** Whoever sets, computes
   or measures a pair of group keys does it on the two name-giving
   glyphs: a hand value, the italics' rule, kern_clear's families, the
   share in a test. No member's overhang, mark or horn moves the group's
   value.
2. **A member that needs more white gets an exception**, glyph against
   the other key, never the reverse: an exception only loosens. A member
   that would want it *tighter* than its group is not that shape (4).
3. **Which convention a new kern_clear family takes** follows from 1
   and 2, by one question: does the group's model show the feature the
   family measures?
   - Yes, and most members with it (a capital's top serif before an
     ascender, a capital before a marked lowercase): the entry is the
     group key, measured on the model; a member that needs more gets its
     exception from the group's new value (`clear()`'s `above` branch:
     the italics' Ĳ in J's group).
   - No: the feature is what single members add to the model (a mark, a
     horn, an overhang beside a sign), or the other side's group holds
     letters without it (d's left-side group holds c e o, so an
     ascender is entered as itself): glyph by glyph, added only where
     that glyph needs it, the group's pair untouched (`entries()`,
     `short_f_entries`).
   - A guarded letter is in no model and loosens no group: it has its
     exceptions (`guard`), and where a family's group value still leaves
     it touching, one more (`clear()`'s last loop).
   The three conventions the code has are these three cases; a fourth
   is not wanted. An entry in two families is measured by each in turn,
   the second from the first's value, as now.
4. **Alike is measured, not only listed.** A member's side distance from
   its model: its unkerned white beside the rhythm's letter (n for
   lowercase, H for capitals; `italic_kerning.white`) less the model's,
   over the rhythm. In the Regular 18 members of 10 groups lie more
   than 0.05 off: Ʌ Ɐ (as A and V, both sides), Ɓ, Ľ, Ɔ, Ʋ, ɞ, the
   middle dot in the colon's group, and W Ŵ Ẁ Ẃ Ẅ Ẉ Ẇ Ⱳ on the left side
   in V's group (0.06 nearer). Such a member's pairs are measured in
   their own right wherever the group's are (tests/test_latin_pairs.py:
   the group's pairs with the member in the model's place); within 0.05
   the model stands for it. A member the share then puts outside the
   references where its model is inside leaves the group on that side
   (as W left V's on the right, 2026-11-13) or keeps it with exceptions
   if they are few; that is a choice on a sheet.
   **When the measured set grows**, old faults appear as new. "Lists
   only shrink" holds between two widenings of a measure, not across
   one: the widening is a baseline change of its own commit, every new
   line entered with "measured since DATE" and the report's digest, and
   nothing else changed in that commit.
5. **An accented group follows its base group.** Two right-side groups
   exist for letters whose mark reaches left of the base (à's, with á â
   ..., beside a's; è's, with ò ô ć ..., beside c's). The invariant, in
   every style: for each left key, the accented group's pair is **never
   tighter than the base group's**; a mark draws no letter nearer. A
   change to the base pair is made to the accented pair by the same
   amount, then the invariant applied. Broken today, each for the next
   kerning sheet (set to the base's value):
   Regular and Bold v è, y è (-80 against -50, -83 against -52: v ò
   stands 30 units nearer than v o); Italic T à (-76 against -46), A è
   (-37, -33); Bold Italic T à (-79 against 0), T è (-65, -33), A è
   (-11, -9). The italics' are the rule's: it computes the accented
   key's pair on à and è, whose marks fill rows the base has not, and
   the base's value is not its floor. The floor belongs in
   `italic_kerning.compute` (shared machinery, one family of pairs:
   after the designer has seen T à beside T a).
6. **Setting pairs** (step 6 of "Setting a pair" above, as a tool): a
   round of changes is a table of (left glyph, right glyph, absolute
   value). Each is resolved to its keys; two lines on one key pair with
   different values refuse the whole round (W o, W e, W c on c's group:
   three increments had made -192 into +138); a line whose glyph is not
   its group's model is an exception and says so. Then 5 for the
   accented groups, and kern_clear after it as always. Increments are
   never applied to resolved values.
7. **Scripts.** A family that pairs letters of one script judges it on
   the glyphs, not on the key: Y's group holds Cyrillic Ү Ұ, so (Y's
   group, һ) exists as an entry; it is measured only on the members of
   һ's script, the model being the name-giver if it is of that script
   and the first member that is otherwise. Harmless as it stands (+2);
   the rule is for the next family.
8. **The sweep lists what kern_clear measures.** One table of families
   in kern_clear (name, the entries' function, the white kept, the
   measure: across, or every way above the x-height) read by `clear()`
   and by quality/collisions.py alike, so a pair found on a proof
   becomes a family once and is listed from then on. Letter pairs on a
   diagonal are then listed as the signs are. Families still to add are
   the eye's finds, not a search: after the italics' t (if the designer
   counts it an ascender: open), f's hook is the short f's.

**Built (2026-12-11):**

- `scripts/kern_set.py UFO TABLE` (6), on the Regular; the Bold and the
  italics follow by their generators.
- `tests/test_kerning_groups.py`: the invariant of 5 in every style, with
  today's pre-existing violations in `tests/data/kern-accent*.txt` (lists that
  only shrink); no member exception tighter than its group's value outside
  documented hand tables (`BOLD_KERNING`, `ITALIC_KERNING`,
  `ITALIC_BOLD_KERNING`) and Catalan `l.sc periodcentered` (2).
- `test_latin_pairs`: deduplicated `alike_outliers` (`> 0.05` off their group
  model) measured in all four styles, entered by the widening rule.
- `kern_clear.FAMILIES`: single table of clearance families read by both
  `kern_clear.measured()`/`clear()` and `quality/collisions.py` (8).

**Done (2026-12-12):**

- The floor of 5 in `italic_kerning.compute` (`public.kern2.agrave >= public.kern2.a`
  and `public.kern2.egrave >= public.kern2.c`) and Regular `v è`/`y è`
  (`-80 -> -50` via `kern_set.py`), approved on Page 5 of
  `proofs/2026-12/bi-spacing-kerning-trial-2026-12-11.pdf`: `kern-accent.txt`,
  `kern-accent-Bold.txt`, and `kern-accent-BoldItalic.txt` are now empty, and
  `kern-accent-Italic.txt` held only the `uni1EA6` `kern_clear` guard
  (cleared 2026-12-18 once `guard()` measured group exceptions on
  `italic_kerning.representative` alone, so taller/wider members take their
  own glyph-pair exception; all four `kern-accent*.txt` files are now empty).

## The other signs' sides (2026-12-26)

`& * % ‰ § † ‡ ¶ °` (and the Bold Italic's `#`, the italics' `™`) have entries by glyph name
in the bolds' and the Italic's LOWER_SIDES tables, as the stops have. `@ © ®` were in range.
The small-cap `&` follows through smallcaps.py. An asterisk set nearer meets the letters with
a hook or a horn: kern_clear.py keeps those apart when the style is generated, so
test_collisions fails on a trial UFO that has only the new sides. The word space of the Bold
Italic stands in `spacing-kinds-BoldItalic.txt` for good: 535, halfway from the Italic's 554 to the
references' widest (`blank_spaces.WORD_SPACE`; the designer, 2026-12-26).

## Greek, Cyrillic and phonetic letters by kind (2026-12-26)

**One letterform, one distance** (`scripts/kern_twins.py`, tests/test_kern_twins.py): a
Cyrillic or Greek letter with a Latin letter's outline on that side takes its kerning beside
the signs. Never give such a letter a sign kern of its own: change the Latin letter's. The
fault came from kerning back by reference range, script by script: six references have the
Latin, two the Greek. A glyph made of another (the italics' `ɡ` `ɛ`) does not get sides of
its own either.

The uprights' Cyrillic with straight sides has n's sides, named in LOWER_SIDES, since
side_table does not look at Cyrillic lowercase. The phonetic letters' sides bring each just
inside the references' range; the Bold Italic has the Italic's, Charis alone being its
reference. An entry in a table replaces what side_table would find by shape: it holds the sum.
side_table pins the Greek small letters at (0, 0) except those a table names and what is
composed on them: until 2026-12-26 the accented ones were pinned too, and έ typed whole and
as ε with its accent came out at two widths (test_composites; a trial UFO made with
sidebearings() does not show it).

Fitting: solve all sides of a kind together over its pairs (each pair's distance outside the
range, medians by letter, left and right in half steps); a side fitted alone takes its
neighbours' looseness too. A kind of Greek or phonetic letters beside a sign with two or
three references: compare first with our Latin beside that sign and all references' Latin.

## Common pairs, kerned or not (2026-12-26)

`tests/data/common-pairs.txt` holds the letter pairs common in text; test_latin_pairs judges
them in all four styles beside the kerned ones, but only where they are more than
COMMON_MARGIN off and Libertinus and Charis agree. Accepted ones stand in latin-pairs*.txt.

A pair is mended in its style's table (COMMON_PAIRS, ITALIC_, BOLD_, BOLD_ITALIC_COMMON_PAIRS:
units on top of the kerning it has), given by `scripts/common_kerning.py` after the style's
own kerning tables, before kern_twins and kern_clear. Recorded in the lib
(`org.myiadidot.commonPairs`) and taken off when another style is made from it, as the sides
are: a pair in the Regular's table is not carried to the italics or the bolds. After an edit
of COMMON_PAIRS run `scripts/regular_steps.py` until it changes nothing (the digraphs Ǆ ǆ
follow the final kerning, one run late).

- A capital's side that moves: add it to the style's COMMON_MOVED, or all it is kerned with
  moves along (its Cyrillic and Greek twins are seen to). side_table gives the new side to
  letters alike only by chance too (Ц Щ from N): name them with their old one.
  Its pairs with small caps are CAP_SC_KERNING's (smallcaps.py): take the change off there.
- No pair is opened past 90 units. Capitals before b d h k l are kern_clear's (ASCENDER_CLEAR).
- An accented letter in a table (`"ĽT"`) is itself alone, on top of its group's value.
- A kern written to a plain letter's own glyph (`("a", "g")` in BOLD_KERNING) is given to the
  letters composed on it (`common_kerning.accented`, recorded and taken off with the pairs);
  the groups of à and è after a letter keep their own values.
- **Small caps**: `smallcaps.SMALLCAP_PAIRS` ("kt" two small caps, "Kt" a capital and one), on
  top of the scaled capitals' and CAP_SC_KERNING's values. Only what `italic_kerning`'s share
  and `capsc_pairs`' gap both put outside the range on the same side: the share alone reads
  T's arms and whole sides as faults that are none (`sc_sides.py` finds the sides in range).
- **An overlap or a wild value in a reference is a fault of the measure**: look before fitting
  to it. Until 2026-12-26 composites of references not at 2048 to the em were scaled twice.
- `"yg": 0` in the Italic: a pair of the Regular its guarded letters need, held at 0.
- T O, O T, L O, L G, T G, D T in the uprights are right by eye though tight by the measure.

**Beside signs, and small caps** (2026-12-26): `scripts/quality/common_signs.py` judges the pairs
of `tests/data/common-signs.txt` and the small caps' common pairs by two measures each;
tests/test_common_signs.py holds them, the known ones in `common-signs-known*.txt`.

- One measure alone is not enough beside a sign: few rows face each other, and the white by rows
  gave `3-` hundreds of units. The nearest distance of the inks has to agree.
- One shape, one distance: the straight-stemmed capitals after `’` and `/` take one value, though
  the measure finds some of them in range and others not.
- `‘ “` share a group on either side, and so do `’ ”`: name a pair by one of them only.
- An accented letter named itself (`"Ľ’"`, `"ť”"`) starts from its group's kern, and where it has
  no group from its plain letter's: kern_clear may since have opened it further. Look at what the
  font has before choosing the units.
- The Regular runs no kern_twins step: a sign pair in COMMON_PAIRS wants its Cyrillic and Greek twins
  named beside it (test_kern_twins tells which). The other styles' tables do not.

**Letters that all but touch, quotes beside every letter** (2026-12-26):

- `scripts/quality/nearest.py` (tests/test_nearest.py, `nearest*.txt`): the smallest distance between two
  inks. The white averaged over the height says nothing of two serifs' tips: the Bold's T u was kerned to the
  right average and stood 4 units apart. Look at it before a pair is brought nearer.
  f's pairs are judged as text sets them (fi the ligature, the short f before į ā ỡ). ḟ, which calt
  cannot swap, is built on the short f in the uprights (`UPRIGHT_BASE` in composites.py).
  Since 2026-12-27 it reads every two capitals of Greek and Cyrillic (a kern made for the upright shapes had
  УД and ΦΥ touch in the italics) and `HOOKS`, letters a caron, hook or stroke stands out of (Ľ Ƙ ł Ɗ): a new
  letter of that kind goes into that table. Where the hook itself is too long for a kern to help (small-cap ɓ ɗ
  in the uprights), it is shortened: `SHORT_HOOK` in data_regular.py, `derive.short_hook`.
- `scripts/quality/quote_letters.py` (tests/test_quote_letters.py, `quote-letters*.txt`): every quote and
  bracket beside every letter, and the letters of one shape beside each other. The Declaration of Human
  Rights, which `common-signs.txt` was counted from, has hardly a quotation, so `“l` was never judged.
- `common_signs.py` judges by the distance alone where few rows face each other (`’s`), and names what
  neither measure can judge.
- A pair opened so its serifs clear is loose by the average white, and tests/test_latin_pairs.py says so:
  both lists carry the reason.
- A letter named in a table takes its whole group along: an accented one and those of `common_kerning.ITSELF`
  (æ, Є, э) move alone. Written to the groups, `Fĩ` moved `Fn`, and `Væ` moved `Va`.
- `"„Ъ="` in a table is Ъ's shape alone: its glyph, those of its group with the same outline on that side,
  and the letters composed on them (`common_kerning.alone`, for `smallcaps.SMALLCAP_PAIRS` too). For the Cyrillic
  and Greek beside signs: as a group entry `„Ъ` took `„Т „Ћ` along by 244 units, and small-cap `кэ` took `кз`.
- `SMALLCAP_PAIRS` takes a sign on either side (`"‘l"`, `"k’"`).
