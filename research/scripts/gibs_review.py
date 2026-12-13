from imagery import *
from regions import areas,marks
from xml.etree import ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
import pandas as pd
from scipy.ndimage import gaussian_filter,maximum_filter,label,find_objects
palette={tuple(map(int,e.attrib['rgb'].split(','))):int(e.attrib['value']) for e in ET.parse('inputs/geo/cloud_cmap2.xml').iter('ColorMapEntry') if not e.get('nodata')}
def cloud(scene):
 im=Image.open(scene).convert('RGBA')
 a=np.array(im); z=np.full(a.shape[:2],np.nan)
 for _,col in im.getcolors(65536):
  if col[3]==0:continue
  assert col[:3] in palette,col
  z[(a==col).all(2)]=palette[col[:3]]
 return z
def window(bb,scale):
 l,s,r,t=bb;xs,ys=scale
 return np.s_[round((2-t)*ys):round((2-s)*ys),round((l-72)*xs):round((r-72)*xs)]
def full(k,d):
 ext='png' if k=='dnb' or k.endswith('CF') else 'jpg'
 if ext=='png':return Image.open(root/(k+'_F_2014-03-'+str(d).zfill(2)+'.png'))
 f=('terra_check.jpg' if d==8 and k=='terra' else f'{k}_N_2014-03-{d:02d}.jpg')
 a=Image.open(root/f);b=Image.open(root/f'{k}_S_2014-03-{d:02d}.jpg')
 out=Image.new('RGB',(a.width,a.height+b.height));out.paste(a);out.paste(b,(0,a.height));return out
def coverage():
 rows=[]
 for d in range(8,15):
  for k in ['terra','aqua']:
   cf=cloud(root/f'{k}CF_F_2014-03-{d:02d}.png')
   for tag,bb in list(areas.items())[:4]:
    u=cf[window(bb,(24,24))]
    valid=np.isfinite(u)
    rows.append(dict(date=f'2014-03-{d:02d}',satellite=k,area=tag,valid_pixels=int(valid.sum()),total_pixels=u.size,valid_pct=round(100*valid.mean(),1),mean_cloud_pct=round(np.nanmean(u),1)if valid.any()else None,clear_bins_pct=round(100*(u[valid]<=10).mean(),1)if valid.any()else None,overcast_bins_pct=round(100*(u[valid]>=95).mean(),1)if valid.any()else None))
 f=pd.DataFrame(rows);f.to_csv('output/cloud-coverage.csv',index=False)
 print(f[:8].to_string(index=False));print(f.pivot_table(index=['date','satellite'],columns='area',values='mean_cloud_pct').to_string())
def contacts():
 for k in ['aqua','terra','dnb','aqua721','terra721']:
  w=240;h=int(w*11.5/4)
  all=Image.new('RGB',(7*(w+3),h+25),'#f6f7f6');draw=ImageDraw.Draw(all)
  for i in range(7):
   im=full(k,8+i).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
   off=(w+3)*i;all.paste(im,(off,25));draw.text((off+4,4),f'{k}   2014-03-{8+i:02d}',fill='#19364b')
   for name,b in list(areas.items())[:4]:
    l,s,r,t=b;draw.rectangle((off+(l-72)*w/4,25+(2-t)*w/4,off+(r-72)*w/4,25+(2-s)*w/4),outline='#ffaa46',width=1)
  all.save('analysis/'+k+'_week.jpg',quality=92)
def night():
 im=np.stack([np.array(full('dnb',d).convert('L'),float)for d in range(5,18)])
 rows=[]
 for i,a in enumerate(im):
  # A contrast inspection for isolated lights, not a calibrated vessel detector.
  d=gaussian_filter(a,.65)-gaussian_filter(a,3)
  mask=(d==maximum_filter(d,9))&(d>45)&(a>100)
  for y,x in zip(*np.where(mask)):
   if x<6 or y<6 or x>=a.shape[1]-6 or y>=a.shape[0]-6:continue
   lon=72+(x+.5)/120;lat=2-(y+.5)/120
   for tag,b in list(areas.items())[:4]:
    if b[0]<lon<b[2] and b[1]<lat<b[3]:
     rows.append(dict(date=f'2014-03-{i+5:02d}',area=tag,lon=lon,lat=lat,col=x,row=y,contrast=d[y,x],value=a[y,x],max_adjacent_nights=int(np.max(np.delete(im[:,y-2:y+3,x-2:x+3],i,axis=0)))))
 df=pd.DataFrame(rows,columns=['date','area','lon','lat','col','row','contrast','value','max_adjacent_nights']);df.to_csv('analysis/night.csv',index=False);print('lights',len(df));print(df.groupby(['area','date']).size().to_string()[:500]);print(df[df.date=='2014-03-08'].sort_values('contrast',ascending=False).head(10).to_string(index=False))
if __name__=='__main__':coverage();night();contacts()
