USE master;
IF DB_ID('AtlasSalesDW') IS NULL EXEC('CREATE DATABASE AtlasSalesDW');
GO
USE AtlasSalesDW;
GO
IF OBJECT_ID('dbo.AtlasRun') IS NULL
BEGIN
 IF EXISTS(SELECT 1 FROM sys.tables WHERE is_ms_shipped=0) THROW 51001,'Nonempty destination',1;
 BEGIN TRAN;
 CREATE TABLE dbo.DimDate(DateKey date PRIMARY KEY, MonthKey char(7) NOT NULL);
 CREATE TABLE dbo.DimProduct(ProductKey int PRIMARY KEY,ProductName nvarchar(200) NOT NULL);
 CREATE TABLE dbo.DimCustomer(CustomerKey int PRIMARY KEY,CustomerName nvarchar(200) NOT NULL);
 CREATE TABLE dbo.FactInvoiceLine(
 InvoiceLineID int PRIMARY KEY,InvoiceID int NOT NULL,
 DateKey date NOT NULL REFERENCES dbo.DimDate,
 ProductKey int NOT NULL REFERENCES dbo.DimProduct,
 CustomerKey int NOT NULL REFERENCES dbo.DimCustomer,
 IsCreditNote bit NOT NULL, Quantity int NOT NULL, NetSales decimal(19,2) NOT NULL, GrossProfit decimal(19,2) NOT NULL);
 CREATE INDEX IX_FactDate ON dbo.FactInvoiceLine(DateKey);
 CREATE TABLE dbo.AtlasRun(RunID int IDENTITY PRIMARY KEY,StartDate date,EndExclusive date,
 StartedUTC datetime2 DEFAULT SYSUTCDATETIME(),FinishedUTC datetime2, Loaded int,Status varchar(12),Detail nvarchar(2000));
 COMMIT;
END;
GO
CREATE OR ALTER PROCEDURE dbo.LoadAtlas @start date='20130101', @stop date='20160601', @testFailure bit=0 AS
BEGIN
 SET NOCOUNT ON;
 SET XACT_ABORT ON;
 IF @start IS NULL OR @stop IS NULL OR @stop<=@start THROW 51002,'Invalid date window',1;
 INSERT dbo.AtlasRun(StartDate,EndExclusive,Status) VALUES(@start,@stop,'running');
 DECLARE @id int=SCOPE_IDENTITY(), @lock int,@n int;
 BEGIN TRY
 BEGIN TRAN;
 EXEC @lock=sys.sp_getapplock @Resource='AtlasLoad',@LockMode='Exclusive',@LockTimeout=10000;
 IF @lock<0 THROW 51003,'Load busy',1;
 SELECT l.InvoiceLineID,i.InvoiceID,i.InvoiceDate DateKey,l.StockItemID ProductKey,i.CustomerID CustomerKey,
 i.IsCreditNote,l.Quantity,l.ExtendedPrice-l.TaxAmount NetSales,l.LineProfit GrossProfit
 INTO #stage FROM AtlasWWI.Sales.InvoiceLines l JOIN AtlasWWI.Sales.Invoices i ON i.InvoiceID=l.InvoiceID
 WHERE i.InvoiceDate>=@start AND i.InvoiceDate<@stop;
 SET @n=@@ROWCOUNT;
 IF @n=0 THROW 51004,'Empty source window',1;
 IF EXISTS(SELECT 1 FROM #stage WHERE IsCreditNote=1 AND NetSales>0)
 THROW 51005,'Check credit sign before import',1;
 ;WITH days AS (SELECT @start d UNION ALL SELECT DATEADD(day,1,d) FROM days WHERE DATEADD(day,1,d)<@stop)
 INSERT dbo.DimDate SELECT d,CONVERT(char(7),d,126) FROM days WHERE NOT EXISTS(SELECT 1 FROM dbo.DimDate WHERE DateKey=d) OPTION(MAXRECURSION 0);
 UPDATE p SET ProductName=s.StockItemName FROM dbo.DimProduct p JOIN AtlasWWI.Warehouse.StockItems s ON s.StockItemID=p.ProductKey WHERE ProductName<>s.StockItemName COLLATE DATABASE_DEFAULT;
 INSERT dbo.DimProduct SELECT StockItemID,StockItemName FROM AtlasWWI.Warehouse.StockItems WHERE NOT EXISTS(SELECT 1 FROM dbo.DimProduct WHERE ProductKey=StockItemID);
 UPDATE c SET CustomerName=s.CustomerName FROM dbo.DimCustomer c JOIN AtlasWWI.Sales.Customers s ON s.CustomerID=c.CustomerKey WHERE c.CustomerName<>s.CustomerName COLLATE DATABASE_DEFAULT;
 INSERT dbo.DimCustomer SELECT CustomerID,CustomerName FROM AtlasWWI.Sales.Customers WHERE NOT EXISTS(SELECT 1 FROM dbo.DimCustomer WHERE CustomerKey=CustomerID);
 DELETE FROM dbo.FactInvoiceLine WHERE DateKey>=@start AND DateKey<@stop;
 IF @testFailure=1 THROW 51006,'Rollback probe',1;
 INSERT dbo.FactInvoiceLine SELECT * FROM #stage;
 IF @@ROWCOUNT<>@n THROW 51007,'Count mismatch',1;
 UPDATE dbo.AtlasRun SET Status='ok',FinishedUTC=SYSUTCDATETIME(),Loaded=@n WHERE RunID=@id;
 COMMIT;
 END TRY
 BEGIN CATCH
 IF XACT_STATE()<>0 ROLLBACK;
 UPDATE dbo.AtlasRun SET Status='failed',FinishedUTC=SYSUTCDATETIME(),Detail=ERROR_MESSAGE() WHERE RunID=@id;
 THROW;
 END CATCH;
END;
GO
