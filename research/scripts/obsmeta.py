from pathlib import Path
import requests,concurrent.futures as cf
from bs4 import BeautifulSoup
from urllib.parse import urljoin
p=Path('inputs/ocean');p.mkdir(exist_ok=True)
base='https://www.ncei.noaa.gov/data/international-comprehensive-ocean-atmosphere/'
def get(ent):
 k,url=ent;target=p/k
 try:
  if target.exists():raw=target.read_bytes()
  else:
   r=requests.get(url,timeout=45);r.raise_for_status();raw=r.content;print(k,r.status_code,len(r.content),r.url,flush=True);target.write_bytes(raw);Path(str(target)+'.url').write_text(url)
  if k.endswith('.html'):
   a=BeautifulSoup(raw,'html.parser');ls=[a['href']for a in a.select('a[href]')];print(k,(ls[:6],ls[-4:]),[z for z in ls if '2014'in z][:4],flush=True)
   return ls
 except Exception as e:print(k,str(e)[:120],flush=True)
if __name__=='__main__':
 jobs={'ico0.html':base,'ico3.html':base+'v3/archive/final-untrim/','ico31.html':base+'v3.1/archive/final-untrim/','icopmel.json':'https://data.pmel.noaa.gov/generic/erddap/info/icoads_subset/index.json','imma.pdf':'https://icoads.noaa.gov/e-doc/imma/R3.0-imma1.pdf'}
 with cf.ThreadPoolExecutor(3)as ex:list(ex.map(get,jobs.items()))
