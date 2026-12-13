"""Show two original 15 metre panchromatic chips with the anti-solar bearing and measured dark patch."""
from pathlib import Path
import numpy as np,pandas as pd
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians
from atlas_maps import navy,cyan,salt,blueline,gold,label,font
q=pd.read_csv('output/shadow-test.csv').set_index('index');values=np.load('analysis/shadow-samples.npz')['B8']
def plate():
 im=Image.new('RGB',(1800,993),navy);d=ImageDraw.Draw(im)
 for j,sel in enumerate([1,17]):
  r=q.loc[sel];a=values[sel].astype(float);low,hi=np.percentile(a[a>0],[.5,99.8]);hi=max(hi,low+740);w=804
  img=Image.fromarray(np.uint8(np.clip(255*(a-low)/(hi-low),0,255))).resize((w,w),Image.Resampling.NEAREST)
  x=48+900*j;y=107;im.paste(img,(x,y))
  label(d,(x,44),('22 March   /   Sample 58' if j==0 else '13 March   /   Sample 299'),36,salt,b=1,stroke=0)
  label(d,(x,83),('4.3186°S   72.1635°E' if j==0 else f'{r.lat:.4f}°N   {r.lon:.4f}°E')+'     ·     15 m pixels',26,blueline,stroke=0)
  u=x+w//2;v=y+w//2;rad=radians(r.antisolar_azimuth)
  for t in range(36,333,27):
   d.line((u+sin(rad)*t,v-cos(rad)*t,u+sin(rad)*(t+16),v-cos(rad)*(t+16)),fill=salt,width=4)
  def circle(x0,y0,r,c):
   d.ellipse((x0-r-1,y0-r-1,x0+r+1,y0+r+1),outline='#0a2333',width=7);d.ellipse((x0-r,y0-r,x0+r,y0+r),outline=c,width=4)
  circle(u,v,32,gold);circle(u+r.shadow_dx_px*4,v+r.shadow_dy_px*4,29,cyan)
  label(d,(x+24,y+w-50),'500 m',24,salt,stroke=2);d.line((x+24,y+w-25,x+24+4*500/15,y+w-25),fill=salt,width=5)
  label(d,(x,951),f'{r.darkest_m:.0f} m to dark patch     ·     {r.separation_deg:.1f}° from expected direction',27,cyan,stroke=0)
 im.save('analysis/figures/shadows.png')
if __name__=='__main__':plate()
