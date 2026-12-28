# Atlas BI | Wholesale sales and profitability

[راهنمای فارسی](README.fa.md) · [Six-day plan](docs/sprint.md) · [Project log](docs/project_log.md)

**Decision to support** — Sales grew, but gross profit fell. Which product groups explain the change, and what should the sales manager investigate first?

**Current release · interactive prototype only.** The example uses synthetic numbers. The warehouse, Microsoft BI reports and automated data pipeline are planned. No database or commercial license is required to explore the prototype.

## Run the demo

Download or clone this folder, then open [Atlas-BI-01.html](prototypes/Atlas-BI-01.html) locally in a browser. GitHub displays the source file. Choose سود ناخالص (gross profit), then هدایا (gifts) in the product filter. Return to همهٔ گروه‌ها to see the total. The demo UI is in Persian.

## Sample results

Amounts in thousands of USD, two fictional months.

| Metric | Month 1 | Month 2 | Change |
|---|---:|---:|---:|
| Net sales | 100 | 120 | +20% |
| Gross profit | 25 | 21 | −16% |
| Gross margin | 25% | 17.5% | −7.5 percentage points |

Gifts contributed −8 to the profit change, packaging +4 and office supplies 0. Check active buyers and units per buyer in gifts before changing prices. The example alone cannot identify the cause of the drop.

## Target architecture

~~~mermaid
flowchart LR
  A[WideWorldImporters OLTP] --> B[SSIS staging]
  B --> C[SQL Server star schema]
  C --> D[SSAS Tabular and DAX]
  D --> E[Power BI live report]
  C --> F[SSRS paginated report]
  C --> G[Python checks]
  H[Training targets CSV] --> I[Power Query M import exercise]
~~~

## Data model and design decisions

[Proposed ERD and grain](docs/erd_design.md) · [Data provenance](docs/data_source.md)

Use one fact row per invoice line. Count invoices separately from lines. Calculate margin from summed amounts so that filtering and totals stay consistent. Verify credit signs against source records before choosing a transformation.

## Quality and reproducibility

With Node.js 20+ installed, run `node --test tests/prototype.test.cjs` from the repository root. Tests exercise the offline demo calculations with a simulated page. The future warehouse must pass duplicate, missing-key, rerun and reconciliation checks. See [acceptance criteria](docs/quality.md).

## Project structure

- [prototypes/](prototypes/) — offline interactive example
- [docs/](docs/) — design, KPI worksheet, test plan and delivery log
- [tests/](tests/) — local regression checks

## Limitations and next steps

The demo contains two fictional periods and cannot support forecasting or customer retention analysis. The next milestone is a validated KPI contract and an environment inventory. A data-backed release will include setup instructions, report screenshots and SQL comparisons when verified.
