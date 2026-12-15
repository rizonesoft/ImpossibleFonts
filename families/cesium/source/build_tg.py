"""Boron 1.000, Cerium 1.000 and Cesium 2.000: TeX Gyre Bonum and TeX Gyre Schola made into TrueType families with the widths and
line spacing of Bookman Old Style and Century Schoolbook.

usage: python3 build_tg.py boron|cerium|cesium BASE_OTF_DIR REF_METRICS_DIR OUT_DIR

BASE_OTF_DIR: texgyrebonum-*.otf (TeX Gyre Bonum 2.004) or texgyreschola-*.otf (TeX Gyre Schola 2.005), GUST Font
License.
REF_METRICS_DIR: BOOKOS.json, BOOKOSI.json, BOOKOSB.json, BOOKOSBI.json (Bookman Old Style) or CENSCBK.json,
SCHLBKI.json, SCHLBKB.json, SCHLBKBI.json (Century Schoolbook), made by msmetrics.py from your own licensed copies.
They hold advance widths per character and line metrics only; nothing else is read from the Microsoft fonts, and
neither their files nor the JSON go into the release.
"""
import sys, os, io, json, datetime
import ttfautohint
from fontTools.otlLib.builder import buildStatTable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.misc.timeTools import timestampNow
from respace import plan_scaling, load_targets, make_plan, apply_plan, apply_scaling, side_changes, rekern_exact, set_vertical, \
    sidebearing_report
from tgbuild import otf_to_ttf, scale_symbols, NO_SCALE, ALWAYS_SCALE, repack_greek_caps, flatten_nested, fix_mark_classes
from additions_tg import TGBuilder
import wgl4

VERSION = "1.000"   # Cesium sets its own (see FAMILIES)

FAMILIES = {
    'boron': dict(
        family='Boron', base='texgyrebonum', base_name='TeX Gyre Bonum', base_version='2.004', ref_name='Bookman Old Style',
        styles=[("regular", "Regular", "BOOKOS", 400), ("italic", "Italic", "BOOKOSI", 400),
                ("bold", "Bold", "BOOKOSB", 700), ("bolditalic", "Bold Italic", "BOOKOSBI", 700)],
        copyright=("Copyright 2006, 2009 for TeX Gyre extensions by B. Jackowski and J.M. Nowacki (on behalf of TeX "
                   "users groups). Vietnamese characters were added by Han The Thanh. Modifications (c) 2026 "
                   "Rizonetech / Impossible OS."),
        designer='B. Jackowski and J.M. Nowacki (TeX Gyre Bonum, after URW Bookman L); Impossible OS modifications',
        what='the Impossible OS warm, sturdy book serif for documents that ask for Bookman Old Style'),
    'cerium': dict(
        family='Cerium', base='texgyreschola', base_name='TeX Gyre Schola', base_version='2.005', ref_name='Century Schoolbook',
        styles=[("regular", "Regular", "CENSCBK", 400), ("italic", "Italic", "SCHLBKI", 400),
                ("bold", "Bold", "SCHLBKB", 700), ("bolditalic", "Bold Italic", "SCHLBKBI", 700)],
        copyright=("Copyright 2006, 2009 for TeX Gyre extensions by B. Jackowski and J.M. Nowacki (on behalf of TeX "
                   "users groups). Vietnamese characters were added by Han The Thanh. Modifications (c) 2026 "
                   "Rizonetech / Impossible OS."),
        designer='B. Jackowski and J.M. Nowacki (TeX Gyre Schola, after URW Century Schoolbook L); Impossible OS modifications',
        what='the Impossible OS clear, open school and reading serif for documents that ask for Century Schoolbook'),
    'cesium': dict(
        family='Cesium', base='texgyreadventor', base_name='TeX Gyre Adventor', base_version='2.501', ref_name='Century Gothic',
        version='2.000',
        styles=[("regular", "Regular", "GOTHIC", 400), ("italic", "Italic", "GOTHICI", 400),
                ("bold", "Bold", "GOTHICB", 700), ("bolditalic", "Bold Italic", "GOTHICBI", 700)],
        copyright=("Copyright 2007--2018 for TeX Gyre extensions by B. Jackowski, J.M. Nowacki et al. (on behalf of TeX "
                   "Users Groups). Vietnamese characters were added by Han The Thanh. Modifications (c) 2026 "
                   "Rizonetech / Impossible OS."),
        designer='B. Jackowski, J.M. Nowacki et al. (TeX Gyre Adventor, after URW Gothic L); Impossible OS modifications',
        what='the Impossible OS clean geometric sans for documents that ask for Century Gothic'),
}


