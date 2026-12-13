from geosources import *
import sys,io
from urllib.parse import quote
from pathlib import Path
import rasterio
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform_bounds
from rasterio.transform import array_bounds
import numpy as np,os
land=Path("inputs/landsat");land.mkdir(exist_ok=True)
def assets(day):
 if day=='20140322':idx=folder/'glacier.json'
 else:
  idx=folder/('gcp_'+day+'.json')
  fetch((idx.name,('https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o',{'prefix':'LC08/01/145/059/LC08_L1TP_145059_'+day,'maxResults':30})))
 return {f['name'].split('_')[-1].split('.')[0]:'https://storage.googleapis.com/gcp-public-data-landsat/'+f['name'] for f in json.load(open(idx))['items']}
def source(day,k,bb):
 file=land/(day+'_'+k+'.tif')
 url=assets(day)[k]
 if file.exists():return file
 with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=2,GDAL_HTTP_RETRY_DELAY=2,GDAL_CACHEMAX=60000000):
  with rasterio.open('/vsicurl/'+url) as src:
   print(k,day,src.shape,src.crs,src.res,src.block_shapes,src.bounds,src.overviews(1),flush=True)
   bounds=transform_bounds(4326,src.crs,*bb)
   win=from_bounds(*bounds,transform=src.transform).round_offsets().round_lengths()
   win=win.intersection(Window(0,0,src.width,src.height))
   meta=src.profile.copy()
   meta.update(width=int(win.width),height=int(win.height),transform=src.window_transform(win),tiled=True,compress='deflate',predictor=2,blockxsize=512,blockysize=512)
   tmp=file.with_suffix('.tmp.tif')
   with rasterio.open(tmp,'w',**meta) as dst:
    for pos in range(0,int(win.height),512):
     n=min(512,int(win.height)-pos)
     part=src.read(1,window=Window(win.col_off,win.row_off+pos,win.width,n))
     dst.write(part,1,window=Window(0,pos,int(win.width),n))
   tmp.rename(file);file.with_suffix('.url').write_text(url)
   print(file,round(file.stat().st_size/1e6,1),'MB',flush=True)
 return file
if __name__=='__main__':
 for day in sys.argv[1:]:
  print(assets(day)['B8'])
  for k in ['BQA','B8','B5','B6','B9']:
   source(day,k,(72.6,.91,73.82,1.77))
