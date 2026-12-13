"""Independent offline computation from the published timing inputs, compressed survey file and native pixel values.
Run this script from the root of a fresh data pack, with a C compiler and the packages in requirements-core.txt.
"""
from pathlib import Path
import csv,sys,os,subprocess,tempfile,shutil,gzip,hashlib
import numpy as np, rasterio as rio
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter,minimum_filter
from pyproj import Geod,Transformer
from ranges import Ring,cal
from regions import marks,G
from decode import dtype
def rows(k):
 with open('output/'+k+'.csv',newline='') as f:return list(csv.DictReader(f))
def timing():
 result=cal();assert result['n']==17
 final=Ring(1169.416,23000-4600,10000)
 regular=Ring(659.928,18040,10000)
 D,Z=final.nearest((74.5,-9));v=regular.nearest(marks['witness'])[0]*3600/(5400-659.928)
 assert round(D)==3391 and round(v)==2952
 # Cross-check every edge of the rectangle on a coarse grid without assuming which corner wins.
 vertices=[]
 for t in np.linspace(0,1,11):
  vertices.extend([(73+1.5*t,-9),(73+1.5*t,-3),(73,-9+6*t),(74.5,-9+6*t)])
 assert abs(min(final.nearest(p)[0] for p in vertices)-D)<.01
 print('Rebuilt the full timing ring. The closest sampled trough boundary is %.2f km away. The 06:30 sighting needs %.1f km/h.'%(D,v))
def from_file():
 compiler=shutil.which('cc')or shutil.which('clang')or shutil.which('gcc')
 if not compiler:raise RuntimeError('A C compiler is required.')
 path=next(Path('inputs/geo').glob('0177_*.gsf.mb121.gz'))
 assert hashlib.sha256(path.read_bytes()).hexdigest()==next(r['sha256']for r in rows('all-sonar-segments')if r['segment']=='177')
 with tempfile.TemporaryDirectory()as temp:
  raw=Path(temp)/'survey.gsf';exe=Path(temp)/'reader'
  with gzip.open(path,'rb')as src,raw.open('wb')as dest:shutil.copyfileobj(src,dest)
  subprocess.run([compiler,'-O2','-w','-DUSE_DEFAULT_FILE_FUNCTIONS','-Ivendor/gsf','scripts/readgsf.c',*map(str,sorted(Path('vendor/gsf').glob('gsf*.c'))),'-lm','-o',str(exe)],check=True)
  result=subprocess.run([str(exe),str(raw)],capture_output=True,check=True)
 a=np.frombuffer(result.stdout,dtype=dtype);assert len(a)==380928
 ok=(a['pingflag'].astype(int)&1==0)&(a['beamflag'].astype(int)&1==0)&(a['depth']>0)
 assert ok.sum()==369527
 v=a[ok];head=v['heading'].astype(float)+np.degrees(np.arctan2(v['across'].astype(float),v['along']))
 lon,lat,_=G.fwd(v['lon'],v['lat'],head,np.hypot(v['across'],v['along']))
 for r in rows('unbinned-groups')[:2]:
  L,B=float(r['lon']),float(r['lat'])
  az,_,d=G.inv(np.full(len(v),L),np.full(len(v),B),lon,lat)
  core=d<32;assert (int(core.sum()),len(np.unique(v['ping'][core])))==({'U01':(43,7),'U02':(47,6)}[r['id']])
  if r['id']=='U01':
   u=np.c_[d*np.sin(np.radians(az)),d*np.cos(np.radians(az)),np.ones(len(d))]
   ring=(d>=96)&(d<216);z=v['depth']
   m=least_squares(lambda p:u[ring]@p-z[ring],np.linalg.lstsq(u[ring],z[ring],rcond=None)[0],loss='soft_l1',f_scale=1.).x
   rise=np.median(u[core]@m-z[core]);assert abs(rise-8.028)<.02
   same=ring&(abs(v['angle']-np.median(v['angle'][core]))<1.5);gain=np.median(v['cal'][core])-np.median(v['cal'][same]);assert abs(gain-17)<.01
   print('From the original processed GSF, U01 has %d returns, an %.2f m rise and a %.1f dB same-angle echo difference.'%(core.sum(),rise,gain))
  else:print('U02 core checked from the same source segment.')
