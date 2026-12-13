from landrevisit import *
from pathlib import Path
ext={}
dest=land/'altregions.json'
if dest.exists():ext=json.load(open(dest))
rows=pd.read_csv('output/landsat-both-models.csv')
for _,r in rows.iterrows():
 if not (r.get('unseen_best_0.42deg',0)>=4):continue
 pathrow,day=r['scene'].split('_')[2:4]
 key=day+'_'+pathrow+'_alt';x,y=float(r.tile_x),float(r.tile_y)
 if key in ext: x,y=ext[key]['center']
 data=listfiles((pathrow[:3],pathrow[3:],day))
 if not data:continue
 landsource.assets=lambda _:data;bb=[x-.21,y-.21,x+.21,y+.21]
 qa=landsource.source(key,'BQA',bb)
 with rasterio.open(qa)as d:a=d.read(1)
 count=np.sum(a==2720);valid=np.sum(a>1);print('QA',key,count,valid,flush=True)
 ext[key]=dict(center=[x,y],bounds=bb,URL=data['BQA'],low_flags_qa=int(count),all_data_qa=int(valid))
 if count>1000:
  for band in ['B8','B5','B6','B9']:landsource.source(key,band,bb)
 dest.write_text(json.dumps(ext,indent=2))
