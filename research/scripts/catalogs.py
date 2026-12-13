from geosources import *
from urllib.parse import urlencode
q={
 'esa_api.xml':'https://eocat.esa.int/eo-catalogue/collections/TerraSAR-X/api',
 'esa_main.json':'https://eocat.esa.int/eo-catalogue/collections/TerraSAR-X?httpAccept=application%2Fgeo%2Bjson',
 'esa_items.json':('https://eocat.esa.int/eo-catalogue/collections/TerraSAR-X/items',dict(bbox="72,-9.5,76.5,3",datetime="2014-03-08T00:00:00Z/2014-03-22T23:59:59Z",limit=5,httpAccept='application/geo+json')),
 'dlr_cat.json':'https://geoservice.dlr.de/eoc/ogc/stac/v1/collections',
 'cmr_tsx.json':('https://cmr.earthdata.nasa.gov/search/granules.json',dict(collection_concept_id='C2207458064-FEDEO',temporal="2014-03-08T00:00:00Z,2014-03-22T23:59:59Z",bounding_box='72,-9.5,76.5,3',page_size=10)),
 'tsx_api.json':'https://fedeo.ceos.org/collections/series/items/fa8dc12c-b6c5-4ff4-9781-a39c8775d4fa?httpAccept=application%2Fgeo%2Bjson',
 'eodms.json':'https://www.eodms-sgdot.nrcan-rncan.gc.ca/wes/rapi/collections?format=json',
 'eogboat.html':'https://eogdata.mines.edu/products/vbd/',
 'usgs_scenes.json':'https://landsatlook.usgs.gov/stac-server/collections',
 'geofon_av.txt':'https://geofon.gfz.de/fdsnws/availability/1/extent?net=GE&sta=HMDM&cha=BHZ&starttime=2014-03-07&endtime=2014-03-09',
 'seismo_ohasis.html':'https://www.deepdivemh370.com/p/new-hydroacoustic-data',
 'SIOnew.pdf':'https://drive.google.com/uc?export=download&id=1oNz_mS9YlpcV7ONudQNp_HwsUBvhNLmc',
 'nasaVBD.json':'https://cmr.earthdata.nasa.gov/search/collections.json?keyword=VIIRS%20boat%20detection&page_size=20',
}
batch(q,4)
