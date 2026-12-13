"""Geodetic sensitivity checks. Direct distances are not a propagation or source-identification model.
Longitudes first. Preserve each report's source time and distinguish picked arrivals from peak centres.
"""
from acoustics import Ring, distance, G,secs,sources,stations
from regions import areas,marks
import numpy as np,pandas as pd
from itertools import combinations
from pathlib import Path
from datetime import datetime,timedelta
day=datetime(2014,3,8)
def timefmt(seconds):return (day+timedelta(seconds=float(seconds))).strftime('%H:%M:%S.%f')[:-3]
def ll(x,y):return [float(x),float(y)]
# IMOS 3315_3250_3376__MetaData.txt and Royer 2016 Tables 1, 2 and 5, printed pages 3, 5, 15.
sensors={'Scott':(121+15.060/60,-15-29.002/60),'Perth':(115+0.068/60,-31-52.033/60),
'H01W1':(114.153979,-34.892990),'H01W2':(114.134048,-34.898071),'H01W3':(114.136304,-34.882941),
'H08S1':(72.474438,-7.645348),'H08S2':(72.493307,-7.645545),'H08S3':(72.483879,-7.627407)}
c1picks={'H01W1':'01:34:31.19','H01W2':'01:34:29.19','H01W3':'01:34:33.13'}
hyp={'C1':sources['C1'],'C2':sources['C2'],'Curtin June':(77.22,-5.93,'00:39:11'),'Curtin September':(69.31,2.11,'00:25:13.3'),'Anderson conditional':(66.158,5.431,'00:19:37')}
def targetpeaks():
 df=pd.read_csv('output/imos-levels.csv')
 cap=df[(df.target)&(df.band_hz=='5-20')].set_index('id')
 return {n:cap.loc[k].s+cap.loc[k].peak_offset_s for n,k in [('Scott',3250),('Perth',3315)]}
def delays():
 tt=targetpeaks();lag=tt['Scott']-tt['Perth']
 pair=[]
 for a,b in combinations(c1picks,2):
  d=distance(sensors[a],sensors[b]);dt=abs(secs(c1picks[a])-secs(c1picks[b]))
  pair.append(dict(sensor_a=a,sensor_b=b,arrival_a=c1picks[a],arrival_b=c1picks[b],separation_km=d,abs_lag_report_s=dt,plane_wave_max_at_1450_s=d/1.45,implied_upper_bound_speed_mps=1000*d/dt))
 print('Cape Leeuwin pairs',[(p['sensor_a'],p['sensor_b'],round(p['separation_km'],3),round(p['abs_lag_report_s'],2))for p in pair])
 pd.DataFrame(pair).to_csv('output/hydrophone-pairs.csv',index=False)
 ring=Ring(1169.416,18400,10000)
 compare=[];rows=[]
 # For the computed diagnostic use exactly the same velocity on both paths, near the values used in Curtin 2014, page 7.
 for k,(lon,lat,origin)in {**hyp,**{l:(*pos,None)for l,pos in marks.items()if l not in ['airport','witness']}}.items():
  to=secs(origin)if origin else np.nan
  src=lon,lat
  ds,dp=(distance(src,sensors[j])for j in ['Scott','Perth']);dif=ds-dp
  delta=ds*1000/(tt['Scott']-to)-dp*1000/(tt['Perth']-to)
  d0,n=ring.nearest(src)
  compare.append(dict(hypothesis=k,lon=lon,lat=lat,origin_utc=origin,km_to_ring=d0,Scott_km=ds,Perth_km=dp,Scott_minus_Perth_km=dif,common_speed_mps=1486,expected_lag_s=dif/1.486,observed_peak_lag_s=lag,observed_minus_expected_s=lag-dif/1.486,required_Scott_minus_Perth_mps=delta,lag_with_Scott_1496_Perth_1476_s=ds/1.496-dp/1.476,lag_with_Scott_1506_Perth_1466_s=ds/1.506-dp/1.466))
  if not origin:continue
  for n,st in sensors.items():
   d=distance(st,src)
   obs=tt.get(n);picked=c1picks.get(n)if k=='C1' else None
   rows.append(dict(hypothesis=k,origin_utc=origin,station=n,lon=st[0],lat=st[1],range_km=d,azimuth_from_station_deg=G.inv(*st,*src)[0]%360,arrival_1486_utc=timefmt(to+d/1.486),arrival_1500_utc=timefmt(to+d/1.5),Royer_C1_pick=picked,measured_IMOS_peak=timefmt(obs)if obs else None,implied_mps_to_IMOS_peak=d*1000/(obs-to)if obs else None))
 df=pd.DataFrame(compare);df.to_csv('output/hydrophone-delay.csv',index=False)
 pd.DataFrame(rows).to_csv('output/hydrophone-paths.csv',index=False)
 print(df.loc[:4,['hypothesis','expected_lag_s','observed_peak_lag_s','observed_minus_expected_s','required_Scott_minus_Perth_mps']].round(2).to_string(index=False))
 print('C1 Diego',[(r['station'],round(r['range_km'],2),r['arrival_1500_utc'])for r in rows if 'H08' in r['station']and r['hypothesis']=='C1'])
 cells=[]
 for k in ['trough','cross','arrow','bracket']:
  a,b,c,d=areas[k];x,y=np.meshgrid(np.linspace(a,c,round((c-a)*100)+1),np.linspace(b,d,round((d-b)*100)+1))
  def grid(n):
   u,v=sensors[n];return G.inv(x,y,np.full_like(x,u),np.full_like(y,v))[2]/1000
  ds=grid('Scott');dp=grid('Perth')
  for vs,vp in [(1486,1486),(1450,1450),(1530,1530),(1496,1476),(1506,1466),(1476,1496)]:
   model=1000*(ds/vs-dp/vp)
   n=np.argmin(abs(model-lag))
   cells.append(dict(box=k,step_deg=0.01,n=x.size,Scott_mps=vs,Perth_mps=vp,min_lag_s=model.min(),max_lag_s=model.max(),measured_peak_lag_s=lag,closest_lag_s=model.flat[n],closest_lon=x.flat[n],closest_lat=y.flat[n],closest_abs_diff_s=abs(model.flat[n]-lag)))
 pd.DataFrame(cells).to_csv('output/hydrophone-delay-grid.csv',index=False)
if __name__=='__main__':delays()
