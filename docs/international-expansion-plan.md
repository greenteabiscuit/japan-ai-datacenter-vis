# International Expansion Plan

## Why pivot

`https://aidatacentermap.org/` already provides a strong U.S.-focused visualization:

- U.S. data centers
- water risk and aquifers
- high-voltage power lines
- local click-to-estimate power and water impact
- contribution workflow
- roadmap that includes a future global map

So the prototype should avoid being “another U.S. data center map.” The more useful direction is:

1. use the existing U.S. map as a benchmark/inspiration,
2. add a **year/month slider** as a differentiator,
3. make the data model country-agnostic,
4. start international expansion with **Japan**, then APAC/Europe.

## Differentiated product angle

Build a country-agnostic impact viewer with:

- historical / active / construction / announced / projected timeline
- facility-level or region-level markers depending on data availability
- direct water vs indirect grid-water separation
- CO₂e by country or grid region
- WRI Aqueduct water-stress overlay globally
- confidence labels for reported vs estimated values
- assumption controls for utilization, PUE, WUE, emissions factor, and project likelihood

## Japan-first rationale

Japan is a good first non-U.S. market because:

- hyperscaler investment is large: AWS, Oracle, Microsoft, Google, NTT, KDDI, SoftBank/Sakura
- AI/data center growth is constrained by power access, especially Tokyo and Osaka
- regional diversification is emerging: Hokkaido, Kyushu, Kansai, Kanagawa, Kobe, Ishikari
- Japan has meaningful environmental questions: grid mix, emissions factors, cooling, seismic resilience, land scarcity
- many planned projects have public press releases even if full facility datasets are proprietary

## Japan data source candidates

### Facility/location sources

| Source | Use | Caveat |
| --- | --- | --- |
| Data Center Map global directory | Facility locations/operators | Full export may be commercial/licensed. |
| Baxtel global map | Facility/project references | Full data likely licensed. |
| S&P 451 Research Data Center Knowledge Base | Enterprise-grade global facility data | Paid. Likely best if budget allows. |
| Data Centers World Map / ColoResearch | Global facility map | Need verify licensing/export. |
| Company announcements | Major projects and dates | Fragmented but useful for Japan seed dataset. |
| Cloud region docs from AWS/Azure/GCP/Oracle | Region/city-level infrastructure | Usually region-level, not facility-level. |
| Japanese operator pages: NTT, KDDI, SoftBank, Sakura Internet, MC Digital Realty, AirTrunk, Colt DCS, Equinix | Facility/operator info | Capacity/date details vary. |

### Environmental/modeling sources

| Need | Source | Notes |
| --- | --- | --- |
| Water stress | WRI Aqueduct 4.0 | Global basin-level water risk; good for Japan and all countries. |
| Country CO₂e/kWh | IEA Emissions Factors | Paid/registration terms may apply; good global baseline. |
| Open emissions factor fallback | Climatiq / Electricity Maps / government disclosures | Need license/API check. |
| Japan region emissions | Academic/public power-area generation data where available | Better but more work. |
| Data center energy context | IEA, IEA-4E critical review, Japan energy/data center reports | Useful calibration, not facility-level. |

## Country-agnostic schema changes

Add/standardize these fields:

```text
facility_id
source_id
source_name
name
operator
developer
country_code
country_name
admin1              # state/prefecture/region
admin2              # county/city/municipality if available
city
latitude
longitude
location_precision  # exact | city | region | unknown
status              # active | construction | announced | delayed | cancelled | withdrawn | unknown
ai_flag             # yes | likely | no | unknown
capacity_mw_reported
capacity_mw_estimated
capacity_mw_selected
announced_date
construction_start_date
activation_date
retired_date
investment_usd
pue_reported
wue_reported
grid_region_code
grid_region_name
country_emissions_factor_kg_kwh
grid_emissions_factor_kg_kwh
water_basin_id
water_stress_score
source_urls
confidence_score
```

## Timeline model

For all countries:

```text
visible if announced_date <= selected_month
active if activation_date <= selected_month
construction if construction_start_date <= selected_month < activation_date
announced if announced_date <= selected_month < construction_start_date/activation_date
exclude from active capacity if cancelled/withdrawn before selected_month
```

If only a year is known, use `YYYY-07-01` and mark date precision as `year`.

## Phase 1B: Japan seed dataset

Create a small manually sourced Japan seed file with 20–50 records.

Minimum columns:

```text
name, operator, country_code, admin1, city, latitude, longitude,
status, capacity_mw_selected, announced_date, activation_date, source_url
```

Target initial projects/operators:

- AWS Japan investments / Tokyo + Osaka regions
- Microsoft Japan AI/data center investment
- Oracle Tokyo/Osaka + sovereign cloud partnerships
- NTT DATA / Oracle Alloy Japan East and Japan West
- KDDI + HPE Sakai AI-ready data center
- Sakura Internet / GPU cloud sites
- SoftBank / NVIDIA AI infrastructure announcements
- AirTrunk / hyperscale Japan campuses
- MC Digital Realty Japan facilities
- Equinix Tokyo/Osaka facilities where capacity is public

## Prototype implementation steps

1. Make the prototype Japan-first instead of U.S.-sample-first. **Done.**
2. Add `data/curated/japan_facilities_seed.csv`. **Done.**
3. Update `scripts/update_dataset.py` to load the Japan seed CSV without the Aterio workbook. **Done.**
4. Keep the same month slider and metric cards. **Done.**
5. Add an assumption panel that clearly says Japan values are generic placeholders until better factors are added. **Done.**
6. Add Japan country/grid-region emissions factors.
7. Add WRI Aqueduct enrichment later for water-stress overlay.

## Decision point

If the goal is to complement aidatacentermap.org, the strongest next iteration is:

> “Global AI/data center timeline and environmental-impact scenario tool, starting with Japan.”

That is meaningfully different from a static U.S. impact map.
