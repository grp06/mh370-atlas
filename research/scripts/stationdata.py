from geosources import *
from xml.etree import ElementTree as ET
def args(net,sta,start='2014-03-07T23:00:00',end='2014-03-08T04:00:00'):
 return dict(network=net,station=sta,channel='BHZ',starttime=start,endtime=end)
gfz='https://geofon.gfz.de/fdsnws/'
iris='https://service.iris.edu/fdsnws/'
def jobs():
 urls={}
 for net,sta,src in [('GE','KAAM',gfz),('GE','HMDM',gfz),('GE','MALK',gfz),('II','MSEY',iris),('IU','PALK',iris),('II','DGAR',iris)]:
  p=args(net,sta)
  urls[sta+'_meta.txt']=(src+'station/1/query',dict(p,format='text',level='channel'))
  if sta!='DGAR':urls[sta+'.mseed']=(src+'dataselect/1/query',p)
 return urls
if __name__=='__main__':
 batch(jobs(),3)
