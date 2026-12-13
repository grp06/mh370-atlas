from controlmeta import fetch,batch,base
from bs4 import BeautifulSoup
from pathlib import Path
import re
if __name__=='__main__':
 q={'news44.pdf':'https://archive.chagos-trust.org/images/uploads/documents/Chagos_News_44.pdf','cctus.html':'https://www.cctus.org/scholarBlog.html','bangor.html':'https://www.bangor.ac.uk/news/archive/bangor-scientists-in-the-indian-ocean-18340','chagostrust.html':'https://chagos-trust.org/news/biot-science-expedition-2014-comes-to-a-close','chagosmarch.html':'https://chagos-trust.org/news/ile-vache-marine-bird-habitat-restoration-project-reconnaissance','blog23.html':'https://trccblog.blogspot.com/2014/03/chagos-expedition-march-23.html','blogm.html':'https://trccblog.blogspot.com/2014/03/'}
 batch(q)
 for k in q:
  p=(base/k).with_suffix('.txt')
  if not p.exists():continue
  s=p.read_text();print(k,'targets',re.findall('.{0,45}(?:litter|debris|MH ?370|flotsam|washed (?:up|ashore)|aircraft|wreckage|plane|sea.?rch).{0,50}',s,re.I)[:4])
