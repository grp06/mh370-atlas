"""Operational triage only. An unknown target need not stand proud, return a bright echo or have survived cleaning."""
from sonar_view import *
from scipy.ndimage import maximum_filter, minimum_filter
import pandas as pd
def screen(label):
 g=dict(np.load('analysis/'+label+'.npz'))
 d=g['dep'];a=g['norm'];n=g['pings'];x,y,ext=img(g);dx=g['dx'].item()
 # local heights use observed cells only; blur divided by coverage, never search unmeasured fill.
 small=blur(d,.8);big=blur(d,3.5)
 rel=big-small
 visible=np.isfinite(d)
 coverage=gf(visible.astype('f'),3.5)
 eligible=visible&(coverage>.82)&(gf((n>=1).astype('f'),1.2)>.70)
 threshold=1.0 if label=='bank' else 2.
 def triage(sign):
  r=rel*sign
  cand=eligible&(r>=threshold)&(maximum_filter(np.nan_to_num(r,nan=-1000),size=5)==r)
  iy,ix=np.where(cand)
  print(label,sign,'maxima',len(ix),flush=True)
  rr=[]
  offs=np.arange(-8,9)
  X,Y=np.meshgrid(offs,offs);D=np.hypot(X,Y);A=np.arctan2(Y,X)
  ann=(D>=4)&(D<=7.5); core=D<=1.6; shoulder=(D>1.6)&(D<4)
  for i,j in zip(iy,ix):
   if i<8 or i+8>=len(y)or j<8 or j+8>=len(x):continue
   sl=np.s_[i-8:i+9,j-8:j+9]
   z=d[sl];echo=a[sl];on=ann&np.isfinite(z)
   if on.sum()<.7*ann.sum():continue
   M=np.column_stack([X[on],Y[on],np.ones(on.sum())])
   beta=np.linalg.lstsq(M,z[on],rcond=None)[0]
   anomaly=sign*(beta[0]*X+beta[1]*Y+beta[2]-z)
   slope=np.degrees(np.arctan(np.hypot(*beta[:2])/dx))
   noise=1.4826*np.nanmedian(abs(anomaly[on]-np.nanmedian(anomaly[on])))
   rise=np.nanmedian(anomaly[core]); pk=anomaly[8,8];dif=np.nanmedian(echo[core])-np.nanmedian(echo[on])
   peaks=np.nanpercentile(anomaly[on],95)
   floor=max(noise,.35 if label=='bank' else .9)
   # Keep BOTH interleaved sequences represented, one is not independent verification of the other.
   h=[]
   for key in ['d0','d1']:
    v=(sign*(beta[0]*X+beta[1]*Y+beta[2]-g[key][sl]))[core]
    h.append(float(np.nanmedian(v)) if np.isfinite(v).any() else np.nan)
   q=np.mean(np.isfinite(z[core]))
   if not np.isfinite(h).all() or q<.55:continue
   score=min(h)/floor
   lon,lat=lonlat(x[j],y[i])
   rr.append(dict(sign=sign,row=i,col=j,x_m=x[j],y_m=y[i],lon=lon,lat=lat,depth_m=d[i,j],mean_horiz_error_m=np.nanmean(g['hor'][sl][core]),slope_deg=slope,background_mad_m=noise,peak_m=pk,core_m=rise,core_even_m=h[0],core_odd_m=h[1],shoulder_m=np.nanmedian(anomaly[shoulder]),annulus95_m=peaks,echo_change_db=dif,score=score))
  return pd.DataFrame(rr)
 for sign,key in [(1,'high'),(-1,'low')]:
  df=triage(sign)
  if not len(df): print('no candidate');continue
  df['flat']=df.slope_deg<=6
  df['shape']=(df.core_m>=threshold)&(df.core_m>=df.annulus95_m)&(df.score>=3)&(df.flat)&(df.shoulder_m<df.core_m*.55)
  df['echo']=df.echo_change_db>=4
  df['both']=df['shape']&df['echo']
  df=df.sort_values(['both','shape','score'],ascending=False)
  df.to_csv('analysis/'+label+'_'+key+'.csv',index=False,float_format='%.6f')
  print(label,key,'area eligible',eligible.sum()*dx*dx*1e-6,'n',len(df),'flat',df.flat.sum(),'shape',df['shape'].sum(),'echo+shape',df.both.sum(),flush=True)
  print(df[['lon','lat','depth_m','slope_deg','core_m','shoulder_m','echo_change_db','score','shape','both']].head(7).round(3).to_string(index=False),flush=True)
if __name__=='__main__':
 for k in ['transit','bank']:screen(k)
