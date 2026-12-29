# Atlas BI | Wholesale profitability

[فارسی](README.fa.md) · [Management brief](artifacts/Atlas.pdf) · [Customer report](artifacts/Customers.pdf) · [Report guide](docs/operations.md) · [Checks](https://github.com/vahidtajik/atlas-bi-platform/actions)

**What drove the May 2016 profit increase, and which products need attention?** Atlas follows 228,265 invoice lines across 70,510 invoices in Microsoft's Wide World Importers sample. Amounts exclude tax and use the source currency.

![Power BI sales performance from December 2015 through May 2016](artifacts/power-bi-canvas.jpg)

[Full Power BI Desktop screenshot](artifacts/power-bi-desktop.jpg) · The page is filtered to the final six months. Cards show May 2016. The table total covers the selected period.

## What changed in May?

Gross profit rose **216,722.70 (+9.73%)** from April. Sales rose 8.92%, with 92 more invoices and a 3.78% increase in average invoice value.

Product-level gains of 399,746.60 offset declines of 183,023.90 across 87 products. Check unit volume and availability for product 73 before discounting. For product 215, verify whether demand is repeatable before raising inventory. Invoice data alone cannot establish cause.

Across the full sample, 93.65% of classified invoices arrived on time. Another 84 have unknown status. Products 86 and 184 are 79 units short of their combined stock targets. Check open purchase orders before replenishing.

## Planning and customer activity

[Forecast and customer brief](artifacts/insights/Atlas-Insights.pdf) · [Methods and reproducible results](docs/insights.md)

A calendar-based Ridge model achieved **4.26% WAPE** across six one-month forecasts, compared with 5.34% for the same month last year. It projects June 2016 sales of 4.98 million. June actuals are unavailable.

It took **472 of 663 buyers** to reach 80% of annual sales. A logistic model ranked next-month inactivity poorly (ROC AUC 0.542). Review normal ordering cycles before targeting customers.

## How the reports connect

~~~mermaid
flowchart LR
  S[Wide World Importers] --> O[AtlasOpsDW]
  A[SQL Server Agent] -->|1. RefreshOps| O
  A -->|2. Process| T[SSAS AtlasOps]
  O --> T
  T --> P[Power BI Live · 10 pages · EN / FA]
  S --> H[Invoice snapshot and customer history]
  H --> Y[Python and scikit-learn]
  Y --> Z[SSAS aggregate snapshot]
  Z --> Q[Power BI Live · 3 pages · EN / FA]
  S --> I[SSIS · LoadAtlas]
  I --> W[AtlasSalesDW]
  W --> R[SSRS customer report]
  W --> B[Snapshot build]
  B --> L[SSAS AtlasProfit]
  L --> V[Power BI Live · 2 pages]
  B --> M[Power BI Import]
~~~

The [ten-page report](docs/operations.md) covers sales, customers, suppliers, salespeople, geography, planning, inventory and delivery. On a running Windows host, SQL Server Agent schedules the [warehouse load](ops/warehouse.sql) and SSAS processing at 18:30 local time. Power BI queries the processed model live.

The [customer report and two-page dashboard](docs/live.md) use the [SSIS warehouse](sql/01_star.sql). The dashboard snapshot requires a separate rebuild. [Build instructions](docs/build.md) and [report definitions](bi/report.py) explain the local dependencies.

## Why the totals hold

- **Grain.** One sales row represents one invoice line. Because 133 products belong to multiple stock groups, a direct join repeats lines. In this sample it inflates sales from 172,261,341.20 to 275,964,455.10. The report groups sales by product.
- **Recovery.** [LoadAtlas](sql/01_star.sql) replaces a date window inside a transaction. The [rollback test](sql/02_test.sql) injects a failure after deletion to check that the original rows survive.
- **Profit change.** The [DAX measure](bi/measures.dax) compares the latest selected month with the prior calendar month while retaining customer and product filters.
- **Validation.** [Monthly controls](artifacts/months.csv) cover 41 months. [GitHub Actions](.github/workflows/atlas.yml) checks report bindings and runs an isolated SQL Server Linux test with synthetic rows.

The [sample](docs/data_source.md) ends in May 2016. Stock reflects a single snapshot. The 25% margin benchmark for April and May and the 5% growth plan are illustrative. No credit notes occur in the sample.

[KPI definitions](docs/bi-001/kpi-dictionary.md) · [Rights notice](LICENSE)
