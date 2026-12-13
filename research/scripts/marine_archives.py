"""Check public meteorological archives for reports between ICOADS fixes."""
import requests,concurrent.futures as cf
from pathlib import Path
from bs4 import BeautifulSoup
import json
from urllib.parse import urlparse
base='https://dap.ceda.ac.uk/badc/ukmo-metdb/data/shpsyn/2014/03/ukmo-metdb_shpsyn_201403'
o=Path('inputs/ocean')
jobs={f'ceda-shpsyn-{d:02d}.csv':base+f'{d:02d}.csv?download=1' for d in (7,8)}
jobs['ncei-gts.html']='https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC00871'
jobs['dnb-before.json']=Path('inputs/geo/cmr_VNP02DNB.json.url').read_text().replace('08T00','07T00').replace('09T23','07T23')
jobs['metdb.html']='https://catalogue.ceda.ac.uk/uuid/65ca7898647cc3686492bcb8bb483a1c'
def fetch(x):
 k,u=x
 try:
  f=o/k;r=requests.get(u,timeout=70)
  print(k,r.status_code,urlparse(r.url).netloc,r.headers.get('Content-Type'),len(r.content),flush=True)
  if k.endswith('csv') and 'html' in r.headers.get('Content-Type','').lower():print(BeautifulSoup(r.text,'html.parser').get_text(strip=True)[:155]);return
  if r.ok:
   f.write_bytes(r.content);(o/(k+'.url')).write_text(u)
   if k.endswith('csv'):print([s[:130]for s in r.text.splitlines()if 'A8IF3'in s][:8],flush=True)
   elif k.endswith('json'):print([(s['time_start'],s['time_end'])for s in r.json()['feed']['entry']],flush=True)
   elif k.endswith('html'):
    bs=BeautifulSoup(r.text,'html.parser');print([(a.get_text(strip=True)[:40],a['href'][:125])for a in bs.select('a[href]')if 'download'in a.get_text(strip=True).lower() or 'access' in a.get_text(strip=True).lower() or '/data/' in a['href']][:10],flush=True)
 except Exception as e:print(k,type(e).__name__)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(fetch,jobs.items()))
