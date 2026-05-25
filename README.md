# AI Data Center Impact Prototype

![Screenshot of the Japan AI data center impact prototype map](docs/screenshot.png)

Japan-first prototype for visualizing AI/data center facilities and projects with a month slider and modeled energy, water, and CO₂ metrics.

After finding [aidatacentermap.org](https://aidatacentermap.org/), the intended direction is **not** to duplicate its strong U.S. map. The better niche is to prototype the missing pieces: international expansion, starting with Japan, plus a clearer year/month slider and transparent environmental assumptions.

## What this prototype does

- Reads the manually sourced Japan seed CSV from `data/curated/japan_facilities_seed.csv`.
- Includes facility, campus, phase, and cloud-region rows where facility-level detail is not public.
- Generates normalized JSON files in `data/processed/`.
- Serves a static Leaflet map app from `app/index.html`.

## Run the data update

```bash
cd ~/Documents/ai-datacenter-impact-prototype
python3 scripts/update_dataset.py
```

## Start the prototype app

```bash
cd ~/Documents/ai-datacenter-impact-prototype
python3 -m http.server 8000
```

Then open:

```text
http://localhost:8000/app/
```

## Android app and widget prototype

This repo also includes a lightweight Android shell in `mobile/`:

- The Android app opens the detailed Leaflet prototype in a local `WebView`.
- The home-screen widget uses a static map preview image and no background refresh, GPS, WebView, or JavaScript.
- Tapping the widget opens the detailed app.

Open the repo root in Android Studio, or build from the command line if you have Android Gradle tooling installed:

```bash
gradle :mobile:assembleDebug
```

At build time, Gradle copies the existing `app/`, `data/processed/`, and `docs/screenshot.png` files into generated Android assets/resources. The Android module intentionally does not duplicate those generated app/data files in git.

## Current limitations

- This is a small manually curated Japan seed, not a complete production dataset.
- Some rows are campus/phase/region-level rather than exact facility-level locations.
- Energy, water, and CO₂ are modeled from capacity and assumptions, not direct facility disclosures.
- Capacity values mix IT load, campus capacity, power receiving capacity, and undisclosed cloud-region rows; check `capacity_basis` before comparing.
- Japan-specific grid emissions and water factors are not wired in yet.

## Default modeling assumptions

| Assumption | Default |
| --- | ---: |
| Utilization factor | 1.0 |
| Fallback PUE | 1.2 |
| Direct WUE | 1.0 L/kWh IT energy |
| Indirect grid water | 4.52 L/kWh facility energy |
| CO₂e factor | 0.34 kg/kWh facility energy |

These assumptions are intentionally visible in the UI. Phase 2 should add scenario controls plus Japan grid-emissions and WRI Aqueduct enrichment.
