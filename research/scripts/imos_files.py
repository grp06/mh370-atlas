from imos_meta import *
from datetime import datetime,timezone
def rows(name):
 f=root/name
 return [(v.find('{*}Key').text,int(v.find('{*}Size').text)) for v in ET.fromstring(f.read_bytes()).findall('.//{*}Contents')]
def look():
 q={f'perth-{i}-0308.xml':listing('IMOS/ANMN/Acoustic/PAPCA/'+str(i)+'/20140308/','')for i in [3154,3318,3376,3444,3445]}
 q.update({f'kim-{i}-0308.xml':listing('IMOS/ANMN/Acoustic/PAKIM/'+str(i)+'/20140308/','')for i in [3187,3250,3335]})
 batch(q,3)
 for k in q:
  a=rows(k)
  if not a:continue
  h=[x for x,n in a if '/raw/'in x];print(k,len(h),[(t.split('/')[-1],datetime.fromtimestamp(int(t.split('/')[-1].split('.')[0],16),timezone.utc).strftime('%d %H:%M:%S'))for t in h[:9]],flush=True)
if __name__=='__main__':look()
