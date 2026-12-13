"""Simple response in an arrival window computed before inspecting local signals. A land seismometer is not an underwater microphone."""
from acoustics import *
from scipy import signal,ndimage
from scipy.stats import rankdata
import pymseed,datetime as dt
p=Path('inputs/geo')
paths={'DGAR':'dgar','KAAM':'KAAM','PALK':'PALK_alt','MALK':'MALK','MSEY':'MSEY'}
def parse(day,site):
 name=paths[site]if day==8 else site+'_control'+str(day)
 ref=dt.datetime(2014,3,day,tzinfo=dt.timezone.utc).timestamp()
 count=0;ids=set()
 for a in pymseed.MS3RecordReader(str(p/(name+'.mseed')),unpack_data=True):
  if site=='MSEY' and '_00_' not in a.sourceid:continue
  if count==0:
   fs=int(a.samprate);data=np.full(4*3600*fs,np.nan);cnt=np.zeros_like(data)
  assert a.samprate==fs
  t=round((a.starttime_seconds-ref)*fs);n=len(a.np_datasamples)
  k0=max(t,0);k1=min(t+n,len(data));count+=1
  if k1>k0:
   data[k0:k1]=a.np_datasamples[k0-t:k1-t].copy();cnt[k0:k1]+=1
  ids.add(a.sourceid)
 assert len(ids)==1
 if np.min(cnt)!=1 or np.max(cnt)!=1:print('timing',site,day,'gap',np.sum(cnt==0),'dupes',np.sum(cnt>1))
 assert not np.isnan(data).any()
 return data,fs,list(ids)[0],(p/(name+'.mseed.url')).read_text()
def analyze():
 res=[];store={};peaks=[]
 origin=secs(sources['C1'][2]);rng=np.arange(600,3*3600+1801)
 for day in [7,8,9]:
  for sta in list(paths) if day==8 else ['DGAR','KAAM']:
   data,fs,tag,url=parse(day,sta)
   d=distance(stations[sta],sources['C1'][:2]);expect=origin+d/1.5
   for lo,hi in [(2,7),(1,3),(5,8)]:
    a=signal.sosfiltfilt(signal.butter(4,[lo,hi],btype='bandpass',output='sos',fs=fs),data)
    power=np.mean(a.reshape(-1,fs)**2,axis=1)
    # 5 s running RMS in dB compared to the 4-hour median in this record and band
    s=np.sqrt(ndimage.uniform_filter1d(power,5))
    db=20*np.log10(np.maximum(s,1e-9)/np.median(s[30:-30]))
    key='%s_%d_%d_%d'%(sta,day,lo,hi)
    store[key]=db.astype('f')
    if lo==2:
     idx=signal.find_peaks(db,distance=45)[0];idx=idx[(idx>30)&(idx<len(s)-30)]
     peaks.extend([dict(day=day,site=sta,time_utc=str(dt.timedelta(seconds=int(i))),db=db[i])for i in idx[np.argsort(-db[idx])[:10]]])
     store[key+'_counts']=data[int(fs*1950):int(fs*2700)].astype('f')
    for radius in [15,30,60]:
     v=ndimage.maximum_filter1d(db,2*radius+1)
     start=int(round(expect))-radius;end=start+2*radius+1;hit=np.argmax(db[start:end])+start
     scores=v[rng+round(d/1.5)]
     assert abs(db[hit]-v[round(expect)])<1e-4
     res.append(dict(day=day,site=sta,sourceid=tag,rate_hz=fs,band=f'{lo}-{hi}',half_window_s=radius,distance_km=d,expected_sec_utc=expect,arrival_utc=str(dt.timedelta(seconds=round(expect))),peak_utc=str(dt.timedelta(seconds=int(hit))),peak_dB=db[hit],percentile_of_matched_windows=100*np.mean(scores<=db[hit]),n_ref_s=len(scores),url=url))
 df=pd.DataFrame(res)
 print(df[(df.half_window_s==30)&(df.band=='2-7')][['day','site','arrival_utc','peak_utc','peak_dB','percentile_of_matched_windows']].round(1).to_string(index=False))
 df.to_csv('output/land-station-check.csv',index=False);pd.DataFrame(peaks).to_csv('output/land-station-peaks.csv',index=False)
 np.savez_compressed('analysis/stations.npz',**store)
def geometry():
 g=np.load('analysis/gebco.npz')['depth']
 out=[]
 for k in ['KAAM','DGAR','H08S2']:
  a=sources['C1'][:2];b=stations[k]
  z=G.npts(*a,*b,999);d=distance(a,b);q=np.array([a,*z,b]);x,y=q.T
  v=-g[((y+10)*240).astype(int),((x-71)*240).astype(int)].astype(int)
  for i,(pt,zz) in enumerate(zip(q,v)):out.append(dict(station=k,distance_from_origin_km=d*i/1000,lon=pt[0],lat=pt[1],depth_m=zz))
  print(k,'min depth on coarse line, excl. final 10km',min(v[:-22]),'first shallower than 800m:',(np.flatnonzero(v<800)[0]*d/1000 if (v<800).any() else 'none'))
 pd.DataFrame(out).to_csv('output/sound-path-terrain.csv',index=False)
if __name__=='__main__':geometry();analyze()
