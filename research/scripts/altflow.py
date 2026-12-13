"""Cross-check the two-week displacement and NOAA controls using a finer daily reanalysis with separate ocean physics."""
from current import *
from drift import seeds,Field,G
from scipy.ndimage import map_coordinates
import pandas as pd
class AltField(Field):
 def __init__(self):
  self.o=o=Ocean('cmems_mod_gl').setup()
  o.name='glorys'
  path=folder/'cmems_mod_gl_timeChunked.json';o.url=path.with_suffix('.json.url').read_text().rsplit('/',1)[0];o.meta=json.loads(path.read_text())['metadata']
  assert o.t[o.t0]==o.start or abs(o.t[o.t0]-o.start)<=12
  self.level=o.elev
  self.j=np.flatnonzero((o.y>=-14)&(o.y<=4.9));self.i=np.flatnonzero((o.x>=52)&(o.x<=84))
  print('time, lat, lon, height',o.t[o.t0]-o.start,o.y[[0,-1]],o.x[[0,-1]],o.h[[0,1,-2,-1]],o.t0,o.elev,flush=True)
  print('page ranges',self.j[[0,-1]],self.i[[0,-1]],flush=True)
  assert np.ptp(self.j//512)==0 and np.ptp(self.i//2048)==0
  self.xx=o.x[self.i];self.yy=o.y[self.j]
  self.v={}
 def acquire(self,level,nt):
  o=self.o
  path=cache/f'glorys_{level}.npz'
  if path.exists():
   with np.load(path)as v:
    a=v['a']
    if len(a)>=nt:self.v[level]=a;return
  def get(pair):
   day,k=pair
   tile=o.chunk(k,(o.t0+day,level,self.j[0]//512,self.i[0]//2048),False)
   return tile[0,0][np.ix_(self.j%512,self.i%2048)]
  with cf.ThreadPoolExecutor(4)as e:
   a=np.array(list(e.map(get,[(i,k) for i in range(nt)for k in ['uo','vo']]))).reshape(nt,2,len(self.j),len(self.i))
  print('acquired',level,nt,a.shape,np.percentile(a[a!=-32767],[1,50,99]),flush=True)
  np.savez_compressed(path,a=a);self.v[level]=a
 def current(self,t,x,y):
  xi=(x-self.xx[0])*12;yi=(y-self.yy[0])*12
  src=self.v[self.level][t];v=[]
  for w in src:
   # Ignore masked neighbours and stop if closest grid cell is invalid
   support=map_coordinates((w!=-32767).astype(float),[yi,xi],order=1,cval=0.)
   ok=map_coordinates((w!=-32767).astype(float),[yi,xi],order=0,cval=0.)>0.
   z=map_coordinates(np.where(w!=-32767,w,0).astype(float),[yi,xi],order=1,cval=0.)
   z=np.where(ok,z/np.maximum(support,1e-9),np.nan)*float(self.o.meta['uo/.zattrs']['scale_factor'])
   v.append(z)
  return np.array(v)
def verify(f):
 ids=['300234060650120','101668'];rows=[]
 for key in ids:
  dat=pd.read_csv('inputs/geo/gdp_'+key+'.csv',skiprows=[1]).iloc[:57]
  obs=dat[['longitude','latitude']].to_numpy()
  z=np.array([obs[0]]).T
  for step,(a,b) in enumerate(obs):
   u,v=z[:,0];s=obs[0]
   rows.append(dict(id=key,time=dat.time[step],level_m=abs(f.o.h[f.level]),day=step/4,lon=a,lat=b,simulated_lon=u,simulated_lat=v,observed_displacement_km=G.inv(*s,a,b)[2]/1000,simulated_displacement_km=G.inv(*s,u,v)[2]/1000,position_error_km=G.inv(u,v,a,b)[2]/1000))
   if step==56:break
   m=np.zeros(1,dtype=int);t=step//4;z+=21600*f.vector(t,*(z+10800*f.vector(t,*z,m)),m)
 q=pd.DataFrame(rows);print(q[q.day.isin([1,5,10,14])].round(2).to_string(index=False),flush=True);return q
def simulate(f):
 pts=seeds().iloc[:1936].copy();mode=pts['mode'].to_numpy()
 z=pts[['x','y']].to_numpy().T.copy();trace=[z.copy()]
 for t in range(15):
  for j in range(4):
   ok=np.isfinite(z[0])&np.isfinite(z[1])
   m=mode[ok];d=z[:,ok]
   z[:,ok]+=21600*f.vector(t,*(d+10800*f.vector(t,*d,m)),m)
  trace.append(z.copy())
 z=np.array(trace);np.savez_compressed('analysis/glorys.npz',trace=z.astype('f'))
 pts['day14_lon']=z[14,0];pts['day14_lat']=z[14,1];pts['km14']=G.inv(z[0,0],z[0,1],z[14,0],z[14,1])[2]/1000
 summary=pts.groupby(['region','mode']).agg(n=('x','size'),valid14=('day14_lon','count'),median14_km=('km14','median'),lon14=('day14_lon','median'),lat14=('day14_lat','median'))
 print(summary.round(2),flush=True);summary.to_csv('output/alt-drift-summary.csv')
if __name__=='__main__':
 f=AltField();first=f.level;second=np.argmin(abs(abs(f.o.h)-15))
 f.acquire(first,15);simulate(f);x=verify(f)
 f.level=second;f.acquire(second,14);y=verify(f)
 pd.concat([x,y]).to_csv('output/alt-drifter-check.csv',index=False)
