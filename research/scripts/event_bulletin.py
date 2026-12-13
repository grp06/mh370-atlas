"""Small earthquake-catalogue queries without a magnitude cut. No catalogue can rule out a small or uncatalogued source."""
from urllib.parse import urlencode
import requests,concurrent.futures as F
from pathlib import Path
base=Path('inputs/geo')
def pull(item):
 name,url=item;f=base/name
 try:
  if f.exists():return
  r=requests.get(url,timeout=70)
  print(name,r.status_code,len(r.content),repr(r.content[:95]),flush=True)
  if r.status_code in [200,204]:
   f.write_bytes(r.content);Path(str(f)+'.url').write_text(url);Path(str(f)+'.http').write_text(str(r.status_code))
 except Exception as ex:print(name,str(ex)[:90])
def fetch():
 q={}
 t=dict(starttime='2014-03-07T22:00:00',endtime='2014-03-08T04:00:00',minlongitude=50,maxlongitude=90,minlatitude=-20,maxlatitude=20)
 for k,host in [('isc','www.isc.ac.uk'),('usgs','earthquake.usgs.gov'),('emsc','www.seismicportal.eu')]:
  q['regional-'+k+'.txt']='https://'+host+'/fdsnws/event/1/query?'+urlencode(dict(t,format='text'))
 q['isc-week.txt']='https://www.isc.ac.uk/fdsnws/event/1/query?'+urlencode(dict(t,starttime='2014-03-05',endtime='2014-03-12',format='text'))
 with F.ThreadPoolExecutor(3)as e:list(e.map(pull,q.items()))
if __name__=='__main__':fetch()
