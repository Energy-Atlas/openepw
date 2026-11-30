# NOAA station observations

## ISD frozen at August 2025 — 2026-10-27

A conditional request for `isd-inventory.csv` on 2026-10-27 (`noaa-inventory-r20261027`,
`If-None-Match` the 2025-08-30 ETag) returned 304 Not Modified. The ISD inventory is therefore
frozen at 2025-08-30: 2025 is partial and later years are not listed (they stay unknown, never
excluded). NOAA has moved hourly observations to GHCNh; a GHCNh adapter is on the roadmap and is
not built now (owner decision Q6, 2026-10-27).

## MCP Stage 2 availability — 2026-09-24

The local importer preserves the dated 2025-08-30 ISD history and 154,841 sparse
station/year inventory rows, including alphanumeric and zero-padded IDs. A listed
year indicates reports exist, while an unlisted year inside a station operating
span remains unknown. Monthly counts do not prove hourly or variable completeness.
During retrieval, an hour without a qualifying report remains missing. The EPW
writer uses the field's numeric missing sentinel, QC reports the affected critical
variable, and every bundle remains marked `simulation_ready=false`. The default
warning policy permits an inspectable partial EPW; `missing_policy="error"`
rejects output when a requested required variable is missing.
The GHCNh successor is not inferred from this ISD catalog. See the
[Stage 1 findings](../validation/mcp-stage-1/README.md) for evidence and limits.

## v0.1 implementation result — 2026-09-20

The ISD adapter passed a 48-hour request. The endpoint returned no rows for an initial cross-year request; calendar-year splitting recovered the reports. QC flags 0/1/4/5 are accepted and the nearest report within 30 minutes supplies each hourly target. Missing solar and station pressure remain missing; sea-level pressure is not substituted. NOAA announced the ISD service transition to GHCNh: https://www.nesdis.noaa.gov/news/service-location-change-integrated-surface-data-global-hourly . This adapter targets available historical ISD access, not the new GHCNh schema.

## Earlier source/access review

Use public Access Data Service and HTTPS archives for `global-hourly`, not the
separate token-requiring CDO API. The initial USAF/WBAN combination was wrong:
HTTP 200 with `[]` was not success. The station inventory identified Binghamton
as `72515004725`; requesting 2024-01-01 returned 64 records with TMP, DEW, SLP,
WND and quality flags. The annual CSV also responded, but the probe deliberately
stopped at 5 MB and does not certify the entire file.

