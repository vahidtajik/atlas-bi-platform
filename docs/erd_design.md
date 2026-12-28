# طرح اولیهٔ مدل ستاره‌ای

~~~mermaid
erDiagram
  DimDate ||--o{ FactInvoiceLine : billed
  DimProduct ||--o{ FactInvoiceLine : sold
  DimCustomer ||--o{ FactInvoiceLine : bought
  FactInvoiceLine {
    int InvoiceLineID PK
    int InvoiceID
    int DateKey FK
    int ProductKey FK
    int CustomerKey FK
    boolean IsCreditNote
    decimal NetSales
    decimal GrossProfit
  }
  DimDate {
    int DateKey PK
    date CalendarDate
  }
  DimProduct {
    int ProductKey PK
    int StockItemID
    string ProductName
  }
  DimCustomer {
    int CustomerKey PK
    int CustomerID
    string CustomerName
  }
~~~

هر ردیف جدول مرکزی یک ردیف فاکتور در یک مبدأ است. یکتایی InvoiceLineID فرضیه‌ای برای آزمون در BI-003 است. InvoiceID می‌تواند تکرار شود. تاریخ مبنا تاریخ فاکتور است. برای نسخهٔ اول مشخصات ابعاد با آخرین مقدار به‌روزرسانی می‌شود و تاریخچهٔ تغییر نام نگه داشته نمی‌شود.

مبلغ بدون مالیات و سود خط را با نمونهٔ مبدأ تطبیق بده. اگر اعتبار قبلاً منفی است، دوباره در منفی یک ضرب نکن. سود، فروش و بهای تمام‌شده را با دقت اعشاری ثابت نگه دار. درصد حاشیه در زمان گزارش محاسبه می‌شود. هدف ماهانه را به تک‌تک اقلام فاکتور وصل نکن.
