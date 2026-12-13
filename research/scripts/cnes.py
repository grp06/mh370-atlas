"""Public CNES STAC catalogue check of historical SPOT acquisitions."""
from pathlib import Path
import requests,json,sys
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
base='https://geodes-portal.cnes.fr/api/stac/'
folder=Path('inputs/sensors/cnes');folder.mkdir(exist_ok=True)
def req(fn,url):
 p=folder/(fn+'.json')
 if not p.exists():
  try:
   r=requests.get(url,timeout=55);print(fn,r.status_code,len(r.content),flush=True)
   if not r.ok:print(repr(r.content[:130]),flush=True);return
   r.json();p.write_bytes(r.content);Path(str(p)+'.url').write_text(url)
  except Exception as e:print(str(e)[:122],flush=True);return
 return json.loads(p.read_bytes())
def cat():
 d=req('collections',base+'collections')
 if not d:return
 print(len(d['collections']),[(i['id'],i['extent']['temporal']['interval'][0])for i in d['collections']if 'SPOT5' in i['id'].upper()][:14],flush=True)
 print([i['id']for i in d['collections']if any(v in i['id'].upper() for v in ('SWH','THRS','SPOT-','SPOT_','PLEIAD','RAPID','KOMP','RADAR','FORMOSAT','KALIDE','WORLDVIEW'))][:47],flush=True)
if __name__=='__main__':cat()
def collect():
 d=req('collections',base+'collections');out=list(d['collections'])
 i=1
 while (links:=[q for q in d['links']if q['rel']=='next'])and i<20:
  i+=1;d=req('collections-'+str(i),links[0]['href'])
  if not d:break
  out.extend(d['collections'])
 print(len(out),len(set(v['id']for v in out)))
 print([v['id']for v in out if any(z in v['id'].upper()for z in ['SPOT','SWH','PHR','KOMPS','FORMOS','RAPIDE','RADAR','KALID','PLEIAD'])],flush=True)
 (folder/'all.json').write_text(json.dumps(out))
 return out
def query(cid='SWH_SPOT5_L1',scope='area'):
 d=dict(collections=cid,bbox='71,-10,77,4',datetime='2014-03-01T00:00:00Z/2014-04-30T23:59:59Z',limit=100)
 if scope=='wide':d.update(bbox='64,-14,83,10',datetime='2014-01-01T00:00:00Z/2014-12-31T23:59:59Z')
 if scope=='global':d.pop('bbox');d['limit']=3
 j=req(cid+'-'+scope,base+'search?'+urlencode(d))
 if j is None:return
 print(cid,scope,j.get('numberMatched'),j.get('context'),len(j.get('features',[])),[r['id']for r in j.get('features',[])[:2]],flush=True)
def swh(n=1,limit=500):
 d=dict(collections='SWH_SPOT5_L1',bbox='71,-10,77,4',limit=limit,page=n)
 j=req('SWH-footprints-'+str(n)+'-'+str(limit),base+'search?'+urlencode(d))
 if j:print('page',n,j.get('context'),j['features'][0]['id'] if j.get('features')else None,flush=True)
 return j
