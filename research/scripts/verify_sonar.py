from sonar_view import *
from pathlib import Path
import pandas as pd
def make(label,displays):
 g=dict(np.load('analysis/'+label+'.npz'));d=g['dep'];a=g['norm'];n=g['pings'];x,y,ext=img(g);dx=int(g['dx'])
 b=pd.read_csv('analysis/'+label+'_high.csv')
 b=b[b.both] if label=='transit' else b[b['shape']]
 b=b.copy();b['anchor_km']=np.hypot(b.x_m,b.y_m)/1000
 b.to_csv('output/'+label+'-review.csv',index=False)
 bs=blur(d,4)-blur(d,.75)
 for start,end in displays:
  sub=b.iloc[start:end]
  fig,axes=plt.subplots(len(sub),4,figsize=(12,2.49*len(sub)),squeeze=False,layout='constrained')
  for k,(_,r) in enumerate(sub.iterrows()):
   i,j=int(r.row),int(r.col);s=24;rr=np.s_[i-s:i+s+1,j-s:j+s+1];coverage=np.isfinite(d[rr])
   central=bs[rr]
   gx,gy=np.gradient(blur(d[rr],.95));sh=(gy+.6*gx)/dx
   for v,(z,lo,hi,cm) in enumerate([(sh,-.26,.26,'gray'),(central,-max(2,r.core_m),max(2,r.core_m),'RdBu_r'),(a[rr],-12,12,'magma'),(n[rr],1,4,'cividis')]):
    ax=axes[k,v]
    ax.imshow(np.where(coverage,z,np.nan),vmin=lo,vmax=hi,cmap=cm,origin='lower',interpolation='nearest');ax.set_facecolor('#e6eaf0')
    ax.set_xticks([]);ax.set_yticks([]);ax.add_patch(plt.Circle((s,s),3.,fill=False,color='#00dfbf',lw=1))
    if not k:ax.set_title(['Shaded slope','Local height','Relative echo','Ping count'][v],fontsize=11)
    if not v:ax.set_ylabel(f'{start+k+1:02d}   {r.lon:.3f}°E\n{r.lat:.3f}°N\n{r.depth_m:.0f} m',fontsize=9,rotation=0,ha='right',va='center')
  fig.savefig('analysis/check_'+label+str(start)+'.jpg',dpi=102)
  plt.close(fig)
if __name__=='__main__':make('transit',[(0,6),(6,11)]);make('bank',[(0,1)])
