# Myia Didot

Myia Didot is a Didot typeface for Latin, Greek and Cyrillic text, in
four styles (Regular, Italic, Bold, Bold Italic), each with true small
capitals. It extends Alexey Kryukov's Theano Didot; the italics are
adapted from his Old Standard Italic.

Project home: https://github.com/ghschaden/MyiaDidot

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
the whole Greek and Cyrillic range); prefer them where you can.
`doc/myiadidot-lualatex.pdf` (and its `.tex`) shows the ligatures,
small capitals, figure styles, stylistic sets and localized forms, each
with the fontspec option that switches it on.

## pdfLaTeX

    \usepackage[T1]{fontenc}
    \usepackage{MyiaDidot}

Options: `lining` (the default) or `oldstyle` figures, `tabular` or
`proportional` (the default) figures, `scale=`. Encodings: OT1, T1, LY1,
TS1, T5 (Vietnamese), LGR (Greek, with babel's `greek`), T2A, T2B, T2C
(Cyrillic). Small capitals with `\textsc`; superior and inferior figures
with `\textsup` and `\textinf` (`figureversions` package).

The Type 1 fonts, metrics and support files were generated with
`autoinst` (fontools) from the OpenType fonts. When installing by hand
into a personal tree, enable the map file:

    updmap-user --enable Map=MyiaDidot.map

## License

The fonts are licensed under the SIL Open Font License 1.1 (OFL.txt).
The LaTeX support files are under the LaTeX Project Public License 1.3c
or later.

Maintainer: Gerhard Schaden
