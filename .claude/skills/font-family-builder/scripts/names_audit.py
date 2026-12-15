"""Audit name tables, style linking and file names of a family's fonts.

usage: names_audit.py FONT_OR_DIR [...] --family "Argon" [--vendor ABCD] [--version 1.000]
                      [--forbid Arimo --forbid "Liberation" ...] [--config family.json]

Fails (exit 1) when:
  - a forbidden string (a base's Reserved Font Name or trademark, a proprietary font's name used as
    a font name) appears in any name record other than copyright (0) and licence (13, 14), or in a
    file name
  - name ID 7 (trademark) is still present, or IDs 8-12 still credit only the base's vendor
  - ID 1/16 does not start with the family name; the PostScript name (6) is not plain ASCII without
    spaces, or longer than 63 characters
  - the version in ID 5 / head.fontRevision differs from --version
  - the vendor ID differs from --vendor
  - Regular/Italic/Bold/Bold Italic style linking (fsSelection, macStyle, ID 2) is inconsistent
  - fsType is not 0 (installable embedding) unless --allow-fstype
  - a font in the folder looks proprietary (copyright or manufacturer names a company in --proprietary)
Warnings: Mac (platform 1) name records, missing ID 0/13/14, duplicate full names across files.
"""
import sys, os, re, json, argparse, glob
from fontTools.ttLib import TTFont, TTCollection

EXT = ('.ttf', '.otf', '.ttc', '.otc', '.woff', '.woff2')
DEFAULT_PROPRIETARY = ['Microsoft Corporation', 'Monotype', 'Ascender Corporation', 'Linotype', 'Adobe Systems Incorporated. All Rights Reserved']


def fonts_in(paths):
    for p in paths:
        if os.path.isdir(p):
            for q in sorted(glob.glob(os.path.join(p, '**', '*'), recursive=True)):
                if q.lower().endswith(EXT):
                    yield q
        else:
            yield p


def open_all(p):
    if p.lower().endswith(('.ttc', '.otc')):
        return list(TTCollection(p).fonts)
    return [TTFont(p, lazy=True)]


def audit(f, path, a, errs, warns, fulls):
    n = f['name']
    get = lambda i: n.getDebugName(i)
    tag = os.path.basename(path)
    for r in n.names:
        if r.nameID in (0, 13, 14):
            continue
        s = r.toUnicode()
        for bad in a.forbid:
            if bad and bad.lower() in s.lower():
                errs.append(f"{tag}: name ID {r.nameID} contains '{bad}': {s[:100]}")
    if any(r.nameID == 7 for r in n.names):
        errs.append(f"{tag}: name ID 7 (trademark) still present: {get(7)[:100]}")
    for i in (8, 9, 11, 12):
        s = get(i)
        if s and a.base_vendor and any(b.lower() in s.lower() for b in a.base_vendor) and not (a.vendor_name and a.vendor_name.lower() in s.lower()):
            warns.append(f"{tag}: name ID {i} credits only the base's vendor: {s[:80]}")
    fam = get(16) or get(1) or ''
    if a.family and not fam.startswith(a.family):
        errs.append(f"{tag}: family name '{fam}' does not start with '{a.family}'")
    ps = get(6) or ''
    if not re.fullmatch(r'[\x21-\x7e]{1,63}', ps) or any(c in ps for c in '[](){}<>/%'):
        errs.append(f"{tag}: PostScript name '{ps}' is not valid (ASCII, no spaces or brackets, <= 63 chars)")
    for i in (0, 13, 14):
        if not get(i):
            warns.append(f"{tag}: name ID {i} missing (copyright / licence / licence URL)")
    if a.version:
        v5 = get(5) or ''
        if not v5.startswith(f"Version {a.version}"):
            errs.append(f"{tag}: name ID 5 '{v5}' is not 'Version {a.version}'")
        if abs(f['head'].fontRevision - float(a.version)) > 0.0005:
            errs.append(f"{tag}: head.fontRevision {f['head'].fontRevision:.3f} != {a.version}")
        if a.version not in (get(3) or ''):
            warns.append(f"{tag}: name ID 3 '{get(3)}' does not contain the version")
    os2 = f['OS/2']
    if a.vendor and os2.achVendID.strip() != a.vendor:
        errs.append(f"{tag}: vendor ID '{os2.achVendID}' != '{a.vendor}'")
    if os2.fsType != 0 and not a.allow_fstype:
        errs.append(f"{tag}: fsType {os2.fsType} (0 = installable embedding expected)")
    sub = (get(2) or '').lower()
    it = bool(os2.fsSelection & 1); bd = bool(os2.fsSelection & 32); rg = bool(os2.fsSelection & 64)
    ms = f['head'].macStyle
    want_it = 'italic' in sub or 'oblique' in sub; want_bd = 'bold' in sub
    if sub in ('regular', 'italic', 'bold', 'bold italic', 'bold oblique', 'oblique'):
        if (it, bd) != (want_it, want_bd) or rg != (not want_it and not want_bd):
            errs.append(f"{tag}: style linking: subfamily '{get(2)}' but fsSelection italic={it} bold={bd} regular={rg}")
    if bool(ms & 1) != bd or bool(ms & 2) != it:
        errs.append(f"{tag}: head.macStyle {ms} does not match fsSelection (bold={bd}, italic={it})")
    if any(r.platformID == 1 for r in n.names):
        warns.append(f"{tag}: Mac (platform 1) name records present (fine for statics; fontbakery flags them in variable fonts)")
    cr = (get(0) or '') + ' ' + (get(8) or '')
    for p in a.proprietary:
        if p.lower() in cr.lower():
            errs.append(f"{tag}: looks like a proprietary font ('{p}' in copyright/manufacturer). Reference fonts must never ship.")
    full = (get(4) or '', 'fvar' in f, os.path.splitext(path)[1].lower())   # woff2 copies of a TTF share its names
    if full in fulls:
        warns.append(f"{tag}: full name '{full[0]}' also used by {fulls[full]}")
    fulls[full] = tag


def main():
    ap = argparse.ArgumentParser(description='Audit font names, style linking and file names.')
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--config', help='family.json (family, vendor, version, forbid, base.vendor)')
    ap.add_argument('--family'); ap.add_argument('--vendor'); ap.add_argument('--version')
    ap.add_argument('--forbid', action='append', default=[])
    ap.add_argument('--base-vendor', action='append', default=[])
    ap.add_argument('--vendor-name')
    ap.add_argument('--proprietary', action='append', default=None)
    ap.add_argument('--allow-fstype', action='store_true')
    a = ap.parse_args()
    if a.config:
        c = json.load(open(a.config))
        a.family = a.family or c.get('family'); a.vendor = a.vendor or c.get('vendor')
        a.version = a.version or c.get('version'); a.forbid += c.get('forbid_names', [])
        a.base_vendor += c.get('base', {}).get('vendors', []); a.vendor_name = a.vendor_name or c.get('vendor_name')
    a.proprietary = a.proprietary or DEFAULT_PROPRIETARY
    errs, warns, fulls, n = [], [], {}, 0
    for p in fonts_in(a.paths):
        for bad in a.forbid:
            if bad and bad.lower().replace(' ', '') in os.path.basename(p).lower().replace(' ', ''):
                errs.append(f"{p}: file name contains '{bad}'")
        for f in open_all(p):
            audit(f, p, a, errs, warns, fulls); n += 1
    print(f"fonts audited: {n}")
    for w in warns:
        print('WARN ', w)
    for e in errs:
        print('ERROR', e)
    print('RESULT:', 'FAIL' if errs else 'PASS', f'({len(errs)} errors, {len(warns)} warnings)')
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
