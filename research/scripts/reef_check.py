"""Test proximity to shore and reefs using separate six-hour ocean integrations.
No simulated beaching, wave run-up, reef passage, salvage claim or probability.
"""
from pathlib import Path
import numpy as np,pandas as pd, shapely as shp
from pyproj import Transformer
from baarah_test import Extended,Field
import json,sys,datetime as dt, time
p=Path('inputs/sensors')
out=Path('output')
crs='+proj=aeqd +lat_0=-1 +lon_0=73 +ellps=WGS84 +units=m +no_defs'
project=Transformer.from_crs(4326,crs,always_xy=True)
def tracks():
 seq=pd.read_csv('analysis/seeds.csv').iloc[:1936];src=seq[['x','y']].values.T.copy()
 fpath=Path('analysis/proximity.npz')
 if fpath.exists():return seq,{k:v for k,v in np.load(fpath).items()}
 saved={}
 for model,f in [('GLORYS',Extended()),('GlobCurrent',Field())]:
  if model=='GLORYS':
   f.gettiles();chk=np.load('analysis/baarah.npz')['extended']
  else:chk=np.load('analysis/drift.npz')['trace'][:18,:,:1936]
  z=src.copy();m=seq['mode'].to_numpy();a=[z.copy()]
  for t in range(17):
   for q in range(4):
    ok=np.isfinite(z).all(0);uu=z[:,ok];md=m[ok]
    v=f.vector(t,*uu,md);valid=np.isfinite(v).all(0)
    if valid.any():v[:,valid]=f.vector(t,*(uu[:,valid]+10800*v[:,valid]),md[valid])
    z[:,ok]+=21600*v
    a.append(z.copy())
  tr=np.array(a)
  assert np.allclose(tr[::4],chk,equal_nan=True,atol=1e-5)
  print(model,'daily positions agree',np.nanmax(abs(tr[::4]-chk)),flush=True);saved[model]=tr
 np.savez_compressed(fpath,**saved)
 return seq,saved
def polygons(kind):
 a=[]
 for f in sorted(p.glob(kind+'-*.json')):
  g=shp.get_parts(shp.from_geojson(f.read_bytes()))
  a.extend(shp.get_parts(g))
 a=np.array(a)
 if kind=='islands':assert sum(len(json.loads(f.read_bytes())['features']) for f in p.glob(kind+'-*.json'))==1414
 good=shp.is_valid(a)
 a[~good]=shp.make_valid(a[~good])
 u=shp.get_parts(a);u=shp.get_parts(u);a=u[(shp.get_type_id(u)==3)&~shp.is_empty(u)]
 m=shp.centroid(a);x=shp.get_x(m);y=shp.get_y(m)
 # Geographic bands group islands or reefs. Boundaries at gaps between the island groups.
 main=np.select([y<-6.85,y<-6.8,y<-3,y<-.45,y<0,y<1.2,y<1.99,y<2.7],['Southern Chagos','Central Chagos','Northern / central Chagos','Addu','Fuvahmulah','Huvadhu','Laamu vicinity','Thaa / Laamu'],default='North of 2.7 N')
 main[(y< -3)&(y>=-6.85)]='Northern / central Chagos'
 main[(y<-6.85)&(x>72.2)]='Diego Garcia vicinity'
 main[(y>=1.2)&(y<2.7)&(x>=73.25)]='Laamu'
 main[(y>=1.2)&(y<2.7)&(x<73.25)]='Thaa'
 a=shp.transform(a,project.transform,interleaved=False)
 print(kind,len(a),'parts',np.sum(~good),'repaired',flush=True)
 return a,main
def run():
 seq,models=tracks();names=seq['region'].to_numpy();modes=seq['mode'].to_numpy();details=[];grouped=[];timing=[]
 for kind in ['islands','corals']:
  polygons0,labels=polygons(kind)
  tree=shp.STRtree(polygons0)
  for model,tr in models.items():
   # Only segments in the vicinity of the regional data can approach within 25 km.
   x,y=tr[:,0],tr[:,1];u,v=project.transform(x,y)
   use=np.isfinite(u)&np.isfinite(v)&(x>=69)&(x<78)&(y>=-10.5)&(y<8)
   starts=shp.points(u[0],v[0]);ind=tree.nearest(starts);init=shp.distance(starts,polygons0[ind])
   j,k=np.nonzero(use[1:]&use[:-1])
   lines=shp.linestrings(np.stack([np.stack([u[j,k],v[j,k]],1),np.stack([u[j+1,k],v[j+1,k]],1)],1))
   # Per time interval, find the closest feature group. Ties do not affect whether there is an approach.
   (idx,geo),dist=tree.query_nearest(lines,max_distance=25001,return_distance=True,all_matches=False)
   print(kind,model,len(lines),'segments;',len(idx),'close',flush=True)
   a=pd.DataFrame(dict(day_end=(j[idx]+1)/4,trial=k[idx],distance_km=dist/1000,group=labels[geo],lon0=x[j[idx],k[idx]],lat0=y[j[idx],k[idx]],lon1=x[j[idx]+1,k[idx]],lat1=y[j[idx]+1,k[idx]])).sort_values(['day_end','trial'])
   for radius in (5,10,25):
    test=a[a.distance_km<=radius].drop_duplicates('trial',keep='first').copy()
    eligible=init>radius*1000
    test=test[eligible[test.trial.to_numpy()]]
    test.insert(0,'model',model);test.insert(1,'features',kind);test.insert(2,'threshold_km',radius)
    test['region']=names[test.trial];test['mode']=modes[test.trial];test['date_start_utc']=[(dt.datetime(2014,3,8)+dt.timedelta(days=v-.25)).isoformat()+'Z'for v in test.day_end]
    details.append(test)
    for reg in np.unique(names):
     mask=names==reg;sel=test[test.region==reg]
     row=dict(model=model,features=kind,threshold_km=radius,region=reg,total=int(mask.sum()),outside_at_release=int((mask&eligible).sum()),ends_early=int((mask&eligible&~np.isfinite(x[-1])).sum()),approaches=len(sel))
     grouped.append(row)
     for group,t in sel.groupby('group'):
      timing.append({**row,'first_group':group,'n':len(t),'modes':t['mode'].nunique(),'p10_day':t.day_end.quantile(.1),'median_day':t.day_end.median(),'p90_day':t.day_end.quantile(.9)})
 pd.concat(details).to_csv(out/'offshore-first-passes.csv',index=False,float_format='%.6f')
 pd.DataFrame(grouped).to_csv(out/'offshore-screen.csv',index=False)
 tab=pd.DataFrame(timing);tab.to_csv(out/'offshore-by-group.csv',index=False,float_format='%.3f')
 print(tab[(tab.threshold_km==10)&(tab['n']>0)][['model','features','region','outside_at_release','approaches','first_group','n','modes','median_day']].to_string(index=False))
if __name__=='__main__':run()
