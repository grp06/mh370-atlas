"""Extract dated EO-1 catalogue records and check what the known-wreck controls can establish."""
from datetime import datetime,date
from pathlib import Path
import pandas as pd
import rasterio as rr
from pyproj import Transformer, Geod
import json
from shapely.geometry import shape,box
def catalog():
 rows=[]; areas=json.load(open('analysis/regions.json'))['areas']
 for path in sorted(Path('inputs/sensors').glob('eocorridor-*.json')):
  obj=json.loads(path.read_bytes())
  for f in obj['features']:
   raw=f['properties']['scene_id'];d=datetime.strptime(raw[10:17],'%Y%j').date();a=shape(f['geometry'])
   rows.append(dict(sensor=path.stem.split('-')[1],scene=f['id'],raw_id=raw,collection=f['collection'],date_by_scene=d.isoformat(),in_date_window=date(2014,2,15)<=d<=date(2014,4,15),catalog_date=f['properties']['datetime'],**{k:a.intersects(box(*v))for k,v in areas.items()},**dict(zip(('west','south','east','north'),a.bounds))))
 t=pd.DataFrame(rows).sort_values(['sensor','date_by_scene','scene'])
 assert len(t)==598 and not t.duplicated(['scene','collection']).any() and not t.in_date_window.any()
 t.to_csv('output/eo1-screen.csv',index=False);print('EO-1',len(t),t.raw_id.nunique(),t.date_by_scene.min(),t.date_by_scene.max())
def controls():
 g=Geod(ellps='WGS84')
 sources=[('IOS-001','p. 8',89+23/60+5/3600,-37-40/60-18/3600,3900),('IOS-001-alt','pp. 28, 31',89+2/60,-37-40/60,3900),('IOS-002','p. 33',88+59/60+14/3600,-37-53/60-28/3600,3700)]
 rows=[]
 for k,p,x,y,z in sources:
  with rr.open('inputs/controls/'+k+'-150m.tif') as s:
   tx=Transformer.from_crs(4326,s.crs,always_xy=True)
   i,j=s.index(*tx.transform(x,y));assert i==j==100
   a=s.read(1,masked=True)
   east=Transformer.from_crs(s.crs,4326,always_xy=True)
   dx=g.inv(*east.transform(*s.xy(i,j)),*east.transform(*s.xy(i,j+1)))[2]
   rows.append(dict(location=k,museum_report_322=p,lon=x,lat=y,reported_m=z,cell_depth_m=round(abs(float(a[i,j])),1),width_ground_m=round(dx,2),mean_7x7_m=round(abs(float(a[i-3:i+4,j-3:j+4].mean())),1),comment='Context only. Position and raster resolution inadequate for target validation.'))
 pd.DataFrame(rows).to_csv('output/known-wreck-check.csv',index=False)
 print('IOS-001 coordinate separation, km',g.inv(*sources[0][2:4],*sources[1][2:4])[2]/1000)
if __name__=='__main__':catalog();controls()