def raster():
 n=0;count=0
 with rio.open('output/maps/PD20T201-coverage-25m.tif') as d, rio.open('output/maps/PD20T201-depth-25m.tif') as z,rio.open('output/maps/PD20T201-echo-25m.tif')as e:
  assert d.crs==z.crs==e.crs and d.transform==z.transform==e.transform
  for _,w in d.block_windows(1):
   a=d.read(1,window=w);b=z.read(1,window=w);c=e.read(1,window=w)
   assert np.array_equal(a>0,b>0) and np.array_equal(a>0,c!=e.nodata)
   n+=int(a.sum());count+=int((a>0).sum())
 assert n==17188781 and count==4178923
 print('All three survey rasters align. %d accepted measurements in %d occupied bins.'%(n,count))
def optical():
 record=rows('shadow-test')[1];p=np.load('analysis/shadow-samples.npz',allow_pickle=False)['B8'][1].astype(float)
 y,x=np.mgrid[-100:101,-100:101];r=np.hypot(x,y);im=gaussian_filter(p,2.3);ok=(r>11)&(r<60)&(minimum_filter(p,25)>0)
 j,i=np.unravel_index(np.argmin(np.where(ok,im,np.inf)),p.shape)
 E,N=float(record['easting']),float(record['northing']);tr=Transformer.from_crs(int(record['epsg']),4326,always_xy=True)
 az,_,D=G.inv(*tr.transform(E,N),*tr.transform(E+15*(i-100),N-15*(j-100)))
 diff=abs((az-float(record['sun_azimuth']))%360-180);assert round(D)==424 and round(diff,1)==.6
 print('Shadow example from the original 16-bit pixels, %.1f m separation and %.2f degrees difference.'%(D,diff))
def underwater():
 import hashlib,zlib
 from scipy.signal import butter,sosfiltfilt,resample_poly
 files={3250:'PAKIM-531A7289.DAT',3315:'3315_PerthCanyon-531A728A.DAT'}
 peaks=[];summary=rows('imos-levels')
 for site,fn in files.items():
  item=next(r for r in rows('imos-files')if r['id']==str(site) and r['target']=='True')
  q=next(r for r in summary if r['id']==str(site)and r['band_hz']=='5-20'and r['target']=='True')
  data=(Path('inputs/imos')/fn).read_bytes()
  assert hashlib.sha256(data).hexdigest()==q['sha256'] and f'{zlib.crc32(data):08x}'==item['crc']
  assert int(item['size'])==len(data)
  # Confirm the UTC offset using the public per-instrument clock table.
  l=(Path('inputs/imos')/('MH370-IMOSFilesLocation%d.txt'%site)).read_text().splitlines()
  h=next(x.split()[2]for x in l if x.startswith(item['file']));hh,mm,ss=map(float,h.split(':'))
  start=hh*3600+mm*60+ss;assert abs(start-float(q['s']))<1e-6
  payload=data.split(b'\n',5)[5].split(b'\nRecord Marker\n')[0]
  sig=np.frombuffer(payload,dtype='>u2').astype(np.float64)
  x=resample_poly(sig-np.mean(sig),up=1,down=60)
  y=sosfiltfilt(butter(4,[5,20],btype='bandpass',output='sos',fs=100),x)
  # A cumulative sum avoids the FFT convolution used by the original screening script.
  cum=np.concatenate(([0.0],np.cumsum(y*y)))
  rms=np.sqrt((cum[500:]-cum[:-500])/500)
  centres=np.arange(len(rms))+250;keep=(centres>=500)&(centres<len(x)-500)
  pk=centres[keep][np.argmax(rms[keep])]/100;ratio=20*np.log10(rms[keep].max()/np.median(rms[keep]))
  assert abs(pk-float(q['peak_offset_s']))<.011 and abs(ratio-float(q['contrast_db']))<.001
  rank=1+sum(float(k['contrast_db'])>float(q['contrast_db'])for k in summary if k['id']==str(site)and k['band_hz']=='5-20')
  assert rank==int(q['rank_in_set'])
  print('IMOS %d peak %.3f s from midnight UTC. %.2f dB, rank %d/96.'%(site,start+pk,ratio,rank))
  peaks.append(start+pk)
 if abs(peaks[0]-peaks[1]+53.596)>.011:raise ValueError('Unexpected inter-site difference')
 c1=74.087,-3.445
 d1=G.inv(*c1,121+15.06/60,-15-29.002/60)[2];d2=G.inv(*c1,115+.068/60,-31-52.033/60)[2]
 assert abs((d1-d2)/1486-18.333)<.02 and abs(G.inv(*c1,72.493307,-7.645545)[2]/1000-496.935)<.01
 print('Scott minus Perth from raw signals %.2f s and from C1 at 1,486 m/s %+.2f s.'%(peaks[0]-peaks[1],(d1-d2)/1486))
