SELECT d.MonthKey,COUNT_BIG(*) AS N,SUM(f.NetSales) AS Sales,SUM(f.GrossProfit) AS Profit,
 COUNT(DISTINCT CASE WHEN IsCreditNote=0 THEN InvoiceID END) AS Invoices,
 SUM(CASE WHEN IsCreditNote=0 THEN NetSales END) AS Regular
FROM dbo.FactInvoiceLine f
JOIN dbo.DimDate d ON f.DateKey=d.DateKey
JOIN dbo.DimProduct p ON f.ProductKey=p.ProductKey
JOIN dbo.DimCustomer c ON f.CustomerKey=c.CustomerKey
GROUP BY d.MonthKey ORDER BY d.MonthKey
