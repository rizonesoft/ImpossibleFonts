"""Writers for Bismuth: BDF, PSF2, Windows .FON (NE + FNT 2.0), pixel-outline TrueType."""
import struct, datetime
from cp437 import CP437

VERSION='1.002'
COPYRIGHT=('Copyright (C) 2020 Dimitar Toshkov Zhekov, with Reserved Font Name "Terminus Font" (12, 16 and 18 pixel cells). '
           'X11 misc-fixed 4x6 and 5x8 by Markus Kuhn and others, public domain (6 and 8 pixel cells). '
           'Modifications (c) 2026 Rizonetech / Impossible OS.')

def bdf(path, W, H, asc, glyphs, family='Bismuth', weight='Medium'):
    names={}
    L=[]
    def add(*a): L.append(' '.join(str(x) for x in a))
    xlfd='-RZNT-%s-%s-R-Normal--%d-%d-75-75-C-%d-ISO10646-1'%(family,weight,H,H*10,W*10)
    add('STARTFONT 2.1'); add('FONT',xlfd); add('SIZE',H,75,75)
    add('FONTBOUNDINGBOX',W,H,0,-(H-asc))
    props=[('FOUNDRY','"RZNT"'),('FAMILY_NAME','"%s"'%family),('WEIGHT_NAME','"%s"'%weight),('SLANT','"R"'),
           ('SETWIDTH_NAME','"Normal"'),('ADD_STYLE_NAME','""'),('PIXEL_SIZE',H),('POINT_SIZE',H*10),
           ('RESOLUTION_X',75),('RESOLUTION_Y',75),('SPACING','"C"'),('AVERAGE_WIDTH',W*10),
           ('CHARSET_REGISTRY','"ISO10646"'),('CHARSET_ENCODING','"1"'),('FONT_ASCENT',asc),('FONT_DESCENT',H-asc),
           ('DEFAULT_CHAR',0xFFFD if 0xFFFD in glyphs else 0x3F),('FONT_VERSION','"%s"'%VERSION),
           ('COPYRIGHT','"%s"'%COPYRIGHT.replace('"',"''")),('NOTICE','"Licensed under the SIL Open Font License 1.1"')]
    add('STARTPROPERTIES',len(props))
    for k,v in props: add(k,v)
    add('ENDPROPERTIES'); add('CHARS',len(glyphs))
    nb=(W+7)//8
    for u in sorted(glyphs):
        P=glyphs[u]
        add('STARTCHAR','uni%04X'%u if u>0x20 else ('space' if u==0x20 else 'uni%04X'%u))
        add('ENCODING',u); add('SWIDTH',int(round(W*1000/H)),0); add('DWIDTH',W,0)
        add('BBX',W,H,0,-(H-asc)); add('BITMAP')
        for r in range(H):
            v=0
            for x in range(W):
                if (x,r) in P: v|=1<<(nb*8-1-x)
            add(('%0'+str(nb*2)+'X')%v)
        add('ENDCHAR')
    add('ENDFONT')
    open(path,'w').write('\n'.join(L)+'\n')

def cp437_glyphs(glyphs):
    return [glyphs.get(u,frozenset()) for u in CP437]

def psf2(path, W, H, glyphs):
    nb=(W+7)//8; cs=nb*H
    data=b''; table=b''
    # extra Unicode code points each CP437 slot also answers for in the console
    ALIAS={0x00B5:[0x03BC],0x00DF:[0x03B2],0x03A9:[0x2126]}   # extra code points a slot also answers for
    for u,P in zip(CP437,cp437_glyphs(glyphs)):
        for r in range(H):
            v=0
            for x in range(W):
                if (x,r) in P: v|=1<<(nb*8-1-x)
            data+=v.to_bytes(nb,'big')
        seq=[u]+[a for a in ALIAS.get(u,[]) if a!=u]
        for c in seq: table+=chr(c).encode('utf-8')
        table+=b'\xff'
    hdr=struct.pack('<IIIIIIII',0x864ab572,0,32,1,256,cs,H,W)
    open(path,'wb').write(hdr+data+table)

def fnt(W,H,asc,glyphs,face='Bismuth',weight=400,copyright='Bismuth 1.002 (c) 2026 Rizonetech. OFL 1.1'):
    """Windows raster font resource, FNT version 2.0, OEM character set, CP437 order 0x00-0xFF."""
    first,last=0,255; n=last-first+1
    cols=(W+7)//8
    hdr_len=118; table_len=(n+1)*4
    bits_off=hdr_len+table_len
    bitmaps=b''; table=b''
    for u,P in zip(CP437,cp437_glyphs(glyphs)):
        table+=struct.pack('<HH',W,bits_off+len(bitmaps))
        for c in range(cols):
            for r in range(H):
                v=0
                for b in range(8):
                    x=c*8+b
                    if x<W and (x,r) in P: v|=0x80>>b
                bitmaps+=bytes([v])
    table+=struct.pack('<HH',0,bits_off+len(bitmaps))   # sentinel entry
    face_off=bits_off+len(bitmaps)
    tail=face.encode('ascii')+b'\0'
    size=face_off+len(tail)
    cpy=copyright.encode('ascii')[:59].ljust(60,b'\0')
    points=max(1,round(H*72/96))
    h=struct.pack('<HI60sHHHHHHHBBBHBHHBHHBBBBHIIIIB',
        0x0200,size,cpy,0,points,96,96,asc,0,0,0,0,0,weight,255,W,H,0x30,W,W,first,last,
        ord('?')-first,0x20-first,cols*2 if cols%2 else cols,0,face_off,0,bits_off,0)
    assert len(h)==118,len(h)
    return h+table+bitmaps+tail

