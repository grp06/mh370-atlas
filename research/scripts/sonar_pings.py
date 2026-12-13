from sonar_view import *
import pandas as pd,numpy as np,glob
from scipy.spatial import ConvexHull
from scipy.ndimage import label
from scipy.spatial.distance import pdist
from scipy.optimize import least_squares
from pathlib import Path
def identify(labelname):
 targets=pd.read_csv('output/'+labelname+'-review.csv')
 dx=25 if labelname=='transit' else 5
 groups=[[]for r in targets.itertuples()]
 for file in sorted(glob.glob('analysis/0*.npz')):
  with np.load(file)as d:
   u,v=rotate(d['e'],d['nort']);i0=u.min();i1=u.max();pad=dx*14
   for k,r in enumerate(targets.itertuples()):
    if not i0-pad<=r.x_m<=i1+pad:continue
    ok=(np.abs(u-r.x_m)<pad)&(np.abs(v-r.y_m)<pad)
    if not ok.any():continue
    rows=pd.DataFrame({name:d[name][ok]for name in ['depth','angle','cal','ping','ts','beam','hor','ver','across']})
    rows['file']=Path(file).stem;rows['x']=u[ok]-r.x_m;rows['y']=v[ok]-r.y_m
    groups[k].append(rows)
 results=[]
 plots=[]
 for k,r in enumerate(targets.itertuples()):
  df=pd.concat(groups[k],ignore_index=True);pos=df[['x','y']].to_numpy();dist=np.linalg.norm(pos,axis=1)
  ring=(dist>=4*dx)&(dist<=7.5*dx);core=dist<1.75*dx
  B=np.column_stack([pos,np.ones(len(pos))]);z=df.depth.values
  beta=least_squares(lambda a: B[ring]@a-z[ring],np.linalg.lstsq(B[ring],z[ring],rcond=None)[0],loss='soft_l1',f_scale=1.).x
  df['resid']=B@beta-z
  c=df[core];e=df[ring]
  pings=c.groupby(['file','ping']).agg(peak=('resid','max'),height=('resid','median'),offset=('x','mean'),num=('depth','size'),ts=('ts','mean'),amplitude=('cal','median')).reset_index()
  pings['target']=k+1
  plots.append((df,pings))
  danger=np.median(c.hor)
  # Estimate lower-resolution length of a connected local rise in a 700 m window. Not a fitted object size.
  zrange=1.4826*np.median(abs(e.resid-np.median(e.resid)))
  a=0.5*np.median(c.resid)
  cells=np.zeros((28,28),'f');cnt=np.zeros_like(cells)
  ij=((pos+14*dx)/dx).astype(int);np.add.at(cells,(ij[:,1],ij[:,0]),df.resid.to_numpy());np.add.at(cnt,(ij[:,1],ij[:,0]),1)
  surf=np.where(cnt>0,cells/np.maximum(cnt,1),np.nan)
  region=(blur(surf,.75)>a)&np.isfinite(surf)
  lab,num=label(region,np.ones((3,3)))
  ix=np.unique(lab[12:16,12:16]);ix=ix[ix>0]
  if ix.size:
   ii=max(ix,key=lambda i:np.sum(lab[12:16,12:16]==i));coords=np.argwhere(lab==ii);width=max(pdist(coords),default=0)*dx+dx;extends=bool((coords==0).any()or(coords==27).any())
  else:width=np.nan;extends=False
  results.append(dict(id=f'{labelname[0].upper()}{k+1:02d}',file='/'.join(c.file.unique()),lon=r.lon,lat=r.lat,offset_km=r.anchor_km,core_returns=len(c),pings=len(pings),timestamp_span_s=np.ptp(c.ts),depth_m=r.depth_m,local_rise_m=float(np.median(c.resid)),bg_scatter_m=zrange,relief_connected_span_m=width,reaches_window_edge=extends,typical_horizontal_error_m=danger,typical_vertical_error_m=float(np.median(c.ver)),pings_near_bg=int((pings.height<max(1,zrange)).sum()),delta_amplitude_db=np.median(c.cal)-np.median(e.cal),beam_angle_min=c.angle.min(),beam_angle_max=c.angle.max()))
 out=pd.DataFrame(results)
 print(out[['id','file','offset_km','pings','timestamp_span_s','local_rise_m','relief_connected_span_m','reaches_window_edge','typical_horizontal_error_m','delta_amplitude_db']].round(2).to_string(index=False))
 out.to_csv('output/'+labelname+'-pings.csv',index=False,float_format='%.6f')
 pd.concat([a[1]for a in plots]).to_csv('analysis/'+labelname+'-ping-detail.csv',index=False)
 for start,end in ([(0,6),(6,11)] if labelname=='transit'else[(0,1)]):
  fig,axs=plt.subplots(end-start,3,figsize=(12,2.35*(end-start)),squeeze=False,layout='constrained')
  for row,k in enumerate(range(start,end)):
   df,p=plots[k];r=results[k];v=max(2,r['local_rise_m']*1.4)
   for ax,field,cm,lo,hi in zip(axs[row],['resid','cal','angle'],['RdBu_r','inferno','cividis'],[-v,-40,None],[v,-10,None]):
    mask=(np.abs(df.x)<=8*dx)&(np.abs(df.y)<=8*dx)
    ax.scatter(df.x[mask],df.y[mask],c=df[field][mask],s=10,cmap=cm,vmin=lo,vmax=hi,linewidths=0)
    ax.set_aspect('equal');ax.set_xlim(-8*dx,8*dx);ax.set_ylim(-8*dx,8*dx);ax.set_facecolor('#e5eaed')
    ax.add_patch(plt.Circle((0,0),1.75*dx,fill=False,color='#16a793',lw=1.1))
    ax.tick_params(labelsize=7)
    if not row:ax.set_title(field,fontsize=10)
   axs[row,0].set_ylabel(r['id'])
  fig.savefig('analysis/raw_'+labelname+str(start)+'.jpg',dpi=98);plt.close(fig)
if __name__=='__main__':identify('transit');identify('bank')
