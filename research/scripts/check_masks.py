from current import *
def check(iy,ix):
 o=Ocean().setup()
 o.name='alt'
 path=folder/'cmems_obs-mo_timeChunked.json'
 o.url=path.with_suffix('.json.url').read_text().rsplit('/',1)[0]; o.meta=json.loads(path.read_text())['metadata']
 print(iy,ix,'limits',o.y[iy*16:iy*16+16][[0,-1]],o.x[ix*16:ix*16+16][[0,-1]])
 # Only two independent dates, for validation of otherwise missing cells
 for t in [0,150,507]:
  a=o.chunk('uo',(o.t0+t,1,0,0))[0,0]; v=a[iy*16:iy*16+16,ix*16:ix*16+16]
  print('t',t,'finite globally',np.sum(a!=32767),'local',np.sum(v!=32767))
  if (v!=32767).any():return False
 return True
if __name__=='__main__':print(check(19,54))
