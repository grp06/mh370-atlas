"""Render the measured repeat imagery alongside the five model pairs that first approach the same reef."""
from colvo_shadows import *
from atlas_maps import plt,navy,navy2,salt,cyan,gold,blueline,violet,txt,pat,folder,Rectangle
from matplotlib import patheffects as pe
names=['18 February','6 March','22 March','7 April','23 April']
def plate():
 paths=np.load('analysis/proximity.npz')
 v=pd.read_csv(out/'trough-reef-passes.csv');s=v[v.colvocoresses];pair=sorted(set(s[s.model=='GlobCurrent'].trial)&set(s[s.model=='GLORYS'].trial))
 assert pair==[1529,1530,1650,1651,1892]
 fig=plt.figure(figsize=(12,7.31),facecolor=navy)
 axes=[]
 for i in range(6):
  l=.018+i%3*.3265;b=.526 if i<3 else .037
  ax=fig.add_axes([l,b,.312,.395],facecolor=navy2)
  ax.set_xticks([]);ax.set_yticks([]);ax.spines[:].set_visible(False)
  fig.text(l,b+.417,('Modelled approaches'if i==0 else names[i-1]),fontproperties=pat(12.0,1),color=salt)
  if i:fig.text(l+.312,b+.417,mtl(ds0[i-1])['SCENE_CENTER_TIME'][:5]+' UTC',fontproperties=pat(9.5),color=blueline,ha='right')
  axes.append(ax)
 ax=axes[0];extent=(72.49,73.235,-5.154,-4.58)
 ax.set_xlim(extent[:2]);ax.set_ylim(extent[2:]);ax.set_aspect('equal',adjustable='box')
 for x in [72.5,72.75,73,73.2]:ax.axvline(x,color='#1f4356',lw=.8)
 for y in [-4.6,-4.8,-5.0]:ax.axhline(y,color='#1f4356',lw=.8)
 for polygon in polygons():
  if polygon.intersects(sh.box(72.49,-5.154,73.235,-4.58)):
   a=np.array(polygon.exterior.coords);ax.fill(*a.T,color=blueline,zorder=2)

 ax.axvspan(73,73.235,color=gold,alpha=.085)
 ax.axvline(73,color=gold,lw=1,ls=':')
 for k,col in [('GLORYS',cyan),('GlobCurrent',violet)]:
  for n in pair:
   row=v[(v.model==k)&(v.trial==n)].iloc[0];x,y=paths[k][:int(round(row.day_end*4))+1,:,n].T
   ax.plot(x,y,lw=1.2,c=col);ax.scatter(x[-1],y[-1],s=13,facecolor=col,zorder=4)
   ax.scatter(x[0],y[0],s=26,edgecolor=navy,facecolor=gold,zorder=5)
 txt(ax,73.115,-4.684,'Trough',gold,10,'center',b=1)
 txt(ax,72.604,-4.737,'Reef',salt,9.8,'center',b=1)
 ax.plot([72.56,72.65],[-5.043,-5.043],color=salt,lw=2)
 txt(ax,72.604,-5.093,'10 km',salt,8.7,'center')
 txt(ax,72.80,-5.037,'GLORYS',cyan,9.3,b=1)
 txt(ax,72.80,-5.101,'GlobCurrent',violet,9.3,b=1)
 # A shared source rectangle in UTM 42, north up. Display three real OLI bands using one rule per scene.
 ref=get('20140322','B3');halfwidth=277;halfheight=214
 u,v0=Transformer.from_crs(4326,ref[2],always_xy=True).transform(72.636,-4.886)
 i0,j0=map(round,(~ref[1])*(u,v0))
 i0=max(halfwidth,min(i0,ref[0].shape[1]-halfwidth));j0=max(halfheight,min(j0,ref[0].shape[0]-halfheight))
 inv=Transformer.from_crs(ref[2],4326,always_xy=True)
 Q=[inv.transform(*(ref[1]*(i0+dx*halfwidth,j0+dy*halfheight)))for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1),(-1,-1)]]
 axes[0].plot(*np.array(Q).T,lw=1.05,color=salt,ls=(0,(3,2)),zorder=3)
 for i,day in enumerate(ds0):
  ax=axes[i+1]
  coloured=rgb(day,ref)
  a=coloured[j0-halfheight:j0+halfheight,i0-halfwidth:i0+halfwidth]
  assert a.shape==(428,554,3)
  ax.imshow(a,interpolation='lanczos')
  ax.add_patch(Rectangle((10,369),107,46,fc=navy,ec='none',alpha=.85))
  ax.plot([30,30+2000/30],[387,387],color=salt,lw=2)
  txt(ax,63.33,403,'2 km',salt,8.7,'center',b=1,stroke=False)
  ax.set_xlim(-.5,553.5);ax.set_ylim(427.5,-.5)
 fig.savefig(folder/'colvo.png',dpi=165,facecolor=navy);plt.close(fig)
if __name__=='__main__':plate()
