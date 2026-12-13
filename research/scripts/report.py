"""Typeset twelve pages using local figures and primary-source links. Coordinates are measured from the top edge."""
import csv,json,math,os,sys,re
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.units import inch
from reportlab import rl_config
rl_config.warnOnMissingFontGlyphs=1
root=Path('public');folder=root/'media';src={a['key']:a['url']for a in csv.DictReader(open('research/output/references.csv'))}
file=root/'pdf'/'mh370-search.pdf';file.parent.mkdir(exist_ok=True)
for k,v in [('R','Arial'),('B','Arial Bold'),('G','Georgia'),('GB','Georgia Bold')]:
 fm.registerFont(TTFont(k,'/System/Library/Fonts/Supplemental/'+v+'.ttf'))
W,H=612,792
c=canvas.Canvas(str(file),pagesize=(W,H),pageCompression=1)
c.setTitle('MH370 | A search near the Maldives and the Chagos Trough')
c.setAuthor('Indian Ocean field atlas');c.setSubject('Search evidence, coverage and controls • 12 December 2026')
ink='#102e3d';navy='#092638';dark='#061d2a';green='#066c65';mute='#466576';tint='#e5efeb';line='#bfcfcd';paper='#fafbf8';white='#ffffff';light='#c5dce3';gold='#ffbf71';teal='#67e6d4';shade='#426474';rust='#ac4e22'
def col(x):return HexColor(x)
def rect(x,y,w,h,fill,r=0):
 c.setFillColor(col(fill))
 if r:c.roundRect(x,H-y-h,w,h,r,stroke=0,fill=1)
 else:c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def rule(x,y,x2,y2,color=line,w=.6):
 c.setStrokeColor(col(color));c.setLineWidth(w);c.line(x,H-y,x2,H-y2)
def length(s,n,f):return fm.stringWidth(s,f,n)
def text(x,y,s,n=11,f='R',color=ink,align='left',space=0):
 s=str(s);l=length(s,n,f)+max(0,len(s)-1)*space
 x1=x-(l if align=='right'else l/2 if align=='center'else 0)
 assert x1>=-1 and x1+l<=W+1 and y<H and y>=0,(pg,s,x1,l,y)
 c.setFillColor(col(color));t=c.beginText(x1,H-y);t.setFont(f,n);t.setCharSpace(space);t.textOut(s);t.setCharSpace(0);c.drawText(t)
 return l
def para(x,y,s,w=532,n=11,leading=15.6,color=ink,f='R',end=None,log=''):
 a=simpleSplit(s,f,n,w)
 for i,row in enumerate(a):text(x,y+i*leading,row,n,f,color)
 bot=y+(len(a)-1)*leading
 if end and bot>end: print('OVERRUN',pg,log,round(bot-end,1),len(a),s[:70],flush=True)
 return bot
def image(k,x,y,w):
 p=folder/(k+'.png')
 with Image.open(p)as im:h=w*im.height/im.width
 c.drawImage(str(p),x,H-y-h,width=w,height=h,mask='auto')
 return y+h
def link(x,y,k,s,n=8.5,color=green):
 l=text(x,y,s,n,'B',color)
 rule(x,y+1.8,x+l,y+1.8,color,.38)
 c.linkURL(src[k],(x,H-y-4,x+l,H-y+n+2),relative=0,thickness=0)
 return x+l
def reflist(links,y=729,verydark=False):
 x=40
 x+=text(x,y,'SOURCES',7.6,'B',gold if verydark else mute,space=1.15)+13
 for i,(key,name) in enumerate(links):
  if i:
   rule(x+6,y-6,x+6,y+.3,shade if verydark else line,.6);x+=13
  x=link(x,y,key,name,8.4,teal if verydark else green)
 if x>577:print('LONG SOURCES',pg,x)
