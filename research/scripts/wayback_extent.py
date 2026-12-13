"""Inspect historical source dates over the full coastal search envelope, without mistaking release dates for acquisition dates."""
from pathlib import Path
import re,requests,json,sys,hashlib
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
src=Path('inputs/sensors');dest=src/'wayback-extent';dest.mkdir(exist_ok=True)
cfg=json.loads((src/'wayback.json').read_bytes())
boxes={'full':(71,-10,77,4),'huvadhu':(72.7,.05,73.9,1.1),'addu':(73.03,-.72,73.3,-.52),'trough':(73,-9,74.5,-3)}
def get(key,area='full',z=17,window='year',geometry=False):
 meta=cfg[str(key)];release=meta['itemTitle'][-11:-1]
 url=meta['metadataLayerUrl']+'/'+str(23-z)+'/query?'
 cond={'year':'SRC_DATE >= 20140308 AND SRC_DATE <= 20141231','any':'1=1','march':'SRC_DATE >= 20140308 AND SRC_DATE <= 20140331','spring':'SRC_DATE >= 20140308 AND SRC_DATE <= 20140630'}[window]
 params=dict(f='json',where=cond,outFields='OBJECTID,SRC_DATE,SRC_DESC,SRC_RES',geometry=','.join(map(str,boxes[area])),geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',outSR=4326,returnGeometry='true' if geometry else 'false')
 if geometry:params.update(geometryPrecision=6)
 url+=urlencode(params);p=dest/f'{key}-{area}-{z}-{window}-{int(geometry)}.json'
 try:
  if not p.exists():
   r=requests.get(url,timeout=115);r.raise_for_status();d=r.json()
   if 'error'in d:print(release,'error',str(d['error'])[:96],flush=True);return None
   p.write_bytes(r.content);Path(str(p)+'.url').write_text(url)
  d=json.loads(p.read_bytes());fs=d['features'];a=sorted({str(v['attributes'].get('SRC_DATE'))for v in fs})
  print(key,release,area,z,window,len(fs),d.get('exceededTransferLimit',False),len(a),a[:8],flush=True)
  return d
 except Exception as e:print(key,release,str(e)[:100],flush=True);return None
if __name__=='__main__':
 get(4073);get(4073,'addu',17,'year',True);get(4073,'full',17,'march',True)
def batch_area():
 keys=sorted([k for k,v in cfg.items()if v['itemTitle'][-11:-1]>='2014-03-08'],key=lambda k:cfg[k]['itemTitle'][-11:-1])
 def job(k):
  d=get(k)
  if d is None:return {'key':k,'release':cfg[k]['itemTitle'][-11:-1],'ok':False}
  fn=dest/f'{k}-full-17-year-0.json';ff=[f['attributes']for f in d['features']];dates=sorted({int(v['SRC_DATE'])for v in ff})
  assert all(20140308<=v<=20141231 for v in dates)
  return dict(key=k,release=cfg[k]['itemTitle'][-11:-1],ok=True,more=bool(d.get('exceededTransferLimit',False)),n=len(ff),date_count=len(dates),first=min(dates)if dates else '',last=max(dates)if dates else '',march=sum(v<=20140331 for v in dates),spring=sum(v<=20140630 for v in dates),dates=' '.join(map(str,dates)),instruments=' '.join(sorted({str(r.get('SRC_DESC'))for r in ff})),url=Path(str(fn)+'.url').read_text(),sha256=hashlib.sha256(fn.read_bytes()).hexdigest())
 with ThreadPoolExecutor(3)as e:df=pd.DataFrame(list(e.map(job,keys)))
 df.to_csv('output/wayback-full-search.csv',index=False)
 print(len(df),df['ok'].sum(),df.march.sum(),df.spring.sum(),df.loc[df.n>0,'first'].min(),flush=True)
 if (~df.ok).any():print('MISSING',df.loc[~df.ok,'key'].tolist())
if __name__=='__main__'and '--sweep'in sys.argv:batch_area()
