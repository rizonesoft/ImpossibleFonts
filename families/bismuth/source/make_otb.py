"""Make OpenType Bitmap (.otb) files from Bismuth's BDFs with FontForge, for desktops whose text
stack (Pango 1.44 and later) no longer reads BDF/PCF.  Run: fontforge -lang=py -script make_otb.py <bdf dir> <otb dir>"""
import fontforge, sys, os, glob
src,dst=sys.argv[1],sys.argv[2]; os.makedirs(dst,exist_ok=True)
for bdf in sorted(glob.glob(os.path.join(src,'Bismuth-*.bdf'))):
    tag=os.path.basename(bdf)[8:-4]
    f=fontforge.font(); f.encoding='UnicodeFull'
    f.importBitmaps(bdf)
    f.familyname='Bismuth %s'%tag; f.fontname='Bismuth%s-Regular'%tag; f.fullname='Bismuth %s Regular'%tag
    f.version='1.002'; f.os2_vendor='RZNT'
    f.copyright=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'COPYRIGHT.txt')).read().strip()
    f.sfnt_names = tuple(record for record in f.sfnt_names if record[1] != 'UniqueID')
    f.appendSFNTName('English (US)', 'UniqueID', '1.002;RZNT;' + f.fontname)
    f.generate(os.path.join(dst,'Bismuth%s-Regular.otb'%tag),'otb')
    f.close()