def page(n,section,isnight=False):
 global pg
 pg=n;c.bookmarkPage('p'+str(n));c.addOutlineEntry(section.title(),'p'+str(n),level=0)
 rect(0,0,W,H,navy if isnight else paper)
 text(40,34,'MH370',10.4,'B',white if isnight else ink,space=1.5)
 rule(99,24,99,35,shade if isnight else line,1)
 text(111,34,'INDIAN OCEAN    /    SEARCH NOTES',8,'B',light if isnight else mute,space=.97)
 text(572,34,'12 DEC 2026',8.2,'B',teal if isnight else green,align='right',space=.95)
 rule(40,48,572,48,shade if isnight else line,.67)
 text(40,71,section.upper(),8.3,'B',gold if isnight else green,space=1.43)
 rule(40,747,572,747,shade if isnight else line,.65)
 text(40,767,'MALDIVES  /  CHAGOS TROUGH',7.8,'B',light if isnight else mute,space=1.25)
 text(572,767,f'{pg:02d}  /  12',8.6,'B',white if isnight else ink,align='right',space=.6)
def finish():c.showPage()
def heading(s,n=27.5,y=105):
 while length(s,n,'G')>532:n-=.25
 text(40,y,s,n,'G')
def nums(y,data):
 rule(40,y,572,y);l=532/len(data)
 for i,(v,sub) in enumerate(data):
  x=40+l*i+(12 if i else 0)
  if i:rule(x-12,y+11,x-12,y+54)
  text(x,y+28,v,20.5,'G',green);text(x,y+46,sub,9,'R',mute)
 rule(40,y+63,572,y+63)
def caption(y,s,w=532,end=None):return para(40,y,s,w,9.15,12.2,mute,end=end)
def table(x,y,width,rows,starts,ht=22):
 for i,row in enumerate(rows):
  if not i:rect(x,y,width,ht,tint)
  for k,cell in enumerate(row):
   n=8.6 if i==0 else 9.7;f='B'if i==0 or k==0 else 'R'
   px=x+starts[k]
   if k!=0:
    if length(cell,n,f)>starts[k]-starts[k-1]-7:print('WIDE TABLE',pg,i,k,cell)
   text(px,y+ht*.65,cell,n,f,green if i==0 else ink,'right'if k else 'left')
  y+=ht;rule(x,y,x+width,y,line,.45)
 return y
def one():
 page(1,'01   /   Findings',True)
 text(40,120,'MH370 near',33.5,'G',white)
 text(40,161,'the Maldives',33.5,'G',white)
 text(40,202,'and Chagos',33.5,'G',white)
 para(40,242,'I found no identifiable wreckage or credible MH370 target here.',263,14.8,19,teal,'B',end=286)
 para(40,309,'I compared the flight’s satellite signals with the reported sighting and a possible underwater sound. Both locations were too far away for the aircraft to reach in time.',259,11.6,16.7,white,end=391)
 rule(40,407,297,407,shade)
 text(40,443,'3,391 km',27,'G',gold)
 para(40,464,'The shortest gap between the charted trough and the full 00:19 UTC timing ring. No southern route was assumed.',255,10.75,15.3,light,end=510)
 text(40,549,'17.2 million',27,'G',gold)
 para(40,571,'Accepted sonar returns examined from a 2020 ship transit. It passed near the early X. The arrow, bracket and trough boxes had no returns from that transit.',255,10.75,15.3,light,end=632)
 rule(40,648,297,648,shade)
 para(40,668,'The proposals on X use different locations. Even the southern tip of the bracket is about 236 km north of the trough’s mapped limits.',257,10.35,14.3,white,end=707)
 image('locator_depth',320,64,252)
 para(320,640,'The teal line shows the ship’s track. The orange boxes surround the drawn marks. C1 is a proposed acoustic origin. The blue box shows the gazetteer limits.',251,9.5,13.4,light,end=698)
 reflist([('xearly','Early X'),('xlater','Later drawing'),('gaz','Chagos gazetteer'),('gebco','GEBCO 2026'),('ngdc','NOAA sonar archive')],729,True)
 finish()
