"""Check scale limits against the documented Australian search."""
from pathlib import Path
import requests,concurrent.futures as cf, json,re,os,sys
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import pymupdf
base=Path('inputs/controls');base.mkdir(exist_ok=True)
def fetch(pair):
 k,u=pair
 try:
  f=base/k
  if not f.exists():
   r=requests.get(u,timeout=50);r.raise_for_status();raw=r.content
   if k.endswith('.pdf'):assert raw[:4]==b'%PDF'
   if k.endswith('.json'):assert raw.lstrip()[:1]in [b'{',b'[']
   f.write_bytes(raw); Path(str(f)+'.url').write_text(u)
  raw=f.read_bytes()
  print(k,len(raw),flush=True)
  if k.endswith('.html'):
   b=BeautifulSoup(raw,'html.parser');q=[(a.get_text(' ',strip=True),urljoin(u,a['href']))for a in b.select('a[href]')]
   f.with_suffix('.links').write_text('\n'.join(str(x)for x in q));f.with_suffix('.txt').write_text(b.get_text(' ',strip=True))
  if k.endswith('.pdf'):
   d=pymupdf.open(f);text='\n'.join('---p%d---\n'%(i+1)+p.get_text()for i,p in enumerate(d))
   f.with_suffix('.txt').write_text(text)
 except Exception as e:print(k,str(e)[:190])
def batch(jobs):
 with cf.ThreadPoolExecutor(4)as ex:list(ex.map(fetch,jobs.items()))
if __name__=='__main__':batch({'shipwrecks.pdf':'https://museum.wa.gov.au/maritime-archaeology-db/sites/default/files/no-322-mh370-shipwreck-analysis.pdf','ga.html':'https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release','atsbscale.html':'https://www.atsb.gov.au/publications/educational-fact-sheet/2022/aviation/mh370-bathymetric-survey','ausphase1.html':'https://portal.aodn.org.au/details/19fc382c-6317-48d6-b174-4b4664fb10cd','ga.json':'https://services.ga.gov.au/gis/rest/services?f=json','australia.json':'https://services.ga.gov.au/gis/rest/services/Marine?f=pjson','ausportal.html':'https://www.marine.ga.gov.au/mh370/','atsbcontacts.html':'https://www.atsb.gov.au/publications/educational-fact-sheet/2022/aviation/mh370-sonar-contacts'})
