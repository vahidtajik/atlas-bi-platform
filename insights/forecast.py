"""One-month-ahead forecasts with expanding history and separate model selection."""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def design(index):
    counts = []
    for m in index:
        days = pd.date_range(m.start_time,m.end_time)
        counts.append([sum(days.dayofweek==d) for d in range(7)])
    angle = 2*np.pi*index.month.to_numpy()/12
    return np.column_stack([np.arange(len(index)), np.sin(angle), np.cos(angle),counts])

def candidates(history):
    if len(history)<12 or history.isna().any():
        raise ValueError('Require 12 consecutive months')
    periods = pd.period_range(history.index[0],periods=len(history)+1,freq='M')
    if not periods[:-1].equals(history.index):
        raise ValueError('Gap in calendar')
    x = design(periods)
    reg = make_pipeline(StandardScaler(), Ridge(alpha=10))
    reg.fit(x[:-1],history.to_numpy())
    return {'Last month':history.iloc[-1], 'Last year':history.iloc[-12],
            'Three month mean':history.tail(3).mean(),
            'Calendar ridge':reg.predict(x[-1:])[0]}

def forecast(sales):
    if len(sales)!=41 or str(sales.index[-1])!='2016-05':
        raise ValueError('Expected the published sample')
    rows = []
    for i in range(len(sales)-12,len(sales)+1):
        history = sales.iloc[:i]
        rows.append(dict(month=str(history.index[-1]+1),actual=sales.get(history.index[-1]+1,np.nan),
                         **candidates(history)))
    table = pd.DataFrame(rows)
    names = list(table.columns[2:])
    errors = table[names].sub(table.actual,axis=0).abs()
    validation = errors.iloc[:6].mean()
    winner = validation.idxmin()
    test = errors.iloc[6:12]
    summary = pd.DataFrame({'validation_mae':validation,'test_mae':test.mean(),
                            'test_wape':test.sum()/table.actual.iloc[6:12].sum()})
    table['estimate'] = table[winner]
    table['split'] = ['Validation']*6+['Test']*6+['Future']
    return table,summary,winner

def monthly():
    frame = pd.read_csv('artifacts/months.csv')
    return pd.Series(frame.Sales.to_numpy(),index=pd.PeriodIndex(frame.MonthKey,freq='M'))

if __name__=='__main__':
    data,scores,choice = forecast(monthly())
    print(scores,choice,data.estimate.iloc[-1])
