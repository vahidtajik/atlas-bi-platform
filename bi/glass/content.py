"""Visual types, dimensions, measures and ranking for each evidence panel."""
from catalog import *
def views(i):
    def table(cols,key,desc=True):return ('tableEx',cols,key,desc)
    def plot(dim,keys,bar=False):return ('clusteredBarChart' if bar else 'lineChart',[dim,*keys],keys[0] if bar else dim,bar)
    if i==0:return [plot(month,['Glass six Sales Focus','Glass six Profit Focus']),('donutChart',['Glass margin','Glass mix'],None,False)]
    if i==1:return [table([d,*focus[:2],'Profit Change'],'Profit Change',False) for d in fields[1:]]
    if i<10:
        _,_,_,dim,series,detail,rank=o.pages[i-2]
        return [plot(dim,series,dim!=month),table(detail,rank)]
    if i==10:return [('clusteredColumnChart',[month,'Glass gain','Glass loss'],month,False),plot(month,['Margin','Scenario Target'])]
    if i==11:return [table(columns,month)]
    if i==12:return [plot('Sales.PeriodName',['Actual sales','Forecast','Prior year baseline']),table(['Comparison.Method','Validation MAE','Test MAE','Test WAPE'],'Validation MAE',False),table(['Sales.PeriodName','Forecast'],'Sales.PeriodName')]
    if i==13:return [plot('Cohorts.Segment',['Annual sales'],True),plot('Pareto.Band',['Cumulative share']),table(['Cohorts.Segment','Buyers','Annual sales','Median days','Median invoices'],'Annual sales')]
    return [plot('Gaps.TestMonth',['Observed gap','Estimated gap']),table(['Gaps.TestMonth','Observed gap','Estimated gap'],'Gaps.TestMonth',False)]
