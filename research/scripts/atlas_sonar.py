from atlas_maps import *
from sonar_view import blur,img
from scipy.ndimage import gaussian_filter as gf
from wide_review import assemble,tilebounds
import matplotlib as mpl
from matplotlib.ticker import FuncFormatter
from matplotlib.colors import LinearSegmentedColormap
depthmap=LinearSegmentedColormap.from_list('bathy',['#e3ecc3','#80d9c2','#349ea6','#216182','#163a60','#0b2138'])
fout=folder
def swath():
 g=dict(np.load('analysis/transit.npz'));x,y,ext=img(g)
 fig=plt.figure(figsize=(11.4,4.4),facecolor=navy)
 ax=fig.add_axes([0,.14,1,.86]);ax.set_facecolor('#163444')
 d=g['dep'].copy();n=g['n']
 x0,x1=-5250,14000;y0,y1=-5025,1175
 ax.imshow(np.flipud(d),extent=ext,interpolation='nearest',cmap=depthmap,vmin=258,vmax=2280,aspect='equal')
 ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_xticks([]);ax.set_yticks([]);ax.spines[:].set_visible(False)
 pts=json.load(open('analysis/0177.json'))
 q=pd.read_csv('output/transit-files.csv');k=q.iloc[q.min_offset_m.argmin()].source[:4]
 pt=json.load(open('analysis/'+k+'.json'))['min_dist_lonlat']
 az,_,L=G.inv(*marks['cross'],*pt)
 ux=L*np.sin(np.radians(az+17));vy=L*np.cos(np.radians(az+17))
 # Coordinates use the same 17 degree rotation as the ungridded GSF soundings.
 ax.scatter([0],[0],marker='x',s=78,color=gold,lw=2.4,zorder=5)
 ax.plot([0,ux],[0,vy],c=gold,lw=1.9,zorder=4)
 ax.scatter([ux],[vy],color=gold,s=22,ec=navy,lw=.85,zorder=6)
 ax.plot([ux,ux-530,ux-2890],[vy,vy-470,vy-470],lw=1.15,c='#fdf3dc')
 txt(ax,ux-2980,vy-465,'514 m gap',salt,13,'right',b=1)
 txt(ax,0,477,'Early X',gold,12,'center',b=1)
 txt(ax,8350,-1450,'Shallow bank',salt,12,'center',b=1)
 txt(ax,8350,-1960,'about 279 m at the crest',salt,10,'center')
 txt(ax,3700,-4150,'No soundings',blueline,11,'center')
 ax.plot([10950,12950],[-4160,-4160],lw=2,c=salt)
 for x1 in [10950,12950]:ax.plot([x1,x1],[-4260,-4060],c=salt,lw=1.5)
 txt(ax,11950,-3730,'2 km',salt,10,'center',b=1)
 ax.annotate('',xy=(12980,555),xytext=(12740,-230),arrowprops=dict(arrowstyle='-|>',lw=1.3,color=salt));txt(ax,13400,520,'N',salt,10,'center',b=1)
 bar=fig.add_axes([.061,.061,.36,.028]);bar.imshow(np.linspace(0,1,256)[None,:],aspect='auto',cmap=depthmap);bar.axis('off')
 for x,s in [(.061,'260 m'),(.421,'2,280 m')]:fig.text(x,.018,s,color=salt,fontproperties=pat(9),ha='center')
 fig.text(.54,.06,'Water depth    /    25 m bins    /    Single ship passage',color=blueline,fontproperties=pat(10),va='center')
 fig.savefig(fout/'swath.png',dpi=172);plt.close(fig)
