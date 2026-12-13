from wide_survey import *
from sonar_search import screen
from sonar_view import blur,gf,img,plt
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import label
from scipy.spatial.distance import pdist
from scipy.stats import median_abs_deviation
def tilebounds():
 bounds={}
 for f in p.glob('*.npz'):
  with np.load(f)as a:
   c=a['col'];bounds[f]=(c.min(),c.max())
 return bounds
def assemble(lo,hi,bounds):
 chunks=[]
 for f,(l,r) in bounds.items():
  if r<lo or l>=hi:continue
  with np.load(f)as d:
   m=(d['col']>=lo)&(d['col']<hi)
   if m.any():chunks.append({k:d[k][m] for k in d.files})
 z={k:np.concatenate([row[k]for row in chunks]) for k in chunks[0]}
 bottom=int(z['row'].min())-15;top=int(z['row'].max())+16
 nx=hi-lo;ny=top-bottom;pos=(z['col']-lo)+nx*(z['row']-bottom)
 def add(k):return np.bincount(pos,weights=z[k],minlength=nx*ny).reshape(ny,nx).astype('f')
 g={k:add(k)for k in ['n','pings','n1','d1','d','e','hor','ver']}
 g['n0']=g['n']-g['n1'];g['d0']=g['d']-g['d1']
 for a,b,n in [('d','dep','n'),('d1','d1','n1'),('d0','d0','n0'),('hor','hor','n'),('ver','ver','n'),('e','norm','n')]:
  g[b]=np.divide(g[a],g[n],out=np.full_like(g[n],np.nan),where=g[n]>0)
 del g['d'],g['e']
 g['bnds']=np.array([lo,bottom,hi,top])*25;g['dx']=np.array(25)
 return g
def survey():
 bounds=tilebounds()
 segments=[];summary=[];ntrail=[]
 for t,lo in enumerate(range(-6000,15000,1500)):
  hi=lo+1500
  g=assemble(lo-32,hi+32,bounds)
  d=g['dep'][:,32:-32];hit=np.isfinite(d)
  m=hit&(gf(np.isfinite(g['dep']).astype('f'),3.5)[:,32:-32]>.82)&(gf((g['pings']>=1).astype('f'),1.2)[:,32:-32]>.7)
  summary.append(dict(tile=t,lo_m=lo*25,hi_m=hi*25,n=int(g['n'][:,32:-32].sum()),occupied_cells=int(hit.sum()),eligible_cells=int(m.sum()),multiping_cells=int((g['pings'][:,32:-32]>=3).sum())))
  x,y,_=img(g)
  for i in range(32,1532,20):
   sub=g['dep'][:,i:i+20];ok=np.isfinite(sub)
   if not ok.any():continue
   w=y[ok.any(axis=1)];v=x[i]+237.5
   ntrail.append(dict(x=v,miny=w.min(),maxy=w.max(),d50=np.nanmedian(sub),dmin=np.nanmin(sub),dmax=np.nanmax(sub),fraction=ok.sum()/(20*len(w))))
  temp=Path('analysis/wide.npz');np.savez(temp,**g)
  for k in ['high','low']:Path('analysis/wide_'+k+'.csv').unlink(missing_ok=True)
  screen('wide')
  for k in ['high','low']:
   f=Path('analysis/wide_'+k+'.csv')
   if not f.exists():continue
   df=pd.read_csv(f);q=df.loc[(df.x_m>=lo*25)&(df.x_m<hi*25)].copy()
   q['tile']=t;segments.append(q)
  temp.unlink(missing_ok=True)
 combined=pd.concat(segments,ignore_index=True)
 combined['near_primary']=combined.x_m.between(-78500,68000)&combined.y_m.between(-9200,1000)
 combined['r_from_cross_km']=np.hypot(combined.x_m,combined.y_m)/1000
 combined.to_csv('analysis/wide-both.csv',index=False)
 combined=combined.loc[combined['shape']].sort_values(['sign','both','score'],ascending=False)
 combined.to_csv('output/all-sonar-relief.csv',index=False)
 q=pd.DataFrame(summary);q.to_csv('output/sonar-grid-counts.csv',index=False);pd.DataFrame(ntrail).to_csv('analysis/swath-trace.csv',index=False)
 print('TOTALS',q[['n','occupied_cells','eligible_cells','multiping_cells']].sum().to_dict())
 print('SCREEN',combined.groupby(['sign','near_primary','both']).size())
def rejected():
 df=pd.concat([pd.read_csv(f)for f in p.glob('*-flagged.csv')],ignore_index=True)
 xy=df[['x','y']].values;tree=cKDTree(xy)
 groups=tree.query_ball_tree(tree,r=45.)
 m=[len(np.unique(df.file.values[ids]*1e5+df.pulse.values[ids]))for ids in groups]
 df['pings_within_45m']=m
 q=df.sort_values(['pings_within_45m','height'],ascending=False)
 rows=[]
 for j,r in q[q.pings_within_45m>=3].iterrows():
  if any(np.hypot(u['x']-r.x,u['y']-r.y)<100 for u in rows):continue
  c=df.iloc[groups[j]];z=c.height
  rows.append(dict(segment=int(r.file),x=r.x,y=r.y,lon=r.lon,lat=r.lat,n=len(c),pings=r.pings_within_45m,median_height_m=z.median(),scatter_m=median_abs_deviation(z,scale='normal'),peak_m=z.max(),median_db=c.echo.median(),angle_min=c.angle.min(),angle_max=c.angle.max(),depth_m=c.depth.median()))
 a=pd.DataFrame(rows)
 a.to_csv('output/flagged-return-groups.csv',index=False)
 print('Rejected',len(df),len(rows),pd.Series(m).value_counts().to_dict(),flush=True)
 if len(a):print(a.head(7).round(2).to_string(index=False))
if __name__=='__main__':rejected();survey()
