# Myia Didot

Myia Didot is a Didot typeface for Latin, Greek and Cyrillic text, in
four styles (Regular, Italic, Bold, Bold Italic), each with true small
capitals. It extends Alexey Kryukov's Theano Didot; the italics are
adapted from his Old Standard Italic.

In version 0.900, each style contains 1,751 encoded characters (2,439
glyphs), covering European, Turkish, Azerbaijani, Vietnamese and
Pan-African Latin orthographies, core IPA and Americanist phonetics,
monotonic and polytonic Greek, and Slavic Cyrillic. The long-term goal
of the project is parity with SIL's Charis (Charis SIL) in Latin-script
coverage, together with complete coverage of the IPA.

Project home: https://github.com/ghschaden/MyiaDidot

## Documentation (`doc/`)

- `doc/myiadidot-doc.pdf` (and `.tex`): the full manual — installation,
  LuaLaTeX/XeLaTeX (`babel` and `polyglossia`) and pdfLaTeX usage, live
  OpenType feature examples, script coverage, origins, known limitations
  and a feature reference table.
- `doc/myiadidot-specimen.pdf` (and `.tex`): a seven-page type specimen
  (four styles, size waterfall, OpenType feature comparisons, scripts
  and a two-column book page).
- `doc/myiadidot-sample.pdf` (and `.tex`): a one-page sample compiled
  with pdfLaTeX and the Type 1 fonts.

## LuaLaTeX and XeLaTeX (recommended)

Use the OpenType fonts with `fontspec`; installed with the package, they
are found by file name:

    \usepackage{fontspec}
    \setmainfont{MyiaDidot}[
      Extension = .otf, UprightFont = *-Regular, ItalicFont = *-Italic,
      BoldFont = *-Bold, BoldItalicFont = *-BoldItalic]

If the fonts are installed on the system, `\setmainfont{Myia Didot}`
is enough.

The OpenType fonts carry all of the font's features (localized forms,
discretionary ligatures, historic forms, stylistic sets, and the full
Unicode repertoire); prefer them where you can.

## pdfLaTeX

    \usepackage[T1]{fontenc}
    \usepackage{MyiaDidot}

Options: `lining` (the default) or `oldstyle` figures, `proportional`
(the default) or `tabular` figures, `scale=` / `scaled=` (including
`MatchLowercase`), `mainfont`. Encodings: OT1, T1, LY1, TS1, T5
(Vietnamese), LGR (Greek, with babel's `greek`), T2A, T2B, T2C
(Cyrillic). Small capitals with `\textsc`; superior and inferior figures
with `\textsup` and `\textinf` (`figureversions` package).

The Type 1 fonts, metrics and support files were generated with
`autoinst` (fontools) from the OpenType fonts. When installing by hand
into a personal tree, enable the map file:

    updmap-user --enable Map=MyiaDidot.map

## License

The fonts are licensed under the SIL Open Font License 1.1 (`OFL.txt`).
The LaTeX support files are under the LaTeX Project Public License 1.3c
or later.

Maintainer: Gerhard Schaden
