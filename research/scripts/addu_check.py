"""Geographic and temporal checks on a 2014 point shared via a Yahoo Maps link.
The link supplies a viewport and no archived image or independent object coordinate.
"""
from wayback import *
from reef_images import files
from regions import G
from shapely.geometry import box
from scipy.ndimage import gaussian_filter,maximum_filter
from pyproj import Transformer
import pandas as pd,rasterio as rio
from PIL import ImageDraw
from atlas_maps import font,navy,salt,blueline,gold,cyan,label
from shapely import from_geojson,get_parts,union_all,intersection,make_valid
from shapely.geometry import mapping
out=Path('output');fig=Path('analysis/figures')
def audit():
 obj=Point(*addu);viewport=box(*bb)
 entries=[v for f in sorted(root.glob('islands-*.json'))for v in json.loads(f.read_bytes())['features']]
 geos=[shape(a['geometry'])for a in entries]
 i=min(range(len(entries)),key=lambda i:obj.distance(geos[i]));n=nearest_points(obj,geos[i])[1]
 shore=G.inv(*addu,n.x,n.y)[2]
 print('shore',shore,entries[i]['properties'])
 cor=get_parts(get_parts(from_geojson((root/'corals-0.json').read_bytes())))
 o=[make_valid(x)for x in cor if x.envelope.intersects(viewport)];zone=union_all(o)
 pct=100*intersection(viewport,zone).area/viewport.area
 print('centre on mapped reef',zone.covers(obj),'in box',pct)
 rows=[];ct=[]
 for day in files():
  path=root/f'reef-{day}-B8.tif'
  with rio.open(path)as src:
   proj=Transformer.from_crs(4326,src.crs,always_xy=True);l,b,r,t=proj.transform_bounds(*bb)
   y,x=np.indices(src.shape);X,Y=src.transform*(x+.5,y+.5);mask=(X>l)&(X<r)&(Y>b)&(Y<t)
   q=src.read(1)
   with rio.open(root/f'reef-{day}-BQA.tif')as qa:
    j,i=qa.index(*proj.transform(*addu));v=qa.read(1);cloud=(int(v[j,i])>>4)&1
   rows.append(dict(day=day,centre_BQA=int(v[j,i]),cloud_flag=cloud,pan_pixels_centred_in_extent=mask.sum(),min_dn=q[mask].min(),median_dn=np.median(q[mask]),max_dn=q[mask].max(),pan_url=Path(str(path)+'.url').read_text().strip()))
 pd.DataFrame(rows).to_csv(out/'addu-landsat.csv',index=False)
 source=json.load(open(root/'addu-link.json'));source.update(centre_to_shore_m=shore,centre_over_mapped_reef=bool(zone.covers(obj)),pct_viewport_intersecting_reef=pct,interpretation='This is the viewport from a September 2014 link. Yahoo imagery and layer dates unknown.')
 f=[dict(type='Feature',geometry=mapping(g),properties={'name':k,'source':source['post'],'notice':'Reference only. No wreck identification.'})for g,k in [(obj,'View centre'),(viewport,'Linked view')]]
 (out/'addu-window.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=f),indent=2));(out/'addu-source.json').write_text(json.dumps(source,indent=2))
 for k in [10,4073,645,3692]:
  a=np.asarray(composite(k,17,240),float).mean(2);y,x=np.indices(a.shape);scale=40075016*cos(radians(addu[1]))/2**17/256
  X=(x+.5-a.shape[1]/2)*scale;Y=-(y+.5-a.shape[0]/2)*scale
  mask=(abs(X)<record['width_m']/2)&(abs(Y)<record['height_m']/2)
  # Only an inspection of display contrast, using the same operator for all four dates.
  high=gaussian_filter(a,1)-gaussian_filter(a,8)
  keep=(high==maximum_filter(high,7))&mask&(high>20)
  for i in np.argsort(high[keep])[::-1]:
   ct.append(dict(release=k,east_m=X[keep][i],north_m=Y[keep][i],display_contrast=high[keep][i]))
 pd.DataFrame(ct).to_csv(out/'addu-display-peaks.csv',index=False,float_format='%.2f')
 print(pd.DataFrame(ct).groupby('release').size());print(pd.DataFrame(ct).query('release==4073').head(7))
def bracket(im,w,h):
 d=ImageDraw.Draw(im)
 x,y=np.array(im.size)*.5
 for i in [-1,1]:
  for j in [-1,1]:
   x0=x+i*w/2;y0=y+j*h/2
   for c,u in [(navy,8),(gold,4)]:
    d.line([(x0-i*21,y0),(x0,y0),(x0,y0-j*21)],fill=c,width=u)
 return im
def pan(day,r=33):
 with rio.open(root/f'reef-{day}-B8.tif')as src:
  a=src.read(1).astype(float);y,x=np.indices(a.shape)
  i,j=Transformer.from_crs(4326,src.crs,always_xy=True).transform(*addu)
  u,v=~src.transform*(i,j)
  d=a[100-r:101+r,100-r:101+r]
  lo,hi=(31700,35200) if day=='20140322' else (5900,15900)
  im=Image.fromarray(np.uint8(np.clip((d-lo)/(hi-lo)*255,0,255)))
  return im.convert('RGB'),(2*r+1)*15,(u-100.5,v-100.5)
def plate():
 w=552;gap=18;wd=w*3+gap*4;h=2*w+288
 im=Image.new('RGB',(wd,h),navy);draw=ImageDraw.Draw(im)
 def title(x,y,t,info):
  draw.text((x,y),t,font=font(33,1),fill=salt,anchor='lm')
  draw.text((x,y+38),info,font=font(25),fill=blueline,anchor='lm')
 def bar(x,y,metres,sz):
  pos=(x+24,y+w-28);end=(x+24+round(metres*w/sz),y+w-28)
  draw.line((pos,end),fill=navy,width=10);draw.line((pos,end),fill=salt,width=5)
  label(draw,(pos[0],pos[1]-23),f'{metres} m',23,salt,'lm',1,2)
 for i,(key,stamp,sub)in enumerate([(10,'7 Nov 2010','Pre-flight  ·  WorldView-2'),(4073,'19 Sep 2014','15 days after the post  ·  WorldView-2'),(645,'24 Aug 2018','Later view  ·  WorldView-2')]):
  x=gap+i*(w+gap);y=104;title(x,34,stamp,sub)
  panel=composite(key,17,240).resize((w,w),Image.Resampling.LANCZOS)
  im.paste(bracket(panel,record['width_m']*w/480,record['height_m']*w/480),(x,y));bar(x,y,100,480)
 draw.text((gap,y+w+27),'Esri World Imagery Wayback   /   DigitalGlobe   •   480 m across   •   North up',font=font(23),fill=blueline,anchor='lm')
 for i,(day,title0,sub)in enumerate([('20140306','6 Mar 2014','Two days before the loss'),('20140322','22 Mar 2014','The site is under cloud'),('20140407','7 Apr 2014','Thirty days after the loss')]):
  x=gap+i*(w+gap);y=249+w;title(x,y-68,title0,sub)
  a,sz,off=pan(day)
  panel=a.resize((w,w),Image.Resampling.NEAREST)
  # The frame is tied to the exact viewport centre, not the nearest source pixel.
  pad=18
  b=Image.new('RGB',(w+2*pad,w+2*pad))
  u,v=[round(t*w/15*15/sz)for t in off];b.paste(panel,(pad-u,pad-v))
  bracket(b,record['width_m']*w/sz,record['height_m']*w/sz)
  im.paste(b.crop((pad-u,pad-v,pad-u+w,pad-v+w)),(x,y));bar(x,y,200,sz)
 draw.text((gap,h-17),'USGS Landsat 8   /   Panchromatic   •   1,005 m across   •   15 m pixels, cloud contrast adjusted separately',font=font(23),fill=blueline,anchor='lm')
 im.save(fig/'addu.png',optimize=True)
if __name__=='__main__':audit();plate()
