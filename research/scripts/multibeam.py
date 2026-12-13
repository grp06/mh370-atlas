from sonarsource import *
from decode import decode
from pathlib import Path
def runs():
 fs=[]
 for f in read('pd_files'):
  g=shape(f["geometry"])
  if g.intersects(box(72.59,0.94,73.81,1.76)):
   fs.append(f['properties']['DATA_FILE'].split('/')[-1])
 return sorted(fs)
if __name__=='__main__':
 fs=runs();print('number of files',len(fs),[n[:4]for n in fs],flush=True)
 def one(f):
  assert f in files
  fetch((f,files[f]))
  return f
 with cf.ThreadPoolExecutor(2) as pool:
  for name in pool.map(one,fs):
   p=folder/name
   if p.exists():decode(p)
