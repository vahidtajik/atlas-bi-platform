from pathlib import Path
import pandas as pd
import pyodbc


db=pyodbc.connect(r'DRIVER={ODBC Driver 17 for SQL Server};SERVER=.\SQL2022;DATABASE=AtlasSalesDW;Trusted_Connection=yes',autocommit=True)
def read(sql):
    c=db.cursor().execute(sql)
    return pd.DataFrame.from_records(c.fetchall(),columns=[x[0] for x in c.description])

if __name__=='__main__':
    raw=read("""SELECT l.InvoiceLineID id,l.InvoiceID bill,i.InvoiceDate dt,i.IsCreditNote credit,
    l.Quantity qty,l.UnitPrice price,l.LineProfit profit,l.StockItemID product,i.CustomerID customer
    FROM AtlasWWI.Sales.InvoiceLines l LEFT JOIN AtlasWWI.Sales.Invoices i ON l.InvoiceID=i.InvoiceID""")
    assert raw.id.is_unique and not raw.isna().any().any()
    raw['sales']=raw.qty*raw.price
    raw['month']=raw.dt.astype(str).str[:7]
    assert not raw.credit.any(), 'Revalidate credit conventions for changed source'
    ref=read(Path('sql/reference.sql').read_text()).set_index('MonthKey')
    assert set(raw.month)==set(ref.index) and len(ref)==41
    for m,g in raw.groupby('month'):
        assert tuple(ref.loc[m])==(len(g),g.sales.sum(),g.profit.sum(),g.bill.nunique(),g.sales.sum()),m
    print(len(raw),raw.bill.nunique(),raw.dt.min(),raw.dt.max(),len(ref),'months match')
    print(ref.tail(2),raw.groupby('bill').sales.sum().head(2))
    print(raw.loc[raw.bill==raw.bill.min(),['id','qty','price','sales']])
    print(read("SELECT count(*) n FROM AtlasWWI.Sales.Invoices WHERE IsCreditNote=1"))
    print(read("SELECT COUNT(*) n FROM (SELECT StockItemID FROM AtlasWWI.Warehouse.StockItemStockGroups GROUP BY StockItemID HAVING COUNT(*)>1) t"))
    ref.to_csv('artifacts/months.csv')
    for key in ['product','customer']:
        v=read(f"""SELECT {key}Key id,{key}Name label FROM Dim{key}""").set_index('id')
        diff=raw[raw.month.isin(['2016-04','2016-05'])].groupby([key,'month']).profit.sum().unstack(fill_value=0)
        diff['delta']=diff['2016-05']-diff['2016-04']
        assert diff.delta.sum()==ref.Profit.iloc[-1]-ref.Profit.iloc[-2]
        out=diff.join(v).sort_values('delta')
        print(out.iloc[[0,-1]].to_string(),(out.delta<0).sum(),out.delta[out.delta<0].sum())
        out.to_csv('data/raw/'+key+'.csv')
    print(read("select CustomerKey,sum(NetSales) sales,sum(GrossProfit) profit from FactInvoiceLine where CustomerKey=1 and DateKey>='20160501' group by CustomerKey"))
