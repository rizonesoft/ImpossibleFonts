"""Germanium 1.100: respace Germanium 1.000 to Georgia's advance widths and line spacing.

usage: python3 -I build_germanium_1100.py GERMANIUM_1000_FONTS_DIR METRICS_DIR OUT_DIR
GERMANIUM_1000_FONTS_DIR holds variable/ (the two 1.000 variable fonts). METRICS_DIR holds the
advance widths and vertical metrics read from Georgia by msmetrics.py (GEORGIA.json, GEORGIAB.json,
GEORGIAI.json, GEORGIAZ.json); no Georgia outline, kerning or other data is used.
Writes OUT/variable/*.ttf, OUT/unhinted/*.ttf, OUT/ttf/*.ttf (ttfautohint) and OUT/build-log-1.100.txt.
"""
import sys, os, io, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.varLib.hvar import add_HVAR
from fontTools.otlLib.builder import buildStatTable
import ttfautohint
import respace as R

FAMILY = "Germanium"
VERSION = "1.100"
VENDOR = "RZNT"
DESCRIPTION = ("Germanium is a modified version of Gelasio (SIL OFL 1.1) for Impossible OS. From version 1.100 every "
               "character it shares with Georgia has Georgia's advance width at the Regular and Bold weights, and "
               "its line spacing matches Georgia's, so it is metric-compatible with Georgia. It adds small capitals "
               "across the weight range, static hinted instances and a few missing characters.")
SOURCES = [("Germanium[wght].ttf", False, "GEORGIA", "GEORGIAB"),
           ("Germanium-Italic[wght].ttf", True, "GEORGIAI", "GEORGIAZ")]
WEIGHTS = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")]


def clone(f):
    b = io.BytesIO(); f.save(b); b.seek(0); return TTFont(b)


def inst(f, w):
    return instancer.instantiateVariableFont(clone(f), {'wght': w})


def set_name(f, nid, s):
    n = f['name']
    for rec in list(n.names):
        if rec.nameID == nid:
            n.names.remove(rec)
    if s is not None:
        n.setName(s, nid, 3, 1, 0x409)


def set_version(f, psn):
    set_name(f, 3, f"{VERSION};{VENDOR};{psn}")
    set_name(f, 5, f"Version {VERSION}")
    set_name(f, 10, DESCRIPTION)
    f['head'].fontRevision = float(VERSION)
    f['head'].modified = int((datetime.datetime.now(datetime.timezone.utc) -
                              datetime.datetime(1904, 1, 1, tzinfo=datetime.timezone.utc)).total_seconds())
    f['OS/2'].achVendID = VENDOR


def build_vf(src, metrics, out_dir, name, ref0n, ref1n, log):
    vf = TTFont(os.path.join(src, 'variable', name))
    ref0 = os.path.join(metrics, ref0n + '.json'); ref1 = os.path.join(metrics, ref1n + '.json')
    i0, i1 = inst(vf, 400), inst(vf, 700)
    o0, o1 = clone(i0), clone(i1)      # untouched copies for the kerning comparison
    plans = []
    for w, i, ref in ((400, i0, ref0), (700, i1, ref1)):
        t, conf, _ = R.load_targets(i, ref)
        p = R.make_plan(i, t)
        sc = R.plan_scaling(i, p)
        R.add_wcorr(i, p)
        ch = sorted(g for g, nw in p['newadv'].items() if nw != i['hmtx'][g][0])
        log.append(f"  wght {w} vs {ref0n if w == 400 else ref1n}: {len(t)} characters targeted, {len(ch)} widths changed"
                   f", scaled: {', '.join(sc) or 'none'}, decomposed: {', '.join(p.get('decomposed', [])) or 'none'}")
        log.append("    changed: " + ' '.join(f"{g} {i['hmtx'][g][0]}->{p['newadv'][g]}" for g in ch))
        log.append("    combining marks kept zero width: " + ' '.join(g for g, *_ in p.get('skipped', [])))
        plans.append(p)
    p0, p1 = plans
    st = R.apply_vf(vf, p0, p1)
    sc = R.scaled_vf_override(vf, o0, o1, p0, p1)
    R.fix_varstore(vf)
    del vf['HVAR']; add_HVAR(vf)
    R.set_vertical(vf, json.load(open(ref0)))
    n0, n1 = inst(vf, 400), inst(vf, 700)
    dL0, dR0 = R.side_changes(o0, n0); dL1, dR1 = R.side_changes(o1, n1)
    kst = R.rekern_vf(vf, dL0, dR0, dL1, dR1)
    R.fix_varstore(vf)
    log.append("  outlines: " + ', '.join(f"{k}: {v}" for k, v in sorted(st.items())))
    log.append("  kerning: " + (', '.join(f"{k}: {v}" for k, v in sorted(kst.items())) or 'no kerned glyph changed'))
    psn = vf['name'].getDebugName(6)
    set_version(vf, psn)
    vf['OS/2'].xAvgCharWidth = avg_from_old(TTFont(os.path.join(src, 'variable', name)), vf)
    out = os.path.join(out_dir, 'variable', name); os.makedirs(os.path.dirname(out), exist_ok=True)
    vf.save(out)
    return out


