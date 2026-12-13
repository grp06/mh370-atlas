"""Directional shadow check for every compact peak at the Colvocoresses study site. The test alone cannot classify a pixel."""
from colvo_study import *
from pyproj import Geod
from math import degrees,atan2
from scipy import ndimage as nd
import re
g=Geod(ellps='WGS84')
def mtl(day):
 return {k:v.strip().strip('"')for k,v in re.findall(r'^\s*([A-Z][A-Z0-9_]+) = (.*?)$',(root/(day+'-MTL.txt')).read_text(),flags=re.M)}
def collect():
 d=pd.read_csv(out/'colvocoresses-peaks.csv');rows=[];chips=[];sheets=[];variants=[]
 yy,xx=np.mgrid[-100:101,-100:101];rr=np.hypot(xx,yy)
 for day in ds0:
  a,t,c=get(day,'pad');tf=Transformer.from_crs(c,4326,always_xy=True)
  mat=mtl(day);sun=float(mat['SUN_AZIMUTH']);anti=(sun+180)%360;url=Path(str(root/(day+'-pad.tif'))+'.url').read_text()
  group=d[d.day==int(day)]
  for i,r in enumerate(group.to_dict('records')):
   x,y=r['col'],r['row'];q=a[y:y+201,x:x+201];assert q.shape==(201,201)and q.min()>0
   e,n=t*(x+100.5,y+100.5);pos=tf.transform(e,n);assert abs(pos[0]-r['lon'])<1.e-6
   image=nd.gaussian_filter(q.astype(float),2.3)
   j,k=np.unravel_index(np.argmin(np.where((rr>11)&(rr<60),image,np.inf)),image.shape)
   u,v=k-100,j-100;direc,_,dist=g.inv(*pos,*tf.transform(e+15*u,n-15*v))
   diff=abs((direc-anti+180)%360-180);delta=np.median(q[(rr>11)&(rr<60)])-image[j,k]
   comp={name:abs((direc-anti-theta+180)%360-180) for name,theta in [('aligned',0),('reverse',180),('right',90),('left',-90)]}
   item=dict(**r,site_index=i,scene_utc=mat['SCENE_CENTER_TIME'],scene=mat['LANDSAT_PRODUCT_ID'],epsg=c.to_epsg(),easting=e,northing=n,sun_azimuth=sun,sun_elevation=float(mat['SUN_ELEVATION']),antisolar_azimuth=anti,dark_azimuth=direc%360,darkest_m=dist,shadow_dx_px=u,shadow_dy_px=v,separation_deg=diff,drop_dn=delta,**{l+'_10':a<=10 for l,a in comp.items()},url=url)
   rows.append(item)
   if day=='20140322':
    chips.append(q)
    for outer in [40,60,90]:
     for sigma in [1.4,2.3,3.5]:
      sm=nd.gaussian_filter(q.astype(float),sigma)
      row,col=np.unravel_index(np.argmin(np.where((rr>11)&(rr<outer),sm,np.inf)),sm.shape)
      az,_,range_m=g.inv(*pos,*tf.transform(e+15*(col-100),n-15*(row-100)))
      ang=abs((az-anti+180)%360-180);variants.append(dict(site_index=i,sigma_px=sigma,outer_px=outer,distance_m=range_m,diff_deg=ang,aligned_10=ang<=10))
 result=pd.DataFrame(rows);result.to_csv(out/'colvocoresses-shadows.csv',index=False,float_format='%.7f')
 sensitivity=pd.DataFrame(variants);sensitivity.to_csv(out/'colvocoresses-sensitivity.csv',index=False,float_format='%.7f')
 print(result.groupby('day')[['aligned_10','reverse_10','left_10','right_10']].sum().to_string())
 print(sensitivity.groupby(['outer_px','sigma_px']).aligned_10.sum().unstack().to_string())
 a=result[result.day==20140322].copy();a.to_csv(out/'colvocoresses-review.csv',index=False,float_format='%.7f')
 print('first',chips[0][100,100]);print(a.sort_values('separation_deg')[['site_index','area_pixels','drop_dn','height_DN','separation_deg','darkest_m']].head(4).round(2).to_string(index=False))
 np.savez_compressed('analysis/colvocoresses-samples.npz',B8=np.stack(chips))
 sheet=Image.new('RGB',(8*151,8*154),'#092638');draw=ImageDraw.Draw(sheet)
 for i,v in enumerate(chips):
  q=v[30:-30,30:-30];l,h=np.percentile(q,[.5,99.7]);x=i%8*151;y=i//8*154
  sheet.paste(Image.fromarray(np.uint8(255*np.clip((q.astype(float)-l)/max(800,h-l),0,1))),(x,y))
  draw.text((x+2,y+1),str(i+1),fill='#ffbd66',stroke_width=1,stroke_fill='#092638')
  for u in [-1,1]:draw.line((x+70+u*7,y+70,x+70+u*13,y+70),fill='#ffbd66',width=1)
 sheet.save('analysis/colvo-sheet.jpg',quality=92)
if __name__=='__main__':collect()
