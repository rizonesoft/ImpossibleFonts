"""Build Neodymium 1.000 (Impossible OS CJK interface font) from Noto Sans CJK 2.004 (SIL OFL 1.1).

Usage:
  python3 -I build_neodymium.py otc   <in.ttc> <out.ttc>      static or variable OpenType Collection
  python3 -I build_neodymium.py otf   <in.otf> <out.otf> <REG> single-region variable font (for woff2)

Changes
  1. Every name (name table, CFF FontName/FullName/FamilyName/Notice) is rebuilt: "Noto Sans CJK XX"
     becomes "Neodymium XX", "Noto Sans Mono CJK XX" becomes "Neodymium Mono XX". "Noto" is a Google
     trademark and the variable fonts declare "Source" as an Adobe Reserved Font Name, so neither word
     stays in any font name. Copyright notices are kept, with the Rizonetech modification line added.
  2. Each collection gains five "Neodymium UI XX" fonts (JP, KR, SC, TC, HK) with compact line spacing,
     the role Microsoft YaHei UI, Microsoft JhengHei UI, Meiryo UI, Yu Gothic UI and Malgun Gothic play
     on Windows. They share every glyph table with the normal fonts, so they add only a few kilobytes.
"""
import re, sys
from fontTools.ttLib import TTFont, TTCollection

VERSION = 1.000
SUFFIX = " Modifications (c) 2026 Rizonetech / Impossible OS."
UI_ASC, UI_DESC = 1050, -270          # line height 1.32 em (base: 1.448 em)
LIC = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
       "This license is available with a FAQ at: https://openfontlicense.org")

def rename_str(s, ui=False):
    ui_word = "UI " if ui else ""
    ui_ps = "UI" if ui else ""
    s = re.sub(r"NotoSans(Mono)?CJK(jp|kr|sc|tc|hk)",
               lambda m: "Neodymium" + ("Mono" if m.group(1) else ui_ps) + m.group(2).upper(), s)
    s = re.sub(r"NotoSans(Mono)?(JP|KR|SC|TC|HK)",
               lambda m: "Neodymium" + ("Mono" if m.group(1) else ui_ps) + m.group(2), s)
    s = s.replace("Noto Sans Mono CJK ", "Neodymium Mono ").replace("Noto Sans CJK ", "Neodymium " + ui_word)
    s = re.sub(r"Noto Sans (JP|KR|SC|TC|HK)", lambda m: "Neodymium " + ui_word + m.group(1), s)
    return s

def fix_names(f, ui=False):
    name = f['name']; mono = 'Mono' in (name.getDebugName(1) or '')
    desc = ("Neodymium is the Impossible OS CJK interface font for Chinese, Japanese and Korean, a modified "
            "version of the open-source Pan-CJK sans by Adobe and Google (SIL OFL 1.1)."
            + (" UI: compact line spacing for menus and dialogs." if ui else ""))
    name.names = [r for r in name.names if r.platformID != 1]  # Windows records only, as the static OTCs
    if 'fvar' in f and not f['OS/2'].fsSelection & 0x61:  # variable default is named Regular: set REGULAR
        f['OS/2'].fsSelection |= 0x40
    for r in list(name.names):
        i = r.nameID; s = r.toUnicode()
        if i == 0:
            s = s.rstrip() + ("" if SUFFIX.strip() in s else SUFFIX)
        elif i in (7, 11):
            name.removeNames(nameID=i); continue
        elif i == 3:
            ps = rename_str(name.getDebugName(6), ui); s = f"{VERSION:.3f};RZNT;{ps}"
        elif i == 5:
            s = f"Version {VERSION:.3f}"
        elif i == 8:
            s = "Rizonetech / Impossible OS (modifications); original by Adobe and Google"
        elif i == 10:
            s = desc
        elif i == 13:
            s = LIC
        elif i == 14:
            s = "https://openfontlicense.org"
        else:
            s = rename_str(s, ui)
        r.string = s
    for r in name.names:
        assert 'Noto' not in r.toUnicode(), (r.nameID, r.toUnicode())
        if r.nameID not in (0,):
            assert 'Source' not in r.toUnicode(), (r.nameID, r.toUnicode())
    f['head'].fontRevision = VERSION
    f['OS/2'].achVendID = 'RZNT'
    if ui:
        o, h = f['OS/2'], f['hhea']
        o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = UI_ASC, UI_DESC, 0
        o.fsSelection |= 1 << 7                     # USE_TYPO_METRICS
        if o.version < 4: o.version = 4
        h.ascent, h.descent, h.lineGap = UI_ASC, UI_DESC, 0

def fix_cff(f):
    if 'CFF ' not in f: return
    cff = f['CFF '].cff
    cff.fontNames = [rename_str(n) for n in cff.fontNames]
    td = cff.topDictIndex[0]
    for k in ('FullName', 'FamilyName'):
        if hasattr(td, k): setattr(td, k, rename_str(getattr(td, k)))
    if hasattr(td, 'Notice'):
        td.Notice = "Modifications (c) 2026 Rizonetech / Impossible OS. SIL Open Font License 1.1."

def build_otc(src, dst):
    col = TTCollection(src, lazy=True)
    out = []
    for f in col.fonts:
        fix_names(f); fix_cff(f); out.append(f)
    # UI fonts: fresh copies of the five proportional (non-Mono) fonts
    ui = TTCollection(src, lazy=True)
    for f in ui.fonts:
        if 'Mono' in f['name'].getDebugName(1): continue
        fix_names(f, ui=True); fix_cff(f); out.append(f)
    col.fonts = out
    col.save(dst, shareTables=True)
    print(dst, 'fonts:', [f['name'].getDebugName(4) for f in out])

def build_otf(src, dst, reg):
    f = TTFont(src); fix_names(f); fix_cff(f)
    f.save(dst); print(dst, f['name'].getDebugName(1), f['name'].getDebugName(6))

if __name__ == '__main__':
    if sys.argv[1] == 'otc': build_otc(sys.argv[2], sys.argv[3])
    else: build_otf(sys.argv[2], sys.argv[3], sys.argv[4])