def detail():
 reviews=pd.read_csv('output/sonar-visual-review.csv').set_index('id');data=np.load('analysis/detail_points.npz');h0=pd.read_csv('output/review-ping-support.csv').set_index('id')
 near=pd.read_csv('output/near-mark-soundings.csv.gz');sens=pd.read_csv('output/near-mark-sensitivity.csv');sens=sens[sens.inner_m==96].set_index('id')
 for id in ['W03','W19','W01','W21','F076','U01','U02']:
  if id.startswith('U'):
   df=near[near.id==id];x,y,ts,ping,beam,d,echo,r,flag,angle,hor,ver=df[['x','y','ts','ping','beam','depth','cal','local_m','beamflag','angle','hor','ver']].to_numpy().T
   span=sens.loc[id].median_height_m;circle=32
  else:
   a=data[id];x,y,ts,ping,beam,d,echo,r,flag,angle,hor,ver=a.T;span=h0.loc[id,'median_rise_m'];circle=43.75
  mag=round(max(5,span*1.4));use=(flag==0)&(abs(x)<220)&(abs(y)<220)
  fig=plt.figure(figsize=(11.15,3.58),facecolor=navy)
  for j,(array,cm,v1,v2,txt0,stats) in enumerate([(r,'RdBu_r',-mag,mag,'Height above local plane',f'blue −{mag} m    •    red +{mag} m'),(echo,'magma',-48,-12,'Calibrated echo','dark −48 dB    •    light −12 dB'),(ts-ts[use].min(),'viridis',0,ts[use].max()-ts[use].min(),'Time across the pass','one colour band per ping time')]):
   ax=fig.add_axes([j*.333+.019,.119,.292,.75]);ax.set_aspect('equal');ax.set_facecolor('#708590')
   ax.scatter(x[use],y[use],c=array[use],marker='s',s=10,cmap=cm,vmin=v1,vmax=v2,linewidths=0)
   ax.set_xlim(-220,220);ax.set_ylim(-220,220);ax.spines[:].set_visible(False)
   ax.set_xticks([]);ax.set_yticks([])
   ax.add_patch(plt.Circle((0,0),circle,facecolor='none',ec='#172c40',lw=2.3));ax.add_patch(plt.Circle((0,0),circle,facecolor='none',ec='white',lw=.9))
   txt(ax,0,251,txt0,salt,11.3,'center',b=1,stroke=False);txt(ax,0,-250,stats,'#c3dce6',9.1,'center',stroke=False)
   ax.plot([-194,-94],[-192,-192],c='white',lw=2);txt(ax,-144,-165,'100 m','white',8.3,'center')
  fig.savefig(fout/f'ping-{id}.png',dpi=138);plt.close(fig)
def tiles():
 params={}
 for key in ['cross','bank','W19','W03','U01','U02']:
  if key in ['cross','bank']:
   g=dict(np.load('analysis/'+('transit'if key=='cross'else'bank')+'.npz'))
   if key=='cross':center=(450,-1200);sx=6200;sy=3000;dx=25
   else:center=(8670,-1440);sx=4000;sy=2040;dx=5
  else:
   r=pd.read_csv('output/'+('unbinned-groups.csv' if key.startswith('U') else 'sonar-visual-review.csv')).set_index('id').loc[key]
   center=r.x_m,r.y_m;sx=1600;sy=800;dx=25
   g=assemble(int(center[0]//25)-48,int(center[0]//25)+49,tilebounds())
  x,y,ext=img(g);x0,y0=center
  i=np.argmin(abs(y-y0));j=np.argmin(abs(x-x0));nx=round(.5*sx/dx);ny=round(.5*sy/dx)
  reg=np.s_[max(i-ny,0):min(i+ny+1,len(y)),max(j-nx,0):min(j+nx+1,len(x))]
  d=g['dep'][reg];mask=np.isfinite(d);zmin,zmax=np.nanpercentile(d,[1,99]);e=g['norm'][reg];q=g['pings'][reg];rel=(blur(g['dep'],3.5)-blur(g['dep'],.8))[reg];limit=max(3,int(round(np.nanpercentile(abs(rel[mask]),95))))
  axes=(float(x[reg[1]][0]-dx*.5),float(y[reg[0]][-1]+dx*.5))
  params[key]=dict(width=d.shape[1],height=d.shape[0],start=axes,dx=dx,point=center if key!='cross'else[0,0])
  vals=np.dstack([10*d,10*rel,10*e,q,g['n'][reg],10*g['hor'][reg]])[::-1].copy()
  vals[~mask[::-1]]=-32768
  vals=np.nan_to_num(vals,nan=-32768)
  assert vals.max()<32767
  import zlib
  (fout/('grid_'+key+'.bin')).write_bytes(zlib.compress(np.rint(vals).astype('<i2').tobytes(),9))
  for f,v,mn,mx,cm in [('depth',d,int(zmin),int(zmax)+1,depthmap),('relief',rel,-limit,limit,mpl.colormaps['RdBu_r']),('echo',e,-13,13,mpl.colormaps['magma']),('pings',q,1,5,mpl.colormaps['viridis'])]:
   rgb=cm(np.clip((v-mn)/(mx-mn),0,1),bytes=True)[:,:,:3].copy();rgb[~mask]=[89,112,126]
   im=Image.fromarray(rgb[::-1]);im.save(fout/f'grid_{key}_{f}.png')
   params[key][f]=[mn,mx]
 Path('analysis/figures/grid-params.json').write_text(json.dumps(params))
if __name__=='__main__':swath();detail();tiles()
