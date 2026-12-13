"""Check specific public CNES catalogue links for the trial-1727 overlap. No sign-in or registration."""
from spot5 import *
from urllib.parse import urlparse
def check(job):
 identifier,kind,url=job
 dest=folder/(identifier+'-'+kind+'.json')
 if dest.exists():return json.loads(dest.read_bytes())
 data=dict(identifier=identifier,kind=kind,url=url)
 try:
  with requests.get(url,headers={'Accept':'image/*,application/json;q=0.9,*/*;q=0.5'} if kind=='preview' else {'Accept':'application/geo+json,application/json'},stream=True,timeout=(12,180))as r:
   data.update(http_status=r.status_code,media_type=r.headers.get('Content-Type',''))
   if r.status_code==200:
    if kind=='preview':
     chunk=next(r.iter_content(1024),b'')
     if chunk.startswith((b'\xff\xd8',b'\x89PNG')):
      b=chunk+b''.join(r.iter_content(1<<16));im=Image.open(io.BytesIO(b));im.verify()
      data.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),dimensions=list(im.size))
      (folder/(identifier+'.jpg')).write_bytes(b)
    else:
     cont=r.content;it=json.loads(cont);assert it['properties']['identifier']==identifier
     data.update(bytes=len(cont),sha256=hashlib.sha256(cont).hexdigest())
     (folder/(identifier+'-stac.json')).write_bytes(cont)
 except Exception as e:data['result']=type(e).__name__
 print(identifier[:8],kind,data.get('http_status'),data.get('media_type'),data.get('result'),data.get('dimensions'),flush=True)
 dest.write_text(json.dumps(data,indent=2));return data
if __name__=='__main__':
 d=pd.read_csv('output/spot5-overlap.csv')
 jobs=[(r.scene,'metadata',r.metadata)for r in d.itertuples()]+[(r.scene,'preview',r.public_preview_url)for r in d.iloc[[2,3]].itertuples()]
 with ThreadPoolExecutor(2)as ex:items=list(ex.map(check,jobs))
 pd.DataFrame(items).to_csv('output/spot5-access.csv',index=False)
