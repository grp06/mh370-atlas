"""Actual marine reports, ship-path sensitivity and a separate fishing-fleet AIS check.
All times UTC. Modeled positions are illustrative, never observations or confidence bounds.
"""
from regions import *
import pandas as pd
from datetime import datetime,timedelta
from scipy.optimize import minimize_scalar
from itertools import product
from scipy.ndimage import gaussian_filter,maximum_filter
from PIL import Image
src=Path('inputs/ocean');out=Path('output');X=marks['cross']
def parse():
 rows=[]
 for no,s in enumerate((src/'IMMA1_201403_subset.dat').read_text().splitlines(),1):
  assert s[108:112]==' 165'
  if not s[6:8].strip()or not s[8:12].strip():continue
  day=int(s[6:8])
  if day not in [7,8,9]:continue
  d=datetime(2014,3,day)+timedelta(hours=int(s[8:12])/100)
  rows.append(dict(UTC=d.isoformat()+'Z',lat=int(s[12:17])/100,lon=int(s[17:23])/100,platform_type=int(s[124:126]),station=s[34:43].strip(),duplicate_status=s[126:128].strip(),time_precision_code=s[26].strip(),location_precision_code=s[27].strip(),course_code=s[28].strip(),speed_code=s[29].strip(),line_in_subset=no))
 df=pd.DataFrame(rows)
 df.to_csv(out/'marine-reports.csv',index=False)
 a=df[df.UTC.str.startswith('2014-03-08')]
 print('Mar 8',a.groupby('platform_type').size().to_dict(),'corridor',a[a.lon.between(72,76.5)&a.lat.between(-9.5,3)].groupby('platform_type').size().to_dict())
 ship=df[df.station=='A8IF3'].copy().sort_values('UTC')
 assert len(ship)==4 and (ship.platform_type==5).all() and (ship.speed_code=='3').all() and (ship.course_code=='2').all()
 return ship
def between(a,b,r):
 h,_,d=G.inv(*a,*b);return G.fwd(*a,h,r*d)[:2]
def mintime(hr):
 return (datetime(2014,3,7,18)+timedelta(hours=float(hr))).isoformat(timespec='seconds')+'Z'
