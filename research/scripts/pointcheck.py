"""Search individual unflagged returns near the map cross and bank. Also measure acquisition geometry using randomly placed rectangles. No synthetic targets or depth signals are added."""
import numpy as np,pandas as pd,json,sys
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.stats import binned_statistic
from sonar_grid import rotate,lonlat
root=Path('analysis');out=Path('output')
def load():
 pieces=[]
 for k in [177,178,179]:
  with np.load(root/('%04d.npz'%k)) as a:
   x,y=rotate(a['e'],a['nort'])
   angle=np.rint(a['angle']).astype(int);amp=a['cal']
   med=binned_statistic(angle,amp,statistic='median',bins=np.arange(-120.5,121,1))[0]
   pieces.append(pd.DataFrame(dict(x=x,y=y,z=a['depth'],h=a['hor'],v=a['ver'],ping=a['ping'].astype(int)+10000*k,amp=amp,an=amp-med[angle+120],angle=a['angle'],beam=a['beam'])))
 d=pd.concat(pieces,ignore_index=True)
 return d
def support(d):
 rng=np.random.default_rng(3700107);ns=10000
 tree=cKDTree(d[['x','y']].values);p=d.ping.values
 rows=[]
 for zone in ['cross','bank']:
  if zone=='cross':
   a=rng.uniform(0,2*np.pi,ns);r=5000*np.sqrt(rng.random(ns));x=r*np.cos(a);y=r*np.sin(a)
  else:
   x=rng.uniform(7100,11100,ns);y=rng.uniform(-3300,-1200,ns)
  anchors=np.c_[x,y];r0,ids=tree.query(anchors);theta=rng.random(ns)*np.pi;u,v=np.cos(theta),np.sin(theta)
  X=d.x.values;Y=d.y.values;alln=tree.query_ball_point(anchors,45)
  dims=[(10,3),(25,8),(65,12),(65,60)]
  counts=np.zeros((ns,len(dims),2),np.int32)
  for i,neighbors in enumerate(alln):
   if not neighbors:continue
   j=np.array(neighbors);dx,dy=X[j]-x[i],Y[j]-y[i];ax=np.abs(u[i]*dx+v[i]*dy);ay=np.abs(v[i]*dx-u[i]*dy)
   for k,(l,w) in enumerate(dims):
    s=(ax<=.5*l)&(ay<=.5*w);counts[i,k]=s.sum(),np.unique(p[j[s]]).size
  for name,m in [('all',np.ones(ns,bool)),('within_30m_of_a_return',r0<30)]:
   for k,(l,w) in enumerate(dims):
    n,nping=counts[m,k,0],counts[m,k,1]
    rows.append(dict(region=zone,centres=name,length_m=l,width_m=w,n=len(n),no_bottom_centre=int((n==0).sum()),at_least_one=int((n>0).sum()),two_or_more_pings=int((nping>=2).sum()),three_or_more_pings=int((nping>=3).sum()),median_beams=np.median(n),median_pings=np.median(nping),nearest_depth_m=np.median(d.z.values[ids[m]]),nearest_horizontal_error_m=np.median(d.h.values[ids[m]])))
 s=pd.DataFrame(rows);s.to_csv(out/'sonar-sampling.csv',index=False);print(s.iloc[:,:11].to_string(index=False),flush=True)
