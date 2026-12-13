"""Forward sensitivity screen. A trajectory passing an island is not a landfall. No claim of probabilities."""
from current import Ocean,cache
from regions import areas,marks,G
from ranges import Ring
from scipy.optimize import brentq
from pathlib import Path
import numpy as np,concurrent.futures as cf,datetime as dt,sys,pandas as pd,json,os,time
from scipy.ndimage import map_coordinates
z=np.load('analysis/wind.npz');wx,wy=z['x'],z['y'];wu,wv=z['u'],z['v']
class Field:
 def __init__(self):
  self.o=Ocean().setup()
  self.data={}
  self.pool=cf.ThreadPoolExecutor(5)
 def ensure(self,keys):
  missing=[tuple(k) for k in np.unique(keys,axis=0) if tuple(k) not in self.data]
  if not missing:return
  def get(key):
   p=self.o.save_tile(*key)
   with np.load(p) as f:a=np.stack([f['uo'],f['vo']],-1)
   return key,a
  for key,val in self.pool.map(get,missing):self.data[key]=val
 def current(self,t,x,y):
  j=(y+89.875)*4;i=(x+179.875)*4
  jj=j.astype(int);ii=i.astype(int)
  Y=np.array([jj,jj+1,jj,jj+1]).ravel();X=np.array([ii,ii,ii+1,ii+1]).ravel()
  self.ensure(np.column_stack([Y//16,X//16]))
  # 4-neighbor bilinear interpolation. Stop when closest point is unrepresented by this product.
  ids=Y//16*100+X//16
  a=np.empty((len(Y),2))
  for k in np.unique(ids):
   b=ids==k; a[b]=self.data[divmod(k,100)][t,Y[b]%16,X[b]%16,:]
  a=a.reshape(4,-1,2)
  fx=i-ii;fy=j-jj
  w=np.array([(1-fy)*(1-fx),fy*(1-fx),(1-fy)*fx,fy*fx])
  invalid=(a==32767).any(axis=2)
  land=invalid[np.argmax(w,axis=0),np.arange(x.size)]
  w[invalid]=0.;w/=np.maximum(w.sum(0),1.e-10)
  v=(w[:,:,None]*a).sum(axis=0)*.001;v[land]=np.nan
  return v.T
 def vector(self,t,x,y,mode):
  u,v=self.current(t,x,y);xi=(x-wx[0])/(wx[1]-wx[0]);yi=np.interp(y,wy,np.arange(len(wy)))
  dx=map_coordinates(wu[t],[yi,xi],order=1);dy=map_coordinates(wv[t],[yi,xi],order=1)
  w=np.hypot(dx,dy);theta=np.arctan2(dy,dx)+np.deg2rad(np.where(mode==2,20.,0.))
  # Cases are separate alternative drift laws, not occurrence probabilities.
  extra=np.where(mode==1,.012*w,np.where(mode==2,.012*w+.1,np.where(mode==3,.03*w,0.)))
  u+=extra*np.cos(theta);v+=extra*np.sin(theta)
  return np.vstack([u/(111320*np.cos(np.radians(y))),v/110574])
def seeds():
 r=Ring(1169.416,18400,10000)
 points=[]
 for k in ['cross','arrow','bracket','trough','arc']:
  if k=='arc':
   y=np.linspace(-38,-32,121); x=np.array([brentq(lambda lon:r.residual((lon,la)),65,120)for la in y])
  else:
   l,b,e,t=areas[k]
   x,y=np.meshgrid(np.linspace(l,e,11),np.linspace(b,t,11))
  for mode in range(4):points.extend([(k,mode,a,b)for a,b in zip(x.flatten(),y.flatten())])
 return pd.DataFrame(points,columns=['region','mode','x','y'])
def run():
 pts=seeds(); mode=pts['mode'].to_numpy();n=len(pts);end=(dt.date(2015,7,29)-dt.date(2014,3,8)).days
 print('particles',n,'days',end,flush=True)
 z=pts[['x','y']].values.T.copy();trace=np.full((end+1,2,n),np.nan,'f');trace[0]=z
 field=Field()
 for t in range(end):
  for j in range(4):
   ok=np.isfinite(z[0])&(z[0]>28)&(z[0]<120)&(z[1]>-50)&(z[1]<24)
   z[:,~ok]=np.nan
   x,y=z[:,ok];m=mode[ok]; h=21600.
   v=field.vector(t,x,y,m)
   a=np.isfinite(v[0])
   mid=z[:,ok]+.5*h*v
   v[:,a]=field.vector(t,*mid[:,a],m[a])
   z[:,ok]+=h*v
  trace[t+1]=z
  if t in [0,3,7,13] or (t+1)%30==0:print('day',t+1,'tiles',len(field.data),'active',np.isfinite(z[0]).sum(),flush=True)
  if t==13:np.savez_compressed('analysis/early.npz',trace=trace[:15])
 np.savez_compressed('analysis/drift.npz',trace=trace)
 pts.to_csv('analysis/seeds.csv',index=False)
 Path('analysis/tiles.json').write_text(json.dumps([[int(a),int(b)]for a,b in field.data]))
def report():
 pts=pd.read_csv("analysis/seeds.csv")
 z=np.load('analysis/drift.npz')['trace'];x,y=z[:,0,:],z[:,1,:]
 # Sainte-Marie, Réunion. Reaching regional waters never establishes a beaching or an object identity.
 re=(55.55,-20.9);d=G.inv(x,y,np.full_like(x,re[0]),np.full_like(y,re[1]))[2]/1000
 pts['closest_km']=np.nanmin(d,axis=0);pts['closest_day']=np.nanargmin(d,axis=0)
 pts['end_km']=d[-1];pts['day14_lon']=x[14];pts['day14_lat']=y[14]
 pts['days_active']=np.isfinite(x).sum(0)-1
 pts['within100km']=(d<=100).any(axis=0)
 pts['within100km_final90d']=(d[-91:]<=100).any(axis=0)
 pts['within50km']=(d<=50).any(axis=0)
 pts['within200km']=(d<=200).any(axis=0)
 pts['within5deg_day14']=G.inv(x[0],y[0],x[14],y[14])[2]/1000
 pts['day14_distance_km']=pts.pop('within5deg_day14')
 pts['active_end']=np.isfinite(x[-1])
 pts.to_csv('output/drift-trials.csv',index=False)
 table=pts.groupby(['region','mode']).agg(n=('x','size'),valid14=('day14_lon','count'),active_end=('active_end','sum'),near50=('within50km','sum'),near100=('within100km','sum'),near200=('within200km','sum'),near100_last90=('within100km_final90d','sum'),closest=('closest_km','min'),median14_km=('day14_distance_km','median'),lon14=('day14_lon','median'),lat14=('day14_lat','median'))
 print(table.round(2).to_string());table.to_csv('output/drift-summary.csv')
if __name__=='__main__':
 if not Path('analysis/drift.npz').exists():run()
 report()
