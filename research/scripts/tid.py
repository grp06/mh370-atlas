from geosources import *
from regions import areas,marks
import numpy as np
box=(71,-10,77,4)
x,y,u,v=box
h=(v-y)*240;w=(u-x)*240
q={}
for k,var in [('depth','elevation'),('tid','tid')]:
 base=(folder/(k+'_dds.txt.url')).read_text()[:-4]
 q[k+'_region.dods']=base+'.dods?'+var+f'[{(y+90)*240}:1:{(v+90)*240-1}][{(x+180)*240}:1:{(u+180)*240-1}]'
def decode(k):
 raw=(folder/(k+'_region.dods')).read_bytes().split(b'Data:\n')[1]
 def take(raw,dt,n):
  assert list(np.frombuffer(raw[:8],'>i4'))==[n,n]
  a=np.frombuffer(raw,dt,count=n,offset=8)
  return raw[8+a.nbytes:],a
 raw,z=take(raw,'>i4' if k=='depth' else 'u1',h*w)
 raw,lats=take(raw,'>f8',h);raw,lons=take(raw,'>f8',w)
 assert len(raw)==0
 assert np.max(abs(lats-(y+(np.arange(h)+.5)/240)))<1e-7
 assert np.max(abs(lons-(x+(np.arange(w)+.5)/240)))<1e-7
 return z.reshape(h,w).astype(np.int16 if k=='depth' else np.uint8)
def subset(b):
 l,s,r,t=b;return (slice(round((s-y)*240),round((t-y)*240)),slice(round((l-x)*240),round((r-x)*240)))
if __name__=='__main__':
 batch(q)
 z=decode('depth');t=decode('tid')
 np.savez_compressed('analysis/gebco.npz',depth=z,tid=t,box=box)
 out={}
 for k,b in areas.items():
  a=se=subset(b);zs=-z[se];ts=t[se]
  counts={str(int(i)):int(n) for i,n in zip(*np.unique(ts,return_counts=True))}
  out[k]=dict(count=ts.size,counts=counts,depth_percentiles=np.percentile(zs,[0,5,50,95,100]).tolist())
  print(k,out[k])
 for k,(l,lat) in marks.items():
  ind=(int((lat-y)*240),int((l-x)*240))
  print(k,int(-z[ind]),int(t[ind]));out[k+'_point']=dict(depth=-int(z[ind]),tid=int(t[ind]))
 Path('analysis/depth.json').write_text(json.dumps(out,indent=2))
