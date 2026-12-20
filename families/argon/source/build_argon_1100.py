"""Rebuild Argon from the first-stage fonts and verified in-memory measurements."""
import sys, os, io, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.varLib.hvar import add_HVAR
import ttfautohint
import respace as R

FAMILY = "Argon"
VERSION = "1.102"
VENDOR = "RZNT"
DESCRIPTION = ("Argon is the Impossible OS document sans serif, derived from Arimo with additional symbols, "
               "fraction and figure features, a slashed zero and alternate forms for I and l.")
SOURCES = [("Argon[wght].ttf", False, "Argon-Regular", "Argon-Bold"),
           ("Argon-Italic[wght].ttf", True, "Argon-Italic", "Argon-BoldItalic")]
WEIGHTS = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")]


def clone(f):
    b = io.BytesIO(); f.save(b); b.seek(0); return TTFont(b)


def inst(f, w):
    return instancer.instantiateVariableFont(clone(f), {'wght': w})


def set_name(f, nid, s):
    for rec in list(f['name'].names):
        if rec.nameID == nid:
            f['name'].names.remove(rec)
    if s is not None:
        f['name'].setName(s, nid, 3, 1, 0x409)


def fix_names(f, psn):
    """version strings; 1.000 carried two text-replacement slips (a trademark line naming Argon as
    Google's, and a description calling Argon a version of Argon): both are corrected here"""
    set_name(f, 3, f"{VERSION};{VENDOR};{psn}")
    set_name(f, 5, f"Version {VERSION}")
    set_name(f, 7, None)
    set_name(f, 10, DESCRIPTION)
    # vendor URL: the Rizonetech site, as in Titanium (Tinos); 1.000 still pointed at the base's vendor and designer URLs
    set_name(f, 11, "https://rizonetech.com")
    set_name(f, 12, None)
    f['head'].fontRevision = float(VERSION)
    f['head'].modified = int((datetime.datetime.now(datetime.timezone.utc) -
                              datetime.datetime(1904, 1, 1, tzinfo=datetime.timezone.utc)).total_seconds())
    f['OS/2'].achVendID = VENDOR


def avg_from_old(old, new):
    hm0, hm1 = old['hmtx'].metrics, new['hmtx'].metrics
    gs = [g for g in old.getGlyphOrder() if g in hm1 and hm0[g][0] > 0]
    return int(round(old['OS/2'].xAvgCharWidth + sum(hm1[g][0] - hm0[g][0] for g in gs) / len(gs)))


def build_vf(src, metrics, out_dir, name, ref0n, ref1n, log):
    vf = TTFont(os.path.join(src, 'variable', name))
    ref0, ref1 = metrics[ref0n], metrics[ref1n]
    i0, i1 = inst(vf, 400), inst(vf, 700)
    o0, o1 = clone(i0), clone(i1)
    plans = []
    for w, i, ref, rn in ((400, i0, ref0, ref0n), (700, i1, ref1, ref1n)):
        t, conf, _ = R.load_targets(i, ref)
        p = R.make_plan(i, t)
        sc = R.plan_scaling(i, p)
        R.add_wcorr(i, p)
        ch = sorted(g for g, nw in p['newadv'].items() if nw != i['hmtx'][g][0])
        tight = R.sidebearing_report(i, p)
        log.append(f"  wght {w} vs {rn}: {len(t)} glyphs targeted, {len(ch)} widths changed, "
                   f"scaled: {', '.join(sc) or 'none'}, decomposed: {', '.join(p.get('decomposed', [])) or 'none'}")
        plans.append(p)
    p0, p1 = plans
    st = R.apply_vf(vf, p0, p1)
    R.scaled_vf_override(vf, o0, o1, p0, p1)
    R.fix_varstore(vf)
    del vf['HVAR']; add_HVAR(vf)
    R.set_vertical(vf, ref0)
    n0, n1 = inst(vf, 400), inst(vf, 700)
    dL0, dR0 = R.side_changes(o0, n0); dL1, dR1 = R.side_changes(o1, n1)
    kst = R.rekern_vf(vf, dL0, dR0, dL1, dR1)
    R.fix_varstore(vf)
    log.append("  outlines: " + ', '.join(f"{k}: {v}" for k, v in sorted(st.items())))
    log.append("  kerning: " + (', '.join(f"{k}: {v}" for k, v in sorted(kst.items())) or 'no kerned glyph changed'))
    fix_names(vf, vf['name'].getDebugName(6))
    vf['OS/2'].xAvgCharWidth = avg_from_old(TTFont(os.path.join(src, 'variable', name)), vf)
    out = os.path.join(out_dir, 'variable', name); os.makedirs(os.path.dirname(out), exist_ok=True)
    vf.save(out)
    return out


def make_static(vf_path, weight, wname, italic, out_dir, metrics, refn, log, src):
    f = instancer.instantiateVariableFont(TTFont(vf_path), {'wght': weight}, updateFontNames=False)
    psn = f"{FAMILY}-{(wname if weight != 400 else '') + ('Italic' if italic else '') or 'Regular'}"
    old = TTFont(os.path.join(src, 'ttf', psn + '.ttf'))
    # names, STAT, OS/2 style bits and macStyle exactly as the 1.000 static, then the 1.100 fixes
    f['name'] = old['name']
    if 'STAT' in old: f['STAT'] = old['STAT']
    os2 = f['OS/2']
    for a in ('usWeightClass', 'fsSelection', 'panose', 'ulUnicodeRange1', 'ulUnicodeRange2', 'ulUnicodeRange3',
              'ulUnicodeRange4', 'ulCodePageRange1', 'ulCodePageRange2'):
        setattr(os2, a, getattr(old['OS/2'], a))
    f['head'].macStyle = old['head'].macStyle
    f['post'].italicAngle = old['post'].italicAngle
    fix_names(f, psn)
    # line spacing of the matching Arial style (Arial Italic's typo descender differs from the others)
    if refn:
        R.set_vertical(f, metrics[refn])
    os2.xAvgCharWidth = avg_from_old(old, f)
    unh = os.path.join(out_dir, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
    f.save(unh)
    hinted = os.path.join(out_dir, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
    data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hint_composites=True, no_info=True,
                                   default_script='latn', fallback_script='none')
    open(hinted, 'wb').write(data)
    h = TTFont(hinted); set_name(h, 5, f"Version {VERSION}"); h['head'].flags |= 1 << 3; h.save(hinted)
    log.append(f"  static {psn}: hinted")


def main(src, metrics, out_dir):
    log = [f"Argon {VERSION} build, {datetime.date.today()}"]
    for name, italic, r0, r1 in SOURCES:
        log.append(name)
        vfp = build_vf(src, metrics, out_dir, name, r0, r1, log)
        for w, wn in WEIGHTS:
            refn = r1 if w == 700 else r0
            make_static(vfp, w, wn, italic, out_dir, metrics, refn, log, src)


if __name__ == '__main__':
    main(sys.argv[1], METRICS, sys.argv[2])
