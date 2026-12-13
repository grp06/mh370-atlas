"""Screen compact bright returns in multi-band OLI windows. Detection thresholds are aids to human review, with a before-flight control."""
from pathlib import Path
import rasterio as rio, numpy as np,pandas as pd
from rasterio.windows import Window
from pyproj import Transformer
from scipy import ndimage as nd
import contextlib,json,sys
from PIL import Image,ImageDraw,ImageFont
source=Path('inputs/landsat')
out=Path('analysis/land');out.mkdir(exist_ok=True)
def stat(a,n):return nd.uniform_filter(a.astype('f'),n,mode='nearest')
def fit(a,x,y):
 p=a[y-24:y+25,x-24:x+25]
 yy,xx=np.mgrid[-24:25,-24:25]
 r=np.hypot(xx,yy)
 bg=p[(r>=9)&(r<=23)];m=np.median(bg);mad=max(45.,float(1.4826*np.median(abs(bg-m))))
 val=a[y,x]-m;cl=(p-m)>max(5*mad,.20*val,330)
 b,n=nd.label(cl,np.ones((3,3)))
 labs=b[24,24];o=b==labs
 if not labs:return
 yy1=yy[o];xx1=xx[o]
 n=len(yy1);ln=np.sqrt(np.ptp(yy1)**2+np.ptp(xx1)**2)+1
 return dict(height_DN=round(float(val),1),background_DN=round(float(m),1),contrast=round(float(val/mad),2),area_pixels=n,box_diag_px=round(float(ln),1),p90_off=round(float(np.percentile(bg,90)-m),1))
def scan(key,region=None):
 with contextlib.ExitStack() as stack:
  d={b:stack.enter_context(rio.open(source/(key+'_B'+b+'.tif'))) for b in ('8','QA','5','6','9')}
  ds=d['8'];tf=Transformer.from_crs(ds.crs,4326,always_xy=True)
  n,m=ds.shape; bds=rio.warp.transform_bounds(ds.crs,4326,*ds.bounds);mx=~d['QA'].transform*ds.transform
  assert all(d[i].transform==d['QA'].transform for i in ['5','6','9'])
  def sample(b,y0,x0,h,w):
   X=np.clip(np.floor((np.arange(x0,x0+w)+.5)*mx.a+mx.c+1e-7).astype(int),0,d[b].width-1)
   Y=np.clip(np.floor((np.arange(y0,y0+h)+.5)*mx.e+mx.f+1e-7).astype(int),0,d[b].height-1)
   r=d[b].read(1,window=Window(X[0],Y[0],X[-1]-X[0]+1,Y[-1]-Y[0]+1))
   return r[np.ix_(Y-Y[0],X-X[0])]
  rows=[];validn=0;eligible=0;peaks=0
  for y in range(0,n,768):
   for x in range(0,m,1536):
    x0,y0=max(x-36,0),max(y-36,0);x1,y1=min(x+1536+36,m),min(y+768+36,n)
    w=x1-x0;h=y1-y0
    win=Window(x0,y0,w,h)
    a=ds.read(1,window=win).astype('f')
    mask=np.zeros_like(a,dtype=bool);mask[y-y0:y-y0+768,x-x0:x-x0+1536]=True
    if region is not None:
     left,bottom,right,top=region
     yy,xx=np.mgrid[y0:y1,x0:x1];L,B=tf.transform(*(ds.transform*(xx+.5,yy+.5)))
     mask&=(L>=left)&(L<=right)&(B>=bottom)&(B<=top)
    validn+=(mask&(a>0)).sum()
    mask[:25]=False;mask[:,:25]=False;mask[-25:]=False;mask[:,-25:]=False
    if not (a>0).any():continue
    qa=sample('QA',y0,x0,h,w)
    # Surrounding area must be predominantly low-flag ocean-like. Ignore cloud flags on a bright core.
    ok=stat(qa==2720,41)>.85
    if not np.any(ok&mask):continue
    b6=sample('6',y0,x0,h,w).astype('f')
    b9=sample('9',y0,x0,h,w).astype('f')
    mu=stat(a,41)
    use=mask&ok&(mu>5600)&(mu<9250)&(stat(b6,41)<7950)&(stat(b9,41)<5320)&(nd.minimum_filter(a,49)>0)
    eligible+=use.sum()
    if not use.any():continue
    ind=np.where(use&(a==nd.maximum_filter(a,13))&(a-mu>800))
    if len(ind[0])==0:continue
    b5=sample('5',y0,x0,h,w).astype('f')
    peaks+=len(ind[0])
    for v,u in zip(*ind):
     p=fit(a,u,v)
     if p is None or p['height_DN']<800 or p['contrast']<7 or p['area_pixels']>130 or p['box_diag_px']>28:continue
     j,i=x0+u,y0+v
     lon,lat=tf.transform(*(ds.transform*(float(j)+.5,float(i)+.5)))
     for name,band in [('NIR',b5),('SWIR',b6),('cirrus',b9)]:
      z=band[v-20:v+21,u-20:u+21]
      p[name+'_peak_delta_DN']=float(np.max(z[17:24,17:24])-np.median(z))
     p['rank_score']=round(p['height_DN']*min(50,p['contrast'])**.5/(1+p['p90_off']/500),1)
     rows.append(dict(window=key,x=j,y=i,lon=round(lon,6),lat=round(lat,6),**p))
  rows=sorted(rows,key=lambda p:-p['rank_score'])
  good=[]
  for p in rows:
   if all((p['x']-v['x'])**2+(p['y']-v['y'])**2>24**2 for v in good):good.append(p)
  for i,p in enumerate(good):p['order']=i+1
  return good,dict(window=key,total_px=n*m,nonfill_px=int(validn),screen_px=int(eligible),fraction_eligible=round(float(eligible/max(validn,1)),5),local_maxima=int(peaks),shortlist=len(good),bounds_deg=','.join(map(str,bds)),url=(source/(key+'_B8.url')).read_text())
