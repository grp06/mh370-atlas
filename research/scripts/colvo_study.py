"""Compare five measured optical passes at Colvocoresses Reef and locate the first modelled passes near this particular reef."""
from colvo_source import *
from landscreen import fit,stat
from scipy import ndimage as nd
from PIL import Image,ImageDraw
from rasterio.warp import reproject,Resampling
from shapely.geometry import shape
from shapely.ops import nearest_points
import shapely as sh
from pyproj import CRS
from itertools import product
out=Path('output')
ds0=['20140218','20140306','20140322','20140407','20140423']
coords=(72.6177,-4.88966)
def polygons():
 p=Path('inputs/sensors/corals-0.json')
 geo=sh.get_parts(sh.get_parts(sh.from_geojson(p.read_bytes())))
 geo=sh.get_parts(sh.make_valid(geo));geo=sh.get_parts(geo);geo=geo[sh.get_type_id(geo)==3]
 return geo
def nearest():
 geo=polygons()
 proj=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-1 +lon_0=73 +ellps=WGS84 +units=m +no_defs',always_xy=True)
 a=sh.transform(geo,proj.transform,interleaved=False);tree=sh.STRtree(a)
 df=pd.read_csv(out/'offshore-first-passes.csv');d=df[(df.features=='corals')&(df.region=='trough')&(df.threshold_km==10)].copy()
 p0=np.column_stack(proj.transform(d.lon0,d.lat0));p1=np.column_stack(proj.transform(d.lon1,d.lat1))
 line=sh.linestrings(np.stack([p0,p1],axis=1))
 idx=tree.nearest(line)
 assert np.max(np.abs(sh.distance(line,a[idx])*.001-d.distance_km))<.0003
 key=int(tree.nearest(sh.Point(*proj.transform(*coords))))
 print('nearest polygon',key,geo[key].bounds)
 seen=[]
 for r,seg,j in zip(d.to_dict('records'),line,idx):
  ps,pt=nearest_points(seg,a[j])
  xx,yy=proj.transform(pt.x,pt.y,direction='INVERSE')
  seen.append(dict(**r,nearest_reef_lon=xx,nearest_reef_lat=yy,part=int(j),colvocoresses=bool(j==key)))
 v=pd.DataFrame(seen);v.to_csv(out/'trough-reef-passes.csv',index=False)
 ss=v[v.colvocoresses];pair=sorted(set(ss[ss.model=='GlobCurrent'].trial)&set(ss[ss.model=='GLORYS'].trial))
 print('paired',pair,'each',ss.groupby('model').size().to_dict())
 print(ss[ss.trial.isin(pair)].groupby('model')[['day_end','distance_km']].agg(['min','max']).round(2).to_string())
 return list(pair)
def get(day,b):
 with rio.open(root/(day+'-'+b+'.tif'))as f:return f.read(1),f.transform,f.crs
def view(day,b,ref):
 a,t,c=get(day,b)
 r=np.zeros(ref[0].shape,dtype=np.uint16)
 reproject(source=a,destination=r,src_transform=t,src_crs=c,dst_transform=ref[1],dst_crs=ref[2],resampling=Resampling.nearest,src_nodata=0,dst_nodata=0)
 return r
def rgb(day,ref=None):
 if not ref:ref=get(day,'B3')
 ns=[view(day,k,ref).astype('f')for k in ['B4','B3','B2']]
 img=np.stack(ns,axis=2)
 # Simple local dark-water offset for display. Spectral comparisons use the original DN.
 z=np.array([np.percentile(n[n>0],3) for n in ns])
 return np.uint8(255*np.clip((img-z+190)/4350,0,1)**.63)
def quick():
 sheet=Image.new('RGB',(1220,750),'#061e2e');draw=ImageDraw.Draw(sheet)
 for j,day in enumerate(ds0):
  x=j%3*407;y=j//3*375
  img=rgb(day);sheet.paste(Image.fromarray(img).resize((402,349)),(x,y+22));draw.text((x+7,y+4),day,fill='white')
 sheet.save('analysis/colvo-index.jpg',quality=93)
def scan():
 met=[];allhits=[];counts=[]
 for day in ds0:
  ref=get(day,'B8');a,t,crs=ref;f=Transformer.from_crs(crs,4326,always_xy=True)
  for b in ['B2','B3','B4','B5','B6','B8','B9','BQA']:
   p=root/(day+'-'+b+'.tif');u,g,c=get(day,b)
   met.append(dict(day=day,band=b,epsg=c.to_epsg(),height=u.shape[0],width=u.shape[1],affine=' '.join(map(str,list(g)[:6])),sha256_uint16le=hashlib.sha256(u.astype('<u2').tobytes()).hexdigest(),url=Path(str(p)+'.url').read_text()))
  qa=view(day,'BQA',ref);b6=view(day,'B6',ref);b9=view(day,'B9',ref);b5=view(day,'B5',ref)
  mu=stat(a,41)
  keep=(stat(qa==2720,41)>.85)&(mu>5600)&(mu<9250)&(stat(b6,41)<7950)&(stat(b9,41)<5320)&(nd.minimum_filter(a,49)>0)
  keep[:25,:]=False;keep[-25:,:]=False;keep[:,:25]=False;keep[:,-25:]=False
  hits=keep&(a==nd.maximum_filter(a,13))&(a-mu>800);samples=[]
  for y,x in np.argwhere(hits):
   pt=fit(a.astype('f'),x,y)
   if not pt or pt['height_DN']<800 or pt['contrast']<7 or pt['area_pixels']>130 or pt['box_diag_px']>28:continue
   lon,lat=f.transform(*(t*(float(x)+.5,float(y)+.5)))
   for k,ar in [('B5',b5),('B6',b6),('B9',b9)]:
    pt[k+'_delta']=int(ar[y-2:y+3,x-2:x+3].max())-float(np.median(ar[y-20:y+21,x-20:x+21]))
   samples.append(dict(day=day,row=y,col=x,lon=lon,lat=lat,**pt))
  allhits.extend(samples)
  counts.append(dict(date=day,nonfill=int((a>0).sum()),pct_low_qa=100*np.mean(qa==2720),eligible=int(keep.sum()),raw_hits=int(hits.sum()),selected=len(samples)))
 pd.DataFrame(met).to_csv(out/'colvocoresses-sources.csv',index=False);pd.DataFrame(counts).to_csv(out/'colvocoresses-counts.csv',index=False)
 print(pd.DataFrame(counts).round(2).to_string(index=False))
 pd.DataFrame(allhits).to_csv(out/'colvocoresses-peaks.csv',index=False)
if __name__=='__main__':
 quick();scan()
 if Path('inputs/sensors/corals-0.json').exists():nearest()
