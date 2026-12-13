"""Fetch strips of March 2014 Landsat 8 over water reached in the drift sensitivity test."""
import json,numpy as np
from pathlib import Path
from landsource import land,source
import landsource
from shapely.geometry import shape
import shapely
from datetime import datetime,timezone
from pyproj import Transformer
def matching(r):
 key=r['scene']; f=next(f for f in json.load(open("inputs/geo/landexpanded.json"))['features']if f['id']==key)
 day=datetime.fromisoformat(f['properties']['datetime'].replace('Z','+00:00'));delta=(day-datetime(2014,3,8,tzinfo=timezone.utc)).total_seconds()/86400.
 z=np.load('analysis/drift.npz')['trace'];t=int(delta);s=delta-t;pos=z[t]*(1-s)+z[t+1]*s;poly=shape(f['geometry']);hit=shapely.contains_xy(poly,*pos);return pos[:,hit]
if __name__=='__main__':
 # Fixed 0.42-degree tiles centered on the densest group of projected positions in each intersecting scene.
 from scipy.spatial.distance import cdist
 out={}
 for key,r in json.load(open(land/'extra.json')).items():
  xy=matching(r).T
  dist=cdist(xy,xy,metric='chebyshev');i=(dist<.21).sum(0).argmax()
  a,b=xy[i];box=[float(a-.21),float(b-.21),float(a+.21),float(b+.21)]
  out[key]={'box':box,'n_proj_in_scene':len(xy),'rough_tile_count':int((dist[i]<.21).sum()),'scene':r['scene']}
  print(key,out[key],flush=True)
  landsource.assets=lambda _:r['assets']
  for band in ['BQA','B8','B5','B6','B9']:source(key,band,box)
 (land/'windows.json').write_text(json.dumps(out,indent=2))
