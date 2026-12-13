"""Cartographic backdrop for the rotating globe. Data layers only, north up."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests, numpy as np, rasterio as rio
from PIL import Image
from scipy.ndimage import gaussian_filter
cache=Path('.cache')
cache.mkdir(exist_ok=True)
base='https://oceania.generic-mapping-tools.org/server/earth/earth_gebco/earth_gebco_03m_p/'
lights='https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144897/BlackMarble_2016_3km_gray.jpg'
def fetch(url):
    dest=cache/url.split('/')[-1]
    if not dest.exists():
        r=requests.get(url,timeout=90)
        r.raise_for_status()
        dest.write_bytes(r.content)
        print(dest,len(r.content),flush=True)
    return dest
def terrain():
    names=[base+lat+lon+'.earth_gebco_03m_p.jp2' for lat in ['N00','S90'] for lon in ['W180','W090','E000','E090']]
    a=fetch(names[0])
    with rio.open(a) as f: print(f.shape,f.bounds,f.dtypes,f.scales,f.offsets,flush=True)
    with ThreadPoolExecutor(3) as pool:paths=list(pool.map(fetch,names+[lights]))
    tiles=[]
    for path in paths[:-1]:
        with rio.open(path) as f:tiles.append(f.read(1).astype('f')*f.scales[0]+f.offsets[0])
    z=np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])])
    print(z.shape,np.percentile(z,[0,5,50,95,100]))
    Image.MAX_IMAGE_PIXELS=100000000
    l=np.asarray(Image.open(paths[-1]).convert('L').resize((z.shape[1],z.shape[0]),Image.Resampling.LANCZOS))
    np.savez(cache/'world.npz',z=z,l=l)
if __name__=='__main__' and not (cache/'world.npz').exists():terrain()
def render():
    raw=np.load(cache/'world.npz')
    z=raw['z'];light=raw['l'].astype('f')/255
    palette=np.array([[3,10,27],[4,17,39],[6,28,53],[9,43,73],[13,63,96],[23,87,115],[47,123,141],[66,154,165],[31,63,76],[40,76,94],[55,91,111],[96,136,151],[173,199,208]])
    levels=[-9000,-6000,-4700,-3600,-2400,-950,-200,-20,0,350,1100,3200,6300]
    # Emboss only measured elevation differences at three spatial scales.
    shade=np.zeros_like(z)
    for sigma,contrast in [(.65,1.25),(2.5,1.1),(10,.9)]:
        gy,gx=np.gradient(gaussian_filter(z,sigma))
        shade+=contrast*np.tanh((.85*gx+gy)/380)
    shade=np.clip(1+shade,.32,2.3)
    shore=gaussian_filter((z>=0).astype('f'),1.1)
    shine=np.maximum(0,light-.042)**.85
    glow=gaussian_filter(shine,2)*.85+gaussian_filter(shine,9)*.38
    pixels=np.zeros((*z.shape,3),'u1')
    for c in range(3):
        a=np.interp(z,levels,palette[:,c]).astype('f')*shade
        a+=(shine*[410,300,175][c]+glow*[206,115,51][c])
        a+=shore*(1-shore)*[130,205,235][c]
        pixels[:,:,c]=np.clip(a,0,255)
    im=Image.fromarray(pixels)
    im.save('public/media/earth.webp',quality=89,method=5)
    im.resize((3600,1800),Image.Resampling.LANCZOS).save('public/media/earth-small.webp',quality=89)
    im.crop((4050,780,6500,2800)).resize((870,700)).save('.cache/preview.jpg',quality=93)
if __name__=='__main__':render()
