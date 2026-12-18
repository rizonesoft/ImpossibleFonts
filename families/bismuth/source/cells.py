"""Bismuth: build every cell size's glyphs as {codepoint: frozenset((x, row))}, row 0 = top of cell."""
from bdflib import read_bdf, pixels
from cp437 import CP437
import os
HERE=os.path.dirname(os.path.abspath(__file__))
INP=os.path.join(HERE,'inputs')

# Cell sizes of the Windows console raster font list (public documentation), W x H
SIZES=[(4,6),(6,8),(8,8),(16,8),(5,12),(7,12),(8,12),(16,12),(12,16),(10,18)]

# Box drawing / block / shade characters that Bismuth draws itself so lines join in every cell
BOXCH={0x2500:(0,0,1,1),0x2502:(1,1,0,0),0x250C:(0,1,0,1),0x2510:(0,1,1,0),0x2514:(1,0,0,1),0x2518:(1,0,1,0),
0x251C:(1,1,0,1),0x2524:(1,1,1,0),0x252C:(0,1,1,1),0x2534:(1,0,1,1),0x253C:(1,1,1,1),
0x2550:(0,0,2,2),0x2551:(2,2,0,0),0x2552:(0,1,0,2),0x2553:(0,2,0,1),0x2554:(0,2,0,2),0x2555:(0,1,2,0),0x2556:(0,2,1,0),
0x2557:(0,2,2,0),0x2558:(1,0,0,2),0x2559:(2,0,0,1),0x255A:(2,0,0,2),0x255B:(1,0,2,0),0x255C:(2,0,1,0),0x255D:(2,0,2,0),
0x255E:(1,1,0,2),0x255F:(2,2,0,1),0x2560:(2,2,0,2),0x2561:(1,1,2,0),0x2562:(2,2,1,0),0x2563:(2,2,2,0),0x2564:(0,1,2,2),
0x2565:(0,2,1,1),0x2566:(0,2,2,2),0x2567:(1,0,2,2),0x2568:(2,0,1,1),0x2569:(2,0,2,2),0x256A:(1,1,2,2),0x256B:(2,2,1,1),0x256C:(2,2,2,2)}
DRAWN=set(BOXCH)|{0x2580,0x2584,0x2588,0x258C,0x2590,0x2591,0x2592,0x2593}

def box(W,H,u,d,l,r):
    cx=(W-1)//2; cy=(H-1)//2; P=set()
    def hl(y,x0,x1):
        for x in range(min(x0,x1),max(x0,x1)+1): P.add((x,y))
    def vl(x,y0,y1):
        for y in range(min(y0,y1),max(y0,y1)+1): P.add((x,y))
    vd=(u==2 or d==2); hd=(l==2 or r==2)
    # single horizontal
    if l==1 and r==1: hl(cy,0,W-1)
    else:
        if l==1:
            x1=cx
            if vd: x1 = cx-1 if (u==2 and d==2) else cx+1
            hl(cy,0,x1)
        if r==1:
            x0=cx
            if vd: x0 = cx+1 if (u==2 and d==2) else cx-1
            hl(cy,x0,W-1)
    # double horizontal
    if hd:
        if l==2 and r==2 and not vd:
            hl(cy-1,0,W-1); hl(cy+1,0,W-1)
        else:
            if l==2:
                hl(cy-1,0, cx-1 if u==2 else (cx+1 if d==2 else cx))
                hl(cy+1,0, cx-1 if d==2 else (cx+1 if u==2 else cx))
            if r==2:
                hl(cy-1, cx+1 if u==2 else (cx-1 if d==2 else cx), W-1)
                hl(cy+1, cx+1 if d==2 else (cx-1 if u==2 else cx), W-1)
    # single vertical
    if u==1 and d==1: vl(cx,0,H-1)
    else:
        if u==1:
            y1=cy
            if hd: y1 = cy-1 if (l==2 and r==2) else cy+1
            vl(cx,0,y1)
        if d==1:
            y0=cy
            if hd: y0 = cy+1 if (l==2 and r==2) else cy-1
            vl(cx,y0,H-1)
    # double vertical
    if vd:
        if u==2 and d==2 and not hd:
            vl(cx-1,0,H-1); vl(cx+1,0,H-1)
        else:
            if u==2:
                vl(cx-1,0, cy-1 if l==2 else (cy+1 if r==2 else cy))
                vl(cx+1,0, cy-1 if r==2 else (cy+1 if l==2 else cy))
            if d==2:
                vl(cx-1, cy+1 if l==2 else (cy-1 if r==2 else cy), H-1)
                vl(cx+1, cy+1 if r==2 else (cy-1 if l==2 else cy), H-1)
    return P

