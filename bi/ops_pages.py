"""Layout contracts shared by both AtlasOps report editions."""
month = 'Calendar.MonthKey'
customer, category = 'Customer.CustomerName', 'Customer.CategoryName'
state, region = 'Customer.StateName', 'Customer.TerritoryName'
product, supplier = 'Product.ProductName', 'Product.SupplierName'
seller = 'Sales.SellerName'
sales, profit = 'Net Sales', 'Gross Profit'
results = [sales, profit, 'Margin', 'Invoices']
pages = [
    ('Customers by segment', [month,category,customer], ['Buyers','Sales per buyer','Invoices','Mean Invoice'],
     category,[sales,profit],[customer,*results,'Mean Invoice'],sales),
    ('Products by supplier', [month,supplier,product], ['Units',sales,profit,'Profit per unit'],
     supplier,[profit],[product,'Units',sales,profit,'Margin','Profit per unit'],profit),
    ('Sales team', [month,seller,region], results,
     seller,[sales,profit],[seller,*results,'Buyers','Mean Invoice'],profit),
    ('Delivery geography', [month,region,state], ['Buyers',sales,profit,'Margin'],
     region,[sales,profit],[state,*results,'Buyers'],sales),
    ('Scenario • prior year +5%', [month,region,supplier], ['Comparable sales','Plan +5%','Plan variance','Growth YoY'],
     month,['Comparable sales','Plan +5%'],[month,'Comparable sales','Prior year','Plan +5%','Plan variance','Growth YoY'],month),
    ('Inventory • refill by supplier', [supplier,product,'Product.ProductKey'], ['Stock','Reorder','At risk','Refill units'],
     supplier,['Refill units'],[product,'Stock','Reorder','At risk','Refill units'],'Refill units'),
    ('Delivery by invoice month', [month,region,customer], ['On time','Late','Unknown','On time rate'],
     month,['On time rate'],[state,'Invoices','On time','Late','Unknown','On time rate'],'Late'),
    ('Year over year • from 2014', [month,category,supplier], ['Comparable sales','Prior year','Growth YoY','Margin'],
     month,['Comparable sales','Prior year'],[month,sales,'Prior year','Growth YoY',profit,'Margin'],month),
]
translations = {
    'Customers by segment':'مشتریان به تفکیک گروه', 'Products by supplier':'کالاها به تفکیک تأمین‌کننده',
    'Sales team':'عملکرد فروشندگان', 'Delivery geography':'فروش به تفکیک منطقه تحویل',
    'Scenario • prior year +5%':'سناریوی فرضی رشد ۵ درصدی', 'Inventory • refill by supplier':'تأمین کسری موجودی به تفکیک تأمین‌کننده',
    'Delivery by invoice month':'تحویل به‌موقع بر اساس ماه فاکتور','Year over year • from 2014':'مقایسه سالانه از ۲۰۱۴',
    'Selected period':'جزئیات دوره انتخابی','Stock snapshot':'آخرین موجودی ثبت‌شده، مستقل از تاریخ فروش',
    'Buyers':'مشتریان فعال','Sales per buyer':'فروش به ازای مشتری','Units':'تعداد فروش','Profit per unit':'سود هر واحد',
    'Stock':'موجودی','Reorder':'نقطه سفارش','At risk':'کالاهای نیازمند سفارش','Refill units':'تعداد تا سطح هدف',
    'On time':'به‌موقع','Late':'با تأخیر','Unknown':'نامشخص','On time rate':'نرخ تحویل به‌موقع',
    'Prior year':'دوره مشابه سال قبل','Comparable sales':'فروش از ۲۰۱۴','Growth YoY':'رشد سالانه',
    'Plan +5%':'برنامه فرضی ۵٪ رشد','Plan variance':'انحراف از برنامه','SupplierName':'تأمین‌کننده',
    'StateName':'ایالت','TerritoryName':'منطقه','SellerName':'فروشنده','ProductKey':'کد کالا','CategoryName':'گروه مشتری',
}
