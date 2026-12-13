from islemeta import *
base=json.loads((p/'reef1.json').read_bytes())['url']
island=(p/'isles.json.url').read_text().split('?')[0]
def arc(layer,**kw):
 return layer+'/query?'+urlencode(dict(geometry='70.5,-9,75.9,7.5',geometryType='esriGeometryEnvelope',inSR=4326,spatialRel='esriSpatialRelIntersects',where='1=1',**kw))
def stac(bbox,coll,n):
 return 'https://landsatlook.usgs.gov/stac-server/search?'+urlencode(dict(collections=coll,bbox=bbox,limit=n))
def setup():
 q={'coral.json':base+'?f=pjson'}
 for i in [0,1,2]:
  a=island+'/'+str(i)
  q[f'isles-{i}.json']=a+'?f=pjson'
  q[f'islecount-{i}.json']=arc(a,returnCountOnly='true',f='json')
 for instrument in ['ali','hyperion']:
  q['eocorridor-'+instrument+'.json']=stac('71,-10,77,4',f'eo-1-{instrument}-l1t,eo-1-{instrument}-l1gst',1000)
 q['jscsearch.html']='https://eol.jsc.nasa.gov/Searchphotos'
 cmd(q,4)
if __name__=='__main__':setup()
