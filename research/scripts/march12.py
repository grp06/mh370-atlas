"""Independent observation windows of the 12 March SPOT overlap using NASA CMR and GIBS."""
from pathlib import Path
import json,requests,os
from urllib.parse import urlencode
import pandas as pd,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
import shapely as sh
root=Path('inputs/sensors/cnes');out=Path('output')
def cquery(name):
 p=root/('CMR-'+name+'-0312.json')
 if not p.exists():
  url='https://cmr.earthdata.nasa.gov/search/granules.json?'+urlencode(dict(short_name=name,temporal='2014-03-12T00:00:00Z,2014-03-12T14:00:00Z',bounding_box='72.49,-7.84,72.96,-7.45',page_size=100))
  r=requests.get(url,timeout=50);r.raise_for_status();p.write_bytes(r.content);Path(str(p)+'.url').write_text(url)
 return json.loads(p.read_bytes())['feed']['entry']
def points():
 q=pd.read_csv(out/'spot5-overlap.csv').iloc[0]
 return {'GlobCurrent':(q.GlobCurrent_lon,q.GlobCurrent_lat),'GLORYS':(q.GLORYS_lon,q.GLORYS_lat)}
def records():
 keys=['MOD021KM','MYD021KM','VNP02IMG']
 with ThreadPoolExecutor(3)as ex:cat=dict(zip(keys,ex.map(cquery,keys)))
 rows=[]
 for k,arr in cat.items():
  for it in arr:
   for raw in it.get('polygons',[]):
    ring=np.array(raw[0].split(),float).reshape(-1,2)[:,::-1]
    p=sh.Polygon(ring);hits={n:bool(p.contains(sh.Point(*c))) for n,c in points().items()}
    rows.append(dict(product=k,id=it['title'],start=it['time_start'],end=it['time_end'],mode=it.get('day_night_flag'),**hits,search=Path(str(root/('CMR-'+k+'-0312.json'))+'.url').read_text()))
 d=pd.DataFrame(rows);d.to_csv(out/'spot5-nasa-timing.csv',index=False);print(d[['product','start','end','mode','GlobCurrent','GLORYS']].to_string(index=False))
def gibs():
 return {r['platform']:r for r in json.load(open('inputs/imagery/index.json'))if r['date']=='2014-03-12'and r['area']in ['F','S']}
def sample():
 st=gibs();rows=[]
 for k in ['terra','aqua','terra721','aqua721','terraCF','aquaCF']:
  rec=st[k];im=Image.open(rec['path']).convert('RGBA');l,b,r,t=rec['box'];a=np.asarray(im)
  for n,(x,y)in points().items():
   i,j=int((x-l)/(r-l)*im.width),int((t-y)/(t-b)*im.height)
   q=a[j,i];rr=1 if k.endswith('CF')else 18;d=a[j-rr:j+rr+1,i-rr:i+rr+1]
   rows.append(dict(platform=k,model=n,lon=x,lat=y,row=j,col=i,R=q[0],G=q[1],B=q[2],A=q[3],median_R=np.median(d[...,0]),median_G=np.median(d[...,1]),median_B=np.median(d[...,2]),radius_px=rr,url=rec['url']))
 from gibs_review import cloud
 d=pd.DataFrame(rows)
 for k in ('terraCF','aquaCF'):
  grid=cloud(st[k]['path'])
  for ix,row in d[d.platform==k].iterrows():
   i,j=int(row['row']),int(row['col'])
   d.loc[ix,'cloud_fraction_pct']=grid[i,j];d.loc[ix,'nearby_3x3_mean_pct']=np.nanmean(grid[i-1:i+2,j-1:j+2])
 print(d[['platform','model','R','G','B','A','median_R']].to_string(index=False))
 d.to_csv(out/'spot5-nasa-samples.csv',index=False)
if __name__=='__main__':records();sample()
