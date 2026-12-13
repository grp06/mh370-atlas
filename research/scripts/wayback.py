"""Compare small samples of public Esri Wayback releases. Release dates never substitute for acquisition dates."""
from addu_sources import *
from math import asinh,tan,radians,pi,cos
from PIL import Image
from datetime import timezone
import math,numpy as np
config=json.loads((root/'wayback.json').read_bytes())
def uv(z,xy=addu):
 x,y=xy;return (x+180)/360*2**z,(1-asinh(tan(radians(y)))/pi)/2*2**z
def pointmeta(key,z):
 it=config[str(key)]
 return it['metadataLayerUrl']+'/'+str(23-z)+'/query?'+urlencode(dict(f='json',where='1=1',outFields='*',geometry=json.dumps(dict(spatialReference={'wkid':4326},x=addu[0],y=addu[1]),separators=(',',':')),returnGeometry='false',geometryType='esriGeometryPoint',spatialRel='esriSpatialRelIntersects'))
def tile(key,z,u,v):
 return config[str(key)]['itemURL'].format(level=z,row=v,col=u)
def task(keys,z):
 q={};u,v=map(int,uv(z))
 for key in keys:
  q[f'wb-meta-{key}-{z}.json']=pointmeta(key,z)
  q[f'wb-{key}-{z}-{u}-{v}.jpg']=tile(key,z,u,v)
 cmd(q,3)
 for k in q:
  if k.endswith('jpg')and (root/k).exists():
   try:
    im=Image.open(root/k);print(k,im.size,np.std(np.array(im)),hashlib.sha256((root/k).read_bytes()).hexdigest()[:11],flush=True)
   except Exception as e:print(str(e)[:80])
  elif (root/k).exists():
   d=json.loads((root/k).read_bytes());print(k,str(d.get('features',d.get('error')))[:330],flush=True)
def more(key,z,m=245):
 u,v=uv(z);r=m/(40075016*cos(radians(addu[1]))/2**z)
 q={}
 for i in range(math.floor(u-r),math.floor(u+r)+1):
  for j in range(math.floor(v-r),math.floor(v+r)+1):
   q[f'wb-{key}-{z}-{i}-{j}.jpg']=tile(key,z,i,j)
 cmd(q,3)
def composite(key,z,m=245):
 u,v=uv(z);scale=40075016*cos(radians(addu[1]))/2**z/256
 r=m/scale;i0=math.floor(u-r/256);j0=math.floor(v-r/256)
 n=math.floor(u+r/256)-i0+1;l=math.floor(v+r/256)-j0+1
 im=Image.new('RGB',(256*n,256*l),'black')
 for i in range(n):
  for j in range(l):
   f=root/f'wb-{key}-{z}-{i+i0}-{j+j0}.jpg';im.paste(Image.open(f).convert('RGB'),(256*i,256*j))
 x=(u-i0)*256;y=(v-j0)*256
 return im.crop((round(x-r),round(y-r),round(x+r),round(y+r)))
if __name__=='__main__':
 task([int(v) for v in sys.argv[2:]],int(sys.argv[1]))
