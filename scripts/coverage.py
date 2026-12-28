"""Report coverage of the target glyphsets and classify what is missing.

    python scripts/coverage.py FONT [--sets GF_Latin_Core ...] [--list]

Each missing character is classified as
  compose   - NFD base and all marks are in the font (or are themselves
              composable), so it can be built from components;
  needmark  - decomposes, but a combining mark is missing;
  draw      - no canonical decomposition (or its base is missing): needs a
              newly drawn base shape.
"""

import argparse
import unicodedata
from collections import defaultdict

import glyphsets
from fontTools.ttLib import TTFont

# Target agreed for Myia Didot (Phase 1). Latin: all GF tiers incl. African and
# Vietnamese, plus standard IPA; Greek up to Pro; basic Cyrillic.
TARGET = [
    "GF_Latin_Kernel",
    "GF_Latin_Core",
    "GF_Latin_Plus",
    "GF_Latin_Vietnamese",
    "GF_Latin_PriAfrican",
    "GF_Latin_African",
    "GF_Latin_Beyond",
    "GF_Phonetics_IPAStandard",
    "GF_Phonetics_APA",
    "GF_Greek_Core",
    "GF_Greek_Plus",
    "GF_Greek_Pro",
    "GF_Cyrillic_Core",
    "Myia_Modifiers",
    "Myia_Subscripts",
    "Myia_CapModifiers",
    "Myia_ExtIPA_Modifiers",
    "Myia_TurnedK",
    "Myia_RomanNumerals",
    "Myia_Livonian",
    "Myia_UralicSmallCaps",
    "Myia_PhoneticExtSingles",
    "Myia_RetroflexHooks",
    "Myia_PalatalHooks",
    "Myia_InsularG",
    "Myia_IPAExtensions",
    "Myia_SpacingModifiers",
    "Myia_ModifierTones",
    "Myia_LatinExtG",
    "Myia_LatinExtB",
    "Myia_LabiodentalFlap",
    "Myia_LatinDescender",
    "Myia_LatinBarred",
    "Myia_LatinStrokedTone",
    "Myia_LatinTopbarTone",
    "Myia_LatinCurl",
    "Myia_LatinHookSwash",
    "Myia_LatinSwashCaps",
    "Myia_LatinMarks",
    "Myia_LatinHwair",
    "Myia_LatinYoghWynn",
    "Myia_LatinToneSix",
    "Myia_LatinMiddleWelsh",
    "Myia_DoubleDotWideO",
]

