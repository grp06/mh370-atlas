from geosources import *
from bs4 import BeautifulSoup
repo='https://eogdata.mines.edu/wwwdata/viirs_products/vbd/v23-pub/'
urls={'eog_root.html':repo,'eog2014.html':repo+'2014/','eog201403.html':repo+'2014/201403/','eogopen.html':'https://eogdata.mines.edu/wwwdata/viirs_products/vbd/','eogmap.html':'https://eogdata.mines.edu/map_selector/','eoglegacy.html':'https://eogdata.mines.edu/wwwdata/viirs_products/vbd/v23-pub/global/','eogu.html':'https://eogdata.mines.edu/wwwdata/viirs_products/vbd/v23-pub/2014/201403/Final/all/','eogearlier.html':'https://eogdata.mines.edu/wwwdata/viirs_products/vbd/v23-pub/2014/201403/Final/'}
batch(urls,3)
for k in urls:
 if not (folder/k).exists():continue
 b=BeautifulSoup((folder/k).read_text(),'html.parser')
 print(k,(folder/(k+'.url')).read_text()[:68],str(b.title)[:64],[(a.get_text(strip=True)[:36])for a in b.select('a[href]')][:12])
