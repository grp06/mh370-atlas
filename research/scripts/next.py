from geosources import *
from stationdata import gfz,iris,args
import urllib.parse as up
q={}
for i in [101668,300234060650120]:
 q[f'gdp_{i}.csv']=f'https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,ve,vn,drogue_lost_date&ID={i}&time%3E=2014-03-08T00:00:00Z&time%3C=2015-07-30T00:00:00Z'
for n in ['PALK','HMDM']:
 a=args('II' if n=='PALK' else 'GE',n)
 q[n+'_alt.mseed']=(iris+'dataselect/1/query',a);q[n+'_alt_meta.txt']=(iris+'station/1/query',dict(a,format='text',level='channel'))
for n in ['KAAM','DGAR']:
 for day in [7,9]:
  p=args('II' if n=='DGAR' else 'GE',n,'2014-03-%02dT00:00:00'%day,'2014-03-%02dT04:00:00'%day)
  if n=='DGAR':p['location']='00'
  q[f'{n}_control{day}.mseed']=((iris if n=='DGAR' else gfz)+'dataselect/1/query',p)
q['windcmems.json']='https://stac.marine.copernicus.eu/metadata/WIND_GLO_PHY_L4_MY_012_006/product.stac.json'
for v in ['u','v']:
 for year in [2014,2015]:
  q[f'{v}wind{year}.dds']='https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis.dailyavgs/surface_gauss/'+v+'wnd.10m.gauss.'+str(year)+'.nc.dds'
q['glacier.json']=('https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o',{'prefix':'LC08/01/145/059/LC08_L1TP_145059_20140322','maxResults':30})
for name in ['AST_L1A','AST_L1T','AST_L1B','MOD021KM','MYD021KM','VNP02DNB','VNP02IMG','VJ102IMG']:
 q[f'cmr_{name}.json']=('https://cmr.earthdata.nasa.gov/search/granules.json',dict(short_name=name,temporal="2014-03-08T00:00:00Z,2014-03-"+('14T23:59:59Z' if name.startswith('AST') else '09T23:59:59Z'),bounding_box='72,-9.5,76.5,3',page_size=200))
q['landsat_all.json']=('https://landsatlook.usgs.gov/stac-server/search',dict(collections='landsat-c2l1',bbox='72,-9.5,76.5,3',datetime='2014-02-25T00:00:00Z/2014-04-08T23:59:59Z',limit=100))
batch(q,5)
