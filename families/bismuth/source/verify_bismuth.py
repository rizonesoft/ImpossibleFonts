"""Read every Bismuth file back and compare its pixels with the glyphs the build made.
Usage: python3 verify_bismuth.py <output folder>"""
import os, sys, struct, gzip, subprocess, tempfile
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from cells import SIZES, build_cell
from cp437 import CP437
from bdflib import read_bdf, pixels
from build_bismuth import ascent

def fon_fonts(path):
    d=open(path,'rb').read()
    ne=struct.unpack_from('<I',d,0x3c)[0]; assert d[ne:ne+2]==b'NE'
    rt=ne+struct.unpack_from('<H',d,ne+0x24)[0]
    shift=struct.unpack_from('<H',d,rt)[0]; p=rt+2; out=[]
    while True:
        t,n=struct.unpack_from('<HH',d,p); p+=8
        if t==0: break
        for i in range(n):
            off,ln,fl,rid=struct.unpack_from('<HHHH',d,p); p+=12
            if t==0x8008: out.append(d[off<<shift:(off<<shift)+(ln<<shift)])
    return out
def fnt_glyphs(f):
    W,H=struct.unpack_from('<HH',f,86); fc,lc=f[95],f[96]
    g={}
    for c in range(fc,lc+1):
        w,off=struct.unpack_from('<HH',f,118+4*(c-fc)); P=set()
        for col in range((w+7)//8):
            for y in range(H):
                b=f[off+col*H+y]
                for bit in range(8):
                    if b&(0x80>>bit) and col*8+bit<w: P.add((col*8+bit,y))
        g[CP437[c]]=frozenset(P)
    face=f[struct.unpack_from('<I',f,105)[0]:].split(b'\0')[0]
    return W,H,g,face

def main(out):
    bad=0; lines=[]
    def ok(cond,msg):
        nonlocal bad
        if not cond: bad+=1
        lines.append(('PASS ' if cond else 'FAIL ')+msg)
    fons=fon_fonts(os.path.join(out,'fonts/fon/Bismuth.fon'))
    ok(len(fons)==len(SIZES),'FON holds %d raster fonts'%len(fons))
    fonmap={}
    for f in fons:
        W,H,g,face=fnt_glyphs(f); fonmap[(W,H)]=(g,face)
    from PIL import ImageFont, Image, ImageDraw
    for W,H in SIZES:
        tag='%dx%d'%(W,H); cp,_=build_cell(W,H,'cp437'); full,_=build_cell(W,H,'full'); asc=ascent(W,H)
        # FON
        g,face=fonmap.get((W,H),({},b''))
        ok(face==b'Bismuth' and all(g.get(u,frozenset())==cp.get(u,frozenset()) for u in CP437),'%s FON: face %s, 256 glyphs match'%(tag,face.decode()))
        # PSF2
        d=gzip.open(os.path.join(out,'fonts/psf/Bismuth-%s.psfu.gz'%tag)).read()
        magic,ver,hs,flags,n,cs,h,w=struct.unpack_from('<IIIIIIII',d,0)
        nb=(w+7)//8; good=(magic==0x864ab572 and n==256 and h==H and w==W)
        for i,u in enumerate(CP437):
            P={(x,r) for r in range(H) for x in range(W) if int.from_bytes(d[hs+i*cs+r*nb:hs+i*cs+r*nb+nb],'big')>>(nb*8-1-x)&1}
            if P!=set(cp.get(u,())): good=False
        tab=d[hs+n*cs:].split(b'\xff')[:256]
        good=good and all(t.decode('utf-8')[0]==chr(u) for t,u in zip(tab,CP437) if t)
        ok(good,'%s PSF2: header, 256 glyphs and Unicode table match'%tag)
        # PCF via pcf2bdf
        with tempfile.TemporaryDirectory() as td:
            raw=gzip.open(os.path.join(out,'fonts/pcf/Bismuth-%s.pcf.gz'%tag)).read()
            open(td+'/a.pcf','wb').write(raw); subprocess.run(['pcf2bdf','-o',td+'/a.bdf',td+'/a.pcf'],check=True)
            props,gl=read_bdf(td+'/a.bdf')
        good=len(gl)==len(full) and all({(x,asc-1-y) for x,y in pixels(gl[u])}==set(full[u]) for u in full)
        ok(good,'%s PCF (and the BDF it was made from): %d glyphs match'%(tag,len(gl)))
        # TTF rendered by FreeType at H pixels, no anti-aliasing
        ttf=os.path.join(out,'fonts/ttf/Bismuth%s-Regular.ttf'%tag)
        import freetype
        mism=[]
        for flags in (freetype.FT_LOAD_RENDER|freetype.FT_LOAD_TARGET_MONO, freetype.FT_LOAD_RENDER|freetype.FT_LOAD_TARGET_MONO|freetype.FT_LOAD_NO_HINTING):
            face=freetype.Face(ttf); face.set_pixel_sizes(0,H)
            for u in full:
                if u==0: continue
                face.load_char(chr(u),flags); bm=face.glyph.bitmap; got=set()
                for r in range(bm.rows):
                    for x in range(bm.width):
                        if bm.buffer[r*bm.pitch+x//8]&(0x80>>(x%8)): got.add((x+face.glyph.bitmap_left,asc-face.glyph.bitmap_top+r))
                if got!=set(full[u]) or face.glyph.advance.x!=W*64: mism.append(u)
        ok(not mism,'%s TTF: FreeType at %d px (hinted and unhinted) draws all %d glyphs pixel-for-pixel with the right advance%s'%(tag,H,len(full),'' if not mism else ' (differs: %s)'%' '.join('U+%04X'%u for u in mism[:12])))
        otb=os.path.join(out,'fonts/otb/Bismuth%s-Regular.otb'%tag)
        if os.path.exists(otb):
            face=freetype.Face(otb); face.select_size(0); mism=[]
            for u in full:
                if u==0: continue
                if not face.get_char_index(u): mism.append(u); continue
                face.load_char(chr(u),freetype.FT_LOAD_RENDER|freetype.FT_LOAD_TARGET_MONO); bm=face.glyph.bitmap; got=set()
                for r in range(bm.rows):
                    for x in range(bm.width):
                        if bm.buffer[r*bm.pitch+x//8]&(0x80>>(x%8)): got.add((x+face.glyph.bitmap_left,asc-face.glyph.bitmap_top+r))
                if got!=set(full[u]) or face.glyph.advance.x!=W*64: mism.append(u)
            ok(not mism and face.size.height//64==H,'%s OTB: FreeType reads the %d px strike, all %d glyphs match%s'%(tag,face.size.height//64,len(full),'' if not mism else ' (differs: %s)'%' '.join('U+%04X'%u for u in mism[:12])))
        r=subprocess.run([sys.executable,'-m','ots',ttf],capture_output=True,text=True)
        ok(r.returncode==0,'%s TTF: OpenType Sanitizer %s'%(tag,(r.stdout+r.stderr).strip() or 'OK'))
    print('\n'.join(lines)); print('failures:',bad)
    return bad
if __name__=='__main__': sys.exit(1 if main(sys.argv[1]) else 0)
