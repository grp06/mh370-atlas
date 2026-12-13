"""Cover every in-footprint model position at scene time with original Landsat cutouts.
Footprints are Collection 2, imagery is Collection 1. Record true fill and missing pixels.
Never infer a real object from agreement with a selected trajectory.
"""
import datetime as dt, json, sys, hashlib, csv
from pathlib import Path
import numpy as np, pandas as pd, rasterio as rio, shapely, scipy.ndimage as nd
from shapely.geometry import shape,box
from pyproj import Transformer,Geod
from rasterio.windows import Window
from PIL import Image, ImageDraw,ImageFont
from contextlib import ExitStack
from landscreen import fit
p=Path('inputs/landsat');root=Path('analysis/predicted');root.mkdir(exist_ok=True,parents=True)
catalog=json.load(open('inputs/geo/landwest.json'))['features']
area=json.load(open('analysis/regions.json'))['areas']
def env():
 return rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=3,GDAL_HTTP_RETRY_DELAY=2,GDAL_CACHEMAX=129000000,VSI_CACHE='TRUE')
def index():
 a=pd.read_csv('analysis/seeds.csv')[:1936]
 runs={'GLORYS':np.load('analysis/glorys.npz')['trace'],'GlobCurrent':np.load('analysis/drift.npz')['trace'][:16,:,:1936]};rows=[]
 for f in catalog:
  t=f['properties']['datetime'];day=dt.datetime.fromisoformat(t.replace('Z','+00:00'));d=(day-dt.datetime(2014,3,8,tzinfo=dt.timezone.utc)).total_seconds()/86400
  i=int(d);w=d-i;id=f['id'].split('_')[2]
  for model,z in runs.items():
   xy=z[i]*(1-w)+z[i+1]*w
   hit=shapely.contains_xy(shape(f['geometry']),*xy)
   for ix in np.flatnonzero(hit):
    r=a.iloc[ix]
    rows.append(dict(scene=f['id'],pathrow=id,date=t,model=model,trial=ix,region=r.region,mode=r['mode'],lon=xy[0,ix],lat=xy[1,ix]))
 df=pd.DataFrame(rows);assert len(df)==300
 return df
def url(id,band):
 candidates=sorted(p.glob('*_'+id+'*_'+band+'.url'))if id!='145059'else [p/('20140322_'+band+'.url')]
 return candidates[0].read_text().strip()
def source(stack,id):
 return {k:stack.enter_context(rio.open('/vsicurl/'+url(id,k)))for k in ['B8','BQA']}
def examine(a):
 # Test the inner 51 by 51 pixels. Leave a 25-pixel border for the background.
 q=(a>0)
 if not q.any():return {}
 peaks=(nd.maximum_filter(a,13)==a)&(a>nd.uniform_filter(a.astype(float),41)+800)&(nd.minimum_filter(a,49)>0)
 peaks[:25,:]=False;peaks[-25:,:]=False;peaks[:,:25]=False;peaks[:,-25:]=False
 rows=[]
 for y,x in np.argwhere(peaks):
  v=fit(a,x,y)
  if v and v['height_DN']>=800 and v['contrast']>=7 and v['area_pixels']<=130 and v['box_diag_px']<=28:rows.append(dict(px=int(x),py=int(y),**v))
 return dict(n_peaks=len(rows),**(max(rows,key=lambda q:q['contrast'])if rows else {}))
