from ranges import Ring
from regions import distance,G
import numpy as np,pandas as pd,json
from pathlib import Path
from math import *
def secs(s):
 a,b,c=map(float,s.split(':'));return a*3600+b*60+c
sources={'C1':(74.087,-3.445,'00:33:43.5'),'C2':(80.952,-26.469,'00:57:32.4'),'C3':(80.979,-26.539,'00:57:33.5'),'D1':(93.567,-25.404,'01:04:39.1'),'D2':(93.460,-27.856,'01:06:05.4'),'B':(99.922,-35.224,'00:21:30.6')}
stations={'MAD':(58+8.4/60,-26-4.99/60),'NCRO':(53+5.05/60,-41-14.93/60),'SSEIR':(70+52.57/60,-33-30.98/60),'SWAMS2':(74+31.49/60,-42-58.53/60),'H01W1':(114.153979,-34.892990),'H08S2':(72.493307,-7.645545),'KAAM':(72.99486,.49264),'DGAR':(72.4525,-7.4121),'MSEY':(55.4792,-4.6737),'PALK':(80.7022,7.2728),'MALK':(80.54254,8.39682)}
arrivals={'C1':{'MAD':'01:07:41.64','NCRO':'01:26:24.17','SSEIR':'01:11:15.87','H01W1':'01:34:31.19'},'C2':{'NCRO':'01:31:35.91','SSEIR':'01:11:20.83','SWAMS2':'01:19:01.34','H01W1':'01:34:33.24'}}
def timing():
 out=[];q=[];g=np.load('analysis/gebco.npz')
 for key,(x,y,t) in sources.items():
  p=(x,y)
  for name,st in stations.items():
   d=distance(st,p);az=G.inv(*st,*p)[0]%360
   at=arrivals.get(key,{}).get(name)
   q.append(dict(event=key,station=name,longitude=st[0],latitude=st[1],distance_km=d,azimuth_from_station=az,arrival_time_in_Royer=at,apparent_speed_mps=1000*d/(secs(at)-secs(t)) if at else None,t1500_s=secs(t)+d/1.5))
  for label,ts,b in [('regular',659.928,18040),('logon',1169.416,18400),('boeing',1169.416,18440)]:
   R=Ring(ts,b,10000);d,n=R.nearest(p)
   out.append(dict(event=key,origin_utc=t,lon=x,lat=y,timing=label,min_distance_km=d,elapsed_s=secs(t)-ts,min_speed_kmh=3600*d/(secs(t)-ts),nearest_lon=n[0],nearest_lat=n[1]))
  if key=='C1':
   i,j=int((y+10)*240),int((x-71)*240);print('C1 depth',g['depth'][i,j],'TID',g['tid'][i,j])
 a=pd.DataFrame(out);a.to_csv('output/acoustic-timing.csv',index=False)
 b=pd.DataFrame(q);b.to_csv('output/acoustic-paths.csv',index=False)
 print(a.loc[a.timing=='logon',['event','min_distance_km','elapsed_s','min_speed_kmh']].round(2).to_string(index=False));print(b.loc[(b.event.isin(['C1','C2']))&(b.station.isin(['MAD','H01W1','H08S2','SSEIR','NCRO','KAAM','DGAR']))].round(2).to_string(index=False))
if __name__=='__main__':timing()
