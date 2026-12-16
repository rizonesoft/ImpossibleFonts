"""Shared build steps for Iridium, Francium, Barium and Argon Rounded."""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ttfautohint
from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildStatTable
from fontTools.misc.timeTools import timestampNow
from fontTools.ttLib.woff2 import compress as woff2_compress
from respace import load_targets, make_plan, apply_plan, side_changes, rekern_exact, set_vertical, sidebearing_report, \
    plan_scaling, apply_scaling

VERSION = "1.001"
# Creation times of the original open faces, fixed across rebuilds.
CREATED = {
    "Barium-Bold": 3880189548,
    "Barium-BoldCondensed": 3880189557,
    "Barium-BoldSemiCondensed": 3880189552,
    "Barium-Condensed": 3880189555,
    "Barium-Light": 3880189544,
    "Barium-LightCondensed": 3880189553,
    "Barium-LightSemiCondensed": 3880189548,
    "Barium-Regular": 3880189546,
    "Barium-SemiBold": 3880189547,
    "Barium-SemiBoldCondensed": 3880189556,
    "Barium-SemiBoldSemiCondensed": 3880189551,
    "Barium-SemiCondensed": 3880189550,
    "Barium-SemiLight": 3880189545,
    "Barium-SemiLightCondensed": 3880189554,
    "Barium-SemiLightSemiCondensed": 3880189549,
}
URL = 'https://rizonetech.com'
OFL_URL = 'https://openfontlicense.org'
OFL_DESC = 'This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org'


def reload(f):
    bio = io.BytesIO(); f.save(bio); bio.seek(0)
    return TTFont(bio)


def respace(f, record, log, keep=(), scale_cats=None, scale_limit=-40):
    """give every glyph of a reference character the reference's advance width (side bearings shared out), keep
    every kerned pair's gap. Returns (plan, refdata)."""
    f = f
    before = reload(f)
    tg, conf, R = load_targets(f, record)
    plan = make_plan(f, tg, keep=keep)
    rep = sidebearing_report(f, plan)
    scaled = []
    if scale_cats:
        scaled = plan_scaling(f, plan, cats=scale_cats, limit=scale_limit, sb_cap=48)
    stats = apply_plan(f, plan)
    if scale_cats:
        apply_scaling(f, plan)
    dL, dR = side_changes(before, f)
    kst = rekern_exact(f, dL, dR)
    log.append(f"  widths: {len(tg)} glyphs carry the reference characters, {len(plan['newadv'])} advance widths changed"
               + (f", code points sharing one glyph with different widths: {conf}" if conf else ''))
    if scaled:
        log.append("  symbols scaled to fit their new width: " + ', '.join(scaled))
    log.append("  side bearings now tighter than before by more than 30 units: " +
               (', '.join(f'{g} {o}->{n}' for g, o, n, *_ in rep) or 'none'))
    log.append("  kerning: " + ', '.join(f"{k}: {v}" for k, v in sorted(kst.items())))
    return plan, R


def vertical(f, R, log):
    set_vertical(f, R)
    log.append("  Applied reference line metrics")


def set_names(f, *, legacy_family, legacy_style, typo_family, typo_style, ps, weight, italic, width=5,
              copyright, description, designer, manufacturer, licence=OFL_DESC, licence_url=OFL_URL,
              bold_flag=None, full=None):
    nm = f['name']
    keep_ids = {}
    nm.names = []
    rec = {0: copyright, 1: legacy_family, 2: legacy_style, 3: f'{VERSION};RZNT;{ps}',
           4: full or (f'{typo_family} {typo_style}' if typo_style != 'Regular' else typo_family),
           5: f'Version {VERSION}', 6: ps, 8: manufacturer, 9: designer, 10: description, 11: URL,
           13: licence, 14: licence_url}
    if (typo_family, typo_style) != (legacy_family, legacy_style):
        rec[16] = typo_family; rec[17] = typo_style
    for i, s in rec.items():
        nm.setName(s, i, 3, 1, 0x409)
    os2 = f['OS/2']
    os2.achVendID = 'RZNT'; os2.fsType = 0; os2.usWeightClass = weight; os2.usWidthClass = width
    bd = (legacy_style in ('Bold', 'Bold Italic')) if bold_flag is None else bold_flag
    it = italic
    sel = os2.fsSelection & ~(1 | 32 | 64 | (1 << 7))
    sel |= (1 if it else 0) | (32 if bd else 0) | (64 if not it and not bd else 0)
    os2.fsSelection = sel
    f['head'].macStyle = (1 if bd else 0) | (2 if it else 0)
    f['head'].fontRevision = float(VERSION)
    f['head'].created = CREATED[ps]
    f['head'].modified = timestampNow()
    if os2.version < 4:
        os2.version = 4
    if 'post' in f:
        f['post'].italicAngle = f['post'].italicAngle if it else 0


def stat(f, axes):
    """axes: list of (tag, name, value, valuename, elidable)"""
    vals = []
    for tag, name, value, vname, elid in axes:
        v = dict(value=value, name=vname)
        if elid:
            v['flags'] = 0x2
        vals.append(dict(tag=tag, name=name, values=[v]))
    buildStatTable(f, vals, elidedFallbackName=2, macNames=False)


