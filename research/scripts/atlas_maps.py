"""Render georeferenced visual plates for the offline atlas and printable investigation."""
from pathlib import Path
from regions import *
from acoustics import stations,sources
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter
import pandas as pd, matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,colors,patheffects as pe
from matplotlib.font_manager import FontProperties as FP
from matplotlib.patches import Polygon,Rectangle
import shapely
from shapely.geometry import shape
import math
folder=Path('analysis/figures');folder.mkdir(exist_ok=True)
navy='#092638';navy2='#0b2b3c';sea='#103951';ink='#132d3b';muted='#647d86';cyan='#66ebd6';gold='#ffbd66';salt='#eef6f5';paper='#f7f8f4';blueline='#b3d8e5';violet='#e5bffe';terra='#d15b22'
fontroot=Path('/System/Library/Fonts/Supplemental')
fonts=[fontroot/z for z in ['Arial.ttf','Arial Bold.ttf','Georgia.ttf','Georgia Bold.ttf']]
def font(n,v=0):return ImageFont.truetype(str(fonts[v]),n)
def pat(n=10,b=0):return FP(fname=str(fonts[b]),size=n)
def label(d,xy,s,n,colour,anchor='lm',b=0,stroke=3):
 d.text(xy,s,font=font(n,b),fill=colour,anchor=anchor,stroke_fill='#0c293a',stroke_width=stroke)
def project(reg,w,h):
 x0,y0,x1,y1=reg
 return lambda x,y:((x-x0)/(x1-x0)*w,(y1-y)/(y1-y0)*h)
def bathymetry(k='depth'):
 g=np.load('analysis/gebco.npz');z=g['depth'].astype('f')[::-1];ti=g['tid'][::-1]
 if k=='depth':
  pts=[0,350,1200,2200,3200,4500,5650];col=['#bfe7cf','#78c6bd','#3a94a0','#23607b','#15415f','#0c304c','#061d33']
  cmap=colors.LinearSegmentedColormap.from_list('deep',list(zip(np.array(pts)/5650,col)))
  gx,gy=np.gradient(gaussian_filter(z,.85));light=np.clip((gy-gx)/145,-.42,.43)
  rgb=cmap(np.clip(-z/5650,0,1),bytes=True)[:,:,:3]
  a=np.clip(rgb.astype('f')*(1+light[...,None]),0,255).astype('u1');a[z>=0]=[249,239,192]
 else:
  a=np.zeros((*ti.shape,3),'u1');a[:]=[11,37,55];a[ti==11]=[97,234,202];a[ti==16]=[121,142,169];a[ti==44]=[42,85,106];a[ti==0]=[254,225,160]
 im=Image.fromarray(a);bb=(0,120,1440,3300);im=im.crop(bb)
 im.save(folder/('region_'+k+'.webp'),quality=89)
 return im
