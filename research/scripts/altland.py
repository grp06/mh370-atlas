from landsource import *
import json
from shapely.geometry import shape
import shapely
import datetime as dt
import landsource
def listfiles(code):
 path,row,day=code
 key=f'lc8-{path}{row}-{day}.json';p=folder/key
 if not p.exists():
  url='https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o'
  for typ in ['L1GT','L1TP','L1GS']:
   r=requests.get(url,params={'prefix':f'LC08/01/{path}/{row}/LC08_{typ}_{path}{row}_{day}','maxResults':35},timeout=35);r.raise_for_status()
   if r.json().get('items'):p.write_text(json.dumps(r.json()));break
 if not p.exists():print('not found',code);return {}
 return {f['name'].split('_')[-1].split('.')[0]:'https://storage.googleapis.com/gcp-public-data-landsat/'+f['name'] for f in json.load(open(p))['items']}
def check():
 z=np.load('analysis/drift.npz')['trace']; d=json.load(open('inputs/geo/landexpanded.json'));bb={}
 for f in d['features']:
  day=dt.datetime.fromisoformat(f['properties']['datetime'].replace('Z','+00:00'));delta=(day-dt.datetime(2014,3,8,tzinfo=dt.timezone.utc)).total_seconds()/86400.
  t=int(delta);w=delta-t;pos=z[t]*(1-w)+z[t+1]*w;poly=shape(f['geometry']);hit=shapely.contains_xy(poly,*pos)
  if not hit.any():continue
  pathrow,day=f['id'].split('_')[2:4];data=listfiles((pathrow[:3],pathrow[3:],day))
  if not data:continue
  xy=pos[:,hit];bnds=[*np.round(xy.min(1)-.06,3).tolist(),*np.round(xy.max(1)+.06,3).tolist()]
  print(pathrow,day,int(hit.sum()),bnds,data['B8'].split('/')[-1],flush=True)
  bb[day+'_'+pathrow]=dict(assets=data,bbox=bnds,scene=f['id'])
 (land/'extra.json').write_text(json.dumps(bb,indent=2))
if __name__=='__main__':
 if not (land/'extra.json').exists():check()
 if 'get' in sys.argv:
  for key,r in json.load(open(land/'extra.json')).items():
   landsource.assets=lambda _:r['assets']
   for band in ['BQA','B8','B5','B6','B9']:landsource.source(key,band,tuple(r['bbox']))
