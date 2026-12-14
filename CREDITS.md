# Sources and reuse

The original software in this project is available under the [MIT License](LICENSE). George Pickett licenses the original writing and original graphic design of the figures under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit “George Pickett, MH370 Evidence Atlas”, link to the repository and indicate changes.

Third-party source material, its derivatives and bundled dependencies keep their respective terms. Neither license above grants additional rights to third-party content. Some data have noncommercial restrictions. Consult the provider before reusing an individual layer. For specific source URLs, dates and caveats, see the [annotated bibliography](research/output/references.csv) and [input manifest](research/public-inputs.csv).

## Maps and sonar

- Globe relief uses GEBCO bathymetry and topography from the [GMT three-arc-minute tiles](https://oceania.generic-mapping-tools.org/server/earth/earth_gebco/earth_gebco_03m_p/). We shaded the terrain, applied a color scale and composited [NASA Earth Observatory’s 2016 Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/), using Suomi NPP VIIRS data. Night lights are geographic context. This is a visualization of measurements acquired on different dates.
- Regional bathymetry and source-type grids use GEBCO Compilation Group (2026), [GEBCO_2026 Grid](https://doi.org/10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa), distributed via CEDA. We cropped, reprojected and styled these layers. GEBCO data are unsuitable for navigation. No endorsement by GEBCO or its contributors is implied.
- Processed soundings come from Caladan Oceanic, DSSV *Pressure Drop*, cruise [PD20T201, NOAA NCEI](https://www.ngdc.noaa.gov/ships/pressure_drop/PD20T201_mb.html). We screened returns, fit local planes and compared amplitudes. Point colors, grids and identifiers are ours.
- Geographic context comes from Marine Regions, [GeoNames](https://www.geonames.org/) (CC BY 4.0), Natural Earth, GMRT, BSH, PANGAEA, Geoscience Australia and the Western Australian Museum. Historical soundings come from Alexander Agassiz’s 1903 account of the Maldives expedition.

## Imagery, recordings and ocean data

- Landsat 8 images courtesy of the U.S. Geological Survey. The image viewer uses panchromatic digital numbers with a local display stretch. Daily scenes come from NASA EOSDIS GIBS, including Terra and Aqua MODIS and Suomi NPP VIIRS. Infrared context comes from NOAA NCEI GridSat-B1. CNES GEODES supplied SPOT 5 catalogue metadata. We did not obtain the SPOT pixels.
- The Addu comparison uses peak measurements from Esri World Imagery Wayback and USGS Landsat crops. The original commercial imagery, including DigitalGlobe tiles, stays with its providers. Acquisition and publication dates differ. See [the Wayback record](research/output/addu-wayback.csv).
- Data was sourced from Australia’s Integrated Marine Observing System (IMOS) – IMOS is enabled by the National Collaborative Research Infrastructure strategy (NCRIS). Both audio excerpts are derived from the [IMOS MH370 data release](https://s3-ap-southeast-2.amazonaws.com/imos-data/IMOS/ANMN/Acoustic/MH370.zip). We filtered and normalized each clip independently and accelerated playback. Land records come from GEOFON, EarthScope and the contributing GE, II and IN seismic networks.
- Drift calculations contain modified Copernicus Marine Service information from [GLORYS12V1](https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description) and [GlobCurrent](https://data.marine.copernicus.eu/product/MULTIOBS_GLO_PHY_MYNRT_015_003/description). Observations and wind inputs come from NOAA’s Global Drifter Program, ICOADS and NOAA PSL/NCEP. Ship records are intermittent weather reports.
- Shoreline data use Global Islands by Sayre and coauthors (USGS, Esri and UNEP-WCMC). Reef tests use UNEP-WCMC, WorldFish Centre, WRI and TNC, [Global Distribution of Coral Reefs v4.1](https://doi.org/10.34892/t2wk-5t34). Obtain the polygon data directly from the provider.
- [Fishing-vessel coverage](research/output/fishing-vessel-coverage.csv) and related summaries derive from Global Fishing Watch, [AIS-based apparent fishing effort v3](https://doi.org/10.5281/zenodo.14982712), under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). We aggregated cells and hours by area and date. This layer does not cover all ship traffic.

## Software and original documents

- The evidence ZIP includes the GSF library from MB-System. Its own README and LGPL 2.1 terms are included in the vendor directory. See [MB-System](https://github.com/dwcaress/MB-System/tree/master/src/gsf) for upstream attribution.
- [Three.js](https://github.com/mrdoob/three.js) and [Vite](https://github.com/vitejs/vite) are MIT licensed. [Lucide](https://lucide.dev/license) includes ISC and MIT licensed icons. Manrope, Newsreader and IBM Plex Mono are distributed through Fontsource under the SIL Open Font License. See the [third-party notices](public/third-party.txt).
- Reports, articles, posts and map links belong to their respective authors and publishers. The annotated bibliography links to them. Search result dumps, raw social feeds, credentials, private account logs and commercial map tiles are excluded.

## December 14 field studies

- VIIRS day/night band windows use Light Every Night, World Bank, NOAA and University of Michigan, Suomi NPP RP2. Each [window](public/field/) includes URLs for the source radiance and detector grids. The proposed sighting was reported by Bobby Ulich and Fredrik Bodin.
- Isabu navigation was extracted and resampled from [Ahn et al., Figure 1 data, version 3](https://doi.org/10.6084/m9.figshare.31315192.v3). Consult the original record for the complete data and reuse terms. No third-party analysis code is bundled.
- Australian Maritime Safety Authority vessel tracks via the Integrated Marine Observing System [public tracking data](https://portal.aodn.org.au/details/2a5739e7-0cb8-444a-b83b-b2bc841b). The extracts, interpolation and daily comparisons in ships.json retain [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) restrictions. Site calculations are independent.
- Sonar and terrain review sheets adapted from Australian Government, Geoscience Australia [MH370 search data](https://www.ga.gov.au/about/projects/marine/mh370-data-release), Phase 1 regional bathymetry and Phase 2 backscatter imagery. Cropping, contrast, overlays and interpretations are ours. See original product metadata for terms.
- Chagos terrain, grid classifications and survey records credit the GEBCO Compilation Group (2026), Scripps SRTM15+, NOAA NCEI and survey teams, GMRT, PANGAEA investigators, Ifremer, SHOM and UC San Diego ABYSS. Detailed source URLs and checksums accompany the Chagos archive.