def chip(d,x,y,r=78,D=252):
 p=d.read(1,window=Window(x-r,y-r,2*r+1,2*r+1),boundless=True,fill_value=0).astype('f')
 u=p[p>0];m=np.median(u);lo,hi=np.percentile(u,[1,99.7]);lo=min(lo,m-200);hi=max(hi,m+850)
 return Image.fromarray(np.uint8(np.clip((p-lo)/(hi-lo)*255,0,255))).resize((D,D),Image.Resampling.NEAREST).convert('RGB')
def contact(rows,key,n=15):
 if not rows:return
 Z=218;L=23;C=5;N=int(np.ceil(min(n,len(rows))/C))
 im=Image.new('RGB',(C*Z,N*(Z+L)),(12,22,40));gr=ImageDraw.Draw(im)
 with rio.open(source/(key+'_B8.tif')) as d:
  for j,p in enumerate(rows[:n]):
   x=(j%C)*Z;y=(j//C)*(Z+L);im.paste(chip(d,p['x'],p['y'],70,Z-2),(x,y+L));gr.text((x+2,y+3),'%02d   %s DN    %spx   %sx'%(j+1,p['height_DN'],p['area_pixels'],p['contrast']),fill='white')
 im.save(out/(key+'.jpg'),quality=93)
if __name__=='__main__':
 import rasterio.warp
 stats=[];allrows=[]
 for f in sorted(source.glob('*_B8.tif')):
  k=f.stem[:-3];res=out/(k+'.json')
  if res.exists():rows,rec=json.loads(res.read_text())
  else:
   rows,rec=scan(k)
   res.write_text(json.dumps([rows,rec],default=lambda o:o.item()))
  print(k,rec['nonfill_px'],rec['screen_px'],rec['shortlist'],flush=True);stats.append(rec);allrows+=rows
  contact(rows,k)
 pd.DataFrame(stats).to_csv('output/landsat-windows.csv',index=False);pd.DataFrame(allrows).to_csv('output/landsat-screen.csv',index=False)
