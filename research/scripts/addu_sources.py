from islemeta import *
from datetime import datetime
from urllib.parse import parse_qs,urlparse
from pathlib import Path
from regions import distance
import hashlib,os,sys
from shapely.geometry import Point,shape
from shapely.ops import nearest_points
root=p
def locate():
 post='507336973770838016';source=Path('inputs/x/coast.json')
 if not source.exists():return json.load(open(root/'addu-link.json'))
 def matched(v):
  if isinstance(v,dict):
   if v.get('id')==post and 'entities'in v:yield v
   for x in v.values():yield from matched(x)
  if isinstance(v,list):
   for x in v:yield from matched(x)
 d=next(matched(json.loads(source.read_text())))
 url=d['entities']['urls'][0]['expanded_url'];args=parse_qs(urlparse(url).query)
 center=[float(args[k][0])for k in ('lon','lat')];n,w,s,e=map(float,args['bb'][0].split(','))
 z=dict(post='https://x.com/CyndiLHendry/status/'+post,posted_utc='2014-09-04T01:18:55Z',map_url=url,center=center,box=[w,s,e,n],width_m=round(1000*distance((w,center[1]),(e,center[1])),2),height_m=round(1000*distance((center[0],s),(center[0],n)),2))
 (root/'addu-link.json').write_text(json.dumps(z,indent=2));return z
record=locate();addu=record['center'];bb=record['box']
def meta():
 catalog=json.load(open('inputs/geo/landsat_all.json'));print('addu',record,flush=True)
 q={'wayback.json':'https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json','esri-meta.ts':'https://raw.githubusercontent.com/Esri/wayback-core/main/src/metadata/index.ts','esri-config.ts':'https://raw.githubusercontent.com/Esri/wayback-core/main/src/config/index.ts','jsc-geo.html':'https://eol.jsc.nasa.gov/SearchPhotos/CoordinateRangeSearch.pl?'+urlencode({'body':'Earth','LowerLat':'-10','UpperLat':'4','LeftLon':'71','RightLon':'77','mission-ISS038':'on','mission-ISS039':'on','UseCatalogedWithCP':'on','UseCatalogedWithoutCP':'on','UseNotCataloged':'on','daytime':'on','nighttime':'on','dawndusk':'on','IncludeHO':'on','months':'03'})}
 for f in catalog['features']:
  if shape(f['geometry']).covers(Point(*addu)):
   name=f['id'];print(name,f['properties']['eo:cloud_cover'],flush=True);w=name.split('_');id=w[2]
   pref='LC08/01/'+id[:3]+'/'+id[3:]+'/LC08_'+w[1]+'_'+id+'_'+w[3]
   q['addu-'+id+'-'+w[3]+'.json']='https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?'+urlencode({'prefix':pref,'maxResults':30,'fields':'items(name,size,md5Hash,crc32c)'})
 cmd(q,4)
if __name__=='__main__':meta()
