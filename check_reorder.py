#!/usr/bin/env python3
"""Compute days of stock, reorder points, and recommended order quantities from an inventory CSV."""
import csv
import math
import os
import sys


def parse_float(val, default=0.0):
    try:
        s = str(val).strip()
        return float(s) if s != "" else default
    except ValueError:
        return default


def main() -> int:
    csv_path = os.environ.get("INPUT_CSV_PATH", "").strip()
    fail_on_risk = os.environ.get("INPUT_FAIL_ON_RISK", "false").strip().lower() == "true"
    default_safety = parse_float(os.environ.get("INPUT_DEFAULT_SAFETY_DAYS", "7"), 7.0)

    if not csv_path or not os.path.exists(csv_path):
        print(f"::error::Inventory CSV not found: {csv_path}")
        return 2

    rows_out = []
    at_risk = 0
    total_units = 0

    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sku = (row.get("sku") or row.get("SKU") or "").strip()
            if not sku:
                continue
            on_hand = parse_float(row.get("on_hand") or row.get("stock"), 0.0)
            daily_sales = parse_float(row.get("daily_sales") or row.get("velocity"), 0.0)
            lead_days = parse_float(row.get("lead_time_days") or row.get("lead_time"), 14.0)
            safety_days = parse_float(row.get("safety_days"), default_safety)
            moq = parse_float(row.get("moq"), 0.0)

            reorder_point = math.ceil(daily_sales * (lead_days + safety_days))
            days_cover = round(on_hand / daily_sales, 1) if daily_sales > 0 else 999.0
            needs_reorder = daily_sales > 0 and on_hand <= reorder_point

            order_qty = 0
            if needs_reorder:
                target_stock = math.ceil(daily_sales * (lead_days + safety_days + 30.0))
                raw_qty = max(0, target_stock - int(on_hand))
                order_qty = int(max(raw_qty, math.ceil(moq))) if raw_qty > 0 else 0
                at_risk += 1
                total_units += order_qty

            status = "REORDER" if needs_reorder else "OK"
            rows_out.append((sku, int(on_hand), daily_sales, days_cover, reorder_point, order_qty, status))

    md = [
        "## Inventory Reorder Point Report",
        "",
        f"Checked **{len(rows_out)}** SKUs. **{at_risk}** SKU(s) at or below reorder point (**{total_units}** recommended units).",
        "",
        "| SKU | On Hand | Daily Sales | Days Cover | Reorder Point | Order Qty | Status |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in rows_out:
        md.append(f"| `{r[0]}` | {r[1]} | {r[2]:.2f} | {r[3]} | {r[4]} | {r[5]} | **{r[6]}** |")
    md.append("")
    md.append("Interactive calculator & automated Shopify forecasting: [Forthcast Reorder Point Calculator](https://www.forthcast.io/tools/reorder-point-calculator)")
    report = "\n".join(md) + "\n"
    print(report)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(report)

    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a", encoding="utf-8") as of:
            of.write(f"at_risk_count={at_risk}\n")
            of.write(f"total_reorder_units={total_units}\n")

    if fail_on_risk and at_risk > 0:
        print(f"::warning::{at_risk} SKU(s) are at or below their reorder point.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
