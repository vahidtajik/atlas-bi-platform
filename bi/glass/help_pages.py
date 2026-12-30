"""Bilingual KPI guide for native report-page tooltips."""
from catalog import basic,focus,label,spec
from icons import mint,blue,violet,gold

# Keep these short enough for the native tooltip canvas.
definitions={
'Sales Focus':('جمع فروش خالص ماه بدون مالیات، با برگشت‌ها','Monthly net sales excluding tax, including credits'),
'Profit Focus':('جمع سود ناخالص ماه انتخابی','Sum of gross profit for the last selected month'),
'Margin Focus':('سود ناخالص ماه تقسیم بر فروش خالص ماه','Monthly gross profit divided by monthly net sales'),
'Bills latest':('تعداد یکتای فاکتورهای ماه بدون اسناد برگشت','Distinct monthly invoices excluding credit notes'),
'Net Sales':('جمع فروش خالص بدون مالیات، با برگشت‌ها','Net line amounts excluding tax, including credits'),
'Gross Profit':('جمع سود ناخالص ردیف‌های فروش','Sum of line-level gross profit'),
'Margin':('مجموع سود ناخالص تقسیم بر فروش خالص','Total gross profit divided by total net sales'),
'Invoices':('تعداد یکتای فاکتورها بدون اسناد برگشت','Distinct invoices excluding credit notes'),
'Buyers':('تعداد مشتریان در انتخاب جاری','Buyers in the current selection'),
'Sales per buyer':('فروش خالص تقسیم بر تعداد مشتریان فعال','Net sales divided by active buyers'),
'Mean Invoice':('فروش بدون برگشت تقسیم بر تعداد فاکتور','Sales excluding credits divided by invoice count'),
'Units':('جمع تعداد اقلام فروخته‌شده با برگشت‌ها','Sum of line quantities including returns'),
'Profit per unit':('سود ناخالص تقسیم بر تعداد فروش','Gross profit divided by units sold'),
'Comparable sales':('فروش خالص دوره انتخابی از ابتدای ۲۰۱۴','Net sales in selected months from 2014 onward'),
'Prior year':('فروش در ماه‌های متناظر سال قبل','Sales for the corresponding months one year earlier'),
'Plan +5%':('فروش دوره مشابه سال قبل ضرب در ۱٫۰۵','Prior-year sales multiplied by 1.05'),
'Plan variance':('فروش قابل مقایسه منهای برنامه فرضی','Comparable sales minus illustrative plan'),
'Growth YoY':('فروش قابل مقایسه تقسیم بر فروش سال قبل، منهای یک','Comparable sales divided by prior year minus one'),
'Stock':('جمع موجودی فعلی اقلام انتخابی','Total on-hand units in the current snapshot'),
'Reorder':('مجموع نقطه سفارش کالاهای انتخابی','Sum of selected reorder points'),
'At risk':('تعداد کالاها در نقطه سفارش یا پایین‌تر','Products at or below reorder point'),
'Refill units':('جمع کسری تا هدف فقط برای اقلام نیازمند سفارش','Shortfall to target for at-risk products only'),
'On time':('تعداد فاکتورهای تحویل به‌موقع','Invoices delivered on time'),
'Late':('تعداد فاکتورهای دارای تأخیر','Invoices delivered late'),
'Unknown':('فاکتورهای بدون وضعیت مشخص تحویل','Invoices with unknown delivery status'),
'On time rate':('تحویل به‌موقع تقسیم بر کل تحویل‌های معلوم','On-time invoices divided by known deliveries'),
'June forecast':('برآورد فروش ژوئن ۲۰۱۶ بدون مشاهده واقعی','Projected June 2016 sales, actual unavailable'),
'Glass winner validation':('میانگین قدر مطلق خطای اعتبارسنجی مدل منتخب','Mean absolute validation error of the winner'),
'Glass winner MAE':('میانگین قدر مطلق خطا در ماه‌های آزمون','Mean absolute error across test months'),
'Glass winner WAPE':('جمع قدر مطلق خطا تقسیم بر جمع فروش واقعی','Total absolute test error divided by actual sales'),
'Annual sales':('فروش گروه‌ها طی دوازده ماه تا مه ۲۰۱۶','Cohort sales for the year ending May 2016'),
'Glass basket':('فروش دوازده ماه تقسیم بر مشتریان گروه','Annual cohort sales divided by cohort buyers'),
'Buyers to 80%':('حداقل تعداد خریدار برای ۸۰٪ فروش کل','Fewest buyers generating 80% of overall sales'),
'Gap rate':('سهم موارد بدون فاکتور در ماه بعد، در کل آزمون','Share without a next-month invoice in the test set'),
'ROC AUC':('مساحت زیر منحنی تشخیص در کل آزمون','Area under the ROC curve across the holdout'),
'Brier score':('میانگین مربع اختلاف احتمال و نتیجه واقعی','Mean squared probability error on the holdout'),
'Constant Brier':('میانگین مربع خطای برآورد با احتمال ثابت','Mean squared error using a constant probability')}
def guide(i):
    return 0 if spec(i)[1]==focus else i
def tooltip_id(i):return f'ef{guide(i):018d}'

def draw_guide(i,fa,path):
    from background import QImage,QPainter,QColor,QFont,QFontMetricsF,QRectF,Qt,arabic
    im=QImage(1080,620,QImage.Format_RGB32)
    im.fill(QColor('#0E172C'))
    p=QPainter(im)
    p.scale(2,2)
    def line(y,title,c,bold=False):
        f=QFont(arabic if fa else 'Segoe UI')
        f.setBold(bold)
        f.setPixelSize(16)
        while QFontMetricsF(f).horizontalAdvance(title)>496:f.setPixelSize(f.pixelSize()-1)
        assert f.pixelSize()>=12,title
        p.setFont(f)
        p.setPen(QColor(c))
        p.drawText(QRectF(22,y,496,26),Qt.AlignVCenter|(Qt.AlignRight if fa else Qt.AlignLeft),title)
    for j,k in enumerate(spec(i)[1]):
        line(12+j*64,label(basic[j] if k in focus else k,fa),[mint,blue,violet,gold][j],True)
        line(37+j*64,definitions[k][0 if fa else 1],'#F6F9FF')
    p.end()
    if not im.save(str(path)):raise IOError(path)
