"""Test public catalogue metadata against an out-of-area control. Site errors and empty collections are not coverage evidence."""
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import requests,sys,json
p=Path('inputs/radar');p.mkdir(exist_ok=True)
fc='https://fedeo.ceos.org/'
es='https://eocat.esa.int/eo-catalogue/'
dlr='https://eoweb.dlr.de/'
eo='https://www.eodms-sgdot.nrcan-rncan.gc.ca/wes/rapi/'
def get(row):
 name,link=row
 try:
  path=p/(name+'.json');info=p/(name+'.status')
  if not info.exists():
   r=requests.get(link,headers={'Accept':'application/geo+json, application/json;q=0.9, text/html;q=0.8'},timeout=(10,35))
   doc={'name':name,'url':link,'status':r.status_code,'media':r.headers.get('Content-Type',''),'bytes':len(r.content)}
   if r.status_code==200:
    try:
     a=r.json();path.write_bytes(r.content);Path(str(path)+'.url').write_text(link)
     if isinstance(a,dict):doc['summary']=str({k:a[k]for k in ['type','title','id','numberMatched','numberReturned','context']if k in a})[:250]
    except ValueError:
     (p/(name+'.txt')).write_bytes(r.content)
   else:doc['detail']=r.text[:130]
   info.write_text(json.dumps(doc,indent=2))
  else:doc=json.loads(info.read_bytes())
  print(name,doc['status'],doc['bytes'],doc.get('summary',''),doc.get('detail','')[:55].replace('\n',' '),flush=True)
 except Exception as e:
  print(name,type(e).__name__,str(e)[:75],flush=True)
def run(q,threads=3):
 with ThreadPoolExecutor(threads)as ex:list(ex.map(get,q.items()))
bbox='71,-10,77,4';when='2014-03-08T00:00:00Z/2014-03-24T23:59:59Z'
if __name__=='__main__':
 run({'fedeo-tsx':fc+'collections/TerraSAR-X','esa-landing':es,'fedeo-list':fc+'collections?limit=800','dlr-datasets':dlr+'faq/datasets_and_order_processes.html','esa-tsx':es+'collections/TerraSAR-X','cmr-tsx-count':'https://cmr.earthdata.nasa.gov/search/granules.json?collection_concept_id=C2207458064-FEDEO&page_size=1','fedeo-tsx-sample':fc+'search?'+urlencode(dict(collections='TerraSAR-X',limit=2))})
