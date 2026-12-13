"""Select actual islands nearest to the first modeled 10 km passes, then check the source dates at selected sites."""
from reef_check import *
from shapely.ops import nearest_points
from urllib.parse import urlencode
from islemeta import cmd
from wayback import config
import re
def ranks():
 d=pd.read_csv(out/'offshore-first-passes.csv');d=d[(d.threshold_km==10)&(d.features=='islands')].reset_index(drop=True)
 f=[x for a in sorted(p.glob('islands-*.json'))for x in json.loads(a.read_text())['features']]
 poly=shp.transform(np.array([shp.geometry.shape(x['geometry']) for x in f]),project.transform,interleaved=False)
 starts=np.stack(project.transform(d.lon0,d.lat0),1);ends=np.stack(project.transform(d.lon1,d.lat1),1)
 seg=shp.linestrings(np.stack([starts,ends],1));near=shp.STRtree(poly).nearest(seg)
 assert np.max(abs(shp.distance(poly[near],seg)/1000-d.distance_km))<.0002
 g=[f[i]['properties']for i in near];d['id']=[r['usgs_isid']for r in g];d['island_name']=[r['name_usgso'].strip()or r['name_wcmci'].strip() for r in g]
 coords=np.array([shp.geometry.shape(f[i]['geometry']).representative_point().coords[0]for i in near]);d['longitude']=np.round(coords[:,0],5);d['latitude']=np.round(coords[:,1],5)
 a=d.groupby(['region','group','id','island_name','longitude','latitude','model']).size().unstack('model').fillna(0).astype(int).reset_index()
 a['smaller_count']=np.minimum(a.GLORYS,a.GlobCurrent);a['both']=a.GLORYS+a.GlobCurrent
 a=a.sort_values(['region','smaller_count','both'],ascending=[True,False,False]);a.to_csv(out/'island-passes.csv',index=False)
 print(a.groupby('region').head(6).to_string(index=False),flush=True)
 return a
def samples(a):
 sites={}
 for reg,n in [('arrow',4),('bracket',2),('cross',1),('trough',2)]:
  for row in a[a.region==reg].iloc[:n].itertuples():
   sites[row.id]=(row.longitude,row.latitude)
 days=[10,25586,11952,13240,4073,11334]
 q={}
 for ix,(x,y)in sites.items():
  for key in days:
   it=config[str(key)]
   q[f'share-{ix}-{key}.json']=it['metadataLayerUrl']+'/6/query?'+urlencode(dict(f='json',where='1=1',outFields='*',geometry=json.dumps(dict(spatialReference={'wkid':4326},x=x,y=y),separators=(',',':')),returnGeometry='false',geometryType='esriGeometryPoint',spatialRel='esriSpatialRelIntersects'))
 cmd(q,3)
 rows=[]
 for k,link in q.items():
  if not(p/k).exists():continue
  ix,key=Path(k).stem.split('-')[1:];z=json.loads((p/k).read_bytes());x,y=sites[int(ix)]
  for item in z.get('features',[]):
   v=item['attributes']
   rows.append(dict(id=ix,x=x,y=y,release=key,published=config[key]['itemTitle'][-11:-1],acquired=v.get('SRC_DATE'),source=v.get('SRC_DESC'),resolution_m=v.get('SRC_RES'),url=link))
 tab=pd.DataFrame(rows);tab.to_csv(out/'island-imagery-dates.csv',index=False)
 print(tab.pivot_table(index='id',columns='published',values='acquired',aggfunc='first').to_string(),flush=True)
if __name__=='__main__':
 a=ranks();samples(a)
