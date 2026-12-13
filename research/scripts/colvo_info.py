from colvo_source import *
from bs4 import BeautifulSoup
import pymupdf as fitz
def metadata():
 jobs={day+'-MTL.txt':archive(day)['MTL']for day in ['20140218','20140306','20140322','20140407','20140423']}
 jobs.update({'USGS-1979.pdf':'https://pubs.usgs.gov/of/1979/0726/report.pdf','NASA.html':'https://science.nasa.gov/missions/landsat/avoiding-rock-bottom-how-landsat-aids-nautical-charting/','fish.html':'https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0191448','bangor.html':'https://www.bangor.ac.uk/news/archive/bangor-scientists-in-the-indian-ocean-18340'})
 def work(job):
  fn,url=job;p=root/fn
  try:
   if not p.is_file():
    resp=requests.get(url,timeout=55);print(fn,resp.status_code,len(resp.content),flush=True)
    resp.raise_for_status();p.write_bytes(resp.content);Path(str(p)+'.url').write_text(url)
   if p.suffix=='.html':p.with_suffix('.txt').write_text(BeautifulSoup(p.read_bytes(),'html.parser').get_text(' ',strip=True))
   if p.suffix=='.pdf':
    doc=fitz.open(p);p.with_suffix('.txt').write_text('\n'.join(page.get_text()for page in doc))
    for i,page in enumerate(doc):
     if i>5:break
     page.get_pixmap(matrix=fitz.Matrix(1.15,1.15)).save(str(root/f'usgs-{i}.png'))
  except Exception as e:print(fn,str(e)[:116])
 with ThreadPoolExecutor(3)as e:list(e.map(work,jobs.items()))
if __name__=='__main__':metadata()