def reef_optical():
 import re
 mtl=Path('inputs/colvo/20140322-MTL.txt').read_text()
 sun=float(re.search(r'^\s*SUN_AZIMUTH = (.*)$',mtl,re.M)[1]);anti=(sun+180)%360
 dy,dx=np.mgrid[-100:101,-100:101];radius=np.hypot(dy,dx);mask=(radius>11)&(radius<60)
 count=0;total=0
 with rio.open('inputs/colvo/20140322-pad.tif')as src:
  grid=src.read(1);tr=Transformer.from_crs(src.crs,4326,always_xy=True)
  stored=next(s for s in rows('colvocoresses-sources')if s['band']=='B8'and s['day']=='20140322')
  assert hashlib.sha256(grid[100:-100,100:-100].astype('<u2').tobytes()).hexdigest()==stored['sha256_uint16le']
  for rec in rows('colvocoresses-review'):
   y,x=int(rec['row']),int(rec['col']);a=grid[y:y+201,x:x+201]
   assert a.min()>0 and a[100,100]==float(rec['height_DN'])+float(rec['background_DN'])
   blurred=gaussian_filter(a.astype(float),2.3)
   j,i=np.unravel_index(np.argmin(np.where(mask,blurred,np.inf)),a.shape)
   assert i-100==int(rec['shadow_dx_px']) and j-100==int(rec['shadow_dy_px'])
   origin=tr.transform(*src.xy(y+100,x+100));dark=tr.transform(*src.xy(y+j,x+i))
   assert G.inv(*origin,float(rec['lon']),float(rec['lat']))[2]<.02
   az,_,distance=G.inv(*origin,*dark);diff=abs((az-anti+180)%360-180)
   assert abs(distance-float(rec['darkest_m']))<1.e-4 and abs(diff-float(rec['separation_deg']))<1.e-4
   count+=int(diff<=10);total+=1
 assert (total,count)==(62,19)
 print('All 62 spots rechecked against the 16-bit reef raster and solar metadata. %d aligned within 10 degrees.'%count)
def spot_overlap():
 import json
 import shapely as sh
 from datetime import datetime,timezone
 raw=np.load('analysis/proximity.npz');matches=[]
 scenes=rows('spot5-catalogue')
 for s in scenes:
  if s['coast_relevant_date']!='True':continue
  t=(datetime.fromisoformat(s['acquired_utc'].replace('Z','+00:00'))-datetime(2014,3,8,tzinfo=timezone.utc)).total_seconds()/21600
  i=int(t);w=t-i;footprint=sh.from_wkt(s['polygon'])
  for model in raw.files:
   a=(1-w)*raw[model][i]+w*raw[model][i+1]
   for idx in np.flatnonzero(sh.contains_xy(footprint,*a)):
    matches.append((model,idx,s['id']))
    fixed=next(r for r in rows('spot5-overlap')if r['product']==s['id'])
    geom=json.loads((Path('inputs/sensors/cnes')/(fixed['scene']+'-stac.json')).read_text())['geometry']
    assert sh.geometry.shape(geom).contains(sh.Point(*a[:,idx]))
    alt=(1-w)*raw['GLORYS'][i,:,idx]+w*raw['GLORYS'][i+1,:,idx]
    assert not sh.geometry.shape(geom).contains(sh.Point(*alt))
    assert abs(G.inv(*a[:,idx],*alt)[2]/1000-float(fixed['model_disagreement_km']))<.0001
 assert len(matches)==4 and {(a,b)for a,b,c in matches}=={('GlobCurrent',1727)}
 print('All 22 SPOT scenes checked against both drift models. Four overlapping products, one model and one release.')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Use regular Python with assertions enabled.')
 timing();from_file();raster();optical();reef_optical();spot_overlap();underwater()
