"use strict";
const D=JSON.parse(document.getElementById('pack').textContent);
const $=id=>document.getElementById(id), $$=s=>Array.from(document.querySelectorAll(s));
const num=(v,k=0)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:k,maximumFractionDigits:k});
const latlon=(x,y,n=3)=>num(Math.abs(y),n)+'°'+(y<0?'S':'N')+' · '+num(Math.abs(x),n)+'°'+(x<0?'W':'E');
const sign=(x,k=1)=>(x>0?'+':'')+num(x,k);
const clock=v=>String(Math.floor(v/60)).padStart(2,'0')+':'+String(v%60).padStart(2,'0');
const clamp=(n,a,b)=>Math.max(a,Math.min(n,b));
const color=['#65ebd4','#beb1ff','#ffbf71','#70b8ff'];
const select=(id,val)=>$(id).querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.k==val)));
function onSelect(id,callback){$(id).addEventListener('click',event=>{const b=event.target.closest('button');if(!b||b.disabled)return;select(id,b.dataset.k);callback(b.dataset.k)})}
function makeButtons(id,pairs){for(let [k,name]of pairs){let b=document.createElement('button');b.textContent=name;b.dataset.k=k;b.setAttribute('aria-pressed','false');$(id).appendChild(b)}}
function imageFor(tag){return D.img[tag]}
$$('[data-fig]').forEach(el=>{el.src=imageFor(el.dataset.fig);el.loading='lazy'});
$$('a[data-ref]').forEach(el=>{el.href=D.url[el.dataset.ref];el.target='_blank';el.rel='noreferrer noopener'});
const nav=$$('.mast nav a');
function active(){let index=0;nav.forEach((a,i)=>{if($(a.hash.slice(1)).getBoundingClientRect().top<155)index=i});nav.forEach((a,i)=>a.classList.toggle('current',i===index))}
window.addEventListener('scroll',active,{passive:true});active();
let loc='cross',back='depth';
const sites=[
 ['cross','Early X','Suvadiva Channel',1629,3950,'This earlier map was marked between Laamu and Huvadhu. The ship recorded 6.26 million accepted returns in the surrounding box. The centre of the X lies just outside the measured strip.'],
 ['arrow','Arrow','East of the southern atolls',2530,3829,'The arrow ends about 67 km from the closest accepted return in the selected transit files. The regional grid shows only broad seafloor relief.'],
 ['bracket_mid','Bracket','Across the equator',4561,3759,'The drawn line runs from about 0.16°N to 0.89°S. Its midpoint is about 217 km from the nearest return in these survey files.'],
 ['trough_reference','Trough','Chagos Trough',5393,3665,'This is the gazetteer reference point. The full box spans 3–9°S and has a median mapped depth of 4,644 m. Its nearest corner lies 3,391 km from the timing ring.'],
 ['C1','C1 sound','Possible acoustic origin',4934,3770,'One uncertain match between hydrophone arrivals puts a sound here at 00:33:43.5 UTC. Its timing is incompatible with MH370. The nearest return in the examined transit is 523 km away.'],
 ['witness','Sighting','Kudahuvadhoo',null,3961,'Islanders reported a low-flying aircraft. The sighting does not establish its identity. The timing check below gives it the earliest of the final two radio signals as a starting point.']];
