"""Enumerate selected IMOS primary recordings and the separately published MH370 archives without downloading full archives."""
from imos_files import *
import zipfile,io,zlib,hashlib,struct,os
atsburl='https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf'
def directory(kv):
 key,size=kv; url=bucket+key
 fn=root/Path(key).name
 tail=Path(str(fn)+'.tail')
 if not tail.exists():
  a=max(0,size-2**17)
  with requests.get(url,headers={'Range':f'bytes={a}-{size-1}','Accept-Encoding':'identity'},timeout=75,stream=True)as r:
   if r.status_code!=206:
    print(r.status_code,url,r.headers.get('content-length'));return
   assert r.headers['Content-Range']==f'bytes {a}-{size-1}/{size}'
   tail.write_bytes(r.content)
 with zipfile.ZipFile(io.BytesIO(tail.read_bytes()))as f:
  entries=[]
  for m in f.infolist():
   entries.append(dict(url=url,member=m.filename,size=m.file_size,compressed=m.compress_size,offset=m.header_offset+size-tail.stat().st_size,crc=f'{m.CRC:08x}',method=m.compress_type))
  Path(str(fn)+'.json').write_text(json.dumps(entries,indent=1))
  print(fn,len(entries),[(x['member'],x['size'])for x in entries[:3]],entries[-1]['member'],flush=True)
def read_member(record,out=None):
 if out and out.exists():
  payload=out.read_bytes()
 else:
  a=record['offset'];b=a+record['compressed']+512+len(record['member'])
  with requests.get(record['url'],headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},timeout=60,stream=True)as r:
   assert r.status_code==206 and r.headers['Content-Range'].startswith(f'bytes {a}-'),(r.status_code,a,b)
   raw=r.content
  assert raw[:4]==b'PK\x03\x04'
  n,e=struct.unpack_from('<HH',raw,26);assert raw[30:30+n].decode()==record['member']
  encoded=raw[30+n+e:30+n+e+record['compressed']]
  payload=zlib.decompress(encoded,-15)if record['method']==8 else encoded
 assert len(payload)==record['size']and f'{zlib.crc32(payload):08x}'==record['crc']
 if out:
  out.write_bytes(payload);Path(str(out)+'.url').write_text(record['url']+'#'+record['member'])
 return payload
def imosdata():
 q={'perth-main.xml':listing('IMOS/ANMN/Acoustic/PAPCA/3376/'),'kim-main.xml':listing('IMOS/ANMN/Acoustic/PAKIM/3250/'),'atsb-final.pdf':atsburl}
 for station,v in [('PAPCA','perth-3376-0308.xml'),('PAKIM','kim-3250-0308.xml')]:
  rr=rows(v);stems=[Path(k).stem for k,n in rr if '/raw/'in k]
  for k,n in rr:
   if any(s in k for s in stems[3:9])and('/raw/'in k or stems[6]in k):q[station+'-'+Path(k).name]=bucket+k
 batch(q,4)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as ex:
  a=[ex.submit(directory,kv)for kv in rows('papers.xml')];a.append(ex.submit(imosdata))
  for e in a:e.result()
def members():
 for z in ['MH370','Portland_MH370']:
  yield from json.loads((root/(z+'.zip.json')).read_text())
def dest(r):
 return root/(Path(r['member']).parent.name+'-'+Path(r['member']).name)
def fetch(r):
 return read_member(r,dest(r))
def from_archive():
 jobs=[r for r in members()if not r['member'].lower().endswith(('.dat','/'))]
 with ThreadPoolExecutor(4)as ex:list(ex.map(fetch,jobs))
def published_times():
 batch({Path(k).name:bucket+k for site in ['perth-main.xml','kim-main.xml']for k,n in rows(site)if 'start_times' in k},2)
