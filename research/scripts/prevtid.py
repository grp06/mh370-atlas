from geosources import *
from bs4 import BeautifulSoup as BS
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
url='https://data.ceda.ac.uk/bodc/gebco/global/'
fetch(('cedalist.html',url))
def children(path):
 b=BS((folder/path).read_text(),'html.parser')
 return [i['href']for i in b.select('a[href]')if i['href'].startswith('/bodc/gebco/global/')and not i.select('code') or i['href'].endswith('.nc?download=1') ]
def walk(link):
 a=link.strip('/').split('/')[-1]
 for j in range(4):
  tag=f'ceda-{a}-{j}.html'
  fetch((tag,urljoin(url,link)))
  if not (folder/tag).exists():return
  links=children(tag);print(tag,links[:8],flush=True)
  net=next((z for z in links if z.endswith('.nc?download=1')),None)
  if net:
   z=net.split('?')[0].replace('dap.ceda.ac.uk/bodc/','dap.ceda.ac.uk/thredds/dodsC/bodc/')+'.dods?tid[17760:2:21599][60000:2:63839]';fetch((f'tid-east-{a[-4:]}.dods',z));return
  valid=[k for k in links if any(tt in k.lower().strip('/').split('/')[-1]for tt in ('_tid','type','netcdf','tid','_nc'))]
  if not valid:return
  link=valid[0]
if (folder/'cedalist.html').exists():
 a=children('cedalist.html');print(a[:19],flush=True)
 with ThreadPoolExecutor(2)as t:list(t.map(walk,[z for z in a if z.rstrip('/').endswith(('2024','2023','2022','2021'))]))
