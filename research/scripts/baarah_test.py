"""Forward consistency and reverse sensitivity for the dated Maldives shoreline object. No assumption the object floated or was aircraft debris."""
from altflow import *
from regions import areas,marks
from current import Ocean,cache,folder
from scipy.ndimage import map_coordinates
from shapely import distance,points,box
site=(73.21162,6.81616)
class Extended(AltField):
 def __init__(self):
  super().__init__();o=self.o
  self.j=np.flatnonzero((o.y>=-14)&(o.y<=11));self.i=np.flatnonzero((o.x>=44)&(o.x<=94))
  self.xx=o.x[self.i];self.yy=o.y[self.j]
 def gettiles(self):
  path=cache/'glorys_ext17.npz';o=self.o
  if not path.exists():
   def download(pair):
    day,k=pair;arrays=[]
    for id in np.unique(self.j//512):
     jj=self.j[self.j//512==id];page=o.chunk(k,(o.t0+day,o.elev,id,self.i[0]//2048),False)
     arrays.append(page[0,0][np.ix_(jj%512,self.i%2048)])
    return np.concatenate(arrays,axis=0)
   with cf.ThreadPoolExecutor(4)as pool:
    m=np.array(list(pool.map(download,[(d,k)for d in range(17)for k in ['uo','vo']]))).reshape(17,2,len(self.j),len(self.i))
    np.savez_compressed(path,a=m)
  self.v[self.level]=np.load(path)['a']
def calc(f,z,m,dt):
 tr=[z.copy()];num=abs(dt);h=21600*np.sign(dt)
 for t in range(num):
  day=t if dt>0 else num-t-1
  for q in range(4):
   ok=np.isfinite(z).all(0);a=z[:,ok];md=m[ok]
   if a.shape[1]==0:break
   v=f.vector(day,*a,md);valid=np.isfinite(v).all(0)
   if valid.any():v[:,valid]=f.vector(day,*(a[:,valid]+h*.5*v[:,valid]),md[valid])
   z[:,ok]+=v*h
  tr.append(z.copy())
 return np.array(tr)
def check():
 origin=pd.read_csv('analysis/seeds.csv').iloc[:1936];forward=[];rev=[];raw={}
 for model,f in [('GLORYS',Extended()),('GlobCurrent',Field())]:
  if model=='GLORYS':
   f.gettiles();tr=calc(f,origin[['x','y']].to_numpy().T.copy(),origin['mode'].to_numpy(),17)
   old=np.load('analysis/glorys.npz')['trace'];print('discrepancy first two weeks',np.nanmax(abs(tr[:15]-old[:15])))
   raw['extended']=tr
  else:tr=np.load('analysis/drift.npz')['trace'][:18,:,:1936]
  x,y=tr[:,0],tr[:,1]
  d=G.inv(x,y,np.full_like(x,site[0]),np.full_like(y,site[1]))[2]/1000
  for n,region in enumerate(list(areas)[:4]):
   j=slice(n*484,(n+1)*484);q=d[:,j];i1,i2=np.unravel_index(np.nanargmin(q),q.shape)
   forward.append(dict(model=model,region=region,n=484,n_day17=np.isfinite(q[-1]).sum(),max_lat=np.nanmax(y[:,j]),nearest_km=np.nanmin(q),nearest_day=i1,closest_16_km=np.nanmin(q[16]),closest_17_km=np.nanmin(q[17]),within100km=(q<100).any(axis=0).sum()))
  for t in [16,17]:
   # Offshore seeds. Stop at missing grid cells. This is a scale check, not an inverse probability model.
   arr=[]
   for r in [15,30,60]:
    for bearing in range(0,360,5):
     lon,lat,_=G.fwd(*site,bearing,r*1000)
     for mode in range(4):arr.append((lon,lat,mode))
   v=np.asarray(arr)
   backward=calc(f,v[:,:2].T.copy(),v[:,2].astype(int),-t);raw[model+str(t)]=backward
   x,y=backward[-1];ok=np.isfinite(x)&np.isfinite(y)
   for name,(lo,bo,ri,to)in list(areas.items())[:4]:
    near=G.inv(x,y,np.clip(x,lo,ri),np.clip(y,bo,to))[2]/1000
    rev.append(dict(model=model,days=t,region=name,n=len(v),n_valid=ok.sum(),closest_to_box_km=np.nanmin(near),n_box=(near<.1).sum()))
 print(pd.DataFrame(forward).round(1).to_string(index=False))
 print(pd.DataFrame(rev).round(1).to_string(index=False))
 np.savez_compressed('analysis/baarah.npz',**raw)
 pd.DataFrame(forward).to_csv('output/baarah-forward.csv',index=False);pd.DataFrame(rev).to_csv('output/baarah-reverse.csv',index=False)
if __name__=='__main__':check()
