from wide_review import *
from regions import marks
from sonar_grid import C,S
from rasterio import open as ropen
from rasterio.transform import Affine
from rasterio.crs import CRS
from rasterio.windows import Window
from pyproj import Transformer
from pathlib import Path
import shapely.geometry as geom
def export_survey():
 bounds=tilebounds()
 x0=int(min(a for a,b in bounds.values()));x1=int(max(b for a,b in bounds.values()))+1
 y0=0;y1=0
 for f in bounds:
  with np.load(f)as a:
   r=a['row'];y0=min(y0,int(r.min()));y1=max(y1,int(r.max())+1)
 print('grid',x0,x1,y0,y1,flush=True)
 lon,lat=marks['cross'];crs=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +ellps=WGS84 +units=m +no_defs')
 t=Affine(C,-S,0,S,C,0)*Affine.translation(x0*25,y1*25)*Affine.scale(25,-25)
 # Physical grid coordinates are measured from the exact hand-drawn cross reference on WGS 84.
 u,v=~t*(0,0);assert np.allclose([u,v],[-x0,y1])
 profile=dict(driver='GTiff',width=x1-x0,height=y1-y0,crs=crs,transform=t,compress='deflate',tiled=True,blockxsize=256,blockysize=256,sparse_ok=True,bigtiff='IF_SAFER',num_threads='2')
 files=[('depth',1,'float32',-9999.,3),('echo',1,'int16',-32768,2),('coverage',2,'uint16',0,2)]
 for key,num,dt,fill,pred in files:
  with ropen(f'output/maps/PD20T201-{key}-25m.tif','w',count=num,dtype=dt,nodata=fill,predictor=pred,**profile)as dst:
   dst.update_tags(credit='Caladan Oceanic and NOAA NCEI. 63 Pressure Drop processed EM124 GSF files. Independent analysis.',description='25 m bins, empty cells are nodata. Spatial resolution depends on depth, beam width and navigation error. Not for navigation.')
   for i,labelname in enumerate({'depth':['Mean depth metres positive down, MSL'],'echo':['Mean relative echo in tenths dB, normalized per file and angle'],'coverage':['Accepted returns','Ping records with accepted returns']}[key]):dst.set_band_description(i+1,labelname)
   for x in range(x0,x1,1536):
    end=min(x+1536,x1);g=assemble(x,end,bounds)
    vals={'depth':[g['dep']],'echo':[np.rint(g['norm']*10)],'coverage':[g['n'],g['pings']]}[key]
    ymax=min(y1,g['bnds'][3]//25);ymin=max(y0,g['bnds'][1]//25);a=np.stack(vals)[:,ymin-g['bnds'][1]//25:ymax-g['bnds'][1]//25,:][:,::-1]
    a=np.where(np.isfinite(a),a,fill).astype(dt)
    dst.write(a,window=Window(x-x0,y1-ymax,end-x,ymax-ymin))
  print('done',key,flush=True)
 # Check occupied depth cells, total accepted returns and the nearest cell to the reference.
 with ropen('output/maps/PD20T201-coverage-25m.tif') as d:
  n=0;count=0;minrange=1e6
  for _,w in d.block_windows(1):
   a=d.read(1,window=w);n+=a.sum();count+=(a>0).sum()
   if a.any():
    j,i=np.nonzero(a);U=i+w.col_off+.5+x0;V=y1-(j+w.row_off+.5);minrange=min(minrange,np.hypot(U,V).min()*25)
  print('verification',n,count,minrange)
  assert int(n)==17188781 and int(count)==4178923
 with ropen('output/maps/PD20T201-depth-25m.tif')as d:
  assert sum(int(np.sum(d.read(1,window=w)>0))for _,w in d.block_windows(1))==count
  tr=Transformer.from_crs(4326,d.crs,always_xy=True)
  q=pd.read_csv('output/sonar-visual-review.csv');X,Y=tr.transform(q.lon,q.lat)
  d0=np.array([v[0]for v in d.sample(zip(X,Y))]);assert np.max(abs(q.depth_m-d0))<.05
  print('30 depths sampled from exported WGS84-positioned grid')
if __name__=='__main__':export_survey()
