# Atlas BI | Wholesale profitability

[فارسی](README.fa.md) · [Management brief](artifacts/Atlas.pdf) · [Customer report](artifacts/Customers.pdf) · [Build guide](docs/build.md) · [Evidence](docs/project_log.md)

**What drove the May 2016 profit increase, and which products need attention?** This portfolio project uses Microsoft's Wide World Importers sample. It covers 228,265 invoice lines, 70,510 invoices and 41 months. Figures are in source currency excluding tax.

![May 2016 management dashboard](artifacts/page-1.png)

## From growth to a decision

May sales rose 8.92% and gross profit grew 9.73% compared with April. The 92 additional invoices and a 3.78% increase in average invoice value both contributed to sales growth.

Gross profit changed by **+216,722.70**. Gains of 399,746.60 offset declines of 183,023.90 on 87 products. Investigate unit volume and availability for product 73 before discounting. For product 215, validate whether the demand increase is repeatable before raising inventory. Invoice data alone cannot establish cause.

![Product contributions](artifacts/page-2.png)

[Live Power BI and SSRS setup](docs/live.md) · [Local customer report](http://localhost:8091/Reports/report/Atlas/Customers)

## Architecture

~~~mermaid
flowchart LR
  A[WWI OLTP] --> B[SSIS Execute SQL Task]
  B --> C[Transactional stage and SQL star]
  C --> D[Versioned build of snapshot model]
  D --> E[SSAS Tabular]
  E --> J[Power BI Live EN and FA]
  D --> F[Power BI Import EN and FA]
  G[Scenario CSV and M] --> D
  C --> H[SSRS customer report]
  C --> K[Offline ReportViewer]
  A --> I[pandas checks]
  E --> I
  C --> I
~~~

Each invoice line carries signed net sales and source line profit. The three dimensions filter sales in one direction. We use products because 133 products have multiple group memberships. A direct group join would duplicate facts. See the [schema](sql/01_star.sql), [DAX](bi/measures.dax), [KPI contract](docs/bi-001/kpi-dictionary.md) and [monthly controls](artifacts/months.csv).

The two screenshots above are renders of the management PDF. The interactive Desktop project is generated locally from [these definitions](bi/report.py). The original [Persian sandbox](prototypes/Atlas-BI-01.html) is a separate fictional exercise.

## Operating limits

The sample is frozen through May 2016. Import reports and the SSAS model share the same build inputs. Neither reads new source rows on its own. Both live reports query AtlasProfit directly. SSRS serves the parameterized customer report on localhost. Both services require the local Windows environment. The 25% margin benchmark is hypothetical for April and May only. No credit notes occur in this release. Their behavior is covered by synthetic tests only.
