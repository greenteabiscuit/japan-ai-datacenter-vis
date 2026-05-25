#!/usr/bin/env python3
"""Build the Japan-first prototype dataset from curated CSV sources.

This script intentionally uses only Python's standard library so the prototype can
run on a fresh machine without installing pandas/openpyxl.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data/curated/japan_facilities_seed.csv"
DEFAULT_OUT = ROOT / "data/processed"

ASSUMPTIONS = {
    "utilization_factor": 1.0,
    "fallback_pue": 1.2,
    "direct_wue_l_per_kwh_it": 1.0,
    "indirect_water_l_per_kwh": 4.52,
    "co2e_kg_per_kwh": 0.34,
    "liters_to_gallons": 0.264172,
    "notes": "Generic placeholder factors; replace with Japan grid/water factors before production use.",
}


def parse_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        number = float(value)
    except Exception:
        return None
    if math.isnan(number) or math.isinf(number):
        return None
    return number


def clean_stage(stage: Any) -> str:
    value = (str(stage or "unknown").strip() or "unknown").lower()
    aliases = {
        "active": "active",
        "construction": "construction",
        "announcement": "announced",
        "announced": "announced",
        "delayed": "delayed",
        "cancelled": "cancelled",
        "withdrawn": "withdrawn",
    }
    return aliases.get(value, value.replace(" ", "_"))


def normalize_facility(record: dict[str, Any]) -> dict[str, Any]:
    reported_pue = parse_float(record.get("pue_reported"))
    selected_capacity = parse_float(record.get("capacity_mw_selected"))
    reported_capacity = parse_float(record.get("capacity_mw_reported"))
    estimated_capacity = parse_float(record.get("capacity_mw_estimated"))
    status = clean_stage(record.get("status"))

    return {
        "facility_id": record.get("facility_id"),
        "name": record.get("name"),
        "provider": record.get("operator"),
        "stage_raw": record.get("status"),
        "stage": status,
        "ai_flag": record.get("ai_flag") or "unknown",
        "city": record.get("city"),
        "state_code": record.get("admin1"),
        "state": record.get("admin1"),
        "admin1": record.get("admin1"),
        "country_code": record.get("country_code"),
        "country_name": record.get("country_name"),
        "latitude": parse_float(record.get("latitude")),
        "longitude": parse_float(record.get("longitude")),
        "location_precision": record.get("location_precision"),
        "capacity_mw_published": reported_capacity,
        "capacity_mw_estimated": estimated_capacity,
        "capacity_mw_selected": selected_capacity or reported_capacity or estimated_capacity,
        "capacity_basis": record.get("capacity_basis"),
        "pue_reported": reported_pue,
        "pue_used": reported_pue or ASSUMPTIONS["fallback_pue"],
        "announced_date": record.get("announced_date") or None,
        "cancelled_date": None,
        "withdrawn_date": None,
        "construction_start_date": record.get("construction_start_date") or None,
        "activation_date": record.get("activation_date") or None,
        "date_precision": record.get("date_precision"),
        "notes": record.get("source_notes"),
        "source_name": record.get("source_name"),
        "source_urls": [record["source_url"]] if record.get("source_url") else [],
        "confidence_score": parse_float(record.get("confidence_score")),
    }


def month_floor(date_str: str | None) -> str | None:
    if not date_str:
        return None
    try:
        date = dt.date.fromisoformat(date_str[:10])
    except Exception:
        return None
    return f"{date.year:04d}-{date.month:02d}"


def month_range(start: str, end: str) -> list[str]:
    year, month = [int(part) for part in start.split("-")]
    end_year, end_month = [int(part) for part in end.split("-")]
    months: list[str] = []
    while (year, month) <= (end_year, end_month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            month = 1
            year += 1
    return months


def status_for_month(facility: dict[str, Any], month: str) -> str:
    cancelled_month = month_floor(facility.get("cancelled_date"))
    withdrawn_month = month_floor(facility.get("withdrawn_date"))
    activation_month = month_floor(facility.get("activation_date"))
    construction_month = month_floor(facility.get("construction_start_date"))
    announced_month = month_floor(facility.get("announced_date"))

    if cancelled_month and month >= cancelled_month:
        return "cancelled"
    if withdrawn_month and month >= withdrawn_month:
        return "withdrawn"
    if activation_month and month >= activation_month:
        return "active"
    if construction_month and month >= construction_month:
        return "construction"
    if announced_month and month >= announced_month:
        return "announced"
    if not any([activation_month, construction_month, announced_month]) and facility.get("stage") in {"active", "construction", "announced", "delayed"}:
        return facility["stage"]
    return "future_or_unknown"


def modeled_metrics(capacity_mw: float | None, pue: float | None) -> dict[str, float]:
    if not capacity_mw:
        return {
            "daily_energy_gwh": 0,
            "average_power_gw": 0,
            "direct_water_gallons_day": 0,
            "indirect_water_gallons_day": 0,
            "co2e_metric_tons_day": 0,
        }
    utilization = ASSUMPTIONS["utilization_factor"]
    pue_used = pue or ASSUMPTIONS["fallback_pue"]
    daily_energy_kwh = capacity_mw * utilization * 24 * 1000
    it_energy_kwh = daily_energy_kwh / pue_used
    direct_water_l = it_energy_kwh * ASSUMPTIONS["direct_wue_l_per_kwh_it"]
    indirect_water_l = daily_energy_kwh * ASSUMPTIONS["indirect_water_l_per_kwh"]
    co2e_kg = daily_energy_kwh * ASSUMPTIONS["co2e_kg_per_kwh"]
    return {
        "daily_energy_gwh": daily_energy_kwh / 1_000_000,
        "average_power_gw": capacity_mw * utilization / 1000,
        "direct_water_gallons_day": direct_water_l * ASSUMPTIONS["liters_to_gallons"],
        "indirect_water_gallons_day": indirect_water_l * ASSUMPTIONS["liters_to_gallons"],
        "co2e_metric_tons_day": co2e_kg / 1000,
    }


def build_monthly_metrics(facilities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    date_months = []
    for facility in facilities:
        for key in ("announced_date", "construction_start_date", "activation_date", "cancelled_date", "withdrawn_date"):
            month = month_floor(facility.get(key))
            if month:
                date_months.append(month)
    start = min(date_months) if date_months else "2021-01"
    start = min(start, "2021-01")
    end = max(date_months) if date_months else "2026-12"
    end = max(end, "2026-12")

    rows = []
    for month in month_range(start, end):
        status_counts: Counter[str] = Counter()
        totals = defaultdict(float)
        visible_count = 0
        for facility in facilities:
            status = status_for_month(facility, month)
            status_counts[status] += 1
            if status in {"active", "construction", "announced", "delayed"}:
                visible_count += 1
            if status == "active":
                capacity = facility.get("capacity_mw_selected")
                metrics = modeled_metrics(capacity, facility.get("pue_used"))
                totals["capacity_mw"] += capacity or 0
                for key, value in metrics.items():
                    totals[key] += value
        rows.append(
            {
                "month": month,
                "visible_count": visible_count,
                "status_counts": dict(status_counts),
                "active_capacity_mw": totals["capacity_mw"],
                "active_capacity_gw": totals["capacity_mw"] / 1000,
                "daily_energy_gwh": totals["daily_energy_gwh"],
                "average_power_gw": totals["average_power_gw"],
                "direct_water_gallons_day": totals["direct_water_gallons_day"],
                "indirect_water_gallons_day": totals["indirect_water_gallons_day"],
                "co2e_metric_tons_day": totals["co2e_metric_tons_day"],
            }
        )
    return rows


def build_report(facilities: list[dict[str, Any]]) -> str:
    stage_counts = Counter(f["stage_raw"] for f in facilities)
    capacities = [f["capacity_mw_selected"] for f in facilities if f.get("capacity_mw_selected")]
    pue_count = sum(1 for f in facilities if f.get("pue_reported"))
    ai_count = sum(1 for f in facilities if f.get("ai_flag") in {"yes", "likely"})
    location_precision_counts = Counter(f.get("location_precision") for f in facilities)

    lines = [
        "# Dataset Update Report",
        "",
        f"Generated at: {dt.datetime.now().isoformat(timespec='seconds')}",
        "",
        "## Japan seed facilities",
        "",
        f"- Facilities/projects/regions: {len(facilities)}",
        f"- Rows with selected modelable capacity: {len(capacities)}",
        f"- Total selected seed capacity: {sum(capacities):,.1f} MW",
        f"- Median selected capacity: {statistics.median(capacities):,.1f} MW" if capacities else "- Median selected capacity: n/a",
        f"- AI-related rows (`yes` or `likely`): {ai_count}",
        f"- Rows with reported PUE: {pue_count}",
        "",
        "### Status counts",
        "",
    ]
    for stage, count in stage_counts.most_common():
        lines.append(f"- {stage}: {count}")
    lines.extend(["", "### Location precision counts", ""])
    for precision, count in location_precision_counts.most_common():
        lines.append(f"- {precision or 'unknown'}: {count}")
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Capacity values mix IT load, campus capacity, power receiving capacity, and undisclosed cloud-region records; check `capacity_basis` before comparing rows.",
            "- Facility-level environmental metrics are modeled from selected capacity, not directly reported.",
            "- Japan emissions and water factors are currently placeholders.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=False), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    with args.input.open(newline="", encoding="utf-8") as seed_file:
        facilities = [normalize_facility(record) for record in csv.DictReader(seed_file)]
    facilities = [facility for facility in facilities if facility.get("facility_id")]
    monthly_metrics = build_monthly_metrics(facilities)

    write_json(args.out / "facilities.json", facilities)
    write_json(args.out / "facility_month_metrics.json", monthly_metrics)
    write_json(args.out / "assumptions.json", ASSUMPTIONS)
    (args.out / "update_report.md").write_text(build_report(facilities), encoding="utf-8")

    print(f"Wrote {len(facilities)} Japan seed rows to {args.out / 'facilities.json'}")
    print(f"Wrote {len(monthly_metrics)} monthly metric rows to {args.out / 'facility_month_metrics.json'}")
    print(f"Wrote update report to {args.out / 'update_report.md'}")


if __name__ == "__main__":
    main()
