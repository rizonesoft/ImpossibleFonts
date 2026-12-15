# Shared helpers from Platinum's build script (build_platinum.py), used as a library by build_tg.py and build_silicon.py.
# Its docstring and defaults describe Platinum; build_tg.py passes its own family settings.
"""Platinum 1.000: TeX Gyre Pagella 2.501 made into a TrueType family with Palatino Linotype's widths and line spacing.

usage: python3 build_platinum.py PAGELLA_OTF_DIR PALATINO_METRICS_DIR OUT_DIR

PAGELLA_OTF_DIR: texgyrepagella-{regular,bold,italic,bolditalic}.otf (TeX Gyre Pagella 2.501, GUST Font License)
PALATINO_METRICS_DIR: PALA.json, PALAB.json, PALAI.json, PALABI.json made by msmetrics.py from your own copy of
Palatino Linotype (advance widths per character and line metrics only; nothing else is read from Palatino
Linotype, and neither its files nor the JSON go into the release).
"""
import copy, sys, os, io, datetime
import ttfautohint
from fontTools.otlLib.builder import buildStatTable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.misc.timeTools import timestampNow
from respace import load_targets, make_plan, plan_scaling, apply_plan, apply_scaling, side_changes, rekern_exact, \
    set_vertical, sidebearing_report
from additions import Builder

VERSION = "1.000"
STYLES = [("regular", "Regular", "PALA", 400), ("italic", "Italic", "PALAI", 400),
          ("bold", "Bold", "PALAB", 700), ("bolditalic", "Bold Italic", "PALABI", 700)]
COPYRIGHT = ("Copyright 2006-2018 for TeX Gyre extensions by B. Jackowski, J.M. Nowacki, et al. (on behalf of TeX "
             "USERS GROUPS). Vietnamese characters were added by Han The Thanh. Modifications (c) 2026 Rizonetech / "
             "Impossible OS.")
DESC = ("Platinum is the Impossible OS book serif for documents that ask for Palatino Linotype. Every character it "
        "shares with Palatino Linotype has Palatino Linotype's advance width, and its line spacing matches, so text "
        "keeps its line breaks. It is a modified version of TeX Gyre Pagella 2.501 (GUST Font License), renamed as "
        "that licence asks, with monotonic Greek, superscripts, subscripts, more fractions and TrueType hinting added. "
        "It is not the original TeX Gyre Pagella and its authors do not support it.")
LICENSE = ("This font is a modified version of TeX Gyre Pagella and is distributed under the GUST Font License "
           "(LaTeX Project Public License 1.3c with the GUST naming request). The unmodified TeX Gyre Pagella is "
           "available from https://www.gust.org.pl/projects/e-foundry/tex-gyre and CTAN.")


def otf_to_ttf(f, max_err=0.5):
    gs = f.getGlyphSet()
    order = f.getGlyphOrder()
    glyf = newTable('glyf'); glyf.glyphOrder = order; glyf.glyphs = {}
    for g in order:
        pen = TTGlyphPen(gs)
        gs[g].draw(Cu2QuPen(pen, max_err, reverse_direction=True))
        glyf.glyphs[g] = pen.glyph()
    del f['CFF ']
    if 'VORG' in f:
        del f['VORG']
    f['loca'] = newTable('loca'); f['glyf'] = glyf
    glyf.compile(f)
    hm = f['hmtx'].metrics
    for g in order:
        gl = glyf[g]
        hm[g] = (hm[g][0], gl.xMin if gl.numberOfContours else 0)
    maxp = newTable('maxp'); f['maxp'] = maxp
    maxp.tableVersion = 0x00010000
    for k in ('maxZones',):
        setattr(maxp, k, 1)
    for k in ('maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs', 'maxStackElements',
              'maxSizeOfInstructions'):
        setattr(maxp, k, 0)
    maxp.maxComponentElements = 0; maxp.numGlyphs = len(order)
    post = f['post']; post.formatType = 2.0; post.extraNames = []; post.mapping = {}
    post.glyphOrder = order
    f.sfntVersion = '\x00\x01\x00\x00'
    head = f['head']; head.glyphDataFormat = 0
    # round-trip so every table is consistent
    b = io.BytesIO(); f.save(b); b.seek(0)
    return TTFont(b)


NO_SCALE = {'fraction', 'fraction.alt', 'radical'}
ALWAYS_SCALE = {'bulletoperator', 'openbullet'}   # round dots: smaller is fine, overlapping is not


