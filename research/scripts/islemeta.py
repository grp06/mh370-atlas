from other_sensors import *
def cmd(q,n=3):
 with cf.ThreadPoolExecutor(n)as ex:list(ex.map(lambda x:g(*x),q.items()))
if __name__=='__main__':
 q={'isles.json':'https://data-gis.unep-wcmc.org/server/rest/services/Global_Islands/FeatureServer?f=pjson','jsc.html':'https://eol.jsc.nasa.gov/SearchPhotos/','jsc_t.html':'https://eol.jsc.nasa.gov/SearchPhotos/Technical.pl'}
 for i,id in enumerate(['cb9c7c6f1ec546cdb3ae74f0a9390dd9','0613604367334836863f5c0c10e452bf','1786e91b4f9040989d3f62ffaf7e8c4a']):
  q['reef'+str(i)+'.json']='https://data-gis.unep-wcmc.org/portal/sharing/rest/content/items/'+id+'?f=json'
 cmd(q)