def locator(mode='depth'):
 im=bathymetry(mode).resize((840,1855),Image.Resampling.LANCZOS);draw=ImageDraw.Draw(im,'RGBA')
 m=project((71,-9.75,77,3.5),*im.size)
 for lon in [72,74,76]:
  u,_=m(lon,0);draw.line([(u,0),(u,im.height)],fill=(200,229,240,34),width=1);label(draw,(u,32),str(lon)+'°E',23,'#cbdee4','mm',stroke=2)
 for lat in [2,0,-2,-4,-6,-8]:
  _,v=m(72,lat);draw.line([(0,v),(im.width,v)],fill=(200,229,240,70 if lat==0 else 32),width=2 if lat==0 else 1);label(draw,(15,v),str(abs(lat))+'°'+('N' if lat>0 else 'S' if lat<0 else ''),22,'#d8e8ed','lm',stroke=2)
 if mode=='depth':
  for f in json.load(open('inputs/geo/pd_files.geojson'))['features']:
   draw.line([m(*v) for v in f['geometry']['coordinates']],fill=cyan,width=7)
 for k,(l,b,r,t) in list(areas.items())[:4]:
  draw.rectangle([m(l,t),m(r,b)],outline=('#abd4e0' if k=='trough' else gold),width=3)
 def point(pt,col,sz=9):
  u,v=m(*pt);draw.ellipse((u-sz,v-sz,u+sz,v+sz),fill=col,outline='#102939',width=3)
 def legend(pt,dx,dy,txt,col,ft=29,weight=1):
  u,v=m(*pt);direction=1 if dx>0 else -1
  draw.line([(u,v),(u+dx,v+dy)],fill=col,width=2)
  label(draw,(u+dx+direction*8,v+dy),txt,ft,col,'lm'if dx>0 else'rm',weight)
  point(pt,col)
 legend(marks['witness'],58,-21,'Kudahuvadhoo',salt,29)
 legend(marks['airport'],66,-5,'Thimarafushi',salt,24,0)
 legend(marks['cross'],-76,72,'Early X',gold,28)
 legend(marks['arrow'],55,-15,'Arrow',gold)
 draw.line([m(*marks[k])for k in ['bracket_north','bracket_south']],fill=gold,width=8)
 legend(marks['bracket_mid'],61,51,'Bracket',gold,28)
 legend(sources['C1'][:2],81,46,'C1 sound',violet,28)
 legend(stations['DGAR'],56,-54,'Diego Garcia',salt,26)
 u,v=m(73.75,-5.40);label(draw,(u,v),'CHAGOS',26,'#ceedfa','mm',1)
 label(draw,(u,v+35),'TROUGH',26,'#ceedfa','mm',1)
 label(draw,(u,v+75),'gazetteer limits',22,'#c7e3ed','mm')
 u,v=m(74.77,1.662);draw.line([(u,v),(u+57,v-85)],fill=cyan,width=2)
 label(draw,(u+61,v-106),'2020 sonar',26,cyan,'mm',1)
 u,v=m(71.42,-9.32);draw.line([(u,v),(u+126,v)],fill=salt,width=4)
 for x in [u,u+126]:draw.line([(x,v-8),(x,v+8)],fill=salt,width=3)
 label(draw,(u+63,v-28),'100 km',22,salt,'mm')
 label(draw,(779,1775),'N',23,salt,'mm',1);draw.polygon([(779,1718),(765,1753),(779,1747),(793,1753)],fill=salt)
 im.save(folder/('locator_'+mode+'.png'),optimize=True)
def base(ax,ext,step=20):
 l,s,r,t=ext;ax.set_facecolor(navy)
 feats=json.load(open('inputs/geo/land.geojson'))['features']
 region=box(*ext)
 for z in feats:
  poly=shape(z['geometry'])
  if not poly.intersects(region):continue
  pt=poly.intersection(region)
  for ch in shapely.get_parts(pt):
   if ch.geom_type!='Polygon':continue
   q=np.array(ch.exterior.coords);ax.fill(q[:,0],q[:,1],c='#315363',ec='#527583',lw=.27,zorder=1)
 for x in range(0,180,step):
  if l<x<r:ax.axvline(x,ls='-',lw=.4,color='#608a9a',alpha=.33,zorder=0)
 for y in range(-80,81,step):
  if s<y<t:ax.axhline(y,ls='-',lw=.4,color='#7197a4',alpha=.54 if not y else .31,zorder=0)
 ax.set_xlim(l,r);ax.set_ylim(s,t);ax.set_xticks([]);ax.set_yticks([]);ax.spines[:].set_visible(False)
def txt(ax,x,y,s,c=salt,n=11,ha='left',v='center',b=0,stroke=True):
 a=ax.text(x,y,s,fontproperties=pat(n,b),color=c,va=v,ha=ha,zorder=10)
 if stroke:a.set_path_effects([pe.withStroke(linewidth=2.8,foreground=navy)])
 return a
