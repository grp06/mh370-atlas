"""Prepare data-driven imagery, diagnostic plots and small data arrays for an offline field atlas."""
from atlas_maps import *
from gibs_review import full
from landscreen import chip
from matplotlib import pyplot as plt
import rasterio as rio,sys
from xml.etree import ElementTree as ET
from itertools import chain
import zlib
path=folder/'earth';path.mkdir(exist_ok=True)
def daily():
 for k in ['aqua','terra','aqua721','terra721','dnb','vis','nir','m11']:
  for day in range(8,15):
   dest=path/f'{k}-{day}.webp'
   if dest.exists():continue
   im=full(k,day) if k in ['aqua','terra','aqua721','terra721','dnb']else Image.open(f'inputs/imagery/v_{k}_{day:02d}.png')
   im=im.convert('RGBA');base=Image.new('RGB',im.size,'#000000');base.paste(im,mask=im.getchannel('A'))
   w=min(608,im.width);base=base.resize((w,int(2.875*w)),Image.Resampling.LANCZOS)
   base.save(dest,quality=85 if w>500 else 93,method=5)
  print(k,flush=True)
def thermal():
 for hour in [0,3,6]:
  d=np.load(f'analysis/grid{hour:02d}.npz');lons=d['lons'];lats=d['lats']
  # Project onto the exact same 72-76 E x -9.5-2 N extent. Nearest cells only.
  W=480;H=1380
  i=np.abs(lons[:,None]-72-(np.arange(W)+.5)[None,:]/120).argmin(0);j=np.abs(lats[:,None]-2+(np.arange(H)+.5)[None,:]/120).argmin(0)
  m=d['bt'][j[:,None],i[None,:]];cm=colors.LinearSegmentedColormap.from_list('cold',['#fff8b0','#96edcd','#37b0bf','#265987','#0f213f'])
  a=cm(np.clip((m-190)/110,0,1),bytes=True)[:,:,:3]
  Image.fromarray(a).save(path/f'ir-{hour}.png')
def earthplate():
 # Show common area without resizing one strip differently from another.
 panels=[('terra-8.webp','Terra','Natural colour'),('aqua-8.webp','Aqua','Natural colour'),('aqua721-8.webp','Aqua','Shortwave infrared'),('nir-8.webp','VIIRS','Near infrared'),('dnb-8.webp','VIIRS','Day/night band'),('ir-0.png','GridSat','Infrared, 00 UTC')]
 w=277;h=round(w*2.875);pad=12
 im=Image.new('RGB',(len(panels)*(w+pad)+pad,h+135),navy);dr=ImageDraw.Draw(im)
 for idx,(file,top,bottom) in enumerate(panels):
  xx=pad+idx*(w+pad);yy=91
  a=Image.open(path/file);a=a.resize((w,h),Image.Resampling.LANCZOS)
  im.paste(a,(xx,yy));dr.text((xx+6,31),top,fill=salt,font=font(28,1),anchor='lm');dr.text((xx+6,65),bottom,fill=blueline,font=font(23),anchor='lm')
  for j,(_,bb) in enumerate(list(areas.items())[:4]):
   l,s,r,t=bb;dr.rectangle([(xx+(l-72)*w/4,yy+(2-t)*w/4),(xx+(r-72)*w/4,yy+(2-s)*w/4)],outline=gold if j<3 else '#c7e8fb',width=2)
  dr.text((xx+w*.5,yy+h+21),['72°–76°E','2°N to 9.5°S','Bands 7 / 2 / 1','I1 / I2 / I1','Night mosaic','Cold tops in yellow'][idx],fill=blueline,font=font(21),anchor='mm')
 im.save(folder/'earthplate.png',optimize=True)
def landimgs():
 q=pd.read_csv('output/landsat-visual-review.csv',dtype={'window':str})
 for key,k in [('20140306',696),('20140322',11),('20140313_146058',67)]:
  a=q[(q.window==key)&(q.order==k)].iloc[0]
  with rio.open(f'inputs/landsat/{key}_B8.tif')as f:
   # Pan cutout retains the measured 101 by 101 samples, enlarged only by nearest-neighbour display.
   im=chip(f,a.x,a.y,50,606);draw=ImageDraw.Draw(im)
   for i,j in [(-1,-1),(-1,1),(1,-1),(1,1)]:
    u,v=303+37*i,303+37*j;draw.line([(u-18*i,v),(u,v),(u,v-18*j)],fill=gold,width=4)
   draw.line([(34,552),(154,552)],fill='white',width=5)
   label(draw,(93,523),'300 m',24,'white','mm',b=1,stroke=2)
   im.save(folder/f'pan-{key[:8]}.png')
 out=Image.new('RGB',(3*606+64,715),navy);d=ImageDraw.Draw(out)
 for i,(day,name,what) in enumerate([('06','6 March   /   Before','Early X window   •   control #696'),('13','13 March   /   After','West of Maldives   •   #67'),('22','22 March   /   After','Early X window   •   #11')]):
  x=16+i*622;d.text((x,28),name,fill=salt,font=font(32,1),anchor='lm')
  d.text((x,73),what,fill=blueline,font=font(27),anchor='lm')
  out.paste(Image.open(folder/f'pan-201403{day}.png'),(x,99))
 out.save(folder/'landplate.png')
