from pathlib import Path
import sys,os,tempfile,shutil,gzip,subprocess,json,hashlib
import numpy as np
from regions import G,marks
names="ping beam n heading pingflag beamflag along across depth angle cal rel ver hor sver quality travel sector detection azimuth".split()
dtype=np.dtype([(n,'<f8') for n in ('ts','lon','lat')]+[(n,'<f4')for n in names])
def decode(path):
 out=Path('analysis')/(path.name.split('_')[0]+'.npz')
 if out.exists():return out
 with tempfile.NamedTemporaryFile(suffix='.gsf',dir='analysis') as tmp:
  with gzip.open(path,'rb') as f:shutil.copyfileobj(f,tmp)
  tmp.flush()
  res=subprocess.run(['vendor/gsf/readgsf',tmp.name],capture_output=True)
  print(path.name[:18],res.stderr.decode().strip(),flush=True);res.check_returncode()
  a=np.frombuffer(res.stdout,dtype=dtype)
  valid=(a['pingflag'].astype(int)&1==0)&(a['beamflag'].astype(int)&1==0)&(a['depth']>0)
  print('valid',np.sum(valid),'all',len(a),flush=True)
  assert np.all((a['lat']>0)&(a['lat']<3))
  v=a[valid]
  bearing=v['heading'].astype(float)+np.degrees(np.arctan2(v['across'].astype(float),v['along']))
  lon,lat,_=G.fwd(v['lon'],v['lat'],bearing,np.hypot(v['across'],v['along']))
  mx,my=marks['cross']
  az,_,dist=G.inv(np.full(len(v),mx),np.full(len(v),my),lon,lat)
  x,y=dist*np.sin(np.radians(az)),dist*np.cos(np.radians(az))
  extras=dict(e=x.astype('f'),nort=y.astype('f'),lon=lon,lat=lat)
  keep={k:v[k] for k in ['ts','ping','beam','heading','across','along','depth','angle','cal','rel','ver','hor','sver','quality','sector','detection','beamflag'] if np.isfinite(v[k]).any()}
  np.savez_compressed(out,**extras,**keep)
  rows={k:np.percentile(v[k],[0,5,50,95,100]).tolist() for k in keep}
  stats=dict(source=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),raw_count=len(a),valid_count=len(v),pings=len(np.unique(a['ping'])),report=res.stderr.decode(),summary=rows,min_offset_m=float(dist.min()),min_offset_depth_m=float(v['depth'][dist.argmin()]),min_dist_lonlat=[lon[dist.argmin()],lat[dist.argmin()]])
  out.with_suffix('.json').write_text(json.dumps(stats,indent=2))
  print('nearest',round(stats['min_offset_m'],1),'m depth',round(stats['min_offset_depth_m'],1),'m',flush=True)
 return out
if __name__=='__main__':
 for key in sys.argv[1:]:
  decode(next(Path('inputs/geo').glob(key+'_*.gsf.mb121.gz')))
