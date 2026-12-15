import os
"""Build Iodine: Segoe Fluent Icons / Segoe MDL2 Assets code points filled with Fluent UI System Icons (MIT)."""
import json, sys, re, statistics, csv
from fontTools.ttLib import TTFont, newTable
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampFromString
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
SRC=os.environ.get('FLUENT_FONTS','fluent-fonts/')
MAP=sys.argv[1]; OUT=sys.argv[2]; SCALE=float(sys.argv[3]) if len(sys.argv)>3 else 7/6
VERSION='1.000'
UPM=2048
B=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','fluent_bases.json')))
fonts={s:TTFont(SRC+'FluentSystemIcons-%s.ttf'%s) for s in ('Regular','Filled')}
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
s=SCALE*UPM/500.0; off=UPM/2*(1-SCALE)
for cp,e in sorted(m.items(), key=lambda kv:int(kv[0],16)):
    r=pick(e['fluent'],e['style'])
    if not r: continue
    sz,st,fcp=r
    n=gname(e['fluent'],sz,st,e['xf'])
    if n not in glyphs:
        rec=DecomposingRecordingPen(gsets[st]); gsets[st][cmaps[st][fcp]].draw(rec)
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
fb=FontBuilder(UPM,isTTF=True)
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
fb.setupHorizontalMetrics({n:(UPM if n!='space' else 512,0) for n in order})
fb.setupHorizontalHeader(ascent=UPM,descent=0,lineGap=0)
cr='Copyright (c) 2020 Microsoft Corporation (Fluent UI System Icons, MIT License). Modifications (c) 2026 Rizonetech / Impossible OS.'
fb.setupNameTable({'copyright':cr,'familyName':'Iodine','styleName':'Regular','uniqueFontIdentifier':'%s;RZNT;Iodine-Regular'%VERSION,
  'fullName':'Iodine Regular','version':'Version %s'%VERSION,'psName':'Iodine-Regular','manufacturer':'Rizonetech / Impossible OS',
  'designer':'Microsoft Corporation (icon designs); Rizonetech / Impossible OS (mapping and font)','description':'Icon font for Impossible OS. Fills the private-use code points that apps use with Segoe Fluent Icons and Segoe MDL2 Assets, drawn from Fluent UI System Icons.',
  'vendorURL':'https://rizonetech.com','licenseDescription':'Licensed under the MIT License. See LICENSE.txt.','licenseInfoURL':'https://opensource.org/license/mit'},mac=False)
fb.setupOS2(achVendID='RZNT',usWeightClass=400,usWidthClass=5,fsType=0,fsSelection=0x40,sTypoAscender=UPM,sTypoDescender=0,sTypoLineGap=0,
  usWinAscent=UPM,usWinDescent=0,sxHeight=UPM,sCapHeight=UPM,ulCodePageRange1=1,ulCodePageRange2=0,version=4,usDefaultChar=0,usBreakChar=32,
  ulUnicodeRange1=1,ulUnicodeRange2=0x10000000,ulUnicodeRange3=0,ulUnicodeRange4=0)
fb.setupPost(keepGlyphNames=True,isFixedPitch=1)
fb.setupHead(unitsPerEm=UPM,fontRevision=float(VERSION),created=timestampFromString('Tue Dec 15 12:00:00 2026'),modified=timestampFromString('Tue Dec 15 12:00:00 2026'))
fb.font['head'].flags=0x000B
gasp=newTable('gasp'); gasp.version=1; gasp.gaspRange={0xFFFF:0x000A}; fb.font['gasp']=gasp
from fontTools.ttLib.tables import ttProgram
prep=newTable('prep'); prep.program=ttProgram.Program(); prep.program.fromAssembly(['PUSHW[ ]','511','SCANCTRL[ ]','PUSHB[ ]','4','SCANTYPE[ ]']); fb.font['prep']=prep
fb.font['head'].flags|=0x0008
fb.font['glyf'].compile(fb.font) if False else None
from fontTools.ttLib.tables.O_S_2f_2 import Panose
os2=fb.font['OS/2']; pn=Panose(); pn.bFamilyType=5; pn.bSerifStyle=0; pn.bWeight=0; pn.bProportion=3
for a in ('bContrast','bStrokeVariation','bArmStyle','bLetterForm','bMidline','bXHeight'): setattr(pn,a,0)
os2.panose=pn
fb.font.recalcBBoxes=True
fb.save(OUT)
from fontTools.ttLib import TTFont as _T
_f=_T(OUT); _f['OS/2'].usWinAscent=max(UPM,_f['head'].yMax); _f['OS/2'].usWinDescent=max(0,-_f['head'].yMin); _f.save(OUT)
json.dump(info,open(OUT.replace('.ttf','-map.json'),'w'),indent=1)
print('glyphs',len(order),'slots',len(cmap)-1)
