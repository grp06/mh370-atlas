"""Record every legacy NOAA line intersecting the boxes and query additional adjacent acoustics catalogues."""
import json,requests,concurrent.futures as cf
from pathlib import Path
import pandas as pd
from shapely.geometry import box,shape
p=Path('inputs/geo')
areas=json.load(open('analysis/regions.json'))['areas']
def pull(kv):
 key,l=kv;url='https://gis.ngdc.noaa.gov/arcgis/rest/services/'+l+'/query'
 ep=dict(geometry='72,-9.5,76.5,3',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',returnCountOnly='true',f='json')
 path=p/f'aux-survey-{key}.json'
 try:
  if not path.exists():
   r=requests.get(url,params=ep,timeout=35);r.raise_for_status();a=r.json()
   if 'count' not in a:print(key,str(a)[:130]);return
   path.write_bytes(r.content);Path(str(path)+'.url').write_text(r.url)
  a=json.load(open(path));print(key,a,flush=True)
 except Exception as err:print(key,str(err)[:75],flush=True)
def fetch():
 q={'subbottom':'web_mercator/trackline_combined_dynamic/MapServer/9','wcd-area':'wcsd_files/MapServer/2','wcd-line':'wcsd_files/MapServer/1','wcd-point':'wcsd_files/MapServer/0','seismic1':'web_mercator/trackline_combined_dynamic/MapServer/8','seismicM':'web_mercator/trackline_combined_dynamic/MapServer/4'}
 with cf.ThreadPoolExecutor(3)as ex:list(ex.map(pull,q.items()))
def inspect():
 rows=[]
 for id,k in [('tracks','NOAA historical bathymetry'),('csblines','Crowdsourced bathymetry'),('pd_lines','Processed multibeam')]:
  path=p/(id+'.geojson')
  for f in json.load(open(path))['features']:
   a=f['properties'];sh=shape(f['geometry']);name=a.get('SURVEY_ID') or a.get('PLATFORM') or 'PD20T201'
   r=dict(collection=k,survey='PD20T201' if id=='pd_lines' else name,end_year=a.get('END_YR',a.get('YEAR',2020)),file=path.name,**{key:bool(sh.intersects(box(*v)))for key,v in areas.items()})
   rows.append(r)
 df=pd.DataFrame(rows);df.to_csv('output/trackline-overlap.csv',index=False)
 print(df.groupby('collection')[list(areas)].sum(),flush=True)
 print(df[df.trough]['end_year'].max())
if __name__=='__main__':inspect();fetch()
