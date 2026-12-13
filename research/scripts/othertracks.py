from regions import areas,marks,G
from pathlib import Path
import shapefile,shapely,shapely.geometry as geom,pandas as pd, numpy as np,json
from shapely.ops import nearest_points
from regions import distance
p=Path('inputs/geo')
rows=[]
def analyze(name,geoms,ids,url):
 for tag in areas:
  box=geom.box(*areas[tag])
  ds=shapely.distance(geoms,box);i=int(np.argmin(ds));hit=ds<=1e-7;quad=nearest_points(geoms[i],box)
  row=dict(collection=name,area=tag,n=len(geoms),intersecting=int(hit.sum()),nearest_or_first=ids[i],gap_km_at_degree_nearest=round(distance(quad[0].coords[0],quad[1].coords[0]),2),source=url)
  print(' '.join([str(row[k])for k in list(row)[:-1]]),flush=True)
  if hit.any():print('matches',sorted(set(a for a,b in zip(ids,hit)if b))[:6],flush=True)
  rows.append(row)
for n in ['cgrids','cruise_tracks']:
 t=p/('gmrt_'+n+'.zip');f=shapefile.Reader(str(t),encodingErrors='ignore');rr=list(f.iterShapeRecords())
 gg=[geom.shape(r.shape.__geo_interface__)for r in rr]
 analyze('GMRT '+n,gg,[r.record.SURVEY_ID for r in rr],Path(str(t)+'.url').read_text())
for key,k,num in [('SO303',969313,44),('SO236',942464,45)]:
 t=p/f'pangaea{k}.tsv';f=pd.read_csv(t,sep='\t',skiprows=num).dropna(subset=['File start latitude','File stop latitude'])
 a=f[['File start longitude','File start latitude','File stop longitude','File stop latitude']].to_numpy().reshape(-1,2,2)
 g=shapely.linestrings(a)
 print(key,'ships max distance',f['Data record distance [m]'].max())
 analyze(key,g,list(f['Binary']),Path(str(t)+'.url').read_text())
pd.DataFrame(rows).to_csv('output/other-track-coverage.csv',index=False)
