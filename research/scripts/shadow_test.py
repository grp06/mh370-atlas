"""Check the direction of dark companions to bright patches. A cloud diagnostic, not a height retrieval."""
from drift_observations import *
import scipy.ndimage as nd
from math import sin,cos,radians,degrees,atan2
from pathlib import Path
from pyproj import Geod
geo=Geod(ellps='WGS84');stac={f['id']:f['properties']for f in catalog}
def find():
 q=pd.read_csv('output/landsat-drift-samples.csv',dtype={'pathrow':str});a=np.load('analysis/landsat-drift-samples.npz')['B8'];peaks=[]
 for r in q[q.n_peaks>0].itertuples():
  v=a[r.row]
  hit=(nd.maximum_filter(v,13)==v)&(v>nd.uniform_filter(v.astype(float),41)+800)&(nd.minimum_filter(v,49)>0)
  hit[:25]=False;hit[-25:]=False;hit[:,:25]=False;hit[:,-25:]=False
  n=0;sp=stac[r.scene]
  for y,x in np.argwhere(hit):
   h=fit(v,x,y)
   if h and h['height_DN']>=800 and h['contrast']>=7 and h['area_pixels']<=130 and h['box_diag_px']<=28:
    peaks.append(dict(sample_row=r.row,scene=r.scene,pathrow=r.pathrow,trial=r.trial,model=r.model,region=r.region,band8_x=r.band8_x+x-50,band8_y=r.band8_y+y-50,sun_azimuth=sp['view:sun_azimuth'],sun_elevation=sp['view:sun_elevation'],**h));n+=1
  assert n==r.n_peaks
 assert len(peaks)==18
 for f in pd.read_csv('output/landsat-edge-triggers.csv').itertuples():
  pr=f.window[-10:-4];scene=next(k for k in stac if pr in k and '20140322' in k);sp=stac[scene]
  with rio.open('inputs/edges/'+f.window+'_B8.tif')as src:
   x,y=src.xy(f.y,f.x)
  peaks.append(dict(sample_row=-1,scene=scene,pathrow=pr,trial=-1,model='Fixed box',region='arrow',utm_x=x,utm_y=y,sun_azimuth=sp['view:sun_azimuth'],sun_elevation=sp['view:sun_elevation'],height_DN=f.height_DN,background_DN=f.background_DN,contrast=f.contrast,area_pixels=f.area_pixels,box_diag_px=f.box_diag_px,p90_off=f.p90_off))
 return peaks
def bands(pr,peaks,band):
 f=root/f'meta-{pr}-{band}.json';g=root/f'samples-{pr}-{band}.npz'
 if f.exists()and g.exists():return
 use=[(i,a) for i,a in enumerate(peaks)if a['pathrow']==pr];kv=[];imgs={}
 with env(),rio.open('/vsicurl/'+url(pr,band))as d:
  tf=Transformer.from_crs(d.crs,4326,always_xy=True)
  for i,pt in use:
   k=str(i);m=100 if band=='B8' else 50
   if band=='B8'and 'band8_x'in pt:r,c=int(pt['band8_y']),int(pt['band8_x'])
   elif band=='B8':r,c=d.index(pt['utm_x'],pt['utm_y'])
   else:
    m8=json.load(open(root/f'meta-{pr}-B8.json'));rec=next(v for v in m8 if v['index']==i);r,c=d.index(rec['easting'],rec['northing'])
   x,y=d.xy(r,c);L,B=tf.transform(x,y);w=Window(c-m,r-m,m*2+1,m*2+1);z=d.read(1,window=w,boundless=True,fill_value=0)
   assert z.shape==(2*m+1,2*m+1)
   imgs[k]=z;kv.append(dict(index=i,lon=L,lat=B,epsg=d.crs.to_epsg(),easting=x,northing=y,source_col=c,source_row=r,url=url(pr,band)))
 np.savez_compressed(g,**imgs);f.write_text(json.dumps(kv,indent=2));print(pr,band,len(imgs),flush=True)
def collect(peaks):
 ks=['B8','B5','B6','B9','BQA'];rec={};pix={}
 for b in ks:
  ls={};rr={}
  for pr in set(v['pathrow'] for v in peaks):
   f=root/f'meta-{pr}-{b}.json';g=root/f'samples-{pr}-{b}.npz'
   with np.load(g)as v:
    for a in json.load(open(f)):
     n=a['index'];ls[n]=v[str(n)];rr[n]=a
  pix[b]=np.stack([ls[i] for i in range(len(peaks))]);rec[b]=rr
 np.savez_compressed('analysis/shadow-samples.npz',**pix)
 rows=[];aux=[]
 for i,d in enumerate(peaks):
  m=rec['B8'][i]
  was=d.get('band8_x')
  if was is not None:assert m['source_col']==was and m['source_row']==d['band8_y']
  d=dict(d);d.pop('utm_x',None);d.pop('utm_y',None);d.pop('band8_x',None);d.pop('band8_y',None)
  d.update(m)
  p=pix['B8'][i].astype(float);dark=(d['sun_azimuth']+180)%360
  assert p[100,100]==d['height_DN']+d['background_DN']
  y,x=np.mgrid[-100:101,-100:101];r=np.hypot(x,y);tr=Transformer.from_crs(m['epsg'],4326,always_xy=True)
  for blur in (1.5,2.3,3.5):
   for outer in (44,60,80):
    im=nd.gaussian_filter(p,blur);sel=(r>11)&(r<outer)&(nd.minimum_filter(p,25)>0)
    j=np.argmin(np.where(sel,im,np.inf));a,b=np.unravel_index(j,p.shape);assert sel[a,b]
    dx=int(x[a,b]);dy=int(y[a,b]);Z=tr.transform(m['easting']+dx*15,m['northing']-dy*15)
    az,_,L=geo.inv(m['lon'],m['lat'],*Z);az%=360
    diff=abs((az-dark+180)%360-180)
    t=dict(index=i,sigma_px=blur,outer_px=outer,shadow_dx_px=dx,shadow_dy_px=dy,darkest_m=L,darkest_azimuth=az,antisolar_azimuth=dark,separation_deg=diff,drop_dn=np.median(im[sel])-im[a,b])
    aux.append(t)
    if blur==2.3 and outer==60:d.update(t)
  for ch in ['B5','B6','B9']:
   b=pix[ch][i].astype(float);ys,xs=np.mgrid[-50:51,-50:51];rr=np.hypot(xs,ys);q=b[(rr>=9)&(rr<24)&(b>0)];d[ch+'_peak_delta_DN']=np.max(b[rr<3.5])-np.median(q)
  d['qa_code']=int(pix['BQA'][i,50,50]);rows.append(d)
 df=pd.DataFrame(rows);check=pd.DataFrame(aux)
 df.to_csv('output/shadow-test.csv',index=False,float_format='%.7f');check.to_csv('output/shadow-sensitivity.csv',index=False,float_format='%.7f')
 print(df[['index','sample_row','separation_deg','darkest_m','drop_dn','B9_peak_delta_DN','qa_code']].round(1).to_string(index=False))
 print(check[check['index']<18].assign(coincide=lambda f:f.separation_deg<=10).groupby(['sigma_px','outer_px']).coincide.sum())
if __name__=='__main__':
 a=find()
 for pr in sys.argv[1:]:
  if pr=='collect':collect(a)
  else:
   bands(pr,a,'B8')
   with __import__('concurrent.futures').futures.ThreadPoolExecutor(2)as ex:list(ex.map(lambda b:bands(pr,a,b),['BQA','B5','B6','B9']))
