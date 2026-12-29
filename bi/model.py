"""Build a local Tabular snapshot without granting the SSAS service database access."""
import sys,json,zlib,base64
from pathlib import Path
sys.path.insert(0,'checks')
from verify import db
b=Path('bi')
out=b/'local'
out.mkdir(exist_ok=True)
model=dict(culture='en-US',tables=[],relationships=[])
money='#,0.00;(#,0.00);0.00'
pct='0.00%;(0.00%);0.00%'
def measure(name,expression,fmt=money):
    return dict(name=name,expression=expression,formatString=fmt)
measures=[
 measure('Net Sales','SUM(Sales[NetSales])'),
 measure('Gross Profit','SUM(Sales[GrossProfit])'),
 measure('Margin','IF([Net Sales]>0,DIVIDE([Gross Profit],[Net Sales]))',pct),
 measure('Invoices','CALCULATE(DISTINCTCOUNT(Sales[InvoiceID]),Sales[IsCreditNote]=FALSE())+0','#,0'),
 measure('Mean Invoice','DIVIDE(CALCULATE([Net Sales],Sales[IsCreditNote]=FALSE()),[Invoices])'),
 measure('Period End',"EOMONTH(MAX('Calendar'[DateKey]),0)",'yyyy-MM'),
 measure('Sales Focus',"VAR d=[Period End] RETURN CALCULATE([Net Sales],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=d))"),
 measure('Profit Focus',"VAR d=[Period End] RETURN CALCULATE([Gross Profit],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=d))"),
 measure('Margin Focus','IF([Sales Focus]>0,DIVIDE([Profit Focus],[Sales Focus]))',pct),
 measure('Prior Sales',"VAR d=EOMONTH([Period End],-1) RETURN CALCULATE([Net Sales],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=d))"),
 measure('Sales MoM','IF([Prior Sales]>0,DIVIDE([Sales Focus]-[Prior Sales],[Prior Sales]))',pct),
 measure('Profit Change',"""VAR d=EOMONTH([Period End],-1)
 VAR oldProfit=CALCULATE([Gross Profit],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=d))
 RETURN IF(d>=MINX(ALL('Calendar'),'Calendar'[DateKey]),[Profit Focus]-oldProfit)"""),
 measure('Scenario Target',"""VAR m=FORMAT([Period End],"yyyy-MM")
 RETURN IF(NOT ISCROSSFILTERED(Product[ProductKey]) && NOT ISCROSSFILTERED(Customer[CustomerKey]),LOOKUPVALUE(Scenario[Target],Scenario[MonthKey],m))""",pct),
 measure('Gap pp','IF(NOT ISBLANK([Scenario Target]) && [Sales Focus]>0,100*([Margin Focus]-[Scenario Target]))','0.00'),
 measure('Period', 'FORMAT([Period End],"mmm yyyy")','General')]
types={'DateKey':'dateTime','NetSales':'decimal','GrossProfit':'decimal','Target':'double','IsCreditNote':'boolean'}
def table(name,cols,m):
    columns=[]
    for col in cols:
        kind=types.get(col,'string' if col.endswith('Name') or col=='MonthKey' else 'int64')
        columns.append(dict(name=col,dataType=kind,sourceColumn=col,summarizeBy='none'))
    t=dict(name=name,columns=columns,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=m))])
    if name=='Sales': t['measures']=measures
    if name=='Calendar':
        t['dataCategory']='Time'
        columns[0]['isKey']=True
    model['tables'].append(t)
for name,source,key in [('Calendar','DimDate','DateKey'),('Product','DimProduct','ProductKey'),('Customer','DimCustomer','CustomerKey'),('Sales','FactInvoiceLine',None)]:
    cursor=db.cursor().execute('SELECT * FROM dbo.'+source+' ORDER BY 1')
    cols=[x[0] for x in cursor.description]
    blocks=[]
    while rows:=cursor.fetchmany(2500):
        payload=json.dumps([list(r) for r in rows],default=str,separators=(',',':')).encode()
        blocks.append('"'+base64.b64encode(zlib.compress(payload)[2:-4]).decode()+'"')
    pairs=[]
    for col in cols:
        typ={'dateTime':'type datetime','decimal':'Currency.Type','boolean':'type logical'}.get(types.get(col),'type text' if col.endswith('Name') or col=='MonthKey' else 'Int64.Type')
        pairs.append('{"'+col+'",'+typ+'}')
    m='let chunks={'+','.join(blocks)+'}, rows=List.Combine(List.Transform(chunks, each Json.Document(Binary.Decompress(Binary.FromText(_,BinaryEncoding.Base64),Compression.Deflate)))), t=Table.FromRows(rows,{'+','.join(map(json.dumps,cols))+'}) in Table.TransformColumnTypes(t,{'+','.join(pairs)+'},"en-US")'
    table(name,cols,m)
    if key:model['relationships'].append(dict(name=name+'Link',fromTable='Sales',fromColumn=key,toTable=name,toColumn=key))
table('Scenario',['MonthKey','Target'],'let fn='+ (b/'targets.pq').read_text()+' in fn(Binary.FromText("'+base64.b64encode((b/'targets.csv').read_bytes()).decode()+'",BinaryEncoding.Base64))')
definition=dict(name='AtlasProfit',compatibilityLevel=1500,model=model)
(out/'deploy.json').write_text(json.dumps({'create':{'database':definition}}))
(b/'measures.dax').write_text('\n\n'.join("MEASURE 'Sales'["+x['name']+'] = '+x['expression'] for x in measures)+'\n')
