"""Make Bismuth's check sheets, sample pictures, sample text, before/after picture and code page table.
Usage: python3 make_docs.py <bismuth folder>"""
import os, sys, csv, unicodedata
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from PIL import Image
from cells import SIZES, build_cell, src, place, RECIPE
from cp437 import CP437
from sheets import sheet

SAMPLE=[
"╔══════════════════════════════╗",
"║ C:\\IMPOSSIBLE> dir /w        ║",
"╟──────────────────────────────╢",
"║ ░▒▓█ Bismuth 1.001 █▓▒░      ║",
"║ ┌─────┬─────┐  ♠♣♥♦ ☺☻ ►◄▲▼  ║",
"║ │ ½ ¼ │ « » │  Ç ü é â å ñ ß ║",
"║ └─────┴─────┘  α Γ π Σ ∞ ≈ √ ║",
"╚══════════════════════════════╝",
"The quick brown fox jumps over the lazy dog.",
"0123456789 !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~",
]

def render(lines,W,H,gl,scale=2,fg=(30,30,30),bg=(250,250,250)):
    cols=max(len(l) for l in lines)
    im=Image.new('RGB',(cols*W*scale,len(lines)*H*scale),bg); px=im.load()
    for r,l in enumerate(lines):
        for c,ch in enumerate(l):
            P=gl.get(ord(ch), gl.get(0x3F))
            for x,y in P:
                for a in range(scale):
                    for b in range(scale): px[(c*W+x)*scale+a,(r*H+y)*scale+b]=fg
    return im

def main(out):
    docs=os.path.join(out,'docs'); chk=os.path.join(docs,'checks'); img=os.path.join(docs,'images'); smp=os.path.join(out,'samples')
    for p in (chk,img,smp): os.makedirs(p,exist_ok=True)
    open(os.path.join(smp,'bismuth-sample.txt'),'w',encoding='utf-8').write('\n'.join(SAMPLE)+'\n')
    for W,H in SIZES:
        tag='%dx%d'%(W,H)
        cp,_=build_cell(W,H,'cp437'); full,_=build_cell(W,H,'full')
        sc=max(2,48//H)
        sheet(W,H,cp,sc).save(os.path.join(chk,'cp437-%s.png'%tag))
        order=sorted(u for u in full if u)
        sheet(W,H,full,max(1,24//H),order,cols=48).save(os.path.join(chk,'all-glyphs-%s.png'%tag))
        render(SAMPLE,W,H,full,scale=2 if H>=12 else 3).save(os.path.join(smp,'sample-%s.png'%tag))
    # before/after: Terminus 6x12 dropped into the 7x12 cell as-is, against Bismuth 7x12
    name,dx,tr=RECIPE[(7,12)]; props,g=src(name)
    before={u:frozenset(place(g[u],props['FONT_ASCENT'],7,12,dx)[0]) for u in g}
    after,_=build_cell(7,12,'full')
    demo=SAMPLE[:8]
    a=render(demo,7,12,before,3); b=render(demo,7,12,after,3)
    im=Image.new('RGB',(a.width,a.height*2+30),(255,255,255)); im.paste(a,(0,0)); im.paste(b,(0,a.height+30))
    im.save(os.path.join(img,'box-drawing-before-after-7x12.png'))
    # all sizes picture
    rows=[render(['Bismuth %dx%d  ╔═╗ ░▒▓█ The quick brown fox 0123'%(W,H)],W,H,build_cell(W,H,'full')[0],2) for W,H in SIZES]
    im=Image.new('RGB',(max(r.width for r in rows),sum(r.height+8 for r in rows)),(250,250,250)); y=0
    for r in rows: im.paste(r,(0,y)); y+=r.height+8
    im.save(os.path.join(img,'bismuth-sizes.png'))
    # code page 437 table
    with open(os.path.join(docs,'bismuth-cp437-mapping.csv'),'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n'); w.writerow(['byte','unicode','character','name'])
        for b,u in enumerate(CP437):
            w.writerow(['0x%02X'%b,'U+%04X'%u,'' if u<0x20 else chr(u),unicodedata.name(chr(u),'NULL' if u==0 else '')])
    L=['# Bismuth: byte to Unicode table (IBM code page 437, graphic form)','',
       'The FON and PSF files use the 256 slots below. The BDF, PCF and OTB files use Unicode and include additional characters from the open bases. The TTF and WOFF2 files omit the null control.','',
       '| | '+' | '.join('_%X'%c for c in range(16))+' |','|---|'+'---|'*16]
    for r in range(16):
        cells=[]
        for c in range(16):
            u=CP437[r*16+c]; ch='' if u in (0,0x20,0xA0) else chr(u)
            ch={'|':'\\|','`':'&#96;','*':'\\*','_':'\\_','<':'&lt;','>':'&gt;','\\':'\\\\','#':'\\#','[':'\\[',']':'\\]'}.get(ch,ch)
            cells.append(ch)
        L.append('| **%X_** | '%r+' | '.join(cells)+' |')
    L+=['','0x00 is blank, 0x20 is the space and 0xFF is the no-break space (U+00A0). The full list with names is in `bismuth-cp437-mapping.csv`.']
    open(os.path.join(docs,'bismuth-cp437-mapping.md'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
if __name__=='__main__': main(sys.argv[1])
