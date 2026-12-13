"""Detailed quality checks for the two positive unbinned groups within five km of the early map mark."""
from wide_survey import *
from scipy.optimize import least_squares
from scipy.ndimage import gaussian_filter as gf,label
from scipy.spatial.distance import pdist
import json
def contrast():
 a=pd.read_csv('analysis/wide-both.csv');a=a[a.sign>0].copy();a['threshold_close']=(a.core_m>=2)&(a.slope_deg<=6)&(a.score>=2)&(a.shoulder_m<.55*a.core_m)&(a.echo_change_db>=12)
 a.loc[a.threshold_close,['lon','lat','depth_m','core_m','score','echo_change_db','slope_deg','r_from_cross_km']].to_csv('output/bright-comparisons.csv',index=False)
 print(a.loc[a.threshold_close,['lon','lat','depth_m','core_m','score','echo_change_db','slope_deg','r_from_cross_km']].round(3).to_string(index=False))
def detail():
 targets=pd.read_csv('output/unbinned-groups.csv').iloc[:2]
 points=[]
 for segment in (177,178):
  f=next(base.glob(f'{segment:04d}_*.gsf.mb121.gz'));a=readbeams(f)
  bearing=a['heading'].astype(float)+np.degrees(np.arctan2(a['across'].astype(float),a['along']))
  lon,lat,_=G.fwd(a['lon'],a['lat'],bearing,np.hypot(a['across'],a['along']))
  mx,my=marks['cross'];az,_,dist=G.inv(np.full(len(a),mx),np.full(len(a),my),lon,lat)
  x,y=rotate(dist*np.sin(np.radians(az)),dist*np.cos(np.radians(az)))
  ok=((a['pingflag'].astype(int)&1)==0)&((a['beamflag'].astype(int)&1)==0)&(a['depth']>0)
  angle=np.rint(a['angle']).astype(int);amp=a['cal']
  median=binned_statistic(angle[ok],amp[ok],statistic='median',bins=np.arange(-120.5,121,1))[0]
  norm=amp-median[np.clip(angle+120,0,len(median)-1)]
  for r in targets.itertuples():
   mask=(abs(x-r.x_m)<1000)&(abs(y-r.y_m)<1000)
   q=pd.DataFrame({k:a[k][mask]for k in ('ts','ping','beam','pingflag','beamflag','depth','angle','cal','hor','ver','travel','sector','quality')})
   q['id']=r.id;q['segment']=segment;q['x']=x[mask]-r.x_m;q['y']=y[mask]-r.y_m;q['good']=ok[mask];q['norm']=norm[mask];q['r']=np.hypot(q.x,q.y)
   points.append(q)
 detail=pd.concat(points,ignore_index=True)
 rows=[];pings=[];ret=[]
 for id,q in detail.groupby('id'):
  x,y,z=q.x.values,q.y.values,q.depth.values;u=np.c_[x,y,np.ones(len(x))]
  for inner,outer in [(46,90),(70,145),(96,216),(100,187.5),(125,250),(175,350)]:
   bg=((q.r>=inner)&(q.r<outer)&q.good).values
   b=least_squares(lambda b:u[bg]@b-z[bg],np.linalg.lstsq(u[bg],z[bg],rcond=None)[0],loss='soft_l1',f_scale=1.).x
   residual=u@b-z;core=((q.r<32)&q.good).values
   same=bg&(abs(q.angle.values-q.angle[core].median())<1.5)
   h0=np.median(residual[core]);spread=1.4826*np.median(abs(residual[bg]-np.median(residual[bg])));diff=q.cal[core].median()-q.cal[same].median()
   diag=[]
   for threshold in (.5,.75):
    sel=q.good.values&(abs(x)<300)&(abs(y)<300)&(residual>=threshold*h0)
    loc=np.c_[x[sel],y[sel]];tree=cKDTree(loc)
    from scipy.sparse.csgraph import connected_components
    m=tree.sparse_distance_matrix(tree,25.,output_type='coo_matrix');ng,l=connected_components(m,directed=False)
    j=np.argmin(np.linalg.norm(loc,axis=1));a=loc[l==l[j]];W=np.linalg.eigh(np.cov(a.T))[1]
    diag.extend([len(a),max(pdist(a),default=0),*np.ptp(a@W,axis=0)])
   rows.append(dict(id=id,inner_m=inner,outer_m=outer,n_core=core.sum(),flagged_within32=int((~q.good&(q.r<32)).sum()),rejected_within125=int((~q.good&(q.r<125)).sum()),n_pings=q.ping[core].nunique(),span_s=np.ptp(q.ts[core]),median_depth_m=q.depth[core].median(),median_height_m=h0,scatter_m=spread,delta_db_same_angle=diff,angle_median=q.angle[core].median(),horizontal_m=q.hor[core].median(),vertical_m=q.ver[core].median(),n50=diag[0],diameter50_m=diag[1],short50_m=diag[2],long50_m=diag[3],n75=diag[4],diameter75_m=diag[5],short75_m=diag[6],long75_m=diag[7]))
   if inner!=96:continue
   q=q.copy();q['local_m']=residual
   for (f,k),g in q[core].groupby(['segment','ping']):
    pings.append(dict(id=id,segment=f,ping=int(k),time_utc=str(pd.to_datetime(g.ts.iloc[0],unit='s',utc=True)),n=len(g),beam_min=int(g.beam.min()),beam_max=int(g.beam.max()),x_m=g.x.median(),y_m=g.y.median(),median_height_m=g.local_m.median(),median_echo_db=g.cal.median(),median_angle_corrected_db=g.norm.median(),median_horiz_error_m=g.hor.median()))
   ret.append(q[(abs(q.x)<=450)&(abs(q.y)<=450)].copy())
   print(id,'censored10%',q[~q.good&(q.r<250)].groupby(['pingflag','beamflag']).size().to_dict())
 q=pd.concat(ret);q.to_csv('output/near-mark-soundings.csv.gz',index=False,float_format='%.7f',compression='gzip')
 pd.DataFrame(pings).to_csv('output/near-mark-pings.csv',index=False)
 s=pd.DataFrame(rows);s.to_csv('output/near-mark-sensitivity.csv',index=False)
 print(s.iloc[:,[0,1,2,4,5,6,7,8,9,10,11,12,13,16,17,18,20,21,22]].round(1).to_string(index=False))
if __name__=='__main__':contrast();detail()
