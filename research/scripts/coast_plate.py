"""First approaches in matched current models, displayed in release space."""
from atlas_maps import *
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import FancyBboxPatch
import shapely as sh
def agreement():
 df=pd.read_csv('output/offshore-first-passes.csv');info=pd.read_csv('analysis/seeds.csv').iloc[:1936].reset_index(names='trial')
 rows=[]
 for kind in ['islands','corals']:
  for radius in [5,10,25]:
   q=df[(df.features==kind)&(df.threshold_km==radius)]
   s=q.pivot(index='trial',columns='model',values='group').reindex(columns=['GLORYS','GlobCurrent'])
   joined=info.join(s,on='trial');joined['agreed_group']=joined.GLORYS.where(joined.GLORYS==joined.GlobCurrent)
   for reg,t in joined.groupby('region'):
    for group in set(t.GLORYS.dropna())|set(t.GlobCurrent.dropna()):
     a=t.GLORYS==group;b=t.GlobCurrent==group
     rows.append(dict(region=reg,threshold_km=radius,features=kind,first_group=group,n_releases=len(t),glorys_only=sum(a&~b),globcurrent_only=sum(b&~a),both_same_release=sum(a&b),neither_this_group=sum(~(a|b))))
   if kind=='islands'and radius==10:joined.to_csv('output/offshore-paired.csv',index=False)
 pd.DataFrame(rows).sort_values(['features','threshold_km','region','first_group']).to_csv('output/offshore-agreement.csv',index=False)
def charts():
 info=pd.read_csv('output/offshore-paired.csv');mask=info.region=='arrow';a=info[mask]
 traces=np.load('analysis/proximity.npz');hit=pd.read_csv('output/offshore-first-passes.csv')
 d=hit[(hit.threshold_km==10)&(hit.features=='islands')&(hit.region=='arrow')&(hit.group=='Huvadhu')]
 fig=plt.figure(figsize=(12,5.65),facecolor=navy)
 axes=[fig.add_axes([x,.19,.448,.66],facecolor=navy2)for x in [.044,.526]]
 regs=Path('inputs/sensors')
 poly=[v for name in regs.glob('islands-*.json')for v in sh.get_parts(sh.from_geojson(name.read_bytes()))]
 islands=np.array(poly);inds=sh.intersects(islands,box(72.72,.05,73.78,1.67));xys=[np.array(g.exterior.coords)for g in islands[inds]if g.geom_type=='Polygon']
 maska=info.agreed_group=='Huvadhu'
 for k,(ax,model)in enumerate(zip(axes,['GLORYS','GlobCurrent'])):
  ax.set_xlim(72.76,74.90);ax.set_ylim(.03,1.51)
  ocean=Image.open('analysis/figures/region_depth.webp')
  ax.imshow(ocean,extent=(71,77,-9.75,3.5),interpolation='bilinear',alpha=.33,aspect='equal')
  for points in xys:
   ax.fill(*points.T,color=salt,alpha=.92,lw=.83)
  ax.set_xticks([73,73.5,74,74.5]);ax.set_yticks([.25,.75,1.25])
  ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}°E'));ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}°N'))
  ax.tick_params(length=0,colors=blueline,pad=5,labelsize=9)
  ax.grid(color=salt,alpha=.075,linewidth=.6)
  for s in ax.spines.values():s.set_visible(False)
  q=d[d.model==model].set_index('trial');Z=traces[model]
  # Plot the same deterministic set in each panel. One thin path out of every eight shared release IDs.
  for j in np.flatnonzero(maska)[::8]:
   v=int(round(4*q.loc[j].day_end));p=Z[:v+1,:,j]
   ax.plot(*p.T,alpha=.53,lw=.85,c=cyan)
   ax.scatter(p[-1,0],p[-1,1],s=8,color=cyan,lw=0)
  rect=areas['arrow'];ax.add_patch(Rectangle(rect[:2],rect[2]-rect[0],rect[3]-rect[1],fill=False,lw=.8,edgecolor=gold,alpha=.95))
  # Four dots per seed, one for each wind setting. Separate the modes slightly for readability.
  for fl,cc in [(False,'#6c8693'),(True,cyan)]:
   v=a[(a.agreed_group=='Huvadhu')==fl];xx=v.x+(v['mode']%2-.5)*.022;yy=v.y+(v['mode']//2-.5)*.022
   ax.scatter(xx,yy,s=4.6,c=cc,edgecolor='none',zorder=4)
  for x,y,txt,col,sz in [(73.235,.55,'Huvadhu',salt,10.8),(74.36,1.36,'Arrow search box',gold,10.2)]:
   t=ax.text(x,y,txt,ha='center',va='center',fontproperties=pat(sz,1),color=col,zorder=5)
   t.set_path_effects([pe.withStroke(linewidth=2.5,foreground=navy)])
  ax.plot([74.08,74.529],[.17,.17],c=salt,lw=2);ax.text(74.305,.224,'50 km',color=blueline,fontproperties=pat(9),ha='center')
  aa=.044+.482*k
  fig.text(aa,.926,model,color=salt,fontproperties=pat(16,1));fig.text(aa,.877,f'{len(q)} of 484 near Huvadhu   /   median {q.day_end.median():g} days',color=blueline,fontproperties=pat(11))
 fig.text(.044,.065,'199 shared cases',color=cyan,fontproperties=pat(11.4,1))
 fig.text(.200,.065,'Green dots show releases that approached Huvadhu in both models. Lines show 25 of those paths.',color=salt,fontproperties=pat(10))
 fig.savefig(folder/'passes.png',dpi=170,facecolor=navy);plt.close(fig)
if __name__=='__main__':agreement();charts()
