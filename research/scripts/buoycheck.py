from drift import *
def run():
 ids=['300234060650120','101668']
 f=Field();rows=[]
 for key in ids:
  paths=pd.read_csv('inputs/geo/gdp_'+key+'.csv',skiprows=[1]).iloc[:57]
  assert np.all(np.diff(pd.to_datetime(paths.time).values).astype('timedelta64[s]').astype(int)==21600)
  assert (pd.to_datetime(paths.drogue_lost_date)>pd.to_datetime(paths.time)).all()
  obs=paths[['longitude','latitude']].to_numpy()
  z=np.array([obs[0]]).T
  for step,(a,b) in enumerate(obs):
   u,v=z[:,0];s=obs[0]
   rows.append(dict(id=key,time=paths.time[step],day=step/4,lon=a,lat=b,simulated_lon=u,simulated_lat=v,observed_displacement_km=G.inv(*s,a,b)[2]/1000,simulated_displacement_km=G.inv(*s,u,v)[2]/1000,position_error_km=G.inv(u,v,a,b)[2]/1000))
   if step==56:break
   m=np.zeros(1,dtype=int);t=step//4
   z+=21600*f.vector(t,*(z+10800*f.vector(t,*z,m)),m)
 q=pd.DataFrame(rows);q.to_csv('output/drifter-check.csv',index=False);print(q[q.day.isin([1,5,10,14])].round(2).to_string(index=False))
if __name__=='__main__':run()
