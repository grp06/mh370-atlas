"""Show the sensitivity of a two-receiver delay to differing propagation speeds."""
from atlas_maps import *
from arrival_crosscheck import sensors,targetpeaks,hyp
def draw():
 fig=plt.figure(figsize=(12,5.65),facecolor=navy)
 ax=fig.add_axes([.0,.0,.526,1]);ext=(62.,-10,82.,8)
 base(ax,ext,5)
 pts=[p.representative_point().coords[0] for file in Path('inputs/sensors').glob('islands-*.json')for p in shapely.get_parts(shapely.from_geojson(file.read_bytes()))if not p.is_empty]
 ax.scatter(*np.array(pts).T,s=1.1,marker='s',edgecolors='none',color='#86aebe',zorder=2)
 x,y=np.meshgrid(np.linspace(ext[0],ext[2],501),np.linspace(ext[1],ext[3],441))
 def grid_range(k):
  lon,lat=sensors[k];return G.inv(x,y,np.full_like(x,lon),np.full_like(y,lat))[2]/1000
 ms=grid_range('Scott');mp=grid_range('Perth')
 peaks=targetpeaks();measured=peaks['Scott']-peaks['Perth']
 ax.add_patch(Rectangle((73,-9),1.5,6,facecolor='#ffb76125',ec=gold,lw=1.3,zorder=3))
 for v1,v2,c,ls in [(1486,1486,cyan,'solid'),(1506,1466,violet,'dashed')]:
  ax.contour(x,y,1000*(ms/v1-mp/v2),levels=[measured],colors=[c],linewidths=2,linestyles=ls,zorder=5)
 zz=G.fwd(np.full(201,114.14144),np.full(201,-34.891334),np.full(201,301.6),np.linspace(4e6,7.8e6,201))
 ax.plot(zz[0],zz[1],lw=1.15,color='#adbdc2',ls=(0,(1,2)),zorder=3)
 for k,n,sx,sy,col in [('Curtin September','Curtin · September',-5.64,-.88,cyan),('Curtin June','Curtin · June',.36,-.68,salt),('C1','C1',.5,.47,gold),('Anderson conditional','Anderson',.42,.12,blueline)]:
  u,v=hyp[k][:2];ax.scatter([u],[v],marker='o',color=col,edgecolors=navy,linewidths=1.0,s=58,zorder=8);txt(ax,u+sx,v+sy,n,col,10.4,b=1)
 txt(ax,72.4,5.9,'Maldives',blueline,10,ha='right')
 txt(ax,75,-8.63,'Chagos Trough',gold,10.25,b=1)
 txt(ax,62.76,7.13,'8°N',blueline,8.9);txt(ax,62.7,-.35,'0°',blueline,8.9);txt(ax,62.76,-9.1,'10°S',blueline,8.9)
 for a in [65,70,75,80]:txt(ax,a,-9.48,str(a)+'°E',blueline,8.4,'center')
 fig.text(.56,.91,'Where would the timing fit?',fontproperties=pat(18,2),color=salt)
 fig.text(.56,.834,'Each line fits the same 53.6-second lead at Scott Reef.',fontproperties=pat(10.6),color=blueline)
 for j,(s,col,ls) in enumerate([('Equal speeds of 1,486 m/s',cyan,'solid'),('Scott 1,506 m/s    ·    Perth 1,466 m/s',violet,'dashed'),('Reported bearing at Cape Leeuwin',blueline,(0,(1,2)))]):
  y=.748-j*.072;fig.add_artist(plt.Line2D([.56,.608],[y,y],transform=fig.transFigure,linewidth=2,linestyle=ls,color=col))
  fig.text(.625,y-.009,s,fontproperties=pat(10.5),color=salt)
 fig.add_artist(plt.Line2D([.56,.966],[.526,.526],transform=fig.transFigure,color='#375768',lw=1))
 fig.text(.56,.468,'IF BOTH PATHS AVERAGE 1,486 M/S',fontproperties=pat(9.6,1),color=blueline)
 d=pd.read_csv('output/hydrophone-delay.csv').set_index('hypothesis')
 for j,(k,txtname) in enumerate([('Curtin June','June estimate'),('C1','Chagos C1'),('Curtin September','September estimate')]):
  v=d.loc[k].expected_lag_s;y=.385-j*.079
  fig.text(.56,y,txtname,fontproperties=pat(11),color=salt)
  fig.text(.966,y,f'Scott {abs(v):.1f} s '+('earlier' if v<0 else 'later'),fontproperties=pat(10.6,1),ha='right',color=cyan if v<0 else gold)
 fig.text(.56,.119,'The speeds are examples. A different path or a different',fontproperties=pat(10.25),color=blueline)
 fig.text(.56,.065,'source can change the result.',fontproperties=pat(10.25),color=blueline)
 fig.savefig(folder/'acoustic_map.png',dpi=180,facecolor=navy);plt.close(fig)
if __name__=='__main__':draw()
