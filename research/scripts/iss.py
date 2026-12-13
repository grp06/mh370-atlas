from islands import *
from bs4 import BeautifulSoup
jscroot='https://eol.jsc.nasa.gov/SearchPhotos/'
def flightsearch():
 data={'startdate':'20140307','enddate':'20140325','lat':'-3.5','lon':'73.7','delta':'7'}
 name='jsc-nadir.html'
 link=jscroot+'SearchCameraFileNadir.pl?'+urlencode(data)
 g(name,link)
 if (p/name).exists():
  s=BeautifulSoup((p/name).read_bytes(),'html.parser');print(s.get_text(' ',strip=True)[:410],flush=True)
  print([(x.get_text(strip=True)[:42],x['href'][:65])for x in s.select('a[href]')if any(i in x['href']for i in ['ISS03','SearchPhotos','Results'])][:12],flush=True)
def gather():
 instr='hyperion';name='eocorridor-hyperion.json'
 if not (p/name).exists():g(name,stac('71,-10,77,4',f'eo-1-{instr}-l1t,eo-1-{instr}-l1gst',125))
 eo()
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3)as ex:
  j=ex.submit(flightsearch);k=ex.submit(g,'jsc-api.html',jscroot+'PhotosDatabaseAPI/');gather();j.result();k.result()
