"""Create the online research notebook and the self-contained release from the same inputs."""
import csv,base64,html,json,mimetypes,re,sys
from html import escape
from pathlib import Path
from collections import defaultdict
out=Path('research/output')
def rows(name):
 with (out/(name+'.csv')).open() as f:return list(csv.DictReader(f))
ref={r['key']:r for r in rows('references')}
def data_uri(file):
 path=Path('public')/file.lstrip('/')
 return 'data:'+mimetypes.guess_type(path.name)[0]+';base64,'+base64.b64encode(path.read_bytes()).decode()
def a(k,txt):return '<a target="_blank" rel="noreferrer noopener" href="'+escape(ref[k]['url'],quote=True)+'">'+escape(txt)+'</a>'
short={'gaz':'Gazetteer','xearly':'Earlier X map','xlater':'Later map','xclaim':'December suggestion','witness':'Island interviews','abc':'Local flight account','logs':'Signal log','inmar':'Inmarsat equations','boeing':'Boeing alternative','ngdc':'NOAA archive','file':'GSF segment 0177','survey':'Ship report','carls':'Installation report','kongs':'Beam specifications','amra':'1902 soundings','gebco':'GEBCO 2026','gmrt':'GMRT tracks','sonne':'SO259 stations','bsh':'BSH inventory','worldview':'NASA Worldview','grid':'NOAA GridSat','xboats':'Surface search suggestion','landsat':'USGS footprint search','sample':'Landsat sample','aster':'ASTER query','royer':'Royer report','atsb':'ATSB appendix','kaam':'KAAM data','dgar':'DGAR data','hydro':'Hydrophone access','curtin':'Curtin','chain':'Report provenance','xhydro':'Acoustic discussion','buoy':'Northern buoy','buoy2':'Southern buoy','glorys':'GLORYS','glob':'GlobCurrent','ba':'Baarah photographs','debris':'Official debris inventory','panels':'Later Maldivian objects','wind':'Wind data'}
short.update(dict(ico='NOAA weather archive',dwd='Ship register',gfw='Fishing AIS data',imma='Report format',metdb='UK archive',dnb7='Night mosaic'))
short.update(dict(widecatalog='USGS scene metadata',edge='Trough band file',ntracks='Historical tracks',nwcd='Water-column search',ncsb='Crowdsourced survey',addupost='Original Addu link',adduwb='Historical imagery',adduacq='19 September metadata',wayback='Esri date guide',adduapr='7 April scene',islands='Global Islands',reef='Reef boundaries',atolls1='Salomon notes',atolls2='Peros Banhos notes',bangor='Bangor expedition',ali='ALI search',hyperion='Hyperion search',wam='WA Museum',aussurvey='Australian bathymetry'))
short.update(dict(imos='IMOS viewer',archive='Original archive · 540 MiB',scott='September follow-up',perth='June report',scottraw='Scott Reef DAT',anderson='Alternative hypothesis',mnc='Minicoy',socy='Socotra',isc='ISC catalogue',emsc='EMSC',usgsq='USGS'))
short.update(dict(usgsreef='1979 survey',nasareef='NASA history',fish='Dive sites',reef02='18 February',reef03='22 March',reef04='23 April',wbsweep='Wayback query',spot='SPOT 5 catalogue',spotmeta='CNES field definitions',spota='05:05:29 product',spotb='05:05:30 product'))
short.update(dict(m12terra='Terra',m12aqua='Aqua',m12terraCF='Morning cloud',m12aquaCF='Later cloud',cmr12='Granule times'))
short.update(dict(dlr='DLR guest catalogue',dlrfaq='Access notes',eodms='Canadian catalogue'))
def refs(m):return ' '.join(a(k,short[k])for k in m.group(1).split(','))
def build(offline=False):
 t=Path('research/scripts/atlas');s=(t/'page.html').read_text().replace('__SHIP__',(t/'ship.html').read_text())
 for name in ('addu','passes','scan','cutouts','imos','colvo'):s=s.replace('__'+name.upper()+'__',(t/(name+'.html')).read_text())

 for rec in ['3250','3315']:
  file=f'/media/imos-{rec}.wav'
  s=s.replace('__WAV'+rec+'__',data_uri(file) if offline else file)
 if not offline:
  s=s.replace('class="mark" href="#places"','class="mark" href="/"').replace('MH370 &nbsp;/&nbsp; FIELD ATLAS','← &nbsp; MH370 ATLAS').replace('Open this file in a browser', 'Open this page in a browser')
 dicts={}
 for k,m in ref.items():dicts.setdefault(m['group'],[]).append('<div>'+a(k,m['title'])+'<p>'+escape(m['why'])+'</p></div>')
 sources=''.join('<details><summary>'+escape(k)+' · '+str(len(v))+'</summary><div class="refrows">'+''.join(v)+'</div></details>' for k,v in dicts.items())
 qs=rows('x-search-coverage')
 qt=''.join('<tr><td>'+escape(q['query'])+'</td><td>'+str(q['pages_completed'])+'</td><td>'+str(q['api_rows_returned'])+'</td><td>'+('limit' if q['has_more']=='True' else 'ended')+'</td></tr>'for q in qs)

 drift=defaultdict(lambda:defaultdict(int))
 for record in rows('drift-summary'):
  for col in ('n','near100','active_end'):drift[record['region']][col]+=int(record[col])
 dt=''.join(f'<tr><td>{name}</td><td>{int(drift[k]["n"])}</td><td>{int(drift[k]["near100"])}</td><td>{int(drift[k]["active_end"])}</td></tr>'for k,name in [('cross','Early X'),('arrow','Arrow'),('bracket','Bracket'),('trough','Trough'),('arc','Southern ring example')])

 from types import SimpleNamespace
 comp=sorted([SimpleNamespace(**{k:float(v) if k!='id' and v.replace('.','',1).replace('-','',1).isdigit() else v for k,v in row.items()}) for row in rows('bright-comparisons')],key=lambda r:r.r_from_cross_km)
 ct='<div class="scroll"><table class="tablebox"><thead><tr><th>From the X</th><th>Water depth</th><th>Central rise</th><th>Echo difference</th></tr></thead><tbody>'+''.join(f'<tr><td>{r.r_from_cross_km:,.1f} km'+(' · U01 vicinity'if r.r_from_cross_km<5 else '')+f'</td><td>{r.depth_m:,.0f} m</td><td>{r.core_m:.1f} m</td><td>+{r.echo_change_db:.1f} dB</td></tr>'for r in comp)+'</tbody></table></div><p>Comparison rule for this table only. Centre rise ≥2 m, both ping sequences ≥2 local spreads, slope ≤6°, shoulder height &lt;55% of core rise and echo change ≥12 dB. These are gridded values. The return-level calculation uses a different centre and background.</p>'
 s=s.replace('Neither test is a validated wreck classifier.</p>', 'Neither test is a validated wreck classifier.</p>'+ct)

 data=json.loads(Path('research/notebook.json').read_text())
 if offline:
  data['img']={k:data_uri(file)for k,file in data['img'].items()}
  data['bin']={k:base64.b64encode((Path('public')/file.lstrip('/')).read_bytes()).decode()for k,file in data['bin'].items()}
 s=re.sub(r'__REF:([^_]+)__',refs,s)
 for k,v in [('STYLE',(t/'theme.css').read_text()),('SCRIPT',(t/'controls.js').read_text()),('SOURCES',sources),('DRIFTTABLE',dt),('XQUERIES',qt)]:s=s.replace('__'+k+'__',v)
 assert not re.search('__(?!DATA)[A-Z]{3,}',s)
 s=s.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c'))

 target=Path('.cache/mh370-atlas.html' if offline else 'public/notebook/index.html')
 target.parent.mkdir(exist_ok=True,parents=True)
 target.write_text(s)
 print(target,len(s))
if __name__=='__main__':build('--offline' in sys.argv)
