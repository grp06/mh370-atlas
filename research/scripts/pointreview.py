from pointcheck import *
from PIL import Image,ImageDraw
from scipy.optimize import least_squares
from review_sheets import font,package
from scipy.ndimage import gaussian_filter as gf
from matplotlib import colormaps
from math import *
def review():
 d=load()
 df=pd.read_csv(out/'unbinned-groups.csv')
 df['id']=[f'U{i:02d}'for i in range(1,len(df)+1)]
 df.to_csv(out/'unbinned-groups.csv',index=False)
 t=cKDTree(d[['x','y']]);z=d.z.values
 images=[];rpt=[];cores={}
 for r in df.itertuples():
  isbank=r.band=='shallow'
  span=130 if isbank else 400
  u=t.query_ball_point([r.x_m,r.y_m],span*1.43)
  a=d.iloc[u].copy();a.x-=r.x_m;a.y-=r.y_m
  x,y=a.x.values,a.y.values
  rad=np.hypot(x,y);X=np.c_[x,y,np.ones(len(a))]
  ring=(rad>=.24*span)&(rad<=.54*span)
  z=a.z.values;ini=np.linalg.lstsq(X[ring],z[ring],rcond=None)[0]
  beta=least_squares(lambda b:X[ring]@b-z[ring],ini,loss='soft_l1',f_scale=.6).x
  a['resid']=X@beta-z;res=a.resid.values;tight=(rad<r.radius_m)
  at0=(rad<r.radius_m*.5)
  bg=1.4826*np.median(abs(res[ring]-np.median(res[ring])))
  dh=np.median(res[tight]);d0=np.median(res[at0])
  e=a.an.values;Q=np.median(e[tight])-np.median(e[ring]);dq=np.median(e[at0])-np.median(e[ring])
  # Points identified by the thresholding pass are a subset of those actually seen in the area.
  rpt.append(dict(id=r.id,sign=r.sign,n_all_core=int(tight.sum()),pings_all_core=int(a.ping[tight].nunique()),n_inner=int(at0.sum()),inner_height_m=d0,core_height_m=dh,annulus_spread_m=bg,delta_inner_db=dq,delta_core_db=Q,slope_deg=np.degrees(np.arctan(np.hypot(*beta[:2]))),beyond_core_max_m=np.percentile(res[ring],99),beyond_core_min_m=np.percentile(res[ring],1)))
  plot=Image.new('RGB',(3*191,190),'#153044')
  for k,(side,fld,lim,clr)in enumerate([(span,res,max(abs(r.bias_m),np.percentile(np.abs(res),80)),'RdBu_r'),(span*.26,res,max(1,abs(r.bias_m)),'RdBu_r'),(span*.26,e,12,'magma')]):
   n=190;inside=(abs(x)<side)&(abs(y)<side)
   xx=np.minimum(n-1,((x[inside]+side)*n/(side*2)).astype(int));yy=np.minimum(n-1,((side-y[inside])*n/(side*2)).astype(int))
   pos=yy*n+xx
   num=np.bincount(pos,minlength=n*n).reshape(n,n);v=np.bincount(pos,weights=fld[inside],minlength=n*n).reshape(n,n)
   sig=1.05 if k==0 else 1.8
   weights=gf(num.astype(float),sig);data=gf(v,sig)/np.maximum(1e-10,weights)
   arr=colormaps[clr](np.clip((data+lim)/(2*lim),0,1),bytes=True)[:,:,:3].copy()
   arr[weights<.01]=[100,119,129];im=Image.fromarray(arr)
   draw=ImageDraw.Draw(im);c=95;r0=int(r.radius_m*95/side)
   draw.ellipse([c-r0,c-r0,c+r0,c+r0],outline='#112632',width=2);draw.ellipse([c-r0,c-r0,c+r0,c+r0],outline='white',width=1)
   plot.paste(im,(191*k,0))
  images.append((plot,f'{r.id}   {r.region}  {"high" if r.sign>0 else "low"}   {r.depth_m:,.0f} m   all core {dh:+.1f} m  /  {Q:+.1f} dB    {r.num_beams} of {tight.sum()} beams selected'))
  if r.id in ('U01','U02','U06','U07') or (r.sign>0 and Q>2.5):
   cores[r.id]=a[['x','y','ping','beam','z','amp','an','resid','h','v','angle']].to_numpy()
 package(images,575,214,2,6,'unbinned')
 np.savez_compressed(root/'unbinned-samples.npz',**cores)
 s=pd.DataFrame(rpt);s.to_csv(out/'unbinned-context.csv',index=False)
 print(s[s.sign>0].sort_values('delta_core_db',ascending=False).head(8).round(2).to_string(index=False))
if __name__=='__main__':review()