def recorders():
 q=pd.read_csv('output/land-station-check.csv')
 a=np.load('analysis/stations.npz')
 fig=plt.figure(figsize=(10.5,3.8),facecolor=navy)
 for i,site in enumerate(['KAAM','DGAR']):
  t=q[(q.day==8)&(q.site==site)&(q.band=='2-7')&(q.half_window_s==30)].iloc[0]
  ax=fig.add_axes([.19,.57-.412*i,.754,.32]);ax.set_facecolor(navy)
  m=int(round(t.expected_sec_utc));u=np.arange(-210,211)
  for dd,c in [(7,'#526e7e'),(9,'#526e7e'),(8,cyan)]:
   ax.plot(u,a[f'{site}_{dd}_2_7'][m+u],color=c,lw=1.0 if dd!=8 else 1.55,alpha=.65 if dd!=8 else 1)
  ax.axvspan(-30,30,fc=gold,alpha=.19);ax.axvline(0,c=gold,lw=1.0,ls='--')
  ax.spines[:].set_visible(False);ax.set_ylim(-8,14)
  ax.set_xlim(-210,210);ax.set_xticks([-180,-120,-60,0,60,120,180])
  ax.set_yticks([-5,0,5,10]);ax.tick_params(colors=blueline,labelsize=8.4,length=1.5)
  ax.grid(axis='y',alpha=.14,color='#99b2be')
  for k in ax.get_xticklabels()+ax.get_yticklabels():k.set_fontproperties(pat(8.6))
  if i==0:ax.set_xticklabels([])
  fig.text(.027,.806-i*.412,site,color=salt,fontproperties=pat(12,1))
  fig.text(.027,.745-i*.412,'Maldives' if i==0 else 'Diego Garcia',color=blueline,fontproperties=pat(9.7))
  fig.text(.027,.675-i*.412,'0'+t.arrival_utc+' UTC',color=gold,fontproperties=pat(9.6,1))
  fig.text(.027,.608-i*.412,str(round(t.percentile_of_matched_windows,1))+' percentile',color=blueline,fontproperties=pat(9.3))
 fig.text(.187,.945,'2–7 Hz   /   dB relative to each record',color=salt,fontproperties=pat(9.5,1))
 fig.text(.602,.945,'8 March',color=cyan,fontproperties=pat(9.4,1));fig.text(.71,.945,'7 & 9 March',color='#95abb6',fontproperties=pat(9.4,1));fig.text(.85,.945,'±30 s',color=gold,fontproperties=pat(9.4,1))
 fig.text(.566,.038,'Seconds from the approximate water-path arrival',color=blueline,ha='center',fontproperties=pat(9.6))
 fig.savefig(folder/'seismic.png',dpi=170);plt.close(fig)
def drift():
 z=np.load('analysis/baarah.npz');glob=np.load('analysis/drift.npz')['trace'][:18,:,:1936]
 d=np.stack([z['extended'],glob],axis=0)
 a=np.where(np.isfinite(d),np.rint((d-np.array([70.,0.])[None,None,:,None])*1000),-32768)
 assert a.max()<32767 and a.min()>=-32768
 (folder/'floats.bin').write_bytes(zlib.compress(a.astype('<i2').tobytes(),9))
 info=[]
 for model,q in [('GLORYS',pd.read_csv('output/alt-drifter-check.csv')),('GlobCurrent',pd.read_csv('output/drifter-check.csv'))]:
  if model=='GLORYS': q=q[q.level_m<1.]
  for k,g in q.groupby('id'):
   info.append(dict(model=model,id=str(k),track=g[['day','lon','lat','simulated_lon','simulated_lat','observed_displacement_km','position_error_km']].round(4).values.tolist()))
 (folder/'drifters.json').write_text(json.dumps(info))
def plots():
 for k in ['locator_depth','locator_tid']:
  im=Image.open(folder/(k+'.png'));im.save(folder/(k+'.webp'),quality=93)
if __name__=='__main__':
 targets={'daily':daily,'thermal':thermal,'earth':earthplate,'land':landimgs,'stations':recorders,'drift':drift,'maps':plots}
 for k,func in targets.items():
  if len(sys.argv)==1 or k in sys.argv:func()
