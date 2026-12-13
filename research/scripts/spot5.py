"""Check actual sensing times in the CNES SPOT World Heritage catalogue. Its ordinary datetime has a different meaning."""
from cnes import *
from regions import areas
import pandas as pd,numpy as np,shapely as sh
from datetime import datetime,timezone
import hashlib,io
from PIL import Image
def inventory():
 rows=[r for n in range(1,4)for r in json.load(open(folder/f'SWH-footprints-{n}-500.json'))['features']]
 assert len(rows)==len(set(r['id']for r in rows))==1316
 return sorted(rows,key=lambda r:r['properties']['start_datetime'])
def addresses(item):
 props=item['properties'];assets=item['assets']
 return {'quicklook':next(v['href']for k,v in assets.items()if k.lower().endswith('.jpg')),'archive':next(v['href']for k,v in assets.items()if k.lower().endswith('.zip')),'endpoint':props['endpoint_url']}
def obtain(row):
 item,kind=row
 p=folder/(item['properties']['identifier']+'.jpg');url=addresses(item)[kind]
 if kind=='quicklook'and p.exists():return p
 headers={'Range':'bytes=0-1023','Accept-Encoding':'identity'}if kind!='quicklook'else{}
 try:
  with requests.get(url,headers=headers,timeout=55,stream=True)as r:
   print(p.stem[:39],kind,r.status_code,r.headers.get('Content-Type'),r.headers.get('Content-Length'),r.headers.get('Content-Range'),flush=True)
   if kind=='quicklook'and r.status_code==200 and 'image' in r.headers.get('Content-Type',''):
    b=r.content;im=Image.open(io.BytesIO(b));print(p.name,im.size,flush=True);im.verify()
    p.write_bytes(b);Path(str(p)+'.url').write_text(url);return p
   else:print(next(r.iter_content(75),b'')[:45],flush=True)
 except Exception as e:print(kind,type(e).__name__)
def march():
 return [r for r in inventory()if '2014-03-08'<=r['properties']['start_datetime']<'2014-03-25']
def catalogue():
 a=np.load('analysis/proximity.npz');seq=pd.read_csv('analysis/seeds.csv').iloc[:1936];data=[]
 print([(k,a[k].shape)for k in a.files])
 pilot=[]
 for item in inventory():
  p=item['properties'];tim=p['start_datetime'];x=sh.geometry.shape(item['geometry']);assert x.is_valid
  date=tim[:10];row=dict(id=item['id'],identifier=p['identifier'],acquired_utc=tim,stac_datetime=p['datetime'],instrument=p['instrument'],mode=p['sar:instrument_mode'],nrows=p['nb_rows'],polygon=x.wkt)
  for k,v in areas.items():row['hit_'+k]=x.intersects(sh.box(*v))
  row['coast_relevant_date']='2014-03-08'<=date<'2014-03-25'
  if row['coast_relevant_date']:
   t=(datetime.fromisoformat(tim.replace('Z','+00:00'))-datetime(2014,3,8,tzinfo=timezone.utc)).total_seconds()/21600
   ti=int(t);f=t-ti
   row.update(addresses(item))
   for name in a.files:
    X=(1-f)*a[name][ti]+f*a[name][ti+1];good=np.isfinite(X).all(0);ok=sh.contains_xy(x,*X)&good
    row[name+'_hits']=ok.sum();row[name+'_active']=good.sum()
    for idx in np.where(ok)[0]:pilot.append(dict(scene=p['identifier'],model=name,trial=idx,region=seq.iloc[idx].region,lon=X[0,idx],lat=X[1,idx]))
  data.append(row)
 d=pd.DataFrame(data);d.to_csv('output/spot5-catalogue.csv',index=False)
 q=d[d.coast_relevant_date];print(q.groupby(q.acquired_utc.str[:10])[['hit_trough','hit_bracket','GLORYS_hits','GlobCurrent_hits']].sum())
 pd.DataFrame(pilot,columns=['scene','model','trial','region','lon','lat']).to_csv('output/spot5-trials.csv',index=False)
 print('paths',len(pilot),flush=True)
def check_overlap():
 from pyproj import Geod,Transformer
 from shapely.ops import transform
 g=Geod(ellps='WGS84');proj=Transformer.from_crs(4326,32743,always_xy=True)
 trials=pd.read_csv('output/spot5-trials.csv');d=pd.read_csv('output/spot5-catalogue.csv').set_index('identifier')
 raw=np.load('analysis/proximity.npz');seq=pd.read_csv('analysis/seeds.csv');more=[]
 im={r['properties']['identifier']:r for r in inventory()}
 for item in trials.itertuples():
  r=d.loc[item.scene];f=im[item.scene];link=next(q['href']for q in f['links']if q['rel']=='self')
  t=(datetime.fromisoformat(r.acquired_utc.replace('Z','+00:00'))-datetime(2014,3,8,tzinfo=timezone.utc)).total_seconds()/21600
  i=int(t);q=t-i;diff=(raw['GLORYS'][i,:,item.trial]*(1-q)+raw['GLORYS'][i+1,:,item.trial]*q)
  x=sh.from_wkt(r.polygon);boundary=transform(proj.transform,x).boundary
  p=proj.transform(item.lon,item.lat);a=proj.transform(*diff)
  seed=seq.iloc[item.trial];ds=f['properties'];asset=next(v for k,v in f['assets'].items()if k.endswith('.zip'))
  more.append(dict(scene=item.scene,product=r.id,acquisition=r.acquired_utc,trial=item.trial,start_lon=seed.x,start_lat=seed.y,wind_mode=seed['mode'],GlobCurrent_lon=item.lon,GlobCurrent_lat=item.lat,inside_by_m=boundary.distance(sh.Point(p)),GLORYS_lon=diff[0],GLORYS_lat=diff[1],outside_by_m=boundary.distance(sh.Point(a)),model_disagreement_km=g.inv(item.lon,item.lat,*diff)[2]/1000,cloud_code=ds.get('cloud_cover_quotes'),stated_scene_cloud_pct=ds.get('eo:cloud_cover'),metadata=link,public_preview_url=r.quicklook,download_url=r.archive,asset_info=asset['description']))
 v=pd.DataFrame(more);v.to_csv('output/spot5-overlap.csv',index=False);print(v[['acquisition','inside_by_m','outside_by_m','model_disagreement_km','stated_scene_cloud_pct']].round(2).to_string(index=False),flush=True)
if __name__=='__main__':
 for n in range(1,4):swh(n)
 if '--probe' in sys.argv:
  it=march()[0]
  with ThreadPoolExecutor(3)as ex:list(ex.map(obtain,[(it,v)for v in addresses(it)]))
 catalogue();check_overlap()