def two():
 page(2,'02   /   Satellite timing');heading('The sighting fails a distance test')
 para(40,133,'Each satellite delay puts the aircraft somewhere on a ring. I looked for the shortest possible trip to the witness location, allowing either hemisphere and any heading.',532,11.4,15.6,mute,end=157)
 image('timing',40,170,532)
 caption(437,'The solid curves are the reconstructed timing rings. Dashed lines measure the shortest distances to the island and the proposed C1 sound source. The map is stretched for clarity. All distances use the WGS 84 ellipsoid.',end=453)
 text(40,488,'What the islanders saw',14.2,'B')
 para(40,508,'Kudahuvadhoo residents described a loud aircraft flying southeast at about 06:30 local time. Even using the earlier 00:11 UTC signal, the aircraft had only 79 minutes to cover 3,887 km.',254,10.3,14.1,end=570)
 para(40,580,'Thimarafushi Airport lies 58 km away at 151.1°, close to the 151.4° bearing of the bracket’s south end. An airline executive reported a 06:33 Dash 8 landing. I could not verify the log or identify the aircraft.',254,10.3,14.1,end=663)
 text(324,488,'Minimum average speed',14.2,'B')
 table(324,502,248,[['Maldives','UTC','Required'],['06:15','01:15','3,644 km/h'],['06:30','01:30','2,952 km/h'],['08:00','03:00','1,380 km/h']],[7,128,240],22.4)
 para(324,615,'Even at the latest time tested, the minimum is beyond a 777’s normal flight capability. This calculation allows a direct route from the most favourable point.',247,10.1,14,end=674)
 rule(40,681,572,681)
 caption(697,'I checked the timing bias against 17 ground transmissions in Kuala Lumpur. At sea level, even shortening the last measured slant range by 50 km leaves the wider study area over 3,100 km from the ring.',end=712)
 reflist([('logs','Signal log'),('inmar','Inmarsat method'),('boeing','Boeing analysis'),('witness','Island interviews'),('abc','Local flight account')])
 finish()
def three():
 page(3,'03   /   Seafloor');heading('A close pass and two unresolved rises')
 para(40,131,'On 5 April 2020, Pressure Drop mapped the Suvadiva Channel. The nearest accepted return was 514 m from the reconstructed X, within the uncertainty of placing a hand-drawn mark.',531,11.2,15.3,mute,end=155)
 image('swath',40,166,532)
 caption(386,'One EM 124 multibeam transit, displayed in 25 m bins. Within 5 km of the X, 441,456 accepted returns lay on one side of the mark. The shape of the swath reflects changes in water depth.',end=403)
 text(40,429,'U01',12.8,'B',green)
 text(79,429,'A stronger echo 3.57 km from the X',13.1,'B')
 text(572,429,'1.2660°N   73.2276°E',9.5,'B',mute,'right')
 image('ping-U01',40,444,532)
 caption(631,'One 440 m square, three views. The circle encloses 43 accepted soundings from seven ping records over 14 seconds. The centre is about 1,895 m deep and rises roughly 8 m above the surrounding plane.',end=646)
 para(40,671,'The reported horizontal error is about 45 m. The nominal beam spans roughly 41 × 104 m here. The second feature, U02, blends into broader terrain. Neither resolves an aircraft outline. I would need another pass or much finer imagery to identify either one.',532,10.5,14.2,end=711)
 reflist([('ngdc','Processed GSF'),('file','Segment 0177'),('survey','Transit report'),('carls','Equipment report'),('kongs','Beam widths')])
 finish()
def four():
 page(5,'05   /   Surface imagery');heading('Cloud limited the first day’s view')
 para(40,131,'I checked MODIS, VIIRS and weather imagery for the proposed sites. The orange boxes mark the three northern leads. The long pale box marks the trough. Black wedges show gaps.',531,11.2,15.2,mute,end=156)
 image('earthplate',40,164,532)
 caption(462,'8 March 2014, different acquisition times. Terra had no valid daytime cloud bins in the bracket. Aqua reported 100% mean cloud there, 99.5% at the early X and 74.8% over the trough. Night lights did not establish a vessel identity.',end=490)
 text(40,499,'Similar bright spots appear before and after the flight',14,'B')
 image('landplate',40,512,380)
 para(436,531,'Landsat 8 at 15 m',136,10.7,14,green,'B')
 para(436,551,'Each square spans 1.5 km. The images show different locations. The brackets centre the selected pixels. I adjusted the contrast separately for each scene.',134,9.65,13.2,mute,end=651)
 para(40,675,'No Landsat 8 scene covered a fixed box in the first week. DLR’s public radar catalogue had no regional hits for 8–24 March. I reviewed 118 Landsat cutouts, including 54 from before the loss. Neither group showed an identifiable aircraft part.',532,10.3,14,end=714)
 reflist([('worldview','NASA imagery'),('grid','GridSat'),('landsat','Landsat footprints'),('sample','22 March pixels'),('aster','ASTER search'),('dlr','DLR radar')])
 finish()
