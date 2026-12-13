from obsmeta import *
import gzip,hashlib,json,sys
import pymupdf as pdf
from datetime import datetime
stationary=base+'v3/archive/final-untrim/'
def docs():
 for name,url in [('imma-short.pdf',stationary+'R3.0-imma1_short.pdf'),('ico-readme.pdf',stationary+'ICOADS_r3.0.0_README_FinalUntrim_c20170810.pdf')]:
  get((name,url))
  doc=pdf.open(p/name);out=(p/name).with_suffix('.txt');out.write_text('\n'.join('---p%d---\n'%(pg.number+1)+pg.get_text()for pg in doc));print(name,len(doc))
def zone():
 dest=p/'IMMA1_201403_subset.dat';dpath=dest.with_suffix('.json')
 if dest.exists()and dpath.exists():print(dpath.read_text());return
 url=stationary+'IMMA1_R3.1.0_2014-03.gz'
 r=requests.get(url,timeout=120,stream=True);r.raise_for_status();print(r.status_code,r.headers.get('content-length'),flush=True)
 n=0;ok=0;bad=0;h=hashlib.sha256()
 with gzip.GzipFile(fileobj=r.raw) as data,open(dest,'wb')as out:
  for line in data:
   if n==0:print(str(line[:200]),flush=True)
   h.update(line);n+=1
   try:lat=int(line[12:17]);lon=int(line[17:23])
   except ValueError:bad+=1;continue
   if -1300<=lat<=600 and 6800<=lon<=8000:out.write(line);ok+=1
 d=dict(url=url,total=n,rows=ok,unreadable_coords=bad,sha256_decompressed=h.hexdigest());dpath.write_text(json.dumps(d,indent=2));print(d)
if __name__=='__main__':
 if 'docs' in sys.argv:docs()
 if 'zone' in sys.argv:zone()
