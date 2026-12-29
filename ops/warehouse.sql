USE master;
IF DB_ID('AtlasOpsDW') IS NULL EXEC('CREATE DATABASE AtlasOpsDW');
GO
USE AtlasOpsDW;
GO
SET XACT_ABORT ON;
IF OBJECT_ID('dbo.OpsRuns') IS NULL
BEGIN
 IF EXISTS(SELECT 1 FROM sys.tables WHERE is_ms_shipped=0) THROW 51000,'Destination occupied',1;
 BEGIN TRAN;
 CREATE TABLE dbo.OpsRuns(RunID int IDENTITY PRIMARY KEY, FinishedUTC datetime2 DEFAULT SYSUTCDATETIME(), Lines int);
 CREATE TABLE dbo.Calendar(DateKey date PRIMARY KEY, MonthKey char(7) NOT NULL, YearKey int NOT NULL);
 CREATE TABLE dbo.Product(ProductKey int PRIMARY KEY, ProductName nvarchar(200) NOT NULL,
 SupplierName nvarchar(200) NOT NULL, OnHand int NOT NULL, ReorderPoint int NOT NULL, StockTarget int NOT NULL);
 CREATE TABLE dbo.Customer(CustomerKey int PRIMARY KEY, CustomerName nvarchar(200) NOT NULL,
 CategoryName nvarchar(100) NOT NULL, StateName nvarchar(100) NOT NULL, TerritoryName nvarchar(100) NOT NULL);
 CREATE TABLE dbo.Sales(InvoiceLineID int PRIMARY KEY, InvoiceID int NOT NULL,
 DateKey date NOT NULL REFERENCES dbo.Calendar, ProductKey int NOT NULL REFERENCES dbo.Product,
 CustomerKey int NOT NULL REFERENCES dbo.Customer, IsCreditNote bit NOT NULL, Quantity int NOT NULL,
 NetSales decimal(19,2) NOT NULL, GrossProfit decimal(19,2) NOT NULL,
 SellerName nvarchar(100) NOT NULL, DeliveryName varchar(12) NOT NULL);
 CREATE TABLE dbo.Scenario(MonthKey char(7) PRIMARY KEY, Target decimal(9,6) NOT NULL);
 INSERT dbo.Scenario VALUES ('2016-04',0.25),('2016-05',0.25);
 COMMIT;
END;
GO
CREATE OR ALTER PROCEDURE dbo.RefreshOps @probe bit=0 AS
BEGIN
 SET NOCOUNT ON;
 IF @@TRANCOUNT<>0 THROW 51007,'Run outside an existing transaction',1;
 BEGIN TRY
 SET XACT_ABORT ON;
 BEGIN TRAN;
 DECLARE @lock int,@lines int,@first date,@last date;
 EXEC @lock=sys.sp_getapplock @Resource='RefreshOps',@LockMode='Exclusive',@LockTimeout=10000;
 IF @lock<0 THROW 51001,'Load busy',1;
 SELECT l.InvoiceLineID,i.InvoiceID,i.InvoiceDate DateKey,l.StockItemID ProductKey,i.CustomerID CustomerKey,
 i.IsCreditNote,l.Quantity,l.ExtendedPrice-l.TaxAmount NetSales,l.LineProfit GrossProfit,p.FullName SellerName,
 CASE WHEN i.ConfirmedDeliveryTime IS NULL OR o.ExpectedDeliveryDate IS NULL THEN 'Unknown'
 WHEN CONVERT(date,i.ConfirmedDeliveryTime)<=o.ExpectedDeliveryDate THEN 'On time' ELSE 'Late' END DeliveryName
 INTO #stage FROM AtlasWWI.Sales.InvoiceLines l
 JOIN AtlasWWI.Sales.Invoices i ON i.InvoiceID=l.InvoiceID
 JOIN AtlasWWI.Application.People p ON p.PersonID=i.SalespersonPersonID
 LEFT JOIN AtlasWWI.Sales.Orders o ON o.OrderID=i.OrderID;
 SET @lines=@@ROWCOUNT;
 IF @lines=0 OR @lines<>(SELECT COUNT(*) FROM AtlasWWI.Sales.InvoiceLines)
 THROW 51002,'Incomplete source',1;
 IF EXISTS(SELECT 1 FROM #stage WHERE IsCreditNote=1)
 THROW 51003,'Review credit allocation before loading this edition',1;
 SELECT @first=MIN(DateKey),@last=MAX(DateKey) FROM #stage;
 DELETE dbo.Sales;
 DELETE dbo.Calendar;
 DELETE dbo.Product;
 DELETE dbo.Customer;
 IF @probe=1 THROW 51004,'Rollback probe',1;
 ;WITH days AS (SELECT @first d UNION ALL SELECT DATEADD(day,1,d) FROM days WHERE d<@last)
 INSERT dbo.Calendar SELECT d,CONVERT(char(7),d,126),YEAR(d) FROM days OPTION(MAXRECURSION 0);
 INSERT dbo.Product
 SELECT s.StockItemID,s.StockItemName,v.SupplierName,h.QuantityOnHand,h.ReorderLevel,h.TargetStockLevel
 FROM AtlasWWI.Warehouse.StockItems s
 JOIN AtlasWWI.Purchasing.Suppliers v ON v.SupplierID=s.SupplierID
 JOIN AtlasWWI.Warehouse.StockItemHoldings h ON h.StockItemID=s.StockItemID;
 IF @@ROWCOUNT<>(SELECT COUNT(*) FROM AtlasWWI.Warehouse.StockItems) THROW 51005,'Missing stock',1;
 INSERT dbo.Customer
 SELECT c.CustomerID,c.CustomerName,k.CustomerCategoryName,s.StateProvinceName,s.SalesTerritory
 FROM AtlasWWI.Sales.Customers c
 JOIN AtlasWWI.Sales.CustomerCategories k ON k.CustomerCategoryID=c.CustomerCategoryID
 JOIN AtlasWWI.Application.Cities t ON t.CityID=c.DeliveryCityID
 JOIN AtlasWWI.Application.StateProvinces s ON s.StateProvinceID=t.StateProvinceID;
 INSERT dbo.Sales SELECT * FROM #stage;
 INSERT dbo.OpsRuns(Lines) VALUES(@lines);
 COMMIT;
 END TRY
 BEGIN CATCH
  IF XACT_STATE()<>0 ROLLBACK;
  THROW;
 END CATCH;
END;
GO
EXEC dbo.RefreshOps;
GO
