import os
"""Build Iodine: Segoe Fluent Icons / Segoe MDL2 Assets code points filled with Fluent UI System Icons (MIT)."""
import json, sys, re, statistics, csv
from fontTools.ttLib import TTFont, newTable
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import ControlBoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
SRC=sys.argv[3]
MAP=sys.argv[1]; OUT=sys.argv[2]
VERSION='1.003'
UPM=2048
B=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','fluent_bases.json')))
fonts={s:TTFont(os.path.join(SRC,'FluentSystemIcons-%s.ttf'%s)) for s in ('Regular','Filled')}
cmaps={s:f.getBestCmap() for s,f in fonts.items()}
gsets={s:f.getGlyphSet() for s,f in fonts.items()}
SIZES=[20,16,24,28,32,48,12,10]
m=json.load(open(MAP))
_ns={'__file__':__file__}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'names.py')).read(),_ns); SLOTS=_ns['slots']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'overrides.py')).read())
for k,v in OVR.items():
    if v is None: m.pop(k,None); continue
    if k not in m and not isinstance(v,dict): continue
    if k not in m:
        _a,_b=SLOTS[int(k,16)]; m[k]=dict(segoe=_a,mdl2=_b,mirror=False)
    if v=='FILLED': m[k]['style']='Filled'; continue
    m[k].update(fluent=v['fluent'],style=v['style'],mirror=v.get('xf')=='mirror',xf=v.get('xf'),how='hand')
for e in m.values(): e.setdefault('xf','mirror' if e['mirror'] else None)
def pick(base,style):
    have={(sz,st):cp for sz,st,cp in B[base]}
    for st in ([style,'Regular','Filled'] if style=='Filled' else ['Regular','Filled']):
        for sz in SIZES:
            if (sz,st) in have: return sz,st,have[(sz,st)]
    return None
glyphs={'.notdef':None,'space':None}; order=['.notdef','space']; cmap={0x20:'space',0xA0:'space'}; info={}
def gname(base,sz,st,xf): return '%s.%s%s'%(base,st.lower(),{'mirror':'.rtl','flipv':'.flipv','rot180':'.rot180','rot90':'.rot90',None:''}[xf])
# Use the median span of the selected open drawings as the optical size.
# Leave half a pixel on each edge at 16 px, including off-curve points.
def span(style, code):
    bounds=ControlBoundsPen(gsets[style])
    gsets[style][cmaps[style][code]].draw(bounds)
    left,bottom,right,top=bounds.bounds
    center=fonts[style]['head'].unitsPerEm/2
    return max(abs(v-center) for v in (left,bottom,right,top))/center

selected={pick(e['fluent'],e['style']) for e in m.values()}
spans={(st,code):span(st,code) for _,st,code in selected - {None}}
typical=statistics.median(spans.values())
for cp,e in sorted(m.items(), key=lambda kv:int(kv[0],16)):
    r=pick(e['fluent'],e['style'])
    if not r: continue
    sz,st,fcp=r
    n=gname(e['fluent'],sz,st,e['xf'])
    if n not in glyphs:
        rec=DecomposingRecordingPen(gsets[st]); gsets[st][cmaps[st][fcp]].draw(rec)
        fit=(1 - 1/16)/max(typical, spans[st,fcp])
        s=fit*UPM/fonts[st]['head'].unitsPerEm
        off=UPM/2*(1-fit)
        pen=TTGlyphPen(None)
        xf=e['xf']
        t={'mirror':(-s,0,0,s,UPM-off,off),'flipv':(s,0,0,-s,off,UPM-off),'rot180':(-s,0,0,-s,UPM-off,UPM-off),'rot90':(0,s,-s,0,UPM-off,off),None:(s,0,0,s,off,off)}[xf]
        tp=TransformPen(pen,t)
        if xf in ('mirror','flipv'):
            from fontTools.pens.reverseContourPen import ReverseContourPen
            rec.replay(ReverseContourPen(tp))
        else: rec.replay(tp)
        glyphs[n]=pen.glyph(); order.append(n)
    cmap[int(cp,16)]=n
    info[cp]=dict(segoe=e['segoe'],mdl2=e['mdl2'],glyph=n,source='%s%d%s'%(e['fluent'],sz,st),transform=e['xf'] or '',how=e['how'])
# Complete Fluent selection first, so replacements cannot change the
# median, shared outlines or assignments of surviving siblings.
from pathlib import Path
source = Path(__file__).resolve().parent
sys.path.insert(0, str(source))
import iodine_inputs as sdk
from iodine_shapes import outline, strike

files, rows, approved, aliases = sdk.load(source, SLOTS)
masks = {}
for name in approved:
    data = files[sdk.drawing(name)]
    glyph = 'sdk.' + name
    masks[glyph] = sdk.svg_mask(data, 20).tobytes()
    glyphs[glyph] = outline(data, UPM)
    order.append(glyph)
    cp = int(rows[name]['codepoint'][2:], 16)
    cmap[cp] = glyph
    segoe, mdl2 = SLOTS[cp]
    info[f'{cp:04X}'] = dict(segoe=segoe, mdl2=mdl2, glyph=glyph, source=name, transform='', how='SDK')
