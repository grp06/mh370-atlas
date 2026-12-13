# From observations to the browser

The site is static. It makes no client-side requests for data from external services. Links to original sources can lead to large files or providers that require sign-in.

## Build from a checkout

Use `npm ci`, `npm test` and `npm run build`. All assets needed for the site live in `public/`. The browser loads the high-resolution globe on larger displays and the smaller version on phones. The 3D sonar, imagery, acoustic and drift data load as readers approach each section.

Regenerate the web tables and the online and offline notebook from the repository root with Python 3.11 or later. Only the first script requires pyproj. Run `npm run test:notebook` after the offline build to exercise its embedded controls without the network.

```sh
python3 -m pip install pyproj
python3 tools/prepare.py
python3 tools/notebook.py
python3 tools/notebook.py --offline
npm run test:notebook
```

The output HTML files are `public/notebook/index.html` and `.cache/mh370-atlas.html`. Both use templates in `research/scripts/atlas/` and the same `research/notebook.json` catalogue. To refresh bundled license texts after a dependency change, run `node tools/notices.js`.

## Data conventions

- **Timing.** `geometry.json` contains both events, reduced ring traces for rendering, and WGS 84 geodesics between the measured endpoints. `tools/prepare.py` checks the length of each path against the full calculation. Read the [source ring vertices](../research/output/timing-rings.geojson) for the detailed geometry. The map and globe project the same locations in different ways.
- **Sonar.** `U01.bin` and `U02.bin` are little-endian float32 records, 11 numbers each, sorted by ping time. Each row stores rotated x and y offsets in metres, positive depth in metres, height above the local plane in metres, recorded amplitude in dB, reported horizontal uncertainty in metres, ping index, beam index, radial distance in metres, segment number and seconds after 05:00 UTC on 5 April 2020. Source rows have `good=True` and radius under 310 m. U02 spans two file segments. In the scene, x points right, y points up from the fitted plane, and negative z represents the survey’s local y direction. Vertical scale changes only the display. The 17 dB comparison is calculated against a same-angle reference. The individual dot readout gives recorded amplitude.
- **Rejected returns.** `excluded.json` holds rotated x and y, relative height and seconds after 05:00 UTC for excluded rows within 310 m. A separate display layer shows these as pink crosses. The 792 rejected returns around U01 include 179 within 125 m and one inside the 32 m core. These points are outside the statistical sample and cannot be picked as valid depths.
- **Sonar replay.** The data appear in acquisition order, with elapsed time compressed into nine seconds. The timestamp tracks the original ping times. The 32 m core statistics use every retained core measurement, even when the replay is paused earlier. The reference plane is fit in the 96–216 m annulus. See [detailed rows](../research/output/near-mark-soundings.csv.gz).
- **Optical strips.** `chip_*.bin` holds zlib-compressed little-endian uint16 arrays in row-major order. The open-water and drift sets use 101 × 101 pixels per cutout, the shadow and reef sets 201 × 201. `chips.json` gives source URLs, coordinates, display limits and dark-patch offsets where applicable. Indexing begins at zero in the files and one by the viewer controls. Display contrast changes leave digital numbers intact. See [sample preparation](../research/scripts/atlas_samples.py).
- **Drift.** `floats.bin` is zlib-compressed little-endian int16 in [model, day, coordinate, trial] order with dimensions 2 × 18 × 2 × 1,936. Models are GLORYS and GlobCurrent. The new viewer shows days 0–14. Divide longitude by 1,000 and add 70°. Divide latitude by 1,000. A value of −32,768 ends the track. Each area supplies 484 trials, grouped by four wind settings, each with 121 seeds. `drifters.json` stores time since release in days, observed position, modeled position, displacement and error in kilometres. See [packing code](../research/scripts/atlas_assets.py).
- **Acoustics.** The two WAVs are 12 kHz mono 16-bit PCM, each 9 seconds long. The display uses maximum absolute sample values per screen bin. The gold marker comes from the independent five-second RMS calculation on the filtered signals, not the tallest screen bin. File names, survey clocks and time corrections are in [the signal manifest](../research/output/imos-files.csv).
- **Geography.** The equirectangular maps use longitude and latitude on orthogonal axes. The globe is a sphere for display. Measurements come from the WGS 84 calculations, never a distance measured on a screenshot.

## Optional asset work

[Globe textures](../tools/earth.py) require network access, requests, NumPy, SciPy, Rasterio and Pillow. The renderer downloads the GEBCO tiles and 2016 light mosaic into `.cache/`. [Addu chart generation](../tools/addu.py) takes the path to a freshly extracted release ZIP as its argument. [PDF composition](../research/scripts/report.py) uses ReportLab and Pillow. Both layout scripts use Arial or Georgia from macOS. The checked-in PDF and textures mean these steps are optional.

For the original experiments use the [research guide](../research/README.md). Work on a separate copy when running historical scripts. Some fetch remote data at import time or write intermediate files. Provider responses, large archives, local caches and access policies can change. The two release verification scripts are the supported offline starting points.
