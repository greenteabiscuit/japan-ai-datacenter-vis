# Japan Seed Dataset Plan

## Purpose

The Japan seed is a manually sourced Phase 1B dataset for a Japan-first AI/data-center timeline and environmental-impact scenario tool. It is intentionally small and auditable: each row should have a source URL, a location precision label, and enough fields to plug into the modeled energy/water/CO₂ pipeline.

Created seed file:

```text
data/curated/japan_facilities_seed.csv
```

## Source approach

Prefer source tiers in this order:

1. **Operator/company pages and press releases** for capacity, date, AI-readiness, PUE, and sustainability claims.
2. **Cloud-region or platform announcements** when the facility is intentionally undisclosed but the region is important for the Japan timeline.
3. **Trade press** only when an operator page exists but does not expose the needed field in scrapable public text, or when it points to a non-English primary announcement that still needs manual review.
4. **Commercial directories** such as Baxtel, Data Center Map, S&P 451, Data Centers World Map, and Aterio should be used for discovery and cross-checking, not copied wholesale into the prototype unless licensing permits it.

## Seed contents

The first seed includes 23 facility/project/region records across the main Japan AI and hyperscale clusters:

- **Greater Tokyo / Chiba**: AirTrunk TOK1/TOK2, NTT TKY11/TKY12, MC Digital Realty NRT12, IIJ Shiroi phases, Colt Inzai 4, Equinix TY11, Oracle/NTT Alloy Japan East.
- **Kansai / Osaka / Kyoto**: AirTrunk OSK1/OSK2, NTT Keihanna OSK11, NTT OSK12, KDDI Osaka Sakai, MC Digital Realty KIX11/KIX13, Oracle/NTT Alloy Japan West.
- **Hokkaido**: Sakura Internet Ishikari container-type AI data center and SoftBank Hokkaido Tomakomai AI Data Center.

Japanese-language and Japan-local searches improved the seed. In particular, SoftBank's own articles provided Hokkaido Tomakomai details that were not in the original English-heavy pass, and Japanese/JP corporate pages should be preferred when they expose capacity/date/location directly.

The seed deliberately mixes facility, campus, phase, and region records. That keeps the map useful while preserving uncertainty through these fields:

```text
location_precision = exact | city | region | unknown
date_precision     = day | month | year | unknown
capacity_basis     = IT load | total campus capacity | power receiving capacity | cloud region capacity not disclosed | ...
confidence_score   = 0.0-1.0 rough manual confidence
```

## Important modeling rules

- Do **not** treat all capacity numbers as equivalent. `capacity_basis` distinguishes IT load, total campus capacity, critical IT capacity, power receiving capacity, MVA, and non-MW cloud-region announcements.
- Only use `capacity_mw_selected` for modeled energy/water/CO₂ when it is a usable MW value. Rows with cloud-region announcements or MVA-only values intentionally leave `capacity_mw_selected` blank.
- Keep Japan factors marked as placeholders until a country/grid-specific assumptions file is added. The current U.S. defaults should not be silently presented as Japan-specific.
- For year-only dates, use `YYYY-07-01` in downstream normalized JSON and preserve `date_precision = year` in the source row.

## Recommended ingestion shape

`scripts/update_dataset.py` normalizes curated CSV rows into this app-facing facility shape:

```text
facility_id                  -> facility_id
name                         -> name
operator                     -> provider
admin1                       -> state
admin1                       -> state_code, until a better country-specific region-code field exists
country_code                 -> country_code
latitude / longitude         -> latitude / longitude
status                       -> stage
status                       -> stage_raw
capacity_mw_reported         -> capacity_mw_published
capacity_mw_estimated        -> capacity_mw_estimated
capacity_mw_selected         -> capacity_mw_selected
pue_reported                 -> pue_reported
pue_reported or fallback     -> pue_used
source_url                   -> source_urls[0]
source_notes                 -> notes
```

Then add country-specific fields without breaking the current UI:

```text
country_name
admin1
location_precision
date_precision
capacity_basis
source_name
confidence_score
```

## UI changes this seed enables

1. Display location/date precision in the popup.
2. Add a small warning when a row is region-level rather than facility-level.
3. Add an assumptions panel that says Japan values are generic placeholders until Japan emissions and water factors are wired in.

## Follow-up research queue

High-value next targets before calling this production-ready:

- Replace region-level AirTrunk TOK2/OSK1/OSK2 coordinates with confirmed municipalities or licensed directory coordinates.
- Confirm NTT TKY12 from the Japanese-language NTT DATA source and split into phases if dates/capacity become public.
- Add official MC Digital Realty NRT14 data if/when an operator release exposes capacity/date; current public details are easier to find in directories/trade press than official pages.
- Research SoftBank/NVIDIA DGX SuperPOD and AITRAS deployment locations; current official NVIDIA releases are strong on compute strategy but weak on facility-level location/capacity.
- Research AWS, Microsoft, Google, and Oracle Japan investments as region-level timeline records unless facility locations become public.
- Enrich each row with WRI Aqueduct basin/water-stress values and Japan grid-region emissions factors.
