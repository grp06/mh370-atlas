# MH370 Evidence Atlas

[Explore all seven investigations](https://mh370-atlas.vercel.app/#investigations) · [Download v2.0.0](https://github.com/grp06/mh370-atlas/releases/tag/v2.0.0) · [Reproduce the analyses](research/field/README.md) · [Contribute evidence](https://mh370-atlas.vercel.app/open/)

Could a satellite have photographed MH370 off Sumatra? Did two sonar surveys pick up the same object? This independent atlas brings together seven investigations you can explore using public records. **We found no identifiable MH370 wreckage.**

[![MH370 Evidence Atlas showing the Indian Ocean and the gap between Chagos and the final satellite timing ring](public/share.jpg)](https://mh370-atlas.vercel.app/)

## What we found

| Investigation | What the records show |
| --- | --- |
| [Lights off Sumatra](https://mh370-atlas.vercel.app/sumatra/) | Two lights appear [about 73 km apart](research/field/README.md). A single image can’t tell us how high they were or which way they were moving. |
| [Overlapping sonar](https://mh370-atlas.vercel.app/sonar/) | Two bright returns were 14.7 m apart, near a ridge and a survey boundary. Our screening rule missed known wrecks. [Notes on 59 pairs](public/field/sonar.json). |
| [Ship recordings](https://mh370-atlas.vercel.app/voyages/) | In April 2024, *Isabu* sailed [182.4 km](public/field/isabu.json) through the Chagos study area. We still don’t know whether its sonar was recording. |
| [Chagos Trough](https://mh370-atlas.vercel.app/chagos/) | In water at least 5,000 m deep, 98.7% of the [map cells](research/field/floor-coverage.csv) rely on gravity estimates. The [20 archived surveys](research/field/surveys.csv) all predate the flight. |
| [Ships near the seventh arc](https://mh370-atlas.vercel.app/seventh-arc/) | We estimated that two ships were within 10 km of the final satellite arc. At the same time of day, at least two ships came that close on [25 of 364 other dates](public/field/ships.json) assuming sea level, or 43 assuming an aircraft altitude of 10 km. |
| [Diego Garcia](https://mh370-atlas.vercel.app/diego-garcia/) | A [paper](https://doi.org/10.1038/s41598-018-37626-z) gives conflicting accounts of whether an underwater recording gap began or ended at 03:07 UTC. The original recordings could resolve it. |
| [Maldives and Chagos](https://mh370-atlas.vercel.app/#timing) | Assuming a flight altitude of 10 km, the nearest corner of the mapped Chagos Trough lies [3,391 km from the ring](research/output/timing-test.csv) allowed by the final transmission. The proposed Maldives site is even farther away. |

## What you can reproduce

The [field study guide](research/field/README.md#rebuild-the-measurements) walks through rebuilding six satellite image samples, *Isabu*’s route and a year of ship comparisons from public data. We ran both scripts and all eight output files matched the [published files](public/field/) byte for byte.

Only [summary counts](public/field/replay.csv) survive from the 182-night flight comparison. We couldn’t recover the full sonar scan or vessel register. See the [research log](CHANGELOG.md) for details.

[Download the field studies](https://github.com/grp06/mh370-atlas/releases/download/v2.0.0/field-studies.zip) · [Chagos map and data](https://github.com/grp06/mh370-atlas/releases/download/v2.0.0/chagos-evidence.zip) · [One-page chart](public/pdf/chagos-trough.pdf) · [Offline atlas](https://github.com/grp06/mh370-atlas/releases/download/v2.0.0/atlas-site.zip) · [Checksums](https://github.com/grp06/mh370-atlas/releases/download/v2.0.0/SHA256SUMS)

## Original Maldives investigation · 12 December 2026

[Illustrated report](public/pdf/mh370-search.pdf) · [Interactive notebook](https://mh370-atlas.vercel.app/notebook/) · [Original evidence](https://github.com/grp06/mh370-atlas/releases/tag/v1.0.0)

One survey crossed a proposed location in the Maldives. It recorded an unexplained rise we labeled U01. That pass missed the Chagos Trough.

<details>
<summary>Six original checks and the measurements behind them</summary>

| Question | Result | Check the record |
| --- | --- | --- |
| Could the final transmission have come from here? | The 00:19 UTC ring misses the nearest trough boundary by 3,390.61 km at an assumed altitude of 10 km. Both hemispheres are allowed. | [Timing calculations](research/output/timing-test.csv) · [Sensitivity](research/output/timing-sensitivity.csv) |
| Where did the sonar actually reach? | 63 processed files contained 17,188,781 accepted soundings. None fell inside the trough box. | [Segment ledger](research/output/all-sonar-segments.csv) · [Search boxes](research/output/search-areas.geojson) |
| What is U01? | An 8.03 m median rise with a 17 dB same-angle echo contrast. The 43 central soundings come from one pass. Median horizontal uncertainty was 45.5 m. Its origin is unknown. | [Seven ping records](research/output/near-mark-pings.csv) · [Background choices](research/output/near-mark-sensitivity.csv) · [Prior work](docs/prior-work.md) |
| Did surface images show debris? | No identifiable structure in 499 overlapping Landsat cutouts. Bright patches also appear in controls from before the flight. | [Open-water review](research/output/landsat-visual-review.csv) · [Shadow tests](research/output/shadow-test.csv) · [Reef controls](research/output/colvocoresses-counts.csv) |
| Did two recorders hear an impact? | Scott Reef’s 5–20 Hz peak precedes Perth Canyon’s by 53.6 seconds. The equal-speed C1 calculation predicts the opposite order. The two peaks may represent different pulses. | [Delays](research/output/hydrophone-delay.csv) · [Alternate filters](research/output/imos-sensitivity.csv) |
| Where might floating material go? | Two models missed the observed northern drifter by 101 and 647 km after 14 days. These simulations cannot locate a crash. | [Buoy observations](research/output/drifter-check.csv) · [Second model](research/output/alt-drifter-check.csv) · [Paired trials](research/output/offshore-paired.csv) |

### Explore the measurements

1. Start with the [four locations](https://mh370-atlas.vercel.app/notebook/#places). Compare the earlier X, the later arrow and bracket, and the gazetteer bounds. Toggle the sonar sources.
2. In the [3D soundings](https://mh370-atlas.vercel.app/#sonar), drag to orbit, click a dot for its record, or use the arrow keys and Enter. Expand the view or set the vertical scale to 1×. Toggle **Show rejected** to see which measurements were excluded. Replay the pass to see the order of acquisition, then compare U02. The colored dots represent original accepted measurements after subtracting a fitted plane. The 32 m circle is a sampling region.
3. In the [full notebook](https://mh370-atlas.vercel.app/notebook/), inspect the six sonar grids, satellite layers, raw pixel counts, ship reports, acoustic plots and coastal checks. The [100 annotated sources](research/output/references.csv) describe what each source supports.
4. Review [how we searched](docs/prior-work.md), [the archive questions](docs/archive-questions.md), [the input manifest](research/public-inputs.csv) and [the complete data guide](research/README.md).

</details>

## Run the site

Use Node.js 22.12 or later and npm. No API keys or database are needed. The Vite build includes all browser data. The large evidence ZIP stays on GitHub Releases.

```sh
npm ci
npm test
npm run dev
```

Open the local URL printed by Vite. In another terminal, `npm run test:browser` checks the seven studies, interactive controls and notebook on desktop and mobile. This uses an installed Chromium-compatible browser. Set `CHROME_PATH` if needed and `ATLAS_URL` to test another server. `npm run build` writes the static site to `dist/`. `npm run preview` serves it.

<details>
<summary>Reproduce the original Maldives checks from v1.0.0</summary>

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

</details>

## Repository guide

| Path | Purpose |
| --- | --- |
| [src](src) | Three.js globe, per-sounding renderer, interactive maps, pixel and waveform viewers, and searchable references |
| [public](public) | Browser-ready data, sonar sheets, imagery, audio, reports and online notebook |
| [research/field](research/field) | Methods, scripts, survey records and input checksums for the six follow-up studies |
| [public/field](public/field) | Satellite samples, track data, sonar images and review notes |
| [research/output](research/output) | 111 indexed tables and layers, plus the Addu source record |
| [research/scripts](research/scripts) | Analysis, catalog searches, cross-checks and original notebook templates |
| [tools](tools) | Browser data preparation, rendering and notebook builds. See the [build notes](docs/data-formats.md). |
| [tests](tests) | Numerical, structural, browser and offline notebook checks |

## How to help

We’re looking for [recording logs from *Sagar Kanya* and *Isabu*](https://mh370-atlas.vercel.app/open/#requests) and an independent sonar crossing of U01. [Share a source or correction](https://github.com/grp06/mh370-atlas/issues/new?template=evidence.yml) with a public link, date, coordinates and units where available. GitHub issues are public. Please keep personal correspondence and restricted data private.

## Citation and reuse

[Cite the atlas](CITATION.cff) and the original datasets you use. Original code is [MIT licensed](LICENSE). Original writing and figure design are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Third-party material has [separate terms](CREDITS.md), including noncommercial restrictions on the Australian ship tracks and fishing-effort summaries.

The maps are unsuitable for navigation. No review point is a recommended recovery target.
