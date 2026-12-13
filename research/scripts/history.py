from pathlib import Path
import requests,pymupdf as pdf
import numpy as np
p=Path('inputs/geo')
loc=p/'amra.pdf'
if not loc.exists():
 u='https://epic.awi.de/38651/1/agassiz-1908.pdf'
 r=requests.get(u,timeout=120,stream=True);r.raise_for_status()
 print(r.status_code,r.url,r.headers.get('content-length','unknown'),flush=True)
 with open('analysis/temp-amra-part','wb')as f:
  for b in r.iter_content(chunk_size=1024*1024):
   f.write(b)
   assert f.tell()<250000000
 Path('analysis/temp-amra-part').rename(loc)
 (p/'amra.pdf.url').write_text(u)
doc=pdf.open(loc);print('pages',len(doc))
texts=[]
for i,page in enumerate(doc):
 txt=page.get_text();texts.append('----- page '+str(i+1)+' -----\n'+txt)
 if any(x in txt.lower()for x in ['1078,','1130','1,130','soundings taken','list of soundings','soundings made','8c.','sounding no. 26','haddummati and suvadiva','haddumati and suvadiva']):
  print(i+1,[(line[:155])for line in txt.splitlines() if any(x in line.lower()for x in ['1,130','1130','soundings taken','list of soundings','soundings made','8c.','no. 26','haddummati and suvadiva','haddumati and suvadiva'])][:4])
(p/'amra.txt').write_text('\n'.join(texts))
