"""Reconstruct the graphics as rough search marks, without assuming that they depict tracks."""
from zipfile import ZipFile
from pathlib import Path
import json,numpy as np,csv
from pyproj import Geod
from shapely.geometry import box,Point,LineString,mapping
from shapely.ops import nearest_points
G=Geod(ellps='WGS84')
def distance(a,b):return G.inv(*a,*b)[2]/1000.
places={r[0]:(r[1],float(r[5]),float(r[4])) for line in ZipFile('inputs/geo/MV.zip').read('MV.txt').decode().splitlines() if len(r:=line.split('\t'))>=6}
witness=places['1337607'][1:];airport=places['8617220'][1:]
ids=['1337607','1337622','7648558','10177621','1337609','1337610','1281842','1337611']
px=[[266,81.5],[284,126],[324.5,149.5],[291.5,248.5],[315,256],[275,276],[301,303.5],[315,351]]
def merc(lat):return np.rad2deg(np.arcsinh(np.tan(np.radians(lat))))
def fit(img,ids,xy):
 xy=np.asarray(xy);p=np.array([places[i][1:] for i in ids])
 A=np.column_stack([np.r_[p[:,0],-merc(p[:,1])],np.repeat(np.eye(2),len(ids),axis=0)])
 scale,x0,y0=np.linalg.lstsq(A,xy.T.flatten(),rcond=None)[0]
 def inv(x,y):
  return (float((x-x0)/scale),float(np.rad2deg(np.arctan(np.sinh(np.radians((y0-y)/scale))))))
 residual=[distance(a,inv(*q)) for a,q in zip(p,xy)]
 return inv,dict(image=img,pixels_per_degree=scale,origin=[x0,y0],rms_km=float(np.sqrt(np.mean(np.square(residual)))),max_error_km=max(residual),control_points=[dict(name=places[i][0],geonames_id=i,pixel=q.tolist(),lonlat=a.tolist(),error_km=e) for i,q,a,e in zip(ids,xy,p,residual)])
invA,calA=fit('HXDmcR0XUAAKf1v.png',ids,px)
invB,calB=fit('HSTMlrlXwAALQIX.png',[*ids[:3],'1337615',*ids[4:]],[[221,148.5],[239,192.5],[279.5,216.5],[265.5,228],[270,322.5],[230,343.5],[256,371],[270,419]])
marks={'cross':invB(251,273.5),'arrow':invA(397.5,243),'bracket_north':invA(462,310),'bracket_south':invA(441,405),'bracket_mid':invA(451.5,357.5),'trough_reference':(73.75410419,-6.00067756),'witness':witness,'airport':airport}
areas={'cross':(72.65,1.0,73.75,1.7),'arrow':(74.0,0.55,74.70,1.25),'bracket':(74.5,-1.15,75.35,0.40),'trough':(73,-9,74.5,-3),'corridor':(72,-9.5,76.5,3)}
if __name__=='__main__':
 for a in [calA,calB]: print(a['image'],a['pixels_per_degree'],a['rms_km'],a['max_error_km'],[round(i['error_km'],2) for i in a['control_points']])
 print('mark | lon lat | from witness km, bearing | distance to charted envelope')
 for k,v in marks.items():
  print(k,*(round(z,4) for z in v),round(distance(witness,v),1),round(G.inv(*witness,*v)[0]%360,1),round(distance(v,nearest_points(Point(*v),box(*areas['trough']))[1].coords[0]),1))
 Path('analysis/regions.json').write_text(json.dumps({'georeference':[calA,calB],'marks':marks,'areas':areas},indent=2))
 features=[]
 def add(k,what,geom):
  features.append({'type':'Feature','properties':{'name':k,'type':what},'geometry':mapping(geom)})
 for k,v in areas.items():add(k,'screening envelope' if k!='trough' else 'gazetteer envelope',box(*v))
 for k,v in marks.items():add(k,'approximate mark' if k not in ('trough_reference','witness','airport') else 'reference location',Point(*v))
 add('bracket','drawing',LineString([marks['bracket_north'],marks['bracket_south']]))
 Path('output/search-areas.geojson').write_text(json.dumps({'type':'FeatureCollection','features':features},indent=2))
 for n in ['cross','arrow','bracket_north','bracket_south','bracket_mid']:assert box(*areas[n.split('_')[0]]).contains(Point(marks[n])),n