def five():
 page(8,'08   /   Hydroacoustics');heading('Could the sound have come from Chagos?')
 para(40,133,'One proposed source of a sound, C1, lies inside the trough at 3.445°S, 74.087°E. It was 3,770 km from the nearest possible aircraft position just 14 minutes earlier.',531,11.3,15.4,mute,end=158)
 nums(175,[('00:33:43.5','C1 origin time, UTC'),('14 min 14 s','after the log-on request'),('15,890 km/h','minimum over 3,770 km')])
 text(40,268,'Why the bearing caught my attention',14.2,'B')
 para(40,289,'The C1 point lies at 300.94° from the Cape Leeuwin hydrophone, inside the reported 301.6° ± 0.75° sector. The sound reached that station around 01:34 UTC. Arrival at a distant receiver is different from the time the sound began.',530,10.9,15.2,end=324)
 para(40,352,'Jean-Yves Royer associated the same arrival with different sounds at other receivers. He favoured the alternative C2 location farther south. Its timing would still require at least 2,283 km/h from the 00:19 ring.',530,10.9,15.2,end=387)
 text(40,415,'An independent check on land',14.2,'B')
 image('seismic',40,430,532)
 caption(640,'These are vertical ground-motion measurements in the Maldives and on Diego Garcia. Shading shows ±30 seconds around a simple water-path arrival estimate. Grey curves show the day before and after.',end=661)
 para(40,681,'The peak levels in both windows were near the 32nd percentile of comparable intervals. Neither stood out. Land instruments can miss underwater sounds. I did not have the restricted CTBTO hydrophone samples.',532,10.4,14,end=714)
 reflist([('royer','Royer, tables 2 and 5'),('atsb','ATSB appendix'),('kaam','KAAM'),('dgar','DGAR'),('hydro','Data access')])
 finish()
def imos_page():
 page(9,'09   /   Original recordings');heading('Two recorders heard a low sound')
 para(40,131,'I recovered the raw samples and corrected start times from the Australian IMOS archive. The strongest five-second intervals in the 5–20 Hz band occurred 53.6 seconds apart.',532,11.2,15.2,mute,end=151)
 bot=image('imos',40,163,532)
 caption(bot+16,'Recorded on 8 March. The levels are relative to the median for each recording. In 96 blocks per site, Scott Reef ranked 16th and Perth 20th. Each recorder sampled about five minutes in every fifteen.',end=450)
 text(40,479,'Which site should hear it first?',14,'B')
 para(40,501,'Scott Reef peaked first. Sound travelling directly from C1 at a common speed of 1,486 m/s would reach Perth first by 18 seconds. To fit the two peaks at the published C1 start time, the Scott Reef path would need to average about 30 m/s faster.',534,10.75,14.4,end=540)
 para(40,564,'Adding Scott Reef led Curtin researchers to a different estimate near the Carlsberg Ridge, 2.11°N, 69.31°E. They considered a geological origin likely if the sounds were related. This point was about 4,361 km from the 00:19 aircraft timing ring.',532,10.75,14.4,end=601)
 rule(40,612,572,612)
 para(40,630,'The two sounds may be unrelated. Changing the band to 8–15 Hz moves the strongest Scott Reef interval 89 seconds later. Its elevated tail continues when the recorder stops. The atlas includes both recordings at 30 times their original speed.',532,10.1,13.7,end=669)
 caption(688,'Data was sourced from Australia’s Integrated Marine Observing System (IMOS) – IMOS is enabled by the National Collaborative Research Infrastructure strategy (NCRIS).',end=709)
 reflist([('archive','IMOS archive · 540 MiB'),('perth','Curtin, June'),('scott','Curtin, September'),('royer','Royer'),('scottraw','Scott Reef data')])
 finish()