makeButtons('sitePicker',sites.map(s=>s.slice(0,2)));
function place(){
 const s=sites.find(a=>a[0]===loc),[x,y]=D.marks[loc];
 select('sitePicker',loc);select('locMode',back);
 $('locatorImg').src=imageFor('locator_'+back);
 $('locKey').textContent=back==='depth'?'Pale water is shallower. Dark blue is deeper. The teal line is the ship’s track, not the width it mapped. Boxes show the areas tested.':'GEBCO 2026 source codes. Teal marks multibeam cells, slate marks sounding-constrained or other measured cells and navy marks gravity-guided interpolation. Cells are about 460 m wide.';
 $('locDot').style.left=(x-71)/6*100+'%';$('locDot').style.top=(3.5-y)/13.25*100+'%';
 $('siteInfo').innerHTML='<h3>'+s[2]+'</h3><p class="coord">'+latlon(x,y,loc==='C1'?3:2)+'</p><p>'+s[5]+'</p><div class="stats">'+(s[3]?'<div><b>'+num(s[3])+' m</b>GEBCO cell depth</div>':'')+'<div><b>'+num(s[4])+' km</b>to the 00:19 ring</div></div>';
}
onSelect('sitePicker',v=>{loc=v;place()});onSelect('locMode',v=>{back=v;place()});place();
$('locMap').addEventListener('click',e=>{const r=$('locMap').getBoundingClientRect();const x=71+6*(e.clientX-r.left)/r.width,y=3.5-13.25*(e.clientY-r.top)/r.height;
 const distance=s=>Math.hypot(D.marks[s[0]][0]-x,D.marks[s[0]][1]-y);loc=sites.slice().sort((a,b)=>distance(a)-distance(b))[0][0];place()});
function calcTime(){const v=+$('witnessTime').value;const t=(v-300)*60-659.928;
 $('clock').textContent=clock(v);$('speed').textContent=num(3886.6985*3600/t)+' km/h';
 $('timeRead').textContent='At '+clock(v-300)+' UTC, the aircraft would have '+Math.floor(t/3600)+' h '+Math.floor((t%3600)/60)+' min to cover at least 3,887 km.'}
$('witnessTime').oninput=calcTime;calcTime();
const decoded=new Map();
async function inflate(key){
 if(decoded.has(key))return decoded.get(key);
 const src=D.bin[key];
 const q=src.startsWith('/data/') ? new Uint8Array(await (await fetch(src)).arrayBuffer()) : Uint8Array.from(atob(src),c=>c.charCodeAt(0));
 let buf;
 if(window.DecompressionStream){const stream=new Blob([q]).stream().pipeThrough(new DecompressionStream('deflate'));buf=await new Response(stream).arrayBuffer()}
 else throw new Error('Compressed data require a modern browser.');
 const v=new Int16Array(buf);decoded.set(key,v);return v;
}
const grids={
 U01:['U01 · About 3.57 km from the X','At 1.2660°N, 73.2276°E the centre is about 1,895 m deep. Seven ping records in 14 seconds show a rise of about 8 m. Its echo is stronger than its surroundings. Gaps on both sides and a 45 m reported horizontal error prevent a reliable outline.','A 32 m radius encloses 43 accepted returns. The three views show exactly the same 440 m square. The gray gaps contain no accepted measurements.'],
 U02:['U02 · About 2.66 km from the X','Around 1.2755°N, 73.2328°E the centre lies 1,821 m down. The relief continues into a larger rise. Its apparent height changes from about 15 to 25 m as the surrounding reference ring changes.','The circle has a 32 m radius. The core contains 47 accepted returns in six ping records over about nine seconds. This is one pass.'],
 cross:['A gap beside the X','The gold ring is centred on the reconstructed mark. The nearest accepted return is 514 m away. The nearest thousand metres contain 9,613 accepted soundings, all on one side of the mark.',null],
 bank:['The shallow bank','This section is east of the early X. At the crest, the water is about 279 m deep. Smaller bins show a strip of much denser measurements. A separate check at 5 m spacing found no feature passing both the shape and echo tests.',null],
 W19:['W19 · About 24 km east of the X','A roughly 5 m rise appears beside a depression. Seven ping records support the central estimate. The median reported horizontal error is about 41 m. The paired topography does not establish a manufactured object.','The circle marks a 43.75 m radius. All three views cover a 440 m square.'],
 W03:['W03 · About 218 km from the X','This comparison feature was one of the strongest compact returns elsewhere along the ship track. Five ping records show an 11 m rise and a stronger echo. The 57 m horizontal error is comparable with the scale being investigated.','The circle marks a 43.75 m radius. All three views cover a 440 m square.']
};
const chan={
 depth:['m','#e3ecc3,#80d9c2,#349ea6,#216182,#163a60,#0b2138','Mean water depth, positive down. Pale is shallower. The display stretches to the local range.'],
 relief:['m','#053061,#4393c3,#f7f7f7,#d6604d,#67001f','Red marks rises and blue marks lows. This view subtracts two local depth averages. The estimates below use a separate fitted plane.'],
 echo:['dB','#000004,#51127c,#b73779,#fc8961,#fcfdbf','Light marks stronger echo after correcting for the typical beam angle response in each source file. Brightness alone cannot identify a material.'],
 pings:['','#440154,#3b528b,#21918c,#5ec962,#fde725','The number of ping records contributing to each bin. Yellow means five or more. The pings are correlated, all from a single vessel pass.']};
