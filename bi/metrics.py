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
