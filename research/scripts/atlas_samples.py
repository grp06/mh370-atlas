"""Assemble original 16-bit samples and a small, source-linked catalogue for the atlas."""
from pathlib import Path
import numpy as np,pandas as pd,json,base64,zlib
out=Path('output')
def image_catalog():
 sizes={'open':101,'drift':101,'shadow':201,'colvo':201};dest={};binary={};source=[];dirs=Path('analysis')
 urls=pd.read_csv(out/'landsat-crop-index.csv',dtype={'window':str});index=urls[urls.band=='B8'].set_index('window').url.to_dict()
 for k,fn,csv in [('open','landsat-samples','landsat-visual-review'),('drift','landsat-drift-samples','landsat-drift-samples'),('shadow','shadow-samples','shadow-test'),('colvo','colvocoresses-samples','colvocoresses-review')]:
  data=pd.read_csv(out/(csv+'.csv'),dtype=dict(window=str));v=np.load(dirs/(fn+'.npz'))['B8'];assert v.shape==(len(data),sizes[k],sizes[k])
  binary['chip_'+k]=base64.b64encode(zlib.compress(v.astype('<u2',copy=False).tobytes(),7)).decode()
  rows=[]
  for i,r in data.iterrows():
   if k=='open':
    url=index[r.window];day=r.window[:8];z=dict(order=int(r.order),window=r.window,area=int(r.area_pixels),before=day<'20140308')
   elif k=='drift':
    url=next(u for u in index.values()if '_'+str(r.pathrow)+'_' in u);day=r.date[:10].replace('-','');z=dict(model=r.model,trial=int(r.trial),reg=r.region,n=int(r.n_peaks),good=round(r.pct_2720,1));assert r.row==i
   elif k=='shadow':
    url=r.url;day=r.scene.split('_')[3];z=dict(sample=int(r.sample_row),reg=r.region,dx=int(r.shadow_dx_px),dy=int(r.shadow_dy_px),d=round(r.darkest_m),sun=round(r.sun_azimuth,1),anti=round(r.antisolar_azimuth,1),diff=round(r.separation_deg,1),az=round(r.darkest_azimuth,1));assert r['index']==i
   elif k=='colvo':
    url=r.url;day='20140322';z=dict(sample=i+1,reg='reef',area=int(r.area_pixels),dx=int(r.shadow_dx_px),dy=int(r.shadow_dy_px),d=round(r.darkest_m),sun=round(r.sun_azimuth,1),anti=round(r.antisolar_azimuth,1),diff=round(r.separation_deg,1),az=round(r.dark_azimuth,1));assert r.site_index==i
   if url not in source:source.append(url)
   pixels=v[i];q=pixels[pixels>0];lo,hi=np.percentile(q,[.5,99.8]);hi=max(float(hi),float(lo)+740)
   rows.append(dict(i=i,lon=round(r.lon,6),lat=round(r.lat,6),date=day[6:].lstrip('0')+' March 2014',src=source.index(url),lo=int(lo),hi=int(hi),**z))
  dest[k]=rows
 dest['urls']=source
 return dest,binary