let site='U01',mode='relief',probeX,probeY;
function probe(ix,iy){
 const g=D.grid[site];probeX=clamp(ix,0,g.width-1);probeY=clamp(iy,0,g.height-1);
 const u=$('probe');u.hidden=false;u.style.left=(probeX+.5)*100/g.width+'%';u.style.top=(probeY+.5)*100/g.height+'%';
 const a=decoded.get('grid_'+site);if(!a)return;
 let n=6*(g.width*probeY+probeX);const far=Math.hypot(g.start[0]+g.dx*(probeX+.5),g.start[1]-g.dx*(probeY+.5))/1000;
 const s=a[n]===-32768?'<b>No accepted return</b> in this bin.':'<b>'+num(a[n]/10,1)+' m</b> deep &nbsp; · &nbsp; '+sign(a[n+1]/10)+' m relief &nbsp; · &nbsp; '+sign(a[n+2]/10)+' dB &nbsp; · &nbsp; '+a[n+3]+' ping record'+(a[n+3]===1?'':'s')+' &nbsp; · &nbsp; '+a[n+4]+' returns &nbsp; · &nbsp; '+num(a[n+5]/10,1)+' m mean horizontal error';
 $('pointRead').innerHTML=s+' &nbsp; · &nbsp; '+num(far,2)+' km from X';
}
async function setGrid(reset=true){
 let k=site,g=D.grid[k],[mn,mx]=g[mode],[unit,palette,note]=chan[mode],meta=grids[k];
 $('gridSite').value=k;select('gridMode',mode);
 const im=$('gridImg');im.style.aspectRatio=g.width+'/'+g.height;im.src=imageFor('grid_'+k+'_'+mode);
 $('gridScale').textContent=num(g.dx*g.width/1000,2)+' km wide · '+g.dx+' m bins';
 let m=$('gridMark');m.hidden=k==='bank';m.style.left=100*(g.point[0]-g.start[0])/(g.width*g.dx)+'%';m.style.top=100*(g.start[1]-g.point[1])/(g.height*g.dx)+'%';
 $('vmin').textContent=num(mn)+' '+unit;$('vmax').textContent=num(mx)+(mode==='pings'?'+':' '+unit);$('ramp').style.background='linear-gradient(to right,'+palette+')';
 $('gridMeaning').textContent=note+' Colours clip at the limits shown. Tap a bin or use the arrow keys to read values.';
 $('gridTitle').textContent=meta[0];$('gridText').textContent=meta[1];$('pingFigure').hidden=!meta[2];
 if(meta[2]){$('pingImage').src=imageFor('ping-'+k);$('pingText').textContent=meta[2]+' Square symbols mark sounding centres. Symbol size does not represent the beam footprint.'}
 if(reset){$('probe').hidden=true;$('pointRead').textContent='Move over the grid or tap a bin to inspect the measurements.';probeX=Math.floor((g.point[0]-g.start[0])/g.dx);probeY=Math.floor((g.start[1]-g.point[1])/g.dx)}
 try{await inflate('grid_'+k);if(k===site)probe(probeX,probeY)}catch(e){$('pointRead').textContent='The maps are available. Open in a current browser to inspect individual cell values.'}
}
$('gridSite').onchange=e=>{site=e.target.value;setGrid()};onSelect('gridMode',v=>{mode=v;setGrid(false)});
function pt(e){const r=$('gridView').getBoundingClientRect(),g=D.grid[site];probe(Math.floor((e.clientX-r.left)/r.width*g.width),Math.floor((e.clientY-r.top)/r.height*g.height))}
$('gridView').addEventListener('pointermove',pt);$('gridView').addEventListener('pointerdown',pt);
$('gridView').onkeydown=e=>{let d={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key];if(d){e.preventDefault();probe(probeX+d[0],probeY+d[1])}};setGrid();
const layers={
 aqua:['Aqua · True colour','MODIS Aqua','Natural colour. The 8 March daytime pass covered all four boxes in parts of two adjacent granules.'],
 terra:['Terra · True colour','MODIS Terra','Natural colour. Black swath gaps contain no image.'],
 aqua721:['Aqua · Shortwave IR','MODIS Aqua 7/2/1','Shortwave infrared and visible reflectance in false colour. Water is often very dark and many clouds are cyan.'],
 terra721:['Terra · Shortwave IR','MODIS Terra 7/2/1','False colour separates clouds and reflective surfaces. Black gaps can also indicate missing imagery.'],
 vis:['VIIRS · Visible','Suomi NPP VIIRS M5/M4/M3','Visible surface reflectance. Colour and brightness depend on the product’s atmospheric processing.'],
 nir:['VIIRS · Near IR','Suomi NPP VIIRS I1/I2/I1','Red and near-infrared bands. Water is dark. Bright returns include cloud.'],
 m11:['VIIRS · Shortwave IR','Suomi NPP VIIRS M11/M7/M5','Shortwave, near-infrared and red bands in false colour. This is reflected sunlight.'],
 dnb:['VIIRS · Night','Suomi NPP VIIRS Day/Night Band','A night mosaic records weak visible light, including moonlit cloud and artificial sources. It cannot uniquely identify a vessel.'],
 ir0:['GridSat · 00 UTC','NOAA GridSat 00 UTC','Temperature scale from yellow (190 K) through blue to navy (300 K). Colder pixels often show tall clouds.'],
 ir3:['GridSat · 03 UTC','NOAA GridSat 03 UTC','Infrared brightness temperature, 190 K in yellow through 300 K in navy. This is a weather composite.'],
 ir6:['GridSat · 06 UTC','NOAA GridSat 06 UTC','Infrared brightness temperature, 190 K in yellow through 300 K in navy. This is a weather composite.']
};
const views={
 north:[72,-1.3,76,2],cross:[72.3,.62,74.37,2],arrow:[73.52,.27,75.32,1.47],bracket:[73.45,-1.44,76,.68],C1:[72.43,-4.56,75.73,-2.36],upper:[72,-6.27,76,-2.55],lower:[72,-9.5,76,-5.77],full:[72,-9.5,76,2]};
