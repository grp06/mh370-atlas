from ausmeta import *
from pathlib import Path
import zipfile,zlib,io,hashlib
class HTTPZip(io.RawIOBase):
 def __init__(self,name,url,size,tail):
  self.name=name;self.url=url;self.n=size;self.buf=tail;self.a=self.n-len(tail);self.b=self.n;self.i=0;self.hint=0
 def seek(self,x,whence=0):
  self.i=[0,self.i,self.n][whence]+x;return self.i
 def tell(self):return self.i
 def read(self,n=-1):
  if n==-1:n=self.n-self.i
  n=min(n,self.n-self.i)
  if not(self.a<=self.i and self.i+n<=self.b):
   a=self.i;b=min(self.n,a+max(n,self.hint+1024))
   path=base/(self.name+'%d-%d.part'%(a,b))
   if not path.exists():
    r=requests.get(self.url,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},timeout=75,stream=True)
    assert r.status_code==206 and r.headers.get('Content-Range','').startswith(f'bytes {a}-{b-1}/')
    path.write_bytes(r.content)
   self.buf=path.read_bytes()
   assert len(self.buf)==b-a
   self.a=a;self.b=b
  p=self.i-self.a;self.i+=n;return self.buf[p:p+n]
 def seekable(self):return True
def pull():
 d=HTTPZip('auzip',zipurl,int((base/'auszip.size').read_text().split('/')[1]),(base/'auszip.tail').read_bytes())
 z=zipfile.ZipFile(d)
 (base/'auszip.list').write_text('\n'.join('%d %s'%(q.file_size,q.filename)for q in z.infolist()))
 for m in z.infolist():
  if 'SJ45/' not in m.filename or m.is_dir() or '_map' in m.filename:continue
  print(m.filename,m.compress_size,m.file_size,flush=True)
  d.hint=m.compress_size
  raw=z.read(m);assert zlib.crc32(raw)==m.CRC
  t=base/Path(m.filename).name;t.write_bytes(raw)
  Path(str(t)+'.json').write_text(json.dumps(dict(url=zipurl,member=m.filename,sha256=hashlib.sha256(raw).hexdigest(),offset=m.header_offset,crc32=f'{m.CRC:08x}')))
  if t.suffix=='.tif':
   import rasterio as rr
   with rr.open(t)as f:print(f.shape,f.bounds,f.crs,f.dtypes,f.nodatavals,f.transform)
if __name__=='__main__':pull()
