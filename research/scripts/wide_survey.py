"""Read every Pressure Drop multibeam segment whose ship track intersects the wide corridor.
Keep compact point summaries, accepted-return grids and checksums. For rejected beams, compare
to nearest in-file unflagged soundings, without treating excluded entries as reliable data."""
from checkbeam import *
from sonarsource import read,files,areas
from sonar_grid import rotate
from scipy.spatial import cKDTree
from scipy.stats import binned_statistic
from pathlib import Path
import pandas as pd,requests,concurrent.futures as cf,time
p=Path('analysis/widesurvey');p.mkdir(exist_ok=True);base=Path('inputs/geo')
def acquire(name):
 loc=base/name
 if loc.exists():return loc
 loc=p/name
 if not loc.exists():
  for i in range(3):
   try:
    r=requests.get(files[name],timeout=80);r.raise_for_status();assert r.content[:2]==b'\x1f\x8b'
    loc.write_bytes(r.content);break
   except (requests.RequestException,AssertionError)as e:
    if i==2:raise
    time.sleep([2,6][i])
 return loc
def work(loc):
 key=loc.name[:4];a=readbeams(loc)
 ok=((a['pingflag'].astype(int)&1)==0)&((a['beamflag'].astype(int)&1)==0)&(a['depth']>0)
 bearing=a['heading'].astype(float)+np.degrees(np.arctan2(a['across'].astype(float),a['along']))
 lon,lat,_=G.fwd(a['lon'],a['lat'],bearing,np.hypot(a['across'],a['along']))
 mx,my=marks['cross']
 az,_,dist=G.inv(np.full(len(a),mx),np.full(len(a),my),lon,lat)
 x,y=rotate(dist*np.sin(np.radians(az)),dist*np.cos(np.radians(az)))
 assert np.all((a['lat']>0)&(a['lat']<3)) and np.isfinite(x[ok]).all()
 meta=dict(source=loc.name,segment=int(key),sha256=hashlib.sha256(loc.read_bytes()).hexdigest(),start=int(a['ts'].min()),n_total=len(a),n_accepted=int(ok.sum()),n_pings=len(np.unique(a['ping'])),n_flagged=int((~ok).sum()),min_depth_m=float(a['depth'][ok].min()),max_depth_m=float(a['depth'][ok].max()),url=files[loc.name])
 for zone,(l,b,r,t) in areas.items():
  mask=(lon>=l)&(lon<=r)&(lat>=b)&(lat<=t)
  meta['n_'+zone]=int((ok&mask).sum())
 for name,point in {'cross':marks['cross'],'arrow':marks['arrow'],'bracket_mid':marks['bracket_mid'],'C1':(74.087,-3.445)}.items():
  # use geodesic distance near nearest point in each segment
  ix=np.where(ok)[0];j=ix[((lon[ix]-point[0])**2*np.cos(np.radians(point[1]))**2+(lat[ix]-point[1])**2).argmin()]
  meta['nearest_'+name+'_m']=G.inv(*point,lon[j],lat[j])[2]
 angle=np.rint(a['angle']).astype(int);amp=a['cal']
 median=binned_statistic(angle[ok],amp[ok],statistic='median',bins=np.arange(-120.5,121,1))[0]
 norm=amp-median[np.clip(angle+120,0,len(median)-1)]
 # Screen archived rejected returns just in case cleaning suppressed a group of real shoals.
 bad=(~ok)&np.isfinite(x)&(a['depth']>0)&(amp> -75)
 meta['n_flagged_with_amplitude']=int(bad.sum())
 offsets=pd.DataFrame()
 if bad.any():
  tree=cKDTree(np.c_[x[ok],y[ok]])
  d,j=tree.query(np.c_[x[bad],y[bad]],k=10)
  z=a['depth'][ok][j];bg=np.median(z,axis=1)
  h=bg-a['depth'][bad];scat=1.4826*np.median(np.abs(z-bg[:,None]),axis=1)
  accepted=(d[:,0]<40)&(d[:,-1]<95)&(h>=np.maximum(2.5,4*scat))&(h<=55)&(norm[bad]>=4)
  m=np.flatnonzero(bad)[accepted]
  offsets=pd.DataFrame(dict(x=x[m],y=y[m],lon=lon[m],lat=lat[m],flag=a['beamflag'][m],depth=a['depth'][m],height=h[accepted],sigma=scat[accepted],nn=d[accepted,0],furthest=d[accepted,-1],echo=norm[m],pulse=a['ping'][m].astype(int),file=key,angle=angle[m]))
 meta['flagged_outliers']=len(offsets)
 if len(offsets):offsets.to_csv(p/(key+'-flagged.csv'),index=False)
 # Sparse 25 metre bins in a single rotated geodesic coordinate system.
 dx=25.; col=np.floor(x[ok]/dx).astype(int);row=np.floor(y[ok]/dx).astype(int)
 pos=col.astype('int64')*100000+row+50000
 uniq,inv=np.unique(pos,return_inverse=True);ping=a['ping'][ok].astype(int);odd=ping%2==1
 assert np.max(abs(row))<50000 and np.max(ping)<10000
 def count(v=None):return np.bincount(inv,weights=v,minlength=len(uniq)).astype('f')
 seen=np.unique(inv.astype('int64')*10000+ping)//10000
 z=a['depth'][ok]
 data=dict(col=(uniq//100000).astype('i4'),row=(uniq%100000-50000).astype('i4'),n=count(),d=count(z),e=count(norm[ok]),hor=count(a['hor'][ok]),ver=count(a['ver'][ok]),n1=count(odd),d1=count(z*odd),pings=np.bincount(seen,minlength=len(uniq)).astype('u2'))
 np.savez_compressed(p/(key+'.npz'),**data)
 (p/(key+'.json')).write_text(json.dumps(meta,indent=2))
 print(key,len(a),int(ok.sum()),len(offsets),int(x[ok].min()),int(x[ok].max()),flush=True)
 if loc.parent==p:loc.unlink()
def sequence():
 return sorted([f['properties']['DATA_FILE'].split('/')[-1] for f in read('pd_files')],key=lambda s:s[5:20])
def main():
 names=sequence()
 assert len(set(s[:4]for s in names))==len(names)
 jobs=[s for s in names if not (p/(s[:4]+'.json')).exists()]
 if jobs:
  with cf.ThreadPoolExecutor(2) as e:
   queue=[e.submit(acquire,k) for k in jobs[:2]]
   for i,k in enumerate(jobs):
    loc=queue.pop(0).result()
    if i+2<len(jobs):queue.append(e.submit(acquire,jobs[i+2]))
    work(loc)
 table=pd.DataFrame(json.load(open(p/(s[:4]+'.json')))for s in names);table.to_csv('output/all-sonar-segments.csv',index=False)
 print(table.filter(regex='^n_|flagged_outliers').sum());print(table.filter(regex='nearest').min())
if __name__=='__main__':main()
