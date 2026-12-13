from geosources import *
from bs4 import BeautifulSoup as bs
import pymupdf as pdf, re
urls={'so259events.html':'https://www.pangaea.de/expeditions/events/SO259','so259cruise.html':'https://www.pangaea.de/expeditions/cr.php/SO259','so259bs.html':'https://www2.bsh.de/daten/DOD/Bathymetrie/Indik/so259_1.htm','so259rep.pdf':'https://www.ldf.uni-hamburg.de/en/sonne/wochenberichte/wochenberichte-sonne/so259/so259-scr.pdf','so259map.pdf':'https://www.dhyg.de/images/fachbeitraege/DOI_10.23784_HN117_01.pdf','so259ge.html':'https://www.gebco.net/about-us/acknowledgements/our-data-contributors','so259doi.json':('https://api.datacite.org/dois',{'query':'SO259 Sonne bathymetry cruise navigation', 'page[size]':50}),'so259search.json':('https://www.pangaea.de/advanced/search.php',{'q':'SO259','format':'json','count':100}),'so259bg.html':'https://www.bgr.bund.de/EN/Themen/MarineRohstoffforschung/Meeresforschung/Deutschland/INDEX/INDEX_node_en.html','so259data.json':('https://api.datacite.org/dois',{'query':'SO259', 'page[size]':100})}
batch(urls,5)
for k in urls:
 path=folder/k
 if not path.exists():continue
 if k.endswith('html'):
  s=bs(path.read_bytes(),'html.parser');path.with_suffix('.txt').write_text(s.get_text('\n',strip=True))
  for a in s.select('a[href]'):
   b=a['href']
   if any(i in b.lower()for i in ['tabfile','so259','download','gebco_2023','txt','nav','track'])and k in ['so259events.html','so259cruise.html','so259bs.html']:print(k,b[:180])
 if k.endswith('.pdf'):
  try:
   d=pdf.open(path);path.with_suffix('.txt').write_text('\n'.join(f'Page {pg.number+1}\n'+pg.get_text() for pg in d))
  except:pass
 if k.endswith('data.json')or k.endswith('doi.json'):
  for a in json.load(open(path))['data']:
   t=a['attributes']['titles'][0]['title']
   if any(x in t.lower()for x in ['expedition','cruise','sonne','index'])and '259' in t:print(a['id'],t[:125])
