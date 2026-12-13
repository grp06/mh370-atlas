from geosources import *
import glob
q={}
for k,var in [('depth','elevation'),('tid','tid')]:
 u=(folder/(k+'_dds.txt.url')).read_text()[:-4]
 # ascending latitude? confirm by maps and probe
 q[k+'_demo.dods']=u+'.dods?'+var+'[19200:1:19203][60240:1:60243]'
for j in glob.glob("inputs/geo/*_data.json"):
 d=json.load(open(j))
 for nm in ['geoChunked','timeChunked']:
  q[d['id'][:12]+'_'+nm+'.json']=d['assets'][nm]['href']+'/.zmetadata'
batch(q)