def six():
 page(10,'10   /   Drift and debris');heading('Two drifting buoys, two different paths')
 para(40,132,'A buoy near the Maldives travelled almost due west. One near Chagos barely moved overall. I tested two current models against their tracks before using them to look for debris.',532,11.35,15.5,mute,end=158)
 image('coast',40,168,532)
 caption(445,'White lines show two weeks of measured drift. Coloured paths start in the four search boxes. Pink paths run backward from points off Baarah, where a metal sphere was reported in late March. The model paths are a sample.',end=471)
 table(40,484,532,[['Buoy after 14 days','Net movement','GlobCurrent error','GLORYS error'],['North of equator','1,260 km','647 km','101 km'],['Southern trough vicinity','36 km','43 km','38 km']],[8,262,407,524],21)
 text(40,575,'The Baarah report',13.6,'B')
 para(40,596,'I found no traceable part number. Across 1,936 releases per model, no daily position reached within 100 km of Baarah in 17 days. Some paths stopped early. The object’s buoyancy and journey are unknown.',251,10.35,14.2,end=683)
 text(321,575,'What would change the case',13.6,'B')
 para(321,596,'The most useful new evidence would be an independent high-resolution pass over the seabed features or a traceable part. The timing conflict remains. I would not send a recovery vessel on this evidence.',251,10.35,14.2,end=683)
 rule(40,686,572,686)
 caption(703,'The confirmed flaperon was recovered on Réunion. The long-term drift tests cannot reliably identify a starting area.',end=717)
 reflist([('buoy','North buoy'),('buoy2','South buoy'),('glob','GlobCurrent'),('glorys','GLORYS'),('ba','Baarah photos'),('debris','Official debris list')])
 finish()
def addu_page():
 page(7,'07   /   Addu Atoll');heading('A map link from 2014 leads to a reef')
 para(40,131,'A 4 September post described what looked like debris and a cross. Its Yahoo link preserved a map view about 230 m off Hithadhoo. I could recover the bounds, but not the original image or its date.',532,11.2,15.3,mute,end=154)
 bot=image('addu',40,165,532)
 caption(bot+15,'The upper charts show bright peaks in a 218 × 156 m map view. The gold brackets locate that same area in the Landsat images below. Each image spans about 1 km. Contrast varies by scene.',end=629)
 para(40,653,'WorldView-2 captured the reef on 19 September 2014, 15 days after the post. Breaking waves and bright spots are visible. I couldn’t identify an aircraft part. The 22 March Landsat view is clouded over. The clearer March and April images have 15 m pixels, too coarse to rule out small debris.',532,10.65,14.5,end=705)
 reflist([('addupost','Original post'),('adduacq','19 September metadata'),('adduwb','Historical map'),('adduapr','7 April scene'),('reef','Reef boundaries')])
 finish()
def colvo_page():
 page(12,'12   /   A submerged reef');heading('A closer look at Colvocoresses Reef')
 para(40,131,'Five of the 484 paired releases from the trough first passed within 10 km of this reef in both current models. They came from two starting points on the western side of the trough.',532,11.0,15.1,mute,end=150)
 bot=image('colvo',40,161,532)
 caption(bot+15,'The lines stop after the first close approach. The white frame on the map shows the same 16.6 by 12.8 km area in each Landsat view. Blue marks shallow water. Bright clouds cast dark shadows. Contrast varies by date.',end=521)
 text(40,553,'Would debris stay here?',13.5,'B')
 para(40,574,'A 1979 survey found the top of the reef about 10 m underwater. The models passed 4.9–10.0 km away between late 8 March and midday 12 March. Nothing in the models holds debris at the reef until the next image.',250,10.25,14.1,end=658)
 text(319,553,'The 22 March image',13.5,'B')
 para(319,574,'I reviewed 62 compact bright spots. For 19, a nearby dark patch lined up with a possible cloud shadow to within 10°. The February control produced 134 spots. The same filter sampled a larger area that day.',253,10.25,14.1,end=658)
 rule(40,671,572,671)
 para(40,691,'I found no recognizable aircraft part. A nearby pass in a drift model cannot establish a crash, a beaching or a recovery site. The atlas includes all 62 cutouts and the separate SPOT 5 record near Diego Garcia.',531,10.2,13.65,end=709)
 reflist([('usgsreef','USGS survey'),('nasareef','NASA history'),('reef','Reef polygons'),('reef02','18 February'),('reef03','22 March'),('reef04','23 April')])
 finish()
