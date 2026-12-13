"""Independent validation of NASA search results using the documented public photo forms."""
from iss import *
def post(k):
 f=p/('jsc-'+k+'.html.url');u=f.read_text();from urllib.parse import urlsplit,parse_qsl
 action=u.split('?')[0];form=dict(parse_qsl(urlsplit(u).query))
 if k=='geo':
  for key in ['LowerLat','UpperLat','LeftLon','RightLon']:form['Alt'+key]=form[key]
 try:
  r=requests.post(action,data=form,timeout=120);r.raise_for_status();s=BeautifulSoup(r.content,'html.parser')
  (p/('jsc-'+k+'-form.html')).write_bytes(r.content)
  print(k,r.status_code,len(r.content),s.get_text(' ',strip=True)[:405],flush=True)
  (p/('jsc-'+k+'-form.json')).write_text(json.dumps(dict(method='POST',url=action,data=form),indent=2))
 except Exception as e:print(k,str(e)[:120],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(2)as e:list(e.map(post,['geo','nadir']))
