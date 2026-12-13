"""Metadata and public MiniSEED checks around the proposed Carlsberg Ridge geophysical event."""
from stationdata import *
from urllib.parse import urlencode
import requests,concurrent.futures as F
from pathlib import Path
def request_record(row):
 name,url=row;p=Path('inputs/geo')/name
 try:
  if p.exists()and p.stat().st_size>0:return
  a=requests.get(url,timeout=32);print(name,a.status_code,len(a.content),a.content[:65],flush=True)
  if a.status_code==200 and a.content:
   p.write_bytes(a.content);Path(str(p)+'.url').write_text(url)
 except Exception as e:print(name,str(e)[:95])
def gather():
 q={}
 for network,station,provider in [('IN','MNC','https://service.earthscope.org/fdsnws/'),('GE','SOCY',gfz),('IN','MNC',gfz),('IN','MNC','https://www.orfeus-eu.org/fdsnws/')]:
  base=station+'-'+provider.split('/')[2].split('.')[1]
  p=dict(network=network,station=station,channel='*HZ',starttime='2014-03-08T00:00:00',endtime='2014-03-08T04:00:00')
  q[base+'.txt']=provider+'station/1/query?'+urlencode(dict(p,format='text',level='channel'))
  q[base+'.mseed']=provider+'dataselect/1/query?'+urlencode(p)
 q['MNC-routing.txt']='https://www.orfeus-eu.org/eidaws/routing/1/query?net=IN&sta=MNC&start=2014-03-08&end=2014-03-09&format=post&service=dataselect'
 with F.ThreadPoolExecutor(3)as ex:list(ex.map(request_record,q.items()))
if __name__=='__main__':gather()
def secondary():
 q={}
 for day in [7,8,9]:
  for network,sta,src in [('IN','MNC','https://service.earthscope.org/fdsnws/'),('GE','KAAM',gfz)]:
   if day==8 and sta=='MNC':continue
   p=dict(network=network,station=sta,channel='HHZ',starttime='2014-03-%02dT00:00:00'%day,endtime='2014-03-%02dT04:00:00'%day)
   q[sta+'-hhz-'+str(day)+'.mseed']=src+'dataselect/1/query?'+urlencode(p)
   if day==8:q[sta+'-hhz-meta.txt']=src+'station/1/query?'+urlencode(dict(p,level='channel',format='text'))
 with F.ThreadPoolExecutor(3)as ex:list(ex.map(request_record,q.items()))
