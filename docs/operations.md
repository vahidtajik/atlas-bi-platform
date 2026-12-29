# AtlasOps | Sales, stock and delivery

[English overview](../README.md) · [فارسی](../README.fa.md) · [CI runs](https://github.com/vahidtajik/atlas-bi-platform/actions)

## What would we act on?

The frozen WWI sample spans January 2013 through May 2016. Southeast generated the most sales (38,265,165.75) and 18,994,984.65 in gross profit. Check whether service delays cluster there before changing dispatch capacity. A high absolute count of late invoices can reflect higher sales volume.

| Delivery against expected date | Distinct invoices |
|---|---:|
| On time | 65,956 |
| Late | 4,470 |
| Unknown | 84 |
| Total | 70,510 |

On-time delivery is **93.65%** of the 70,426 classified invoices. The calculation uses the confirmed calendar date and the expected order delivery date. An invoice with multiple lines counts once. Review unknown dates separately.

| Product ID | On hand | Reorder point | Target | Units to target |
|---|---:|---:|---:|---:|
| 86 | 3 | 5 | 20 | 17 |
| 184 | 38 | 50 | 100 | 62 |

Review open purchase orders before ordering those 79 units. Stock is a single snapshot. There is no history of stockouts or inbound supply in the model.

## Report navigation

| Page | Question and scope |
|---|---|
| 01 Performance | How did the latest selected month compare with the prior month? The 25% margin benchmark applies to April and May 2016 at company level. |
| 02 Profit drivers | Which customers and products lost the most profit versus the previous month? |
| 03 Customers | What did each active buyer spend, by customer category? |
| 04 Products | Which suppliers contribute the most profit? Unit profit divides total profit by total quantity. |
| 05 Sales team | How do invoiced sales, margin and buyer counts differ by salesperson? |
| 06 Geography | Which delivery territories and states contribute sales? Customer geography reflects the current master record. |
| 07 Scenario | What if sales targets were 105% of the same months a year earlier? This is a hypothetical plan. |
| 08 Inventory | Which items are at or below reorder level? This page is independent of invoice dates. |
| 09 Delivery | What share of classified invoices arrived on time, grouped by invoice month? |
| 10 Year over year | How do selected months from 2014 onward compare with the same months one year earlier? |

Filters are local to each page. Pages 03–10 aggregate their selection. The two comparison pages exclude 2013 from the current side of year-over-year calculations because the sample has no 2012. The overall comparable sales increase is 6.96%. Ordinary sales and margin retain the entire selection. The model assumes the published WWI date range, a complete calendar and no credit notes. Loading stops if credits appear. Distinct buyer and invoice counts must be recalculated at each level.

## Rebuild on Windows

Use the [base prerequisites and WWI restore](build.md). Only the source database AtlasWWI is required from the first edition. Use the named SQL2022 database, Agent and SSAS Tabular instances on one development host with the default virtual accounts and MSOLEDBSQL. Review the [five SELECT grants](../ops/access.sql) and [Agent job](../ops/agent.sql) before running as an authorized administrator. The job owner needs source access. The Agent role can process AtlasOps. Use Windows PowerShell 5.1 from the repository root, stopping if any step fails.

~~~powershell
sqlcmd -S .\SQL2022 -E -b -i ops/warehouse.sql
sqlcmd -S .\SQL2022 -E -b -i ops/test.sql
sqlcmd -S .\SQL2022 -E -b -i ops/access.sql
python bi/ops_model.py
.\ops\deploy.ps1
.\ops\verify.ps1
python bi/report.py --ops
python bi/report.py --ops --fa
~~~

Open `bi/local/EN-Ops/Atlas-EN-Ops.pbip` or `bi/local/FA-Ops/Atlas-FA-Ops.pbip` in Power BI Desktop. Both query AtlasOps live. SSAS imports from AtlasOpsDW. The older AtlasProfit snapshot remains separate.

With SQL Server Agent running, install once with `sqlcmd -S .\SQL2022 -E -b -i ops/agent.sql`. This starts a run immediately and schedules daily execution at 18:30 host time. Check both steps in Agent history. The host and services must be running. Startup settings are unchanged. Disable the AtlasOps daily refresh job in SSMS to pause the schedule.

The first step reloads the small sample in one transaction. A failed load rolls back and stops processing. If the second step fails, the warehouse may be newer than SSAS. Correct the cause and rerun the job. The model and job installers refuse to replace existing objects. [Verification](../ops/verify.ps1) compares all 41 months with committed controls, tests 29 year-over-year periods and reconciles five breakdowns.

## Linux and CI

Run `python3 tests/ops.py` for offline bilingual layout and model checks. Docker can run the same checks with no database or network access at runtime.

~~~sh
docker build -f ops/Dockerfile -t atlas-ops-check .
docker run --rm --network none atlas-ops-check
~~~

The [workflow](../.github/workflows/atlas.yml) runs Node and report tests plus an isolated SQL Server 2022 Developer container on Linux x86-64. The SQL test uses a three-line fixture, repeat load and forced failure. It publishes no ports. A local WWI backup is optional. Run these commands only if you accept the Microsoft SQL Server Developer terms for test use.

~~~sh
python3 ops/lab.py --accept-eula
python3 ops/lab.py --accept-eula --wwi data/raw/WWI.bak
~~~

The Windows SSAS, Agent and Desktop checks require a local installation. No private backups, credentials or Desktop caches are shipped to GitHub.
