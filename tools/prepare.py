"""Generate web payloads from the tracked observations. No web requests."""
import json,gzip,csv,struct
from pathlib import Path
from pyproj import Geod
base=Path("research/output")
target=Path("public/data")
def rows(name):
    with (base/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def save(name,obj):
    (target/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')))
def main():
    save("sources",rows("references"))
    save("cloud",rows("cloud-coverage"))
    rings=json.loads((base/'timing-rings.geojson').read_text())['features']
    g=Geod(ellps='WGS84')
    meta={}
    for name in ('regular','logon'):
        ring=next(f for f in rings if f['properties']['name']==name)
        out={'ring':[[round(x,5),round(y,5)]for x,y in ring['geometry']['coordinates'][::3]]}
        for label,k in [('trough','trough_se'),('witness','witness'),('sonar','cross')]:
            r=next(r for r in rows("timing-test")if r['target']==k and r['event']==name and r['altitude_m']=='10000')
            a=[float(r[k])for k in ('lon','lat')];b=[float(r[k])for k in ('nearest_lon','nearest_lat')]
            m=g.inv(*a,*b)[2]/1000
            assert abs(m-float(r['nearest_ring_km']))<0.001
            out[label]={'km':round(m,4),'line':[a,*g.npts(*a,*b,64),b]}
        meta[name]=out
    save('geometry',meta)
    with gzip.open(base/'near-mark-soundings.csv.gz','rt')as f: returns=list(csv.DictReader(f))
    stats={}
    exclusions={}
    for site in ('U01','U02'):
        pts=[r for r in returns if r['id']==site and r['good']=='True' and float(r['r'])<310]
        core=[r for r in pts if float(r['r'])<32]
        ref=next(r for r in rows('near-mark-sensitivity') if r['id']==site and r['inner_m']=='96')
        assert len(core)==int(ref['n_core']) and len(set(p['ping']for p in core))==int(ref['n_pings'])
        rejected=[r for r in returns if r['id']==site and r['good']=='False' and float(r['r'])<310]
        assert sum(float(r['r'])<125 for r in rejected)==int(ref['rejected_within125'])
        rejected.sort(key=lambda r:float(r['ts']))
        exclusions[site]=[[*[round(float(r[k]),4) for k in ('x','y','local_m')],round(float(r['ts'])-1586062800,4)] for r in rejected]
        loc=next(r for r in rows("unbinned-groups") if r['id']==site)
        stats[site]={k:float(ref[k]) for k in ('n_pings','n_core','median_depth_m','median_height_m','delta_db_same_angle','horizontal_m')}
        stats[site].update({k:float(loc[k]) for k in ('lon','lat')})
        pts.sort(key=lambda r:float(r['ts']))
        with (target/(site+'.bin')).open('wb') as f:
            for r in pts:
                f.write(struct.pack('<11f',*[float(r[k])for k in ('x','y','depth','local_m','cal','hor','ping','beam','r','segment')],float(r['ts'])-1586062800))
        print(site,len(pts),len(core))
    save('sites',stats)
    save('excluded',exclusions)
    save('chips',json.loads(Path('research/notebook.json').read_text())['chips'])
if __name__=='__main__':main()
