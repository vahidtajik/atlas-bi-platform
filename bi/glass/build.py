"""Build the two preview projects without overwriting existing PBIP editions."""
import json,shutil,sys
from pathlib import Path
from icons import theme,mint,blue,violet,gold,green,red,muted

fa='--fa' in sys.argv
lang='FA' if fa else 'EN'
font='Vazirmatn' if fa else 'Segoe UI'
root=Path('bi/local')
edition='Glass-'+lang
base=root/edition
report=base/'Atlas.Report'
sm=base/'Atlas.SemanticModel'
definition=report/'definition'
res=report/'StaticResources/RegisteredResources'
def write(path,obj,schema=None):
    if schema:obj={'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+schema+'/schema.json',**obj}
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8')
def lit(v):return dict(expr=dict(Literal=dict(Value=v)))
def s(v):return lit("'"+str(v).replace("'","''")+"'")
def color(c):return dict(solid=dict(color=s(c)))
def prop(**kw):return [dict(properties=kw)]
def num(v):return lit(str(v)+'D')
yes,no=lit('true'),lit('false')
off=prop(show=no)
white=theme['foreground']
write(base/f'Atlas-{edition}.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Atlas.Report'))],settings=dict(enableAutoRecovery=True)))
write(sm/'definition.pbism',dict(version='1.0',settings={}))
write(sm/'modelReference.json',dict(version='2.0',connectionType='analysisServicesDatabaseLive',
    connectionString=r'Data Source=localhost\SQL2022;Initial Catalog=AtlasGlassPreview;Cube=Model',isMultiDimentional=False))
