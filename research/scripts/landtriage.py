from landscreen import *
def run():
 z=pd.read_csv('output/landsat-screen.csv',dtype=dict(window=str))
 # Favor small isolated features and separately long thin marine targets as positive controls
 rows=[]
 for tag,g in z.groupby('window'):
  q=g[(g.area_pixels<=36)&(g.cirrus_peak_delta_DN<130)&(g.p90_off<380)]
  with rio.open(source/(tag+'_B8.tif')) as d:
   a=d.read(1)
   for line in q.to_dict(orient='records'):
    x,y=line['x'],line['y'];v=a[y-65:y+66,x-65:x+66]
    if v.shape!=(131,131) or np.min(v)<1:continue
    yy,xx=np.ogrid[-65:66,-65:66];r=np.hypot(xx,yy);b=v[(r>15)&(r<=60)]
    bg=float(np.median(b));mad=max(50.,1.4826*float(np.median(abs(b-bg))))
    shadow=int(np.sum((v<bg-max(4*mad,360))&(xx< -8)&(np.abs(yy)<28)))
    white=int(np.sum((v>bg+max(5*mad,560))&(r>15)&(r<60)))
    core=v[50:-50,50:-50]
    lab,n=nd.label((core>(line['background_DN']+max(260,line['height_DN']*.23))),structure=np.ones((3,3)))
    coords=np.column_stack(np.where(lab==lab[15,15]))
    if len(coords)>1:
     ev=np.linalg.eigvalsh(np.cov(coords.T));ratio=np.sqrt((ev[1]+.2)/(ev[0]+.2))
    else:ratio=1
    line.update(shadow=shadow,white=white,aspect=round(float(ratio),1),isolation=round(float(line['rank_score']/(1+shadow/10+white/30)),1))
    rows.append(line)
 df=pd.DataFrame(rows)
 df['tiny']=(df.area_pixels<=18)&(df.shadow<=8)&(df.white<=14)&(df.p90_off<230)&(df.cirrus_peak_delta_DN<100)
 df['linear']=(df.aspect>=3)&(df.area_pixels>=4)&(df.white<120)&(df.shadow<60)
 df=df.sort_values('isolation',ascending=False)
 for tag,g in df.groupby('window'):
  for k in ['tiny','linear']:
   q=g[g[k]].copy()
   print(tag,k,len(q),q[['order','isolation','height_DN','NIR_peak_delta_DN','SWIR_peak_delta_DN','area_pixels','aspect']].head(3).to_string(index=False),flush=True)
   if len(q):contact(q.to_dict(orient='records'),tag,15);(out/(tag+'.jpg')).rename(out/(tag+'_'+k+'.jpg'))
 df.to_csv('output/landsat-triage.csv',index=False)
if __name__=='__main__':run()
