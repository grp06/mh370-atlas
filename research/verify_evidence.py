"""Check a downloaded data pack locally. No network or third-party dependencies."""
import csv,gzip,hashlib,json,math,sys,statistics
from pathlib import Path
from urllib.parse import urlparse
def sha(f):
 h=hashlib.sha256()
 with f.open('rb')as t:
  while buf:=t.read(2**20):h.update(buf)
 return h.hexdigest()
def rows(name):
 with (Path('output')/(name+'.csv')).open(encoding='utf8',newline='')as f:return list(csv.DictReader(f))
def check():
 n=0
 for line in Path('SHA256SUMS').read_text().splitlines():
  d,fn=line.split('  ',1);p=Path(fn)
  assert not p.is_absolute() and '..' not in p.parts and p.is_file() and sha(p)==d,fn
  n+=1
 print('File checksums passed for',n,'members.')
 a=rows('all-sonar-segments');assert len(a)==63
 assert sum(int(r['n_accepted']) for r in a)==17188781 and sum(int(r['n_total']) for r in a)==17671680
 assert all(int(r['n_accepted'])+int(r['n_flagged'])==int(r['n_total']) for r in a)
 assert sum(int(r[k])for k in ['n_arrow','n_bracket','n_trough']for r in a)==0
 assert round(min(float(r['nearest_cross_m']) for r in a))==514
 for r in a:
  if r['segment']=='177':assert sha(Path('inputs/geo')/r['source'])==r['sha256']
 assert len(rows('sonar-visual-review'))==30 and len(rows('unbinned-groups'))==43 and len(rows('flagged-return-groups'))==116
 with gzip.open('output/near-mark-soundings.csv.gz','rt')as z:q=list(csv.DictReader(z))
 c=[r for r in q if r['id']=='U01' and r['good']=='True' and float(r['r'])<32]
 assert len(c)==43 and len({r['ping']for r in c})==7
 assert abs(statistics.median(float(r['local_m'])for r in c)-8.028)<.01
 d=[r for r in rows('scan-controls') if r['id']=='U01' and r['near_m']=='96']
 assert len(d)==14 and min(float(r['delta_db'])for r in d)==15.5
 print('Sonar totals, sample, ping records and echo comparisons passed.')
 s=rows('timing-sensitivity')
 r=next(v for v in s if v['site']=='trough' and v['time']=='logon' and v['altitude_m']=='10000' and v['shortened_slant_km']=='0')
 assert abs(float(r['nearest_km'])-3390.60508)<.001
 e=next(r for r in rows('acoustic-timing') if r['event']=='C1' and r['timing']=='logon')
 assert round(float(e['min_distance_km']))==3770 and round(float(e['elapsed_s']))==854
 assert abs(float(e['min_speed_kmh'])-3600*float(e['min_distance_km'])/float(e['elapsed_s']))<.001
 f=rows('landsat-visual-review');assert len(f)==118 and sum(r['window'].startswith('20140306') for r in f)==54
 assert len(rows('landsat-screen'))==8343 and len(rows('eo1-screen'))==598
 q=rows('landsat-drift-samples');assert len(q)==300 and len({(r['trial'],r['model'])for r in q})==238
 assert sum(float(r['n_peaks']) for r in q)==18 and sum(float(r['pct_2720'])>=85 for r in q)==81
 f=rows('shadow-test');assert len(f)==19 and sum(float(r['separation_deg'])<=10 for r in f if int(r['sample_row'])>=0)==5
 w=rows('landsat-edge-windows');assert sum(int(q['screen_px'])for q in w if q['site']=='trough')==35448
 assert all(v['sha256']==rows('addu-wayback')[0]['sha256']for v in rows('addu-wayback') if v['date_released'].startswith('2014'))
 assert len(rows('addu-wayback'))==15 and rows('addu-landsat')[1]['cloud_flag']=='1'
 print('Satellite geometry tables, acoustic timing and optical screen passed.')
 labels=rows('dlr-queries');times=rows('dlr-2014-results')
 assert [r['exact_count'] for r in labels]==['0','16','0','']
 assert len(times)==16 and len({r['start_utc']for r in times})==16
 assert min(t['start_utc']for t in times).startswith('2014-07-27') and sum(r['product_type']=='TDM-CoSSC-DEM'for r in times)==3
 a=rows('colvocoresses-counts');assert [int(r['selected'])for r in a]==[134,52,62,20,291]
 assert sum(int(r['eligible']) for r in a)==3429263 and len(rows('colvocoresses-shadows'))==559
 d=rows('colvocoresses-review');assert len(d)==62 and sum(float(z['separation_deg'])<=10 for z in d)==19
 assert [sum(z[k+'_10']=='True'for z in d) for k in ['reverse','left','right']]==[6,0,0]
 sets={m:{z['trial']for z in rows('trough-reef-passes')if z['model']==m and z['colvocoresses']=='True'}for m in ['GLORYS','GlobCurrent']}
 assert len(sets['GLORYS']&sets['GlobCurrent'])==5
 w=rows('wayback-full-search');assert len(w)==198 and all(z['ok']=='True' and z['more']=='False' for z in w)
 assert min(z['first']for z in w if z['first'])=='20140831'
 for z in w:
  response=Path('inputs/sensors/wayback-extent')/(z['key']+'-full-17-year-0.json')
  assert sha(response)==z['sha256']
  dates=[k['attributes']['SRC_DATE']for k in json.loads(response.read_bytes())['features']]
  assert len(dates)==int(z['n']) and all(20140831<=int(t)<=20141231 for t in dates)
 archive={s['id']:s['properties'] for k in range(1,4)for s in json.loads((Path('inputs/sensors/cnes')/f'SWH-footprints-{k}-500.json').read_bytes())['features']}
 c=rows('spot5-catalogue');assert len(c)==len(archive)==len({z['id']for z in c})==1316
 assert all(archive[z['id']]['start_datetime']==z['acquired_utc']and z['acquired_utc'][:10] in z['identifier']for z in c)
 assert sum('2014-03-08'<=z['acquired_utc']<'2014-03-25' for z in c)==22
 p=rows('spot5-overlap');assert len(p)==4 and all(z['trial']=='1727' and round(float(z['model_disagreement_km']),1)==33.4 for z in p)
 for z in rows('spot5-access'):
  if z['kind']=='metadata':assert sha(Path('inputs/sensors/cnes')/(z['identifier']+'-stac.json'))==z['sha256']
 v=rows('spot5-nasa-samples');assert len(v)==12
 assert {(z['platform'],z['model']):float(z['cloud_fraction_pct'])for z in v if z['platform'].endswith('CF')}=={('terraCF','GlobCurrent'):0,('terraCF','GLORYS'):0,('aquaCF','GlobCurrent'):80,('aquaCF','GLORYS'):100}
 print('Reef screening, 198 archived map responses, 1,316 CNES catalogue items and NASA comparison passed.')
 f=rows('offshore-paired');assert len(f)==1936
 g=[r for r in f if r['region']=='arrow'];assert len(g)==484
 assert sum(r['GLORYS']==r['GlobCurrent']=='Huvadhu'for r in g)==199
 assert sum(r['GLORYS']=='Huvadhu'for r in g)==240 and sum(r['GlobCurrent']=='Huvadhu'for r in g)==208
 assert all(int(v['within100km'])==0 for v in rows('baarah-forward'))
 assert len([r for r in rows('marine-reports')if r['station']=='A8IF3'])==4
 assert len(Path('inputs/ocean/IMMA1_201403_subset.dat').read_bytes().splitlines())==6382
 print('Matched drift counts and ship observations passed.')
 for p in Path('output').glob('*.geojson'):
  a=json.loads(p.read_text());assert a['type']=='FeatureCollection'and a['features']
  def ll(v):
   if isinstance(v[0],(int,float)):assert -180<=v[0]<=180 and -90<=v[1]<=90
   else:
    for c in v:ll(c)
  for f in a['features']:ll(f['geometry']['coordinates'])
 assert all(urlparse(r['url']).scheme=='https'and urlparse(r['url']).hostname for r in rows('references'))
 x=rows('x-search-coverage');b=rows('x-run-coverage');assert len(x)==24 and sum(int(r['pages_completed'])for r in x)==31
 assert sum(int(r['api_rows_returned'])for r in x)==210 and sum(int(r['new_posts'])for r in b)==186
 a=rows('imos-levels');assert len(a)==594 and len(rows('imos-files'))==300
 for station,rank,filename in [('3250',16,'PAKIM-531A7289.DAT'),('3315',20,'3315_PerthCanyon-531A728A.DAT')]:
  rec=[v for v in a if v['id']==station and v['band_hz']=='5-20']
  assert len(rec)==96
  target=next(v for v in rec if v['target']=='True')
  assert sha(Path('inputs/imos')/filename)==target['sha256']
  assert sorted(rec,key=lambda v:-float(v['contrast_db']))[rank-1]['file']==target['file']
 assert len(rows('imos-sensitivity'))==70
 d=rows('hydrophone-delay')[0];assert d['hypothesis']=='C1' and abs(float(d['observed_peak_lag_s'])+53.596)<.001
 e=rows('hydrophone-delay-grid')[0];assert int(e['n'])==90751 and float(e['min_lag_s'])>0
 assert sum(r['truncated_reason']=='page_limit' for r in x)==12
 assert sum(int(r['duplicate_within_batch'])+int(r['already_seen']) for r in b)==24
 print('Verified 198 acoustic blocks in three bands, two original signal files and 90,751 timing samples.')
 print('GIS coordinate ranges, source URLs and search ledger passed.')
 print('These checks establish file integrity and numerical consistency only.')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Use regular Python with assertions enabled.')
 check()
