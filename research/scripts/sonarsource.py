from geosources import *
import sys, os, numpy as np, gzip, urllib.parse as up
from bs4 import BeautifulSoup as BS
from shapely.geometry import shape,Point,box
from shapely.ops import nearest_points
from regions import marks,areas,distance
files={a['href'].split('/')[-1]:a['href'].replace('http://','https://') for a in BS(open('inputs/geo/pd_archive.html').read(),'html.parser').select("a[href]") if 'data.ngdc.noaa.gov/platforms' in a['href']}
def read(k):return json.load(open(folder/(k+'.geojson')))['features']
def minimal(g,m):
 return distance(*[p.coords[0] for p in nearest_points(g,Point(m))])
if __name__=='__main__':
 poly=shape(read("pd_poly")[0]["geometry"]);line=shape(read("pd_lines")[0]["geometry"])
 for k,v in marks.items():print(k,'inside polygon',poly.contains(Point(v)), 'line km',round(minimal(line,v),2), 'polygon km',round(minimal(poly,v),2))
 for k,v in areas.items():
  b=box(*v);print(k,'coverage km2 approx',round(poly.intersection(b).area*12300))
 near=sorted([(minimal(shape(f["geometry"]),marks['cross']),f['properties']['DATA_FILE'].split('/')[-1],shape(f["geometry"]).bounds)for f in read('pd_files')])
 print(near[:4])
 urls={k:v for k,v in files.items() if k.endswith(('.pdf','.xml.gz','PD20T201.txt'))}
 start=near[0][1]; chosen=next(k for k in files if k.startswith(start[:18]));urls[chosen]=files[chosen]
 print(urls,flush=True)
 batch(urls)
