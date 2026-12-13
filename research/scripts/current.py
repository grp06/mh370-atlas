"""Stream only geographic chunks used in a trajectory experiment. Store the 510-day slice, not the multiyear global field."""
import json, numpy as np, requests, datetime as dt, concurrent.futures as cf, time, hashlib
from numcodecs import get_codec
from pathlib import Path
folder=Path('inputs/geo')
cache=Path('inputs/currents');cache.mkdir(exist_ok=True)
class Ocean:
 def __init__(self,name='cmems_obs-mo',verbose=False):
  self.name=name
  path=folder/(name+'_geoChunked.json');self.url=path.with_suffix('.json.url').read_text().rsplit('/',1)[0]
  self.meta=json.loads(path.read_text())['metadata'];self.verbose=verbose
 def chunk(self,kind,coordinate,save=True):
  key=kind+'/' +'.'.join(map(str,coordinate))
  url=self.url+'/'+key
  v=self.meta[kind+'/.zarray'];a=self.meta[kind+'/.zattrs']; file=cache/(self.name+'_'+key.replace('/','_')+'.raw')
  if file.exists():raw=file.read_bytes()
  else:
   for i in range(3):
    try:
     r=requests.get(url,timeout=50)
     if r.status_code in [403,404]:raise ValueError((key, r.status_code,r.text[:180]))
     r.raise_for_status();raw=r.content;break
    except (requests.exceptions.Timeout,requests.exceptions.ConnectionError,requests.exceptions.HTTPError):
     if i==2:raise
     time.sleep([1.,4.,8.][i])
   if save:file.write_bytes(raw)
  z=np.frombuffer(get_codec(v['compressor']).decode(raw) if v['compressor'] else raw,dtype=v['dtype']).reshape(v['chunks'])
  if self.verbose:print(key,z.shape,len(raw),flush=True)
  return z
 def setup(self):
  with cf.ThreadPoolExecutor(4) as pool:
   self.x,self.y,self.t,self.h=list(pool.map(lambda k:self.chunk(k,(0,)),['longitude','latitude','time','elevation']))
  self.epoch=dt.datetime(1950,1,1)
  self.start=(dt.datetime(2014,3,8)-self.epoch).total_seconds()/3600
  self.t0=int(np.abs(self.t-self.start).argmin());self.t1=self.t0+510
  self.shape=self.meta['uo/.zarray']['chunks']; self.elev=int(np.abs(self.h).argmin())
  if self.verbose:print('info',self.x[:4],self.y[:4],self.h[:3],self.t0,self.t[self.t0],self.start,self.elev,self.t0//self.shape[0],(self.t1-1)//self.shape[0])
  assert np.all(np.diff(self.t[self.t0:self.t1])==24)
  return self
 def save_tile(self,y,x):
  dest=cache/(self.name+f'_{y:02d}_{x:02d}.npz')
  if dest.exists():return dest
  z={}
  for k in ['uo','vo']:
   a,b=self.t0,self.t1;nt=self.shape[0]
   blocks=[]
   for it in range(a//nt,1+(b-1)//nt):
    try:block=self.chunk(k,(it,self.elev,y,x),False)
    except ValueError as exc:
     if not (isinstance(exc.args[0],tuple) and exc.args[0][1] in (403,404)):raise
     from check_masks import check
     if not check(y,x):raise
     with open('analysis/masked-tiles.txt','a') as out:print('Excluded tile with no returned spatial chunk. Checked all 256 cells on days 0, 150 and 507 via temporal archive.',y,x,k,it,file=out)
     block=np.full(self.shape,32767,dtype=np.int16)
    blocks.append(block[max(a-it*nt,0):min(b-it*nt,nt),0,:,:].copy())
   z[k]=np.concatenate(blocks)
   assert z[k].shape==(510,16,16)
  np.savez_compressed(dest,**z)
  return dest
if __name__=='__main__':
 o=Ocean(verbose=True).setup()
 yi=int(np.searchsorted(o.y,1.3)//16);xi=int(np.searchsorted(o.x,73.22)//16);d=np.load(o.save_tile(yi,xi))
 print(yi,xi,o.x[xi*16:(xi+1)*16][[0,-1]],o.y[yi*16:(yi+1)*16][[0,-1]],np.percentile(d['uo'][0],[0,5,50,95,100]))