def modeling(ship):
 a,b=ship.iloc[1:3][['lon','lat']].values.tolist()
 az,_,s=G.inv(*a,*b)
 m=between(a,b,.5)
 output=[];routes=[]
 def scenario(label,a,b,z,half,delta=0,lat1=0,lon1=0,lat2=0,lon2=0,keep=False):
  def pt(t):return between(a,z,t/half)if t<half else between(z,b,(t-half)/(18-half))
  res=minimize_scalar(lambda t:distance(pt(t),X),bounds=(0,18),method='bounded')
  t0=6.+(19*60+29.416)/3600
  output.append(dict(scenario=label,midpoint_offset_km=delta,lat1_offset_deg=lat1,lon1_offset_deg=lon1,lat2_offset_deg=lat2,lon2_offset_deg=lon2,first_leg_knots=distance(a,z)/1.852/half,second_leg_knots=distance(z,b)/1.852/(18-half),closest_approach_utc=mintime(res.x),miss_km=res.fun,miss_at_001929_km=distance(pt(t0),X),miss_at_0130_km=distance(pt(7.5),X)))
  if keep:routes.append((label,[pt(v)for v in np.linspace(0,18,109)]))
  return pt
 pure=scenario('Constant speed along geodesic',a,b,m,9,keep=True)
 for delta in [-20,-10,10,20]:
  point=G.fwd(*m,az-90.,delta*1e3)[:2]
  scenario('Offset midway at 03 UTC',a,b,point,9,delta,keep=abs(delta)==20)
 for speed in [11,12,13,14,15]:
  c=between(a,b,speed*9*1852/s)
  scenario('Speed change at 03 UTC',a,b,c,9)
 for x,y,v,w in product([-.05,0,.05],repeat=4):
  a1=(a[0]+x,a[1]+y);b1=(b[0]+v,b[1]+w)
  scenario('Endpoint rounding sensitivity',a1,b1,between(a1,b1,.5),9,0,y,x,w,v)
 df=pd.DataFrame(output)
 df.to_csv(out/'ship-track-sensitivity.csv',index=False,float_format='%.5f')
 print(df.iloc[:10,[1,6,7,8,9,10,11]].round(2).to_string(index=False));print('rounding range',df.iloc[10:].miss_km.agg(['min','max']).to_list())
 f=[]
 for r in ship.itertuples():f.append(dict(type='Feature',geometry=mapping(Point(r.lon,r.lat)),properties=dict(kind='reported',utc=r.UTC,callsign=r.station,precision='0.1 degree',source='ICOADS')))
 for (name,ls),offset in zip(routes,[0,-20,20]):
  f.append(dict(type='Feature',geometry=mapping(LineString(ls)),properties=dict(kind='illustration only',approach=name,mid_offset_km=offset,start=ship.iloc[1].UTC,end=ship.iloc[2].UTC)))
 (out/'ship-observations.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=f),indent=2))
 return routes,pure
def fleet():
 q=[]
 for path in sorted(src.glob('fleet-2014-03-*.csv')):
  d=pd.read_csv(path)
  for k,(l,b,r,t) in (areas|{'wider':(70,-11,78,4)}).items():
   f=d.loc[(d.cell_ll_lon>=l)&(d.cell_ll_lon<r)&(d.cell_ll_lat>=b)&(d.cell_ll_lat<t)]
   q.append(dict(date=path.stem[6:],area=k,cell_flag_gear_rows=len(f),hours=f.hours.sum(),fishing_hours=f.fishing_hours.sum()))
 df=pd.DataFrame(q);df.to_csv(out/'fishing-vessel-coverage.csv',index=False,float_format='%.4f');print(df.pivot(index='date',columns='area',values='cell_flag_gear_rows').to_string())
def nightcheck(pure):
 center=pure(2+39/60)
 n=[]
 for d in range(5,11):
  path=Path('inputs/imagery')/f'dnb_F_2014-03-{d:02d}.png';z=Image.open(path)
  a=np.asarray(z.convert('L'),float);alpha=np.asarray(z.convert('RGBA'))[:,:,3]
  y,x=np.indices(a.shape);lon=72+(x+.5)/120;lat=2-(y+.5)/120
  nearest=G.inv(lon,lat,np.full_like(lon,center[0]),np.full_like(lat,center[1]))[2]/1000
  region=(nearest<25)&(alpha>0)
  diff=gaussian_filter(a,.65)-gaussian_filter(a,3)
  mask=(diff==maximum_filter(diff,9))&(diff>45)&(a>100)&region
  n.append(dict(day=d,lon=round(center[0],5),lat=round(center[1],5),radius_km=25,valid=int(region.sum()),max_display_contrast=diff[region].max(),peaks=int(mask.sum()),url=path.with_suffix('.url').read_text()))
 pd.DataFrame(n).to_csv(out/'ship-night-control.csv',index=False,float_format='%.5f')
def illustration(ship,routes):
 from atlas_maps import navy,navy2,cyan,salt,gold,pat,blueline,plt,pe
 import matplotlib.ticker as mt
 from matplotlib.lines import Line2D
 fig=plt.figure(figsize=(11,5.4),facecolor=navy)
 ax=fig.add_axes([.063,.135,.90,.82],facecolor=navy)
 im=Image.open('analysis/figures/region_depth.webp')
 ax.imshow(im,extent=[71,77,-9.75,3.5],alpha=.67,interpolation='bilinear',aspect='equal')
 ax.set_xlim(71.32,75.84);ax.set_ylim(.28,2.31);ax.set_xticks([71.5,72,72.5,73,73.5,74,74.5,75,75.5]);ax.set_yticks([.5,1,1.5,2])
 ax.xaxis.set_major_formatter(mt.FuncFormatter(lambda v,_:f'{v:g}°E'));ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v,_:f'{v:g}°N'));ax.tick_params(colors=blueline,length=0,pad=7,labelsize=10)
 for edge in ax.spines.values():edge.set_visible(False)
 ax.grid(color=salt,alpha=.105,linewidth=.7)
 for i,(name,line) in enumerate(routes):
  x,y=zip(*line);ax.plot(x,y,color=[salt,blueline,blueline][i],lw=[1.9,1.35,1.35][i],ls=[(0,(3,2)),(0,(1.2,2.4)),(0,(1.2,2.4))][i],zorder=2)
 def txt(x,y,s,c,sz=11,b=1,ha='left'):
  t=ax.text(x,y,s,color=c,ha=ha,va='center',fontproperties=pat(sz,b));t.set_path_effects([pe.withStroke(linewidth=3,foreground=navy)])
 for j,(r,dl,dy)in enumerate(zip(ship.iloc[1:3].itertuples(),[.045,-.045],[-.2,.19])):
  ax.scatter([r.lon],[r.lat],s=110,c=cyan,edgecolors=navy,lw=1.3,zorder=5)
  txt(r.lon+dl,r.lat+dy,['7 Mar  ·  18:00 UTC','8 Mar  ·  12:00 UTC'][j],cyan,12,1,'left' if not j else 'right')
  txt(r.lon+dl,r.lat+dy-.107,f'{r.lat:.1f}°N, {r.lon:.1f}°E',salt,10,0,'left' if not j else 'right')
 ax.scatter(*X,marker='x',s=118,color=gold,lw=2.7,zorder=6)
 ax.plot([X[0],X[0]-.15,X[0]-.34],[X[1]+.07,1.77,1.77],lw=.9,c=gold)
 txt(X[0]-.39,1.77,'Early X',gold,12,1,'right')
 ax.plot([75.01,75.46],[.57,.57],color=salt,lw=2)
 txt(75.235,.68,'50 km',salt,10,0,'center')
 for p in [75.01,75.46]:ax.plot([p,p],[.55,.59],lw=1.5,c=salt)
 handles=[Line2D([0],[0],color=cyan,marker='o',mec=navy,ms=9,lw=0,label='Weather report'),Line2D([0],[0],color=salt,ls=(0,(3,2)),lw=1.9,label='Direct route estimate'),Line2D([0],[0],color=blueline,ls=(0,(1.2,2.4)),lw=1.4,label='20 km detours at midpoint')]
 fig.legend(handles=handles,ncol=3,frameon=False,prop=pat(10),labelcolor=salt,loc='lower center',bbox_to_anchor=(.51,-.009),columnspacing=3)
 fig.savefig('analysis/figures/ship.png',dpi=200,facecolor=fig.get_facecolor());plt.close(fig)
if __name__=='__main__':
 sh=parse();routes,pure=modeling(sh);fleet();nightcheck(pure);illustration(sh,routes)
