from ausraw import *
from auscheck import sites
import numpy as np, rasterio as rr
from pyproj import Transformer,Geod
def extract(n=None):
 zz=look(z150,'au150');d=zz.fp;m=next(x for x in zz.infolist()if x.filename.lower().endswith('.tif'))
 f=base/m.filename
 if not f.exists():
  import tempfile
  with tempfile.TemporaryFile() as tmp:
   h=hashlib.sha256()
   with requests.get(z150,stream=True,timeout=135)as r:
    r.raise_for_status();print('Len',r.headers.get('Content-Length'),flush=True)
    for x in r.iter_content(1024*1024):tmp.write(x);h.update(x)
   assert tmp.tell()==d.n
   with zipfile.ZipFile(tmp)as zi:
    with zi.open(m.filename)as src,open(f,'wb')as dst:
     while a:=src.read(1024**2):dst.write(a)
   (base/'ausdepth-source.json').write_text(json.dumps(dict(url=z150,source_archive_sha256=h.hexdigest(),member=m.filename,sha256=hashlib.file_digest(open(f,'rb'),'sha256').hexdigest(),crc32='%08x'%m.CRC)))
 with rr.open(f)as src:
  print(src.shape,src.crs,src.dtypes,src.nodata,src.res,src.bounds)
  project=Transformer.from_crs(4326,src.crs,always_xy=True)
  for name,pt in (sites|{'IOS-001-alt':(89+2/60,-37-40/60)}).items():
   x,y=project.transform(*pt);r,c=src.index(x,y)
   w=rr.windows.Window(c-100,r-100,201,201)
   p=src.profile.copy();p.update(width=201,height=201,transform=src.window_transform(w),tiled=False,compress='deflate');p.pop('blockxsize',None);p.pop('blockysize',None)
   buf=src.read(1,window=w,masked=True)
   print(name,pt,r,c,buf[100,100],np.mean(buf[97:104,97:104]),np.min(buf),np.max(buf))
   with rr.open(base/(name+'-150m.tif'),'w',**p)as dst:dst.write(buf,1)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as ex:
  b=ex.submit(look,z150.replace('Bathymetry','Backscatter').replace('150m','30m'),'au30')
  extract()
