import requests,concurrent.futures as cf,json,fitz,pathlib
root=pathlib.Path('inputs/docs')
def sources(n,i):return json.load(open('inputs/parallel/'+n+'.json'))['results'][i]['url']
def get(pair):
 n,u=pair
 try:
  target=root/(n+'.pdf')
  if not target.exists():
   r=requests.get(u,timeout=70); print(n,r.status_code,len(r.content),r.content[:8],flush=True)
   if r.content[:4]!=b'%PDF':return
   target.write_bytes(r.content)
  doc=fitz.open(target); (root/(n+'.txt')).write_text('\n'.join(f'\n------ PDF PAGE {i+1} ------\n'+p.get_text(sort=True) for i,p in enumerate(doc)))
 except Exception as e: print(n,str(e)[:130])
if __name__=='__main__':
 src={'ashton':sources('bto',2),'atsb-2014':sources('bto',0),'atsb-2015':sources('bto',1),'atsb-final':sources('satcom',3),'performance':sources('satcom',2),'logs':sources('satcom',5).replace("http://","https://"),'malbath':sources('archives',1),'maldivesclcs':sources('geo',1),'motupdate':'https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf'}
 (root/'urls.json').write_text(json.dumps(src,indent=2))
 with cf.ThreadPoolExecutor(5) as e:list(e.map(get,src.items()))
