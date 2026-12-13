from geosources import *
root='https://gis.ngdc.noaa.gov/arcgis/rest/services/'
p=dict(geometry='72,-9.5,76.5,3',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='true',geometryPrecision=5,f='geojson')
q={}
for k,layer in [('pd_poly','multibeam_footprints/MapServer/0'),('pd_lines','multibeam_datasets/MapServer/1'),('pd_files','multibeam_files/MapServer/0'),('csblines','csb/MapServer/1'),('tracks','web_mercator/trackline_combined_dynamic/MapServer/1')]:
 q[k+'.geojson']=(root+layer+'/query',p if k!='tracks' else dict(p,maxAllowableOffset=.002))
q['pd_archive.html']='https://www.ngdc.noaa.gov/ships/pressure_drop/PD20T201_mb.html'
q['pd_list.html']='https://www.ngdc.noaa.gov/ships/pressure_drop/'
q['scan_hawaii.json']=(root+'multibeam_datasets/MapServer/2/query',dict(p,geometry='-160,18,-154,22',returnCountOnly='true',f='json'))
batch(q,4)
