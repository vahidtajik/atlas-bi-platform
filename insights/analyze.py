"""Run from the repository root after extract.py. Publish only aggregate results."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from customers import evaluate,pareto
from forecast import forecast,monthly

df = pd.read_csv('data/raw/invoices.csv',parse_dates=['date'])
if df.isna().any().any() or not df.invoice.is_unique or len(df)!=70510:
    raise ValueError('Invoice grain failed')
sales = monthly()
sums = df.groupby(df.date.dt.to_period('M')).sales.sum()
if not sums.index.equals(sales.index) or not np.allclose(sums,sales,atol=.005,rtol=0):
    raise ValueError('Monthly mismatch')
table,scores,winner = forecast(sales)
latest,metrics,gaps = evaluate(df)
k,deciles = pareto(latest)
latest.to_csv('data/raw/rfm.csv',index=False)
groups = latest.groupby('segment').agg(buyers=('buyer','size'),sales=('sales','sum'),
                                       days=('recency','median'),invoices=('frequency','median'),
                                       risk=('risk','mean')).sort_values('sales',ascending=False)
if groups.buyers.sum()!=663 or not np.isclose(groups.sales.sum(),sales.tail(12).sum(),atol=.005,rtol=0):
    raise ValueError('Segment reconciliation failed')
out = Path('artifacts/insights')
out.mkdir(exist_ok=True)
for name, frame in [('forecast',table.set_index('month')),('models',scores.rename_axis('model')),
                    ('segments',groups),('concentration',deciles),('inactivity',gaps)]:
    frame.to_csv(out/(name+'.csv'),float_format='%.6f',lineterminator='\n')
summary = dict(model=winner,customers_to_80=k,buyers=len(latest),**metrics)
(out/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
print(groups)
print(deciles.head(2))