# Sets of our own beside GF's (phase 11, 2026-12-17): Charis SIL's modifier
# letters whose letter Myia has, made by derive.py's superior recipe
OWN_SETS = {
    "Myia_Modifiers": "ʱʳʴʵʶˢˣˤᵄᵅᵇᵈᵊᵌᵏᵐᵑᵖᵗᵚᵛᵝᵞᵟᵠᵡᶛᶜᶝᶞᶟᶠᶡᶢᶣᶥᶦᶧᶨᶩᶫᶬᶭᶮᶯᶰᶱᶲᶳᶴᶷᶹᶺᶼᶽᶾꟹꭞꭩ",
    # the subscripts (2026-12-17): the same recipe on the inferior figures; ⁽ ⁾ with them
    "Myia_Subscripts": "⁽⁾₍₎ₐₑₒₓₔₕₖₗₘₙₚₛₜᵢᵣᵤᵥⱼᵦᵧᵨᵩᵪ",
    # capital modifier letters whose base Myia has (2026-12-18; ᴯ ᴽ 2026-12-20; excludes ᴻ)
    "Myia_CapModifiers": "ᴬᴭᴮᴯᴽᴰᴱᴲᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁᵂⱽꟲꟳꟴꟸ",
    # extIPA modifier letters U+10781-107B8 whose base Myia has (2026-12-18)
    "Myia_ExtIPA_Modifiers": "𐞁𐞂𐞃𐞄𐞅𐞋𐞌𐞎𐞏𐞑𐞒𐞓𐞔𐞕𐞖𐞗𐞘𐞛𐞞𐞠𐞢𐞣𐞥𐞦𐞨𐞩𐞪𐞯𐞲𐞳𐞴𐞵𐞶𐞷𐞸",
    # turned k case pair (2026-12-18)
    "Myia_TurnedK": "ʞꞰ",
    # roman numerals Ⅰ-ⅿ (U+2160-U+217F, 2026-12-18)
    "Myia_RomanNumerals": "ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩⅪⅫⅬⅭⅮⅯⅰⅱⅲⅳⅴⅵⅶⅷⅸⅹⅺⅻⅼⅽⅾⅿ",
    # Livonian d/D with cedilla (U+1E10-U+1E11, 2026-12-18; deferred from 2026-11-14)
    "Myia_Livonian": "Ḑḑ",
    # Uralic / phonetic small capitals (U+1D00-1D2B, ᴕ 2026-12-20, plus
    # Latin Ext-D/E small caps from .sc and modifiers ᶸ ᴻ; 2026-12-18)
    "Myia_UralicSmallCaps": "ᴀᴁᴃᴄᴕᴆᴇᴊᴋᴌᴍᴎᴏᴐᴘᴙᴚᴛᴜᴠᴡᴢᴣᴦᴧᴨᴩᴪᴫᶸᴻꜰꜱꞯꟺꭥ",
    # Phonetic Extensions derived singles (U+1D00-1D7F plus ⱻ U+2C7B; 9
    # deferred, ᴯ ᴽ ᴕ since added under Myia_CapModifiers/UralicSmallCaps,
    # ᵫ ᴤ 2026-12-20, ᵹ ᴥ ᵜ ᵺ 2026-12-21; 2026-12-18)
    "Myia_PhoneticExtSingles": "ᴂᴈᴉᴑᴒᴓᴔᴖᴗᴝᴞᴟᴤᴥᵆᵎᵔᵕᵙᵜᵷᵸᵹᵫᵺᵼᵿⱻ",
    # ᵹ's capital (Latin Extended-D U+A77D; 2026-12-21, fontbakery case_mapping)
    "Myia_InsularG": "Ᵹ",
    # Phonetic Extensions Supplement retroflex hooks (U+1D8F-1D9A; 2026-12-18)
    "Myia_RetroflexHooks": "ᶏᶐᶑᶒᶓᶔᶕᶖᶗᶘᶙᶚ",
    # Phonetic Extensions Supplement palatal hooks (U+1D80-1D8E, U+1DAA, U+1DB5)
    # plus ƫ (U+01AB, base of ᶵ) and Ᶎ (U+A7C6, uppercase of ᶎ; 2026-12-18)
    "Myia_PalatalHooks": "ƫᶀᶁᶂᶃᶄᶅᶆᶇᶈᶉᶊᶋᶌᶍᶎᶪᶵꟆ",
    # Remaining IPA Extensions (U+0250-02AF, 24 glyphs) plus Ʇ (U+A7B1,
    # uppercase of ʇ; 2026-12-18)
    "Myia_IPAExtensions": "ɷɼɿʅʆʇꞱʓʖʗʚʠʬʭʮʯʣʤʥʦʧʨʩʪʫ",
    # Remaining Spacing Modifier Letters (U+02B0-02FF, 36 glyphs; 2026-12-19)
    "Myia_SpacingModifiers": "ʺʾʿ˂˃˄˅ˍˎˏ˒˓˔˕˖˟˪˫ˬ˭˯˰˱˲˴˵˶˷˸˹˺˻˼˽˾˿",
    # Remaining Modifier Tone Letters (U+A700-A71F excl. existing ꜛ ꜜ, 30 glyphs; 2026-12-19)
    "Myia_ModifierTones": "꜀꜁꜂꜃꜄꜅꜆꜇꜈꜉꜊꜋꜌꜍꜎꜏꜐꜑꜒꜓꜔꜕꜖ꜗꜘꜙꜚꜝꜞꜟ",
    # Latin Extended-G (U+1DF00-1DF1E, 31 glyphs; 2026-12-19..20)
    # Latin Extended-B letters added in phase 11 (2026-12-20)
    "Myia_LatinExtB": "ɃƀȢȣ",
    # the labiodental flap (Latin Extended-C U+2C71; 2026-12-21), the one
    # consonant of the official IPA chart missing
    "Myia_LabiodentalFlap": "ⱱ",
    # the letters with a descender (Latin Extended-C U+2C67-2C6C; 2026-12-21), as Ң Қ
    "Myia_LatinDescender": "ⱧⱨⱩⱪⱫⱬ",
    # the barred and stroked letters (Latin Extended-B and -C; 2026-12-21), as Ƚ Ȼ
    "Myia_LatinBarred": "ⱠⱡɆɇɎɏ",
    # Z and 2 with a stroke, tone two (Latin Extended-B; 2026-12-21), as Ƚ Ǝ
    "Myia_LatinStrokedTone": "ƵƶƻƧƨ",
    # D with topbar, turned delta, tone five (Latin Extended-B; 2026-12-21), as Ƃ ƃ
    "Myia_LatinTopbarTone": "ƋƌƍƼƽ",
    # d l n t with curl, the Sinologists' alveolo-palatals (Latin Extended-B; 2026-12-22), as ɕ ʑ
    "Myia_LatinCurl": "ȡȴȵȶ",
    # z with hook, s and z with swash tail, q with hook tail (Latin Extended-B; 2026-12-22)
    "Myia_LatinHookSwash": "ȤȥȿɀɊɋ",
    # S and Z with swash tail, M with hook, n with long right leg, Latin delta (2026-12-22)
    "Myia_LatinSwashCaps": "ⱾⱿⱮƞȠẟ",
    # long s with diagonal and high stroke, a with right half ring, o with low ring, v with curl (2026-12-22)
    "Myia_LatinMarks": "ẜẝẚⱺⱴ",
    # db and qp digraphs, hwair, half h, turned capital alpha (2026-12-22)
    "Myia_LatinHwair": "ȸȹƕǶⱵⱶⱰ",
    # yogh, wynn, tailless phi, e with notch, turned r with tail (2026-12-22)
    "Myia_LatinYoghWynn": "ȜȝǷƿⱷⱸⱹ",
    # tone six, OI, reversed esh loop, ezh with tail, inverted glottal stop with stroke (2026-12-22)
    "Myia_LatinToneSix": "ƄƅƢƣƪƺƾ",
    # middle-Welsh LL and V, Y with loop (2026-12-22)
    "Myia_LatinMiddleWelsh": "ỺỻỼỽỾỿ",
    # the double-dot wide o, private use until Unicode has it (draft_double_dot_o.py; 2026-12-28)
    "Myia_DoubleDotWideO": "\U000FDD00\U000FDD01",
    "Myia_LatinExtG": "𝼀𝼁𝼂𝼃𝼄𝼅𝼆𝼇𝼈𝼉𝼊𝼋𝼌𝼍𝼎𝼏𝼐𝼑𝼒𝼓𝼔𝼕𝼖𝼗𝼘𝼙𝼚𝼛𝼜𝼝𝼞",
}


