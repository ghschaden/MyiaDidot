"""tester_page.py [OUT_DIR]: a page to try the fonts with in InDesign.

    make tester        (builds the OTFs first)

Writes into OUT_DIR (default build/tester), from the one table LINES:

    MyiaDidot-test.txt   the lines, to be pasted into the program
    MyiaDidot-test.pdf   the same lines as they should look, set by LuaLaTeX with
                         HarfBuzz, what to switch on for each, and a second page
                         with the steps and a form for the answers

InDesign's World-Ready Composer shapes with HarfBuzz, as the tests here do; its
ordinary composer with Adobe's own engine, which nothing here can run. A line is
refused if a character is missing in the font, or if the feature it is there for
changes nothing in it.
"""

import argparse
import subprocess
import sys
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
SIZE = 16
# style, text, what to switch on in InDesign, HarfBuzz's features, language, what to look at
LINES = [
    ("Regular", "AVATAR, Tyrol, “To” V. P. Łódź, Wałęsa, L’Aquila", "nothing, as pasted", {}, "en",
     "even gaps; no hole after T, V, P"),
    ("Regular", "office, fifty, affluent, fjord, für, Hofburg", "nothing, as pasted", {}, "en",
     "fi ff ffl joined; the f of für clear of the dots"),
    ("Regular", "e\u0301 n\u0303 a\u0323\u0301 A\u0302\u0301 E\u0323\u0302 o\u031b\u0309, Tiếng Việt, Quốc ngữ", "nothing, as pasted", {}, "vi",
     "accents over and under the letter, none beside it"),
    ("Regular", "Pe\u030dh-ōe-jī, O\u030dh, E\u030dk-sip, ɛ\u0328 ɔ\u0328\u0301 o\u0327 M\u0327", "nothing, as pasted", {}, "en",
     "the stroke above O and E, not in them; the hooks touch the letter"),
    ("Regular", "[t\u0361ʃ d\u0361ʒ ʃ\u0301 ɛ\u0303 ɪ\u032f n\u0329 t\u032a d\u0325 ŋ\u030a ˈʁaːtsl\u0329]", "nothing, as pasted", {}, "en",
     "the arcs over both letters; every mark clear of its letter"),
    ("Regular", "Μῆνιν ἄειδε, θεά, Πηληϊάδεω Ἀχιλῆος, ᾧ Ὦ", "nothing, as pasted", {}, "el",
     "accents in place, before the capitals too"),
    ("Regular", "Hamburgefonstiv, Æneas, čšž, first, Ấn", "Small Caps", {"smcp": True}, "en",
     "drawn small capitals, as heavy as the text; accents in place"),
    ("Regular", "NATO & UNESCO 1789, §42 (Größe)", "All Small Caps", {"smcp": True, "c2sc": True}, "en",
     "figures, & and brackets as low as the letters"),
    ("Regular", "0123456789, 1789–1945, (1066)", "Proportional Oldstyle figures", {"onum": True, "pnum": True}, "en",
     "3 4 5 7 9 hang below the line; 1 not too far from its neighbours"),
    ("Regular", "1/2, 3/4 and 12/345", "Fractions", {"frac": True}, "en", "real fractions, the comma clear of them"),
    ("Regular", "acte, histoire, Christ, Quelle", "Discretionary Ligatures", {"dlig": True}, "en", "ct, st and Qu joined, Ch not"),
    ("Regular", "θεός ἀθλητής, βιβλίο", "Stylistic Sets 11 and 12, Contextual Alternates", {"ss11": True, "ss12": True}, "el",
     "ϑ at the start of a word only, ϐ inside words only"),
    ("Regular", "Шипка, Пловдив, вълкът, дийклптцшщ", "language: Bulgarian", {}, "bg", "the rounder Bulgarian letters"),
    ("Italic", "¼, ½. ⅞, VAT, (f) f’s, Ưu, ɛ\u0328 O\u030dh", "Italic", {}, "en", "the comma clear of the fraction, f clear of ) and ’"),
    ("Bold", "Łłódź, ťk ľk, AVATAR, Ưu, O\u030dh", "Bold", {}, "en", "Ł and ł apart; the caron of ť clear of its stem"),
    ("BoldItalic", "¾, ⅔. ħ, VAT, (f), Ưu, O\u030dh", "Bold Italic", {}, "en", "as in the Italic"),
]
LANGUAGE = {"en": "English", "vi": "Vietnamese", "el": "Greek", "bg": "Bulgarian"}
SCRIPT = {"el": "Greek", "bg": "Cyrillic"}
STEPS = [
    "Install the four OTF files. The font menu should show one family, Myia Didot, with Regular, Italic, Bold and Bold Italic.",
    "Paste the text of MyiaDidot-test.txt into an empty frame. Set all of it in Myia Didot Regular, %d pt, aligned left, kerning Metrics (not Optical)." % SIZE,
    "For each line switch on what stands over it on page 1, for that line only. Most features are in the Character panel's menu under OpenType; the language is in the Character panel.",
    "Compare with page 1. Most exact: place page 1 on a locked layer and lay your lines over it in another colour. Glyphs and distances should be the same.",
    "Do it twice, with the two composers in the Paragraph panel's menu: Adobe Paragraph Composer, then Adobe World-Ready Paragraph Composer.",
    "Fill in the form, or write the numbers of the lines that differ. A PDF exported from your file is the best answer of all. Please add the version of InDesign and the system.",
]


def glyphs(style, text, features, language):
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(ROOT / f"fonts/otf/MyiaDidot-{style}.otf"))))
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    buffer.language = language
    hb.shape(font, buffer, features)
    return [i.codepoint for i in buffer.glyph_infos]