def add_gdef(f):
    """TeX Gyre fonts ship no GDEF table. Add one that files zero-width combining marks as marks (class 3), the
    ligatures that GSUB makes as ligatures (class 2) and everything else as bases (class 1), so that layout engines
    can treat combining accents as marks. No lookup in the fonts uses mark-skipping flags, so shaping of existing
    features is unchanged."""
    import unicodedata
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import otTables as ot
    cmap = f.getBestCmap(); rev = {}
    for c, g in cmap.items():
        rev.setdefault(g, c)
    hm = f['hmtx'].metrics
    ligs = set()
    for l in f['GSUB'].table.LookupList.Lookup:
        for st in l.SubTable:
            if l.LookupType == 4:
                for k, v in st.ligatures.items():
                    for lig in v:
                        ligs.add(lig.LigGlyph)
    cd = {}
    for g in f.getGlyphOrder():
        if g == '.notdef':
            continue
        c = rev.get(g)
        is_mark = hm[g][0] == 0 and (
            (c is not None and unicodedata.category(chr(c)) in ('Mn', 'Me')) or (c is None and g.endswith('cmb')))
        cd[g] = 3 if is_mark else 2 if g in ligs else 1
    t = newTable('GDEF'); t.table = ot.GDEF(); t.table.Version = 0x00010000
    t.table.GlyphClassDef = ot.GlyphClassDef(); t.table.GlyphClassDef.classDefs = cd
    t.table.AttachList = t.table.LigCaretList = t.table.MarkAttachClassDef = None
    f['GDEF'] = t
    return sum(1 for v in cd.values() if v == 3), sum(1 for v in cd.values() if v == 2)


BASIC_LOW = 'gjpqy(),;[]{}|'
BASIC_HIGH = 'ÀÉÎÖÜ'


def rebalance_win(f, low_chars=None):
    """If the basic descenders go below the reference win descent, move the win limits down by the
    difference, keeping their total (and so the line spacing in Windows apps). Only done when the
    common accented capitals still fit under the new win ascent."""
    from fontTools.pens.boundsPen import BoundsPen
    import math
    gs = f.getGlyphSet(); cm = f.getBestCmap(); o = f['OS/2']

    def bnd(ch):
        bp = BoundsPen(gs); gs[cm[ord(ch)]].draw(bp); return bp.bounds
    low = min(bnd(c)[1] for c in (low_chars or BASIC_LOW))
    high = max(bnd(c)[3] for c in BASIC_HIGH)
    if -low <= o.usWinDescent:
        return None
    total = o.usWinAscent + o.usWinDescent
    desc = int(math.ceil(-low)); asc = total - desc
    if asc < high:
        return None
    old = (o.usWinAscent, o.usWinDescent)
    o.usWinAscent, o.usWinDescent = asc, desc
    return old, (asc, desc)


def draw_notdef(f):
    """TeX Gyre's .notdef is blank, so a missing character would show as nothing. Draw the usual empty box, at
    cap height, so missing characters are visible."""
    import shapes as S
    gs = f.getGlyphSet()
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); gs[f.getBestCmap()[ord('H')]].draw(bp); cap = bp.bounds[3]
    st = max(60, round(f['OS/2'].yStrikeoutSize or 100))
    adv = round(cap * 0.75); x0, x1 = round(adv * 0.1), round(adv * 0.9)
    p = S.diff(S.rect(x0, 0, x1, cap), S.rect(x0 + st, st, x1 - st, cap - st))
    gl = S.to_glyph(p, gs)
    f['glyf'].glyphs['.notdef'] = gl; gl.recalcBounds(f['glyf'])
    f['hmtx'].metrics['.notdef'] = (adv, x0)


REPACKED = {'uni0386', 'uni0388', 'uni0389', 'uni038A', 'uni038C', 'uni038E', 'uni038F', 'napostrophe'}  # repack_greek_caps
SQUEEZE = 82   # 4% of the em (2048 units): how far a respaced glyph may newly overlap its neighbours