def avg_from_old(old, new):
    """xAvgCharWidth the way 1.000 had it (Gelasio's own glyphs only), moved by the mean width change
    of those glyphs; small capitals and other added glyphs are left out as before"""
    hm0, hm1 = old['hmtx'].metrics, new['hmtx'].metrics
    gs = [g for g in old.getGlyphOrder() if hm0[g][0] > 0 and '.sc' not in g]
    return int(round(old['OS/2'].xAvgCharWidth + sum(hm1[g][0] - hm0[g][0] for g in gs) / len(gs)))


def make_static(vf_path, weight, wname, italic, out_dir, log, src):
    f = instancer.instantiateVariableFont(TTFont(vf_path), {'wght': weight})
    rib = weight in (400, 700)
    if italic:
        style = 'Italic' if weight == 400 else ('Bold Italic' if weight == 700 else f"{wname} Italic")
    else:
        style = wname
    fam = FAMILY if rib else f"{FAMILY} {wname}"
    sub = style if rib else ('Italic' if italic else 'Regular')
    psn = f"{FAMILY}-{(wname if weight != 400 else '') + ('Italic' if italic else '') or 'Regular'}"
    for n in list(f['name'].names):
        if n.nameID >= 256 or n.nameID in (16, 17, 25):
            f['name'].names.remove(n)
    set_name(f, 1, fam); set_name(f, 2, sub); set_name(f, 4, f"{FAMILY} {style}"); set_name(f, 6, psn)
    set_version(f, psn)
    if not rib:
        set_name(f, 16, FAMILY); set_name(f, 17, style)
    os2 = f['OS/2']; os2.usWeightClass = weight
    sel = os2.fsSelection & ~(0x01 | 0x20 | 0x40)
    if italic: sel |= 0x01
    if weight == 700: sel |= 0x20
    if not italic and weight != 700: sel |= 0x40
    os2.fsSelection = sel
    old = TTFont(os.path.join(src, 'ttf', psn + '.ttf'))
    os2.xAvgCharWidth = avg_from_old(old, f)
    f['head'].macStyle = (0x01 if weight == 700 else 0) | (0x02 if italic else 0)
    if 'STAT' in f: del f['STAT']
    wv = dict(value=weight, name=wname)
    if weight == 400: wv.update(flags=0x2, linkedValue=700)
    iv = dict(value=1, name='Italic') if italic else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
    buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                   elidedFallbackName=2, macNames=False)
    unh = os.path.join(out_dir, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
    f.save(unh)
    hinted = os.path.join(out_dir, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
    data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                   increase_x_height=14, default_script='latn', fallback_script='latn', no_info=True)
    open(hinted, 'wb').write(data)
    h = TTFont(hinted)
    set_name(h, 5, f"Version {VERSION}")
    h['head'].flags |= 1 << 3
    h.save(hinted)
    log.append(f"  static {psn}: hinted")


def main(src, metrics, out_dir):
    log = [f"Germanium {VERSION} build, {datetime.date.today()}"]
    for name, italic, r0, r1 in SOURCES:
        log.append(name)
        vfp = build_vf(src, metrics, out_dir, name, r0, r1, log)
        for w, wn in WEIGHTS:
            make_static(vfp, w, wn, italic, out_dir, log, src)
    open(os.path.join(out_dir, f'build-log-{VERSION}.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:4])
