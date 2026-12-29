# Local reproduction

Run from the repository root on Windows. The reference environment used SQL Server 2022 Enterprise 16.0.4335.5 and Tabular on the local SQL2022 instance, Windows integrated authentication, ODBC Driver 17, MSOLEDBSQL, SSIS runtime 16, SSMS 20 client libraries, Power BI Desktop, Python 3.11 for SQL checks, Python 3.12 for PDF, Node 24 and PowerShell. Use a licensed development environment. The scripts do not install database services.

## 1. Restore once

Use a fresh development instance. Names AtlasWWI, AtlasSalesDW and AtlasProfit are reserved for this project. Check that they are unused. Create a local folder data/raw. Download [WWI Full v1.0](https://github.com/microsoft/sql-server-samples/releases/download/wide-world-importers-v1.0/WideWorldImporters-Full.bak) to a directory readable by SQL Server and set the Backup environment variable to its absolute path. Verify the SHA256 in [provenance](data_source.md). The restore refuses an existing source. Do not run these commands against unrelated databases.

~~~powershell
New-Item -ItemType Directory -Force data/raw
sqlcmd -S .\SQL2022 -E -b -i sql/00_restore.sql
sqlcmd -S .\SQL2022 -E -b -i sql/01_star.sql
~~~

## 2. Load, test and reconcile

Run etl/build.ps1 in Windows PowerShell 5.1 with the SSIS assemblies. This generates a machine-local package. Execute the following commands, stopping at any failure.

~~~powershell
& 'C:\Program Files\Microsoft SQL Server\160\DTS\Binn\DTExec.exe' /F "$pwd\etl\Atlas.dtsx" /Rep E
sqlcmd -S .\SQL2022 -E -b -i sql/02_test.sql
python -m pip install -r requirements.txt
python checks/verify.py
node --test tests/bi-001.test.cjs tests/prototype.test.cjs
~~~

The package executes dbo.LoadAtlas. For SQL-only execution run EXEC dbo.LoadAtlas in AtlasSalesDW. It replaces the half-open date interval in a transaction, updates names using type 1 dimensions and logs failures. The full window is 2013-01-01 through 2016-06-01 exclusive. For a correction spanning two periods, reload both periods. An empty source window fails deliberately. Run the fault test only in the exercise database with no competing writers.

## 3. Models and dashboards

~~~powershell
python bi/model.py
python bi/report.py
python bi/report.py --fa
~~~

The model builder serializes a point-in-time extract as local compressed M chunks. Keep bi/local private. The CSV scenario is unpivoted inside M and checked for duplicate months. In Windows PowerShell 5.1 run bi/deploy.ps1 once on a fresh SSAS instance, then checks/dax.ps1. Run `python checks/compare.py`. The create command does not overwrite an existing model. For the same snapshot run the checks without redeploying. When regenerating for different data use a new isolated environment and revalidate the fixed sample assumptions.

Open the PBIP under bi/local/EN or FA, select Refresh now and save. This refresh reads the embedded snapshot. Regenerate the build from SQL for a different snapshot. The PBIP generator writes files in place. Start with a clean output directory and preserve any manual Desktop edits. Cached models, source rows and server-specific package files stay out of version control.

## 4. Offline and paginated reports

~~~powershell
python report/brief.py
pdftoppm -scale-to 860 -png artifacts/Atlas.pdf artifacts/page
python report/rdl.py
curl.exe -fsSL https://api.nuget.org/v3-flatcontainer/microsoft.sqlserver.types/14.0.1016.290/microsoft.sqlserver.types.14.0.1016.290.nupkg -o data/raw/types.zip
Expand-Archive data/raw/types.zip data/raw/types
./report/render.ps1
Copy-Item data/raw/Customers.pdf artifacts/Customers.pdf
./report/render.ps1 -Start 2016-05-01 -Stop 2016-06-01 -Customer 1
~~~

The fixed May brief includes editorial text and must be revised when the sample changes. The paginated report uses SSMS ReportViewer and the .NET Framework C# compiler. Customer 0 selects everyone. The exclusive stop date avoids ambiguous month ends. The second render goes to data/raw and should show sales of 2,200 and profit of 1,070. To deploy to a report server later, configure its data source and verify the same parameters and totals there.
