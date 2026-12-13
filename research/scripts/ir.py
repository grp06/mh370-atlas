from regions import areas,marks
from pathlib import Path
import h5py,numpy as np,hashlib,json,requests,io,pandas as pd
import pymupdf as pdf
from concurrent.futures import ThreadPoolExecutor
p=Path('inputs/geo')
def get(t):
 path=p/('gridsat%02d.nc'%t)
 url=(p/'gridsat00.nc.url').read_text().replace('.08.00.v02r01.nc',f'.08.{t:02d}.v02r01.nc')
 raw=path.read_bytes()if path.exists() else requests.get(url,timeout=90).content
 rec=[]
 with h5py.File(io.BytesIO(raw))as z:
  la=z['lat'][:];ln=z['lon'][:]
  x=np.flatnonzero((ln>=68)&(ln<=79));y=np.flatnonzero((la>=-11)&(la<=4))
  rect=np.s_[0,min(y):max(y)+1,min(x):max(x)+1]
  z0=z['irwin_cdr'];v=z0[rect];bt=v*.01+200
  bt[(bt<140)|(bt>375)]=np.nan
  src=z['satid_ir'][rect];lats=la[y];lons=ln[x]
  xg,yg=np.meshgrid(lons,lats)
  names=[n.tobytes().rstrip(b'\0').decode()for n in z['b1ufile'][0,...]]
  meta=dict(file=url,sha256=hashlib.sha256(raw).hexdigest(),source_files=names)
  for key,(l,b,r,top)in list(areas.items())[:4]+[('C1',(74.087-.2,-3.445-.2,74.087+.2,-3.445+.2))]:
   mask=(xg>=l)&(xg<=r)&(yg>=b)&(yg<=top);a=bt[mask]
   rec.append(dict(grid_hour_utc=t,area=key,pixels=int(mask.sum()),valid=int(np.isfinite(a).sum()),p10_K=np.nanpercentile(a,10),median_K=np.nanmedian(a),p90_K=np.nanpercentile(a,90),below_240K_pct=100*np.mean(a[np.isfinite(a)]<240),satid_raw=','.join(map(str,np.unique(src[mask]))),url=url,sha256=meta['sha256']))
  print(t,names,flush=True)
  np.savez_compressed(f'analysis/grid{t:02d}.npz',bt=bt,lats=lats,lons=lons,src=src)
  Path(f'analysis/grid{t:02d}.json').write_text(json.dumps(meta,indent=2))
 return rec
if __name__=='__main__':
 doc=pdf.open(p/'gridsguide.pdf');(p/'gridsguide.txt').write_text('\n'.join(page.get_text()for page in doc))
 with ThreadPoolExecutor(2)as ex:r=list(ex.map(get,[0,3,6]))
 q=pd.DataFrame(sum(r,[]));q.to_csv('output/infrared.csv',index=False)
 print(q.iloc[:,:9].round(1).to_string(index=False))
