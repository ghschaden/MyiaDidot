"""Capitals beside a hyphen: a value per letter as kerning pairs, for the
generators' tables (data_bold.py, data_italic.py, data_bold_italic.py)."""

# a capital's kerning beside a hyphen, by letter ("-S": a hyphen before S), over
# its group, or over its accented forms where it has none (sign_pairs.py)
HYPHEN_BEFORE = {
    "S": "S Sacute Scaron Scedilla Scircumflex Scommaaccent uni1E60 uni1E62 uni1E64 uni1E66 uni1E68 uni0405",
    "Z": "Z Zacute Zcaron Zdotaccent uni1E90 uni1E92 uni1E94 Zeta",
    "E": "E Eacute Ebreve Ecaron Ecircumflex Edieresis Edotaccent Egrave Emacron Eogonek uni0204 uni0206"
         " uni0228 uni1E14 uni1E16 uni1E18 uni1E1A uni1E1C uni1EB8 uni1EBA uni1EBC uni1EBE uni1EC0 uni1EC2"
         " uni1EC4 uni1EC6 uni0400 uni0401 uni0415 Epsilon",
    "M": "M uni1E3E uni1E40 uni1E42 uni041C Mu",
    "X": "public.kern2.X public.kern2.uni0425 public.kern2.Chi",
    "J": "public.kern2.J", "Э": "uni042D", "Ч": "public.kern2.uni0427", "Я": "public.kern2.uni042F",
    "Ж": "public.kern2.uni0416", "Ђ": "uni0402", "Ћ": "uni040B", "Σ": "public.kern2.Sigma",
    "Ω": "public.kern2.Omegagreek", "Υ": "public.kern2.Upsilon",
}
HYPHEN_AFTER = {
    "Z": "Z Zacute Zcaron Zdotaccent uni1E90 uni1E92 uni1E94 public.kern1.Zeta",
    "G": "G Gbreve Gcircumflex Gcommaaccent Gdotaccent uni01E6 uni01F4 uni1E20",
    "B": "public.kern1.B public.kern1.Beta uni0412", "J": "public.kern1.J public.kern1.uni0408",
    "N": "public.kern1.N public.kern1.Nu", "U": "public.kern1.U", "Q": "Q",
    "Б": "uni0411", "З": "uni0417", "П": "uni041F", "Ф": "public.kern1.uni0424", "Ц": "uni0426", "Щ": "uni0429",
    "Ђ": "public.kern1.uni0402", "Ћ": "uni040B", "Ґ": "public.kern1.uni0490",
    "Δ": "public.kern1.Deltagreek", "Λ": "public.kern1.Lambda", "Σ": "public.kern1.Sigma",
    "Φ": "public.kern1.Phi", "Ψ": "public.kern1.Psi",
}


def beside_hyphen(values):
    """{"-S": -23, "Z-": -55} as kerning pairs."""
    return {(("public.kern1.hyphen", n) if p[0] == "-" else (n, "public.kern2.hyphen")): v
            for p, v in values.items()
            for n in (HYPHEN_BEFORE[p[1]] if p[0] == "-" else HYPHEN_AFTER[p[0]]).split()}


# the case hyphens: in the hyphen's groups (the Regular's groups.plist), so
# kerned as it is; an exception here where the raised hyphen meets a part of
# the letter the plain one passes under
CASE_HYPHENS = ("hyphen.case", "uni2010.case", "uni2011.case")


def beside_case_hyphen(values):
    """{"-Υ": 0} as kerning exceptions for the case hyphens."""
    return {((h, n) if p[0] == "-" else (n, h)): v
            for p, v in values.items() for h in CASE_HYPHENS
            for n in (HYPHEN_BEFORE[p[1]] if p[0] == "-" else HYPHEN_AFTER[p[0]]).split()}
