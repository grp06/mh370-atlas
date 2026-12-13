from geosources import *
import os
q={}
root='https://www.ncei.noaa.gov/data/geostationary-ir-channel-brightness-temperature-gridsat-b1/access/2014/'
base='GRIDSAT-B1.2014.03.08.00.v02r01.nc'
q['gridsample.dds']='https://www.ncei.noaa.gov/thredds/dodsC/cdr/gridsat/'+ '2014/'+base+'.dds'
q['gridsguide.pdf']='https://www.ncei.noaa.gov/pub/data/sds/cdr/CDRs/Geostationary_IR_Channel_Brightness_Temperature/UserGuide_01B-02.pdf'
q['gridsample_list.html']=root
q['gmrt_wadl.xml']='https://www.gmrt.org/services/GridServer/wadl'
q['gmrt_cgrids.zip']='https://www.gmrt.org/shapefiles/gmrt_cgrids.zip'
q['pangaea942464.tsv']='https://doi.pangaea.de/10.1594/PANGAEA.942464?format=textfile'
q['nekton2022.json']='https://zenodo.org/api/records/12177508'
q['dives.html']='https://pmc.ncbi.nlm.nih.gov/articles/PMC11267481/'
q['chagos19.pdf']='https://www.biot.gov.io/wp-content/uploads/BPMS_ReefTeam2_Expedition_Report_April2019_Finalapproved-002.pdf'
q['chagos16.pdf']='https://www.biot.gov.io/wp-content/uploads/Vava2-Exped-Report-March-2016.pdf'
q['mrgn.json']='https://www.marineregions.org/rest/getGazetteerRecordByMRGID.json/7895'
q['biot.json']=('https://api.obis.org/v3/occurrence',dict(geometry='POLYGON ((73 -9,74.5 -9,74.5 -3,73 -3,73 -9))',startdate='2014-03-09',startdepth=2000,size=200))
q['mot2018.pdf']='https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf'
for name in ['EO1_HYP_PUB','EO1_ALI_PUB','HYP_L1T','HYP_L1R','ALI_L1G','ALI_L1T','AST_L1T','EMITL1BRAD']:
 if name in ['AST_L1T','EMITL1BRAD']:continue
 q[f'cmraux_{name}.json']=('https://cmr.earthdata.nasa.gov/search/granules.json',dict(short_name=name,temporal='2014-03-08T00:00:00Z,2014-03-14T23:59:59Z',bounding_box='72,-9.5,76.5,3',page_size=200))
def remote_probe(name,url,limit):
 try:
  with requests.get(url,stream=True,timeout=45)as r:
   print(name,r.status_code,r.headers.get('content-type'),r.headers.get('content-length'),flush=True)
   if not r.ok or (int(r.headers.get('content-length','0')) or 0)>limit:return
   data=bytearray()
   for chunk in r.iter_content(65536):
    data.extend(chunk)
    if len(data)>limit:return
   (folder/name).write_bytes(data);(folder/(name+'.url')).write_text(r.url)
 except Exception as e:print(name,str(e)[:120],flush=True)
with cf.ThreadPoolExecutor(3)as ex:
 a=ex.submit(remote_probe,'gmrt_cruise_tracks.zip','https://www.gmrt.org/shapefiles/gmrt_cruise_tracks.zip',42*1024**2)
 b=ex.submit(remote_probe,'gridsat00.nc',root+base,48*1024**2)
 batch(q,5)
