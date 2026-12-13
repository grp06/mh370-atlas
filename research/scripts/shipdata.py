"""Read only selected compressed days from the public 2014 Zenodo archives and check each member CRC."""
from pathlib import Path
import zipfile,io,requests,hashlib,zlib,json,pandas as pd,numpy as np,sys,os,time
from regions import areas,marks,G
p=Path('inputs/ocean');p.mkdir(exist_ok=True);records=Path('inputs/geo/gfwzenodo.json')
files={r['key']:r for r in json.load(open(records))['files']}
def get(url,start,end,target):
 if target.exists():return target.read_bytes()
 h={'Accept-Encoding':'identity'}
 if start is not None:h['Range']=f'bytes={start}-{end-1}'
 for n in range(3):
  r=requests.get(url,headers=h,stream=True,timeout=75)
  if r.status_code in [429,502,503,504]:
   if n==2:r.raise_for_status()
   time.sleep(max(2**(n+1),int(r.headers.get('Retry-After',1))));continue
  r.raise_for_status()
  if start is not None:
   assert r.status_code==206 and r.headers.get('Content-Range','').startswith('bytes %d-%d/'%(start,end-1)),(r.status_code,r.headers.get('Content-Range'))
  data=r.content;target.write_bytes(data);Path(str(target)+'.url').write_text(url);return data
class Fetch(io.RawIOBase):
 def __init__(self,name):
  self.m=files[name];self.n=self.m['size'];self.u=self.m['links']['self'];self.a=self.n-95000;self.b=self.n;self.key=name
  self.buf=get(self.u,self.a,self.b,p/(name+'.tail'));self.i=0
 def seek(self,i,whence=0):
  self.i=[0,self.i,self.n][whence]+i;return self.i
 def tell(self):return self.i
 def seekable(self):return True
 def read(self,n=-1):
  if n==-1:n=self.n-self.i
  n=min(n,self.n-self.i)
  if not(self.a<=self.i and self.i+n<=self.b):
   l,r=self.i,min(self.n,max(self.i+n,self.i+self.size+800))
   self.buf=get(self.u,l,r,p/(self.key+'-'+str(l)+'.part'));self.a=l;self.b=r
  x=self.i-self.a;buf=self.buf[x:x+n];self.i+=len(buf);return buf
def subset(kind,days):
 k='fleet-daily-csvs-100-v3-2014.zip' if kind=='fleet' else 'mmsi-daily-csvs-10-v3-2014.zip'
 d=Fetch(k);z=zipfile.ZipFile(d);print('directory',len(z.namelist()),z.namelist()[0],flush=True)
 for day in days:
  date='2014-03-%02d'%day
  name=next(i for i in z.namelist()if i.endswith(date+'.csv'));rec=z.getinfo(name);d.size=rec.compress_size
  desk=p/(kind+'-'+date+'.csv')
  if desk.exists():print('saved',desk);continue
  raw=z.read(name)
  assert zlib.crc32(raw)==rec.CRC
  q=pd.read_csv(io.BytesIO(raw));print(name,len(q),q.columns.to_list(),flush=True)
  latkey=next(i for i in q if 'lat' in i);lonkey=next(i for i in q if 'lon' in i)
  q=q[q[latkey].between(-11,4)&q[lonkey].between(70,78)]
  q.to_csv(desk,index=False)
  print('subset',len(q),q.head(3).to_string(index=False),flush=True)
  m={'archive':k,'archive_checksum':d.m['checksum'],'archive_url':d.u,'member':name,'uncompressed_sha256':hashlib.sha256(raw).hexdigest(),'crc32':format(rec.CRC,'08x'),'offset':rec.header_offset,'size':rec.compress_size,'rows_saved':len(q)}
  desk.with_suffix('.json').write_text(json.dumps(m))
def notes():
 for key in ['README-fleet-v3.txt','README-known-issues-v3.txt','README-mmsi-v3.txt']:
  u=files[key]['links']['self'];d=get(u,None,None,p/key);assert 'md5:'+hashlib.md5(d).hexdigest()==files[key]['checksum']
if __name__=='__main__':
 if sys.argv[1]=='notes':notes()
 else:subset(sys.argv[1],[int(i)for i in sys.argv[2:]])
