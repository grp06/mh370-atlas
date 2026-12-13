"""Evaluate the small additional Landsat 8 overlaps at the edge of the trough and arrow."""
from drift_observations import *
import landsource, landscreen, rasterio.warp
from shapely.ops import unary_union
p2=Path('inputs/edges');p2.mkdir(exist_ok=True,parents=True)
jobs=[('trough','145062'),('trough','145063'),('arrow','145059')]
def info(site,pr):
 f=next(v for v in catalog if v['id'].startswith('LC08')and v['id'].split('_')[2:4]==[pr,'20140322'])
 poly=shape(f['geometry']).intersection(box(*area[site]));a,b,c,d=poly.bounds
 # Buffer covers the mismatch between historical and reprocessed footprints and nearby context.
 # Search beyond Collection 2 bounds because older products have slightly different footprints.
 return f,poly,{'145062':[72.984,-3.89,73.225,-2.985],'145063':[72.984,-3.94,73.098,-3.48],'145059':[73.93,0.78,74.13,1.27]}[pr]
def work(site,pr):
 f,poly,b=info(site,pr);key=site+pr+'wide'
 assets={q:url(pr,q)for q in ['B8','B5','B6','B9','BQA']}
 landsource.land=p2;landsource.assets=lambda _:assets
 for k in ['B8','BQA','B5','B6','B9']:landsource.source(key,k,b)
 landscreen.source=p2
 rows,d=landscreen.scan(key,region=area[site])
 d.update(site=site,footprint_pct=100*poly.area/box(*area[site]).area,scene=f['id'])
 print('Fixed',key,d['nonfill_px'],d['screen_px'],len(rows),flush=True)
 a,b,c,e=area[site]
 with rio.open(p2/(key+'_B8.tif'))as src:
  tx=Transformer.from_crs(src.crs,4326,always_xy=True)
  Y,X=np.nonzero(src.read(1)>0)
  lon,lat=tx.transform(*(src.transform*(X+.5,Y+.5)))
  sub=(lon>=a)&(lon<=c)&(lat>=b)&(lat<=e)
  assert sub.sum()==d['nonfill_px']
  d['nonfill_area_km2']=float(sub.sum()*.000225);d['screen_area_km2']=d['screen_px']*.000225
  for s in ['west','north','east','south']:
   if s=='west':edges=(X==0)
   elif s=='east':edges=X==src.width-1
   elif s=='north':edges=Y==0
   else:edges=Y==src.height-1
   d['touch_'+s]=int((sub&edges).sum())
 d['clip_epsg']=src.crs.to_epsg()
 (root/(key+'.json')).write_text(json.dumps([d,rows],default=lambda o:o.item()))
def report():
 stats=[];points=[];manifest=[]
 for region,pr in jobs:
  k=region+pr+'wide';d,l=json.load(open(root/(k+'.json')));stats.append(d);points+=l
  for f in sorted(p2.glob(k+'*.tif')):
   with rio.open(f)as z:
    manifest.append(dict(window=k,band=f.stem.rsplit('_',1)[1],name=f.name,epsg=z.crs.to_epsg(),width=z.width,height=z.height,**dict(zip('abcdef',z.transform[:6])),file_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),pixels_uint16le_sha256=hashlib.sha256(z.read(1).astype('<u2').tobytes()).hexdigest(),url=f.with_suffix('.url').read_text().strip()))
 pd.DataFrame(manifest).to_csv('output/landsat-edge-index.csv',index=False)
 print(pd.DataFrame(stats)[['window','nonfill_px','screen_px','fraction_eligible','shortlist','nonfill_area_km2','touch_west','touch_north','touch_east','touch_south']].to_string(index=False))
 pd.DataFrame(stats).to_csv('output/landsat-edge-windows.csv',index=False)
 if points:pd.DataFrame(points).to_csv('output/landsat-edge-triggers.csv',index=False)
 else:Path('output/landsat-edge-triggers.csv').write_text(Path('output/landsat-screen.csv').read_text().splitlines()[0]+'\n')
if __name__=='__main__':
 for region,pr in jobs:
  if pr in sys.argv[1:]:work(region,pr)
 if 'report' in sys.argv[1:]:report()