def timing():
 fig=plt.figure(figsize=(11.15,5.25),facecolor=navy);ax=fig.add_axes([.0,.0,1,1])
 base(ax,(26,-45,126,23))
 df=pd.read_csv('output/timing-test.csv')
 rings=json.load(open('output/timing-rings.geojson'))['features']
 for feat,c,k in [(rings[0],cyan,'regular'),(rings[1],gold,'logon')]:
  q=np.array(feat['geometry']['coordinates'])
  ax.plot(q[:,0],q[:,1],lw=1.8,color=c,zorder=3)
  if k=='regular':
   a=marks['witness'];row=df[(df.target=='witness')&(df.event==k)&(df.altitude_m==10000)].iloc[0];b=(row.nearest_lon,row.nearest_lat)
  else:
   a=sources['C1'][:2];row=pd.read_csv('output/acoustic-timing.csv').iloc[1];b=(row.nearest_lon,row.nearest_lat)
  xy=np.array([a,*G.npts(*a,*b,55),b])
  ax.plot(*xy.T,lw=1.7,c=c,ls=(0,(4,3)),zorder=4);ax.scatter(*zip(a,b),s=[54,34],c=c,edgecolor=navy,lw=1.1,zorder=5)
 txt(ax,70.9,4.2,'Kudahuvadhoo',cyan,12,'right',b=1)
 txt(ax,72,-4.8,'C1',gold,12,'right',b=1)
 txt(ax,90.5,10.7,'3,887 km',cyan,13,'center',b=1)
 txt(ax,90,-14.1,'3,770 km',gold,13,'center',b=1)
 txt(ax,54.6,-21.3,'Réunion',salt,10,'right')
 ax.scatter([55.55],[-20.9],s=11,c=salt)
 txt(ax,61,-30.3,'I N D I A N    O C E A N','#82a7b5',11,'center',b=0,stroke=False)
 txt(ax,38.,10,'AFRICA','#a4bdc5',10,'center',b=1,stroke=False);txt(ax,78.7,18.8,'INDIA','#aec9d1',10,'center',b=1,stroke=False)
 txt(ax,124.7,-26,'AUSTRALIA','#aec9d1',9.5,'right',b=1,stroke=False)
 for k,c,lab in [(0,cyan,'00:11 UTC'),(1,gold,'00:19 UTC')]:
  y=-16.5-4.4*k
  x=62.2;ax.plot([x,x+3.3],[y,y],lw=2.5,c=c);txt(ax,x+4.6,y,lab,c,10.5,b=1)
 txt(ax,121,-40.1,'10 km altitude   /   WGS 84','#acc6d0',9.5,'right')
 fig.savefig(folder/'timing.png',dpi=180);plt.close(fig)
def coastal():
 fig=plt.figure(figsize=(11.2,5.45),facecolor=navy);ax=fig.add_axes([0,0,1,1])
 base(ax,(57,-11.4,82.5,9.5),5)
 z=np.load('analysis/baarah.npz');fg=z['extended']
 for i,c in enumerate([cyan,'#a7b6ff',gold,'#78b6e0']):
  for q in range(0,484,13):
   t=fg[:,:,i*484+q]
   ax.plot(*t.T,c=c,alpha=.24,lw=.72,zorder=2)
  a=areas[list(areas)[i]];ax.add_patch(Rectangle(a[:2],a[2]-a[0],a[3]-a[1],fc='none',ec=c,lw=1.2,zorder=5))
 for key,c in [('GLORYS16','#f0a9d0')]:
  for q in range(0,864,17):
   a=z[key][:,:,q]
   ax.plot(*a.T,c=c,lw=.8,alpha=.27,zorder=2)
 buoys=pd.read_csv('output/drifter-check.csv')
 for k,v in buoys.groupby('id'):
  ax.plot(v.lon,v.lat,color='#ffffff',lw=2,alpha=.95,zorder=6);ax.plot(v.lon.iloc[-1],v.lat.iloc[-1],'o',c='white',ms=4,zorder=7)
 ax.scatter([73.21162],[6.81616],s=58,marker='o',c='#f8afdc',edgecolor=navy,lw=1.3,zorder=5)
 txt(ax,72.8,7.4,'Baarah',salt,12,'right',b=1)
 txt(ax,79.8,8.4,'Backtracks from offshore','#ffbce4',11,'right',b=1)
 txt(ax,67.2,2.80,'Measured drifter',salt,11,'center',b=1)
 txt(ax,73.72,3.4,'Maldives',salt,11,'center')
 txt(ax,77.05,-5.9,'Chagos Trough','#b6dbff',11,'center',b=1)
 txt(ax,77.05,-8.5,'Southern drifter',salt,11,'center',b=1)
 txt(ax,59,-8.15,'Forward drift   /   17 days',cyan,11,b=1)
 txt(ax,59,-9.45,'Reverse drift   /   16 days','#f8afdc',11,b=1)
 txt(ax,59,-10.55,'GLORYS surface scenarios   •   sampled paths','#abcbd8',9)
 fig.savefig(folder/'coast.png',dpi=168);plt.close(fig)
if __name__=='__main__':
 locator('depth');locator('tid');timing();coastal()