def unicodes(gs):
    """The code points of a target set, GF's or our own."""
    if gs in OWN_SETS:
        return [ord(c) for c in OWN_SETS[gs]]
    return glyphsets.unicodes_per_glyphset(gs)


# The common letters: their widths and kerning stay fixed from 1.000 on
# (README.md, "Versions and layout stability"). The alphabets of the languages
# README names; GF's Cyrillic Core also has Kazakh's, so Cyrillic is spelled out.
COMMON_SETS = ["GF_Latin_Core", "GF_Latin_Vietnamese", "GF_Latin_PriAfrican", "GF_Greek_Core", "GF_Greek_Plus"]
COMMON_MORE = (
    "ƏəƉɖƑƒƔɣƲʋǍǎǏǐǑǒ"  # Azerbaijani, Ewe, Lingala
    "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯЁІЇЄҐЎЂЃЅЈЉЊЋЌЏ"
    "абвгдежзийклмнопрстуфхцчшщъыьэюяёіїєґўђѓѕјљњћќџ"
)


def common_letters():
    """The code points of the common letters."""
    cps = {cp for gs in COMMON_SETS for cp in unicodes(gs)}
    return {cp for cp in cps if unicodedata.category(chr(cp)).startswith("L")} | {ord(c) for c in COMMON_MORE}


def classify(cp, have):
    nfd = unicodedata.normalize("NFD", chr(cp))
    if len(nfd) == 1:
        return "draw", nfd
    base, marks = nfd[0], nfd[1:]
    if ord(base) not in have:
        return "draw", nfd
    if all(ord(m) in have for m in marks):
        return "compose", nfd
    return "needmark", nfd


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("font")
    ap.add_argument("--sets", nargs="*", default=TARGET)
    ap.add_argument("--list", action="store_true", help="list every missing character")
    args = ap.parse_args()

    have = set(TTFont(args.font).getBestCmap())
    seen = set()
    totals = defaultdict(int)
    missing_marks = defaultdict(set)
    for gs in args.sets:
        wanted = [u for u in unicodes(gs) if u not in seen]
        seen.update(wanted)
        missing = sorted(u for u in wanted if u not in have)
        buckets = defaultdict(list)
        for u in missing:
            kind, nfd = classify(u, have)
            buckets[kind].append(u)
            totals[kind] += 1
            if kind == "needmark":
                missing_marks[gs].update(ord(m) for m in nfd[1:] if ord(m) not in have)
        print(f"{gs:26} {len(wanted):4} chars, missing {len(missing):4}  "
              + "  ".join(f"{k} {len(v)}" for k, v in sorted(buckets.items())))
        if args.list:
            for kind, us in sorted(buckets.items()):
                for u in us:
                    print(f"    {kind:8} U+{u:04X} {chr(u)}  {unicodedata.name(chr(u), '?')}")
    print("\ntotal missing:", sum(totals.values()), dict(totals))
    marks = set().union(*missing_marks.values()) if missing_marks else set()
    if marks:
        print("marks to draw:", " ".join(f"U+{m:04X}" for m in sorted(marks)))


if __name__ == "__main__":
    main()
