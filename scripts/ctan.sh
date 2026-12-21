#!/bin/sh
# ctan.sh: the CTAN upload, prepared, not published (make ctan).
#
# Writes build/ctan/myiadidot.zip: myiadidot/ (README, OFL, the OTFs,
# the pdfLaTeX support made by autoinst: Type 1, TFM/VF, enc, map, .fd, .sty,
# and the documentation in doc/: manual, specimen, and pdfLaTeX sample) and
# myiadidot.tds.zip for TeX distributions.
# Compiles all three documents against the built tree and fails unless every
# font embedded in each PDF is one of the expected fonts.
set -eu
umask 022
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/build/ctan
TDS=$OUT/tds
PKG=$OUT/myiadidot
rm -rf "$OUT"
mkdir -p "$TDS" "$PKG/doc" "$OUT/work"

VER=$("$ROOT/.venv/bin/python" -I -c "import plistlib; d=plistlib.load(open('$ROOT/sources/MyiaDidot-Regular.ufo/fontinfo.plist','rb')); print(f\"{d['versionMajor']}.{d['versionMinor']:03d}\")")

# The encodings: Latin (T1 last = the default, OT1, LY1, Vietnamese T5),
# Greek (LGR), Cyrillic (T2A-C); TS1 for textcomp.
cp "$ROOT"/fonts/otf/MyiaDidot-*.otf "$OUT/work/"
(cd "$OUT/work" && autoinst -encoding=OT1,LY1,LGR,T2A,T2B,T2C,T5,T1 -ts1 \
    -smallcaps -superiors -inferiors=sinf -fractions \
    -target="$TDS" -vendor=public -typeface=myiadidot MyiaDidot-*.otf \
    >autoinst.log 2>&1) || { tail -20 "$OUT/work/autoinst.log"; exit 1; }

# The OTF's default figures are lining; the package's default follows them.
STY=$TDS/tex/latex/myiadidot/MyiaDidot.sty
sed -i 's/^\\edef\\MyiaDidot@figurestyle{OsF}$/\\edef\\MyiaDidot@figurestyle{LF}/' "$STY"
grep -q '^\\edef\\MyiaDidot@figurestyle{LF}$' "$STY"
sed -i "s|^\(    \[[0-9]\{4\}/[0-9]\{2\}/[0-9]\{2\} \)(autoinst)|\1v$VER (autoinst)|" "$STY"
grep -q "v$VER (autoinst)" "$STY"
{
    printf '%% MyiaDidot.sty -- LaTeX support for the Myia Didot typeface.\n'
    printf '%% Copyright 2026 The Myia Didot Project Authors.\n'
    printf '%% Licensed under the LaTeX Project Public License 1.3c or later.\n'
    cat "$STY"
} > "$STY.tmp" && mv "$STY.tmp" "$STY"

mkdir -p "$TDS/fonts/opentype/public/myiadidot" "$TDS/doc/fonts/myiadidot"
cp "$ROOT"/fonts/otf/MyiaDidot-*.otf "$TDS/fonts/opentype/public/myiadidot/"

# The pdfLaTeX sample, compiled on the built tree only.
cp "$ROOT/ctan/myiadidot-sample.tex" "$OUT/work/"
(cd "$OUT/work" && TEXMFHOME="$TDS" pdflatex -halt-on-error \
    -interaction=nonstopmode -jobname=myiadidot-sample \
    '\pdfmapfile{+MyiaDidot.map}\input{myiadidot-sample}' >/dev/null) \
    || { grep -A3 '^!' "$OUT/work/myiadidot-sample.log"; exit 1; }
fonts=$(pdffonts "$OUT/work/myiadidot-sample.pdf" | tail -n +3)
echo "$fonts" | awk '$2 != "Type" || $3 != "1" || $1 !~ /\+MyiaDidot-/ || $(NF-3) != "yes" {bad=1; print "ctan: not an embedded MyiaDidot Type 1: " $0} END {exit bad}'