def squeeze_policy(f, plan):
    """Bookman Old Style and Century Schoolbook give some characters much less room than TeX Gyre draws them in.
    Moving only the side bearings would make those glyphs run into their neighbours. Returns
    (keep, scale, stretch): letters that keep their own TeX Gyre width (the reference width would make them
    collide), symbols that are scaled down uniformly to fit, and dashes that are shortened to fit."""
    import unicodedata
    from respace import xbounds
    hm = f['hmtx'].metrics
    rc = {}
    for cp, g in f.getBestCmap().items():
        rc.setdefault(g, cp)
    keep, scale, stretch = set(), set(), set()
    for g, new in plan['newadv'].items():
        if new >= hm[g][0]:
            continue
        b = xbounds(f, g)
        if b is None:
            continue
        old = hm[g][0]; d = plan['dx'][g]
        osum = b[0] + old - b[1]
        nsum = (b[0] + d) + (new - (b[1] + d))
        if nsum >= min(osum, 0) - SQUEEZE:
            continue
        cp = rc.get(g)
        cat = unicodedata.category(chr(cp)) if cp is not None else 'L'
        if g in NO_SCALE or g in REPACKED:
            continue
        if cat.startswith('L') and cat != 'Lm':
            keep.add(g)
        elif cat == 'Pd':
            stretch.add(g)
        else:
            scale.add(g)
    return keep, scale, stretch


def stretch_dash(f, g, sb_ratio):
    """shorten a dash horizontally so its ink fits its new advance, keeping its thickness"""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    glyf, hm = f['glyf'], f['hmtx']
    gl = glyf[g]; gl.recalcBounds(glyf)
    adv = hm[g][0]; W = gl.xMax - gl.xMin
    sb = round(adv * sb_ratio); nW = adv - 2 * sb
    sx = nW / W
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs = f.getGlyphSet()
    rec = DecomposingRecordingPen(gs); gs[g].draw(rec)   # outlines, not a scaled component
    pen = TTGlyphPen(None)
    rec.replay(TransformPen(pen, (sx, 0, 0, 1, sb - gl.xMin * sx, 0)))
    ng = pen.glyph(); ng.coordinates.toInt(); glyf[g] = ng; ng.recalcBounds(glyf)
    hm[g] = (adv, ng.xMin)


def set_names(f, cfg, style, weight):
    fam = cfg['family']
    ps = fam + '-' + style.replace(' ', '')
    desc = (f"{fam} is {cfg['what']}. Every character it shares with {cfg['ref_name']} has {cfg['ref_name']}'s "
            f"advance width, and its line spacing matches, so text keeps its line breaks. It is a modified version of "
            f"{cfg['base_name']} {cfg['base_version']} (GUST Font License), renamed as that licence asks, with monotonic "
            f"Greek, fractions, superscripts, box drawing, block elements, symbols and TrueType hinting added. It is not "
            f"the original {cfg['base_name']} and its authors do not support it.")
    lic = (f"This font is a modified version of {cfg['base_name']} and is distributed under the GUST Font License "
           f"(LaTeX Project Public License 1.3c with the GUST naming request). The unmodified {cfg['base_name']} is "
           f"available from https://www.gust.org.pl/projects/e-foundry/tex-gyre and CTAN.")
    nm = f['name']
    nm.names = []
    rec = {0: cfg['copyright'], 1: fam, 2: style, 3: f'{VERSION};RZNT;{ps}', 4: f'{fam} {style}', 5: f'Version {VERSION}',
           6: ps, 8: f"Rizonetech / Impossible OS (modifications); GUST e-foundry (original {cfg['base_name']})",
           9: cfg['designer'], 10: desc, 11: 'https://rizonetech.com', 13: lic, 14: 'https://www.latex-project.org/lppl/'}
    for i, s in rec.items():
        nm.setName(s, i, 3, 1, 0x409)
    os2 = f['OS/2']
    os2.achVendID = 'RZNT'; os2.fsType = 0; os2.usWeightClass = weight
    it = 'Italic' in style; bd = weight == 700
    sel = os2.fsSelection & ~(1 | 32 | 64)
    sel |= (1 if it else 0) | (32 if bd else 0) | (64 if not it and not bd else 0)
    os2.fsSelection = sel
    f['head'].macStyle = (1 if bd else 0) | (2 if it else 0)
    f['head'].fontRevision = float(VERSION)
    f['head'].created = f['head'].modified = timestampNow()
    if os2.version < 4:
        os2.version = 4