const placeLabels={cross:'Early X',arrow:'Arrow',bracket:'Bracket',trough:'Trough'};
for(const [id,l]of Object.entries(layers))$('layer').add(new Option(l[0],id));
makeButtons('earthDay',[8,9,10,11,12,13,14].map(d=>[String(d),String(d)]));
let day=8,layer='aqua',region='north',seq=0;
const cm=()=>{const v=views[region],r=$('earthCanvas').getBoundingClientRect();return [v,r]};
const earth=$('earthCanvas');
function mapText(c,s,x,y,fs,fg='#fff',ha='left'){
 c.save();c.font='bold '+fs+'px Arial';c.lineJoin='round';c.textAlign=ha;c.textBaseline='middle';c.strokeStyle='#0b2233';c.lineWidth=Math.max(2,fs*.17);c.strokeText(s,x,y);c.fillStyle=fg;c.fillText(s,x,y);c.restore()
}
function earthDraw(){
 const ticket=++seq,ir=layer.startsWith('ir'),active=ir?'ir-'+layer.substring(2):layer+'-'+day;
 if(ir)day=8;select('earthDay',day);
 $$('#earthDay button').forEach(b=>b.disabled=ir&&b.dataset.k!=='8');
 const [l,s,r,t]=views[region],im=new Image(),W=1200,H=Math.round(W*(t-s)/(r-l));
 const desc=layers[layer];
 $('earthCaption').textContent=desc[1]+' · '+day+' March 2014. '+desc[2];
 $('sensorNote').textContent=ir?'These three infrared composites are available for 8 March only. Individual input observations can be earlier or later than the nominal hour.':'The daily pictures combine satellite swaths. The cloud figures come from a separate daytime MODIS product. A dark patch can be missing coverage.';
 $('earthPosition').textContent=num(l,2)+'–'+num(r,2)+'°E · north up';
 let url=D.images[active]||[];let links=$('sourceLinks');links.replaceChildren();
 url.forEach((v,i)=>{let a=document.createElement('a');a.href=v;a.target='_blank';a.rel='noopener noreferrer';a.textContent=ir?'Source NetCDF':url.length>1?(i===0?'Northern source image':'Southern source image'):'Source image';links.append(a)});
 const sat=layer.startsWith('terra')?'terra':'aqua';
 const area=({north:'bracket',cross:'cross',arrow:'arrow',bracket:'bracket',C1:'trough',upper:'trough',lower:'trough',full:'trough'})[region];
 const g=D.cloud.find(d=>d.area===area&&d.satellite===sat&&d.date===('2014-03-'+String(day).padStart(2,'0')));
 $('cloud').innerHTML='<b>'+placeLabels[area]+' · '+(sat==='aqua'?'Aqua':'Terra')+' cloud</b>'+(!g.valid_pixels?'No valid cloud bins that day.':num(g.mean_cloud_pct,1)+'% mean cloud<br>'+num(g.valid_pct,1)+'% of box has valid cloud data.');
 im.onload=()=>{
  if(ticket!==seq)return;
  earth.width=W;earth.height=H;earth.style.aspectRatio=W+'/'+H;earth.style.maxHeight=region==='full'?'820px':'none';earth.style.width=region==='full'?'auto':'100%';earth.style.margin='auto';
  const c=earth.getContext('2d');c.imageSmoothingEnabled=!ir;c.drawImage(im,(l-72)*im.width/4,(2-t)*im.height/11.5,(r-l)*im.width/4,(t-s)*im.height/11.5,0,0,W,H);
  const xx=x=>(x-l)*W/(r-l),yy=y=>(t-y)*H/(t-s),fs=region==='full'?53:24,crosses=$('showAreas').checked;
  if(crosses){
   for(const [key,bb]of Object.entries(D.areas).slice(0,4)){let [x0,y0,x1,y1]=bb;
    if(x1<=l||x0>=r||y1<=s||y0>=t)continue;
    c.save();const fg=key==='trough'?'#caeafa':'#ffbd66';
    for(const [wid,col]of [[7,'#112a3a'],[3,fg]]){c.lineWidth=region==='full'?wid*1.8:wid;c.strokeStyle=col;c.strokeRect(xx(x0),yy(y1),xx(x1)-xx(x0),yy(y0)-yy(y1))}
    let posY=clamp(yy(y1)-fs*.95,fs*1.2,H-2*fs);
    if(yy(y1)<2*fs)posY=Math.max(yy(y1)+fs*1.2,fs*1.25);
    mapText(c,placeLabels[key],Math.max(8,xx(x0)+8),posY,fs,fg);
    c.restore()
   }
   const [xc,yc]=D.marks.C1;
   if(xc>=l&&xc<=r&&yc>=s&&yc<=t){c.fillStyle='#e6b8ff';c.strokeStyle='#092638';c.lineWidth=3;c.beginPath();c.arc(xx(xc),yy(yc),fs*.32,0,2*Math.PI);c.fill();c.stroke();mapText(c,'C1',xx(xc)+fs*.63,yy(yc),fs,'#eac7ff')}
  }
  let scale=(r-l)>2.9?100:50,wx=scale*W/(111.32*(r-l)*Math.cos((s+.045*(t-s))*Math.PI/180));
  const bx=W-wx-35,by=H-35;
  for(let [w,col]of [[10,'#062236'],[4,'white']]){c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(bx,by);c.lineTo(bx+wx,by);c.stroke()}
  mapText(c,scale+' km',bx+wx*.5,by-fs,fs,'white','center');
  earth.setAttribute('aria-label',desc[1]+', '+day+' March 2014, '+$('earthRegion').selectedOptions[0].textContent);earth.dataset.rendered=active+' '+region;
 };im.src=D.img[active];
}
function hoverGeo(e){const [[l,s,r,t],b]=cm();$('earthPosition').textContent=latlon(l+(e.clientX-b.left)*(r-l)/b.width,t-(e.clientY-b.top)*(t-s)/b.height,3)}
earth.addEventListener('pointermove',hoverGeo);earth.addEventListener('pointerdown',hoverGeo);
onSelect('earthDay',v=>{day=+v;earthDraw()});$('layer').onchange=e=>{layer=e.target.value;earthDraw()};$('earthRegion').onchange=e=>{region=e.target.value;earthDraw()};$('showAreas').onchange=earthDraw;earthDraw();
let floats;
const dc=$('driftChart');
function drift(){
 if(!floats)return;
 const model=+$('driftModel').value,wind=+$('wind').value,day=+$('driftDay').value;
 $('dNum').textContent=String(day);$('driftDate').textContent=String(8+day)+' March';
 const small=dc.clientWidth<540,W=1500,H=small?1071:735;
 dc.width=W;dc.height=H;const c=dc.getContext('2d');
 const bounds=[56,-10,79.9,6],x=x=>(x-bounds[0])/(bounds[2]-bounds[0])*W,y=y=>(bounds[3]-y)/(bounds[3]-bounds[1])*H;
 const fs=small?38:21;
 c.fillStyle='#0d2e41';c.fillRect(0,0,W,H);
 c.strokeStyle='#2b4b59';c.lineWidth=1.5;
 for(let i=60;i<=75;i+=5){c.beginPath();c.moveTo(x(i),0);c.lineTo(x(i),H);c.stroke();mapText(c,i+'°E',x(i),H-fs*.9,fs*.87,'#99bdc9','center')}
 for(let i=-5;i<=5;i+=5){c.beginPath();c.moveTo(0,y(i));c.lineTo(W,y(i));c.stroke();mapText(c,Math.abs(i)+'°'+(i<0?'S':i>0?'N':''),13,y(i)-fs*.7,fs*.9,'#99bdc9')}
 const tick=(k,t,j)=>floats[((model*18+t)*2+k)*1936+j];
 function pos(t,j){const a=tick(0,t,j),b=tick(1,t,j);return a===-32768||b===-32768?null:[x(a*.001+70),y(b*.001)]}
 const alive=[],vis=day===0?1:6;
 for(const [k,b] of Object.entries(Object.values(D.areas).slice(0,4))){
  let a=+k,start=a*484+wind*121;alive.push(0);
  c.strokeStyle=color[a];c.lineWidth=small?3:2;c.globalAlpha=.83;c.strokeRect(x(b[0]),y(b[3]),x(b[2])-x(b[0]),y(b[1])-y(b[3]));
  for(let i=0;i<121;i++){
   let j=start+i;
   if(i%vis===0){c.beginPath();c.globalAlpha=.25;c.lineWidth=small?2.4:1.65;for(let t=0;t<=day;t++){let q=pos(t,j);if(!q)break;if(!t)c.moveTo(...q);else c.lineTo(...q)}c.stroke()}
   let q=pos(day,j);if(!q)continue;alive[a]++;c.globalAlpha=.74;c.fillStyle=color[a];c.beginPath();c.arc(...q,small?4.6:2.9,0,2*Math.PI);c.fill();
  }
 }
 c.globalAlpha=1;let names=['GLORYS','GlobCurrent'],read=[];
 for(let survey of D.buoys.filter(g=>g.model===names[model]).reverse()){
  let north=survey.id!=='101668',t=survey.track.filter(v=>v[0]<=day),last=t[t.length-1];
  for(let k of [3,1]){
   const fg=k===1?'#fff':'#f3a8ce';c.strokeStyle=fg;c.lineWidth=small?6:3.8;c.setLineDash(k===1?[]:[12,7]);c.beginPath();
   t.forEach((v,n)=>{if(!n)c.moveTo(x(v[k]),y(v[k+1]));else c.lineTo(x(v[k]),y(v[k+1]))});c.stroke();c.setLineDash([]);
   c.fillStyle=fg;c.beginPath();c.arc(x(last[k]),y(last[k+1]),small?10:7,0,2*Math.PI);c.fill();c.lineWidth=1.6;c.strokeStyle='#0c2d3f';c.stroke()
  }
  mapText(c,north?'Northern buoy':'Southern buoy',north?x(73):x(74.3),north?y(2.8):y(-7.72),fs,'white','right');
  read.push('<div><b>'+(north?'North':'South')+' · '+num(last[5])+' km from start</b>'+num(last[6])+' km model position error</div>')
 }
 $('buoyStats').innerHTML=read.join('');
 $('driftRead').textContent=names[model]+' · '+alive.reduce((a,b)=>a+b,0)+' of 484 paths active under this drift law. Missing paths have reached a masked cell or the model limit. Map axes are stretched for display.';
 dc.dataset.rendered=[model,wind,day].join('-');
}
$('driftModel').onchange=drift;$('wind').onchange=drift;$('driftDay').oninput=drift;
inflate('floats').then(a=>{floats=a;drift();new ResizeObserver(()=>drift()).observe(dc)}).catch(e=>{$('driftRead').textContent='This browser cannot unpack the paths. The comparison map and model errors are below.'});

