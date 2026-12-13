"""Grid unflagged GSF bottom returns. The local coordinates are geodesic east/north, rotated 17 degrees."""
import numpy as np, json, csv, glob
from pathlib import Path
from regions import marks,G,areas
from scipy import ndimage as ndi
from scipy.stats import binned_statistic
from collections import defaultdict
base=np.deg2rad(17.);C,S=np.cos(base),np.sin(base)
def rotate(e,n):return e*C+n*S,n*C-e*S
def lonlat(u,v):
 e=u*C-v*S;n=u*S+v*C
 return G.fwd(*marks['cross'],np.degrees(np.arctan2(e,n)),np.hypot(e,n))[:2]
def grid(label,dx,bnds,ids):
 u0,v0,u1,v1=bnds;nx=round((u1-u0)/dx);ny=round((v1-v0)/dx)
 run=defaultdict(lambda:np.zeros(nx*ny,dtype='f'))
 logs=[]
 for num in ids:
  meta=json.load(open(f'analysis/{num:04d}.json'))
  with np.load(f'analysis/{num:04d}.npz') as d:
   u,v=rotate(d['e'],d['nort'])
   col=((u-u0)/dx).astype(int);row=((v-v0)/dx).astype(int)
   mask=(u>=u0)&(v>=v0)&(col<nx)&(row<ny);pos=(col+nx*row)[mask]
   dep=d['depth'][mask]; amp=d['cal'][mask];ang=np.rint(d['angle'][mask]).astype(int)
   ping=d['ping'][mask].astype(int)
   lng=d['lon'][mask];lat=d['lat'][mask]
   l,b,r,t=areas['cross'];in_cross=(lng>=l)&(lng<=r)&(lat>=b)&(lat<=t)
   R=np.hypot(u[mask],v[mask])
   log={k:meta[k]for k in ['source','sha256','raw_count','valid_count','pings','min_offset_m','min_offset_depth_m']}
   log.update(n_in_grid=len(pos),n_cross=int(in_cross.sum()),n_1km=int((R<=1e3).sum()),n_5km=int((R<=5e3).sum()),n_10km=int((R<=1e4).sum()),min_depth_m=float(dep.min()),max_depth_m=float(dep.max()),median_horiz_error_m=float(np.median(d['hor'][mask])),median_vert_error_m=float(np.median(d['ver'][mask])),url=Path('inputs/geo/'+meta['source']+'.url').read_text())
   logs.append(log)
   # GSF mc_amplitude has strong across-beam dependence. Center each integer incidence angle within each source file.
   bins=np.bincount(ang+120); med=np.nan_to_num(binned_statistic(ang,amp,statistic='median',bins=np.arange(-120.5,121,1))[0]);norm=amp-med[ang+120]
   def add(k,w=None,idx=pos):run[k]+=np.bincount(idx,weights=w,minlength=nx*ny).astype('f')
   add('n');add('dep',dep);add('amp',amp);add('norm',norm);add('hor',d['hor'][mask]);add('ver',d['ver'][mask])
   # One count per ping per cell, including both sweeps when present.
   uniq=np.unique(pos.astype(np.int64)*10000+ping)//10000
   add('pings',idx=uniq)
   # Compare the two interleaved sequences, which are correlated, not a second survey.
   for k in [0,1]:
    j=(ping%2)==k;add('n'+str(k),idx=pos[j]);add('d'+str(k),dep[j],idx=pos[j])
 for k,n in [('dep','n'),('amp','n'),('norm','n'),('hor','n'),('ver','n'),('d0','n0'),('d1','n1')]:
  run[k]=np.divide(run[k],run[n],out=np.full_like(run[k],np.nan),where=run[n]>0)
 g={k:a.reshape(ny,nx) for k,a in run.items()}
 g.update(bnds=bnds,dx=dx)
 np.savez_compressed(f'analysis/{label}.npz',**g)
 with open(f'output/{label}-files.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=logs[0].keys());w.writeheader();w.writerows(logs)
 totals={k:sum(i[k] for i in logs) for k in ['raw_count','valid_count','pings','n_in_grid','n_cross','n_1km','n_5km','n_10km']}
 totals.update(occupied_km2=float((g['n']>0).sum()*dx*dx/1e6),multi_ping_km2=float((g['pings']>=3).sum()*dx*dx/1e6))
 print(label,totals,flush=True)
 Path(f'analysis/{label}-totals.json').write_text(json.dumps(totals,indent=2))
if __name__=='__main__':
 grid('transit',25,(-78500,-9200,68000,1000),range(168,186))
 grid('bank',5,(4500,-4000,13500,0),range(178,180))
