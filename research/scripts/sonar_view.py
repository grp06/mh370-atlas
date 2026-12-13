from sonar_grid import *
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import colors
from scipy.ndimage import gaussian_filter as gf
def blur(a,s):
 b=gf(np.where(np.isfinite(a),a,0.).astype('f'),s,mode='constant')
 m=gf(np.isfinite(a).astype('f'),s,mode='constant')
 return np.divide(b,m,out=np.full_like(b,np.nan),where=m>.002)
def img(g):
 u0,v0,u1,v1=g['bnds'];dx=int(g['dx']);x=(np.arange(g['dep'].shape[1])+.5)*dx+u0;y=(np.arange(g['dep'].shape[0])+.5)*dx+v0
 return x,y,[u0,u1,v0,v1]
def show(label,where,lim=None):
 g=dict(np.load('analysis/'+label+'.npz'));d=g['dep']; a=g['norm'];n=g['pings']
 x,y,ext=img(g)
 if lim is None:lim=ext
 l,r,b,t=lim
 sl=np.s_[max(0,np.searchsorted(y,b)):np.searchsorted(y,t),max(0,np.searchsorted(x,l)):np.searchsorted(x,r)]
 d=d[sl];a=a[sl];n=n[sl]
 print(label, d.shape,np.nanpercentile(d,[1,10,50,90,99]),np.nanpercentile(a,[1,10,50,90,99]),np.percentile(n[n>0],[1,10,50,90,99]))
 fig,axes=plt.subplots(4,1,figsize=(16,10),dpi=100,layout='constrained')
 for ax,z,cm,lo,hi,title in zip(axes,[d,blur(d,4)-blur(d,.8),a,np.where(n>0,n,np.nan)],['viridis_r','RdBu_r','magma','cividis'],[np.nanpercentile(d,2),-5,-10,1],[np.nanpercentile(d,98),5,10,5],['Depth','Local relief','Amplitude','Ping count']):
  ax.set_facecolor('#e6eaf0');im=ax.imshow(np.where(np.isfinite(d),z,np.nan),extent=np.array(lim)/1000,origin='lower',vmin=lo,vmax=hi,cmap=cm,aspect='auto',interpolation='nearest')
  fig.colorbar(im,ax=ax,fraction=.02);ax.set_ylabel(title)
 fig.savefig('analysis/'+where+'.jpg',dpi=105);plt.close(fig)
if __name__=='__main__':
 show('transit','transit_view');show('bank','bank_view',[4500,13500,-3200,0]);show('transit','nearcross',[-10000,16000,-5000,500])
