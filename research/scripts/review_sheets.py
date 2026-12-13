from wide_review import *
from PIL import Image,ImageDraw,ImageFont
from landscreen import source,chip
import rasterio as rio
import matplotlib as mpl
from scipy.ndimage import gaussian_filter
from pathlib import Path
out=Path('analysis/tiles');out.mkdir(exist_ok=True)
def font(n):
 for f in ['/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Helvetica.ttc','/System/Library/Fonts/SFNS.ttf']:
  if Path(f).exists():return ImageFont.truetype(f,n)
 return ImageFont.load_default(size=n)
def package(images,w,h,nx,ny,target):
 for k in range(0,len(images),nx*ny):
  batch=images[k:k+nx*ny];canvas=Image.new('RGB',(w*nx,h*((len(batch)+nx-1)//nx)),(11,28,43));draw=ImageDraw.Draw(canvas)
  for i,(im,title)in enumerate(batch):
   x,y=i%nx*w,i//nx*h;canvas.paste(im,(x+1,y+22));draw.text((x+5,y+3),title,font=font(12),fill='#e8eff2')
  canvas.save(out/f'{target}{k//(nx*ny)+1}.jpg',quality=92)
def land():
 df=pd.read_csv('output/landsat-triage.csv',dtype={'window':str});df=df[df.tiny|df.linear].copy()
 images=[]
 for label,sub in df.groupby('window'):
  with rio.open(source/(label+'_B8.tif'))as a:
   for i,r in sub.iterrows():
    im=chip(a,r.x,r.y,63,146)
    tag=label[12:15]+('a' if label.endswith('_alt') else '') if len(label)>8 else '059'
    images.append((im,f'{label[6:8]} / {tag}    #{r.order}'))
 package(images,148,169,8,5,'landsat')
 df.to_csv('output/landsat-visual-review.csv',index=False)
def rgb(a,lim,cmap,scale=156):
 z=mpl.colormaps[cmap](np.clip((a-lim[0])/(lim[1]-lim[0]),0,1))
 z[~np.isfinite(a),:3]=[.60,.65,.68]
 return Image.fromarray((z[:,:,:3][::-1]*255).astype('u1')).resize((scale,scale),Image.Resampling.NEAREST)
def make():
 bounds=tilebounds();q=pd.read_csv('output/all-sonar-relief.csv');q=q[(q.both)].copy()
 q['id']=['W%02d'%(i+1)for i in range(len(q))]
 fs=pd.read_csv('output/flagged-return-groups.csv')
 fs['id']=['F%03d'%(i+1)for i in range(len(fs))]
 flag=pd.concat([pd.read_csv(f)for f in p.glob('*-flagged.csv')],ignore_index=True)
 imgs={};fgs={};gross=[]
 for tile in range(14):
  lo=-6000+tile*1500;hi=lo+1500
  g=assemble(lo-40,hi+40,bounds)
  x,y,ext=img(g);d=g['dep'];a=g['norm'];r=blur(d,3.5)-blur(d,.8)
  gy,gx=np.gradient(blur(d,.88));rel=(gy+.6*gx)/25
  select=q[q.tile==tile]
  for _,t in select.iterrows():
   i=np.argmin(abs(y-t.y_m));j=np.argmin(abs(x-t.x_m));wid=21
   sl=np.s_[i-wid:i+wid+1,j-wid:j+wid+1];mask=np.isfinite(d[sl])
   h=max(t.core_m,3)
   im=Image.new('RGB',(3*151,150),'#162939')
   for k,(src,scale,cm) in enumerate([(rel,(-.23,.23),'gray'),(r,(-h,h),'RdBu_r'),(a,(-12,12),'magma')]):
    z=rgb(np.where(mask,src[sl],np.nan),scale,cm,150)
    ImageDraw.Draw(z).ellipse((65,65,85,85),outline='#38edc8',width=1);im.paste(z,(151*k,0))
   imgs[t.id]=(im,f'{t.id}  {"rise" if t.sign==1 else "low"}    {t.r_from_cross_km:.0f} km    {t.depth_m:.0f} m    {t.core_m:.1f} m    {t.echo_change_db:+.1f} dB')
  for _,t in fs[(fs.x>=lo*25)&(fs.x<hi*25)].iterrows():
   i=np.argmin(abs(y-t.y));j=np.argmin(abs(x-t.x));wid=14
   sl=np.s_[i-wid:i+wid+1,j-wid:j+wid+1];v=d[sl];mask=np.isfinite(v)
   limit=max(4,np.nanpercentile(abs(r[sl]),92));z=rgb(np.where(mask,r[sl],np.nan),(-limit,limit),'RdBu_r',140)
   draw=ImageDraw.Draw(z);adj=flag[(abs(flag.x-t.x)<350)&(abs(flag.y-t.y)<350)]
   for u in adj.itertuples():
    px=70+(u.x-x[j])/25*140/29;py=70-(u.y-y[i])/25*140/29;draw.ellipse((px-1,py-1,px+1,py+1),fill='#201024')
   draw.ellipse((60,60,80,80),outline='#009876',width=1)
   fgs[t.id]=(z,f'{t.id}  #{int(t.segment)}  {int(t.pings)}p')
   yy,xx=np.mgrid[-wid:wid+1,-wid:wid+1];dist=np.hypot(xx,yy)
   close=(dist<2);ring=(dist>3)&(dist<7)&mask
   if ring.sum()<12:continue
   M=np.column_stack([xx[ring],yy[ring],np.ones(ring.sum())]);beta=np.linalg.lstsq(M,v[ring],rcond=None)[0];delta=beta[2]+xx*beta[0]+yy*beta[1]-v
   core=delta[mask&close];ang=np.degrees(np.arctan(np.hypot(*beta[:2])/25.))
   gross.append(dict(id=t.id,n_valid_cells_near_center=len(core),valid_raised_vs_plane_m=np.nanmedian(core) if len(core)else np.nan,annulus_mad_m=median_abs_deviation(delta[ring],scale='normal'),slope_deg=ang,ignored_median_vs_plane_m=beta[2]-t.depth_m,other_ignored_points_nearby=len(adj)-t.n))
 package([imgs[k]for k in sorted(imgs)],455,174,3,5,'sonar')
 package([fgs[k]for k in sorted(fgs)],142,164,8,5,'ignored')
 print(len(imgs),len(fgs))
 q.to_csv('output/sonar-visual-review.csv',index=False)
 fs.merge(pd.DataFrame(gross),how='left',on='id').to_csv('output/flagged-context.csv',index=False)
if __name__=='__main__':land();make()
