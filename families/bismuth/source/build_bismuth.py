"""Build Bismuth 1.001: every cell size in BDF, PCF, PSF2, one Windows .FON, pixel-outline TTF and WOFF2.
Usage: python3 build_bismuth.py OUT INPUTS BDFTOPCF"""
import os, sys, subprocess, gzip, shutil, json
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from cells import SIZES, build_cell, src, RECIPE, DOUBLE
import writers

def ascent(W,H):
    if (W,H) in DOUBLE: W,H=DOUBLE[(W,H)]
    return src(RECIPE[(W,H)][0])[0]['FONT_ASCENT']

def main(out, inputs, converter):
    if subprocess.check_output([converter, "-version"]).strip() != b"bdftopcf 1.1":
        raise ValueError("expected bdftopcf 1.1 from xfonts-utils")
    import cells
    cells.INP = inputs
    d={k:os.path.join(out,'fonts',k) for k in ('bdf','pcf','psf','fon','ttf','woff2')}
    for p in d.values(): os.makedirs(p,exist_ok=True)
    fnts=[]; report={}
    for W,H in SIZES:
        asc=ascent(W,H)
        cp,rep=build_cell(W,H,'cp437')
        full,_=build_cell(W,H,'full')
        tag='%dx%d'%(W,H)
        weight='Medium'
        writers.bdf(os.path.join(d['bdf'],'Bismuth-%s.bdf'%tag),W,H,asc,full,weight=weight)
        pcf=os.path.join(d['pcf'],'Bismuth-%s.pcf.gz'%tag)
        raw=subprocess.run([converter,'-t',os.path.join(d['bdf'],'Bismuth-%s.bdf'%tag)],capture_output=True,check=True).stdout
        with gzip.GzipFile(pcf,'wb',mtime=0) as f: f.write(raw)
        psf=os.path.join(d['psf'],'Bismuth-%s.psf'%tag)
        writers.psf2(psf,W,H,cp)
        with open(psf,'rb') as fi, gzip.GzipFile(psf.replace('.psf','.psfu.gz'),'wb',mtime=0) as fo: fo.write(fi.read())
        os.remove(psf)
        fnts.append(writers.fnt(W,H,asc,cp,weight=700 if weight=='Bold' else 400))
        ttf=os.path.join(d['ttf'],'Bismuth%s-Regular.ttf'%tag)
        writers.ttf(ttf,W,H,asc,full,'Bismuth %s'%tag)
        from fontTools.ttLib import TTFont
        f=TTFont(ttf, recalcTimestamp=False); f.flavor='woff2'; f.save(os.path.join(d['woff2'],'Bismuth%s-Regular.woff2'%tag))
        report[tag]={'ascent':asc,'cp437_glyphs':len(cp),'all_glyphs':len(full),
                     'source':rep.get('source'),'how':rep.get('how',''),'transform':rep.get('transform'),
                     'hand_drawn':[('U+%04X'%u) for u in rep.get('hand',[])],
                     'clipped_from_base':{('U+%04X'%u):c for u,c in rep.get('clipped',{}).items()}}
    writers.fon(os.path.join(d['fon'],'Bismuth.fon'),fnts,desc='Bismuth 4x6 6x8 8x8 16x8 5x12 7x12 8x12 16x12 12x16 10x18 (OEM 437)')
    json.dump(report,open(os.path.join(out,'build-report.json'),'w'),indent=1)
    print(json.dumps({k:(v['cp437_glyphs'],v['all_glyphs']) for k,v in report.items()}))
if __name__=='__main__': main(*sys.argv[1:])
