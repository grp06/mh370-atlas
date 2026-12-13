from wayback_extent import *
def layers(k):
 item=cfg[k];lb=item['metadataLayerUrl'];p=dest/f'schema-{k}.json'
 try:
  if not p.exists():
   r=requests.get(lb+'?f=pjson',timeout=25)
   r.raise_for_status();p.write_bytes(r.content);Path(str(p)+'.url').write_text(lb+'?f=pjson')
  d=json.loads(p.read_bytes())
  print(k,[(a['id'],a['name'])for a in d['layers']][:15],flush=True)
 except Exception as e:print(str(e)[:90])
if __name__=='__main__':
 with ThreadPoolExecutor(3)as ex:
  list(ex.map(layers,['10','4073','3692']))
  list(ex.map(lambda q:get(*q),[(25586,'full',17,'year'),(11952,'full',17,'year'),(13240,'full',17,'year'),(11334,'full',17,'year'),(3692,'full',17,'year'),(4073,'full',19,'year'),(4073,'full',13,'year')]))
