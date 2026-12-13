from auzip import *
from bs4 import BeautifulSoup
import re
z150=next(e.text.strip()for e in BeautifulSoup((base/'rel.xml').read_bytes(),'xml').find_all('linkage')if '.zip'in e.text)
def look(url,name,read=False):
 try:
  if not (base/(name+'.tail')).exists():
   with requests.get(url,headers={'Range':'bytes=-65536','Accept-Encoding':'identity'},stream=True,timeout=45) as r:
    print(name,r.status_code,r.headers.get('Content-Range'),r.headers.get('Content-Type'),flush=True)
    if r.status_code!=206:return
    (base/(name+'.tail')).write_bytes(r.content);(base/(name+'.size')).write_text(r.headers['Content-Range']);(base/(name+'.url')).write_text(url)
  d=HTTPZip(name,url,int((base/(name+'.size')).read_text().split('/')[1]),(base/(name+'.tail')).read_bytes());z=zipfile.ZipFile(d)
  s='\n'.join('%d %d %s'%(q.compress_size,q.file_size,q.filename)for q in z.infolist());(base/(name+'.list')).write_text(s);print(name,s[:360],flush=True)
  return z
 except Exception as e:print(name,str(e)[:157],flush=True)
if __name__=='__main__':
 jobs={'nci-'+lab+'.xml':'https://'+srv+'/thredds/catalog/'+rest+'catalog.xml' for srv,lab,rest in [('dapds00.nci.org.au','old','pw31/bathymetry_processed/'),('dapds00.nci.org.au','p2','iy57/'),('thredds.nci.org.au','new','pw31/'),('thredds.nci.org.au','p2new','iy57/')]}
 jobs['nci-1.xml']='https://dapds00.nci.org.au/thredds/catalog/pw31/catalog.xml'
 jobs['oldmarine.xml']='https://ecat.ga.gov.au/geonetwork/srv/api/records/19fc382c-6317-48d6-b174-4b4664fb10cd/formatters/xml'
 jobs['old2.xml']='https://ecat.ga.gov.au/geonetwork/srv/api/records/11759ecd-b6ea-4e98-95fd-b966cd5735b3/formatters/xml'
 jobs['auseast.xml']='https://warehouse.ausseabed.gov.au/geoserver/wcs?service=WCS&version=1.0.0&request=GetCapabilities'
 with cf.ThreadPoolExecutor(2)as ex:
  ex.submit(look,z150,'au150');batch(jobs)
