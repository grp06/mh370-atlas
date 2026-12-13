from geosources import *
urls={'debris.pdf':'https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf','curtin.pdf':'https://cmst.curtin.edu.au/wp-content/uploads/sites/4/2016/03/MH370-media-release-2014.pdf','losalamos.pdf':'https://www.osti.gov/servlets/purl/1136454','curtinquake.html':'https://370location.org/2017/09/mh370-locating-the-curtin-event-origin-with-seismometers/','land.geojson':'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson','country.geojson':'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson','title.html':'https://www.deepdivemh370.com/p/new-hydroacoustic-data'}
batch(urls,4)
import pymupdf as pdf
from bs4 import BeautifulSoup as bs
for k in urls:
 a=folder/k
 if a.exists() and a.suffix=='.pdf' and a.read_bytes()[:4]==b'%PDF':
  doc=pdf.open(a);a.with_suffix('.txt').write_text('\n'.join(str(page.number+1)+'\n'+page.get_text()for page in doc))
 if a.exists() and a.suffix=='.html':a.with_suffix('.txt').write_text(bs(a.read_text(),'html.parser').get_text('\n',strip=True))
