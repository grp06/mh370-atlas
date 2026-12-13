import requests,concurrent.futures as cf,json,pathlib
root=pathlib.Path('vendor/gsf')
files=json.load(open('inputs/geo/gsf-repo.json'))
def get(f):
 if f['name'].endswith(('.c','.h','README.md','LGPL_2-1.pdf')) and not (root/f['name']).exists():
  r=requests.get(f['download_url'],timeout=45);r.raise_for_status()
  import hashlib
  assert hashlib.sha1(b'blob '+str(len(r.content)).encode()+b'\x00'+r.content).hexdigest()==f['sha']
  (root/f['name']).write_bytes(r.content)
with cf.ThreadPoolExecutor(5) as ex:list(ex.map(get,files))
