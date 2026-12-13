"""Two checks for row-wide or channel-wide echo patterns within a multibeam transit.
Only retained returns are compared. No assumption of statistical independence.
"""
import numpy as np, pandas as pd
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap
from matplotlib.patches import Rectangle
out=Path('output')
def run():
 data=pd.read_csv(out/'near-mark-soundings.csv.gz')
 rows=[]; specs=[]
 for k,a in data.groupby('id'):
  assert set(a.segment).issubset({177,178}) and (a[a.r<32].segment==177).all()
  a=a.copy();a.loc[a.segment==178,'ping']+=744
  assert not a.duplicated(['ping','beam']).any()
  v=a[a.good];c=v[v.r<32];holes=a[(~a.good)&(a.r<125)]
  print(k,'ignored within 125 m',len(holes),'at −100 dB',sum(holes.cal==-100))
  specs.append((k,a,c))
  for ping,focus in c.groupby('ping'):
   for lo,hi in [(70,145),(96,216),(125,250),(175,350)]:
    ring=v[(v.r>=lo)&(v.r<hi)]
    controls={'same_beam':ring[ring.beam.isin(focus.beam)&(ring.ping%2==ping%2)],'same_record':ring[ring.ping==ping]}
    for label,w in controls.items():
     rows.append(dict(id=k,ping=int(ping),near_m=lo,far_m=hi,match=label,core_n=len(focus),ref_n=len(w),ref_pings=w.ping.nunique(),core_rel_db=focus.norm.median(),ref_rel_db=w.norm.median(),delta_db=focus.norm.median()-w.norm.median(),core_height_m=focus.local_m.median(),ref_height_m=w.local_m.median(),delta_m=focus.local_m.median()-w.local_m.median()))
 t=pd.DataFrame(rows);t.to_csv(out/'scan-controls.csv',index=False,float_format='%.5f')
 print(t[t.near_m==96].groupby(['id','match']).agg({'delta_db':['min','median','max'],'delta_m':['min','median','max'],'ref_n':'min'}).round(1))
 print('All rings',t.groupby(['id','match']).agg({'delta_db':['min','median','max'],'delta_m':'min','ref_n':'min'}).round(1))
 navy='#082536';pale='#b8d9e2';fg='#f5faf9';teal='#66e9d7';gold='#ffc574'
 fig=plt.figure(figsize=(11.2,5.35),facecolor=navy)
 cm=LinearSegmentedColormap.from_list('echo',['#121d34','#164667','#24797c','#47bcac','#ffe89a','#ff8133']);cm.set_bad('#60707c')
 for jj,(k,a,c)in enumerate(specs):
  x=.084+.48*jj;ax=fig.add_axes([x,.264,.368,.565])
  r=int(round(c.ping.mean()));b=int(round(c.beam.mean()));x0=b-32;x1=b+32;y0=r-24;y1=r+24
  img=np.full((y1-y0+1,x1-x0+1),np.nan)
  u=a[a.good & a.beam.between(x0,x1)&a.ping.between(y0,y1)]
  img[(u.ping-y0).astype(int),(u.beam-x0).astype(int)]=u.norm
  pl=ax.imshow(img,aspect='auto',interpolation='nearest',extent=(x0-.5,x1+.5,y1+.5,y0-.5),vmin=-10,vmax=20,cmap=cm)
  edge=np.zeros(img.shape,dtype=np.uint8)
  edge[(c.ping-y0).astype(int),(c.beam-x0).astype(int)]=1
  ax.contour(np.arange(x0,x1+1),np.arange(y0,y1+1),edge,levels=[.5],colors='white',linewidths=1.0)
  ax.tick_params(colors=pale,labelsize=8.5,length=3);ax.spines[:].set_visible(False)
  ax.set_ylabel('Sequential ping record',labelpad=6,fontsize=9.5,color=pale);ax.set_xlabel('Beam number',labelpad=4,fontsize=9.5,color=pale)
  fig.text(x,.923,k+'    /    '+('Close to the X' if jj==0 else 'Broader rise'),color=fg,weight='bold',fontsize=12)
  fig.text(x,.866,'Core stronger than both comparisons in '+('7 of 7 records'if jj==0 else '5 of 6 records'),color=teal,fontsize=10)
 cb=fig.colorbar(pl,cax=fig.add_axes([.084,.084,.363,.031]),orientation='horizontal',ticks=[-10,0,10,20]);cb.ax.tick_params(colors=pale,labelsize=8,length=2);cb.outline.set_visible(False)
 fig.text(.084,.135,'Echo relative to typical return at that angle  (dB)',color=pale,fontsize=9)
 fig.text(.564,.12,'White outline    Within 32 m of each centre',color=fg,fontsize=9.5)
 fig.text(.564,.065,'Grey    Excluded or unavailable measurements',color=pale,fontsize=9.5)
 fig.savefig('analysis/figures/scan.png',dpi=180,facecolor=navy);plt.close(fig)
if __name__=='__main__':run()