def scale_symbols(f, plan):
    """math and other symbols whose Palatino Linotype width is much narrower than Pagella's drawing (Pagella draws
    + = < > and friends 0.76 em wide, Palatino Linotype gives them half an em): scale the outline uniformly so it
    keeps its own side bearings (capped at 48 units, so the operators stay as large as they can; round bullets
    keep their proportional bearings), but only where it shrinks to no less than 60 percent. Narrower targets (the
    integral, the fraction slash) keep their size and overhang, as they do in Palatino Linotype."""
    hm = f['hmtx'].metrics
    allowed = {g: w for g, w in plan['newadv'].items() if g not in NO_SCALE and (w / hm[g][0] >= 0.6 or g in ALWAYS_SCALE)}
    sub = dict(plan); sub['newadv'] = allowed
    out = plan_scaling(f, sub, cats=('So', 'Sm'), limit=-40, sb_cap=48, no_cap=ALWAYS_SCALE)
    plan['scaled'] = sub.get('scaled', {})
    if sub.get('decomposed'):
        plan['decomposed'] = sub['decomposed']
    return out


def repack_greek_caps(f):
    """Greek capitals with tonos and n preceded by apostrophe take Palatino Linotype's narrower widths: put the
    letter back at its own right side bearing and let the tonos or apostrophe sit in the space left of it"""
    glyf, hm = f['glyf'], f['hmtx']
    for g, base in [('uni0386', 'Alpha'), ('uni0388', 'Epsilon'), ('uni0389', 'Eta'), ('uni038A', 'Iota'),
                    ('uni038C', 'Omicron'), ('uni038E', 'Upsilon'), ('uni038F', 'Omega'), ('napostrophe', 'n')]:
        gl = glyf[g]
        bl = glyf[base]; bl.recalcBounds(glyf)
        rsb = hm[base][0] - bl.xMax
        W = hm[g][0]
        comps = gl.components
        letter = [c for c in comps if c.glyphName == base or c.glyphName == f.getBestCmap().get(0x6E)]
        other = [c for c in comps if c not in letter]
        c = letter[0]
        c.x = W - rsb - bl.xMax
        # the mark keeps its left side bearing unless that leaves it more than 40 units from the letter
        o = other[0]; ob = glyf[o.glyphName]; ob.recalcBounds(glyf)
        gl.recalcBounds(glyf)
        hm[g] = (W, gl.xMin)


def flatten_nested(f):
    """Replace a component that is itself a composite by that composite's own components (offsets added),
    so no glyph has nested components. All components here are plain translations."""
    glyf = f['glyf']; done = []
    for g in f.getGlyphOrder():
        gl = glyf[g]
        if not gl.isComposite():
            continue
        changed = True
        while changed:
            changed = False
            new = []
            for c in gl.components:
                sub = glyf[c.glyphName]
                if sub.isComposite():
                    assert not hasattr(c, 'transform')
                    for sc in sub.components:
                        assert not hasattr(sc, 'transform')
                        n = copy.deepcopy(sc); n.x += c.x; n.y += c.y
                        new.append(n)
                    changed = True
                else:
                    new.append(c)
            gl.components = new
            if changed and g not in done:
                done.append(g)
        gl.recalcBounds(glyf)
    return done


def fix_mark_classes(f):
    """Zero-width combining marks (enclosing circles, combining arrows and lines) that Pagella files
    as base glyphs are filed as marks in GDEF, so layout engines treat them as marks."""
    import unicodedata
    cd = f['GDEF'].table.GlyphClassDef.classDefs
    fixed = []
    for c, g in sorted(f.getBestCmap().items()):
        if unicodedata.category(chr(c)) in ('Mn', 'Me') and cd.get(g) != 3 and f['hmtx'][g][0] == 0:
            cd[g] = 3; fixed.append(g)
    return fixed


def set_names(f, style, weight):
    fam = 'Platinum'
    ps = fam + '-' + style.replace(' ', '')
    nm = f['name']
    nm.names = []
    rec = {0: COPYRIGHT, 1: fam, 2: style, 3: f'{VERSION};RZNT;{ps}', 4: f'{fam} {style}', 5: f'Version {VERSION}',
           6: ps, 8: 'Rizonetech / Impossible OS (modifications); GUST e-foundry (original TeX Gyre Pagella)',
           9: 'B. Jackowski, J.M. Nowacki, et al. (TeX Gyre Pagella, after URW Palladio); Impossible OS modifications',
           10: DESC, 11: 'https://rizonetech.com', 13: LICENSE,
           14: 'https://www.latex-project.org/lppl/'}
    for i, s in rec.items():
        nm.setName(s, i, 3, 1, 0x409)   # Windows names only; Mac (platform 1) names are obsolete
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


