import json,requests,concurrent.futures as cf
from pathlib import Path
folder=Path('inputs/geo')
base=json.load(open(folder/'arcitem.txt'))['url']
def fetch(pair):
 name,args=pair
 if (folder/name).exists():return
 try:
  url=params=None
  if isinstance(args,str):url=args
  else:url,params=args
  r=requests.get(url,params=params,timeout=60)
  print(name,r.status_code,len(r.content),str(r.content[:80]),flush=True)
  if r.ok and len(r.content)>0:
   (folder/name).write_bytes(r.content)
   (folder/(name+'.url')).write_text(r.url)
 except Exception as e:print(name,str(e)[:140],flush=True)
def batch(d,n=5):
 with cf.ThreadPoolExecutor(n) as e:list(e.map(fetch,d.items()))
if __name__=="__main__":
 urls={p+'.jp2':'https://oceania.generic-mapping-tools.org/server/earth/earth_gebco/earth_gebco_15s_p/'+p+'.earth_gebco_15s_p.jp2' for p in ['S10E070','N00E070']}
 urls.update({
 'multibeam_info.json':base+'/0?f=json',
 'pangaea969313.tsv':'https://doi.pangaea.de/10.1594/PANGAEA.969313?format=textfile',
 'gebcogrid.html':'https://www.gebco.net/data-products/gridded-bathymetry-data',
 'gisroot.json':'https://gis.ngdc.noaa.gov/arcgis/rest/services?f=pjson',
 'ncei_wm.json':'https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator?f=pjson',
 'ncei_gis.json':'https://gis.ngdc.noaa.gov/arcgis/rest/services/marine?f=pjson',
 'drifter_A.csv':'https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,ve,vn,drogue_lost_date&latitude%3E=-1&latitude%3C=1&longitude%3E=74&longitude%3C=76&time%3E=2014-03-01T00:00:00Z&time%3C=2014-04-01T00:00:00Z',
 'oscar.json':'https://coastwatch.pfeg.noaa.gov/erddap/info/jplOscar/index.json',
 'dgar.mseed':'https://service.iris.edu/fdsnws/dataselect/1/query?net=II&sta=DGAR&loc=00&cha=BHZ&starttime=2014-03-07T23:00:00&endtime=2014-03-08T04:00:00',
 'quakes.json':'https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2014-03-07T22:00:00&endtime=2014-03-08T04:00:00&minmagnitude=4',
 'gebcowms.xml':'https://wms.gebco.net/mapserv?request=GetCapabilities&service=WMS&version=1.3.0',
 'gmrt_swaths.txt':'https://www.gmrt.org/services/GridServer/',
 'gmrt_api.txt':'https://www.gmrt.org/services/',
 'gibs.xml':'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities',
 })
 batch(urls)
