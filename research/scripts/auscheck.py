from ausmeta import *
from lxml import etree as E
import re
from urllib.parse import urlencode
names={v.text.split('__')[0][-12:]:v.text for v in []}
def types():
 t=E.fromstring((base/'WFS.xml').read_bytes())
 return [v.text for v in t.iter()if isinstance(v.tag,str) and E.QName(v).localname=='Name' and v.text and 'MH370'in v.text]
sites={'IOS-001':(89+23/60+5/3600,-37-40/60-18/3600),'IOS-002':(88+59/60+14/3600,-37-53/60-28/3600)}
def near(tok='01'):
 jobs={}
 for typ,k in zip(types(),['ss','dhj','phoenix','echo','bathy']):
  m=dict(service='WFS',request='GetFeature',version='1.1.0',typeName=typ,outputFormat='application/json',srsName='EPSG:4326',bbox='88.8,-38,89.55,-37.63,EPSG:4326',maxFeatures='15')
  jobs[k+tok+'.geojson']=ows+'?'+urlencode(m)
 batch(jobs)
if __name__=='__main__':near()
