"""Landsat reference windows from original panchromatic and visible bands at the seaside link."""
from addu_sources import *
import numpy as np,rasterio as rio
from rasterio.windows import Window
from pyproj import Transformer
from PIL import Image
from datetime import timedelta
def files():
 return {v.stem[-8:]:{f['name'].split('_')[-1].split('.')[0]:'https://storage.googleapis.com/gcp-public-data-landsat/'+f['name']for f in json.loads(v.read_bytes())['items']}for v in sorted(root.glob('addu-145060-*.json'))}
def crop(t):
 day,k=t;url=files()[day][k];dest=root/('reef-'+day+'-'+k+'.tif')
 if dest.exists():return
 with rio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.TIF',GDAL_HTTP_MAX_RETRY=2,GDAL_HTTP_RETRY_DELAY=2,GDAL_CACHEMAX=30000000):
  with rio.open('/vsicurl/'+url)as src:
   x,y=Transformer.from_crs(4326,src.crs,always_xy=True).transform(*addu);j,i=src.index(x,y)
   n=100 if k=='B8'else 50
   win=Window(i-n,j-n,2*n+1,2*n+1);a=src.read(1,window=win)
   assert a.shape==(2*n+1,2*n+1)
   with rio.open(dest,'w',driver='GTiff',dtype=a.dtype,width=a.shape[1],height=a.shape[0],count=1,crs=src.crs,transform=src.window_transform(win),nodata=0,compress='deflate')as dst:dst.write(a,1)
   print(day,k,'pixel',i,j,src.crs,src.res,'centre',a[n,n],np.percentile(a,[10,50,90]),flush=True)
   Path(str(dest)+'.url').write_text(url)
def acquire(keys,bands):
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(crop,[(t,k)for t in keys for k in bands]))
if __name__=='__main__':
 days=list(files());acquire(days[:1],['B8'])
 if (root/('reef-'+days[0]+'-B8.tif')).exists():acquire(days,['B8','B4','B3','B2','B5','BQA'])