def faults():
    """What is wrong with the table: missing characters, features without effect."""
    out = []
    for n, (style, text, _, features, language, _) in enumerate(LINES, 1):
        got = glyphs(style, text, features, language)
        if 0 in got:
            out.append(f"line {n}: a character is missing in the font")
        out += [f"line {n}: {tag} changes nothing" for tag in features
                if tag != "pnum" and got == glyphs(style, text, {k: v for k, v in features.items() if k != tag}, language)]
        if language == "bg" and got == glyphs(style, text, features, "en"):
            out.append(f"line {n}: the language changes nothing")
    return out


def tex(text):
    for a, b in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")):
        text = text.replace(a, b)
    return text


def page(version):
    raw = []
    for n, (style, text, switch, features, language, look) in enumerate(LINES, 1):
        options = [f"RawFeature={{{';'.join('+' + t for t in features)}}}"] if features else []
        options += [f"Script={SCRIPT[language]}"] if language in SCRIPT else []
        options += [f"Language={LANGUAGE[language]}"] if language in ("bg", "vi") else []
        raw.append(rf"\testline{{{n}}}{{{tex(switch)}}}{{{tex(look)}}}{{\fontspec{{MyiaDidot-{style}.otf}}"
                   rf"[Path={ROOT}/fonts/otf/,Renderer=HarfBuzz{''.join(',' + o for o in options)}]{tex(text)}}}")
    steps = "\n".join(rf"\item {tex(s)}" for s in STEPS)
    form = "\n".join(rf"{n} & {tex(line[2])} & & & \\ \hline" for n, line in enumerate(LINES, 1))
    return rf"""\documentclass[10pt]{{article}}
\usepackage[a4paper,left=2cm,right=2cm,top=1.5cm,bottom=1.6cm]{{geometry}}
\usepackage{{fontspec,xcolor,array}}
\setmainfont{{MyiaDidot-Regular.otf}}[Path={ROOT}/fonts/otf/,Renderer=HarfBuzz,ItalicFont=MyiaDidot-Italic.otf,BoldFont=MyiaDidot-Bold.otf]
\definecolor{{rust}}{{HTML}}{{A63A1E}}\definecolor{{leaf}}{{HTML}}{{2F6B2A}}
\setlength{{\parindent}}{{0pt}}\frenchspacing\pagestyle{{empty}}
\newcommand\testline[4]{{\par\vspace{{3mm}}{{\footnotesize{{\color{{rust}}\textbf{{#1}}\enspace #2}}\hfill{{\color{{leaf}}\itshape #3}}}}\par\nopagebreak
  {{\fontsize{{{SIZE}bp}}{{{SIZE + 5}bp}}\selectfont\strut #4\par}}}}
\begin{{document}}
{{\Large\textbf{{Myia Didot in InDesign}}}}\hfill{{\footnotesize version {version} · how the lines should look · {SIZE} pt}}\par
{{\footnotesize\color{{rust}}Left: what to switch on for the line.\hfill\color{{leaf}}Right: what to look at.}}\par\vspace{{-1mm}}
{chr(10).join(raw)}
\newpage
{{\Large\textbf{{What to do}}}}\par
\begin{{enumerate}}\setlength{{\itemsep}}{{1pt}}
{steps}
\end{{enumerate}}
\bigskip{{\Large\textbf{{What you saw}}}}\enspace as on page 1: a tick; otherwise what differs\par\medskip
\renewcommand\arraystretch{{1.42}}
\begin{{tabular}}{{|r|p{{5.1cm}}|p{{2.7cm}}|p{{2.7cm}}|p{{3.8cm}}|}}\hline
& \textbf{{switched on}} & \textbf{{Paragraph}} & \textbf{{World-Ready}} & \textbf{{what differs}} \\ \hline
{form}
\end{{tabular}}\par\bigskip
InDesign version: \rule{{4cm}}{{0.4pt}}\hfill System: \rule{{4cm}}{{0.4pt}}\par\medskip One family in the font menu, with four styles: yes / no
\end{{document}}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", nargs="?", type=Path, default=ROOT / "build/tester")
    out = ap.parse_args().out
    if wrong := faults():
        sys.exit("tester_page: " + "; ".join(wrong))
    from fontTools.ttLib import TTFont

    version = TTFont(ROOT / "fonts/otf/MyiaDidot-Regular.otf")["name"].getDebugName(5).removeprefix("Version ")
    out.mkdir(parents=True, exist_ok=True)
    # a byte order mark, so that InDesign on Windows takes it for Unicode
    (out / "MyiaDidot-test.txt").write_text("".join(line[1] + "\n" for line in LINES), encoding="utf-8-sig")
    (out / "MyiaDidot-test.tex").write_text(page(version), encoding="utf-8")
    run = subprocess.run(["lualatex", "-interaction=nonstopmode", "-halt-on-error", "MyiaDidot-test.tex"], cwd=out, capture_output=True, text=True)
    log = (out / "MyiaDidot-test.log").read_text(encoding="utf-8", errors="replace")
    if run.returncode or "Overfull" in log or "Missing character" in log or "(2 pages" not in log:
        sys.exit(f"tester_page: see {out / 'MyiaDidot-test.log'} (an error, a line too wide, or not two pages)")
    print(f"{out / 'MyiaDidot-test.pdf'}, {out / 'MyiaDidot-test.txt'}: {len(LINES)} lines, version {version}")


if __name__ == "__main__":
    main()
