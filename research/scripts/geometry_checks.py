"""Additional uncertainty and spatial checks to separate timing, propagation and location claims."""
from ranges import *
from acoustics import sources,secs,stations
from scipy.optimize import minimize, minimize_scalar
from scipy.spatial.distance import cdist
import pandas as pd
def wide():
 rows=[]
 for event,t,bto in [('regular',659.928,18040),('logon',1169.416,18400),('boeing',1169.416,18440)]:
  for h,delta in [(0,-50),(0,0),(10000,0),(13000,0)]:
   R=Ring(t,bto,h,delta)
   # Independent bracket check of closest box point. Jointly minimize along the four edges and the timing ring.
   for k,(l,b,r,a) in areas.items():
    def fit(theta):
     az=theta[0];lon,lat=R.point(az);x=np.clip(lon,l,r);y=np.clip(lat,b,a)
     return distance((lon,lat),(x,y))
    best=(1e7,None)
    for p in [(l,b),(l,a),(r,b),(r,a),((r+l)/2,(a+b)/2)]:
     d,near=R.nearest(p)
     if d<best[0]:best=(d,(p,near))
    p,z=best[1];az=G.inv(*R.sub,*z)[0]
    res=minimize(lambda w:distance(R.point(w[0]),(w[1],w[2])),(az,*p),bounds=[(az-80,az+80),(l,r),(b,a)],method='L-BFGS-B',options={'ftol':1.e-13})
    assert best[0]>=res.fun-.02
    rows.append(dict(site=k,time=event,altitude_m=h,shortened_slant_km=-delta,nearest_km=res.fun,nearest_lon=res.x[1],nearest_lat=res.x[2]))
   for k,pt in {'C1':sources['C1'][:2],'witness':marks['witness']}.items():
    d,y=R.nearest(pt);origin=secs(sources['C1'][2]) if k=='C1' else 5400
    rows.append(dict(site=k,time=event,altitude_m=h,shortened_slant_km=-delta,nearest_km=d,nearest_lon=pt[0],nearest_lat=pt[1],speed_to_event_kmh=3600*d/(origin-t)))
 f=pd.DataFrame(rows);f.to_csv('output/timing-sensitivity.csv',index=False)
 print(f[(f.time=='logon')&((f.shortened_slant_km>0)|(f.altitude_m==10000))].round(2).to_string(index=False))
def bearing():
 # These are independent dates/times and alternate definitions of the arrival pick, not repeated independent events.
 s=stations['H01W1'];R=Ring(1169.416,18400,10000);rows=[]
 for azi in [300.85,301.6,302.35]:
  for speed in [1.45,1.49,1.53]:
   for reception in [5671.19,5690.]:
    def at(k):return G.fwd(*s,azi,k*1000)[:2]
    for t in [1169.416,1500,1800,2023.5,2100,2700,3600]:
     p=at((reception-t)*speed);d,y=R.nearest(p)
     rows.append(dict(azimuth=azi,propagation_speed_kms=speed,received_sec_since_midnight=reception,source_sec_since_midnight=t,lon=p[0],lat=p[1],distance_to_final_ring_km=d))
 pd.DataFrame(rows).to_csv('output/bearing-sensitivity.csv',index=False)
def geo():
 f=json.load(open('output/search-areas.geojson'));f['features']=[a for a in f['features']if a['properties'].get('type')!='supplemental']
 for name,pt in [('Acoustic C1 (uncertain)',sources['C1'][:2]),('Baarah (object reported)',(73.21162,6.81616)),('DGAR land station',stations['DGAR']),('KAAM land station',stations['KAAM']),('HA08S2 hydrophone',stations['H08S2'])]:
  f['features'].append(dict(type='Feature',properties={'name':name,'type':'supplemental'},geometry=dict(type='Point',coordinates=pt)))
 Path('output/search-areas.geojson').write_text(json.dumps(f,indent=2))
if __name__=='__main__':wide();bearing();geo()
