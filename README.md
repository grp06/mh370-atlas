# MH370 Evidence Atlas

[Explore the atlas](https://mh370-atlas.vercel.app/) · [Download the new evidence](https://github.com/grp06/mh370-atlas/releases/tag/v2.0.0) · [Read the research log](CHANGELOG.md) · [Contribute a source](https://mh370-atlas.vercel.app/open/)

[![The Indian Ocean and the final timing ring, with the distance from the Chagos Trough marked](public/share.jpg)](https://mh370-atlas.vercel.app/)

**We found no identifiable MH370 wreckage.** This independent investigation examines seven questions about the Indian Ocean search. The atlas lets you inspect real measurements, change assumptions and see where the records run out. The maps are unsuitable for navigation. No review point is a recommended recovery target.

## Seven investigations

| Study | What you can check |
| --- | --- |
| [The Sumatra light](https://mh370-atlas.vercel.app/sumatra/) | Compare six detector windows recovered from the satellite archive. The flight scores on 182 other nights survive as summary counts. |
| [Overlapping sonar](https://mh370-atlas.vercel.app/sonar/) | Review 59 paired images alongside four known wrecks. Image boundaries complicate the apparent match 14.7 m apart. |
| [Ship recordings](https://mh370-atlas.vercel.app/voyages/) | Follow Isabu for 182.4 km through the box. A track does not establish whether an instrument was recording. |
| [Chagos Trough](https://mh370-atlas.vercel.app/chagos/) | Explore 20 historical surveys and the gap in direct coverage. [One-page chart](public/pdf/chagos-trough.pdf) |
| [The seventh arc](https://mh370-atlas.vercel.app/seventh-arc/) | Repeat the same ship comparison across 2014 at two assumed aircraft altitudes. |
| [Diego Garcia](https://mh370-atlas.vercel.app/diego-garcia/) | Compare three readings of a reported recording gap against an illustrative sound travel time. |
| [The Maldives hypothesis](https://mh370-atlas.vercel.app/#timing) | Explore the original timing, sonar, imagery, underwater sound and drift checks. |

The [new research guide](research/field/README.md) distinguishes analyses rebuilt from source, recovered review sheets and historical summaries. The [open questions](https://mh370-atlas.vercel.app/open/) identify the specific records that could help. Please keep correspondence private.

## Original investigation · 12 December 2026

[Illustrated report](public/pdf/mh370-search.pdf) · [Original notebook and evidence](https://github.com/grp06/mh370-atlas/releases/tag/v1.0.0)

The nearest corner of the mapped Chagos Trough lies about 3,391 km from the final satellite timing ring in our reconstruction. One survey crossed a different proposed location in the Maldives. It recorded an unexplained rise we labeled U01. That pass missed the trough.

## What we measured

| Question | Result | Check the record |
| --- | --- | --- |
| Could the final transmission have come from here? | The 00:19 UTC ring misses the nearest trough boundary by 3,390.61 km at an assumed altitude of 10 km. Both hemispheres are allowed. | [Timing calculations](research/output/timing-test.csv) · [Sensitivity](research/output/timing-sensitivity.csv) |
| Where did the sonar actually reach? | 63 processed files contained 17,188,781 accepted soundings. None fell inside the trough box. | [Segment ledger](research/output/all-sonar-segments.csv) · [Search boxes](research/output/search-areas.geojson) |
| What is U01? | An 8.03 m median rise with a 17 dB same-angle echo contrast. The 43 central soundings come from one pass. Median horizontal uncertainty was 45.5 m. Its origin is unknown. | [Seven ping records](research/output/near-mark-pings.csv) · [Background choices](research/output/near-mark-sensitivity.csv) · [Prior work](docs/prior-work.md) |
| Did surface images show debris? | No identifiable structure in 499 overlapping Landsat cutouts. Bright patches also appear in controls from before the flight. | [Open-water review](research/output/landsat-visual-review.csv) · [Shadow tests](research/output/shadow-test.csv) · [Reef controls](research/output/colvocoresses-counts.csv) |
| Did two recorders hear an impact? | Scott Reef’s 5–20 Hz peak precedes Perth Canyon’s by 53.6 seconds. The equal-speed C1 calculation predicts the opposite order. The two peaks may represent different pulses. | [Delays](research/output/hydrophone-delay.csv) · [Alternate filters](research/output/imos-sensitivity.csv) |
| Where might floating material go? | Two models missed the observed northern drifter by 101 and 647 km after 14 days. These simulations cannot locate a crash. | [Buoy observations](research/output/drifter-check.csv) · [Second model](research/output/alt-drifter-check.csv) · [Paired trials](research/output/offshore-paired.csv) |

## Explore the measurements

1. Start with the [four locations](https://mh370-atlas.vercel.app/notebook/#places). Compare the earlier X, the later arrow and bracket, and the gazetteer bounds. Toggle the sonar sources.
2. In the [3D soundings](https://mh370-atlas.vercel.app/#sonar), drag to orbit, click a dot for its record, or use the arrow keys and Enter. Expand the view or set the vertical scale to 1×. Toggle **Show rejected** to see which measurements were excluded. Replay the pass to see the order of acquisition, then compare U02. The colored dots represent original accepted measurements after subtracting a fitted plane. The 32 m circle is a sampling region.
3. In the [full notebook](https://mh370-atlas.vercel.app/notebook/), inspect the six sonar grids, satellite layers, raw pixel counts, ship reports, acoustic plots and coastal checks. The [100 annotated sources](research/output/references.csv) describe what each source supports.
4. Review [how we searched](docs/prior-work.md), [the archive questions](docs/archive-questions.md), [the input manifest](research/public-inputs.csv) and [the complete data guide](research/README.md).

## Run the site

Use Node.js 22.12 or later and npm. No API keys or database are needed. The Vite build includes all browser data. The large evidence ZIP stays on GitHub Releases.

```sh
npm ci
npm test
npm run dev
```

Open the local URL printed by Vite. In another terminal, `npm run test:browser` checks the seven studies, interactive controls and notebook on desktop and mobile. This uses an installed Chromium-compatible browser. Set `CHROME_PATH` if needed and `ATLAS_URL` to test another server. `npm run build` writes the static site to `dist/`. `npm run preview` serves it.

## Reproduce the original checks

Download the [evidence ZIP](https://github.com/grp06/mh370-atlas/releases/download/v1.0.0/mh370-data.zip) and [release checksums](https://github.com/grp06/mh370-atlas/releases/download/v1.0.0/SHA256SUMS) to an empty directory. Run these commands there. The first data check uses only Python’s standard library.

```sh
grep 'mh370-data.zip$' SHA256SUMS | shasum -a 256 -c -
unzip -q mh370-data.zip -d evidence
cd evidence
python3 verify_evidence.py
```

For the independent numerical reconstruction, install a C compiler and Python 3.11 or later. The package installation may use the network. The verification runs offline.

```sh
python3 -m venv ../evidence-env
. ../evidence-env/bin/activate
python3 -m pip install -r requirements-core.txt
python3 scripts/replicate_core.py
```

The ZIP includes the critical processed GSF segment, 25 m GeoTIFFs, two unprocessed IMOS signal files with clock corrections, satellite samples, derived arrays, contact sheets and checksums. The other 62 source segments are linked and hashed in the ledger. Some original archives require provider access. The [methods guide](research/README.md) distinguishes self-contained checks from exploratory scripts that need additional inputs.

## Repository guide

| Path | Purpose |
| --- | --- |
| [src](src) | Three.js globe, per-sounding renderer, interactive maps, pixel and waveform viewers, and searchable references |
| [public](public) | Browser-ready data, sonar sheets, imagery, audio, reports and online notebook |
| [research/output](research/output) | 111 indexed tables and layers, plus the Addu source record |
| [research/scripts](research/scripts) | Analysis, catalog searches, cross-checks and original notebook templates |
| [tools](tools) | Browser data preparation, rendering and notebook builds. See the [build notes](docs/data-formats.md). |
| [tests](tests) | Numerical, structural, browser and offline notebook checks |

## Reuse and corrections

Original code is [MIT licensed](LICENSE). Original writing and figure design are available under CC BY 4.0. Third-party material has separate terms, including a noncommercial restriction on the fishing-effort summaries. Read [credits and reuse](CREDITS.md) before extracting layers.

Corrections are welcome in [GitHub issues](https://github.com/grp06/mh370-atlas/issues). Please include the source, coordinates, date, units and exact record, image or calculation. An independent sonar crossing of U01 would be particularly useful.
