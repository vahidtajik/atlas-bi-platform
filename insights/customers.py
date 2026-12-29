"""Use invoice-level data. A gap means zero invoices in the following calendar month."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score,brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

features = ['recency','frequency','sales','recent','active_months','days_next']

def snapshot(df, month):
    stop = (month+1).start_time
    seen = df.loc[(df.date<stop) & (df.date>=(month-11).start_time)]
    rfm = seen.groupby('buyer').agg(last=('date','max'),frequency=('invoice','nunique'),
                                    sales=('sales','sum'))
    rfm['recency'] = (stop-pd.Timedelta(days=1)-rfm.pop('last')).dt.days
    rfm['recent'] = seen.loc[seen.date >= (month-2).start_time].groupby('buyer').size()
    rfm['recent'] = rfm.recent.fillna(0)
    rfm['active_months'] = seen.date.dt.to_period('M').groupby(seen.buyer).nunique()
    rfm['days_next'] = (month+1).days_in_month
    rfm['target_month'] = str(month+1)
    return rfm.reset_index()

def segments(frame):
    out = frame.copy()
    # Percentile ranks preserve tied values.
    for field, score in [('recency','R'),('frequency','F'),('sales','M')]:
        rank = out[field].rank(pct=True,ascending=score!='R')
        out[score] = np.ceil(rank*5).astype(int)
    out['segment'] = np.select([
        (out.R>=4)&(out.F>=4)&(out.M>=4),
        (out.R<=2)&(out.M>=4),
        out.R<=2,
        out.F>=4],['Champions','High value cooling','Cooling','Frequent'],default='Other active')
    return out

def evaluate(df):
    examples = []
    for m in pd.period_range('2013-12','2016-04',freq='M'):
        frame = snapshot(df,m)
        future = df.loc[(df.date>=(m+1).start_time)&(df.date<(m+2).start_time),'buyer']
        frame['gap'] = (~frame.buyer.isin(future)).astype(int)
        examples.append(frame)
    data = pd.concat(examples,ignore_index=True)
    train = data.loc[data.target_month<'2015-12']
    test = data.loc[data.target_month>='2015-12'].copy()
    def fit(sample):
        return make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)).fit(sample[features],sample.gap)
    model = fit(train)
    test['risk'] = model.predict_proba(test[features])[:,1]
    test['base'] = train.gap.mean()
    metrics = dict(train_rows=len(train),test_rows=len(test),observed=test.gap.mean(),
                   auc=roc_auc_score(test.gap,test.risk),brier=brier_score_loss(test.gap,test.risk),
                   base_brier=brier_score_loss(test.gap,test.base),base_rate=train.gap.mean())
    latest = segments(snapshot(df,pd.Period('2016-05','M')))
    latest['risk'] = fit(data).predict_proba(latest[features])[:,1]
    return latest,metrics,test.groupby('target_month').agg(actual=('gap','mean'),estimate=('risk','mean'))

def pareto(frame):
    sales = frame.sort_values(['sales','buyer'],ascending=[False,True]).sales.to_numpy()
    cumulative = np.cumsum(sales)/sales.sum()
    k = int(np.searchsorted(cumulative,.8))+1
    n = len(sales)
    bins = np.ceil(np.arange(1,n+1)*10/n).astype(int)
    deciles = pd.DataFrame({'decile':bins,'sales':sales,'cumulative':cumulative})
    return k,deciles.groupby('decile').agg(sales=('sales','sum'),share=('cumulative','last'))
