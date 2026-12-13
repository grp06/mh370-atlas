from geosources import *
from bs4 import BeautifulSoup as bs
from urllib.parse import urljoin
from PIL import Image
from regions import places
names=['baarah','baraah','barah','vabbinfaru','vabbin','fehendhoo','fehendhu','fulhadhoo','uligan','uligam']
for k,(n,x,y)in places.items():
 if any(v in n.lower() for v in names):print(k,n,x,y)
urls={'baarah.html':'https://maldivesfinest.com/mh370-evidence','baarah2.html':'https://theedgemalaysia.com/article/mh370-object-washed-ashore-plane-sighting-causes-stir-maldives','panel.html':'https://maldivesindependent.com/society/doubts-raised-over-mh370-debris-found-in-maldives-116331','wreckclaims.html':'https://maldivesindependent.com/society/maldives-islanders-report-mh370-plane-debris-116267','overpass.html':'https://maldivesindependent.com/society/kudahuvadhoo-islanders-spotted-low-lying-mystery-aircraft-in-hours-after-mh370-disappearance-80268','minister.html':'https://www.cbc.ca/news/world/flight-mh370-malaysia-says-most-of-the-debris-found-in-maldives-not-from-plane-1.3190787','abcplane.html':'https://www.abc.net.au/mediawatch/episodes/mh370-maldives-theory-debunked/9973218'}
batch(urls,5)
media={}
for name,url in urls.items():
 p=folder/name
 if not p.exists():continue
 doc=bs(p.read_text(errors='ignore'),'html.parser')
 p.with_suffix('.txt').write_text(doc.get_text('\n',strip=True))
 if name not in ['baarah.html','panel.html','wreckclaims.html']:continue
 for i,el in enumerate(doc.select('img')):
  r=el.get('data-src',el.get('src',''))
  if not r or r.startswith('data:'):continue
  print(name,i,r[:145],el.get('alt','')[:70])
  if any(v in r.lower() for v in ['mh370','boeing','malaysia','debris','plane','wreck','bottle','baarah','object']):media[name.split('.')[0]+str(i)+'.jpg']=urljoin(url,r)
batch(media,3)
