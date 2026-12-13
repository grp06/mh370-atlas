"""Test every point of the unconstrained timing rings, not just the official southern arcs."""
import numpy as np,json,csv,sys,math
from scipy.optimize import brentq,minimize_scalar
from pyproj import Transformer
from regions import G,marks,areas,distance
from pathlib import Path
ecef=Transformer.from_crs(4979,4978,always_xy=True)
lla=Transformer.from_crs(4978,4979,always_xy=True)
def xyz(lon,lat,h):return np.array(ecef.transform(lon,lat,h))*.001
def mag(x):return np.linalg.norm(x)
GES=np.array([-2368.8,4881.1,-3342.0])
KUL=np.array([-1293.,6238.3,303.5])
c=0.299792458 # km per microsecond
bias=-495679
def cal():
 # Tables 2 and 3 use nearest listed geometry (0, 10 and 30 minutes)
 pos=np.array([[18118.9,38081.8,706.7],[18120.3,38081.2,748.7],[18122.9,38080.,828.5]])
 bto=[[14820,14740,14780,14820,14740,14820,14820],[14840,14840,14840,14860],[14920,14860,14860,14920,14940,14920]]
 biases=np.concatenate([np.array(b)-2*(mag(s-GES)+mag(s-KUL))/c for s,b in zip(pos,bto)])
 d=dict(estimated_bias_us=float(biases.mean()),max_slant_error_km=float(np.max(np.abs(biases-bias))*c/2),n=int(len(biases)))
 assert abs(d['estimated_bias_us']-bias)<1 and d['max_slant_error_km']<9.1
 return d
def satellite(t):
 # Cubic Hermite interpolation, Table 4 position (km) and velocities (km/s).
 a=np.array([18177.5,38051.7,440.0]); b=np.array([18178.4,38050.8,390.5])
 va=np.array([.00160,-.00151,-.08188]); vb=np.array([.00150,-.00158,-.08321])
 x=(t-600)/600
 return (2*x**3-3*x**2+1)*a+(x**3-2*x**2+x)*600*va+(-2*x**3+3*x**2)*b+(x**3-x**2)*600*vb
class Ring:
 def __init__(self,t,bto,h,slant_shift=0):
  self.s=satellite(t);self.h=h;self.bto=bto;self.t=t
  self.sub=lla.transform(*(self.s*1000))[:2]
  self.ges=mag(self.s-GES)
  self.r=c*(bto-bias)/2-self.ges+slant_shift
 def slant(self,p):return mag(xyz(*p,self.h)-self.s)
 def residual(self,p):return self.r-self.slant(p)
 def point(self,az):
  def endpoint(dist):return G.fwd(*self.sub,az,dist)[:2]
  return endpoint(brentq(lambda d:self.residual(endpoint(d)),0.,8e6))
 def nearest(self,p):
  score=lambda az:distance(self.point(az),p)
  # Locate global minimum with coarse search; then solve continuously within the winning bracket.
  az=np.arange(0,360,10); ix=int(np.argmin([score(a) for a in az]));best=minimize_scalar(score,bounds=(az[ix]-10,az[ix]+10),method='bounded')
  q=self.point(best.x)
  assert abs(self.residual(q))<1e-6
  return best.fun,q
 def to_labels(self):return dict(sat_ecef=self.s.tolist(),sat_subpoint=self.sub,perth_km=self.ges,slant_km=self.r,altitude_m=self.h,bto_us=self.bto)
if __name__=='__main__':
 print('KLIA calibration',cal())
 tests=[('regular',659.928,18040),('logon',1169.416,18400),('boeing',1169.416,18440)]
 targets=dict(marks)
 for k,(x0,y0,x1,y1) in areas.items():
  targets.update({k+'_'+m:(x,y) for m,x,y in [('sw',x0,y0),('se',x1,y0),('nw',x0,y1),('ne',x1,y1)]})
 rows=[]; meta={}; features=[]
 for k,t,b in tests:
  for h in [0,10000,13000]:
   R=Ring(t,b,h);label=f'{k}_{h}';meta[label]=R.to_labels()
   if h==10000:
    print(label,meta[label]);coords=[R.point(a) for a in np.arange(0,360.1,.25)]
    features.append(dict(type='Feature',properties={'name':k,'height_m':h,'BTO_us':b},geometry=dict(type='LineString',coordinates=coords)))
   for name,p in targets.items():
    d,n=R.nearest(p);res=R.residual(p)
    row=dict(event=k,altitude_m=h,bto_us=b,target=name,lat=p[1],lon=p[0],required_slant_km=R.r,actual_slant_km=R.slant(p),shortfall_km=res,bto_gap_us=2*res/c,predicted_BTO_us=b-2*res/c,nearest_ring_km=d,nearest_lat=n[1],nearest_lon=n[0],speed_to_0615_kmh=d/((4500-t)/3600),speed_to_0630_kmh=d/((5400-t)/3600),speed_to_0800_kmh=d/((10800-t)/3600))
    rows.append(row)
    if h==10000 and (name in marks or name in ['trough_se','corridor_se']):print(name,'range gap, timing gap, nearest ring, to 0630, to 0800',*[round(row[n],1)for n in ['shortfall_km','bto_gap_us','nearest_ring_km','speed_to_0630_kmh','speed_to_0800_kmh']])
 with open('output/timing-test.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
 Path('output/timing-rings.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features)))
 # Adverse test: 50 km shorter measured range than either nominal (far larger than calibration scatter), at sea level.
 sensitivity={}
 for k,t,b in tests:
  R=Ring(t,b,0,-50)
  sensitivity[k]={key:R.nearest(val)[0] for key,val in targets.items()}
  print('50 km adverse slant shift',k,'witness',round(sensitivity[k]['witness']),'worst corridor',round(min(sensitivity[k].values())))
 Path('analysis/rings.json').write_text(json.dumps(dict(calibration=cal(),rings=meta,adverse=sensitivity),indent=2))