write(report/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../Atlas.SemanticModel'))))
write(definition/'version.json',dict(version='2.0.0'),'versionMetadata/1.0.0')
write(res/'Glass.json',theme)
items=[dict(name='Glass.json',path='Glass.json',type='CustomTheme')]
ver=dict(visual='1.8.91',report='2.0.91',page='1.3.91')
ids=[f'cd{i:018d}' for i in range(3)]
write(definition/'pages/pages.json',dict(pageOrder=ids,activePageName=ids[0]),'pagesMetadata/1.0.0')
def field(k):
    t,c=k.split('.') if '.' in k else ('Sales',k)
    return {'Column' if '.' in k else 'Measure':dict(Expression=dict(SourceRef=dict(Entity=t)),Property=c)}
def ref(k):return k if '.' in k else 'Sales.'+k
labels={'Now Revenue':'فروش خالص','Now Earnings':'سود ناخالص','Now Rate':'حاشیه سود','Now Bills':'تعداد فاکتور',
        'Series Revenue':'فروش خالص','Series Earnings':'سود ناخالص','Series Rate':'حاشیه سود','Series Bills':'تعداد فاکتور',
        'MonthKey':'ماه','Millions Revenue':'فروش (میلیون)','Millions Earnings':'سود (میلیون)','Cost share':'بهای تمام‌شده',
        'Gain':'رشد','Decline':'افت','Persian':'ماه گزارش'}
def projection(k):
    title=k.split('.')[-1]
    return dict(field=field(k),queryRef=ref(k),nativeQueryRef=title,active=True,
                displayName=labels.get(title,title) if fa else title.replace('Series ','').replace('MonthKey','Month').replace('Millions ',''))
seq=0
def visual(typ,x,y,w,h,roles,opts,order=None,tip='',extra=None,group=None):
    global seq
    seq+=1
    key=f'{seq:020x}'
    if not fa:x=1440-x-w
    area=dict(background=off,border=off,title=off,dropShadow=off,visualHeader=off)
    if extra:area.update(extra)
    if tip:area['general']=prop(altText=s(tip))
    obj=dict(visualType=typ,objects=opts,visualContainerObjects=area,drillFilterOtherVisuals=True)
    if roles:
        q=dict(queryState={role:dict(projections=[projection(k) for k in cols]) for role,cols in roles.items()})
        if order:q['sortDefinition']=dict(sort=[dict(field=field(order),direction='Descending' if typ=='tableEx' else 'Ascending')])
        obj['query']=q
    if group:obj['syncGroup']=dict(groupName=group,fieldChanges=True,filterChanges=True)
    write(page/'visuals'/key/'visual.json',dict(name=key,position=dict(x=x,y=y,width=w,height=h,z=seq*1000,tabOrder=seq*1000),visual=obj),'visualContainer/2.1.0')

def card(k,x,y,w,h,size,c=white,tip=''):
    opts=dict(categoryLabels=off,labels=prop(color=color(c),fontFamily=s(font if fa else 'Segoe UI Semibold'),
              fontSize=num(size),labelDisplayUnits=num(1),bold=yes))
    visual('card',x,y,w,h,dict(Values=[k]),opts,tip=tip)

month='Calendar.MonthKey'
def chart(x,y,w,h,keys,colors,spark=False,bar=False):
    axis=prop(show=yes,showAxisTitle=no,labelColor=color(muted),fontSize=num(10),gridlineColor=color('#283550'))
    opts=dict(general=prop(responsive=no),categoryAxis=prop(show=no,showAxisTitle=no,minCategoryWidth=num(4),minimumCategoryWidth=num(4),fontSize=num(6)) if spark else axis,valueAxis=prop(show=no,showAxisTitle=no) if spark else axis,
              legend=off,labels=off if spark else prop(show=yes,color=color(white),fontSize=num(10),labelDisplayUnits=num(1)),
              lineStyles=prop(strokeWidth=num(2 if spark else 3),showMarker=no if spark else yes,markerSize=num(6)),
              dataPoint=[dict(properties=dict(fill=color(c)),selector=dict(metadata=ref(k))) for k,c in zip(keys,colors)])
    if len(keys)==1:opts['dataPoint'].insert(0,dict(properties=dict(defaultColor=color(colors[0]))))
    visual('clusteredColumnChart' if bar else 'lineChart',x,y,w,h,dict(Category=[month],Y=keys),opts,month,
           extra=None)

def nav(j):
    extra=dict(visualLink=prop(show=yes,type=s('PageNavigation'),navigationSection=s(ids[j])))
    opts=dict(shape=prop(tileShape=s('rectangle')),fill=off,outline=off,icon=off,text=off)
    visual('actionButton',1214,150+56*j,208,46,None,opts,extra=extra)

titles=['نمای مدیریتی','رشد فروش','جدول ماهانه'] if fa else ['Overview','Sales growth','Monthly detail']
for tab,key in enumerate(ids):
    page=definition/'pages'/key
    name=f'{lang}-{tab}.png'
    shutil.copyfile(root/'glass-art'/name,res/name)
    items.append(dict(name=name,path=name,type='Image'))
    image=dict(name=s(name),url=dict(expr=dict(ResourcePackageItem=dict(PackageName='RegisteredResources',PackageType=1,ItemName=name))),scaling=s('Fit'))
    write(page/'page.json',dict(name=key,displayName=titles[tab],width=1440,height=810,displayOption='FitToPage',
          objects=dict(background=prop(color=color('#080F20'),transparency=num(0),image=dict(image=image)))),'page/2.0.0')
    for j in range(3):
        if j!=tab:nav(j)
    visual('actionButton',1218,631,200,45,None,
           dict(shape=prop(tileShape=s('rectangle')),fill=off,outline=off,icon=off,text=off),
           extra=dict(visualLink=prop(show=yes,type=s('ClearAllSlicers'),tooltip=s('پاک کردن فیلترها' if fa else 'Reset filters'))))
    picker='Picker.Persian' if fa else 'Picker.English'
    visual('slicer',1216,381,205,238,dict(Values=[picker]),
      dict(data=prop(mode=s('Basic')),selection=prop(singleSelect=no,strictSingleSelect=no,selectAllCheckboxEnabled=no),
           items=prop(fontColor=color(muted),textSize=num(12),fontFamily=s(font),padding=num(7)),header=off),
      extra=dict(visualHeader=prop(show=yes,showVisualInformationButton=no,showFocusModeButton=no)),group='GlassMonth')
    card('Month '+lang,38,34,143,45,14)
    card('پایان داده' if fa else 'Data end',1216,736,204,31,12,mint)
    for i,k in enumerate(['Revenue','Earnings','Rate','Bills']):
        x=892-i*286
        card(('Value FA ' if fa else 'Now ')+k,x+8,173,250,57,23,white,
             ['SUM(NetSales)','SUM(GrossProfit)','Gross Profit / Net Sales','DISTINCTCOUNT(InvoiceID)'][i])
        for trend,c in [('Up',green),('Down',red)]:
            card(trend+' '+lang+' '+k,x+140,234,119,37,9 if i==2 and fa else 11,c)
        chart(x+3,225,140,54,['Series '+k],[[mint,blue,violet,gold][i]],True)
    card('Summary '+lang,52,727,1010,44,12,white)
    if tab!=2:
        vals=['Now Rate','Cost share']
        visual('donutChart',79,366,256,236,dict(Y=vals),dict(legend=off,labels=off,
               slices=prop(innerRadiusRatio=num(79)),dataPoint=[dict(properties=dict(fill=color(c)),selector=dict(metadata=ref(k))) for k,c in zip(vals,[violet,'#283550'])]))
        card('Value FA Rate' if fa else 'Now Rate',128,446,158,56,20)
        card('Month '+lang,144,495,126,31,10,muted)
        if tab==0:chart(428,395,704,240,['Millions Revenue','Millions Earnings'],[mint,blue])
        else:chart(428,376,704,260,['Gain','Decline'],[mint,red],bar=True)
    else:
        cols=[month,'Series Revenue','Series Earnings','Series Rate','Series Bills']
        if fa:cols.reverse()
        opts=dict(columnWidth=[dict(properties=dict(value=num(205)),selector=dict(metadata=ref(c))) for c in cols],
                  grid=prop(rowPadding=num(9),gridVertical=no,gridHorizontal=yes,gridHorizontalColor=color('#283550')),
                  columnHeaders=prop(fontColor=color(mint),backColor=color('#151F32'),fontFamily=s(font),fontSize=num(12)),
                  values=prop(fontColorPrimary=color(white),fontColorSecondary=color(white),backColorPrimary=color('#121D35'),backColorSecondary=color('#151F32'),fontFamily=s(font),fontSize=num(12)),total=prop(totals=no))
        visual('tableEx',64,334,1060,310,dict(Values=cols),opts,month)
write(definition/'report.json',dict(settings=dict(useStylableVisualContainerHeader=True),themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport=ver,type='SharedResources'),
      customTheme=dict(name='Glass.json',reportVersionAtImport=ver,type='RegisteredResources')),
      resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=items)]),'report/3.5.0')
print(base)
