"""Read the owner-only development snapshot. Never commit customer rows."""
from pathlib import Path
import csv
import pyodbc

query = """
SELECT i.InvoiceID,CONVERT(char(10),i.InvoiceDate,23),v.CustomerID,i.NetSales
FROM dbo.Invoice i JOIN dbo.CustomerVersion v ON i.VersionKey=v.VersionKey
ORDER BY i.InvoiceDate,i.InvoiceID"""
out = Path("data/raw/invoices.csv")
out.parent.mkdir(parents=True,exist_ok=True)
with pyodbc.connect(r"DRIVER={ODBC Driver 17 for SQL Server};SERVER=.\SQL2022;DATABASE=AtlasInsights;Trusted_Connection=yes") as db:
    rows = db.cursor().execute(query).fetchall()
if len(rows) != 70510:
    raise ValueError("Full WWI snapshot required")
with out.open("w",newline="",encoding="utf8") as f:
    writer = csv.writer(f)
    writer.writerow(["invoice","date","buyer","sales"])
    writer.writerows(rows)