def finish(f, out_dir, ps, log, hint=True):
    """save unhinted, hint with ttfautohint, save TTF and WOFF2. Returns hinted path."""
    f['OS/2'].recalcAvgCharWidth(f)
    unh = os.path.join(out_dir, 'unhinted', ps + '.ttf'); os.makedirs(os.path.dirname(unh), exist_ok=True)
    f.save(unh)
    ttf = os.path.join(out_dir, 'ttf', ps + '.ttf'); os.makedirs(os.path.dirname(ttf), exist_ok=True)
    if hint:
        data = ttfautohint.ttfautohint(in_file=unh, windows_compatibility=True, hinting_range_max=50,
                                       default_script='latn', fallback_script='latn', no_info=True)
        open(ttf, 'wb').write(data)
        h = TTFont(ttf); h['head'].flags |= 1 << 3; h.save(ttf)
        log.append("  hinted with ttfautohint (Windows compatibility on, range 8-50 ppem)")
    else:
        f.save(ttf)
    w2 = os.path.join(out_dir, 'woff2', ps + '.woff2'); os.makedirs(os.path.dirname(w2), exist_ok=True)
    woff2_compress(ttf, w2)
    return ttf


def precondense(f, record, stem, log, keep_frac=0.5, min_sx=0.55, skip=(), split_below=0.9, slant=0.0):
    """Before respacing: a glyph whose reference width leaves less room than keep_frac of its old side bearings
    (scaled to the new width) is condensed horizontally so it fits, and its vertical strokes are thickened back by
    the stroke lost (its own stroke weight times 1-sx) so it keeps its weight. Punctuation and symbols that would
    have to shrink below split_below are partly scaled down evenly (about their middle) instead, so their counters
    stay open. Accented composites keep their components. Sets the advance to the reference width."""
    import unicodedata
    from respace import decompose
    from geom import embolden_xy, stroke_estimate
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    from fontTools.misc.fixedTools import otRound
    tg, conf, R = load_targets(f, record)
    glyf, hm = f['glyf'], f['hmtx'].metrics
    cmap = f.getBestCmap(); rc = {}
    for cp, g in cmap.items():
        rc.setdefault(g, cp)

    def cat(g):
        cp = rc.get(g)
        return unicodedata.category(chr(cp)) if cp is not None else ''
    done = []; evenly = []
    for pass_ in (0, 1):
        for g, t in tg.items():
            if g in skip or g in done:
                continue
            gl = glyf[g]
            if gl.numberOfContours == 0 or cat(g).startswith('M'):
                continue
            if gl.isComposite():
                if pass_ == 0:
                    continue
                cp = rc.get(g)
                dec = unicodedata.decomposition(chr(cp)) if cp is not None else ''
                if not cp or (dec and not dec.startswith('<')) or g.endswith('.sc'):
                    continue   # accented letters: the base was handled, accents may overhang
            gl.recalcBounds(glyf)
            adv = hm[g][0]
            if adv <= 0 or t <= 0:
                continue
            L, Rb, W = gl.xMin, adv - gl.xMax, gl.xMax - gl.xMin
            nL, nR = max(L, 0) * t / adv * keep_frac, max(Rb, 0) * t / adv * keep_frac
            if t - W >= nL + nR - 1:
                continue
            if gl.isComposite():
                decompose(f, g); gl = glyf[g]; gl.recalcBounds(glyf)
            Wt = t - nL - nR
            st = stroke_estimate(f, g) or stem
            st = min(st, stem)
            u = 1.0
            letter = cat(g)[:1] in ('L', 'N')
            raw = Wt / W
            if not letter and raw < split_below:
                u = max(raw, split_below * 0.85) ** 0.5
                u = min(u, 1.0)
            cy = (gl.yMin + gl.yMax) / 2
            Wu, stu = W * u, st * u
            s = (Wt - stu) / (Wu - stu) if Wu > stu * 1.2 else Wt / Wu
            s = max(min_sx, min(1.0, s))
            xs = stu * (1 - s) if Wu > stu * 1.2 else 0
            if not letter:
                xs *= 0.5   # separate parts (dots, quotes, chevrons) need their gaps more than their weight
            # italics: narrow along the slant, so the angle stays
            pts = [((x - y * slant - gl.xMin) * u * s, (y - cy) * u + cy) for x, y in gl.coordinates]
            if xs:
                pts = embolden_xy(pts, gl.endPtsOfContours, xs, 0)
            pts = [(x + y * slant, y) for x, y in pts]
            w2 = max(p[0] for p in pts) - min(p[0] for p in pts)
            off = (t - w2) * (nL / (nL + nR) if nL + nR > 0 else 0.5)
            gl.coordinates = GlyphCoordinates([(otRound(x + off), otRound(y)) for x, y in pts])
            gl.recalcBounds(glyf)
            hm[g] = (t, gl.xMin)
            done.append(g)
            if u < 1:
                evenly.append(g)
    log.append(f"  condensed to fit narrower reference widths (strokes kept at weight): {len(done)} glyphs: " + ' '.join(done))
    if evenly:
        log.append("  of these, partly scaled down evenly so counters stay open: " + ' '.join(evenly))
    return done
