from geosources import *
from scipy.ndimage import label,find_objects
import numpy as np
from PIL import Image
def run():
 s,w,n,e=-16,70,0,86;step=2
 base=(folder/'tid_dds.txt.url').read_text()[:-4]
 q={}
 for yr in [2026,2025,2024,2023,2022,2021]:
  q[f'tid-east-{yr}.dods']=base.replace('2026',str(yr))+'.dods?tid'+f'[{(s+90)*240}:{step}:{(n+90)*240-1}][{(w+180)*240}:{step}:{(e+180)*240-1}]'
 def show(yr):
  file=folder/f'tid-east-{yr}.dods'
  if not file.exists():return
  data=file.read_bytes()
  if b'Data:\n' not in data:return
  raw=data.split(b'Data:\n')[1]
  nrow=(n-s)*240//step;ncol=(e-w)*240//step
  if list(np.frombuffer(raw[:8],'>i4'))!=[nrow*ncol]*2:return
  a=np.frombuffer(raw,'u1',count=nrow*ncol,offset=8).reshape(nrow,ncol)
  print(yr,'values',np.unique(a).tolist(),'tag in E',np.sum(a[780:1290,650:810]==11),flush=True)
  z=np.zeros((*a.shape,3),np.uint8);z[:]=[12,30,45];z[a==11]=[255,173,66];z[a==16]=[140,203,202];z[a==44]=[53,80,94]
  Image.fromarray(z[::-1]).resize((768,768)).save(f'analysis/east-{yr}.png')
  f,_=label(a==11,np.ones((3,3)))
  for sl in find_objects(f):
   if sl[0].stop-sl[0].start<40 or sl[1].stop-sl[1].start<20:continue
   if sl[1].stop<625 or sl[1].start>812 or sl[0].stop<775 or sl[0].start>1310:continue
   print('SWNE',np.round([s+sl[0].start/120,w+sl[1].start/120,s+sl[0].stop/120,w+sl[1].stop/120],2))
 for yr in [2026,2025,2024,2023,2022,2021]:
  key=f'tid-east-{yr}.dods';fetch((key,q[key]));show(yr)
if __name__=='__main__':run()
