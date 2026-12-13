"""Save checksums, original grid geometry and the 118 full-bit-depth review chips. Recreate a selected crop with --restore."""
from pathlib import Path
import hashlib,sys,csv,os,tempfile,json
import rasterio as rio,numpy as np,pandas as pd
from rasterio.windows import Window
from rasterio.transform import Affine
from pyproj import Transformer
from contextlib import ExitStack
folder=Path('inputs/landsat');ma=Path('output/landsat-crop-index.csv')
def digest(path):
 with open(path,'rb')as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def pixelcheck(src):
 h=hashlib.sha256()
 for y in range(0,src.height,512):
  h.update(src.read(1,window=Window(0,y,src.width,min(512,src.height-y))).astype('<u2',copy=False).tobytes())
 return h.hexdigest()
def record():
 rasters=sorted(folder.glob('*.tif'));assert len(rasters)==50
 rows=[]
 for path in rasters:
  with rio.open(path)as src:
   assert src.dtypes[0]=='uint16'
   rows.append(dict(window=path.stem.rsplit('_',1)[0],band=path.stem.rsplit('_',1)[1],name=path.name,epsg=src.crs.to_epsg(),width=src.width,height=src.height,**dict(zip('abcdef',src.transform[:6])),file_sha256=digest(path),pixels_uint16le_sha256=pixelcheck(src),url=path.with_suffix('.url').read_text().strip()))
 pd.DataFrame(rows).to_csv(ma,index=False)
 q=pd.read_csv('output/landsat-visual-review.csv',dtype={'window':str});samples=[];locs=[]
 with ExitStack() as stack:
  src={k:stack.enter_context(rio.open(folder/(k+'_B8.tif')))for k in q.window.unique()};tx={k:Transformer.from_crs(d.crs,4326,always_xy=True)for k,d in src.items()}
  for i,r in q.iterrows():
   d=src[r.window];w=Window(r.x-50,r.y-50,101,101);a=d.read(1,window=w)
   lon,lat=tx[r.window].transform(*d.xy(r.y,r.x))
   assert abs(lon-r.lon)<1e-5 and abs(lat-r.lat)<1e-5 and a.shape==(101,101)
   samples.append(a);locs.append(dict(type='Feature',geometry=dict(type='Point',coordinates=[lon,lat]),properties=dict(row=i,window=r.window,order=int(r.order),before=r.window[:8]<'20140308',label='Visual check only. No confirmed wreckage.')))
 np.savez_compressed('analysis/landsat-samples.npz',B8=np.stack(samples),window=np.asarray(q.window.values,dtype=str),order=q.order.values,lon=q.lon.values,lat=q.lat.values)
 Path('output/landsat-review-points.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=locs)))
 print('inputs',len(rows),'samples',len(samples),'pre-event',sum(f['properties']['before'] for f in locs),flush=True)
def restore(name):
 from itertools import chain
 row=next(r for r in chain(csv.DictReader(ma.open()),csv.DictReader(Path('output/landsat-edge-index.csv').open())) if r['name']==name)
 base=Path('inputs/edges')if 'wide_' in name else folder
 if name!=Path(name).name or not row['url'].startswith('https://storage.googleapis.com/gcp-public-data-landsat/'):raise ValueError('Unexpected entry')
 dest=base/name;base.mkdir(exist_ok=True,parents=True)
 if not dest.exists():
  with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=2,GDAL_HTTP_RETRY_DELAY=2,GDAL_CACHEMAX=60000000),rio.open('/vsicurl/'+row['url'])as d:
   assert int(row['epsg'])==d.crs.to_epsg()
   transform=Affine(*[float(row[k])for k in 'abcdef'])
   left,top=~d.transform*(transform.c,transform.f);i,j=round(left),round(top);width,height=int(row['width']),int(row['height'])
   w=Window(i,j,width,height);assert d.window_transform(w).almost_equals(transform)
   meta=d.profile.copy();meta.update(width=width,height=height,transform=transform,tiled=True,compress='deflate',predictor=2,blockxsize=512,blockysize=512)
   with tempfile.TemporaryDirectory(dir=base)as tmp:
    loc=Path(tmp)/name
    with rio.open(loc,'w',**meta)as dst:
     for y in range(0,height,512):
      n=min(height-y,512);dst.write(d.read(1,window=Window(i,j+y,width,n)),1,window=Window(0,y,width,n))
    with rio.open(loc)as check:assert pixelcheck(check)==row['pixels_uint16le_sha256']
    os.replace(loc,dest)
  dest.with_suffix('.url').write_text(row['url'])
 with rio.open(dest)as check:assert pixelcheck(check)==row['pixels_uint16le_sha256']
 print('Verified pixels',name)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='--restore':
  for name in sys.argv[2:]:restore(name)
 else:record()