def drawn(W,H,u):
    if u in BOXCH: return box(W,H,*BOXCH[u])
    allp={(x,y) for x in range(W) for y in range(H)}
    if u==0x2588: return allp
    if u==0x2580: return {(x,y) for x,y in allp if y<H//2}
    if u==0x2584: return {(x,y) for x,y in allp if y>=H//2}
    if u==0x258C: return {(x,y) for x,y in allp if x<W//2}
    if u==0x2590: return {(x,y) for x,y in allp if x>=W//2}
    light={(x,y) for x,y in allp if (x+2*(y%2))%4==0}
    if u==0x2591: return light
    if u==0x2592: return {(x,y) for x,y in allp if (x+y)%2==0}
    if u==0x2593: return allp-{(x,y) for x,y in allp if (x+2*(y%2)+2)%4==0}
    raise KeyError(u)

# Hand-drawn 4x6 glyphs for characters the 4x6 base lacks (row 0 = top)
# X11 5x8 encodes both Cyrillic I with grave letters as empty cells.
# Use the corresponding short I bodies with a two-row descending accent.
GRAVE5x8 = {
    0x040D: (".#...", "..#..", "#..#.", "#.##.", "##.#.", "#..#.", "#..#.", "....."),
    0x045D: (".....", ".#...", "..#..", "#..#.", "#.##.", "##.#.", "#..#.", "....."),
}

HAND4x6={
0x263A:["....","#.#.","....","#.#.",".#..","...."],
0x263B:["###.",".#..","###.",".#..","#.#.","...."],
0x25D8:["####","####","#..#","#..#","####","####"],
0x25CB:["....",".#..","#.#.",".#..","....","...."],
0x25D9:["####","#.##",".#.#","#.##","####","####"],
0x2642:["..##","..##",".#..","#.#.",".#..","...."],
0x2640:[".#..","#.#.",".#..","###.",".#..","...."],
0x263C:["#.#.",".#..","###.",".#..","#.#.","...."],
0x25BA:["#...","##..","###.","##..","#...","...."],
0x25C4:["..#.",".##.","###.",".##.","..#.","...."],
0x203C:["#.#.","#.#.","#.#.","....","#.#.","...."],
0x25AC:["....","....","....","###.","###.","...."],
0x21A8:[".#..","###.",".#..","###.",".#..","###."],
0x25B2:[".#..",".#..","###.","###.","....","...."],
0x25BC:["###.","###.",".#..",".#..","....","...."],
0x2302:["....",".#..","#.#.","#.#.","###.","...."],
}

# Hand-drawn 5x12 glyphs where squeezing Terminus' 6-wide drawing lost the shape
HAND5x12={
0x263A:[".....",".....",".###.","#...#","#.#.#","#...#","##.##","#.#.#","#...#",".###.",".....","....."],
0x263B:[".....",".....",".###.","#####","#.#.#","#####","#.#.#","##.##","#####",".###.",".....","....."],
0x0025:[".....",".....",".....","##..#","##.#.","...#.","..#..",".#...",".#.##","#..##",".....","....."],
}
HAND={(4,6):HAND4x6,(5,12):HAND5x12}

_cache={}
def src(name):
    if name not in _cache: _cache[name]=read_bdf(os.path.join(INP,name+'.bdf'))
    return _cache[name]

def place(g,asc,W,H,dx):
    """source glyph -> cell pixels with baseline at row asc-1 bottom; returns (pixels, clipped count)"""
    out=set(); clip=0
    for x,y in pixels(g):
        X=x+dx; R=asc-1-y
        if 0<=X<W and 0<=R<H: out.add((X,R))
        else: clip+=1
    return out,clip

def embolden(P,W):
    """bitmap bold: each pixel also sets its right neighbour, unless that would close a
    one-pixel gap (keeps counters open) or touch the cell's last column (keeps letter spacing)"""
    P=set(P); add=set()
    for x,y in P:
        n=(x+1,y)
        if n in P or (x+2,y) in P or x+1>W-2: continue
        add.add(n)
    return P|add

def squeeze(P,force=None):
    """6-wide glyph -> 5 wide: drop the column most like its neighbour (keeps shapes, loses least)"""
    cols=[{y for x,y in P if x==c} for c in range(6)]
    best=None
    for c in range(1,5):
        cost=min(len(cols[c]^cols[c-1]),len(cols[c]^cols[c+1]))
        if best is None or cost<best[0]: best=(cost,c)
    c=best[1] if force is None else force
    return {(x if x<c else x-1,y) for x,y in P if x!=c}

# recipe per cell: (source, source ascent, dx, transform)
RECIPE={
 (4,6):('4x6',0,None),
 (6,8):('5x8',0,'bold'),
 (8,8):('5x8',1,'bold'),
 (5,12):('ter-u12n',0,None),
 (7,12):('ter-u12n',1,None),
 (8,12):('ter-u12n',1,'bold'),
 (12,16):('ter-u16n',2,None),
 (10,18):('ter-u18n',0,None),
}
DOUBLE={(16,8):(8,8),(16,12):(8,12)}

def build_cell(W,H,repertoire='cp437'):
    """returns glyphs {u: frozenset}, report dict"""
    if (W,H) in DOUBLE:
        bw,bh=DOUBLE[(W,H)]
        base,rep=build_cell(bw,bh,repertoire)
        out={u:frozenset({(2*x+k,y) for x,y in P for k in (0,1)}) for u,P in base.items()}
        rep=dict(rep); rep['how']='each pixel of %dx%d doubled across'%(bw,bh)
        return out,rep
    name,dx,tr=RECIPE[(W,H)]
    props,gl=src(name)
    asc=props['FONT_ASCENT']
    if H-(asc+props['FONT_DESCENT'])!=0:
        raise SystemExit('height mismatch %s'%name)
    out={}; clipped={}; hand=[]
    us=list(CP437) if repertoire=='cp437' else sorted(set(CP437)|set(gl))
    for u in us:
        if u in DRAWN:
            out[u]=frozenset(drawn(W,H,u)); continue
        if 0x2500<=u<=0x259F: continue   # other box/block pieces: not drawn to Bismuth's line positions, left out
        if u==0 or (u in (0x20,0xA0) and u not in gl): out[u]=frozenset(); continue
        if u in HAND.get((W,H),{}):
            out[u]=frozenset((x,r) for r,row in enumerate(HAND[(W,H)][u]) for x,c in enumerate(row) if c=='#')
            hand.append(u); continue
        if u not in gl: continue
        g=gl[u]
        if g.dw>props['FBB'][0]: continue   # double-width glyphs in the base: leave out
        P,c=place(g,asc,W,H+0,dx) if not (W==5 and name=='ter-u12n') else place(g,asc,6,H,dx)
        if W==5 and name=='ter-u12n' and any(x==5 for x,y in P): P=squeeze(P, 3 if u in (0x263A,0x263B) else None); c=0
        elif W==5 and name=='ter-u12n': c=0
        if name == '5x8' and u in GRAVE5x8:
            P = {(x + dx, y) for y, row in enumerate(GRAVE5x8[u])
                 for x, pixel in enumerate(row) if pixel == '#'}
            hand.append(u)
        if tr=='bold': P=embolden(P,W)
        if any(x>=W for x,y in P): P={p for p in P if p[0]<W}; c+=1
        if c: clipped[u]=c
        out[u]=frozenset(P)
    rep={'source':name,'dx':dx,'transform':tr,'clipped':clipped,'hand':hand}
    return out,rep
