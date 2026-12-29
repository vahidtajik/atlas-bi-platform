"""Build the refreshable AtlasOps model using only the standard library."""
import json
from pathlib import Path
from metrics import measures, measure, pct

integer = '#,0'
metrics = measures + [
    measure('Buyers', 'DISTINCTCOUNT(Sales[CustomerKey])', integer),
    measure('Sales per buyer', 'DIVIDE([Net Sales],[Buyers])'),
    measure('Units', 'SUM(Sales[Quantity])', integer),
    measure('Profit per unit', 'DIVIDE([Gross Profit],[Units])'),
    measure('Stock', 'SUM(Product[OnHand])', integer),
    measure('Reorder', 'SUM(Product[ReorderPoint])', integer),
    measure('At risk', 'COUNTROWS(FILTER(Product,Product[OnHand]<=Product[ReorderPoint]))+0', integer),
    measure('Refill units', 'SUMX(FILTER(Product,Product[OnHand]<=Product[ReorderPoint]),MAX(0,Product[StockTarget]-Product[OnHand]))+0', integer),
    measure('On time', 'CALCULATE([Invoices],Sales[DeliveryName]="On time")', integer),
    measure('Late', 'CALCULATE([Invoices],Sales[DeliveryName]="Late")', integer),
    measure('Unknown', 'CALCULATE([Invoices],Sales[DeliveryName]="Unknown")', integer),
    measure('On time rate', 'DIVIDE([On time],[On time]+[Late])', pct),
    measure('Prior year', """VAR months=VALUES('Calendar'[MonthKey])
 RETURN SUMX(months,VAR m=FORMAT(EDATE(DATE(VALUE(LEFT('Calendar'[MonthKey],4)),VALUE(RIGHT('Calendar'[MonthKey],2)),1),-12),"yyyy-MM")
 RETURN CALCULATE([Net Sales],ALL('Calendar'),'Calendar'[MonthKey]=m))"""),
    measure('Comparable sales', """CALCULATE([Net Sales],KEEPFILTERS('Calendar'[YearKey]>2013))"""),
    measure('Growth YoY', 'IF([Prior year]>0,DIVIDE([Comparable sales],[Prior year])-1)', pct),
    measure('Plan +5%', '[Prior year]*1.05'),
    measure('Plan variance', 'IF(NOT ISBLANK([Prior year]),[Comparable sales]-[Plan +5%])'),
]
schema = {
    'Calendar': 'DateKey MonthKey YearKey',
    'Product': 'ProductKey ProductName SupplierName OnHand ReorderPoint StockTarget',
    'Customer': 'CustomerKey CustomerName CategoryName StateName TerritoryName',
    'Sales': 'InvoiceLineID InvoiceID DateKey ProductKey CustomerKey IsCreditNote Quantity NetSales GrossProfit SellerName DeliveryName',
    'Scenario': 'MonthKey Target',
}
types = dict(DateKey='dateTime', MonthKey='string', IsCreditNote='boolean',
             NetSales='decimal', GrossProfit='decimal', Target='double')
source = dict(type='provider', name='Warehouse', impersonationMode='impersonateServiceAccount',
              connectionString=r'Provider=MSOLEDBSQL;Data Source=.\SQL2022;Initial Catalog=AtlasOpsDW;Integrated Security=SSPI;Trust Server Certificate=True;')
model = dict(culture='en-US', dataSources=[source], tables=[], relationships=[],
             roles=[dict(name='Process AtlasOps', modelPermission='refresh',
                         members=[dict(memberName=r'NT SERVICE\SQLAgent$SQL2022')])])
for name, fields in schema.items():
    columns = [dict(name=c, sourceColumn=c, summarizeBy='none',
                    dataType=types.get(c,'string' if c.endswith('Name') else 'int64'))
               for c in fields.split()]
    query = 'SELECT '+','.join('['+c['name']+']' for c in columns)+' FROM dbo.['+name+']'
    partition = dict(name=name,mode='import',source=dict(type='query',query=query,dataSource='Warehouse'))
    table = dict(name=name,columns=columns,partitions=[partition])
    if name == 'Sales':
        table['measures'] = metrics
    elif name != 'Scenario':
        key = columns[0]['name']
        model['relationships'].append(dict(name=name+'Link',fromTable='Sales',fromColumn=key,toTable=name,toColumn=key))
    if name == 'Calendar':
        table['dataCategory']='Time'
        columns[0]['isKey']=True
    model['tables'].append(table)

if __name__ == '__main__':
    out = Path('bi/local')
    out.mkdir(exist_ok=True)
    db = dict(name='AtlasOps',compatibilityLevel=1500,model=model)
    (out/'ops.json').write_text(json.dumps(dict(create=dict(database=db)),indent=2))
