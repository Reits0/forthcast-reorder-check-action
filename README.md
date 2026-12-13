# Forthcast Shopify Reorder Point Checker

A lightweight, zero-dependency GitHub Action that checks an inventory CSV export for stockout risk, calculates days of cover, reorder points, and suggested purchase-order quantities, and writes a Markdown report to the GitHub Actions Job Summary.

Built by [Forthcast](https://www.forthcast.io), the Shopify inventory forecasting and purchase-order planning app (free for new Shopify installs on the [Shopify App Store](https://apps.shopify.com/forthcast)).

## Formulas Used

- **Days of cover:** `on_hand / daily_sales`
- **Reorder point:** `ceil(daily_sales * (lead_time_days + safety_days))`
- **Suggested order quantity:** `max(ceil(daily_sales * (lead_time_days + safety_days + 30)) - on_hand, moq)` when `on_hand <= reorder_point`

For an interactive browser version, see the [Forthcast Reorder Point Calculator](https://www.forthcast.io/tools/reorder-point-calculator) or [Safety Stock Calculator](https://www.forthcast.io/tools/safety-stock-calculator).

## Usage

```yaml
name: Daily Stockout Check
on:
  schedule:
    - cron: '0 8 * * *'
  workflow_dispatch:

jobs:
  reorder-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: Reits0/forthcast-reorder-check-action@v1.0.0
        with:
          csv-path: examples/sample_inventory.csv
          fail-on-stockout-risk: 'false'
          default-safety-days: '7'
```

## CSV Columns

| Column | Required | Description |
|---|---|---|
| `sku` | Yes | Product SKU identifier |
| `on_hand` | Yes | Current sellable units |
| `daily_sales` | Yes | Average units sold per day |
| `lead_time_days` | No (default `14`) | Supplier lead time in days |
| `safety_days` | No (default `7`) | Buffer days of stock |
| `moq` | No (default `0`) | Supplier minimum order quantity |

## License

MIT
