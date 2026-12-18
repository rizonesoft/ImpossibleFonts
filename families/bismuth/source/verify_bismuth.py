"""Read every Bismuth file back and compare its pixels with the glyphs the build made.
Usage: python3 verify_bismuth.py <output folder>"""
import hashlib
import os, sys, struct, gzip, subprocess
from pathlib import Path
from io import BytesIO
import freetype
from fontTools.ttLib import TTFont
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from cells import SIZES, build_cell
from cp437 import CP437
from bdflib import read_bdf, pixels
from build_bismuth import ascent

def fon_fonts(path):
    d=Path(path).read_bytes()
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
        if w != W: raise ValueError("wrong FNT advance")
        g[CP437[c]]=frozenset(P)
    face=f[struct.unpack_from('<I',f,105)[0]:].split(b'\0')[0]
    return W,H,g,face

def strike(data, kind, full, width, height, asc):
    scalable = kind in ("ttf", "woff2")
    if kind == "woff2":
        output = BytesIO()
        with TTFont(BytesIO(data)) as font:
            font.flavor = None
            font.save(output)
        data = output.getvalue()
    face = freetype.Face(BytesIO(data))
    modes = [freetype.FT_LOAD_RENDER | freetype.FT_LOAD_TARGET_MONO]
    expected = set(full)
    if scalable:
        # The outline formats omit the null control. Slot zero is blank in the raster formats.
        expected.remove(0)
        face.set_pixel_sizes(0, height)
        modes.append(modes[0] | freetype.FT_LOAD_NO_HINTING)
    else:
        if face.num_fixed_sizes != 1:
            return False
        face.select_size(0)
    if {u for u, index in face.get_chars() if index} != expected or face.size.height != height * 64:
        return False
    for flags in modes:
        for u in expected:
            face.load_char(u, flags)
            slot = face.glyph
            bitmap = slot.bitmap
            raw = bytes(bitmap.buffer)
            points = {(x + slot.bitmap_left, asc - slot.bitmap_top + y)
                      for y in range(bitmap.rows) for x in range(bitmap.width)
                      if raw[y * bitmap.pitch + x // 8] & (128 >> (x % 8))}
            if points != set(full[u]) or slot.advance.x != width * 64:
                return False
    return True


def main(out):
    bad=0; lines=[]
    def ok(cond,msg):
        nonlocal bad
        if not cond: bad+=1
        lines.append(('PASS ' if cond else 'FAIL ')+msg)
    # Digest of the ordered Unicode table in the v2.007 8x8 PSF, including aliases.
    aliases = {0x00B5: "μ", 0x00DF: "β", 0x03A9: "Ω"}
    expected = b"".join((chr(u) + aliases.get(u, "")).encode() + b"\xff" for u in CP437)
    ok(hashlib.sha256(expected).hexdigest() ==
       "7bea257b827a2f271e147bf4c2bf0a4d8cbfab6f4ae7363f83af73ac94259b12",
       "CP437 source and aliases match v2.007")
    fons=fon_fonts(os.path.join(out,'fonts/fon/Bismuth.fon'))
    ok(len(fons)==len(SIZES),'FON holds %d raster fonts'%len(fons))
    fonmap={}
    for f in fons:
        ok(f[85] == 255, "FON OEM character set")
        W,H,g,face=fnt_glyphs(f); fonmap[(W,H)]=(g,face)
    for W,H in SIZES:
        tag='%dx%d'%(W,H); cp,_=build_cell(W,H,'cp437'); full,_=build_cell(W,H,'full'); asc=ascent(W,H)
        # FON
        g,face=fonmap.get((W,H),({},b''))
        ok(face==b'Bismuth' and set(g)==set(CP437) and all(g.get(u,frozenset())==cp.get(u,frozenset()) for u in CP437),'%s FON: face %s, 256 glyphs match'%(tag,face.decode()))
        # PSF2
        with gzip.open(os.path.join(out,'fonts/psf/Bismuth-%s.psfu.gz'%tag)) as stream:
            d=stream.read()
        magic,ver,hs,flags,n,cs,h,w=struct.unpack_from('<IIIIIIII',d,0)
        nb=(w+7)//8; good=(magic,ver,hs,flags,n,cs,h,w)==(0x864ab572,0,32,1,256,nb*H,H,W)
        for i,u in enumerate(CP437):
            P={(x,r) for r in range(H) for x in range(W) if int.from_bytes(d[hs+i*cs+r*nb:hs+i*cs+r*nb+nb],'big')>>(nb*8-1-x)&1}
            if P!=set(cp.get(u,())): good=False
        ok(good and d[hs+n*cs:] == expected, f"{tag} PSF2: header, 256 cells and Unicode table")
        folder = Path(out) / "fonts"
        props, gl = read_bdf(folder / "bdf" / f"Bismuth-{tag}.bdf")
        box = (W, H, 0, asc - H)
        good = (props == {"FBB": box, "FONT_ASCENT": asc, "FONT_DESCENT": H - asc}
                and set(gl) == set(full) and all(
                    g.dw == W and g.bbx == box and len(g.rows) == H and
                    {(x, asc - 1 - y) for x, y in pixels(g)} == set(full[u]) for u, g in gl.items()))
        ok(good, f"{tag} BDF: dimensions, mapping and pixels")
        for kind in ("pcf", "otb", "ttf", "woff2"):
            path = folder / kind / f"Bismuth{tag}-Regular.{kind}"
            if kind == "pcf":
                data = gzip.decompress((folder / kind / f"Bismuth-{tag}.pcf.gz").read_bytes())
            else:
                data = path.read_bytes()
            ok(strike(data, kind, full, W, H, asc), f"{tag} {kind.upper()}: mapping, advances and pixels")
        ttf = folder / "ttf" / f"Bismuth{tag}-Regular.ttf"
        r=subprocess.run([sys.executable,'-m','ots',ttf],capture_output=True,text=True)
        ok(r.returncode==0,'%s TTF: OpenType Sanitizer %s'%(tag,(r.stdout+r.stderr).strip() or 'OK'))
    print('\n'.join(lines)); print('failures:',bad)
    return bad
if __name__=='__main__': sys.exit(1 if main(sys.argv[1]) else 0)
