USE AtlasSalesDW;
SET NOCOUNT ON;
SELECT * INTO #before FROM dbo.FactInvoiceLine;
BEGIN TRY
 EXEC dbo.LoadAtlas '20160501','20160601',1;
 THROW 51100,'Expected failure missing',1;
END TRY
BEGIN CATCH
 IF ERROR_NUMBER()<>51006 THROW;
END CATCH;
IF EXISTS(SELECT * FROM #before EXCEPT SELECT * FROM dbo.FactInvoiceLine) OR EXISTS(SELECT * FROM dbo.FactInvoiceLine EXCEPT SELECT * FROM #before) THROW 51101,'Rollback changed rows',1;
EXEC dbo.LoadAtlas '20160501','20160601';
EXEC dbo.LoadAtlas '20160501','20160601';
IF EXISTS(SELECT * FROM #before EXCEPT SELECT * FROM dbo.FactInvoiceLine) OR EXISTS(SELECT * FROM dbo.FactInvoiceLine EXCEPT SELECT * FROM #before) THROW 51102,'Repeat changed rows',1;
-- Simulate stale warehouse data within an isolated transaction.
BEGIN TRY
 BEGIN TRAN;
 UPDATE dbo.FactInvoiceLine SET NetSales=NetSales+1 WHERE InvoiceLineID=(SELECT MIN(InvoiceLineID) FROM #before WHERE DateKey='20160502');
 IF @@ROWCOUNT<>1 THROW 51103,'Missing probe row',1;
 EXEC dbo.LoadAtlas '20160501','20160601';
 IF EXISTS(SELECT * FROM #before EXCEPT SELECT * FROM dbo.FactInvoiceLine) THROW 51104,'Correction failed',1;
 ROLLBACK;
END TRY
BEGIN CATCH
 IF XACT_STATE()<>0 ROLLBACK;
 THROW;
END CATCH;
SELECT TOP 4 RunID,StartDate,EndExclusive,Status,Loaded,Detail FROM dbo.AtlasRun ORDER BY RunID DESC;
PRINT 'Rollback, repeat, boundary and repair passed';
