from pathlib import Path
import csv,json,hashlib,math
import pandas as pd,numpy as np
from urllib.parse import urlsplit
inp=Path('inputs/geo');out=Path('output');fig=Path('analysis/figures')
def uri(name):return (inp/(name+'.url')).read_text().strip()
docs=json.load(open('inputs/docs/urls.json'))
ref={}
def add(k,cat,title,url,what):
 ref[k]=dict(group=cat,title=title,url=url,why=what)
add('gaz','Geography','Marine Regions, Chagos Trough','https://www.marineregions.org/gazetteer.php?id=7895&p=details','Name, aliases, reference position and geographic limits. The rectangle only approximates the landform.')
add('geonames','Geography','GeoNames, Maldives','https://download.geonames.org/export/dump/MV.zip','Island and airport controls for registering the two screenshots. CC BY 4.0.')
add('xclaim','Geography','Original Chagos search suggestion','https://x.com/AshtonForbes/status/2131828649040990428','12 December 2026. A proposed search region.')
add('xearly','Geography','Earlier X on the channel map','https://x.com/AshtonForbes/status/2100059599424643466','The drawn mark is a guess. Its reconstructed centre is a reproducible reference only.')
add('xlater','Geography','Later arrow and bracket','https://x.com/AshtonForbes/status/2121460616950907217','These two parts of the drawing point to different places.')
add('xboats','Geography','Surface imagery and ship suggestion','https://x.com/AshtonForbes/status/2123546604791644571','Prompted a check of dated pictures, lights and currents.')
add('xhydro','Geography','An independent acoustic lead on X','https://x.com/370Location/status/2130914628490432672','An idea to check against the published acoustic records.')
add('witness','Flight timing','Contemporaneous Kudahuvadhoo interviews','https://maldivesindependent.com/society/kudahuvadhoo-islanders-spotted-low-lying-mystery-aircraft-in-hours-after-mh370-disappearance-80268','Reported sighting and time range, with no positive aircraft identification.')
add('abc','Flight timing','ABC Media Watch, local flight account',uri('abcplane.html'),'Local airline chairman’s account of a Dash 8 landing at 06:33. No original movement log verified.')
add('logs','Flight timing','MH370 satellite communications log',docs['logs'],'Released signalling records. See the R-channel entries at 00:10:59.928 and 00:19:29.416 UTC.')
add('inmar','Flight timing','Ashton et al., The Search for MH370','https://www.cambridge.org/core/journals/journal-of-navigation/article/search-for-mh370/D2D1C4C99E7BFDE35841CFD70081114A','Equation 1, tables 2–4 and 6. Calibration, orbit state and log-on adjustment.')
add('boeing','Flight timing','Boeing performance analysis',docs['performance'],'Appendix 1.6E, table 1. Alternative corrected log-on offset of 18,440 microseconds.')
add('atsb','Acoustic records','ATSB, The Operational Search for MH370','https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf','Hydroacoustic appendix. Australian array bearing and the Diego Garcia detection plot.')
add('royer','Acoustic records','J.-Y. Royer, LDO 201608, December 2016','https://drive.google.com/file/d/1oNz_mS9YlpcV7ONudQNp_HwsUBvhNLmc/view','Table 2, discussion and arrival associations in table 5. See C1, C2, C3 and C4.')
add('chain','Acoustic records','Public copy and provenance of the Royer report','https://www.deepdivemh370.com/p/new-hydroacoustic-data','A secondary source for locating the report. The tabulated numbers were read from the report itself.')
add('curtin','Acoustic records','Curtin, original research announcement','https://www.curtin.edu.au/news/media-release/curtin-researchers-search-acoustic-evidence-mh370/','Origin of the low-frequency signal investigation and uncertainty about its source.')
add('hydro','Acoustic records','Kadri, Scientific Reports, 2024','https://www.nature.com/articles/s41598-024-60529-1','Acoustic measurements and restrictions on sharing the CTBTO series.')
add('kaam','Acoustic records','GEOFON, GE.KAAM BHZ',uri('KAAM.mseed'),'A vertical ground-motion record in the Maldives. The file is miniSEED.')
add('dgar','Acoustic records','EarthScope, II.DGAR BHZ',uri('dgar.mseed'),'A vertical ground-motion record on Diego Garcia. The file is miniSEED.')
add('ngdc','Seafloor','NOAA NCEI, PD20T201 archive',uri('pd_archive.html'),'Processed GSF files from DSSV Pressure Drop. The 63 relevant source files and their hashes are in the archive table.')
add('file','Seafloor','Segment 0177, 5 April 2020',next(inp.glob('0177_*.url')).read_text().strip(),'Compressed GSF source for both close features, including records 648–654 and 726–731. Zero-based indices.')
add('survey','Seafloor','Caladan Oceanic, Transit Singapore report',uri('DSSVPD_Transit_Singapore_DR.pdf'),'Cruise, processing and the original 75 m CUBE surface.')
add('carls','Seafloor','Pressure Drop installation and processing report',uri('DSSVPD_Carlsberg_DAPR.pdf'),'Companion April 2020 report on the same vessel. Pages 7–8 describe the 1° × 2° EM 124 and transducer depth.')
add('kongs','Seafloor','Kongsberg EM 124 installation manual','https://www.kongsberg.com/globalassets/kongsberg-discovery/commerce/seafloor-mapping/hws/443140_em124_installation_manual_en.pdf#page=138','Transmit and receive beamwidths. A flat-bed angular footprint is only a scale illustration.')
add('gebco','Seafloor','GEBCO Compilation Group, GEBCO_2026 Grid',uri('gebco_sid.html'),'15 arc-second elevation and source identifiers. DOI 10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa. Data distributed via CEDA.')
add('amra','Seafloor','A. Agassiz, The Coral Reefs of the Maldives, 1903','https://epic.awi.de/id/eprint/38651/1/agassiz-1908.pdf#page=63','Printed page 31. Positions and depths of Amra soundings 24–28, taken on 2 January 1902.')
add('gmrt','Seafloor','GMRT cruise tracks',uri('gmrt_cruise_tracks.zip'),'Track geometries for the independent overlap check, in a zipped shapefile.')
add('sonne','Seafloor','PANGAEA, SONNE SO259 station list',uri('so259events.html'),'2017 station positions used to test the swath east of the trough.')
add('bsh','Seafloor','BSH, SO259-1 EM 122 inventory',uri('so259bs.html'),'Inventory DOD20170248. The vendor data require a request and were not inspected.')
add('worldview','Surface','NASA Worldview, 8 March 2014','https://worldview.earthdata.nasa.gov/?v=72,-9.5,76,2&t=2014-03-08','MODIS and VIIRS display imagery supplied by NASA EOSDIS GIBS. Exact requests are in the data bundle.')
add('landsat','Surface','USGS Landsat Collection 2 search',uri('landsat_all.json'),'Footprints and acquisition times. Screening used the matching Collection 1 Landsat 8 scenes in Google public storage.')
add('sample','Surface','Landsat 8 panchromatic example, 22 March',Path('inputs/landsat/20140322_B8.url').read_text().strip(),'Path 145, row 059, 15 m panchromatic band. Original full-resolution GeoTIFF.')
add('aster','Surface','NASA CMR, ASTER Level 1T search',uri('cmr_AST_L1T.json'),'8–14 March 2014, wide corridor. No granules returned.')
add('grid','Surface','NOAA GridSat-B1 infrared data',uri('gridsat00.nc'),'Nominal 00 UTC data file. The three infrared composites have 0.07° spacing and use observations taken at several times.')
add('buoy','Drift and debris','NOAA Global Drifter Program, 300234060650120',uri('gdp_300234060650120.csv'),'Six-hour quality-controlled positions for the northern drogued buoy.')
add('buoy2','Drift and debris','NOAA Global Drifter Program, 101668',uri('gdp_101668.csv'),'Six-hour quality-controlled positions for the southern drogued buoy.')
add('glorys','Drift and debris','Copernicus Marine, GLORYS12V1','https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description','Daily current reanalysis, 1/12° grid, top layer and a 15.8 m check.')
add('glob','Drift and debris','Copernicus Marine, GlobCurrent','https://data.marine.copernicus.eu/product/MULTIOBS_GLO_PHY_MYNRT_015_003/description','Daily 0.25° surface estimates for the long drift calculation.')
add('wind','Drift and debris','NOAA PSL, NCEP reanalysis winds','https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.surfaceflux.html','Daily east and north 10 m winds, used in sensitivity tests.')
add('ba','Drift and debris','Local coverage and photographs of the Baarah object',uri('baarah.html'),'An object reported in late March. Photographs do not establish a part number or provenance.')
add('panels','Drift and debris','Maldives Independent, disputed objects in 2015',uri('panel.html'),'Later reports of objects on Maldivian beaches.')
add('debris','Drift and debris','Malaysia, official debris summary',uri('debris.pdf'),'Classification of recovered items including the flaperon found on Réunion, 29 July 2015.')
add('coast','Geography','Natural Earth, 1:50m land',uri('land.geojson'),'Public-domain coastline used on the timing and drift maps. Small islands may be absent at this scale.')
add('ico','Surface','NOAA ICOADS, March 2014, R3.1.0',json.load(open('inputs/ocean/IMMA1_201403_subset.json'))['url'],'Global IMMA1 untrimmed file, gzip format. Four weather reports for A8IF3 on 7 and 8 March, including the original BBXX messages.')
add('dwd','Surface','Deutscher Wetterdienst, Der Wetterlotse, March and April 2014','https://isabel.dwd.de/DWD/klima/maritim/wetterlotse/wetterlotse_2014_02.pdf#page=4','Page 4 identifies the vessel as Emirates Nile, call sign A8IF3. This confirms the identity only.')
add('imma','Surface','ICOADS, IMMA1 record format',Path('inputs/ocean/imma-short.pdf.url').read_text().strip(),'Time, location precision, ship course and speed conventions. The speed code describes the preceding three hours.')
add('metdb','Surface','CEDA, Met Office global ship SYNOP reports','https://catalogue.ceda.ac.uk/uuid/65ca7898647cc3686492bcb8bb483a1c','Further archive lead only. The 7 and 8 March files required sign-in.')
add('dnb7','Surface','NASA VIIRS Day/Night Band, 7 March',Path('inputs/imagery/dnb_F_2014-03-07.url').read_text().strip(),'GIBS display image before the estimated crossing. Systematic coverage is incomplete.')
add('gfw','Surface','Global Fishing Watch, AIS-based apparent fishing effort, version 3','https://zenodo.org/records/14982712','Daily 0.01° grid for fishing vessels, 7–14 March. Used the hours field for presence. CC BY-NC 4.0, DOI 10.5281/zenodo.14982712.')
sc=Path('inputs/sensors')
add('addupost','Addu reef','4 September 2014, original map link on X','https://x.com/CyndiLHendry/status/507336973770838016','The Yahoo URL gives the map bounds, not an exact object position or an acquisition date.')
add('adduwb','Addu reef','Esri Wayback, June 2017 release at Addu','https://livingatlas.arcgis.com/wayback/#active=4073&mapCenter=73.10050740838051%2C-0.64003954319429%2C17','Historical imagery near Hithadhoo. The centre tile metadata gives 19 September 2014.')
add('wayback','Addu reef','Esri, how to look up Wayback image metadata','https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/imagery/wayback-with-world-imagery-metadata','The map release date differs from the source imagery date.')
add('adduacq','Addu reef','Esri image metadata for the linked position',pd.read_csv(out/'addu-wayback.csv').set_index('release').loc[4073,'metadata'],'DigitalGlobe WorldView-2 acquisition date, source scale and nominal positional accuracy.')
add('adduapr','Addu reef','USGS Landsat 8, 7 April 2014, band 8',(sc/'reef-20140407-B8.tif.url').read_text().strip(),'15 m panchromatic pixels, path 145 row 060. The complete input URLs accompany the cropped files.')
add('islands','Coastlines','Global Islands, Sayre and coauthors','https://doi.org/10.1080/1755876X.2018.1529714','30 m shoreline mapping. USGS, Esri and UNEP-WCMC. Distances to approximate coastlines, with no tide correction.')
add('reef','Coastlines','UNEP-WCMC, WorldFish Centre, WRI and TNC, Global Distribution of Coral Reefs v4.1','https://doi.org/10.34892/t2wk-5t34','Reef boundaries for a separate proximity test. The original reef polygons are available from the provider.')
add('atolls1','Coastlines','Chagos Expedition field report, 23 March 2014','https://trccblog.blogspot.com/2014/03/chagos-expedition-march-23.html','Expedition records from Salomon. No evidence of systematic shoreline searches.')
add('atolls2','Coastlines','Chagos field deployments, 28 March 2014','https://trccblog.blogspot.com/2014/03/deployments-are-under-way-in-chagos.html','Research activity around Peros Banhos.')
add('bangor','Coastlines','Bangor University, scientists in the Indian Ocean','https://www.bangor.ac.uk/news/archive/bangor-scientists-in-the-indian-ocean-18340','Context for research dives during March and April 2014.')
add('ali','Surface','USGS EO-1 ALI archive',(sc/'eocorridor-ali.json.url').read_text().strip(),'296 records across a larger search rectangle. No acquisition dates within 15 February to 15 April 2014.')
add('hyperion','Surface','USGS EO-1 Hyperion archive',(sc/'eocorridor-hyperion.json.url').read_text().strip(),'302 records, including subsequent result pages. Observation dates checked by scene ID.')
add('wam','Seafloor','Western Australian Museum, report 322 on two historical wrecks','https://museum.wa.gov.au/maritime-archaeology-db/sites/default/files/no-322-mh370-shipwreck-analysis.pdf','IOS-001 has different longitudes in the report. I also checked IOS-002 on page 33.')
add('aussurvey','Seafloor','Geoscience Australia, 2017 bathymetry at 150 m','https://ecat.ga.gov.au/geonetwork/srv/api/records/d887e71a-71dc-4851-94a9-920f7b7cc7e5','Depth context for historical shipwreck positions in the southern search area. Too coarse to measure wreck detection.')
add('ntracks','Seafloor','NOAA NCEI, historical bathymetric tracklines',uri('tracks.geojson'),'51 line features in the study corridor. Twenty cross the mapped trough and all twenty predate the disappearance.')
add('ncsb','Seafloor','NOAA NCEI, IHO crowdsourced bathymetry',uri('csblines.geojson'),'One line at the eastern edge of the corridor, outside all four boxes.')
add('nwcd','Seafloor','NOAA NCEI, water column sonar lines',uri('aux-survey-wcd-line.json'),'No intersections in the corridor. Point and polygon checks are also in the search record.')
add('widecatalog','Surface','USGS Landsat Collection 2 regional catalogue',uri('landwest.json'),'Scene footprints and sun angles, 8–22 March. Original pixel windows use the corresponding USGS Collection 1 acquisition.')
add('edge','Surface','USGS Landsat 8, 22 March, trough margin',Path('inputs/edges/trough145062wide_B8.url').read_text().strip(),'Full 15 m band for the main overlap with the trough. The exact crop transforms and pixel checksums are in the data pack.')
add('sunspot','Surface','USGS Landsat 8, 22 March 2014, path 145 row 063',pd.read_csv(out/'shadow-test.csv').loc[1,'url'],'Original 15 m panchromatic source for the shadow check in sample 58.')
add('xearlyreport','Geography','14 March 2014 post about the search area','https://x.com/mfayax/status/444483756368228352','A search-area comment, with no direct observation of the aircraft.')
add('imos','Acoustic records','IMOS Acoustic Data Viewer','https://imos.org.au/data/ocean-information-resources/acoustic-data-viewer','Viewer instructions and access to primary hydrophone recordings. The separate archive includes a second Perth Canyon recorder.')
add('archive','Acoustic records','IMOS, original MH370 recordings and clock corrections','https://s3-ap-southeast-2.amazonaws.com/imos-data/IMOS/ANMN/Acoustic/MH370.zip','540 MiB ZIP. The two measured blocks are 3250_ScottReef/531A7289.DAT and 3315_PerthCanyon/531A728A.DAT. Includes the two Curtin reports, gain notes and corrected time lists.')
add('scottraw','Acoustic records','Scott Reef, 8 March, original 6 kHz recording','https://s3-ap-southeast-2.amazonaws.com/imos-data/IMOS/ANMN/Acoustic/PAKIM/3250/20140308/raw/531A7289.DAT','The file matches the length and CRC of the same entry in the MH370 archive.')
add('perth','Acoustic records','Curtin, 23 June 2014, project 1308, report 2014-30','https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=374','Appendix H, report pages 6–11. Peak timing, bearing, two-receiver estimate and group speeds. Also supplied inside the IMOS archive.')
add('scott','Acoustic records','Curtin, 4 September 2014, Scott Reef follow-up','https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=403','Appendix I. Conditional three-station solution. See table 1 in the five-page PDF in the IMOS archive.')
add('anderson','Acoustic records','Ed Anderson, an alternative Carlsberg Ridge hypothesis',uri('curtinquake.html'),'Source of the suggested Minicoy and KAAM times. Those stations informed the estimate.')
add('mnc','Acoustic records','EarthScope, IN.MNC HHZ at Minicoy',uri('MNC-earthscope.mseed'),'Four hours at 100 samples per second. The incident-day data are complete. The previous day contains gaps.')
add('socy','Acoustic records','GEOFON, GE.SOCY at Socotra',uri('SOCY-gfz.mseed'),'Vertical, high-rate channel extracted from this multi-channel response.')
for code,k in [('isc','International Seismological Centre'),('emsc','European-Mediterranean Seismological Centre'),('usgs','USGS earthquake catalogue')]:
 add(code if code!='usgs' else 'usgsq','Acoustic records',k+', regional search',uri('regional-'+code+'.txt'),'Six hours, no magnitude filter requested, 20°S to 20°N and 50°E to 90°E. No reported events. A no-content response can appear as a blank page.')