# The full manual, compiled three times with LuaLaTeX (for TOC, longtable and cross-references).
cp "$ROOT/ctan/myiadidot-doc.tex" "$OUT/work/"
for pass in 1 2 3; do
    (cd "$OUT/work" && TEXMFHOME="$TDS" lualatex -halt-on-error \
        -interaction=nonstopmode myiadidot-doc.tex >/dev/null) \
        || { grep -A3 '^!' "$OUT/work/myiadidot-doc.log"; exit 1; }
done
pdffonts "$OUT/work/myiadidot-doc.pdf" | tail -n +3 | awk '$1 !~ /\+(MyiaDidot|NewCMMono|OldStandard)/ || $(NF-3) != "yes" {bad=1; print "ctan: unexpected font in doc: " $0} END {exit bad}'

# The standalone type specimen, derived from proofs/specimen.tex so it builds
# from the installed TeX tree with no repository-relative paths.
SPEC="$OUT/work/myiadidot-specimen.tex"
sed -e 's|Path=../fonts/otf/, ||' \
    -e "s|\\\\InputIfFileExists{../build/proofs/buildinfo.tex}{}{\\\\def\\\\buildinfo{unversioned build}}|\\\\def\\\\buildinfo{version $VER}|" \
    "$ROOT/proofs/specimen.tex" > "$SPEC"
grep -q '^\\defaultfontfeatures{Renderer=HarfBuzz}$' "$SPEC"
grep -q "^\\\\def\\\\buildinfo{version $VER}\$" "$SPEC"
{
    printf '%% myiadidot-specimen.tex -- Type specimen for the Myia Didot typeface.\n'
    printf '%% Copyright 2026 The Myia Didot Project Authors.\n'
    printf '%% Licensed under the LaTeX Project Public License 1.3c or later.\n'
    cat "$SPEC"
} > "$SPEC.tmp" && mv "$SPEC.tmp" "$SPEC"
for pass in 1 2; do
    (cd "$OUT/work" && TEXMFHOME="$TDS" lualatex -halt-on-error \
        -interaction=nonstopmode myiadidot-specimen.tex >/dev/null) \
        || { grep -A3 '^!' "$OUT/work/myiadidot-specimen.log"; exit 1; }
done
pdffonts "$OUT/work/myiadidot-specimen.pdf" | tail -n +3 | awk '$1 !~ /\+(MyiaDidot|LMMono)/ || $(NF-3) != "yes" {bad=1; print "ctan: unexpected font in specimen: " $0} END {exit bad}'

# (FONTLOG and TODO stay in the repository: working notes, not for the package)
cp "$ROOT/ctan/README.md" "$ROOT/OFL.txt" "$TDS/doc/fonts/myiadidot/"
for doc in myiadidot-doc myiadidot-specimen myiadidot-sample; do
    cp "$OUT/work/$doc.tex" "$OUT/work/$doc.pdf" "$TDS/doc/fonts/myiadidot/"
done

# The package folder: the same files, flat by kind, as CTAN lists them.
cp "$TDS"/doc/fonts/myiadidot/* "$PKG/"
mv "$PKG"/myiadidot-doc.* "$PKG"/myiadidot-specimen.* "$PKG"/myiadidot-sample.* "$PKG/doc/"
for kind in opentype type1 tfm vf; do
    mkdir -p "$PKG/$kind"; cp -r "$TDS/fonts/$kind/public/myiadidot/." "$PKG/$kind/"
done
mkdir -p "$PKG/enc" "$PKG/map" "$PKG/latex"
cp "$TDS"/fonts/enc/dvips/myiadidot/* "$PKG/enc/"
cp "$TDS"/fonts/map/dvips/myiadidot/* "$PKG/map/"
cp "$TDS"/tex/latex/myiadidot/* "$PKG/latex/"

chmod -R u=rwX,go=rX "$PKG" "$TDS"
(cd "$TDS" && zip -qrX "$OUT/myiadidot.tds.zip" doc fonts tex)
(cd "$OUT" && zip -qrX myiadidot.zip myiadidot myiadidot.tds.zip)
echo "ctan: $OUT/myiadidot.zip"