// The review images are raw 16-bit band-8 pixels. Only the display is stretched.
const cut=$('cutout'), cx=cut.getContext('2d'), cutSlider=$('cutIndex');
const areasShort={cross:'Early X',arrow:'Arrow',bracket:'Bracket',trough:'Trough'};
let chipPixels=null,chipW=0,chipOffset=0,cursorX=0,cursorY=0,chipVersion=0;
function readChip(x,y){
 if(!chipPixels)return;
 cursorX=clamp(Math.floor(x),0,chipW-1);cursorY=clamp(Math.floor(y),0,chipW-1);
 const z=chipPixels[chipOffset+cursorY*chipW+cursorX];
 $('sampleDN').textContent='['+cursorX+', '+cursorY+']  '+(z?num(z)+' DN':'No data');
}
async function reviewChip(){
 const group=$('cutGroup').value,seq=D.chips[group],index=+cutSlider.value,count=seq.length;
 const a=seq[index],n=['shadow','colvo'].includes(group)?201:101,step=n===201?3:6,side=n*step;
 const version=++chipVersion;
 $('cutCount').textContent=(index+1)+' of '+count;
 let arr;
 try{arr=await inflate('chip_'+group)}catch(e){$('cutRead').textContent='Open this offline file in a browser that supports compressed streams.';return}
 if(version!==chipVersion)return;
 chipPixels=new Uint16Array(arr.buffer);chipW=n;chipOffset=index*n*n;
 const lo=$('cutScale').checked?a.lo:5500,hi=$('cutScale').checked?a.hi:18000;
 const tmp=document.createElement('canvas');tmp.width=tmp.height=n;
 const ctx=tmp.getContext('2d'),frame=ctx.createImageData(n,n);
 for(let j=0;j<n*n;j++){const dn=chipPixels[chipOffset+j],z=dn?clamp(255*(dn-lo)/(hi-lo),0,255):0;
 frame.data[4*j]=z;frame.data[4*j+1]=z;frame.data[4*j+2]=z;frame.data[4*j+3]=255}
 ctx.putImageData(frame,0,0);cut.width=cut.height=side;cx.imageSmoothingEnabled=false;cx.drawImage(tmp,0,0,side,side);
 let mid=side/2;const guide=$('cutGuide').checked;
 function circle(x,y,r,col){cx.beginPath();cx.arc(x,y,r,0,Math.PI*2);cx.strokeStyle='#00182799';cx.lineWidth=5;cx.stroke();cx.strokeStyle=col;cx.lineWidth=2.4;cx.stroke()}
 if(guide)circle(mid,mid,n===201?24:27,'#ffcd75');
 $('cutDate').textContent=a.date+'  ·  '+latlon(a.lon,a.lat,4);
 $('cutSize').textContent=(n*15/1000).toFixed(3)+' km across  ·  15 m pixels';
 $('cutSource').href=D.chips.urls[a.src];
 let head='',txt='',note='';
 if(group==='shadow'||group==='colvo'){
  if(guide){
   let rad=a.anti*Math.PI/180;cx.beginPath();cx.moveTo(mid+31*Math.sin(rad),mid-31*Math.cos(rad));cx.lineTo(mid+231*Math.sin(rad),mid-231*Math.cos(rad));
   cx.setLineDash([9,7]);cx.lineWidth=2.5;cx.strokeStyle='#fff';cx.stroke();cx.setLineDash([]);circle(mid+a.dx*step,mid+a.dy*step,20,'#64f3dc')
  }
  head=group==='colvo'?'Colvocoresses Reef · Spot '+a.sample:a.sample<0?'Spot inside the arrow box':'Bright spot in sample '+a.sample;
  txt='The darkest nearby patch is '+a.d+' m away at '+a.az+'°. The expected shadow direction is '+a.anti+'°. The difference is '+a.diff+'°.';
  note='Gold marks the peak. Teal marks the darkest smoothed patch. The dashed line points away from the sun. A close match is consistent with cloud shadow.';
 }else if(group==='drift'){
  head=areasShort[a.reg]+' release · Sample '+a.i;
  txt=a.model+' path '+a.trial+'. '+a.good+'% of the quality pixels match the low-cloud code. '+(a.n===0?'No bright peak passed the central check.':a.n+' bright '+(a.n===1?'peak passed':'peaks passed')+' the central check.');
  note='The gold circle marks a modeled position. Cloud and missing data can obscure the water.';
 }else{
  head=(a.before?'Pre-flight control':'After the disappearance')+' · #'+a.order;
  txt='The bright group at the centre contains '+a.area+' pixels above the local threshold. Its area depends on contrast and the chosen cutoff.';
  note='The circle marks a selected peak. The order number is local to image window '+a.window+'.';
 }
 $('cutName').textContent=head;$('cutRead').textContent=txt;$('cutNote').textContent=note;readChip(n/2,n/2);cut.dataset.rendered=group+'-'+index;
}
$('cutGroup').onchange=()=>{const k=$('cutGroup').value;cutSlider.max=D.chips[k].length-1;cutSlider.value=k==='shadow'?1:k==='drift'?58:0;reviewChip()};
for(let [k,j] of [['cutNext',1],['cutPrev',-1]])$(k).onclick=()=>{let n=+cutSlider.max+1;cutSlider.value=(+cutSlider.value+n+j)%n;reviewChip()};
for(let k of ['cutGuide','cutScale'])$(k).onchange=reviewChip;
cutSlider.oninput=reviewChip;
cut.addEventListener('pointermove',ev=>{let r=cut.getBoundingClientRect();readChip((ev.clientX-r.left)*chipW/r.width,(ev.clientY-r.top)*chipW/r.height)});
cut.addEventListener('pointerdown',ev=>{let r=cut.getBoundingClientRect();readChip((ev.clientX-r.left)*chipW/r.width,(ev.clientY-r.top)*chipW/r.height)});
cut.addEventListener('keydown',ev=>{const k={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[ev.key];if(k){ev.preventDefault();readChip(cursorX+k[0],cursorY+k[1])}});
reviewChip();
// A fitted overview on narrow screens, with a separate pannable view for exact labels.
document.querySelectorAll('.frame.widescroll').forEach((box,index)=>{
 const img=box.querySelector('img');if(!img)return;
 const btn=document.createElement('button');btn.type='button';btn.className='plateZoom';
 if(!box.id)box.id='plate'+index;
 btn.setAttribute('aria-controls',box.id);btn.setAttribute('aria-pressed','false');
 btn.textContent='Enlarge image';box.after(btn);
 btn.addEventListener('click',()=>{
  const large=box.classList.toggle('zoomed');
  btn.setAttribute('aria-pressed',String(large));btn.textContent=large?'Fit image · swipe sideways to explore':'Enlarge image';
  if(large)box.scrollLeft=Math.max(0,(box.scrollWidth-box.clientWidth)*(img.dataset.fig==='imos'?.92:.5));else box.scrollLeft=0;
 });
});

$('viewColvo').addEventListener('click',()=>{
 const group=$('cutGroup');group.value='colvo';group.onchange();
 $('cutIndex').value='58';reviewChip();$('samples').scrollIntoView({block:'center'});group.focus({preventScroll:true});
});
