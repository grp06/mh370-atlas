"""Reprocess two original MH370 archive loggers. Use IMOS corrected file starts, not file names or raw logger clocks.
5 s running RMS, centred with a 10 ms output stride. Exclude 5 s at each end for edge effects.
Each block is ranked separately against its own median. This is not an arrival detector or a test of origin.
"""
from imos_archive import *
import pandas as pd, numpy as np,time
from scipy import signal
epoch=datetime(2014,3,8)
rate=100
keyfiles={3250:'531A7289.DAT',3315:'531A728A.DAT'}
sites={3250:'Scott Reef',3315:'Perth Canyon',3376:'Perth Canyon east'}
where={3250:'PAKIM',3376:'PAPCA'}
def observations():
 idx={r['member'].split('/')[1].split('_')[0]+'/'+Path(r['member']).name:r for r in members() if r['member'].lower().endswith('.dat')and len(r['member'].split('/'))==3}
 for site in sites:
  f=root/('MH370-IMOSFilesLocation%d.txt'%site)
  for l in f.read_text().splitlines():
   if '.DAT'not in l:continue
   name,d,t=l.split();dt=datetime.fromisoformat(d+'T'+t)
   v=idx[str(site)+'/'+name]
   assert v['size']>3600000
   yield {**v,'file':name,'id':site,'station':sites[site],'start':dt.isoformat(timespec='milliseconds')+'Z','s':(dt-epoch).total_seconds(),'target':name==keyfiles.get(site)}
def decode(b):
 header,bits=b.split(b'\n',5)[:5],b.split(b'\n',5)[5]
 assert b'Sample Rate 06000' in header[2]and b'C0=1 C1=0' in header[3]and b'C2=0 C3=0' in header[4]
 data,foot=bits.rsplit(b'\nRecord Marker',1)
 assert b'data is ok'in foot and len(data)%2==0
 x=np.frombuffer(data,dtype='>u2').astype('float64');x-=np.mean(x)
 return signal.resample_poly(x,1,60),len(x)/6000
def waveform(y,band=(5,20)):
 return signal.sosfiltfilt(signal.butter(4,band,fs=rate,btype='bandpass',output='sos'),y)
def stats(y,band=(5,20),w=5):
 z=waveform(y,band)
 rms=np.sqrt(np.maximum(0,signal.convolve(z*z,np.ones(int(w*rate))/(w*rate),mode='same',method='fft')))
 keep=rms[5*rate:-5*rate];i=np.argmax(keep)+5*rate
 return dict(peak_offset_s=i/rate,rms_peak_counts=rms[i],rms_median_counts=np.median(keep),contrast_db=20*np.log10(rms[i]/np.median(keep))),rms
def loadfrom(item):
 p=dest(item)
 if item['id']in where and not p.exists():
  candidate=root/(where[item['id']]+'-'+item['file'])
  if candidate.exists():p=candidate
 if not p.is_file():p=None
 if item['target'] and p is None:p=dest(item)
 b=read_member(item,p)
 return b
def summarise(item):
 cache=Path('analysis/imos-cache')/(str(item['id'])+'-'+item['file'][:-4])
 if not cache.with_suffix('.json').is_file():
  for trial in range(3):
   try:
    b=loadfrom(item);break
   except Exception as e:
    if trial==2:raise
    print('Retry',item['member'],str(e)[:90],flush=True);time.sleep(3+8*trial)
  y,seconds=decode(b);vals=[]
  for band in [(5,20),(3,15),(25,45)]:
   stat,_=stats(y,band)
   utc=(epoch+pd.Timedelta(seconds=item['s']+stat['peak_offset_s'])).isoformat(timespec='milliseconds')+'Z'
   vals.append({**item,'sha256':hashlib.sha256(b).hexdigest(),'duration_s':seconds,'band_hz':'-'.join(map(str,band)),'peak_center':utc,**stat})
  cache.with_suffix('.json').write_text(json.dumps(vals))
  if item['target']or item['s']<10000:np.save(cache.with_suffix('.npy'),y.astype('float32'))
 return json.loads(cache.with_suffix('.json').read_text())
def fetchday():
 Path('analysis/imos-cache').mkdir(exist_ok=True)
 obs=list(observations())
 jobs=[r for r in obs if 0<=r['s']<86400 and r['id']in keyfiles]
 jobs+=[r for r in obs if r['id']==3376 and 2400<=r['s']<7600]
 assert len(jobs)==198
 out=[];errors=[]
 pd.DataFrame(obs).to_csv('output/imos-files.csv',index=False)
 with ThreadPoolExecutor(4)as ex:
  import concurrent.futures as fut
  futures={ex.submit(summarise,u):u for u in jobs}
  for i,z in enumerate(fut.as_completed(futures)):
   try:out+=z.result()
   except Exception as e:
    print('Error',futures[z]['member'],repr(e),flush=True);errors.append(futures[z]['member'])
   if i%20==0:print(i+1,'of',len(jobs),'complete',flush=True)
 if errors:raise ValueError(errors)
 df=pd.DataFrame(out).sort_values(['id','s','band_hz'])
 df['rank_in_set']=df.groupby(['id','band_hz']).contrast_db.rank(ascending=False,method='min').astype(int)
 df['blocks_in_set']=df.groupby(['id','band_hz']).file.transform('size')
 df.to_csv('output/imos-levels.csv',index=False)
 print(df[df.target][['id','band_hz','peak_center','contrast_db','rank_in_set','blocks_in_set']].to_string(index=False),flush=True)
if __name__=='__main__':fetchday()
