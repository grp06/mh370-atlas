"""Pull only island and reef polygons inside the Maldives–Chagos study region."""
from eoisland import *
from shapely.geometry import shape
import numpy as np,hashlib
def acquire():
 q={'reef-poly.json':base+'/1?f=pjson','reefcount.json':arc(base+'/1',returnCountOnly='true',f='json')}
 for i in range(3):
  count=json.loads((p/f'islecount-{i}.json').read_bytes())['count']
  for j in range(0,count,700):
   q[f'islands-{i}-{j}.json']=arc(island+'/'+str(i),outFields='objectid_1,name_usgso,name_wcmci,usgs_isid',outSR=4326,returnGeometry='true',orderByFields='objectid_1',resultOffset=j,resultRecordCount=700,f='geojson')
 cmd(q,3)
 k=json.loads((p/'reef-poly.json').read_bytes());n=json.loads((p/'reefcount.json').read_bytes())['count'];print(n,k['objectIdField'],[f['name']for f in k['fields']])
 jobs={}
 for j in range(0,n,500):
  jobs[f'corals-{j}.json']=arc(base+'/1',outFields=k['objectIdField'],outSR=4326,returnGeometry='true',orderByFields=k['objectIdField'],resultOffset=j,resultRecordCount=500,f='geojson')
 cmd(jobs,3)
def eo():
 import pandas as pd,datetime as dt
 from shapely.geometry import box
 out=[]
 for instr in ['ali','hyperion']:
  a=p/('eocorridor-'+instr+'.json');m=json.loads(a.read_bytes());data=m['features']
  while len(data)<m['numberMatched']:
   url=next(i['href']for i in m['links']if i['rel']=='next')
   m=g('eocorridor-'+instr+'-'+str(len(data))+'.json',url);data+=m['features']
  print('sources',instr,len(data))
  for f in data:
   name=f['properties']['scene_id'];day=dt.datetime.strptime(name[10:17],'%Y%j').date()
   if not dt.date(2014,2,15)<=day<=dt.date(2014,4,15):continue
   b=shape(f['geometry'])
   out.append(dict(sensor=instr,scene=f['id'],date_by_scene=day.isoformat(),bbox=b.bounds,stac_datetime=f['properties']['datetime'],**{k:b.intersects(box(*v))for k,v in areas.items()}))
 df=pd.DataFrame(out,columns=['sensor','scene','date_by_scene','bbox','stac_datetime',*areas.keys()]);df.to_csv('output/eo1-screen.csv',index=False)
 print(df[['sensor','date_by_scene',*areas.keys()]].value_counts().to_string()[:960])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2) as e:
  j=e.submit(acquire);eo();j.result()
