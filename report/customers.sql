SELECT c.CustomerKey,c.CustomerName,SUM(f.NetSales) Sales,SUM(f.GrossProfit) Profit,
 COUNT(DISTINCT CASE WHEN f.IsCreditNote=0 THEN f.InvoiceID END) Invoices
FROM dbo.FactInvoiceLine f JOIN dbo.DimCustomer c ON c.CustomerKey=f.CustomerKey
WHERE f.DateKey>=@Start AND f.DateKey<@Stop AND (@Customer=0 OR f.CustomerKey=@Customer)
GROUP BY c.CustomerKey,c.CustomerName ORDER BY Sales DESC,c.CustomerKey
