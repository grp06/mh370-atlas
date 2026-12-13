"""Agassiz 1903 printed page 31. Read from the scanned sounding table on PDF page 63, not the OCR heading."""
import numpy as np,pandas as pd
from regions import G,distance,marks
from sonar_grid import rotate
import rasterio as rio
from pathlib import Path
import pymupdf as pdf
r=pd.read_csv('output/unbinned-groups.csv').iloc[:2]
src='https://epic.awi.de/id/eprint/38651/1/agassiz-1908.pdf#page=63'
dt=pdf.open('inputs/geo/amra.pdf')
dt[62].get_pixmap(matrix=pdf.Matrix(3.8,3.8),clip=pdf.Rect(66,250,458,421)).save('analysis/figures/amra-1902.png')
rows=[]
g=np.load('analysis/gebco.npz')
with rio.open('output/maps/PD20T201-depth-25m.tif')as ds:
 for num,lat,lon,z in [(24,104,26,987),(25,94,24,1078),(26,79,22,1130),(27,64,20,1086),(28,57,18.5,899)]:
  ll=73+lon/60,lat/60;az,_,d=G.inv(*marks['cross'],*ll)
  xy=(d*np.sin(np.radians(az)),d*np.cos(np.radians(az)));y,x=ds.index(*xy)
  v=next(ds.sample([xy],masked=True))[0]
  ind=(int((ll[1]+10)*240),int((ll[0]-71)*240))
  rows.append(dict(num=num,date='1902-01-02',lon=ll[0],lat=ll[1],fathoms=z,depth_m=z*1.8288,gebco_cell_depth_m=-int(g['depth'][ind]),gebco_source=g['tid'][ind],pressure_drop_depth_m=float(v) if not np.ma.is_masked(v) else None,to_U01_km=distance(ll,(r.iloc[0].lon,r.iloc[0].lat)),to_U02_km=distance(ll,(r.iloc[1].lon,r.iloc[1].lat)),url=src))
q=pd.DataFrame(rows);q.to_csv('output/amra-soundings.csv',index=False);print(q.iloc[:,:11].round(2).to_string(index=False))
