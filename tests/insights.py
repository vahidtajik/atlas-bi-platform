"""Offline checks on aggregates and synthetic invoices. No raw WWI data needed."""
import json
from pathlib import Path
import sys
import unittest
import pandas as pd
import numpy as np

sys.path.insert(0,'insights')
from forecast import forecast,monthly
from customers import snapshot,segments,pareto

class Tests(unittest.TestCase):
    def test_future_cannot_change_predictions(self):
        actual = monthly()
        history,metrics,model = forecast(actual)
        self.assertEqual(model,'Calendar ridge')
        self.assertAlmostEqual(metrics.loc[model,'test_wape'],.042642,places=5)
        self.assertTrue(pd.isna(history.iloc[-1].actual))
        for i in [0,3,5]:
            altered = actual.copy()
            altered.iloc[-6+i:] *= 10
            other,_,choice = forecast(altered)
            self.assertEqual(choice,model)
            np.testing.assert_allclose(history.estimate[:7+i],other.estimate[:7+i])
        stored = pd.read_csv('artifacts/insights/forecast.csv')
        np.testing.assert_allclose(history.estimate,stored.estimate,atol=.01,rtol=0)

    def test_cutoff_and_ties(self):
        df = pd.DataFrame(dict(buyer=[1,1,1,2],invoice=[1,2,3,4],sales=[30,50,1000,50],
                               date=pd.to_datetime(['2015-05-31','2016-05-31','2016-06-01','2016-05-31'])))
        current = segments(snapshot(df,pd.Period('2016-05')))
        self.assertEqual(current.sales.tolist(),[50,50])
        self.assertEqual(current.recency.tolist(),[0,0])
        self.assertEqual(current.M.nunique(),1)
        self.assertEqual(pareto(current)[0],2)

    def test_customer_outputs(self):
        root=Path('artifacts/insights')
        result=json.loads((root/'results.json').read_text())
        groups=pd.read_csv(root/'segments.csv')
        deciles=pd.read_csv(root/'concentration.csv')
        self.assertAlmostEqual(groups.sales.sum(),monthly().tail(12).sum(),places=2)
        self.assertEqual(groups.buyers.sum(),result['buyers'])
        self.assertTrue(deciles.share.is_monotonic_increasing)
        self.assertAlmostEqual(deciles.share.iloc[-1],1)
        self.assertTrue(0<result['auc']<1)
        self.assertEqual(len(pd.read_csv(root/'inactivity.csv')),6)

if __name__=='__main__':
    unittest.main()
