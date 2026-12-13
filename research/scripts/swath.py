from geosources import *
p=dict(geometry='72,-9.5,76.5,3',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='true',geometryPrecision=5,f='geojson')
root='https://gis.ngdc.noaa.gov/arcgis/rest/services/'
q={f'noaa-{k.replace("/","_")}.json':root+k+'/MapServer?f=pjson' for k in ['multibeam_footprints','multibeam_files','multibeam_datasets','web_mercator/trackline_combined_dynamic','web_mercator/multibeam_dynamic','csb','wcsd_files']}
q.update({'noaa-swaths.geojson':(base+'/0/query',p),'iho_list.json':root+'IHO?f=json','wgs_list.json':root+'wgs84?f=json'})
batch(q)
