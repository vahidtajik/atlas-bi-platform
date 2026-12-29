-- Disposable Linux instance only. Two lines on invoice 1, plus an unconfirmed invoice.
CREATE DATABASE AtlasWWI;
GO
USE AtlasWWI;
GO
CREATE SCHEMA Sales;
GO
CREATE SCHEMA Application;
GO
CREATE SCHEMA Purchasing;
GO
CREATE SCHEMA Warehouse;
GO
SELECT * INTO Sales.Invoices FROM (VALUES
 (1,CAST('20160501' AS date),1,0,1,1,CAST('20160502' AS datetime)),
 (2,'20160503',1,0,1,2,NULL)) i(InvoiceID,InvoiceDate,CustomerID,IsCreditNote,SalespersonPersonID,OrderID,ConfirmedDeliveryTime);
SELECT * INTO Sales.InvoiceLines FROM (VALUES
 (1,1,1,1,110.00,10.00,20.00),(2,1,2,2,55,5,12),(3,2,1,1,110,10,20))
 l(InvoiceLineID,InvoiceID,StockItemID,Quantity,ExtendedPrice,TaxAmount,LineProfit);
SELECT 1 PersonID,'Seller' FullName INTO Application.People;
SELECT 1 OrderID,CAST('20160502' AS date) ExpectedDeliveryDate INTO Sales.Orders;
SELECT * INTO Warehouse.StockItems FROM (VALUES (1,'A',1),(2,'B',1)) s(StockItemID,StockItemName,SupplierID);
SELECT 1 SupplierID,'Source' SupplierName INTO Purchasing.Suppliers;
SELECT * INTO Warehouse.StockItemHoldings FROM (VALUES (1,2,2,10),(2,10,2,15)) h(StockItemID,QuantityOnHand,ReorderLevel,TargetStockLevel);
SELECT 1 CustomerID,'Buyer' CustomerName,1 CustomerCategoryID,1 DeliveryCityID INTO Sales.Customers;
SELECT 1 CustomerCategoryID,'Retail' CustomerCategoryName INTO Sales.CustomerCategories;
SELECT 1 CityID,1 StateProvinceID INTO Application.Cities;
SELECT 1 StateProvinceID,'State' StateProvinceName,'West' SalesTerritory INTO Application.StateProvinces;