Parse encoded units/sentinels and QC flags. Resolve competing subhourly reports
with a documented selection rule, never arbitrary last-write-wins. Sea-level
pressure is not station pressure. Derive station pressure only with an explicit
physical method/elevation record or leave it missing. Solar generally needs an
explicit complementary source; do not claim a complete simulation-ready EPW.
[ISD](https://www.ncei.noaa.gov/products/land-based-station/integrated-surface-database), [access API](https://www.ncei.noaa.gov/support/access-data-service-api-user-documentation).

The sampled inventory's station records end 2025-08-27. Current NOAA documentation
says GHCNh replaces ISD. Expose historical availability accurately; Stage 2 adds
a GHCNh capability probe before offering current-year observations. Retain
`noaa_isd` as a compatibility provider identifier with separate dataset identities.
[GHCNh](https://www.ncei.noaa.gov/products/global-historical-climatology-network-hourly).

Preserve NOAA attribution and supplied source/QC metadata; use synthetic fixtures
unless dataset-specific redistribution has been confirmed. No token or rate ceiling
was needed/verified for these endpoints; default one concurrent request and cache.

Status: historical data validated. Solar now comes from a fill and station pressure from the
station's own reports (below); successor access and full-year completeness remain
implementation work.

## Solar and station pressure (ADR 0007, 2026-11-22)

ISD has no solar radiation outside a few specialist stations. Raw records checked on
2026-11-21 for 1–3 June 2023:

- Paya Lebar (48694099999) and Changi (48698099999): no solar field (GH1, GM1, ...).
- Seletar and Tengah: no records for those days.

A plan therefore records solar as a data gap. The person fills it from another source (Open-Meteo
ERA5 is recommended) or leaves it missing on the data-gaps form; see
[ADR 0007](../decisions/0007-data-gaps-and-fills.md).

Station records also miss single hours (Paya Lebar 2023: about 1.6% of each station variable).
The same form has a row for them: interpolate gaps of up to 3 hours (recommended) or leave them
missing. Longer gaps stay missing and are listed after the run.

Station pressure is asked for (`dataTypes` adds `SLP,MA1`) only when the plan chooses "the
station's own pressure reports". Each report gives station pressure in this order:

1. MA1 station pressure (measured).
2. The MA1 altimeter setting, converted with the ICAO standard-atmosphere definition and the
   station elevation.
3. SLP, inverted with the hypsometric equation, for stations up to 500 m.

Paya Lebar reports only the altimeter setting. Its 2023 file took 8,623 hours that way, with 137
hours missing like its other variables. Changi's synoptic reports carry both SLP and a measured
station pressure. Lineage counts the hours from each route.

## Cloud cover, ceiling, visibility and rain (2026-11-30)

New plans also ask for `CIG`, `VIS`, `GF1`, `GA1`-`GA6` and `AA1`-`AA4`
(`providers/isd_observed.py`). Codes follow NOAA's
[ISD format document](https://www.ncei.noaa.gov/pub/data/noaa/isd-format-document.pdf), read
2026-11-30, and the EnergyPlus EPW data dictionary (23.2). Quality flags 0/1/4/5 are accepted.

| EPW field | From | Rule |
|---|---|---|
| Visibility (km) | `VIS` | Metres to km. Many stations cap it: 9999 m means 10 km or more |
| Ceiling height (m) | `CIG` | 22000 (unlimited) is written as 77777 |
| Total sky cover (tenths) | `GF1` total, else the largest `GA` layer | Eighths to tenths 0, 1, 3, 4, 5, 6, 8, 9, 10, inside the ranges in NOAA's table. Obscured, thin and dark codes give no amount and stay missing |
| Opaque sky cover (tenths) | `GF1` opaque only | Reported by selected US stations only; never copied from total cover |
| Liquid precipitation (mm) and its period (1 h) | `AA1`-`AA4` | 1-hour totals of routine reports (FM-12, FM-15). A trace is 0 mm. No total means missing, never 0 |

- Each field takes the nearest report within 30 minutes that has a usable value for it; the
  earlier one when two are equally near. Temperature, humidity and wind are selected as before.
- Special reports (FM-16) carry the running total since the last routine report (New York,
  2023-12-18: 1.7, 8.8, 12.9, then 13.5 mm in the 12:51 routine report). Totals over 3, 6 or 24
  hours cannot be split into hours. Neither is used. A 12:51 report supplies the hour ending 13:00.
- Rain totals NOAA flags as suspect or erroneous stay missing like any other field, and those are
  often the heaviest hours, so annual rain can read low. LaGuardia 2023 (checked 2026-11-30): the
  hourly sum is within 1 mm of the station's daily total on 355 of 364 days, but 1,447 mm over the
  year against 1,524 mm; the two worst days trace to flagged hours (26 August, 25.1 mm).
- Full-year check 2023: Paya Lebar 8,612 h of total sky cover (all but one hour from layers), 8,623 h
  of visibility, 8,564 h of ceiling, no rain and no opaque cover. LaGuardia 8,719 h, 8,741 h,
  8,748 h and 8,725 h of rain; no opaque cover.
- Layer amounts are categories (few, scattered, broken, overcast). NOAA codes broken as 9 tenths,
  although it covers 5 to 7 eighths, so the layer route is coarse. Lineage counts the hours from
  each route and marks total sky cover derived.
- EnergyPlus works horizontal infrared out from opaque sky cover when infrared is missing, and
  treats an hour with at least 0.8 mm as raining. It does not use visibility or ceiling. So a US
  file with opaque cover or rain can simulate differently from one fetched before this change.
- The fields are not in `required_variables`, get no data-gap row and are not interpolated. The
  fetch task records `observed`, so plans made before this fetch exactly what they recorded, and
  new NOAA plans have new task and output identities.
- Present weather codes are still not read.