co=Path('inputs/colvo')
add('usgsreef','Chagos reef','USGS Open-File Report 79-726, Colvocoresses Reef', (co/'USGS-1979.pdf.url').read_text(),'Five 1979 survey crossings and dives established a submerged shoal about 10 m deep.')
add('nasareef','Chagos reef','NASA, discovery of Colvocoresses Reef',(co/'NASA.html.url').read_text(),'Landsat observed the reef decades before the 2014 disappearance.')
add('fish','Chagos reef','Samoilys et al., Chagos survey sites, PLOS ONE',(co/'fish.html.url').read_text(),'Underwater research at Blenheim and other reefs. The paper does not establish that investigators searched Colvocoresses Reef for debris.')
for k,day,dt in [('reef02','20140218','18 February'),('reef03','20140322','22 March'),('reef04','20140423','23 April')]:
 add(k,'Chagos reef','Landsat 8, 145/063, '+dt+' 2014',(co/(day+'-MTL.txt.url')).read_text(),'USGS source metadata, including sun angle and imaging time. The data pack includes the band URLs.')
add('wbsweep','Chagos reef','Esri Wayback, example of the regional search',(sc/'wayback-extent/4073-full-17-year-0.json.url').read_text(),'Source dates for 71–77°E, 10°S–4°N. The full set of 198 metadata queries is in the data pack.')
add('spot','Chagos reef','CNES GEODES, SPOT 5 archive, page 1 of 3',(sc/'cnes/SWH-footprints-1-500.json.url').read_text(),'Complete listing across three catalogue pages using sensor acquisition time.')
add('spotmeta','Chagos reef','CNES, STAC metadata fields','https://geodes.cnes.fr/metadonnees-offertes-par-lapi-stac-de-geodes/','Check the acquisition dates against the scene identifiers. The generic datetime filter missed these products.')
sp=pd.read_csv(out/'spot5-overlap.csv')
for ix,k in [(0,'spota'),(2,'spotb')]:
 add(k,'Chagos reef','SPOT 5, 12 March, '+sp.loc[ix,'acquisition'][11:19]+' UTC',sp.loc[ix,'metadata'],'Direct machine-readable record for one of four related products over a single model position.')
