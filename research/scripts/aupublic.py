from controlmeta import *
e='https://ecat.ga.gov.au/geonetwork/srv/api/records/'
u={'high':'7c59b965-ec36-40dd-95da-ba54eb7cd777','backscatter':'1c8691f4-d7a0-c4f2-e053-10a3070adc83','marine':'6a1e94f5-471a-4f4e-8e2d-70702d3274b3','seabed':'0bf01609-fde2-3d9c-e054-00144fdd4fa6','rel':'d887e71a-71dc-4851-94a9-920f7b7cc7e5'}
if __name__=='__main__':
 q={k+'.xml':e+v+'/formatters/xml'for k,v in u.items()}
 q.update({'wa.html':'https://visit.museum.wa.gov.au/learn/news-stories/19th-century-shipwrecks-found-during-search-mh370','aufaq.html':'https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release/faqs','ausseabed.html':'https://www.ausseabed.gov.au/data','restore.html':'https://portal.ga.gov.au/restore/b3ff4bf3-8f45-43c1-b7f6-331eedf107b8','aodndata.html':'https://portal.aodn.org.au/details/7c59b965-ec36-40dd-95da-ba54eb7cd777'})
 batch(q)