def records():
 page(11,'11   /   Records worth checking');heading('A ship passage and a shoreline test')
 para(40,129,'Four weather reports place the cargo ship Emirates Nile on an eastbound passage. A direct route between the middle two would pass 3.5 km from the early X at 01:23 UTC. Its actual track is unknown.',532,10.75,14.3,mute,end=149)
 bot=image('ship',63.5,159,485)
 caption(bot+15,'Only the cyan points are measured positions. They are 18 hours apart and rounded to tenths of a degree. I found no account of a sighting by the crew. A bridge log could establish where the ship was.',end=430)
 text(40,453,'Where to check early coastal reports',13.35,'B')
 # Preserve the map’s aspect ratio. Both panels use matching releases.
 bot=image('passes',94.5,466,423)
 para(40,bot+15,'If material started near the arrow on 8 March, both current models first brought 199 of 484 matched scenarios within 10 km of Huvadhu. The most useful dates to check are 9–11 March. This test cannot establish a beaching, and I found no verified recovery there.',532,10.1,13.5,end=711)
 reflist([('ico','NOAA weather reports'),('dwd','Ship register'),('islands','Global Islands'),('glorys','GLORYS'),('glob','GlobCurrent')])
 finish()

def scan_page():
 page(4,'04   /   Sonar controls');heading('Does the bright echo follow one beam?')
 para(40,131,'I compared the two patches with nearby measurements from the same instrument. A single persistently bright beam would tend to leave a vertical stripe in these plots.',532,11.2,15.2,mute,end=153)
 bot=image('scan',40,165,532)
 caption(bot+15,'Each row is a ping record and each column is a beam number. The white outline encloses accepted measurements within 32 m of the selected centre. It does not trace the shape of an object.',end=456)
 text(40,478,'U01 stands out in two comparisons',14,'B')
 para(40,500,'For each record I compared the central echo with returns 96–216 m away. I adjusted for the angle of the sound beam first. U01 was brighter in all seven records, including when I used the same beam numbers on neighbouring records.',532,10.5,14.2,end=533)
 table(40,548,532,[['Difference at U01','Smallest','Median','Largest'],['Same beams on other records','+15.5 dB','+17.0 dB','+21.5 dB'],['Other beams on the same record','+16.0 dB','+18.5 dB','+20.0 dB']],[8,309,419,524],20)
 para(40,636,'The seven records come from four closely spaced transmissions or pairs. Their footprints overlap. Most rejected readings nearby share the same −100 dB value, so I left them out. A gap in the processed file cannot establish an acoustic shadow.',532,10.6,14.4,end=675)
 caption(691,'A simple faulty-beam explanation looks weaker. Rock, seabed relief and processing effects are still plausible. The most useful missing data are the original seabed image records around 05:33–05:37 UTC on 5 April 2020.',end=710)
 reflist([('file','Measured returns'),('ngdc','NOAA archive'),('carls','Equipment report'),('ntracks','Other surveys'),('wam','Wreck comparisons')])
 finish()
def shadow_page():
 page(6,'06   /   Optical checks');heading('Bright spots and their shadows')
 para(40,131,'I checked 300 places where simulated floating objects fell inside Landsat scenes. Sixteen cutouts held 18 bright peaks. The two examples below show why a white mark alone is weak evidence.',532,11.2,15.25,mute,end=156)
 bot=image('shadows',40,165,532)
 caption(bot+15,'Gold circles mark bright peaks. Teal circles mark the darkest nearby smoothed patch. The dashed lines point away from the sun. Each view spans 3.015 km. The scenes were acquired on different days and stretched separately.',end=498)
 text(40,518,'A cloud is a plausible explanation',13.8,'B')
 para(40,540,'In the first image, the dark patch lies at 261.6°. A shadow would point at 261.1°. The difference is 0.6° before rounding the bearings. In both examples the directions stayed within 10° under all nine settings tested.',532,10.6,14.4,end=575)
 para(40,602,'Across all 18 peaks, five aligned within 10° using the middle setting. The count varied from two to seven as the search distance changed. Some scenes overlap, so these are not independent observations.',532,10.6,14.4,end=634)
 rule(40,652,572,652)
 para(40,673,'The trough itself had little usable detail. Only about 8 km² of the 22 March imagery passed my ocean-background filter inside its mapped bounds. No bright object there passed the shape and contrast checks.',532,10.7,14.6,end=711)
 reflist([('widecatalog','Scene times and sun angles'),('edge','Trough image'),('glob','GlobCurrent'),('glorys','GLORYS'),('sunspot','Sample 58 source')])
 finish()

for fn in (one,two,three,scan_page,four,shadow_page,addu_page,five,imos_page,six,records,colvo_page):fn()
c.save();print(file,file.stat().st_size)