def crop(id,df):
 target=root/(id+'.npz');csvout=target.with_suffix('.csv')
 if csvout.exists() and target.exists():return
 with env(), ExitStack()as stack:
  src=source(stack,id);img=src['B8'];qa=src['BQA']
  tf=Transformer.from_crs(4326,img.crs,always_xy=True)
  ai=[];qi=[];rows=[]
  for num,row in df.iterrows():
   X,Y=tf.transform(row.lon,row.lat);r,c=img.index(X,Y);rq,cq=qa.index(X,Y)
   def piece(d,y,x,r0):
    win=Window(x-r0,y-r0,2*r0+1,2*r0+1);v=np.zeros((2*r0+1,2*r0+1),dtype=np.uint16)
    if x+r0<0 or y+r0<0 or x-r0>=d.width or y-r0>=d.height:return v
    u=win.intersection(Window(0,0,d.width,d.height));i=int(u.col_off-win.col_off);j=int(u.row_off-win.row_off)
    v[j:j+int(u.height),i:i+int(u.width)]=d.read(1,window=u);return v
   a=piece(img,r,c,50);b=piece(qa,rq,cq,25)
   ai.append(a);qi.append(b);flag=int(b[25,25]);pix=int(a[50,50]);n=int((a>0).sum())
   rows.append(dict(row=num,**row.to_dict(),epsg=img.crs.to_epsg(),band8_x=c,band8_y=r,qa_x=cq,qa_y=rq,centre_dn=pix,centre_qa=flag,pct_valid=round(n*100/a.size,1),pct_2720=round((b==2720).mean()*100,2),cloud_bit=bool(flag&16) if pix else None,**examine(a)))
  np.savez_compressed(target,B8=np.stack(ai),BQA=np.stack(qi))
  t=pd.DataFrame(rows);t.to_csv(csvout,index=False);print(id,'checked',len(t),'nonfill',sum(t.centre_dn>0),'QA2720',sum(t.centre_qa==2720),'clear-ish',sum(t.pct_2720>=85),'bright',t.n_peaks.sum()if 'n_peaks' in t else 0,flush=True)
def collect():
 imgs={};rows=[]
 for path in sorted(root.glob('*.npz')):
  df=pd.read_csv(path.with_suffix('.csv'),dtype=dict(pathrow=str));rows.append(df)
  with np.load(path)as a:
   for i,n in enumerate(df.row):imgs[n]=(a['B8'][i],a['BQA'][i])
 tab=pd.concat(rows,ignore_index=True).sort_values('row');assert list(tab.row)==list(range(300))
 tab.to_csv('output/landsat-drift-samples.csv',index=False)
 np.savez_compressed('analysis/landsat-drift-samples.npz',B8=np.stack([imgs[i][0] for i in range(300)]),BQA=np.stack([imgs[i][1] for i in range(300)]))
 print('Totals',len(tab),sum(tab.centre_dn>0),sum(tab.centre_qa==2720),sum(tab.pct_2720>=85),sum(tab.n_peaks.fillna(0)>0),len(tab[['model','trial']].drop_duplicates()))
 print(tab.groupby('region').agg({'row':'size','pct_2720':'mean','n_peaks':'sum'}))
 print(tab[tab.n_peaks>0].groupby(['region','pathrow']).size().to_dict())
 # Ordered by data quality. Rows without central data are kept at the end.
 order=tab.assign(valid=tab.centre_dn>0).sort_values(['valid','pct_2720','row'],ascending=[False,False,True])
 for n in range(0,300,50):
  side=155;gap=4;header=19;h=side+header+gap
  pic=Image.new('RGB',((side+gap)*10,h*5),'#0c2536');draw=ImageDraw.Draw(pic)
  for j,r in enumerate(order.iloc[n:n+50].itertuples()):
   u=j%10*(side+gap);v=j//10*h;a=imgs[r.row][0];ok=a>0
   if ok.any():
    mn,mx=np.percentile(a[ok],[.5,99.9]);mx=max(mx,mn+350);c=np.clip((a.astype(float)-mn)*255/(mx-mn),0,255)
    im=Image.fromarray(c.astype('uint8'));pic.paste(im.resize((side,side),Image.Resampling.NEAREST),(u,v+header))
   draw.text((u+1,v+2),f'#{r.row:03d}   {r.pct_2720:3.0f}%  {int(r.n_peaks or 0)if np.isfinite(r.n_peaks)else 0}p',fill='#77efd8' if r.pct_2720>=85 else '#e8f4f4')
   if r.n_peaks>0:
    x=u+(r.px+.5)*side/101;y=v+header+(r.py+.5)*side/101
    draw.ellipse((x-8,y-8,x+8,y+8),outline='#ffc276',width=1)
  pic.save(f'analysis/tiles/drift{n//50+1}.jpg',quality=94)
if __name__=='__main__':
 a=index()
 for id in sys.argv[1:]:
  if id=='collect':collect()
  else:crop(id,a[a.pathrow==id])
