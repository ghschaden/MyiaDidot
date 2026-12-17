#!/bin/sh
# ctan.sh: the CTAN upload, prepared, not published (make ctan).
#
# Writes build/ctan/myiadidot.zip: myiadidot/ (README, OFL, the OTFs, the
# pdfLaTeX support made by autoinst: Type 1, TFM/VF, enc, map, .fd, .sty,
# and the samples in doc/: pdfLaTeX, and LuaLaTeX's features) and
# myiadidot.tds.zip for TeX distributions.
# Ends by compiling the sample with pdflatex against the built tree and
# failing unless every font in it is an embedded Type 1 MyiaDidot.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/build/ctan
TDS=$OUT/tds
PKG=$OUT/myiadidot
rm -rf "$OUT"
mkdir -p "$TDS" "$PKG/doc" "$OUT/work"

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

mkdir -p "$TDS/fonts/opentype/public/myiadidot" "$TDS/doc/fonts/myiadidot"
cp "$ROOT"/fonts/otf/MyiaDidot-*.otf "$TDS/fonts/opentype/public/myiadidot/"

# The sample, compiled with pdflatex on the built tree only.
cp "$ROOT/ctan/myiadidot-sample.tex" "$OUT/work/"
(cd "$OUT/work" && TEXMFHOME="$TDS" pdflatex -halt-on-error \
    -interaction=nonstopmode -jobname=myiadidot-sample \
    '\pdfmapfile{+MyiaDidot.map}\input{myiadidot-sample}' >/dev/null) \
    || { grep -A3 '^!' "$OUT/work/myiadidot-sample.log"; exit 1; }
fonts=$(pdffonts "$OUT/work/myiadidot-sample.pdf" | tail -n +3)
echo "$fonts" | awk '$2 != "Type" || $3 != "1" || $1 !~ /\+MyiaDidot-/ || $(NF-3) != "yes" {bad=1; print "ctan: not an embedded MyiaDidot Type 1: " $0} END {exit bad}'

# The LuaLaTeX features sheet, on the OTFs; \texttt may be Latin Modern Mono.
cp "$ROOT/ctan/myiadidot-lualatex.tex" "$OUT/work/"
(cd "$OUT/work" && TEXMFHOME="$TDS" lualatex -halt-on-error \
    -interaction=nonstopmode myiadidot-lualatex.tex >/dev/null) \
    || { grep -A3 '^!' "$OUT/work/myiadidot-lualatex.log"; exit 1; }
pdffonts "$OUT/work/myiadidot-lualatex.pdf" | tail -n +3 | awk '$1 !~ /\+(MyiaDidot|DejaVuSansMono)/ || $(NF-3) != "yes" {bad=1; print "ctan: unexpected font: " $0} END {exit bad}'

cp "$ROOT/ctan/README.md" "$ROOT/OFL.txt" "$ROOT/FONTLOG.txt" "$TDS/doc/fonts/myiadidot/"
cp "$OUT/work/myiadidot-sample.tex" "$OUT/work/myiadidot-sample.pdf" "$TDS/doc/fonts/myiadidot/"
cp "$OUT/work/myiadidot-lualatex.tex" "$OUT/work/myiadidot-lualatex.pdf" "$TDS/doc/fonts/myiadidot/"

# The package folder: the same files, flat by kind, as CTAN lists them.
cp "$TDS"/doc/fonts/myiadidot/* "$PKG/"
mv "$PKG"/myiadidot-sample.* "$PKG"/myiadidot-lualatex.* "$PKG/doc/"
for kind in opentype type1 tfm vf; do
    mkdir -p "$PKG/$kind"; cp -r "$TDS/fonts/$kind/public/myiadidot/." "$PKG/$kind/"
done
mkdir -p "$PKG/enc" "$PKG/map" "$PKG/latex"
cp "$TDS"/fonts/enc/dvips/myiadidot/* "$PKG/enc/"
cp "$TDS"/fonts/map/dvips/myiadidot/* "$PKG/map/"
cp "$TDS"/tex/latex/myiadidot/* "$PKG/latex/"

(cd "$TDS" && zip -qrX "$OUT/myiadidot.tds.zip" doc fonts tex)
(cd "$OUT" && zip -qrX myiadidot.zip myiadidot myiadidot.tds.zip)
echo "ctan: $OUT/myiadidot.zip"