def fon(path, fonts, modname='BISMUTH', desc='Bismuth'):
    """Pack FNT resources into a Windows 16-bit NE .FON container (FONTDIR + FONT resources)."""
    align=4
    def pad(b): return b+b'\0'*((-len(b))%(1<<align))
    # FONTDIR resource
    fd=struct.pack('<H',len(fonts))
    for i,f in enumerate(fonts):
        facepos=struct.unpack_from('<I',f,105)[0]
        face=f[facepos:].split(b'\0')[0]
        fd+=struct.pack('<H',i+1)+f[:0x71]+b'\0'+face+b'\0'
    # DOS stub
    stub_msg=b'This is a Windows font file.\r\n$'
    dos=bytearray(64); dos[0:2]=b'MZ'
    code=b'\x0e\x1f\xba\x0e\x00\xb4\x09\xcd\x21\xb8\x01\x4c\xcd\x21'+stub_msg
    dos=bytes(dos)+code
    dos=dos+b'\0'*((-len(dos))%16)
    ne_off=len(dos)
    dos=bytearray(dos); struct.pack_into('<HHHHHHHHHHHHHH',dos,2,len(dos)%512,(len(dos)+511)//512,0,4,0x10,0xffff,0,0xb8,0,0,0,0x40,0,0)
    struct.pack_into('<I',dos,0x3c,ne_off); dos=bytes(dos)
    # resource table
    ntypes=2
    rt_len=2+ntypes*8+(1+len(fonts))*12+2
    names=b'\x07FONTDIR'
    rt_len_total=rt_len+len(names)+1
    restab=b'\x07'+modname.encode()[:7].ljust(7)+b'\0\0'+b'\0'   # resident names: module name, ordinal 0, end
    restab=bytes([len(modname)])+modname.encode()+b'\0\0'+b'\0'
    modtab=b''; imptab=b'\0'; enttab=b'\0\0'
    ne_len=0x40
    rsrc_off=ne_len
    restab_off=rsrc_off+rt_len_total
    modtab_off=restab_off+len(restab)
    imptab_off=modtab_off+len(modtab)
    enttab_off=imptab_off+len(imptab)
    nres_abs=ne_off+enttab_off+len(enttab)
    nres_desc=('FONTRES 100,96,96 : '+desc).encode()
    nrestab=bytes([len(nres_desc)])+nres_desc+b'\0\0'+b'\0'
    head_end=nres_abs+len(nrestab)
    # place resources after headers, aligned
    pos=head_end+((-head_end)%(1<<align))
    blobs=[]; entries=[]
    for b in [fd]+fonts:
        pb=pad(b); entries.append((pos>>align,len(pb)>>align)); blobs.append(pb); pos+=len(pb)
    rt=struct.pack('<H',align)
    # FONTDIR type, one resource named "FONTDIR" (name offset is relative to the resource table)
    name_off=rt_len
    rt+=struct.pack('<HHI',0x8007,1,0)+struct.pack('<HHHHHH',entries[0][0],entries[0][1],0x0c50,name_off,0,0)
    rt+=struct.pack('<HHI',0x8008,len(fonts),0)
    for i in range(len(fonts)):
        o,l=entries[i+1]; rt+=struct.pack('<HHHHHH',o,l,0x1c30,0x8000|(i+1),0,0)
    rt+=struct.pack('<H',0)+names+b'\0'
    assert len(rt)==rt_len_total
    ne=struct.pack('<2sBBHHIHHHHIIHHHHHHHHIHHHBBHHHH',b'NE',5,10,enttab_off,len(enttab),0,0x8300,0,0,0,0,0,
                   0,0,len(nrestab),0x40,rsrc_off,restab_off,modtab_off,imptab_off,nres_abs,0,align,0,2,0,0,0,0,0x0300)
    assert len(ne)==0x40,len(ne)
    body=dos+ne+rt+restab+modtab+imptab+enttab+nrestab
    assert len(body)==head_end,(len(body),head_end)
    body+=b'\0'*((-len(body))%(1<<align))
    open(path,'wb').write(body+b''.join(blobs))

# ---- pixel-outline TrueType ----
def trace(P):
    """outline of a pixel set as closed contours (clockwise outer, y up), pixel units"""
    edges={}
    def e(a,b):
        if (b,a) in edges: del edges[(b,a)]
        else: edges[(a,b)]=1
    for x,y in P:  # y is up here
        e((x,y),(x,y+1)); e((x,y+1),(x+1,y+1)); e((x+1,y+1),(x+1,y)); e((x+1,y),(x,y))
    out={}
    for a,b in edges: out.setdefault(a,[]).append(b)
    contours=[]
    used=set()
    for start in list(edges):
        if start in used: continue
        cont=[start[0]]; cur=start
        while True:
            used.add(cur); a,b=cur
            if b==cont[0]: break
            nxts=[(b,c) for c in out[b] if (b,c) not in used]
            if len(nxts)>1:
                # where two pixels touch only at a corner, turn right (keeps each contour simple)
                dx,dy=b[0]-a[0],b[1]-a[1]
                right=(dy,-dx)
                nxts.sort(key=lambda ed:0 if (ed[1][0]-b[0],ed[1][1]-b[1])==right else 1)
            cont.append(b); cur=nxts[0]
        # drop collinear points
        pts=cont
        simp=[]
        n=len(pts)
        for i in range(n):
            p0,p1,p2=pts[i-1],pts[i],pts[(i+1)%n]
            if (p1[0]-p0[0])*(p2[1]-p1[1])-(p1[1]-p0[1])*(p2[0]-p1[0])!=0: simp.append(p1)
        contours.append(simp)
    return contours

def ttf(path, W, H, asc, glyphs, family, unit=125):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    upm=unit*H
    order=['.notdef']; cmap={}; gl={}; adv={}
    def name_of(u): return 'space' if u==0x20 else ('uni%04X'%u if u<=0xFFFF else 'u%05X'%u)
    def draw(P):
        pen=TTGlyphPen(None)
        up={(x,asc-1-r) for x,r in P}
        for c in trace(up):
            pen.moveTo((c[0][0]*unit,c[0][1]*unit))
            for p in c[1:]: pen.lineTo((p[0]*unit,p[1]*unit))
            pen.closePath()
        return pen.glyph()
    # .notdef: hollow box
    nd={(x,r) for x in range(W) for r in range(1,H-1) if x in (0,W-1) or r in (1,H-2)} if W>2 else set()
    gl['.notdef']=draw(nd); adv['.notdef']=(W*unit,min([x for x,r in nd],default=0)*unit)
    for u in sorted(glyphs):
        if u==0: continue
        n=name_of(u); order.append(n); cmap[u]=n; gl[n]=draw(glyphs[u]); adv[n]=(W*unit,min([x for x,r in glyphs[u]],default=0)*unit)  # lsb = xMin
    fb=FontBuilder(upm,isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(adv)
    fb.setupHorizontalHeader(ascent=asc*unit,descent=-(H-asc)*unit,lineGap=0)
    ps=family.replace(' ','')+'-Regular'
    fb.setupNameTable({'copyright':COPYRIGHT,'familyName':family,'styleName':'Regular',
        'uniqueFontIdentifier':'%s;RZNT;%s'%(VERSION,ps),'fullName':family+' Regular','psName':ps,
        'version':'Version %s'%VERSION,'manufacturer':'Rizonetech / Impossible OS',
        'designer':'Dimitar Toshkov Zhekov (Terminus Font); Markus Kuhn and X11 contributors (misc-fixed); Rizonetech',
        'description':'Fixed-cell console typeface drawn as pixel outlines. %dx%d pixel cell.'%(W,H),
        'licenseDescription':'This Font Software is licensed under the SIL Open Font License, Version 1.1.',
        'licenseInfoURL':'https://openfontlicense.org'}, mac=False)
    fb.setupOS2(version=4,sTypoAscender=asc*unit,sTypoDescender=-(H-asc)*unit,sTypoLineGap=0,usWinAscent=asc*unit,usWinDescent=(H-asc)*unit,
        achVendID='RZNT',fsType=0,xAvgCharWidth=W*unit,fsSelection=0x40|0x80,usWeightClass=400,
        panose={'bFamilyType':2,'bSerifStyle':0,'bWeight':0,'bProportion':9,'bContrast':0,'bStrokeVariation':0,'bArmStyle':0,'bLetterForm':0,'bMidline':0,'bXHeight':0},
        sxHeight=0,sCapHeight=0,ulCodePageRange1=(1<<31)|1|(1<<30) if False else (1<<31)|1)
    fb.setupPost(isFixedPitch=1,underlinePosition=-(H-asc)*unit//2,underlineThickness=unit)
    fb.setupDummyDSIG() if False else None
    from fontTools.ttLib import newTable
    gasp=newTable('gasp'); gasp.version=1; gasp.gaspRange={0xFFFF:0x000A}; fb.font['gasp']=gasp
    # a small 'prep' program: renderers then use the font's own (TrueType) rasteriser rules instead of
    # an auto-hinter, which would nudge rows at the top of the cell; it also turns on dropout control
    from fontTools.ttLib.tables import ttProgram
    prep=newTable('prep'); prep.program=ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]','511','SCANCTRL[ ]','PUSHB[ ]','4','SCANTYPE[ ]'])
    fb.font['prep']=prep
    fb.font['head'].fontRevision=float(VERSION)
    fb.font['head'].created=fb.font['head'].modified=int((datetime.datetime(2026,12,15)-datetime.datetime(1904,1,1)).total_seconds())
    fb.font.recalcTimestamp = False
    fb.save(path)
