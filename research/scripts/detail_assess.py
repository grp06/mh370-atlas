from wide_survey import *
from wide_review import tilebounds
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter,label
from scipy.spatial.distance import pdist
import pandas as pd
def review():
 bnd=tilebounds()
 q=pd.read_csv('output/sonar-visual-review.csv').rename(columns={'x_m':'x','y_m':'y'})
 q=q[q.sign>0][['x','y','id','lon','lat']]
 f=pd.read_csv('output/flagged-context.csv')
 f=f[(f.other_ignored_points_nearby<=25)&(f.slope_deg<=6) | f.id.isin(['F064','F116','F092'])][['x','y','id','lon','lat']]
 targets=pd.concat([q,f],ignore_index=True)
 sources=sequence();z=[]
 for name in sources:
  n=name[:4];l,r=bnd[p/(n+'.npz')]
  want=targets[(targets.x>l*25-420)&(targets.x<r*25+420)]
  if not len(want):continue
  cache=p/(n+'.detail.csv.gz')
  if cache.exists():z.append(pd.read_csv(cache));continue
  loc=acquire(name);a=readbeams(loc)
  bearing=a['heading'].astype(float)+np.degrees(np.arctan2(a['across'].astype(float),a['along']))
  lon,lat,_=G.fwd(a['lon'],a['lat'],bearing,np.hypot(a['across'],a['along']))
  mx,my=marks['cross'];az,_,dist=G.inv(np.full(len(a),mx),np.full(len(a),my),lon,lat)
  x,y=rotate(dist*np.sin(np.radians(az)),dist*np.cos(np.radians(az)))
  data=[]
  for t in want.itertuples():
   xx=x-t.x;yy=y-t.y;m=(abs(xx)<350)&(abs(yy)<350)
   if not m.any():continue
   s=pd.DataFrame({k:a[k][m]for k in ['ts','ping','beam','beamflag','angle','depth','cal','hor','ver','across']});s['file']=int(n);s['x']=xx[m];s['y']=yy[m];s['id']=t.id
   data.append(s)
  if loc.parent==p:loc.unlink()
  if not data:continue
  merged=pd.concat(data,ignore_index=True);merged.to_csv(cache,index=False,compression='gzip');z.append(merged)
  print(n,len(merged),flush=True)
 allrows=pd.concat(z,ignore_index=True);out=[];pointsets={}
 for pt in targets.itertuples():
  g=allrows[allrows.id==pt.id].copy()
  rr=np.hypot(g.x,g.y);D=np.c_[g.x,g.y,np.ones(len(g))];z=g.depth.values
  ring=((rr>100)&(rr<187.5)&(g.beamflag==0)).to_numpy()
  if ring.sum()<30:continue
  b=least_squares(lambda m:D[ring]@m-z[ring],np.linalg.lstsq(D[ring],z[ring],rcond=None)[0],loss='soft_l1',f_scale=1.).x
  g['resid']=D@b-z
  ok=g.beamflag==0; core=g[ok&(rr<43.75)];ignored=g[(~ok)&(rr<45)&(g.cal>-75)];bg=g[ring]
  med=float(core.resid.median())
  if pt.id.startswith('W'):
   cells=np.zeros((28,28),'f');cnt=np.zeros_like(cells)
   ij=((D[ok,:2]+350)/25).astype(int);np.add.at(cells,(ij[:,1],ij[:,0]),g.resid[ok].to_numpy());np.add.at(cnt,(ij[:,1],ij[:,0]),1)
   dep=cells/np.maximum(cnt,1);w=gaussian_filter((cnt>0).astype(float),.75)
   sm=gaussian_filter(np.where(cnt>0,dep,0),.75)/np.maximum(w,.01)
   lab,num=label((sm>med*.5)&(cnt>0),np.ones((3,3)))
   ids=np.unique(lab[12:16,12:16]);ids=ids[ids>0];width=0;edge=False
   if len(ids):
    key=max(ids,key=lambda i:(lab==i).sum());coords=np.argwhere(lab==key);width=(max(pdist(coords),default=0)+1)*25;edge=bool((coords==0).any()or(coords==27).any())
  else:width=None;edge=None
  fd=core.groupby(['file','ping']).median(numeric_only=True)
  band=bg[abs(bg.angle-core.angle.median())<=1.25]
  out.append(dict(id=pt.id,lon=pt.lon,lat=pt.lat,file=','.join(str(i) for i in g.file.unique()),pings=len(fd),span_s=core.ts.max()-core.ts.min(),n_accepted=len(core),median_rise_m=med,n_flagged_signal=len(ignored),flagged_median_rise_m=ignored.resid.median(),bg_sigma_m=1.4826*np.nanmedian(abs(bg.resid-bg.resid.median())),horiz_m=core.hor.median(),vert_m=core.ver.median(),depth_m=core.depth.median(),connected_span_m=width,touches_edge=edge,delta_amplitude_db=core.cal.median()-bg.cal.median(),delta_vs_same_angle_db=core.cal.median()-band.cal.median(),angle_deg=core.angle.median(),sloping=np.degrees(np.arctan(np.hypot(*b[:2])))))
  pointsets[pt.id]=g[['x','y','ts','ping','beam','depth','cal','resid','beamflag','angle','hor','ver']].to_numpy()
 pd.DataFrame(out).to_csv('output/review-ping-support.csv',index=False)
 np.savez_compressed('analysis/detail_points.npz',**pointsets)
 a=pd.DataFrame(out);print(a[a.id.str.startswith('W')][['id','pings','connected_span_m','median_rise_m','delta_vs_same_angle_db','n_flagged_signal','angle_deg']].round(1).to_string(index=False))
if __name__=='__main__':review()