def main(key, src, metrics, out):
    global VERSION
    cfg = FAMILIES[key]; fam = cfg['family']
    VERSION = cfg.get('version', VERSION)
    os.makedirs(out, exist_ok=True)
    log = [f"{fam} {VERSION} build, {datetime.date.today()}, from {cfg['base_name']} {cfg['base_version']}"]
    for fn, style, ref, wt in cfg['styles']:
        f = TTFont(os.path.join(src, f"{cfg['base']}-{fn}.otf"))
        f = otf_to_ttf(f)
        nmark, nlig = add_gdef(f)
        b = TGBuilder(f)
        added, mapped = b.build_all()
        cyr = []
        if key == 'cesium':
            import cyrillic
            cyr = cyrillic.add(b, {int(k): v for k, v in json.load(open(os.path.join(metrics, ref + '.json')))['widths'].items()})
            added = [g for g in added if g not in cyr]
        log.append(f"\n{fam} {style}")
        log.append(f"  new GDEF table: {nmark} combining marks filed as marks, {nlig} ligatures as ligatures")
        log.append(f"  added {len(added)} glyphs from the font's own parts: " + ' '.join(added))
        if cyr:
            log.append(f"  Cyrillic: {len(cyr)} letters drawn from Adventor's own Latin, small caps, Greek and figures")
        if mapped:
            log.append("  existing glyphs given another code point: " + ', '.join(f'U+{c:04X}->{g}' for c, g in mapped))
        scale_upem(f, 2048)
        bio = io.BytesIO(); f.save(bio); bio.seek(0); f = TTFont(bio)
        before = TTFont(io.BytesIO(bio.getvalue()))
        psn = f"{fam}-{style.replace(' ', '')}"
        os.makedirs(os.path.join(out, 'prespace'), exist_ok=True)
        before.save(os.path.join(out, 'prespace', psn + '.ttf'))
        tg, conf, refdata = load_targets(f, os.path.join(metrics, ref + '.json'))
        plan = make_plan(f, tg)
        keep, sq_scale, stretch = squeeze_policy(f, plan)
        if keep:
            plan = make_plan(f, tg, keep=keep)
            k2, sq_scale, stretch = squeeze_policy(f, plan)
            assert not k2, k2
        rep = sidebearing_report(f, plan)
        scaled = scale_symbols(f, plan)
        # symbols that would still collide after the Platinum rule: scaled to fit as well
        extra = {g: w for g, w in plan['newadv'].items() if g in sq_scale and g not in plan.get('scaled', {})}
        if extra:
            sub = dict(plan); sub['newadv'] = extra
            more = plan_scaling(f, sub, cats=('So', 'Sm', 'Sc', 'Po', 'Lm', 'Sk', 'No'), limit=10 ** 9, sb_cap=48,
                                no_cap=ALWAYS_SCALE)
            plan['scaled'].update(sub['scaled'])
            if sub.get('decomposed'):
                plan['decomposed'] = plan.get('decomposed', []) + sub['decomposed']
            scaled = sorted(set(scaled) | set(more))
        dash_sb = {}
        for g in stretch:
            b = TTFont.__getitem__(f, 'glyf')[g]; b.recalcBounds(f['glyf'])
            dash_sb[g] = b.xMin / f['hmtx'][g][0]
        stats = apply_plan(f, plan)
        apply_scaling(f, plan)
        for g in stretch:
            stretch_dash(f, g, max(dash_sb[g], 0.04))
        if key == 'cesium':
            import cesium_post
            ligw = cesium_post.ligatures_to_dlig(f, before)
        dL, dR = side_changes(before, f)
        kst = rekern_exact(f, dL, dR)
        if key == 'cesium':
            dnom = cesium_post.fractions_and_figures(f)
            import cyrillic_post
            ck, ca, cc = cyrillic_post.finish(f, cyr)
            log.append(f"  Cyrillic kerning: {ck} pairs, from the Latin letters with the same sides (ink gaps kept); "
                       f"accent anchors for {ca} base entries; {cc} capitals added to capital spacing")
            ven = cesium_post.venda(f)
            if f['post'].italicAngle:
                import math
                f['hhea'].caretSlopeRise = 2048
                f['hhea'].caretSlopeRun = round(2048 * math.tan(math.radians(-f['post'].italicAngle)))
            log.append("  Venda letters added (letter + circumflex below, split again by ccmp): " + ' '.join(ven))
            log.append("  ligatures moved from liga (on by default) to dlig (optional), so default text has Century "
                       "Gothic's line lengths: " + ', '.join(ligw))
            log.append("  frac replaced with a contextual one (any figures around a slash); numr, dnom, sups, subs, sinf "
                       "and ordn added; denominator figures added: " + ' '.join(dnom))
        repack_greek_caps(f)
        flat = flatten_nested(f)
        marks = fix_mark_classes(f)
        set_vertical(f, refdata)
        rebal = rebalance_win(f)
        rebal_letters = False
        if rebal is None and key == 'cesium':
            # Cesium Bold: the brackets reach further down than Century Gothic's win limits allow and the accented
            # capitals leave no room to move them, so cover the descending letters at least
            rebal = rebalance_win(f, 'gjpqy'); rebal_letters = rebal is not None
        widths = {int(k): v for k, v in refdata['widths'].items()}
        drawn = wgl4.add_all(f, widths, (f['OS/2'].usWinAscent, f['OS/2'].usWinDescent))
        draw_notdef(f)
        f['OS/2'].recalcAvgCharWidth(f)
        set_names(f, cfg, style, wt)
        log.append(f"  widths from {ref}: {len(tg)} glyphs for {cfg['ref_name']}'s characters, "
                   f"{sum(1 for r in plan['reason'].values() if r == 'target')} targeted, "
                   f"{sum(1 for r in plan['reason'].values() if r.startswith('inherit'))} follow their base or source glyph, "
                   f"{len(plan['newadv'])} widths changed")
        log.append(f"  {len(drawn)} WGL4 shapes drawn new at {cfg['ref_name']}'s widths: " + ' '.join(drawn))
        log.append("  glyphs left at their own width (zero-width marks and the letters below): " + ', '.join(g for g, *_ in plan['skipped']))
        if conf:
            log.append(f"  code points sharing a glyph with different widths: {conf}")
        log.append("  zero-width combining marks now filed as marks in GDEF: " + (', '.join(marks) or 'none'))
        log.append("  nested components flattened: " + (', '.join(flat) or 'none'))
        log.append("  keep their own width (the reference width would make them run into their neighbours): " +
                   (', '.join(sorted(keep)) or 'none'))
        log.append("  dashes shortened to fit: " + (', '.join(sorted(stretch)) or 'none'))
        log.append("  scaled symbols: " + (', '.join(scaled) or 'none'))
        log.append("  side bearings now tighter than before by more than 30 units (2048 upm): " +
                   (', '.join(f'{g} {o}->{n}' for g, o, n, *_ in rep) or 'none'))
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        v = refdata['vert']
        win = [f['OS/2'].usWinAscent, f['OS/2'].usWinDescent]
        log.append(f"  line metrics: hhea {v['hhea']}, typo {v['typo']}, win {win}, USE_TYPO_METRICS off")
        if rebal:
            log.append(f"  win limits moved down from {list(rebal[0])} to {list(rebal[1])} (same total, so the same line spacing), "
                       f"so the basic descenders ({'gjpqy' if rebal_letters else BASIC_LOW}) are not cut off in older Windows apps")
        it = 'Italic' in style
        wv = dict(value=wt, name='Bold' if wt == 700 else 'Regular')
        if wt == 400: wv.update(flags=0x2, linkedValue=700)
        iv = dict(value=1, name='Italic') if it else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
        buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                       elidedFallbackName=2, macNames=False)
        unh = os.path.join(out, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
        f.save(unh)
        hinted = os.path.join(out, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
        data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                       default_script='latn', fallback_script='latn', no_info=True)
        open(hinted, 'wb').write(data)
        h = TTFont(hinted); h['head'].flags |= 1 << 3; h.save(hinted)
        log.append("  .notdef drawn as an empty box (TeX Gyre's is blank)")
        log.append("  hinted with ttfautohint (Windows compatibility on, range 8-50 ppem)")
    open(os.path.join(out, 'build-log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:5])
