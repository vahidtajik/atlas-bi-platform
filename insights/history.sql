-- Isolated, full rebuild of the WWI invoice snapshot. Run as the database owner.
USE master;
IF DB_ID('AtlasInsights') IS NULL EXEC('CREATE DATABASE AtlasInsights');
GO
USE AtlasInsights;
GO
SET XACT_ABORT ON;
IF OBJECT_ID('dbo.CustomerVersion') IS NULL
BEGIN
 IF EXISTS(SELECT 1 FROM sys.tables WHERE is_ms_shipped=0) THROW 51120,'Destination occupied',1;
 BEGIN TRAN;
 CREATE TABLE dbo.CustomerVersion(
  VersionKey int PRIMARY KEY, CustomerID int NOT NULL,
  ValidFrom datetime2(7) NOT NULL, ValidTo datetime2(7) NOT NULL,
  CustomerName nvarchar(200) NOT NULL, CategoryID int NOT NULL, DeliveryCityID int NOT NULL,
  CreditLimit decimal(19,2) NULL, PaymentDays int NOT NULL,
  UNIQUE(CustomerID,ValidFrom), CHECK(ValidFrom<ValidTo));
 CREATE TABLE dbo.Invoice(
  InvoiceID int PRIMARY KEY, InvoiceDate date NOT NULL,
  VersionKey int NOT NULL REFERENCES dbo.CustomerVersion, Territory nvarchar(100) NOT NULL,
  NetSales decimal(19,2) NOT NULL, Profit decimal(19,2) NOT NULL);
 CREATE TABLE dbo.ScopeMap(PrincipalName sysname PRIMARY KEY, Territory nvarchar(100) NOT NULL);
 COMMIT;
END;
GO
IF OBJECT_ID('dbo.VisibleTerritory') IS NULL
 EXEC('CREATE FUNCTION dbo.VisibleTerritory(@territory nvarchar(100))
 RETURNS TABLE WITH SCHEMABINDING AS RETURN
 SELECT 1 AS permitted WHERE USER_NAME()=N''dbo'' OR EXISTS
 (SELECT 1 FROM dbo.ScopeMap WHERE PrincipalName=USER_NAME() AND Territory=@territory)');
GO
IF NOT EXISTS(SELECT 1 FROM sys.security_policies WHERE name='InvoicePolicy')
 EXEC('CREATE SECURITY POLICY dbo.InvoicePolicy ADD FILTER PREDICATE dbo.VisibleTerritory(Territory)
 ON dbo.Invoice WITH (STATE=ON)');
GO
IF USER_NAME()<>'dbo' THROW 51121,'Rebuild requires dbo context',1;
IF NOT EXISTS(SELECT 1 FROM sys.security_policies WHERE name='InvoicePolicy' AND is_enabled=1)
 THROW 51122,'Missing policy',1;
IF EXISTS(SELECT 1 FROM AtlasWWI.Sales.Invoices WHERE IsCreditNote=1)
 THROW 51123,'Review credits before comparing regular sales',1;
-- Aggregate the larger source before locking the snapshot tables.
SELECT InvoiceID,SUM(ExtendedPrice-TaxAmount) NetSales,SUM(LineProfit) Profit
INTO #InvoiceTotals FROM AtlasWWI.Sales.InvoiceLines
GROUP BY InvoiceID OPTION(MAXDOP 1, MAX_GRANT_PERCENT=0.1, ORDER GROUP);
BEGIN TRAN;
DELETE dbo.Invoice;
DELETE dbo.CustomerVersion;
INSERT dbo.CustomerVersion
SELECT ROW_NUMBER() OVER(ORDER BY CustomerID,ValidFrom),CustomerID,ValidFrom,ValidTo,
 CustomerName,CustomerCategoryID,DeliveryCityID,CreditLimit,PaymentDays
FROM AtlasWWI.Sales.Customers FOR SYSTEM_TIME ALL;
IF EXISTS(SELECT 1 FROM dbo.CustomerVersion a JOIN dbo.CustomerVersion b
 ON a.CustomerID=b.CustomerID AND a.ValidFrom<b.ValidFrom AND a.ValidTo>b.ValidFrom)
 THROW 51124,'Overlapping versions',1;
INSERT dbo.Invoice
SELECT i.InvoiceID,i.InvoiceDate,v.VersionKey,s.SalesTerritory,t.NetSales,t.Profit
FROM AtlasWWI.Sales.Invoices i
JOIN #InvoiceTotals t ON i.InvoiceID=t.InvoiceID
JOIN dbo.CustomerVersion v ON v.CustomerID=i.CustomerID
 AND i.InvoiceDate>=v.ValidFrom AND i.InvoiceDate<v.ValidTo
JOIN AtlasWWI.Application.Cities c ON c.CityID=v.DeliveryCityID
JOIN AtlasWWI.Application.StateProvinces s ON s.StateProvinceID=c.StateProvinceID
OPTION(MAXDOP 1, MAX_GRANT_PERCENT=0.1);
IF @@ROWCOUNT<>(SELECT COUNT(*) FROM AtlasWWI.Sales.Invoices)
 THROW 51125,'Invoice loss',1;
IF (SELECT SUM(NetSales) FROM dbo.Invoice)<>172261341.20
 OR (SELECT SUM(Profit) FROM dbo.Invoice)<>85729180.90
 THROW 51126,'Frozen WWI total changed',1;
COMMIT;
DROP TABLE #InvoiceTotals;
SELECT COUNT(*) AS Invoices, SUM(CASE WHEN ValidTo<'99991231' THEN 1 ELSE 0 END) HistoricalMatches
FROM dbo.Invoice i JOIN dbo.CustomerVersion v ON v.VersionKey=i.VersionKey;
SELECT COUNT(*) AS CreditNotes,COUNT(NULLIF(TRIM(CreditNoteReason),'')) AS WithReason
FROM AtlasWWI.Sales.Invoices WHERE IsCreditNote=1;
