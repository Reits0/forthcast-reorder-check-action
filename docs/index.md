# Forthcast Reorder Check Action

A lightweight open-source GitHub Action for checking Shopify SKU inventory CSV exports against reorder points, supplier lead times, and safety stock buffers.

## Links & Free Tools

- **Forthcast (Free Shopify Demand Forecasting):** [https://www.forthcast.io](https://www.forthcast.io)
- **Free Reorder Point Calculator:** [https://www.forthcast.io/tools/reorder-point-calculator](https://www.forthcast.io/tools/reorder-point-calculator)
- **Shopify Stocky Migration Checklist:** [https://www.forthcast.io/tools/stocky-migration-checklist](https://www.forthcast.io/tools/stocky-migration-checklist)
- **Source Code:** [https://github.com/Reits0/forthcast-reorder-check-action](https://github.com/Reits0/forthcast-reorder-check-action)

## Quick Start

Add this step to any GitHub Actions workflow to flag low-stock SKUs automatically:

```yaml
- name: Check SKU Reorder Points
  uses: Reits0/forthcast-reorder-check-action@v1.0.0
  with:
    csv_path: examples/sample_inventory.csv
    safety_days: '7'
```

## Formula Used

- `reorder_point = (daily_sales * lead_time_days) + (daily_sales * safety_days)`
- Any SKU with `on_hand + incoming <= reorder_point` is flagged for purchase order drafting.

For automated daily Shopify SKU forecasting and draft purchase orders (free for new Shopify installs with no SKU caps), visit [Forthcast](https://www.forthcast.io).
