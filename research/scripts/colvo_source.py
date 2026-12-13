"""Retrieve USGS Landsat Collection 1 multispectral windows at Colvocoresses Reef. Leave full public source objects in place."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
import requests,sys,json,hashlib
import numpy as np,pandas as pd
import rasterio as rio
from rasterio.windows import Window
from rasterio.warp import transform_bounds
from pyproj import Transformer
root=Path('inputs/colvo');root.mkdir(exist_ok=True)
bbox=(72.555,-4.959,72.716,-4.811)
def archive(day):
 f=root/(day+'-inventory.json')
 if not f.exists():
  url='https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?'+urlencode({'prefix':'LC08/01/145/063/LC08_L1TP_145063_'+day,'maxResults':40})
  r=requests.get(url,timeout=40);r.raise_for_status()
  if 'items'not in r.json():
   url=url.replace('LC08_L1TP_','LC08_L1GT_');r=requests.get(url,timeout=40);r.raise_for_status()
  f.write_bytes(r.content);Path(str(f)+'.url').write_text(url)
  print(day,len(r.json().get('items',[])),flush=True)
 return {f['name'].split('_')[-1].split('.')[0]:'https://storage.googleapis.com/gcp-public-data-landsat/'+f['name']for f in json.loads(f.read_bytes()).get('items',[])}
def crop(kv):
 day,b=kv;links=archive(day)
 if b not in links:return
 addr=links[b];p=root/(day+'-'+b+'.tif')
 if not p.exists():
  with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=2,GDAL_HTTP_RETRY_DELAY=3,GDAL_CACHEMAX=25000000):
   with rio.open('/vsicurl/'+addr)as src:
    x0,y0,x1,y1=transform_bounds(4326,src.crs,*bbox);r1,c0=src.index(x0,y0);r0,c1=src.index(x1,y1)
    win=Window(c0,r0,c1-c0+1,r1-r0+1);a=src.read(1,window=win,boundless=True,fill_value=0)
    t=src.window_transform(win)
    with rio.open(p.with_suffix('.tmp.tif'),'w',driver='GTiff',dtype=a.dtype,width=a.shape[1],height=a.shape[0],count=1,crs=src.crs,transform=t,nodata=0,compress='deflate',predictor=2) as ds:ds.write(a,1)
    p.with_suffix('.tmp.tif').rename(p);Path(str(p)+'.url').write_text(addr)
 with rio.open(p)as ds:
  a=ds.read(1);print(day,b,ds.crs,a.shape,np.percentile(a,[0,20,50,95,100]),flush=True)
 return p
def getbands(ds,bands):
 with ThreadPoolExecutor(3)as ex:list(ex.map(crop,[(d,b)for d in ds for b in bands]))
def halo(day):
 link=archive(day)['B8'];dest=root/(day+'-pad.tif')
 if not dest.exists():
  with rio.open(root/(day+'-B8.tif'))as data:
   ref=data.read(1);start=data.transform*(.5,.5)
  with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=2,GDAL_HTTP_RETRY_DELAY=3,GDAL_CACHEMAX=25000000):
   with rio.open('/vsicurl/'+link)as f:
    j,i=f.index(*start);w=Window(i-100,j-100,ref.shape[1]+200,ref.shape[0]+200)
    a=f.read(1,window=w,boundless=True,fill_value=0)
    assert np.array_equal(a[100:-100,100:-100],ref)
    with rio.open(dest.with_suffix('.tmp.tif'),'w',driver='GTiff',dtype=a.dtype,width=a.shape[1],height=a.shape[0],count=1,crs=f.crs,transform=f.window_transform(w),nodata=0,compress='deflate',predictor=2)as r:r.write(a,1)
    dest.with_suffix('.tmp.tif').rename(dest);Path(str(dest)+'.url').write_text(link)
    print(day,a.shape,'verified central crop, missing in halo',int((a==0).sum()),flush=True)
if __name__=='__main__':
 days=['20140218','20140306','20140322','20140407','20140423']
 with ThreadPoolExecutor(3)as ex:list(ex.map(archive,days))
 crop(('20140322','B8'))
 getbands(days,['B8','BQA','B2','B3','B4','B5','B6','B9'])
 with ThreadPoolExecutor(3)as ex:list(ex.map(halo,days))
