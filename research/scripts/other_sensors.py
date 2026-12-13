"""Extra EO-1 and independent Landsat 7 catalog checks."""
from pathlib import Path
import requests,json,concurrent.futures as cf
from urllib.parse import urlencode
import shapely,shapely.geometry as geo
from regions import areas
p=Path('inputs/sensors');p.mkdir(exist_ok=True)
def g(k,u):
 target=p/k
 try:
  if not target.exists():
   r=requests.get(u,timeout=55);r.raise_for_status();target.write_bytes(r.content);Path(str(target)+'.url').write_text(u)
  if k.endswith('.json'):
   d=json.loads(target.read_bytes());print(k,d.get('numberMatched'),len(d.get('features',[])),len(d.get('items',[])),len(d.get('prefixes',[])),str(d.get('prefixes',[]))[:160],flush=True)
   return d
  print(k,len(target.read_bytes()),flush=True)
 except Exception as e:print(k,str(e)[:157],flush=True)
if __name__=='__main__':
 q={}
 for reg,bbox in [('regional','68,-12,80,7'),('wider','51,-14,86,8')]:
  for name,coll in [('ali','eo-1-ali-l1t,eo-1-ali-l1gst'),('hyperion','eo-1-hyperion-l1t,eo-1-hyperion-l1gst'),('landsat','landsat-c2l1')]:
   q[reg+'-'+name+'.json']='https://landsatlook.usgs.gov/stac-server/search?'+urlencode(dict(collections=coll,bbox=bbox,datetime='2014-03-07T00:00:00Z/2014-03-25T23:59:59Z',limit=250))
 for path,row in [(145,59),(145,60),(145,58),(145,63),(145,62),(144,60),(144,61)]:
  v=f'{path:03d}{row:03d}';prefix='LE07/01/%03d/%03d/LE07_L1'%(path,row)
  q[v+'-le7.json']='https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?'+urlencode(dict(prefix=prefix,delimiter='/',maxResults=1000,fields='prefixes,nextPageToken'))
 with cf.ThreadPoolExecutor(4)as ex:list(ex.map(lambda x:g(*x),q.items()))
 for f in sorted(p.glob('*-le7.json')):
  files=json.loads(f.read_bytes());print(f.name,[v for v in files.get('prefixes',[])if '201403'in v][:5], 'next?', 'nextPageToken'in files)
