"""Plot scalar peak measurements instead of reproducing commercial map tiles."""
import csv,json,sys
from pathlib import Path
import rasterio as rio
from pyproj import Transformer
from PIL import Image,ImageDraw,ImageFont
import numpy as np
root=Path(sys.argv[1])/'inputs/sensors'
src=Path("research/output")
meta=json.loads((src/'addu-source.json').read_text())
peaks=list(csv.DictReader(open(src/'addu-display-peaks.csv')))
im=Image.new('RGB',(1728,1392),'#092638')
d=ImageDraw.Draw(im)
def font(px,bold=False):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',px)
def label(x,y,s,size=25,strong=False):
    d.text((x,y),s,font=font(size,strong),fill='#eef6f5' if strong else '#b3d8e5',anchor='lm')
for i,(key,title,day,stamp,info) in enumerate([(10,'7 Nov 2010','20140306','6 Mar 2014','Two days before the loss'),(4073,'19 Sep 2014','20140322','22 Mar 2014','The site is under cloud'),(645,'24 Aug 2018','20140407','7 Apr 2014','Thirty days after the loss')]):
    x=18+i*570
    hits=[r for r in peaks if int(r['release'])==key]
    label(x,36,title,34,True)
    label(x,82,f'{len(hits)} local brightness peaks')
    d.rectangle((x,119,x+552,637),fill='#103951')
    for t in range(6):
        d.line((x+31+t*98,202,x+31+t*98,554),fill='#214c64',width=2)
        d.line((x+31,202+t*70.4,x+521,202+t*70.4),fill='#214c64',width=2)
    d.rectangle((x+31,202,x+521,554),outline='#ffbd66',width=3)
    for r in hits:
        u=x+276+float(r['east_m'])*490/meta['width_m'];v=378-float(r['north_m'])*352/meta['height_m']
        d.ellipse((u-7,v-7,u+7,v+7),fill='#85efdc')
    label(x+31,595,'218 × 156 m   /   North up',23)
    label(x,731,stamp,34,True)
    label(x,771,info)
    with rio.open(root/f'reef-{day}-B8.tif')as f:
        a=f.read(1)[60:141,60:141].astype(float)
        xc,yc=(~f.transform)*Transformer.from_crs(4326,f.crs,always_xy=True).transform(*meta['center'])
    lo,hi=(31700,35200) if i==1 else (5900,15900)
    a=Image.fromarray(np.uint8(255*np.clip((a-lo)/(hi-lo),0,1))).resize((666,666),Image.Resampling.NEAREST)
    u,v=round((xc-60)*666/81),round((yc-60)*666/81)
    im.paste(a.crop((u-276,v-276,u+276,v+276)),(x,803))
    for dx in [-1,1]:
        for dy in [-1,1]:
            k=x+276+dx*60;j=1079+dy*43
            for color,w in [('#092638',9),('#ffbd66',4)]:
                d.line((k-20*dx,j,k,j,k,j-20*dy),fill=color,width=w)
label(18,671,'Derived measurements from Esri Wayback / DigitalGlobe   •   One dot per selected peak, not one object',23)
label(18,1374,'USGS Landsat 8   •   1,005 m across   •   15 m pixels, contrast adjusted for cloud',23)
im.save('public/media/addu.png')
