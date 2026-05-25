# Prototype Methodology

## Data source

Curated seed CSV: `data/curated/japan_facilities_seed.csv`

The seed is manually sourced from public operator pages, press releases, cloud-region announcements, and selected trade press where official pages do not expose enough detail. It is not a complete facility-level Japan market dataset.

Rows can represent different levels of precision:

- facility
- building/phase
- campus
- cloud region or platform announcement

Use `location_precision`, `date_precision`, `capacity_basis`, and `confidence_score` before treating rows as directly comparable.

## Facility status over time

For each selected month:

- `active`: activation date is on or before selected month.
- `construction`: construction start date is on or before selected month and activation is after selected month.
- `announced`: announced date is on or before selected month and construction/activation is after selected month.
- `cancelled_or_withdrawn`: cancellation or withdrawn date is on or before selected month.
- `future_or_unknown`: the facility is not yet visible or does not have enough date information.

Rows with no timeline dates fall back to their seed `status` if it is `active`, `construction`, `announced`, or `delayed`.

## Energy model

```text
average_power_mw = capacity_mw * utilization_factor
average_power_gw = average_power_mw / 1000
daily_energy_kwh = capacity_mw * utilization_factor * 24 * 1000
daily_energy_gwh = daily_energy_kwh / 1_000_000
```

Phase 1 default utilization factor: `1.0`.

## CO₂e model

```text
co2e_kg_day = daily_energy_kwh * 0.34
co2e_metric_tons_day = co2e_kg_day / 1000
```

The `0.34 kg/kWh` default is a placeholder inherited from the original U.S. prototype. It should be replaced with Japan country/grid-region factors before production use.

## Indirect water model

```text
indirect_water_l_day = daily_energy_kwh * 4.52
indirect_water_gal_day = indirect_water_l_day * 0.264172
```

The `4.52 L/kWh` default is a placeholder inherited from the original U.S. prototype. It should be replaced or disabled when Japan-specific electricity-generation water assumptions are added.

## Direct on-site water model

```text
it_energy_kwh_day = daily_energy_kwh / pue
direct_water_l_day = it_energy_kwh_day * direct_wue_l_per_kwh_it
direct_water_gal_day = direct_water_l_day * 0.264172
```

Phase 1 defaults:

- fallback PUE: `1.2`
- direct WUE: `1.0 L/kWh IT`

## Confidence language

In Phase 1:

- Coordinates and capacity are treated as source-provided or manually approximated according to `location_precision` and `capacity_basis`.
- Water and CO₂ metrics are modeled estimates.
- Missing PUE values use the fallback assumption.
- Missing project costs are not imputed.
