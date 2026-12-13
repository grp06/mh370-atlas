from geosources import *
from bs4 import BeautifulSoup as BS
from urllib.parse import urljoin
q={}
for k in ['depth','tid']:
 s=BS(open(folder/(k+'_cat.txt')).read(),'html.parser')
 link=next(a['href'] for a in s.select('a[href]') if '.nc.html' in a['href'])
 q[k+'_dds.txt']=link[:-5]+'.dds';q[k+'_das.txt']=link[:-5]+'.das'
for k in ['GLOBAL_MULTIYEAR_PHY_001_030','MULTIOBS_GLO_PHY_MYNRT_015_003']:
 link=json.load(open(folder/(k+'.json')))['links'];link=next(a['href'] for a in link if a['rel']=='item' and 'P1D-m' in a['href'])
 q[k+'_data.json']=urljoin((folder/(k+'.json.url')).read_text(),link)
p=dict(geometry='72,-9.5,76.5,3',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='true',geometryPrecision=5,f='geojson')
for i in range(4):q['unclos'+str(i)+'.geojson']=('https://gis.ngdc.noaa.gov/arcgis/rest/services/IHO/IHO_DCDB_UNCLOS_industry/MapServer/'+str(i)+'/query',p)
q['gebco_sid.html']='https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid'
batch(q)
