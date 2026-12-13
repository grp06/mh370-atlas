"""Two independently normalized IMOS records on the published corrected UTC clock.
The audio is a filtered, accelerated measurement, with no synthetic sounds added."""
from imos_signal import *
from atlas_maps import folder,pat,navy,navy2,cyan,blueline,salt,sea,gold,plt,colors
from scipy.io import wavfile
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Rectangle
from arrival_crosscheck import timefmt
def samples():
 for t in observations():
  if not t['target']:continue
  b=loadfrom(t)
  y,dur=decode(b)
  assert abs(len(y)/rate-dur)<.011
  yield t,y
def draw():
 fig=plt.figure(figsize=(12.0,5.65),facecolor=navy)
 bg=colors.LinearSegmentedColormap.from_list('power',[navy,'#123b54','#17637b','#4ccabd','#f8cf79','#fff1bd'])
 axleft=.178;axw=.788
 fig.text(.026,.943,'08 MAR 2014',color=gold,fontproperties=pat(10,1))
 fig.text(.177,.943,'5–20 Hz   /   five-second level above the recording median',color=salt,fontproperties=pat(11,1))
 fig.text(.965,.943,'Frequency below each trace',ha='right',color=blueline,fontproperties=pat(10))
 data=pd.read_csv('output/imos-levels.csv')
 for j,(t,y)in enumerate(samples()):
  sid=t['id'];base=[.554,.126][j];top=base+.325
  a=fig.add_axes((axleft,base+.141,axw,.186));b=fig.add_axes((axleft,base,axw,.137))
  stats0,env=stats(y);pos=t['s']+stats0['peak_offset_s'];s=t['s']+np.arange(len(y))/rate
  rms=20*np.log10(np.maximum(env,1e-6)/stats0['rms_median_counts'])
  ent=data[(data.id==sid)&(data.target)&(data.band_hz=='5-20')].iloc[0]
  assert abs(pos-ent.s-ent.peak_offset_s)<.001
  fig.text(.027,top-.02,t['station'],color=salt,fontproperties=pat(13,1))
  fig.text(.027,top-.071,'IMOS  '+str(sid),color=blueline,fontproperties=pat(10))
  fig.text(.027,top-.143,timefmt(round(pos,1))[:-2],color=gold,fontproperties=pat(12.5,1))
  fig.text(.027,top-.193,f'+{float(ent.contrast_db):.1f} dB',color=cyan,fontproperties=pat(11,1))
  fig.text(.027,top-.259,'Rank  %d / %d'%(ent.rank_in_set,ent.blocks_in_set),color=blueline,fontproperties=pat(10))
  f,tt,ps=signal.spectrogram(y,fs=rate,window='hann',nperseg=200,noverlap=185,nfft=200,detrend='constant',scaling='density')
  img=10*np.log10(np.maximum(ps,1e-12));img-=np.median(img,axis=1,keepdims=True)
  b.imshow(img,aspect='auto',origin='lower',extent=[t['s']+tt[0]-.075,t['s']+tt[-1]+.075,f[0]-.25,f[-1]+.25],cmap=bg,vmin=-6,vmax=29,interpolation='bilinear')
  for ax in [a,b]:
   for sp in ax.spines.values():sp.set_visible(False)
   ax.set_facecolor(navy);ax.tick_params(length=0,pad=5,labelcolor=blueline,colors=blueline)
   ax.set_xlim(5400,5670);ax.set_xticks(np.arange(5400,5671,30))
   ax.set_axisbelow(True)
   for tick in ax.get_yticklabels()+ax.get_xticklabels():tick.set_fontproperties(pat(9))
  a.set_xticklabels([]);a.set_ylim(-11,26);a.set_yticks([-10,0,10,20],['−10','0','10','20'])
  a.grid(axis='y',alpha=.19,color=blueline,linewidth=.65);a.grid(axis='x',alpha=.08,color=blueline,linewidth=.5)
  a.plot(s[::5],rms[::5],color=cyan,lw=1.4)
  a.axvline(pos,color=gold,lw=1.1,linestyle=(0,(2,2)))
  a.plot(pos,stats0['contrast_db'],'o',color=gold,markersize=5.1)
  b.set_ylim(0,45);b.set_yticks([10,30],['10 Hz','30 Hz'])
  b.plot([pos,pos],[1,45],lw=.85,color=gold,alpha=.8,linestyle=(0,(3,3)))
  if j==1:
   b.xaxis.set_major_formatter(FuncFormatter(lambda v,i:timefmt(v)[0:8]))
  else:b.set_xticklabels([])
  for ax in [a,b]:
   for v in ax.get_yticklabels()+ax.get_xticklabels():v.set_fontproperties(pat(9.15))
 ax=fig.add_axes((axleft,.028,.16,.014))
 ax.imshow(np.linspace(0,1,256)[None,:],aspect='auto',cmap=bg);ax.set_axis_off()
 fig.text(.348,.027,'Brighter pixels show stronger sound relative to each frequency’s median.',color=blueline,fontproperties=pat(8.6))
 fig.text(.969,.027,'Time recorded in UTC',color=salt,fontproperties=pat(9.1,1),ha='right')
 fig.savefig(folder/'imos.png',dpi=177,facecolor=navy);plt.close(fig)
def audio():
 # 01:30:00 through 01:34:30, 270 s at 30x speed, rendered as mono 12 kHz (4x interpolated 100 Hz series, played 30x faster).
 for t,y in samples():
  a=int(round((5400-t['s'])*rate));b=a+270*rate
  z=signal.resample_poly(waveform(y)[a:b],4,1);assert len(z)==9*12000
  z=z/max(abs(z))*.79;fade=np.sin(np.linspace(0,np.pi/2,300))**2
  z[:300]*=fade;z[-300:]*=fade[::-1]
  wavfile.write(folder/('imos-%s.wav'%t['id']),12000,(z*32767).round().astype('<i2'))
  print(t['id'],'s',len(z)/12000,'peak at',round((t['s']+stats(y)[0]['peak_offset_s']-5400)/30,3))
def variants():
 rr=[]
 for t,y in samples():
  for lo,hi in [(3,15),(5,20),(6,16),(8,15),(5,25),(10,20),(25,45)]:
   for length in [2,5,10,15,20]:
    stat,r=stats(y,(lo,hi),length)
    rr.append(dict(id=t['id'],station=t['station'],band_hz=f'{lo}-{hi}',duration=length,peak_utc=timefmt(t['s']+stat['peak_offset_s']),**stat))
 pd.DataFrame(rr).to_csv('output/imos-sensitivity.csv',index=False)
if __name__=='__main__':draw();audio();variants()
