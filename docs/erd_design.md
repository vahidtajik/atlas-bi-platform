# مدل ستاره‌ای اطلس

~~~mermaid
erDiagram
  DimDate ||--o{ FactInvoiceLine : billed
  DimProduct ||--o{ FactInvoiceLine : sold
  DimCustomer ||--o{ FactInvoiceLine : bought
  FactInvoiceLine {
    int InvoiceLineID PK
    int InvoiceID
    date DateKey FK
    int ProductKey FK
    int CustomerKey FK
    boolean IsCreditNote
    int Quantity
    decimal NetSales
    decimal GrossProfit
  }
  DimDate {
    date DateKey PK
    string MonthKey
  }
  DimProduct {
    int ProductKey PK
    string ProductName
  }
  DimCustomer {
    int CustomerKey PK
    string CustomerName
  }
~~~

هر ردیف جدول مرکزی یک قلم فاکتور است. کلید کالا همان StockItemID و کلید مشتری همان CustomerID در مبدأ است. جدول روزها از اولین تا آخرین روز بارگذاری پیوسته است. آخرین نام کالا و مشتری نگهداری می‌شود. سود از LineProfit و مبلغ بدون مالیات از تفاوت ExtendedPrice و TaxAmount می‌آید. مبلغ‌ها از نوع decimal(19,2) هستند.

جدول هدف فرضی به فاکتور وصل نیست. سنجه بر اساس آخرین ماه انتخابی، هدف کل شرکت را جداگانه می‌خواند. جدول‌های موقت بارگذاری و دفتر اجرای AtlasRun جزو مدل گزارش نیستند.

[ساخت و بارگذاری](../sql/01_star.sql) · [شناسنامه](data_source.md)
