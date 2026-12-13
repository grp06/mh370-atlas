from geosources import *
from regions import areas,marks
from shapely.geometry import shape,box,Point,Polygon
import glob,numpy as np,csv
import datetime as dt
def cmr():
 rows=[];seen=set()
 for fn in sorted(glob.glob('inputs/geo/cmr_*json')):
  for f in json.load(open(fn))['feed']['entry']:
   if not f.get('polygons'):continue
   p=np.array(f['polygons'][0][0].split(),float).reshape(-1,2)
   poly=Polygon(p[:,::-1]);tag=(f['producer_granule_id'].split('.')[0],f['time_start'])
   if tag in seen:continue
   seen.add(tag)
   row={'instrument_product':tag[0],'time_start':tag[1],'time_end':f['time_end'],'day_night':f['day_night_flag'],'id':f['producer_granule_id']}
   for k,b in areas.items():
    geom=box(*b);row[k]=round(100*poly.intersection(geom).area/geom.area,1)
   rows.append(row)
 with open('output/orbital-passes.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 for r in rows:
  if '03-08' in r['time_start'] and r['day_night']=='DAY' and r['instrument_product'] not in ['VNP02DNB']:print(r)
def land():
 fetch(('landexpanded.json',('https://landsatlook.usgs.gov/stac-server/search',dict(collections='landsat-c2l1',bbox='62,-12,80,4',datetime='2014-03-08T00:00:00Z/2014-03-22T23:59:59Z',limit=150))))
 import shapely
 d=json.load(open('inputs/geo/landexpanded.json'));print('expanded',d['numberMatched'])
 z=np.load('analysis/drift.npz')['trace']
 rows=[]
 for f in d['features']:
  day=dt.datetime.fromisoformat(f['properties']['datetime'].replace('Z','+00:00'))
  delta=(day-dt.datetime(2014,3,8,tzinfo=dt.timezone.utc)).total_seconds()/86400.
  t=int(delta);w=delta-t
  pos=z[t]*(1-w)+z[t+1]*w
  poly=shape(f['geometry']);entered=shapely.contains_xy(poly,*pos)
  r=dict(scene=f['id'],datetime=f['properties']['datetime'],cloud_pct=f['properties']['eo:cloud_cover'])
  for i,k in enumerate(['cross','arrow','bracket','trough']):
   r[k]=int(entered[484*i:484*i+484].sum())
   r['fixed_'+k]=round(100*poly.intersection(box(*areas[k])).area/box(*areas[k]).area,2)
  rows.append(r)
  if entered.any():print(r)
 with open('output/landsat-search.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
if __name__=='__main__':cmr();land()
