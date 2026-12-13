from geosources import *
root='https://gis.ngdc.noaa.gov/arcgis/rest/services/'
p=dict(geometry='72,-9.5,76.5,3',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',outFields='*',returnGeometry='false',f='json')
layers={'raw':'multibeam_datasets/MapServer/2','processed':'multibeam_datasets/MapServer/1','products':'multibeam_datasets/MapServer/0','footprints':'multibeam_footprints/MapServer/0','tracks':'web_mercator/trackline_combined_dynamic/MapServer/1','sidescan':'web_mercator/trackline_combined_dynamic/MapServer/7','csb':'csb/MapServer/1','watercolumn':'wcsd_files/MapServer/1','files':'multibeam_files/MapServer/0'}
q={f'scan_{k}.json':(root+v+'/query',p if k not in ['files','watercolumn','csb'] else dict(p,returnCountOnly='true')) for k,v in layers.items()}
q.update({'noaa_tid.json':root+'IHO/GEBCO_TID/MapServer?f=pjson','noaa_industry.json':root+'IHO/IHO_DCDB_UNCLOS_industry/MapServer?f=pjson','multibeam_control.json':(root+layers['raw']+'/query',dict(p,geometry='-160,18,-154,22',returnCountOnly='true'))})
q['gdp_region.csv']='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,ve,vn,drogue_lost_date&latitude%3E=-10&latitude%3C=3&longitude%3E=71&longitude%3C=77&time%3E=2014-02-01T00:00:00Z&time%3C=2014-05-01T00:00:00Z'
for k in ['GLOBAL_MULTIYEAR_PHY_001_030','MULTIOBS_GLO_PHY_MYNRT_015_003']:q[k+'.json']='https://stac.marine.copernicus.eu/metadata/'+k+'/product.stac.json'
for k,foldername,fil in [('depth','ice_surface_elevation','GEBCO_2026'),('tid','type_identifier_grid','GEBCO_2026_TID')]:
 q[k+'_dap.txt']='https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026/'+foldername+'/netcdf/'+fil+'.nc.dds'
 q[k+'_cat.txt']='https://data.ceda.ac.uk/bodc/gebco/global/gebco_2026/'+foldername+'/netcdf/'
batch(q,4)
