from controlmeta import *
ows='https://warehouse.ausseabed.gov.au/geoserver/ows'
zipurl='https://files.ausseabed.gov.au/survey/MH370Search_Surveys_GeoCAT_82625_GeoTIFF.zip'
def size():
 try:
  with requests.get(zipurl,headers={'Range':'bytes=-65536'},stream=True,timeout=60) as r:
   print(r.status_code,r.headers.get('Content-Range'),r.headers.get('Content-Length'),r.headers.get('Content-Type'),flush=True)
   if r.status_code==206:
    (base/'auszip.tail').write_bytes(r.content)
    (base/'auszip.size').write_text(r.headers['Content-Range'])
 except Exception as e:print(type(e).__name__)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as ex:
  a=ex.submit(size)
  batch({k+'.xml':ows+'?REQUEST=GetCapabilities&SERVICE='+k for k in ['WMS','WCS','WFS']})
