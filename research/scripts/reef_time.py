from wayback import *
from collections import Counter
from pyproj import Geod
from datetime import date
import pandas as pd
def choice():
 d=sorted((v['itemTitle'][-11:-1],int(k))for k,v in config.items())
 dates=[f'{i}-06-15' for i in [2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]]
 return [next(k for day,k in d if day>=v)for v in dates]
def audit():
 rows=[]
 for path in sorted(root.glob('wb-meta-*-17.json')):
  key=int(path.stem.split('-')[2]);rel=config[str(key)];info=json.loads(path.read_bytes());q=info['features']
  u,v=map(int,uv(17));im=root/f'wb-{key}-17-{u}-{v}.jpg'
  if not q or not im.exists():continue
  a=q[0]['attributes'];z=Image.open(im)
  rows.append(dict(release=int(key),date_released=rel['itemTitle'][-11:-1],acquisition=a.get('SRC_DATE'),source=a.get('SRC_DESC'),provider=a.get('NICE_DESC'),nominal_source_m=a.get('SRC_RES'),nominal_acc_m=a.get('SRC_ACC'),display_m=40075016*cos(radians(addu[1]))/2**17/256,sha256=hashlib.sha256(im.read_bytes()).hexdigest(),tile_url=tile(key,17,u,v),metadata=pointmeta(key,17)))
 d=pd.DataFrame(rows).sort_values('date_released');d.to_csv('output/addu-wayback.csv',index=False)
 print(d[['release','date_released','acquisition','source','provider']].to_string(index=False),flush=True)
if __name__=='__main__':
 if 'collect' in sys.argv:task(choice(),17)
 audit()
