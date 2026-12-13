import requests, concurrent.futures as cf, json, pathlib,sys
def probe(pair):
 name,u=pair
 try:
  with requests.get(u,stream=True,timeout=30) as r:
   stream=r.iter_content(580); b=next(stream)
   print(name, r.status_code,r.headers.get('Content-Length'),r.headers.get('Content-Type'),b[:120] if b[:4] not in [b'\xff\xd8\xff\xe0',b'\x89PNG'] else 'image',flush=True)
   if 'json' in r.headers.get('Content-Type','') or 'text' in r.headers.get('Content-Type',''):
    if r.ok and int(r.headers.get('content-length','0'))<5000000: pathlib.Path('inputs/geo/'+name+'.txt').write_bytes(b+b''.join(stream))
 except Exception as e:print(name,str(e)[:145],flush=True)
urls={
'earth':'https://earth-search.aws.element84.com/v1/search?collections=landsat-c2-l2&bbox=72.5,-9,76,2&datetime=2014-03-08T00:00:00Z/2014-03-22T23:59:59Z&limit=100',
'planetary':'https://planetarycomputer.microsoft.com/api/stac/v1/search?collections=landsat-c2-l2&bbox=72.5,-9,76,2&datetime=2014-03-08T00:00:00Z/2014-03-22T23:59:59Z&limit=100',
'usgs':'https://landsatlook.usgs.gov/stac-server/search?collections=landsat-c2l1&bbox=72.5,-9,76,2&datetime=2014-03-08T00:00:00Z/2014-03-22T23:59:59Z&limit=100',
'gibs':'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&VERSION=1.1.1&REQUEST=GetMap&LAYERS=MODIS_Terra_CorrectedReflectance_TrueColor&STYLES=&SRS=EPSG:4326&BBOX=74,-1,76,1&WIDTH=900&HEIGHT=900&FORMAT=image/jpeg&TIME=2014-03-08',
'gmrt':'https://www.gmrt.org/services/GridServer/?minlongitude=74&maxlongitude=74.5&minlatitude=-0.5&maxlatitude=0&format=netcdf&resolution=high&layer=topo',
'ncei':'https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/multibeam/MapServer?f=pjson',
'ncei2':'https://gis.ngdc.noaa.gov/arcgis/rest/services/web_mercator/trackline/MapServer?f=pjson',
'arcitem':'https://www.arcgis.com/sharing/rest/content/items/ee4a033b15dd43859ca5f36b181a594d?f=json',
'gebco':'https://www.bodc.ac.uk/data/open_download/gebco/gebco_2025/gebco_2025_tid_geotiff/',
'gmt':'https://oceania.generic-mapping-tools.org/server/earth/earth_gebco/earth_gebco_15s_p/',
'gmt2':'https://oceania.generic-mapping-tools.org/server/earth/',
'gdp':'https://erddap.aoml.noaa.gov/gdp/erddap/info/drifter_6hour_qc/index.json',
'oscar':'https://coastwatch.pfeg.noaa.gov/erddap/info/jplOscar/index.json',
'cop':'https://stac.marine.copernicus.eu/metadata/catalog.stac.json',
'iris':'https://service.iris.edu/fdsnws/station/1/query?network=II&station=DGAR&channel=BH?,HH?,LH?&starttime=2014-03-08&endtime=2014-03-09&level=channel&format=text',
'cmr':'https://cmr.earthdata.nasa.gov/search/granules.json?short_name=AST_L1T&temporal=2014-03-08T00:00:00Z,2014-03-22T23:59:59Z&bounding_box=72.5,-9,76,2&page_size=100',
'gebcosite':'https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid',
'gebcogmt':'https://oceania.generic-mapping-tools.org/gmt_data_server.txt',
}
with cf.ThreadPoolExecutor(7) as e:list(e.map(probe,[(k,v) for k,v in urls.items() if k in ["gmt","gmt2","gdp","arcitem","iris"]]))
