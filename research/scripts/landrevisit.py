from altland import *
from scipy.spatial.distance import cdist
from rasterio.warp import transform_bounds
from rasterio.transform import rowcol
from regions import areas
import pandas as pd
from shapely.geometry import box
def positions(f,z):
 day=dt.datetime.fromisoformat(f['properties']['datetime'].replace('Z','+00:00'));delta=(day-dt.datetime(2014,3,8,tzinfo=dt.timezone.utc)).total_seconds()/86400
 t=int(delta);w=delta-t
 return z[t]*(1-w)+z[t+1]*w
def run():
 fetch(('landwest.json',('https://landsatlook.usgs.gov/stac-server/search',dict(collections='landsat-c2l1',bbox='51,-14,84,5',datetime='2014-03-08T00:00:00Z/2014-03-22T23:59:59Z',limit=300))))
 sources={'glorys':np.load('analysis/glorys.npz')['trace']}
 if Path('analysis/drift.npz').exists():sources['globcurrent']=np.load('analysis/drift.npz')['trace'][:16,:,:1936]
 catalog=json.load(open('inputs/geo/landwest.json'));print(catalog['numberMatched'],len(catalog['features']));assert catalog['numberMatched']==len(catalog['features'])
 rows,tiles=[],[]
 for f in catalog['features']:
  p=f['properties'];poly=shape(f['geometry']);r=dict(scene=f['id'],datetime=p['datetime'],cloud_pct=p['eo:cloud_cover'])
  pathrow,day=f['id'].split('_')[2:4]
  for region in list(areas)[:4]:r['fixed_'+region]=round(100*poly.intersection(box(*areas[region])).area/box(*areas[region]).area,2)
  allpos=[];key=day+'_'+pathrow if pathrow!='145059' else day
  ws=list(land.glob(key+'*_B8.tif')) if key!=day else ([land/(day+'_B8.tif')] if (land/(day+'_B8.tif')).exists() else [])
  for model,z in sources.items():
   pos=positions(f,z);hit=shapely.contains_xy(poly,*pos)
   for i,reg in enumerate(list(areas)[:4]):r[model+'_'+reg]=int(hit[484*i:484*(i+1)].sum())
   for wf in ws:
    with rasterio.open(wf) as src:
     inv=__import__('pyproj').Transformer.from_crs(4326,src.crs,always_xy=True)
     x,y=inv.transform(*pos);ok=np.isfinite(x)&np.isfinite(y)
     v,u=rowcol(src.transform,x[ok],y[ok])
     pick=(u>=0)&(u<src.width)&(v>=0)&(v<src.height)
     good=np.zeros_like(pick);good[pick]=src.read(1)[v[pick],u[pick]]>0
     tiles.append(dict(window=wf.stem[:-3],model=model,n_scene=hit.sum(),n_box=pick.sum(),n_valid_data=good.sum()))
   allpos.extend([tuple(x) for x in pos[:,hit].T])
  if allpos:
   a=np.array(allpos)
   # Retain only locations not in existing windows. Densest group is an acquisition lead.
   for wf in ws:
    with rasterio.open(wf)as src:
     b=box(*transform_bounds(src.crs,4326,*src.bounds))
     a=a[~shapely.contains_xy(b,*a.T)]
   if len(a):
    m=cdist(a,a,metric='chebyshev');ix=(m<=.21).sum(1).argmax()
    r['unseen_best_0.42deg']=int((m[ix]<=.21).sum());r['tile_x'],r['tile_y']=a[ix]
   print(key,len(allpos),len(a),r.get('unseen_best_0.42deg'),r.get('tile_x'),r.get('tile_y'),flush=True)
  rows.append(r)
 pd.DataFrame(rows).to_csv('output/landsat-both-models.csv',index=False);pd.DataFrame(tiles).to_csv('output/landsat-simulated-overlap.csv',index=False)
if __name__=='__main__':run()
