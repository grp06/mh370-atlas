# Has anyone identified U01 before?

I found no public identification of the specific feature labeled U01 here. I also found no basis for claiming a first discovery. The survey crew recorded the returns in 2020 and others may have seen them.

## What was already public

| Record | What it establishes |
| --- | --- |
| [Earlier X](https://x.com/AshtonForbes/status/2100059599424643466), [later drawing](https://x.com/AshtonForbes/status/2121460616950907217) and [Chagos suggestion](https://x.com/AshtonForbes/status/2131828649040990428) | Others proposed the area. The X is an approximate registration of a hand-drawn mark, about 3.57 km from U01. The later arrow, bracket and named trough point to different areas. |
| [NOAA cruise archive](https://www.ngdc.noaa.gov/ships/pressure_drop/PD20T201_mb.html) and [Caladan survey report, p. 5](https://data.ngdc.noaa.gov/platforms/ocean/ships/pressure_drop/PD20T201/multibeam/data/version2/metadata/DSSVPD_Transit_Singapore_DR.pdf#page=5) | The crew mapped this channel. The report says “No nameable features were identified in these data.” A hydrographic naming statement cannot establish whether someone noticed a small return. |
| [2022 Nekton Maldives expedition](https://pmc.ncbi.nlm.nih.gov/articles/PMC11267481/) | The team mapped Satho Raha in the same channel. I could not verify a survey footprint crossing U01. |
| [Track coverage](../research/output/other-track-coverage.csv) and [historical measurements](../research/output/amra-soundings.csv) | The closest historical NOAA bathymetry line in this check passed about 6.3 km away. A 1902 sounding lies about 16.5 km away. Neither resolves the feature. |

## How to match a prior report

Compare positions in WGS 84. U01 is centered near 1.26598° N, 73.22757° E in the Suvadiva Channel. Look for PD20T201, [EM 124 processed segment 0177](https://data.ngdc.noaa.gov/platforms/ocean/ships/pressure_drop/PD20T201/multibeam/data/version2/MB/em124/0177_20200405_050714_PressureDrop_EM124.gsf.mb121.gz), zero-based ping records 648–654. The central returns span 05:33:31.75 through 05:33:45.89 UTC on 5 April 2020. See the [per-ping measurements](../research/output/near-mark-pings.csv) and [background sensitivity](../research/output/near-mark-sensitivity.csv).

A catalogue listing for a nearby survey, a mention of the whole channel or a picture of the broader ridge cannot identify this particular patch. An independent pass, original seabed imagery, native water-column samples or editing history could help. Even if the rise is real, its origin is unknown.

## Limits of the search

The [initial query ledger](../research/output/x-search-coverage.csv) records 24 Latest searches via TwitterAPI.io. Twelve reached page limits. Of 210 rows on 31 pages, 186 posts were distinct. The [follow-up](follow-up.csv) used coordinate variants, channel names, the ship, sonar model and cruise ID. Four more pages across three queries added eight distinct posts, for 194 in total. All three follow-up queries exhausted the provider’s results. Search indexes miss deleted, private, image-only and unindexed material.

Parallel Search and Extract supplied leads. The [eleven Task API questions](archive-questions.md) document the harder archival searches. Claims are tied to the underlying records. This review closes on 12 December 2026.
