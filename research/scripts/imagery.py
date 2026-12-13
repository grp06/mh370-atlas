from PIL import Image
import os,sys,io,numpy as np,concurrent.futures as cf,requests,datetime as dt,json,pathlib,time
from pathlib import Path
root=Path('inputs/imagery')
u='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi'
layers={'terra':'MODIS_Terra_CorrectedReflectance_TrueColor','aqua':'MODIS_Aqua_CorrectedReflectance_TrueColor','terra721':'MODIS_Terra_CorrectedReflectance_Bands721','aqua721':'MODIS_Aqua_CorrectedReflectance_Bands721','dnb':'VIIRS_SNPP_DayNightBand','terraCF':'MODIS_Terra_Cloud_Fraction_Day','aquaCF':'MODIS_Aqua_Cloud_Fraction_Day'}
squares={'N':(72,-2,76,2),'S':(72,-9.5,76,-2),'F':(72,-9.5,76,2)}
def record(k,sq,d):
 day=f'2014-03-{d:02d}'; name=f'{k}_{sq}_{day}'; bb=squares[sq]; density=456 if k in ('terra','aqua','terra721','aqua721') else 120 if k=='dnb' else 24
 width,height=round((bb[2]-bb[0])*density),round((bb[3]-bb[1])*density)
 ext='png' if k not in ['aqua','terra','aqua721','terra721'] else 'jpeg'
 path=root/(name+'.'+('jpg' if ext=='jpeg' else 'png'))
 params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',LAYERS=layers[k],STYLES='',SRS='EPSG:4326',BBOX=','.join(map(str,bb)),WIDTH=width,HEIGHT=height,FORMAT='image/'+ext,TIME=day)
 if ext=='png':params.update(TRANSPARENT='TRUE')
 if k=='terra' and sq=='N' and d==8:path=root/'terra_check.jpg'
 req=requests.Request("GET",u,params=params).prepare()
 if not path.exists():
  r=requests.get(u,params=params,timeout=65)
  if not r.ok or not r.headers.get('Content-type','').startswith('image'):print('NO',name,r.status_code,r.text[:150]);return
  im=Image.open(io.BytesIO(r.content));im.load();assert im.size==(width,height)
  path.write_bytes(r.content)
  path.with_suffix('.url').write_text(req.url)
 im=Image.open(path);im.thumbnail((384,768));a=np.array(im.convert('RGB'));valid=a.max(2)>8
 print(name,width,height,'nonblack',round(valid.mean(),3),flush=True)
 return dict(date=day,layer=layers[k],platform=k,area=sq,box=bb,width=width,height=height,path=str(path),url=req.url)
if __name__=='__main__':
 jobs=[]
 for d in [8,9,10,11,12,13,14]:
  for k in ['terra','aqua','terra721','aqua721']:
   for sq in ['N','S']:jobs.append((k,sq,d))
  for k in ['dnb','terraCF','aquaCF']:jobs.append((k,'F',d))
 jobs.extend([('dnb','F',d) for d in [5,6,7,15,16,17]])
 def safe(entry):
  try:return record(*entry)
  except Exception as e:print(entry,str(e)[:120]);return
 with cf.ThreadPoolExecutor(max_workers=4) as ex:
  rows=list(ex.map(safe,jobs))
 (root/'index.json').write_text(json.dumps([r for r in rows if r],indent=2))
 print('saved',sum(r is not None for r in rows),'of',len(rows))
