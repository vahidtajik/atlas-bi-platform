# Planning and customer analysis

[Two-page brief](../artifacts/insights/Atlas-Insights.pdf) · [Aggregate data](../artifacts/insights) · [Power BI definitions](../bi/insight_pages.py)

## What can management use?

- **Sales planning.** The one-month estimate for June 2016 is 4,975,593.05 in source currency excluding tax. The source ends on May 31, so June accuracy cannot be measured. Use the result as a planning scenario. Six test months give limited evidence about performance across seasons.
- **Retention.** In the twelve months ending May 2016, 472 of 663 buyers accounted for 80% of 53,945,520.55 in sales. The top 132 buyers contributed 27.58%. Review ordering cycles across the wider base. The model gave little evidence for prioritizing individual calls.
- **Returns.** WWI has zero credit notes and zero recorded credit reasons in this sample. The [source check](../insights/history.sql) stops a rebuild if credits appear. A credit can be a financial adjustment. A return rate requires item-level return events, quantities and reason codes linked to original sales.

## Forecast evaluation

[Forecast code](../insights/forecast.py) · [Scores](../artifacts/insights/models.csv) · [Monthly predictions](../artifacts/insights/forecast.csv)

For each month, fit on all earlier months and predict one step ahead. The first training window covers January 2013 through May 2015. The next six months, June through November 2015, select a method by lowest mean absolute error (MAE). Lock that choice and test from December 2015 through May 2016. Refit each month as actuals arrive. The three baselines use last month, the same month last year and the latest three-month mean.

Ridge regression uses a trend, annual sine and cosine, and the number of each weekday in the forecast month. Each fit standardizes on training data only. The regularization coefficient is fixed at 10. MAE averages absolute errors. WAPE divides their sum by total actual sales across the six test months.

| Method | Validation MAE | Test MAE | Test WAPE |
|---|---:|---:|---:|
| Calendar ridge | 210,309 | 192,542 | 4.26% |
| Same month last year | 278,189 | 241,093 | 5.34% |
| Three-month mean | 319,619 | 262,712 | 5.82% |
| Previous month | 531,713 | 325,215 | 7.20% |

## Buyer activity

[Customer code](../insights/customers.py) · [RFM segments](../artifacts/insights/segments.csv) · [Concentration](../artifacts/insights/concentration.csv)

At each month-end include customers with an invoice during the trailing twelve calendar months. R is days since last purchase, F counts distinct invoices, and M is total net sales. Rank each measure into five bands using average percentile ranks for ties, with 5 being best. Segments apply in order.

| Group | Rule | Buyers at May 2016 |
|---|---|---:|
| Champions | All scores at least 4 | 99 |
| High value cooling | R at most 2 and M at least 4 | 86 |
| Cooling | Remaining R at most 2 | 178 |
| Frequent | Remaining F at least 4 | 74 |
| Other active | All remaining buyers | 226 |

Cooling describes relative recency. A longer gap can reflect a normal ordering cycle. The Pareto curve ranks individual buyers by descending sales, using buyer ID to break ties. The 80% crossing uses individual ranks. The chart shows grouped deciles.

**Next-month inactivity** means zero invoices in the following calendar month. It does not prove permanent churn. A standardized logistic regression uses the three raw RFM measures, recent three-month invoice count, number of active months and days in the upcoming month. Training covers 14,700 buyer-months with target months January 2014 through November 2015. A fixed model scores 3,952 buyer-months for December 2015 through May 2016. Existing customers can reappear across months. A separate refit through May produces the exploratory June group probabilities in the segment file.

The observed holdout gap rate was 6.83%. ROC AUC of 0.542 indicates weak ranking. The Brier score, the mean squared probability error, was 0.06355 versus 0.06367 using a constant training rate. Avoid automated targeting. The published [monthly comparison](../artifacts/insights/inactivity.csv) contains only group rates.

## Historical attribution and access

The [warehouse](../insights/history.sql) rebuilds a type 2 customer dimension from the SQL Server temporal table. Its 713 versions represent 663 customers. The invoice key is unique. Invoice date at midnight must lie within the half-open interval from ValidFrom inclusive to ValidTo exclusive. 1,868 of 70,510 invoices matched an older customer version. The version keys are local to each full rebuild. City and state names and territory mapping use current reference data.

A SQL Server row-level security policy filters the new invoice table by database principal and territory. The [test](../insights/access_test.sql) uses two temporary users without logins. The Southeast user saw 15,552 invoices and zero outside that territory. An unmapped user saw none. Test users and grants roll back. The owner sees all rows for reconciliation. This policy applies only to the SQL invoice table. SSAS serves a separate company-wide aggregate snapshot. Power BI does not inherit the SQL policy.

## Reproduction

Run from the repository root. Python 3.11 is used for analysis. GitHub Actions uses synthetic invoices and published aggregates. Source extraction and SQL policy tests require local SQL Server and the [WWI restore](build.md).

~~~powershell
python -m pip install -r insights/requirements.txt
python tests/insights.py
python tests/ops.py
~~~

To rebuild from source, use an authorized development account with dbo access on the dedicated AtlasInsights database, Windows authentication and ODBC Driver 17. The SQL script replaces only the two snapshot tables in this database on rerun. Stop on any error.

~~~powershell
python -m pip install pyodbc==5.0.1 reportlab==4.4.10
sqlcmd -S .\SQL2022 -E -b -i insights/history.sql,insights/access_test.sql
python insights/extract.py
python insights/analyze.py
python insights/brief.py
~~~

Only aggregate CSV and JSON files are required for the Power BI build below. Deploy once to a fresh AtlasInsights catalog using Windows PowerShell 5.1 and the [SSAS prerequisites](live.md). The create script refuses to overwrite an existing model. The scheduled AtlasOps job is independent. A changed snapshot requires a separate model rebuild and validation.

~~~powershell
python bi/insight_model.py
.\insights\deploy.ps1
.\insights\verify.ps1
python bi/report.py --insights
python bi/report.py --insights --fa
~~~

Open `bi/local/EN-Insights/Atlas-EN-Insights.pbip` or `bi/local/FA-Insights/Atlas-FA-Insights.pbip`. The two editions share a model. The Persian edition translates titles and field captions while source segment and method names stay in English. The model contains five independent aggregate tables. Selecting a group does not recompute the full-company Pareto curve or the model evaluation.
