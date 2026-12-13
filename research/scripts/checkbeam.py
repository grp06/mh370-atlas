from decode import *
def readbeams(path):
 with tempfile.NamedTemporaryFile(suffix='.gsf',dir='analysis')as tmp:
  with gzip.open(path,'rb') as f:shutil.copyfileobj(f,tmp)
  tmp.flush()
  res=subprocess.run(['vendor/gsf/readgsf',tmp.name],capture_output=True)
  res.check_returncode()
  return np.frombuffer(res.stdout,dtype=dtype)
if __name__=='__main__':
 for key in sys.argv[1:]:
  a=readbeams(next(Path('inputs/geo').glob(key+'_*.gsf.mb121.gz')))
  for ii in np.unique(a['beamflag']):
   b=a[a['beamflag']==ii];print(key,ii,len(b),np.percentile(b['depth'],[0,5,50,95,100]),np.percentile(b['cal'],[0,50,100]),np.unique(b['pingflag']))