for scid,title in [('terra','Terra true colour'),('aqua','Aqua true colour'),('terraCF','Terra cloud fraction'),('aquaCF','Aqua cloud fraction')]:
 tb=pd.read_csv(out/'spot5-nasa-samples.csv')
 add('m12'+scid,'Chagos reef','NASA GIBS, '+title+', 12 March',tb.loc[tb.platform==scid,'url'].iloc[0],'Daily mosaic covering the modelled locations. Cloud percentages are coarse satellite product values.')
add('cmr12','Chagos reef','NASA CMR, Terra coverage on 12 March',pd.read_csv(out/'spot5-nasa-timing.csv').iloc[0]['search'],'Source granule intervals for the vicinity. Two archive versions share a single overpass time.')
add('dlr','Satellite radar','DLR EOWEB, public guest catalogue','https://eoweb.dlr.de/guestegp/main','Filter Products by time and region. The data pack gives the four exact searches and 16 observation times in the annual control.')
add('dlrfaq','Satellite radar','DLR, catalogue access and ordering','https://eoweb.dlr.de/faq/datasets_and_order_processes.html','A guest can browse records. Ordering images requires separate access.')
add('eodms','Satellite radar','Natural Resources Canada, EODMS catalogue',uri('eodms.json'),'The public directory lists RADARSAT-2. Its raw catalogue required authentication, so I could not verify scene coverage.')
def xlog():
 qs=[];ids=set();api=0;cost=0;runs=[]
 for k in ('chagos','targets','replies','coast','addu','gaafu','instruments','early','earlycheck'):
  d=json.load(open('inputs/x/'+k+'.json'));assert d['status']=='success'
  for a in d.get('lanes',[dict(query=d['request'].get('query'),coverage=d['coverage'])]):
   h=a['coverage'];qs.append(dict(batch=k,query=a['query'],sort='Latest',window='2014-03-07 16:41 to 2014-03-18 00:00 UTC, end exclusive' if k.startswith('early') else 'unbounded',**{k:h[k] for k in ('pages_requested','pages_completed','api_rows_returned','duplicates_removed','outside_window_removed','unparseable_timestamps_removed','has_more','truncated_reason','estimated_cost_usd')}))
  group={a['id']for a in d['results']};runs.append(dict(batch=k,queries=len(d.get('lanes',[None])),pages=d['coverage']['pages_completed'],rows=d['coverage']['api_rows_returned'],duplicate_within_batch=d['coverage']['duplicates_removed'],already_seen=len(group&ids),new_posts=len(group-ids)))
  ids.update(group);api+=d['coverage']['api_rows_returned'];cost+=d['coverage']['estimated_cost_usd']
 print('X rows, distinct, duplicated, estimate',api,len(ids),api-len(ids),cost)
 assert api==210 and len(ids)==186 and len(qs)==24
 pd.DataFrame(qs).to_csv(out/'x-search-coverage.csv',index=False)
 pd.DataFrame(runs).to_csv(out/'x-run-coverage.csv',index=False)
 return qs
