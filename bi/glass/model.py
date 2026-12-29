"""Build an isolated SSAS catalog from the unchanged, local AtlasProfit M partitions."""
import csv,json
from pathlib import Path
from datetime import datetime

dest=Path('bi/local')
db=json.loads((dest/'deploy.json').read_text())['create']['database']
assert db['name']=='AtlasProfit'
db['name']='AtlasGlassPreview'
model=db['model']
metrics=next(t for t in model['tables'] if t['name']=='Sales')['measures']
months=list(csv.DictReader(open('artifacts/months.csv')))[-6:]
fa_names='ژانویه فوریه مارس آوریل مه ژوئن ژوئیه اوت سپتامبر اکتبر نوامبر دسامبر'.split()
digits=str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')
values=[]
for row in months:
    m=datetime.strptime(row['MonthKey'],'%Y-%m')
    values.append([row['MonthKey'],m.strftime('%b %Y'),fa_names[m.month-1]+' '+str(m.year).translate(digits)])
expr='#table(type table [KeyMonth=text,English=text,Persian=text],{'+','.join('{'+','.join(json.dumps(s,ensure_ascii=False) for s in r)+'}' for r in values)+'})'
cols=[dict(name=k,dataType='string',sourceColumn=k,summarizeBy='none') for k in ('KeyMonth','English','Persian')]
for col in cols[1:]:col['sortByColumn']='KeyMonth'
model['tables'].append(dict(name='Picker',columns=cols,partitions=[dict(name='Picker',mode='import',source=dict(type='m',expression=expr))]))
def add(name,expression,fmt='General'):
    metrics.append(dict(name=name,expression=expression,formatString=fmt))
def fa(expr):
    for i,j in zip('0123456789,.%','۰۱۲۳۴۵۶۷۸۹٬٫٪'):
        expr=f'SUBSTITUTE({expr},"{i}","{j}")'
    return expr

add('Selected month',"MAX(Picker[KeyMonth])")
add('Selected end','VAR k=[Selected month] RETURN EOMONTH(DATE(VALUE(LEFT(k,4)),VALUE(RIGHT(k,2)),1),0)','yyyy-MM-dd')
add('In window',"""VAR m=MAX('Calendar'[DateKey])
RETURN m<=[Selected end] && m>EOMONTH([Selected end],-6)""")
add('Data end',"FORMAT(MAXX(ALL(Sales),Sales[DateKey]),\"yyyy-MM-dd\")")
add('پایان داده',fa('[Data end]'))
for code,col in [('EN','English'),('FA','Persian')]:
    add('Month '+code,f'VAR k=[Selected month] RETURN LOOKUPVALUE(Picker[{col}],Picker[KeyMonth],k)')

for i,(k,source) in enumerate(zip(['Revenue','Earnings','Rate','Bills'],['Net Sales','Gross Profit','Margin','Invoices'])):
    fmt='0.00%' if i==2 else '#,0'
    for off,prefix in [(0,'Now'),(-1,'Before')]:
        add(prefix+' '+k,f"""VAR cutoff=EOMONTH([Selected end],{off})
RETURN CALCULATE([{source}],FILTER(ALL('Calendar'),EOMONTH('Calendar'[DateKey],0)=cutoff))""",fmt)
    change=f'[Now {k}]-[Before {k}]'
    add('Diff '+k,change,fmt)
    add('Delta '+k,f'100*([Diff {k}])' if i==2 else f'DIVIDE([Diff {k}],[Before {k}])','0.00' if i==2 else '0.00%')
    add('Series '+k,f'IF([In window] && HASONEVALUE(\'Calendar\'[MonthKey]),[{source}])','0.00%' if i==2 else '#,0.00' if i<2 else '#,0')
    if i<2:add('Millions '+k,f'DIVIDE([Series {k}],1000000)','0.00')
    add('Value FA '+k,fa(f'FORMAT([Now {k}],"{fmt}")'))
    for lang in ['EN','FA']:
        d=f'[Delta {k}]'
        value=f'FORMAT(ABS({d}),"'+('0.00' if i==2 else '0.00%')+'")'
        if lang=='FA':value=fa(value)
        if i==2:value+=' & "'+(' واحد درصد' if lang=='FA' else ' pp')+'"'
        for positive in [True,False]:
            label='Up' if positive else 'Down'
            test='>=0' if positive else '<0'
            arrow='IF('+d+'=0,"– ","▲ ")' if positive else '"▼ "'
            add(label+' '+lang+' '+k,f'IF(NOT ISBLANK({d}) && {d}{test},{arrow} & {value},UNICHAR(8203))')
add('Cost share','1-[Now Rate]','0.00%')
for pos in [True,False]:
    add('Gain' if pos else 'Decline',"""VAR pct=[Sales MoM] RETURN IF([In window] && HASONEVALUE('Calendar'[MonthKey]) && pct"""+('>=0' if pos else '<0')+',pct)','0.00%')
add('Summary EN','''"Gross profit " & FORMAT([Diff Earnings],"+#,0;-#,0;0") & " (" & FORMAT([Delta Earnings],"+0.00%;-0.00%;0.00%") & ") vs prior month.   Margin " & FORMAT([Delta Rate],"+0.00;-0.00;0.00") & " pp."''')
add('Summary FA',fa('''"سود ناخالص نسبت به ماه قبل " & FORMAT(ABS([Diff Earnings]),"#,0") & " واحد (" & FORMAT(ABS([Delta Earnings]),"0.00%") & ") " & IF([Diff Earnings]>=0,"افزایش","کاهش") & " یافت و حاشیه سود " & FORMAT(ABS([Delta Rate]),"0.00") & " واحد درصد " & IF([Delta Rate]>=0,"بیشتر","کمتر") & " شد."'''))
(dest/'glass.json').write_text(json.dumps({'create':{'database':db}}))
