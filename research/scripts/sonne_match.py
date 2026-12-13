from geosources import *
from regions import G,distance,areas
from bs4 import BeautifulSoup as bs
import numpy as np,pandas as pd
from scipy.spatial import cKDTree
from shapely.geometry import box,LineString,Point
from shapely.ops import nearest_points
from urllib.parse import urljoin
from pathlib import Path
def arr(y):return np.frombuffer(Path(f'inputs/geo/tid-east-{y}.dods').read_bytes().split(b'Data:\n')[1],dtype='u1',count=1920**2,offset=8).reshape(1920,1920)
def run():
 doc=bs((folder/'so259events.html').read_bytes(),'html.parser')
 rows=[[i.get_text(strip=True) for i in r.select('td,th')] for r in doc.select('tr')]
 trials=pd.DataFrame(rows[1:],columns=rows[0]).iloc[:6,[0,5,6,7,8]].copy()
 trials[['Latitude','Longitude']]=trials[['Latitude','Longitude']].astype(float)
 a=arr(2022);b=arr(2023);c=arr(2026)
 v,u=np.where((a!=11)&(b==11));x=70+(2*u+.5)/240;y=-16+(2*v+.5)/240
 loc=cKDTree(np.c_[x,y]);tri=trials[['Longitude','Latitude']].to_numpy()
 ds,indices=loc.query(tri);trials['nearest_new_multibeam_km']=[distance(q,(x[j],y[j])) for q,j in zip(tri,indices)]
 print(trials.round(4).to_string(index=False));trials.to_csv('output/sonne-stations.csv',index=False)
 profile=[]
 for l,r in [(0,2),(2,4)]:
  p0,p1=tri[l],tri[r];pts=G.npts(*p0,*p1,499)
  for j,(p,ix) in enumerate(zip(pts,loc.query(pts)[1])):
   lon,lat=p
   z=(int((lat+16)*120),int((lon-70)*120))
   aa=np.flatnonzero((a[z[0]]!=11)&(b[z[0]]==11))
   aa=aa[np.abs(aa-z[1])<24]
   profile.append(dict(segment=l//2+1,lon=lon,lat=lat,new_cell=(a[z]!=11 and b[z]==11),nearest_km=distance(p,(x[ix],y[ix])),distance_to_midline_km=distance(p,(70+(np.median(aa)*2+.5)/240,lat)) if aa.size else np.nan))
 test=pd.DataFrame(profile);test.to_csv('output/sonne-line-test.csv',index=False);print('N frac on patch',test.new_cell.sum(),len(test),test.distance_to_midline_km.median(),test.nearest_km.max())
 recent=pd.DataFrame(dict(x=x,y=y));sel=recent[(recent.x<76.5)&(recent.x>=72)&(recent.y>=-9.5)&(recent.y<=0)]
 r=box(*areas['trough']);d=min(distance((q.x,q.y),nearest_points(r,Point(q.x,q.y))[0].coords[0])for q in sel.itertuples())
 print('minimum to trough from stride-2 new cells',d)
def get():
 fetch(('bsh-so259.png',urljoin((folder/'so259bs.html.url').read_text(),'so259_1ga.png')))
if __name__=='__main__':run();get()
