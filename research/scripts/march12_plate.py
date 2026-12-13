"""Context images from actual NASA GIBS Terra and Aqua displays, with the 05:05 UTC model positions fixed."""
from march12 import *
from gibs_review import cloud
from atlas_maps import plt,pat,txt,navy,salt,cyan,gold,blueline,violet,navy2,Rectangle
from shapely.geometry import Polygon
from matplotlib.lines import Line2D
def drawcheck():
 d=pd.read_csv(out/'spot5-nasa-samples.csv')
 for ix,r in d[d.platform.str.endswith('CF')].iterrows():
  a=cloud(gibs()[r.platform]['path']);i=int(r['row']);j=int(r['col'])
  d.loc[ix,'cloud_fraction_pct']=a[i,j];d.loc[ix,'nearby_3x3_mean_pct']=np.nanmean(a[i-1:i+2,j-1:j+2])
 d.to_csv(out/'spot5-nasa-samples.csv',index=False)
 images=gibs();p=points();fig=plt.figure(figsize=(12.0,5.6),facecolor=navy)
 track=pd.read_csv(out/'spot5-catalogue.csv');m=track[track.GlobCurrent_hits>0].iloc[0]
 box=sh.from_wkt(m.polygon);q=np.array(box.exterior.coords)
 for k,(prefix,label,clock)in enumerate([('terra','Terra','05:50–05:55 UTC'),('aqua','Aqua','08:45–08:50 UTC')]):
  x=.026+k*.49;b=.143
  ax=fig.add_axes([x,b,.458,.688]);ax.set_facecolor(navy2)
  rec=images[prefix];l,s,r,t=rec['box'];im=Image.open(rec['path']).convert('RGB')
  ax.imshow(im,extent=[l,r,s,t],interpolation='nearest',aspect='auto')
  poly=box.intersection(sh.box(72.36,-7.927,73.03,-7.455))
  ax.plot(*q.T,color=gold,lw=1.55,linestyle=(0,(4,3)))
  ax.set_xlim(72.36,73.03);ax.set_ylim(-7.927,-7.455);ax.set_xticks([]);ax.set_yticks([]);ax.spines[:].set_visible(False)
  fig.text(x,.907,label+'  ·  12 March',fontproperties=pat(14,1),color=salt)
  fig.text(x+.455,.907,clock,fontproperties=pat(11),color=blueline,ha='right')
  for j,(name,col)in enumerate([('GlobCurrent',violet),('GLORYS',cyan)]):
   u,v=p[name]
   code=int(d[(d.platform==prefix+'CF')&(d.model==name)].cloud_fraction_pct.iloc[0])
   for c1,z in [(navy,4.4),(col,2.15)]:
    ax.scatter(u,v,marker='o',s=191,lw=z,edgecolors=c1,facecolors='none',zorder=6)
   off=.041 if name=='GLORYS'else -.044
   txt(ax,u,v+off,name,col,10.5,ha='center',b=1)
   fig.text(x+j*.242,.081,name+'   '+str(code)+'% cloud',fontproperties=pat(10.6,1),color=col)
  ax.add_patch(Rectangle((72.387,-7.898),.126,.055,fc=navy,alpha=.9,zorder=10))
  ax.plot([72.405,72.4955],[-7.863,-7.863],lw=2.4,color=salt,zorder=11)
  txt(ax,72.45,-7.881,'10 km',salt,9,ha='center',b=1,stroke=False)
  txt(ax,72.976,-7.879,'N ↑',salt,10,ha='center',b=1)
 fig.text(.026,.022,'Fixed positions at 05:05 UTC',color=blueline,fontproperties=pat(9.65))
 fig.add_artist(Line2D([.397,.432],[.031,.031],transform=fig.transFigure,color=gold,ls=(0,(4,3)),lw=1.5))
 fig.text(.444,.022,'Edge of one SPOT 5 footprint',color=gold,fontproperties=pat(9.65))
 fig.text(.973,.022,'MODIS true colour',ha='right',color=blueline,fontproperties=pat(9.65))
 fig.savefig('analysis/figures/march12.png',dpi=150,facecolor=navy);plt.close(fig)
if __name__=='__main__':drawcheck()
