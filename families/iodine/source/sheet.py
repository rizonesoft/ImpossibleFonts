import json,sys
from PIL import Image,ImageDraw,ImageFont
font,mapf,prefix=sys.argv[1],sys.argv[2],sys.argv[3]
m=json.load(open(mapf)); items=sorted(m.items(),key=lambda kv:int(kv[0],16))
F=ImageFont.truetype(font,44); L=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
cols,rows,cw,ch=10,12,160,96
for p in range(0,len(items),cols*rows):
    im=Image.new('L',(cols*cw,rows*ch),255); d=ImageDraw.Draw(im)
    for i,(cp,e) in enumerate(items[p:p+cols*rows]):
        x,y=(i%cols)*cw,(i//cols)*ch
        d.rectangle([x,y,x+cw-1,y+ch-1],outline=200)
        d.text((x+56,y+6),chr(int(cp,16)),font=F,fill=0)
        nm=(e.get('segoe') or e.get('mdl2'))
        d.text((x+3,y+58),cp+' '+nm[:22],font=L,fill=0)
        d.text((x+3,y+74),'<- '+e['source'][:24],font=L,fill=90)
    im.save('%s-%02d.png'%(prefix,p//(cols*rows)+1))
print('sheets',(len(items)-1)//(cols*rows)+1)
