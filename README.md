# Myia Didot

Myia Didot is a Didot typeface for Latin, Greek and Cyrillic text, with
four styles: Regular, Italic, Bold and Bold Italic. Each style has true
small capitals. It extends Alexey Kryukov's
[Theano Didot](https://github.com/akryukov/theano), whose Regular it
continues. The italics are adapted from his Old Standard Italic.

![Myia Didot in its four styles: Latin, polytonic Greek, Cyrillic, small capitals and old-style figures](docs/specimen.svg)

It is free software under the [SIL Open Font License](OFL.txt): you may
use it for any purpose, embed it in documents and web pages, and modify
and redistribute it under the same license.

> **Status:** version 0.900 is the first public release. Every glyph in
> all four styles has been drawn and reviewed, and spacing, kerning and
> hinting have been checked across the family. The long-term goal is
> parity with SIL's Charis (Charis SIL) in Latin-script coverage, with
> complete coverage of the IPA.

## Download and installation

Download the latest release from the
[GitHub releases page](https://github.com/ghschaden/MyiaDidot/releases)
([v0.900](https://github.com/ghschaden/MyiaDidot/releases/tag/v0.900)).
The font archive (`MyiaDidot-0.900.zip`) contains the fonts in three
formats:

- `otf/`: OpenType (CFF) fonts. Use these for desktop publishing and
  LaTeX (LuaLaTeX and XeLaTeX via `fontspec`).
- `ttf/`: TrueType fonts. These are hinted for screens and are the better
  choice on Windows.
- `webfonts/`: WOFF2 web fonts, for use with `@font-face`.

To install the fonts:

- **Windows:** right-click the `.otf` or `.ttf` files and choose *Install*.
- **macOS:** double-click a file and click *Install Font* in Font Book.
- **Linux:** copy the files to `~/.local/share/fonts/`, then run
  `fc-cache -f`.

Install only one format, OTF or TTF. If both are installed, applications
may pick either one.

For TeX/LaTeX users, `myiadidot.tds.zip` (along with the full manual
`myiadidot-doc.pdf` and type specimen `myiadidot-specimen.pdf`) is also
attached to the release. To build the fonts from source instead, see
[CONTRIBUTING.md](CONTRIBUTING.md).

## Languages and scripts

- **Latin:** the alphabets of Western, Central and Eastern European
  languages and of Turkish and Azerbaijani, Vietnamese, and Pan-African
  orthographies, including their capital forms (Ɛ Ɔ Ŋ Ƴ …). The coverage
  follows Google Fonts' Latin Core, Plus, Vietnamese, African and Beyond
  sets.
- **Phonetics:** IPA, and the Americanist phonetic alphabet. Also the
  double-dot wide o, *Speculative Grammarian*'s
  [nasal-ingressive voiceless velar trill](https://specgram.com/CLXXI.1/18.vandermeer.j______.html).
  Unicode does not have it: the small letter is at the private code point
  U+FDD00 and the capital at U+FDD01 (`\symbol{"FDD00}` in LuaLaTeX), so
  copied text shows them only in Myia Didot, and software cannot turn one
  into the other. Its small cap comes with `smcp` and `c2sc`. If Unicode
  adds the letter, the private code points will stay as well.
- **Greek:** monotonic and full polytonic Greek, including archaic letters
  and numerals.
- **Cyrillic:** Russian, Ukrainian, Belarusian, Bulgarian, Serbian and
  Macedonian.

In version 0.900, there are 1,751 encoded characters (2,439 glyphs) in each style.

## OpenType features

The features work in applications that support them, such as LibreOffice,
Adobe InDesign, LuaLaTeX and XeLaTeX (`fontspec`), and web browsers
(`font-feature-settings`).
For LaTeX, see [Using Myia Didot with LuaLaTeX](docs/lualatex.md): loading
the fonts, languages with babel or polyglossia, and the fontspec name of
each feature.

| Feature | What it does |
|---|---|
| `smcp`, `c2sc` | Small capitals, made from lowercase and from capitals, with figures, `& ? ! ¿ ¡` and brackets to match |
| `onum`, `lnum` | Old-style and lining figures (lining is the default) |
| `tnum`, `pnum` | Tabular figures for tables; proportional is the default (since 0.900) |
| `sups`, `subs`, `sinf`, `numr`, `dnom`, `frac`, `ordn` | Superiors, inferiors, fractions and ordinals |
| `zero` | Slashed zero |
| `case`, `cpsp` | Case-sensitive punctuation and capital spacing for all-caps text |
| `liga`, `dlig` | Standard f-ligatures; discretionary ligatures (ct, st, sp, Qu, Th, th, tt) |
| `hist` | Long s (ſ) and its ligatures; Theano Didot's swash tail under Ц ц Щ щ in the upright styles |
| `locl` | Localized forms. The language tag must be set in the application. |
| `ss01` | Romanian comma-below Ș ș Ț ț in place of the cedilla forms |
| `ss02` | SS in small caps for ß and ẞ |
| `ss11` | Greek curled theta (ϑ) at the start of words |
| `ss12` | Greek curled beta (ϐ) inside words; plain β everywhere is the default |
| `salt` | Stylistic alternates |

These localized forms are available:
- Bulgarian Cyrillic forms.
- Serbian and Macedonian forms (б г д п т ѓ).
- Romanian and Moldovan comma-below letters.
- Catalan ŀl.
- Dutch accented IJ.
- An IPA a, for text tagged `und-fonipa`.

## Known limitations

- **Small sizes:** the thin strokes of a Didot are meant for 9 pt and larger in
  print (footnotes to 11 or 12 pt text included). At 8 pt the text is usable but
  pale, the Italic most of all; there is no separate cut for small sizes.
- **Generated styles:** the Bold and Bold Italic are derived from the
  Regular and Italic, then corrected by hand. A few details still differ
  from a fully hand-drawn bold. The open points are listed in
  [FONT-DESIGN.md](FONT-DESIGN.md).
- **Hinting:** hinting is automatic (ttfautohint and otfautohint). At very
  small screen sizes, a few round or hooked tops can sit a fraction of a
  pixel off the line.
- **Cyrillic й on screen:** the breve keeps Theano Didot's ball ends.
  Below about 15 px its thin middle greys out, and й can look like ӥ.
  Print is not affected.
- **Stacked marks on Windows:** some programs may cut off rare stacks on
  screen: two marks below a letter with a tail (ŋ̩̥), or a ring or circumflex
  with a second accent on a tall letter (k̊́).
- **Cyrillic:** only the basic set. Non-Slavic Cyrillic orthographies are
  not covered.
- **No variable font:** the four styles are separate static fonts.

## Versions and layout stability

When a font's letter widths, kerning or line height change, a document that
is opened or compiled again with the new version can break its lines and
pages differently. Finished PDFs are not affected: they embed the font.

**Before 1.000**, spacing, kerning and line height may still change in any
release. If a document must keep its layout, keep the font version you set
it with; earlier versions stay available on the releases page.

**From 1.000 on**, these stay fixed until a 2.000:

- the line height (vertical metrics);
- the widths of the space, figures, punctuation, small capitals and the
  common letters of Latin, Greek and Cyrillic;
- the kerning between them.

New characters and optional features can still be added, and letters
redrawn within their width. Rare letters, such as phonetic symbols, may
still have their spacing corrected; FONTLOG.txt will say so. A release that
changes any of the fixed points will be numbered 2.000 and will warn that
text can reflow.

Full Charis coverage is not a condition for 1.000. The steps before it are:

1. a last pass over the spacing, kerning and drawing of the common letters
   in all four styles;
2. an automatic test that fails when a fixed width, kerning pair or the
   line height changes (done: `tests/test_layout_metrics.py`; the line height
   stays as it is: the letters still planned fit it);
3. a 0.95 release to be tried on real texts.

## Credits

- Theano Didot: Alexey Kryukov (2007–2011), the base of the Regular.
- Old Standard Italic: Alexey Kryukov (2006–2008), the source of the
  italic letterforms.
- Mathematical Fraktur 𝔐 𝔓 𝔖 𝔭: the Libertinus Project Authors.
- Myia Didot: the Myia Didot Project Authors (2026).

The full history of changes is in [FONTLOG.txt](FONTLOG.txt).

## The name

Alexey Kryukov named his Theano Classical Fonts after Theano, the
ancient Greek philosopher who was first a student of Pythagoras and, by
tradition, became his wife (see his FONTLOG in `sources/upstream/`).
Myia (Μυῖα), according to the same tradition, was their daughter, a
Pythagorean herself: a letter on the care of a newborn child, addressed
to a woman named Phyllis, has come down under her name. A font derived from Theano Didot may not carry the name
"Theano", a Reserved Font Name under its license, so this one is named
after her daughter.

## License

SIL Open Font License 1.1, see [OFL.txt](OFL.txt). "Theano" is a Reserved
Font Name of the upstream fonts, which is why this derivative has its own
name (see above).

## Contributing

To build the fonts, run the tests or work on the sources, see
[CONTRIBUTING.md](CONTRIBUTING.md). Open design work is listed in
[FONT-DESIGN.md](FONT-DESIGN.md), and open tooling work in
[DEVELOPMENT.md](DEVELOPMENT.md).
