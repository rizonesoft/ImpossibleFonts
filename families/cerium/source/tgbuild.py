"""Shared outline conversion and finishing for TeX Gyre builds."""
import copy
import io
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from respace import plan_scaling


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
