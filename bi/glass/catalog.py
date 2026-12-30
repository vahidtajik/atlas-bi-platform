"""Bilingual page contracts. Keep the existing operational grain and filters."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ops_pages as o
import insight_pages as a
from metrics import measures
from ops_model import metrics
from insight_model import metrics as analytic
root=Path('bi/local')
models={'Import':'AtlasProfit','Live':'AtlasProfit','Ops':'AtlasOps','Insights':'AtlasInsights'}
original={'AtlasProfit':measures,'AtlasOps':metrics,'AtlasInsights':analytic}
labels={**json.loads(Path('bi/locale_fa.json').read_text(encoding='utf8')),**o.translations,**a.translations,
 'Bills latest':'تعداد فاکتور','Profit Change':'تغییر سود','Gap pp':'فاصله (واحد درصد)','Test MAE':'خطای آزمون',
 'Validation MAE':'خطای اعتبارسنجی','Test WAPE':'خطای وزنی','Buyers to 80%':'مشتری تا سهم ۸۰٪',
 'Glass winner MAE':'خطای آزمون','Glass winner WAPE':'خطای وزنی آزمون','Glass winner validation':'خطای اعتبارسنجی',
 'Glass basket':'فروش هر مشتری','Median days':'میانه روز','Median invoices':'میانه فاکتور','ROC AUC':'ROC AUC',
 'Glass mix':'سهم هزینه','Glass gain':'رشد','Glass loss':'افت','Glass margin':'حاشیه سود'}
english={'Bills latest':'Invoices','Glass winner MAE':'Test MAE','Glass winner WAPE':'Test WAPE',
 'Glass winner validation':'Validation MAE','Glass basket':'Sales per buyer','Glass mix':'Cost share',
 'Glass gain':'Gain','Glass loss':'Decline','Glass margin':'Margin','MonthKey':'Month','Gap pp':'Gap (pp)',
 'PeriodName':'Month','TestMonth':'Test month','On time rate':'On-time rate'}
def label(k,fa):
    k=k.split('.')[-1]
    return labels.get(k,k) if fa else english.get(k,k.replace('Name','').replace('Key',' ID'))
titles=[('فروش و سودآوری','Sales and profitability'),('عوامل تغییر سود','Profit drivers'),
 ('گروه‌های مشتری','Customer mix'),('کالا و تأمین‌کننده','Products & suppliers'),('عملکرد فروشندگان','Sales team'),
 ('جغرافیای فروش','Sales geography'),('برنامهٔ فرضی رشد ۵٪','Scenario plan +5%'),('تأمین موجودی','Stock replenishment'),
 ('تحویل به‌موقع','Delivery reliability'),('رشد سالانه','Annual growth'),('روند و هدف سود','Growth & target'),
 ('جدول ماهانه','Monthly detail'),('پیش‌بینی فروش','Sales forecast'),('رفتار خرید مشتری','RFM & concentration'),('آزمون عدم خرید','Inactivity test')]
basic=['Net Sales','Gross Profit','Margin','Invoices']
focus=['Sales Focus','Profit Focus','Margin Focus','Bills latest']
month=o.month
fields=[month,o.product,o.customer]
columns=[month,*basic,'Mean Invoice','Sales MoM','Profit Change','Gap pp']
def pages(kind):
    return {'Insights':[12,13,14],'Ops':list(range(12))}.get(kind,[0,1,10,11])
def spec(i):
    if i in (0,1,10,11):return fields,focus
    if i<10:return o.pages[i-2][1:3]
    return [(['Sales.PeriodName'],['June forecast','Glass winner validation','Glass winner MAE','Glass winner WAPE']),
            (['Cohorts.Segment'],['Buyers','Annual sales','Glass basket','Buyers to 80%']),
            (['Gaps.TestMonth'],['Gap rate','ROC AUC','Brier score','Constant Brier'])][i-12]
def timed(i):return i<12 and i!=7
def panels(i):
    # left and right in RTL coordinates, mirrored in English
    if i==0:return [(402,304,756,361,('آخرین شش ماه انتخابی','Last six selected months')),(34,304,346,361,('حاشیه سود ناخالص','Gross margin'))]
    if i in [1,10]:
        t,u={
        1:(('کالاها بر اساس افت سود','Products by profit change ↑'),('مشتریان بر اساس افت سود','Customers by profit change ↑')),
        10:(('رشد ماهانه فروش','Monthly sales growth'),('حاشیه سود و هدف فرضی','Margin and scenario target'))}[i]
        return [(604,304,554,361,t),(34,304,554,361,u)]
    if i==11:return [(34,304,1124,361,('عملکرد به تفکیک ماه','Monthly performance'))]
    if i==12:return [(460,304,698,361,('فروش و برآورد مدل','Outlook and backtest')),
                     (34,304,410,194,('ارزیابی مدل‌ها','Model comparison')),
                     (34,508,410,157,('پیش‌بینی ماهانه','Monthly forecast'))]
    if i in (2,3,4,5,7):
        return [(766,304,392,361,titles[i]),(34,304,716,361,('جزئیات انتخاب','Selection detail'))]
    if i==13:return [(604,304,554,180,('فروش گروه‌ها','Sales by cohort')),(34,304,554,180,('سهم تجمعی فروش','Cumulative share')),(34,496,1124,169,('گروه‌های رفتاری','RFM profiles'))]
    if i==14:return [(504,304,654,361,('نرخ واقعی و برآوردی','Observed vs estimated gap')),(34,304,454,361,('آزمون ماهانه','Holdout by month'))]
    return [(34,304,1124,180,titles[i]),(34,496,1124,169,('جزئیات انتخاب','Selection detail'))]
