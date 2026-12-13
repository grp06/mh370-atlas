"""Check suggested island observations against measured land motion. A seismometer records ground motion, not hydrophone pressure."""
from seismic import parse
from arrival_crosscheck import hyp,secs,distance,timefmt
from pathlib import Path
import numpy as np,pandas as pd,pymseed,datetime as dt,hashlib
from scipy import signal,ndimage
base=Path('inputs/geo')
locations={'MNC':(73.059799,8.281517),'KAAM':(72.99486,.49264),'DGAR':(72.4525,-7.4121),'SOCY':(53.98742,12.51952)}
def read(day,name):
 if name in ('DGAR','KAAM'):return parse(day,name)
 n=('MNC-earthscope' if day==8 else 'MNC-hhz-'+str(day))if name=='MNC'else'SOCY-gfz'
 f=base/(n+'.mseed');url=Path(str(f)+'.url').read_text()
 t0=dt.datetime(2014,3,day,tzinfo=dt.timezone.utc).timestamp()
 a=np.full(4*3600*100,np.nan);n=np.zeros(len(a),np.int32)
 for frame in pymseed.MS3RecordReader(str(f),unpack_data=True):
  if not frame.sourceid.endswith('H_H_Z'):continue
  sid=frame.sourceid;start=round((frame.starttime_seconds-t0)*100);length=frame.numsamples
  lo=max(0,start);hi=min(len(a),start+length)
  if hi<=lo:continue
  assert frame.samprate==100
  a[lo:hi]=frame.np_datasamples[lo-start:hi-start].copy();n[lo:hi]+=1
 a[n!=1]=np.nan
 return a,100,sid,url
def score(data,fs,band):
 # Restrict each filter to uninterrupted runs. Trim 10 s at every edge and gap and use only complete 5 s windows.
 edges=np.diff(np.r_[0,np.isfinite(data).astype(int),0]);starts=np.flatnonzero(edges==1);ends=np.flatnonzero(edges==-1)
 sos=signal.butter(4,band,btype='bandpass',output='sos',fs=fs)
 out=np.full(len(data)//fs,np.nan)
 for i,j in zip(starts,ends):
  i=((i+fs-1)//fs)*fs;j=(j//fs)*fs
  if j-i<30*fs:continue
  a=signal.sosfiltfilt(sos,data[i:j]);s=np.sqrt(ndimage.uniform_filter1d(np.mean(a.reshape(-1,fs)**2,axis=1),5))
  out[i//fs+10:j//fs-10]=s[10:-10]
 return 20*np.log10(np.maximum(1e-9,out)/np.nanmedian(out))
def do():
 r=[];samples={}
 for name,pos in locations.items():
  for day in ([7,8,9]if name!='SOCY'else [8]):
   a,fs,sid,url=read(day,name)
   for band in ([(2,7),(5,8),(10,20),(20,40)] if fs>=100 else [(2,7),(5,8)]):
    d=score(a,fs,band);tag=f'{name}_{day}_{band[0]}_{band[1]}';samples[tag]=d.astype('f')
    for k in ['C1','Curtin September','Anderson conditional','Anderson arrival']:
     if k=='Anderson arrival':
      if name not in ('MNC','KAAM'):continue
      ktime={'MNC':'00:28:40','KAAM':'00:30:00'}[name];tp=secs(ktime);dist=None;kind='published qualitative time'
     else:
      src=hyp[k];dist=distance(pos,src[:2]);tp=secs(src[2])+dist/1.5;kind='direct at 1500 m/s'
     for w in [15,30]:
      ts=round(tp);idx=np.arange(ts-w,ts+w+1);valid=np.isfinite(d[idx]).all()
      mask=ndimage.minimum_filter1d(np.isfinite(d).astype(int),2*w+1,mode='constant')>0
      mx=ndimage.maximum_filter1d(np.nan_to_num(d,nan=-999),2*w+1);mx=mx[mask]
      pk=idx[np.argmax(d[idx])]if valid else None
      r.append(dict(test=k,station=name,id=sid,band_hz='%d-%d'%band,day=day,url=url,sample_rate_hz=fs,fraction_available=np.isfinite(a).mean(),distance_km=dist,prediction=kind,expected_utc=timefmt(tp),half_width_s=w,complete=valid,peak_utc=timefmt(pk+.5)if valid else None,db=d[pk] if valid else None,percentile_of_valid_window_peaks=100*np.mean(mx<=d[pk])if valid else None,valid_center_seconds=len(mx)))
 df=pd.DataFrame(r);df.to_csv('output/island-comparison.csv',index=False)
 np.savez_compressed('analysis/island-contrast.npz',**samples)
 print(df[(df.day==8)&(df.half_width_s==30)&((df.test=='Anderson arrival')|((df.band_hz=='2-7')&(df.test!='Anderson conditional')))][['test','station','band_hz','expected_utc','peak_utc','db','percentile_of_valid_window_peaks']].round(2).to_string(index=False))
if __name__=='__main__':do()
