USE AtlasOpsDW;
SET NOCOUNT ON;
DECLARE @n int=(SELECT COUNT(*) FROM dbo.Sales), @sum decimal(19,2)=(SELECT SUM(NetSales) FROM dbo.Sales);
EXEC dbo.RefreshOps;
IF @n<>(SELECT COUNT(*) FROM dbo.Sales) OR @sum<>(SELECT SUM(NetSales) FROM dbo.Sales)
 THROW 51020,'Repeat load mismatch',1;
BEGIN TRY
 EXEC dbo.RefreshOps @probe=1;
 THROW 51021,'Probe did not fail',1;
END TRY
BEGIN CATCH
 IF ERROR_NUMBER()<>51004 THROW;
END CATCH;
IF @n<>(SELECT COUNT(*) FROM dbo.Sales) OR @sum<>(SELECT SUM(NetSales) FROM dbo.Sales)
 THROW 51022,'Rollback failed',1;
SELECT COUNT(*) Lines,COUNT(DISTINCT InvoiceID) Invoices,SUM(NetSales) NetSales,SUM(GrossProfit) Profit FROM dbo.Sales;
