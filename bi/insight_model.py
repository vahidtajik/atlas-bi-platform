"""Self-contained Tabular snapshot of published aggregate tables only."""
import csv
import json
from pathlib import Path
from metrics import measure, money, pct

root = Path('artifacts/insights')
results = json.loads((root/'results.json').read_text())
tables = []
metrics = []

def rows(filename):
    with (root/(filename+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def add(name, fields, records):
    columns = []
    mtypes = []
    for field,kind in fields:
        columns.append(dict(name=field,dataType=kind,sourceColumn=field,summarizeBy='none'))
        mtypes.append(field+' = '+('text' if kind=='string' else 'nullable number'))
    data = ','.join('{'+','.join(json.dumps(v) for v in row)+'}' for row in records)
    expression = '#table(type table ['+', '.join(mtypes)+'],{'+data+'})'
    part = dict(name=name,mode='import',source=dict(type='m',expression=expression))
    tables.append(dict(name=name,columns=columns,partitions=[part]))

def add_metric(name,expression,fmt=money):
    metrics.append(measure(name,expression,fmt))

forecast = rows('forecast')
add('Sales',[('PeriodName','string'),('Observed','double'),('Predicted','double'),('Seasonal','double')],
    [[r['month'],float(r['actual']) if r['actual'] else None,float(r['estimate']),float(r['Last year'])]
     for r in forecast if r['split']!='Validation'])
add('Comparison',[('Method','string'),('ValidationError','double'),('TestError','double'),('WeightedError','double')],
    [[r['model'],float(r['validation_mae']),float(r['test_mae']),float(r['test_wape'])] for r in rows('models')])
add('Cohorts',[('Segment','string'),('Customers','int64'),('Amount','double'),('MedianDays','double'),('MedianOrders','double')],
    [[r['segment'],int(r['buyers']),float(r['sales']),float(r['days']),float(r['invoices'])] for r in rows('segments')])
add('Pareto',[('Band','string'),('Cumulative','double')],
    [[str(r['decile']).zfill(2),float(r['share'])] for r in rows('concentration')])
add('Gaps',[('TestMonth','string'),('ObservedRate','double'),('EstimatedRate','double')],
    [[r['target_month'],float(r['actual']),float(r['estimate'])] for r in rows('inactivity')])
for label,col in [('Actual sales','Observed'),('Forecast','Predicted'),('Prior year baseline','Seasonal')]:
    add_metric(label,'SUM(Sales['+col+'])')
add_metric('June forecast','CALCULATE([Forecast],Sales[PeriodName]="2016-06")')
for label,col in [('Validation MAE','ValidationError'),('Test MAE','TestError'),('Test WAPE','WeightedError')]:
    add_metric(label,'SELECTEDVALUE(Comparison['+col+'])',pct if col=='WeightedError' else money)
add_metric('Buyers','SUM(Cohorts[Customers])','#,0')
add_metric('Annual sales','SUM(Cohorts[Amount])')
add_metric('Median days','SELECTEDVALUE(Cohorts[MedianDays])','0.0')
add_metric('Median invoices','SELECTEDVALUE(Cohorts[MedianOrders])','0.0')
add_metric('Cumulative share','MAX(Pareto[Cumulative])',pct)
add_metric('Observed gap','SELECTEDVALUE(Gaps[ObservedRate])',pct)
add_metric('Estimated gap','SELECTEDVALUE(Gaps[EstimatedRate])',pct)
for label,key,fmt in [('Buyers to 80%','customers_to_80','0'),('Gap rate','observed',pct),
                      ('ROC AUC','auc','0.000'),('Brier score','brier','0.00000'),('Constant Brier','base_brier','0.00000')]:
    add_metric(label,str(results[key]),fmt)
tables[0]['measures']=metrics
model = dict(culture='en-US',tables=tables)
definition = dict(name='AtlasInsights',compatibilityLevel=1500,model=model)
if __name__=='__main__':
    out = Path('bi/local')
    out.mkdir(exist_ok=True)
    (out/'insights.json').write_text(json.dumps({'create':{'database':definition}},indent=2))