def main(src, metrics, out):
    os.makedirs(out, exist_ok=True)
    log = [f"Platinum {VERSION} build, {datetime.date.today()}"]
    for fn, style, ref, wt in STYLES:
        f = TTFont(os.path.join(src, f'texgyrepagella-{fn}.otf'))
        f = otf_to_ttf(f)
        b = Builder(f)
        added, mapped = b.build_all()
        log.append(f"\nPlatinum {style}")
        log.append(f"  added {len(added)} glyphs: " + ' '.join(added))
        log.append(f"  existing glyphs given another code point: " + ', '.join(f'U+{c:04X}->{g}' for c, g in mapped))
        scale_upem(f, 2048)
        bio = io.BytesIO(); f.save(bio); bio.seek(0); f = TTFont(bio)
        before = TTFont(io.BytesIO(bio.getvalue()))
        os.makedirs(os.path.join(out, 'prespace'), exist_ok=True)
        before.save(os.path.join(out, 'prespace', f"Platinum-{style.replace(' ', '')}.ttf"))
        tg, conf, refdata = load_targets(f, os.path.join(metrics, ref + '.json'))
        plan = make_plan(f, tg)
        rep = sidebearing_report(f, plan)
        scaled = scale_symbols(f, plan)
        stats = apply_plan(f, plan)
        apply_scaling(f, plan)
        dL, dR = side_changes(before, f)
        kst = rekern_exact(f, dL, dR)
        repack_greek_caps(f)
        flat = flatten_nested(f)
        marks = fix_mark_classes(f)
        set_vertical(f, refdata)
        f['OS/2'].recalcAvgCharWidth(f)
        set_names(f, style, wt)
        log.append(f"  widths from {ref}: {len(tg)} glyphs for Palatino Linotype's characters, "
                   f"{sum(1 for r in plan['reason'].values() if r == 'target')} targeted, "
                   f"{sum(1 for r in plan['reason'].values() if r.startswith('inherit'))} follow their base or source glyph, "
                   f"{len(plan['newadv'])} widths changed")
        log.append("  combining marks kept at zero width: " + ', '.join(g for g, *_ in plan['skipped']))
        if conf:
            log.append(f"  code points sharing a glyph with different widths: {conf}")
        log.append("  zero-width combining marks now filed as marks in GDEF: " + (', '.join(marks) or 'none'))
        log.append("  nested components flattened: " + (', '.join(flat) or 'none'))
        log.append("  scaled symbols: " + (', '.join(scaled) or 'none'))
        log.append("  side bearings now tighter than before by more than 30 units (2048 upm): " +
                   (', '.join(f'{g} {o}->{n}' for g, o, n, *_ in rep) or 'none'))
        log.append("  " + ', '.join(f"{k}: {v}" for k, v in sorted(stats.items())))
        log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
        v = refdata['vert']
        log.append(f"  line metrics: hhea {v['hhea']}, typo {v['typo']}, win {v['win']}, USE_TYPO_METRICS off")
        it = 'Italic' in style
        wv = dict(value=wt, name='Bold' if wt == 700 else 'Regular')
        if wt == 400: wv.update(flags=0x2, linkedValue=700)
        iv = dict(value=1, name='Italic') if it else dict(value=0, name='Roman', flags=0x2, linkedValue=1)
        buildStatTable(f, [dict(tag='wght', name='Weight', values=[wv]), dict(tag='ital', name='Italic', values=[iv])],
                       elidedFallbackName=2, macNames=False)
        psn = f"Platinum-{style.replace(' ', '')}"
        unh = os.path.join(out, 'unhinted', psn + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
        f.save(unh)
        hinted = os.path.join(out, 'ttf', psn + '.ttf'); os.makedirs(os.path.dirname(hinted), exist_ok=True)
        data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                       default_script='latn', fallback_script='latn', no_info=True)
        open(hinted, 'wb').write(data)
        h = TTFont(hinted); h['head'].flags |= 1 << 3; h.save(hinted)
        log.append("  hinted with ttfautohint (Windows compatibility on, range 8-50 ppem)")
    open(os.path.join(out, 'build-log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main(*sys.argv[1:4])
