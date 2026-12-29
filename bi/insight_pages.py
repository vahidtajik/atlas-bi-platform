titles = ['01   Sales outlook','02   Customer mix','03   Inactivity test']
translations = {
 '01   Sales outlook':'۰۱   پیش‌بینی فروش','02   Customer mix':'۰۲   ترکیب مشتریان','03   Inactivity test':'۰۳   آزمون عدم خرید',
 'Test and projection • June has no actual':'آزمون و پیش‌بینی • فروش واقعی ژوئن در دسترس نیست',
 'June forecast':'پیش‌بینی ژوئن ۲۰۱۶','Actual sales':'فروش واقعی','Forecast':'پیش‌بینی',
 'PeriodName':'ماه','Prior year baseline':'ماه مشابه سال قبل','Method':'روش','Test MAE':'میانگین قدرمطلق خطا در آزمون',
 'Validation MAE':'میانگین قدرمطلق خطا در اعتبارسنجی','Test WAPE':'درصد خطای وزنی آزمون',
 'Model selection • lowest validation MAE wins':'انتخاب مدل بر اساس کمترین میانگین قدرمطلق خطای اعتبارسنجی',
 'Buyers':'مشتری فعال','Annual sales':'فروش دوازده ماه','Buyers to 80%':'مشتریان سازنده ۸۰٪ فروش',
 'Segment':'گروه مشتری','Median days':'میانه روز از آخرین خرید','Median invoices':'میانه تعداد فاکتور',
 'Band':'دهک','Cumulative share':'سهم تجمعی','Sales by RFM group':'فروش به تفکیک گروه مشتری',
 'Cumulative sales • highest spend first':'فروش تجمعی از بیشترین خرید','June 2015 through May 2016':'ژوئن ۲۰۱۵ تا مه ۲۰۱۶',
 'Gap rate':'نرخ عدم خرید','ROC AUC':'سطح زیر منحنی ROC','Brier score':'امتیاز بریر','Constant Brier':'بریر مدل ثابت',
 'TestMonth':'ماه آزمون','Observed gap':'نرخ واقعی عدم خرید','Estimated gap':'برآورد عدم خرید',
 'No invoice next month • weak ranking':'بدون فاکتور در ماه بعد • قدرت رتبه‌بندی ضعیف',
 'Holdout • avoid individual targeting':'دوره آزمون • برای هدف‌گیری فردی مناسب نیست',
}

def draw(i,visual):
    def cards(names,y=18):
        step=1320//len(names)
        for j,name in enumerate(names):
            visual('card',name,20+step*j,y,step-10,108,dict(Values=[name]))
    def chart(title,x,y,w,h,dim,series,bar=False):
        visual('clusteredBarChart' if bar else 'lineChart',title,x,y,w,h,
               dict(Category=[dim],Y=series),series[0] if bar else dim,bar)
    def table(title,y,h,cols,key,desc=False):
        visual('tableEx',title,20,y,1320,h,dict(Values=cols),key,desc)
    if i==0:
        chart('Test and projection • June has no actual',20,18,960,407,'Sales.PeriodName',
              ['Actual sales','Forecast','Prior year baseline'])
        visual('card','June forecast',995,18,345,140,dict(Values=['June forecast']))
        visual('tableEx','Forecast',995,170,345,255,dict(Values=['Sales.PeriodName','Forecast']),'Sales.PeriodName')
        table('Model selection • lowest validation MAE wins',440,350,
              ['Comparison.Method','Validation MAE','Test MAE','Test WAPE'],'Validation MAE')
    elif i==1:
        cards(['Buyers','Annual sales','Buyers to 80%'])
        chart('Sales by RFM group',20,140,650,315,'Cohorts.Segment',['Annual sales'],True)
        chart('Cumulative sales • highest spend first',685,140,655,315,'Pareto.Band',['Cumulative share'])
        table('June 2015 through May 2016',470,320,
              ['Cohorts.Segment','Buyers','Annual sales','Median days','Median invoices'],'Annual sales',True)
    else:
        cards(['Gap rate','ROC AUC','Brier score','Constant Brier'])
        chart('No invoice next month • weak ranking',20,140,1320,310,'Gaps.TestMonth',['Observed gap','Estimated gap'])
        table('Holdout • avoid individual targeting',465,325,
              ['Gaps.TestMonth','Observed gap','Estimated gap'],'Gaps.TestMonth')
