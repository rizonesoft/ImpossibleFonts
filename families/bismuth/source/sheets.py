"""Render glyph sheets (CP437 order, 16x16) for every cell, for checking by eye."""
import sys,os
from PIL import Image, ImageDraw
from cells import SIZES, build_cell
from cp437 import CP437
def sheet(W,H,glyphs,scale,order=CP437,cols=16,ink=0,paper=255,grid=200):
    rows=(len(order)+cols-1)//cols; g=1
    img=Image.new('L',(cols*(W+g)*scale+g*scale, rows*(H+g)*scale+g*scale),grid)
    px=img.load()
    for i,u in enumerate(order):
        ox=(i%cols)*(W+g)+g; oy=(i//cols)*(H+g)+g
        P=glyphs.get(u,frozenset())
        for x in range(W):
            for y in range(H):
                v=ink if (x,y) in P else (paper if u in glyphs else 150)
                for a in range(scale):
                    for b in range(scale): px[(ox+x)*scale+a,(oy+y)*scale+b]=v
    return img
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True)
    for W,H in SIZES:
        gl,_=build_cell(W,H)
        sc=max(2,48//H)
        sheet(W,H,gl,sc).save(os.path.join(out,'cp437-%dx%d.png'%(W,H)))
