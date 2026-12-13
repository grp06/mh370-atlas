from imagery import *
from PIL import ImageDraw
from regions import areas
from pathlib import Path
layers={'vis':'VIIRS_SNPP_SurfaceReflectance_BandsM5-M4-M3','nir':'VIIRS_SNPP_SurfaceReflectance_BandsI1-I2-I1','m11':'VIIRS_SNPP_SurfaceReflectance_BandsM11-M7-M5','cirrus':'VIIRS_SNPP_Apparent_Reflectance_VNP02MOD_M09','fire':'VIIRS_SNPP_Thermal_Anomalies_375m_All'}
def get(pair):
 k,d=pair
 day=f'2014-03-{d:02d}';name=f'v_{k}_{d:02d}.png';file=root/name
 width=1024 if k in ['nir','fire']else 576;height=round(width*11.5/4)
 bbox='72,-9.5,76,2';params=dict(SERVICE='WMS',VERSION='1.1.1',REQUEST='GetMap',LAYERS=layers[k],STYLES='',SRS='EPSG:4326',BBOX=bbox,WIDTH=width,HEIGHT=height,FORMAT='image/png',TIME=day,TRANSPARENT='TRUE')
 try:
  if not file.exists():
   r=requests.get(u,params=params,timeout=65)
   if not r.ok or not r.headers.get('Content-Type','').startswith('image'):print('Failed',k,d,r.status_code,r.text[:115]);return
   file.write_bytes(r.content);file.with_suffix('.url').write_text(r.url)
  a=np.array(Image.open(file).convert('RGBA'))
  covered=(a[:,:,3]>0).sum()
  print(k,d,covered,a.shape,flush=True)
  return dict(layer=layers[k],platform=k,date=day,width=width,height=height,box=[72,-9.5,76,2],path=str(file),pixels=int(covered),url=file.with_suffix('.url').read_text())
 except Exception as e:print(k,d,str(e)[:100]);return
if __name__=='__main__':
 jobs=[(k,8)for k in layers]
 data=[get(j)for j in jobs]
 jobs2=[(key,d)for key,res in zip(layers,data)if res and res['pixels'] and key in ['nir','vis','m11'] for d in range(9,15)]
 with cf.ThreadPoolExecutor(3)as e:data+=list(e.map(get,jobs2))
 (root/'viirs_index.json').write_text(json.dumps([v for v in data if v],indent=2))
 for k in layers:
  files=sorted(root.glob(f'v_{k}_*.png'))
  if not files:continue
  w=178;h=round(w*11.5/4)
  z=Image.new('RGB',(len(files)*w,h+23),'#0d1c28');draw=ImageDraw.Draw(z)
  for i,t in enumerate(files):
   im=Image.open(t).convert('RGB').resize((w,h));z.paste(im,(i*w,23));draw.text((i*w+4,4),t.stem,fill='#ebf3ff')
   for name,(l,s,r,n) in list(areas.items())[:4]:draw.rectangle((i*w+(l-72)*w/4,23+(2-n)*w/4,i*w+(r-72)*w/4,23+(2-s)*w/4),outline='#f5ba66',width=1)
  z.save('analysis/'+k+'_viirs.jpg',quality=90)