def resolutions():
 r=pd.read_csv(out/'near-mark-sensitivity.csv');r=r[r.inner_m==96].copy()
 d=r.median_depth_m-9;ang=np.radians(abs(r.angle_median))
 r['tx_fan_m']=2*d/np.cos(ang)*math.tan(math.radians(.5))
 r['rx_fan_m']=d*(np.tan(ang+math.radians(1))-np.tan(ang-math.radians(1)))
 r[['id','median_depth_m','angle_median','tx_fan_m','rx_fan_m']].to_csv(out/'nominal-beam-scales.csv',index=False)
 print(r[['id','tx_fan_m','rx_fan_m']].round(2))
def points():
 f=[]
 for k in ['sonar-visual-review','unbinned-groups']:
  q=pd.read_csv(out/(k+'.csv'))
  for _,r in q.iterrows():
   f.append(dict(type='Feature',properties=dict(name=r.id,screen=k,category='raised' if r.sign>0 else 'depression control',notice='Single transit. Review location only. Origin unknown. No identification as wreckage.'),geometry=dict(type='Point',coordinates=[r.lon,r.lat])))
 (out/'sonar-review-points.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=f),indent=2))
def benchmarks():
 import shapely
 from shapely.geometry import shape,Point
 from shapely.ops import nearest_points
 from regions import distance
 anchors=pd.read_csv(out/'unbinned-groups.csv').iloc[:2]
 t=json.load(open(inp/'tracks.geojson'))['features']
 rows=[]
 for p in anchors.itertuples():
  pt=Point(p.lon,p.lat)
  for item in t:
   a=item['properties'];n=nearest_points(shape(item['geometry']),pt)[0];km=distance(pt.coords[0],n.coords[0])
   rows.append(dict(id=p.id,archive=a['SURVEY_ID'],year=a['START_YR'],platform=a['PLATFORM'],gap_km=km,lon=n.x,lat=n.y))
 pd.DataFrame(rows).sort_values(['id','gap_km']).to_csv(out/'historic-track-gaps.csv',index=False)
if __name__=='__main__':
 xlog();resolutions();points();benchmarks()
 pd.DataFrame([dict(key=k,**r)for k,r in ref.items()]).to_csv(out/'references.csv',index=False)
