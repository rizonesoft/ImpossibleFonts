"""Minimal BDF reader: returns font props and glyphs as cell-relative bitmaps."""
class Glyph:
    def __init__(s): s.enc=None; s.dw=0; s.bbx=(0,0,0,0); s.rows=[]
def read_bdf(path):
    with open(path,encoding='latin-1') as stream:
        return parse_bdf(stream)


def parse_bdf(lines):
    props={}; glyphs={}; g=None; inbm=False
    for line in lines:
        line=line.rstrip('\n'); k=line.split(' ',1)[0]
        if inbm:
            if k=='ENDCHAR':
                inbm=False
                if g.enc is not None and g.enc>=0: glyphs[g.enc]=g
                g=None
            else:
                w=g.bbx[0]; v=int(line,16); nb=len(line)*4
                g.rows.append([(v>>(nb-1-x))&1 for x in range(w)])
            continue
        if k=='STARTCHAR': g=Glyph()
        elif g is not None:
            if k=='ENCODING': g.enc=int(line.split()[1])
            elif k=='DWIDTH': g.dw=int(line.split()[1])
            elif k=='BBX': g.bbx=tuple(int(x) for x in line.split()[1:5])
            elif k=='BITMAP': inbm=True
        else:
            p=line.split(' ',1)
            if p[0] in ('FONT_ASCENT','FONT_DESCENT'): props[p[0]]=int(p[1])
            elif p[0]=='FONTBOUNDINGBOX': props['FBB']=tuple(int(x) for x in p[1].split())
    return props, glyphs
def pixels(g):
    """set of (x, y_up) pixels relative to origin/baseline, y_up positive above baseline"""
    w,h,xo,yo=g.bbx; out=set()
    for r,row in enumerate(g.rows):
        for x,b in enumerate(row):
            if b: out.add((xo+x, yo+h-1-r))
    return out
