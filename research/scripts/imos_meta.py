"""Read public IMOS programme and facility metadata and public object listings."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
import json,requests,re,sys
from urllib.parse import urlencode,urljoin
from xml.etree import ElementTree as ET
root=Path('inputs/imos')
def get(row):
 name,url=row;f=root/name
 try:
  if not f.exists():
   r=requests.get(url,timeout=35);print(name,r.status_code,len(r.content),flush=True)
   if not r.ok:return
   f.write_bytes(r.content);Path(str(f)+'.url').write_text(url)
  if name.endswith('.xml') and '<ListBucketResult' in f.read_text()[:200]:
   x=ET.fromstring(f.read_bytes());a=[i.text for i in x.findall('.//{*}CommonPrefixes/{*}Prefix')];b=[i.text for i in x.findall('.//{*}Contents/{*}Key')];print(name,len(a),a[:16],len(b),b[:2],flush=True)
  if name.endswith('.html'):
   s=BeautifulSoup(f.read_bytes(),'html.parser');t=s.get_text(' ',strip=True);f.with_suffix('.txt').write_text(t)
   links=[urljoin(url,i.get('href')or i.get('src'))for i in s.select('a[href],script[src]')];f.with_suffix('.links').write_text('\n'.join(links))
 except Exception as e:print(name,str(e)[:100])
def batch(q,n=4):
 root.mkdir(exist_ok=True,parents=True)
 with ThreadPoolExecutor(n)as ex:list(ex.map(get,q.items()))
bucket='https://s3-ap-southeast-2.amazonaws.com/imos-data/'
def listing(prefix,delim='/',base=bucket):
 return base+'?'+urlencode({'list-type':2,'delimiter':delim,'prefix':prefix,'max-keys':1000})
if __name__=='__main__':
 q={'aodn.html':'https://acoustic.aodn.org.au/acoustic','perth.html':'https://researchdata.edu.au/imos-national-mooring-wa-papca/476472','access.html':'https://imos.org.au/data/access-ocean-data/direct-data-access','facility.html':'https://imos.org.au/facility/national-mooring-network/acoustic-observatories','anmn.xml':listing('IMOS/ANMN/'),'wa.xml':listing('IMOS/ANMN/WA/'),'papers.xml':listing('IMOS/ANMN/Acoustic/'),'imos.xml':listing('IMOS/'),'ae.xml':'https://catalogue-imos.aodn.org.au/geonetwork/srv/api/records/e850651b-d65d-495b-8182-5dde35919616','mar2014.json':'https://www.data.gov.au/data/api/3/action/package_show?id=imos-national-mooring-network-passive-acoustic-observatory-at-perth-canyon-wa-papca'}
 batch(q)