for point, name in aliases.items():
    if name in approved:
        cp = int(point[2:], 16)
        cmap[cp] = 'sdk.' + name
        segoe, mdl2 = SLOTS.get(cp, (None, None))
        info[point[2:]] = dict(segoe=segoe, mdl2=mdl2, glyph=cmap[cp], source=name, transform='', how='SDK' if cp in SLOTS else 'alias')
used = set(cmap.values()) | {'.notdef'}
order = [n for n in order if n in used]
fb=FontBuilder(UPM,isTTF=True)
strike(fb.font, masks)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
g={}
for n in order:
    if n=='.notdef':
        p=TTGlyphPen(None); p.moveTo((256,0));p.lineTo((256,1792));p.lineTo((1792,1792));p.lineTo((1792,0));p.closePath()
        p.moveTo((384,128));p.lineTo((1664,128));p.lineTo((1664,1664));p.lineTo((384,1664));p.closePath(); g[n]=p.glyph()
    elif n=='space': g[n]=TTGlyphPen(None).glyph()
    else: g[n]=glyphs[n]
fb.setupGlyf(g)
fb.setupHorizontalMetrics({n:(UPM if n!='space' else 512,getattr(g[n],'xMin',0)) for n in order})
fb.setupHorizontalHeader(ascent=UPM,descent=0,lineGap=0)
cr='Copyright (c) 2020 Microsoft Corporation (Fluent UI System Icons, MIT License). Copyright (c) 2026 Rizonesoft (Impossible SDK, MIT License). Modifications (c) 2026 Rizonetech / Impossible OS.'
fb.setupNameTable({'copyright':cr,'familyName':'Iodine','styleName':'Regular','uniqueFontIdentifier':'%s;RZNT;Iodine-Regular'%VERSION,
  'fullName':'Iodine Regular','version':'Version %s'%VERSION,'psName':'Iodine-Regular','manufacturer':'Rizonetech / Impossible OS',
  'designer':'Rizonesoft and Microsoft Corporation (icon designs); Rizonetech / Impossible OS (mapping and font)','description':'Icon font for Impossible OS. Private-use symbols from Impossible SDK and Fluent UI System Icons.',
  'vendorURL':'https://rizonetech.com','licenseDescription':files['LICENSE'].decode().replace('Copyright (c) 2026 Rizonesoft', cr),'licenseInfoURL':'https://opensource.org/license/mit'},mac=False)
fb.setupOS2(achVendID='RZNT',usWeightClass=400,usWidthClass=5,fsType=0,fsSelection=0x40,sTypoAscender=UPM,sTypoDescender=0,sTypoLineGap=0,
  usWinAscent=UPM,usWinDescent=0,sxHeight=UPM,sCapHeight=UPM,ulCodePageRange1=1,ulCodePageRange2=0,version=4,usDefaultChar=0,usBreakChar=32,
  ulUnicodeRange1=1,ulUnicodeRange2=0x10000000,ulUnicodeRange3=0,ulUnicodeRange4=0)
fb.setupPost(keepGlyphNames=True,isFixedPitch=1)
fb.setupHead(unitsPerEm=UPM,fontRevision=float(VERSION),created=timestampFromString('Tue Dec 22 15:00:00 2026'),modified=timestampFromString('Tue Dec 22 15:00:00 2026'))
fb.font['head'].flags=0x000B
gasp=newTable('gasp'); gasp.version=1; gasp.gaspRange={0xFFFF:0x000A}; fb.font['gasp']=gasp
from fontTools.ttLib.tables import ttProgram
prep=newTable('prep'); prep.program=ttProgram.Program(); prep.program.fromAssembly(['PUSHW[ ]','511','SCANCTRL[ ]','PUSHB[ ]','4','SCANTYPE[ ]']); fb.font['prep']=prep
fb.font['head'].flags|=0x0008
from fontTools.ttLib.tables.O_S_2f_2 import Panose
os2=fb.font['OS/2']; pn=Panose(); pn.bFamilyType=5; pn.bSerifStyle=0; pn.bWeight=0; pn.bProportion=3
for a in ('bContrast','bStrokeVariation','bArmStyle','bLetterForm','bMidline','bXHeight'): setattr(pn,a,0)
os2.panose=pn
fb.font.recalcBBoxes=True
fb.font.recalcTimestamp=False
fb.save(OUT)
from fontTools.ttLib import TTFont as _T
_f=_T(OUT,recalcTimestamp=False); _f['OS/2'].usWinAscent=max(UPM,_f['head'].yMax); _f['OS/2'].usWinDescent=max(0,-_f['head'].yMin); _f.save(OUT)
json.dump(info,open(sys.argv[4],'w'),indent=1)
print('glyphs',len(order),'slots',len(info))
