# Field studies · December 2026

The [atlas](https://mh370-atlas.vercel.app/) presents observations alongside assumptions. Three checks were rebuilt from original public inputs for this edition. Other results survive as original figures, review notes or summary counts. The surviving material is insufficient to reproduce every weekend computation.

## Rebuild the measurements

From the repository root, use Python 3.13 and a new directory. The downloads include a 354 MB Figshare archive, 13 monthly ship files, a 16 MB Chagos package and windows from cloud-hosted satellite grids. Allow roughly 2 GB of free space. The Figshare file is read as data only. No code in it needs to run.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r research/field/requirements.txt
mkdir -p .cache/inputs .cache/checked
curl -fL https://ndownloader.figshare.com/files/65761530 -o .cache/inputs/isa.zip
curl -fL https://github.com/grp06/mh370-atlas/releases/download/v2.0.0/chagos-evidence.zip -o .cache/chagos.zip
unzip -p .cache/chagos.zip chagos/output/grid.npz > .cache/inputs/grid.npz
python research/field/tracks.py .cache/inputs .cache/checked
python research/field/lights.py .cache/checked
for f in .cache/checked/*.json; do cmp "$f" "public/field/$(basename "$f")" || exit 1; done
```

The [display files](../../public/field/) and both scripts are included in the field download. Use the repository for the browser tests. Scripts write separate files and do not replace site assets. If a provider changes a source, preserve both versions and report the URL and differing check.

### Suomi NPP · 7 March 2014

The [reported observation](https://mh370.radiantphysics.com/2026/12/13/was-mh370-detected-by-an-earth-observation-satellite/) is credited to Bobby Ulich and Fredrik Bodin. [Light Every Night](https://worldbank.github.io/OpenNightLights/wb-light-every-night-readme.html) distributes gridded day/night band radiance and native detector indices. The extraction reads the RP2 radiance, line and sample rasters for each selected pass. It checks the archived central value, collapses grid cells assigned to the same sample and retains a 31 × 31 window in scan order. Each JSON lists its three source files. Positions are averages of the centers of grid cells assigned to the middle sample, assuming the surface. A light at aircraft altitude would project elsewhere. The two event samples are about 73 km apart. The displayed coordinates cannot establish the source altitude.

| Window | UTC date | Line / sample | Center radiance, nW cm⁻² sr⁻¹ |
| --- | --- | --- | --- |
| A | 2014-03-07 | 858 / 1311 | 0.9336 |
| B | 2014-03-07 | 948 / 1359 | 0.9021 |
| Comparison | 2014-04-06 | 1117 / 2713 | 0.9497 |
| Comparison | 2016-03-11 | 1995 / 1974 | 0.7499 |
| Comparison | 2016-11-01 | 838 / 1786 | 0.7916 |
| Comparison | 2013-11-03 | 2790 / 2233 | 0.6662 |

**Historical analysis only.** The [replay table](../../public/field/replay.csv) transcribes the previous study. The original candidate lists, full flight solutions and all-night input manifest are missing. The detector extractor above checks six selected sights only. It cannot validate the selection or the 182-night comparison.

- The original search selected 896 compact lights from 2,162 initial peaks, requiring 5 km offshore and a rough 550-knot reachability cutoff. Two agreed with the 13 included measurements to within twice the assumed errors. The score added squared standardized residuals, with 29 μs for ordinary timing, 63 and 43 μs for the final pair, and 7 Hz for frequency. The flight model varied track between 180° and 190° and Mach between 0.77 and 0.87 at flight level 380. It omitted both final frequency readings. Both fitted paths missed those readings substantially.
- The comparison searched 93.2–94.8° E and 2.4–9.55° N using other sufficiently clear, moonless nights from January 2012 to March 2017 and the 2014 flight conditions. The region was chosen after seeing the event. At least one point matched or improved the score on 54 nights. On 33 a qualifying point also met both brightness criteria. Subsets overlap. Clear area and the number of lights varied by date.
- A separate check using earlier flight constraints, a 10 km illustrative radar tolerance and contrast and local prominence within 25% of A yielded the four displayed dates. Background was measured in a 27 × 27 window excluding the center 7 × 7. The comparisons were selected by fit. They are not a random sample or a likelihood estimate.

### Isabu · 12–13 April 2024

The [Ahn et al. dataset](https://doi.org/10.6084/m9.figshare.31315192.v3) includes two quality-controlled navigation series for Figure 1. The script verifies the ZIP hash and reads only those two tables. Within 73–74.5° E and 9–3° S it checks uninterrupted one-second spacing. Quality control may include interpolation. Distance is the sum of WGS84 geodesic legs. A leg is counted as deep only if both endpoints fall in GEBCO 2026 cells at least 5,000 m deep. The 25.6 km are summed across intervals. These are modeled depths. The downloadable sample arrays contain elapsed seconds, longitude, latitude, grid depth in metres and cumulative kilometres. Samples include one per minute, endpoints and both sides of each threshold crossing.

### Seventh arc · 2014 controls

The [AMSA data via IMOS](https://portal.aodn.org.au/details/2a5739e7-0cb8-444a-b83b-b2bc841b) are thinned and anonymized. [Monthly sources and checksums](months.json) cover December 2013 through December 2014. The two tentative identities follow earlier work by [Mike Chillit](https://x.com/MikeChillit/status/780139777832124416) on [both vessels](https://x.com/MikeChillit/status/984929877274054656). The calculation uses track IDs and makes no inference about anyone on board.

For each date at 00:19:29.416 UTC, take the closest valid moving report on either side within six hours. Require reported speeds in (0, 35] knots, valid courses, and implied speed up to 30 knots. Interpolate geodesically. Keep estimated positions between 81–111.1° E and 40–22.198° S. The ring uses the [original timing model](../scripts/ranges.py) and the same final exchange every day. The daily counts are tracks within 10 km. Index 66 is March 8. Each displayed observation is seconds relative to the exchange, longitude and latitude. Positions in the animated display are interpolated between fixes and the computed estimate. The display scale and the gaps between reports limit location accuracy.

Both tracks were within 10 km in both altitude scenarios on March 8. In 364 other dates, 25 days meet the same two-track criterion at sea level and 43 at 10 km. The comparison describes this product’s coverage and capture of vessel traffic.

## Recovered records and limits

- **Chagos.** The separate ZIP contains the map, scripts, data manifest, checksums and survey points. It includes 3,296 corrected depths and 925 travel times, not 4,221 corrected depths. Source file `sio27.txt` is linked in the manifest rather than redistributed. The 1977 and 1979 Wilkes film comparison and later conversions of echo times remain provisional. No post-loss floor coverage can be inferred from these surveys.
- **Sonar.** [The 59 notes](../../public/field/sonar.json) follow sheet order, six rows per sheet except the last five. Sheet columns show two survey layers and broader terrain. The four wreck controls are GA805, GA1164, GA1168 and GA1229. The last row on the complete control sheet, GA1038, is a separate comparison. AUV means autonomous underwater vehicle. The images are contrast-stretched, north-up views of processed Geoscience Australia mosaics. The paired points were drawn from a much larger scan. Distances such as 14.7 m refer to the brightest samples in a pair of windows, not object dimensions. The 3,427-pair ledger, source windows and detector run are incomplete. The strict rule failed a known-wreck check. Neither intensity nor agreement establishes wreckage.
- **Diego Garcia.** The [paper](https://doi.org/10.1038/s41598-018-37626-z) describes a possible restart after 25 minutes and labels the start of missing data at 03:07 in Figure 5. The [2020 note](https://370location.org/2018/07/refining-hydrophone-triad-bearing-calibrations-with-seismic-survey-source-info/) gives 03:35:35–04:00. The time slider adds distance divided by 1.5 km/s to the last exchange for illustration. Original station files are needed to establish the interruption.
- **Ship register.** The public [early summary](https://x.com/georgepickett/status/2132028293121761672) and later notes use different identifiers and screening criteria. The complete vessel database and archive request workbook are missing. Confirming a transit does not prove acquisition. See the [request list](https://mh370-atlas.vercel.app/open/).

Please follow the [credits and source terms](../../CREDITS.md) and cite the dataset providers when reusing these materials.
