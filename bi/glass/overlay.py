"""Additive presentation measures. No changes to business measures or partitions."""
from catalog import *
def localize(expr):
    for i,j in zip('0123456789,.%','۰۱۲۳۴۵۶۷۸۹٬٫٪'):
        expr=f'SUBSTITUTE({expr},"{i}","{j}")'
    return expr

def overlay(kind):
    rows=[]
    def add(k,e,f='General'):
        rows.append(dict(name=k,expression=e,formatString=f,displayFolder='Atlas Glass'))
    if kind=='Insights':
        for name,col,fmt in [('validation','ValidationError','#,0'),('MAE','TestError','#,0'),('WAPE','WeightedError','0.00%')]:
            add('Glass winner '+name,f'MAXX(TOPN(1,ALL(Comparison),Comparison[ValidationError],ASC,Comparison[Method],ASC),Comparison[{col}])',fmt)
        add('Glass basket','DIVIDE([Annual sales],[Buyers])','#,0')
    else:
        def at(k,n):
            return f"""VAR d=EOMONTH([Period End],{n}) RETURN CALCULATE([{k}],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=d))"""
        add('Bills latest',at('Invoices',0),'#,0')
        add('Glass margin','IF([Margin Focus]>=0 && [Margin Focus]<=1,[Margin Focus])','0.00%')
        add('Glass mix','IF(NOT ISBLANK([Glass margin]),1-[Glass margin])','0.00%')
        for k,sign in [('gain','>=0'),('loss','<0')]:
            add('Glass '+k,f'IF(NOT ISBLANK([Sales MoM]) && [Sales MoM]{sign},[Sales MoM])','0.00%')
        add('Glass date','FORMAT(MAXX(ALL(Sales),Sales[DateKey]),"yyyy-MM-dd")')
        keys=sorted({k for i in pages(kind) if timed(i) for k in spec(i)[1]})
        for k in keys:
            base=basic[focus.index(k)] if k in focus else k
            pp=base in ('Margin','On time rate','Growth YoY')
            delta='100*(v-b)' if pp else 'DIVIDE(v-b,ABS(b))'
            add('Glass delta '+k,f'VAR v=({at(base,0)}) VAR b=({at(base,-1)}) RETURN IF(NOT ISBLANK(v) && NOT ISBLANK(b),{delta})','0.00' if pp else '0.00%')
            add('Glass six '+k,f"""VAR lastSix=TOPN(6,ALLSELECTED('Calendar'[MonthKey]),'Calendar'[MonthKey],DESC)
RETURN IF(SELECTEDVALUE('Calendar'[MonthKey]) IN lastSix,[{base}])""",'0.00%' if pp else '#,0.00')
            for pos,sign in [('up','>=0'),('down','<0')]:
                fmt='0.00' if pp else '0.0%'
                suffix=' & " pp"' if pp else ''
                add('Glass '+pos+' '+k,f'VAR d=[Glass delta {k}] RETURN IF(NOT ISBLANK(d) && d{sign},IF(d=0,"– ",IF(d>0,"▲ ","▼ ")) & FORMAT(ABS(d),"{fmt}"){suffix},UNICHAR(8203))')
    formats={x['name']:x['formatString'].split(';')[0] for x in original[models[kind]]+rows}
    for k in sorted({k for i in pages(kind) for k in spec(i)[1]}):
        fmt=formats[k].replace('#,0.00','#,0')
        add('Glass FA '+k,localize(f'IF(ISBLANK([{k}]),"—",FORMAT([{k}],"{fmt}"))'))
    for i in pages(kind):
        for fa in (False,True):
            def text(en,ir):return '"'+(ir if fa else en)+'"'
            def val(k,fmt='#,0'):return f'IF(ISBLANK([{k}]),"—",FORMAT([{k}],"{fmt}"))'
            if i in (0,1,10,11):
                parts=[val('Period End','yyyy-MM'),text('    Monthly profit change  ','    تغییر ماهانه سود  '),val('Profit Change','+#,0;-#,0;0'),
                   text('     •     Margin  ','     •     تغییر حاشیه سود  '),val('Glass delta Margin Focus','+0.00;-0.00;0.00'),text(' pp',' واحد درصد')]
            else:
                parts={
                 2:[val('Buyers'),text(' active buyers    •    Sales per buyer  ',' مشتری فعال    •    فروش هر مشتری  '),val('Sales per buyer')],
                 3:[text('Units sold  ','تعداد فروش  '),val('Units'),text('    •    Gross profit per unit  ','    •    سود ناخالص هر واحد  '),val('Profit per unit','#,0.00')],
                 4:[val('Invoices'),text(' invoices    •    Average invoice excluding credits  ',' فاکتور    •    میانگین فاکتور بدون اسناد برگشت  '),val('Mean Invoice')],
                 5:[text('Active buyers  ','مشتریان فعال  '),val('Buyers'),text('    •    Gross margin  ','    •    حاشیه سود ناخالص  '),val('Margin','0.00%')],
                 6:[text('Sales minus illustrative plan  ','فروش منهای برنامه فرضی  '),val('Plan variance'),text('    •    Plan uses prior-year sales × 1.05','    •    مبنا فروش سال قبل با رشد ۵ درصدی است')],
                 7:[val('At risk'),text(' products at or below reorder point    •    Units to target  ',' کالا در نقطه سفارش یا پایین‌تر    •    تعداد تا سطح هدف  '),val('Refill units')],
                 8:[val('Late'),text(' late invoices    •    Missing status excluded from rate  ',' فاکتور با تأخیر    •    تعداد وضعیت نامشخص خارج از محاسبه نرخ  '),val('Unknown')],
                 9:[text('Comparable sales  ','فروش قابل مقایسه  '),val('Comparable sales'),text('    •    Year-over-year change  ','    •    تغییر سالانه  '),val('Growth YoY','+0.00%;-0.00%;0.00%')],
                 12:[text('June forecast  ','پیش‌بینی ژوئن  '),val('June forecast'),text('    •    No June actual. Model selected by validation MAE.','    •    فروش واقعی ژوئن در دسترس نیست. ملاک انتخاب، کمترین خطای مطلق اعتبارسنجی است.')],
                 13:[text('Selected buyers  ','مشتریان انتخابی  '),val('Buyers'),text('    •    Across all groups, buyers accounting for 80% of sales  ','    •    تعداد مشتریان سازنده ۸۰٪ فروش در کل گروه‌ها  '),val('Buyers to 80%')],
                 14:[text('Holdout AUC  ','سطح زیر منحنی در آزمون  '),val('ROC AUC','0.000'),text('    •    Weak ranking. Avoid individual targeting.','    •    رتبه‌بندی ضعیف است. برای هدف‌گیری فردی مناسب نیست.')]
                }[i]
            e=' & '.join(parts)
            add(f'Glass note {i} '+('FA' if fa else 'EN'),localize(e) if fa else e)
    return rows

if __name__=='__main__':
    data={models[k]:overlay(k) for k in ('Live','Ops','Insights')}
    root.mkdir(exist_ok=True,parents=True)
    (root/'overlay.json').write_text(json.dumps(data),encoding='utf8')
    for k,v in data.items():print(k,len(v))
