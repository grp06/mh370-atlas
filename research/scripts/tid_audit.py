from regions import *
from scipy import ndimage
from scipy.spatial import cKDTree
import pandas as pd
d=np.load('analysis/gebco.npz');u=d['tid']
l,b,r,t=d['box'];lon=l+(np.arange(u.shape[1])+.5)/240;lat=b+(np.arange(u.shape[0])+.5)/240
x,y=np.meshgrid(lon,lat);roi=(x>=72)&(x<=76.5)&(y>=-9.5)&(y<=3)
line=json.load(open('inputs/geo/pd_files.geojson'))['features'];dense=[]
for f in line:
 g=f['geometry']['coordinates']
 for a,z in zip(g,g[1:]):
  if len(a)!=2:continue
  dense.extend(np.linspace(a,z,101))
tree=cKDTree(dense)
out=[]
for code in [11,16,44]:
 mask=roi&(u==code);a=x[mask];e=y[mask];q=tree.query(np.c_[a,e])[0]*111
 print(code,len(q),np.percentile(q,[0,5,50,95,100]).round(2),'within km',[(i,(q<=i).sum().item()) for i in [1,10,20]])
 f,n=ndimage.label(mask,structure=np.ones((3,3)));cnt=np.bincount(f.ravel())
 for k in np.argsort(-cnt)[1:]:
  if cnt[k]<60:continue
  v,w=np.where(f==k);aa=lon[w];ee=lat[v]
  gap=tree.query(np.c_[aa,ee])[0].min()*111
  out.append(dict(tid=code,count=cnt[k],west=aa.min(),south=ee.min(),east=aa.max(),north=ee.max(),km_to_PD_route=gap))
print(pd.DataFrame(out).round(3).groupby('tid').head(7).to_string(index=False));pd.DataFrame(out).to_csv('output/terrain-source-components.csv',index=False)