def narrow(d):
 X=d.x.values;Y=d.y.values;z=d.z.values.astype(float);v=d.v.values;pn=d.ping.values
 A=d.an.values;rho=np.hypot(X,Y);pos=np.c_[X,Y];kd=cKDTree(pos)
 ct=[];records=[]
 for region,sel in [('cross',rho<=5000),('bank',(X>=4500)&(X<=13500)&(Y>=-4000)&(Y<=0)&(rho>5000))]:
  for band,m2,mind,maxd,k,delta in [('shallow',z<600,20,50,320,.85),('deep',z>=600,48,108,232,1.75)]:
   use=sel&m2
   if not use.any():continue
   take=np.flatnonzero(use&(A>=6))
   batch=[];steps=2400
   print(region,band,use.sum(),len(take),flush=True)
   # Uniformly spaced azimuth samples on 2 concentric rings. Nearest measured return within 0.20 radius per sample. Minimum 20 independent beam locations. Fit and refit on robust residuals.
   th=np.tile(np.arange(28)*np.pi/14,2);radii=np.repeat(np.array([mind+(maxd-mind)*.18,mind+(maxd-mind)*.86]),28)
   offsets=radii[:,None]*np.c_[np.cos(th),np.sin(th)]
   for start in range(0,len(take),steps):
    ix=take[start:start+steps];dist,j=kd.query(pos[ix,None,:]+offsets[None,:,:])
    good=dist<radii[None,:]*.22
    D=np.stack([(X[j]-X[ix,None])/maxd,(Y[j]-Y[ix,None])/maxd,np.ones(j.shape)],axis=-1)
    b=z[j]-z[ix,None];norm=A[j]
    def fit(w):
     W=D*w[:,:,None]
     B=np.linalg.solve((W.swapaxes(1,2)@D)+np.eye(3)*1e-7,W.swapaxes(1,2)@b[:,:,None])[:,:,0]
     resid=b-(D@B[:,:,None])[:,:,0]
     mag=1.4826*np.nanmedian(np.where(w,np.abs(resid),np.nan),axis=1)
     return B,resid,mag
    b0,r0,s0=fit(good);keep=good&(np.abs(r0)<np.maximum(2.75*s0[:,None],.25))
    B,rr,bg=fit(keep);ec=A[ix]-np.nanmedian(np.where(good,norm,np.nan),axis=1)
    sortedj=np.sort(np.where(keep,j,-1),axis=1);unique=(np.diff(sortedj,axis=1)>0).sum(axis=1)+(sortedj[:,0]!=-1)
    slope=np.degrees(np.arctan(np.hypot(B[:,0],B[:,1])/maxd))
    limit=np.maximum(np.maximum(delta,3*bg),v[ix]*1.5)
    eligible=(unique>=20)&(keep.sum(axis=1)>=32)&(slope<8)&(ec>=5)
    good2=eligible&(abs(B[:,2])>=limit)
    batch.append(pd.DataFrame(dict(index=ix[good2],region=region,band=band,sign=np.sign(B[good2,2]).astype(int),offset_m=B[good2,2],cutoff_m=limit[good2],bg_scatter=bg[good2],slope=slope[good2],echo_db=ec[good2],bg_samples=unique[good2])))
    ct.append(dict(region=region,band=band,n_use=int(use.sum()) if start==0 else 0,n_bright=len(ix),n_comparable=int(eligible.sum()),n_high=int((good2&(B[:,2]>0)).sum()),n_low=int((good2&(B[:,2]<0)).sum())))
   f=pd.concat(batch,ignore_index=True)
   for sign in (1,-1):
    a=f[f.sign==sign].copy()
    if a.empty:continue
    j=a['index'].to_numpy();u=pos[j];pings=pn[j];kt=cKDTree(u);rad=17 if band=='shallow'else 32
    hood=kt.query_ball_tree(kt,rad)
    n=np.array([len(np.unique(pings[q])) for q in hood])
    order=np.lexsort((-abs(a.offset_m.to_numpy()),-n));centres=[]
    for b in order:
     if n[b]<3:break
     if any(np.linalg.norm(u[b]-w)<rad*2 for w in centres):continue
     centres.append(u[b]);q=a.iloc[hood[b]];t=j[b];lon,lat=lonlat(X[t],Y[t])
     records.append(dict(region=region,band=band,sign=sign,x_m=X[t],y_m=Y[t],lon=lon,lat=lat,num_beams=len(q),pings=n[b],depth_m=z[t],bias_m=q.offset_m.median(),delta_db=q.echo_db.median(),bg_m=q.bg_scatter.median(),slope_deg=q.slope.median(),hor_m=d.h.iloc[t],vert_m=v[t],radius_m=rad,file=int(pn[t]//10000),ping=int(pn[t]%10000),beam=int(d.beam.iloc[t])))
   f.to_csv(root/f'point-{region}-{band}.csv',index=False)
 summary=pd.DataFrame(ct).groupby(['region','band']).sum().reset_index()
 summary.to_csv(out/'unbinned-screen.csv',index=False);print(summary.to_string(index=False))
 tab=pd.DataFrame(records);tab.to_csv(out/'unbinned-groups.csv',index=False);print('groups',len(tab))
 if len(tab):print(tab.groupby(['region','band','sign']).size());print(tab.head(8).round(3).to_string(index=False))
if __name__=='__main__':
 d=load()
 if 'no_sample' not in sys.argv:support(d)
 if 'no_narrow' not in sys.argv:narrow(d)
