from geosources import *
import numpy as np
def setup():
 q={}
 for i in [101668,300234060650120]:
  q[f'gdp_{i}.csv']=f'https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,ve,vn,drogue_lost_date&ID=%22{i}%22&time%3E=2014-03-08T00:00:00Z&time%3C=2015-07-30T00:00:00Z'
 for year in [2014,2015]:
  for k in ['u','v']:
   name=f'{k}wind{year}';u=(folder/(name+'.dds.url')).read_text().replace('.dds','.dods')
   q[name+'.dods']=u+'?'+k+'wnd[0:1:364][32:1:75][12:1:69]'
 batch(q,4)
def wind(name):
 raw=(folder/(name+'.dods')).read_bytes().split(b'Data:\n')[1]
 def take(raw,dt,n):
  assert list(np.frombuffer(raw[:8],'>i4'))==[n,n]
  a=np.frombuffer(raw,dt,count=n,offset=8)
  return raw[8+a.nbytes:],a
 raw,z=take(raw,'>f4',365*44*58)
 raw,t=take(raw,'>f8',365);raw,y=take(raw,'>f4',44);raw,x=take(raw,'>f4',58)
 assert len(raw)==0
 return z.reshape(365,44,58)[:,::-1,:],t,y[::-1],x
if __name__=='__main__':
 setup()
 out={}
 for k in ['u','v']:
  a,t,y,x=wind(k+'wind2014');b,s,_,_=wind(k+'wind2015')
  print(x[[0,-1]],y[[0,-1]],t[[0,-1]],s[[0,-1]],np.percentile(a,[0,5,50,95,100]));assert np.all(np.diff(np.r_[t,s])==24)
  out[k]=np.concatenate([a,b])[66:66+510].astype('f')
 np.savez_compressed('analysis/wind.npz',**out,x=x,y=y)
