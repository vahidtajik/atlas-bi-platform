"""Build the executive prototype or a release project with native helper pages."""
import json,shutil,sys
from pathlib import Path
from icons import theme,mint,blue,violet,gold,green,red,muted

fa='--fa' in sys.argv
lang='FA' if fa else 'EN'
font='Vazirmatn' if fa else 'Segoe UI'
root=Path('bi/local')
kind=sys.argv[sys.argv.index('--suite')+1] if '--suite' in sys.argv else None
if kind:
    import catalog as cat
    from help_pages import draw_guide,guide,tooltip_id
    from overlay import overlay
    from content import views
    from background import render
    from frames import palette
    tabs=cat.pages(kind)
    catalog=cat.models[kind]
    times=root/'glass-times.json'
    stamp=json.loads(times.read_text(encoding='utf-8-sig')).get(catalog) if times.exists() and kind!='Import' else None
    edition='Premium-'+lang+'-'+kind
else:
    edition='Glass-'+lang
    catalog='AtlasGlassPreview'
base=(root/'Release' if kind else root)/edition
if kind and base.exists():
    # Keep local edits, caches and any old visual IDs out of the new build.
    from datetime import datetime
    if base.resolve().parent!=(root/'Release').resolve() or base.is_symlink():raise ValueError(base)
    archive=root/'glass-backups'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    archive.mkdir(parents=True)
    base.rename(archive/edition)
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
if kind=='Import':
    source=root/lang/'Atlas.SemanticModel'
    db=json.loads((source/'model.bim').read_text(encoding='utf-8-sig'))
    next(t for t in db['model']['tables'] if t['name']=='Sales')['measures'].extend(overlay(kind))
    write(sm/'model.bim',db)
    cache=source/'.pbi/cache.abf'
    if cache.exists():
        (sm/'.pbi').mkdir(exist_ok=True)
        shutil.copyfile(cache,sm/'.pbi/cache.abf')
else:
    write(sm/'modelReference.json',dict(version='2.0',connectionType='analysisServicesDatabaseLive',
    connectionString=r'Data Source=localhost\SQL2022;Initial Catalog='+catalog+';Cube=Model',isMultiDimentional=False))
write(report/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../Atlas.SemanticModel'))))
write(definition/'version.json',dict(version='2.0.0'),'versionMetadata/1.0.0')
write(res/'Glass.json',theme)
items=[dict(name='Glass.json',path='Glass.json',type='CustomTheme')]
ver=dict(visual='1.8.91',report='2.0.91',page='1.3.91')
ids=[f'cd{i:018d}' for i in range(len(tabs) if kind else 3)]
drill_id='dc000000000000000001'
guides=sorted(set(map(guide,tabs))) if kind else []
detail=bool(kind and kind!='Insights')
order=ids+([drill_id] if detail else [])+([tooltip_id(i) for i in guides] if kind else [])
write(definition/'pages/pages.json',dict(pageOrder=order,activePageName=ids[0]),'pagesMetadata/1.0.0')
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
                displayName=cat.label({'Glass six Sales Focus':'Net Sales','Glass six Profit Focus':'Gross Profit'}.get(k,k),fa) if kind else labels.get(title,title) if fa else title.replace('Series ','').replace('MonthKey','Month').replace('Millions ',''))
seq=0
canvas_width=1440
def visual(typ,x,y,w,h,roles,opts,order=None,tip='',extra=None,group=None,descending=None):
    global seq
    seq+=1
    key=f'{seq:020x}'
    if not fa:x=canvas_width-x-w
    area=dict(background=off,border=off,title=off,dropShadow=off,visualHeader=off)
    if extra:area.update(extra)
    if tip:area['general']=prop(altText=s(tip))
    obj=dict(visualType=typ,objects=opts,visualContainerObjects=area,drillFilterOtherVisuals=True)
    if roles:
        q=dict(queryState={role:dict(projections=[projection(k) for k in cols]) for role,cols in roles.items()})
        if order:q['sortDefinition']=dict(sort=[dict(field=field(order),direction='Descending' if (typ=='tableEx' if descending is None else descending) else 'Ascending')])
        obj['query']=q
    if group:obj['syncGroup']=dict(groupName=group,fieldChanges=True,filterChanges=True)
    write(page/'visuals'/key/'visual.json',dict(name=key,position=dict(x=x,y=y,width=w,height=h,z=seq*1000,tabOrder=seq*1000),visual=obj),'visualContainer/2.1.0')

def card(k,x,y,w,h,size,c=white,tip='',help_id=None):
    opts=dict(categoryLabels=off,labels=prop(color=color(c),fontFamily=s(font if fa else 'Segoe UI Semibold'),
              fontSize=num(size),labelDisplayUnits=num(1),bold=yes))
    visual('card',x,y,w,h,dict(Values=[k]),opts,tip=tip,extra=dict(visualTooltip=prop(show=yes,type=s('ReportPage'),section=s(help_id))) if help_id else None)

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

def premium(i,drill=False):
    filters,metrics=cat.spec(i)
    def button(y,h,action,title,target=None):
        link=dict(show=yes,type=s(action),tooltip=s(title))
        if target:link['navigationSection']=s(target)
        visual('actionButton',1214,y,208,h,None,
               dict(shape=prop(tileShape=s('rectangle')),fill=off,outline=off,icon=off,text=off),
               extra=dict(visualLink=prop(**link)),tip=title)
    if drill:
        button(649,42,'Back','بازگشت' if fa else 'Back')
    for j,key in enumerate(tabs):
        if key!=i:button(131+37*j,34,'PageNavigation',titles[j],ids[j])
    if not drill:button(649,42,'ClearAllSlicers','پاک کردن فیلترها' if fa else 'Reset filters')
    for j,k in enumerate([] if drill else filters):
        coords=(1216,598,204,44) if not j else (47+263*(j-1),47,223,42)
        visual('slicer',*coords,dict(Values=[k]),
               dict(data=prop(mode=s('Dropdown')),header=off,selection=prop(singleSelect=no,selectAllCheckboxEnabled=yes),
                    items=prop(fontColor=color(white),background=color('#151F32'),textSize=num(11),fontFamily=s(font))),
               tip=cat.label(k,fa),group='Shared '+k if metrics==cat.focus else None)
    if not stamp and kind!='Insights':card('Glass date',1218,733,200,30,12,mint)
    definitions={r['name']:r['expression'] for r in cat.original[catalog]+overlay(kind)}
    for j,k in enumerate(metrics):
        x=892-j*286
        card('Glass FA '+k if fa else k,x+8,173,250,52,22,white,definitions[k],tooltip_id(i))
        if cat.timed(i):
            for direction,c in [('up',green),('down',red)]:
                if k in ['Late','Unknown']:c=red if c==green else green
                if k in ['Prior year','Plan +5%','Unknown','Late','On time']:c=gold
                card('Glass '+direction+' '+k,x+142,234,116,37,10,c)
            chart(x+2,225,140,54,['Glass six '+k],[palette[j]],True)
    card('Glass note '+str(i)+' '+lang,48,724,1015,47,12,white)
    for (x,y,w,h,t),(typ,cols,sort,desc) in zip(cat.panels(i),views(i)):
        bounds=(x+17,y+43,w-34,h-58)
        if typ=='tableEx':
            width=w-61
            first=int(width*(.39 if i==1 else .27)) if i!=11 else 88
            widths=[first]+[(width-first)//(len(cols)-1)]*(len(cols)-1)
            if i==12:widths=[110,86,75,78] if len(cols)==4 else [160,185]
            opts=dict(columnWidth=[dict(properties=dict(value=num(size)),selector=dict(metadata=ref(c))) for c,size in zip(cols,widths)],
                  grid=prop(rowPadding=num(2 if i==12 else 4),gridVertical=no,gridHorizontal=yes,gridHorizontalColor=color('#283550')),
                  columnHeaders=prop(fontColor=color(mint),backColor=color('#151F32'),fontFamily=s(font),fontSize=num(10),wordWrap=yes),
                  values=prop(fontColorPrimary=color(white),fontColorSecondary=color(white),backColorPrimary=color('#121D35'),backColorSecondary=color('#151F32'),fontFamily=s(font),fontSize=num(9 if i in (1,2,3,4,5,7,12) else 10),wordWrap=no),total=prop(totals=no))
            visual(typ,*bounds,dict(Values=cols[::-1] if fa else cols),opts,sort,descending=desc)
        elif typ=='donutChart':
            visual(typ,79,355,256,236,dict(Y=cols),dict(legend=off,labels=off,slices=prop(innerRadiusRatio=num(79)),
                dataPoint=[dict(properties=dict(fill=color(c)),selector=dict(metadata=ref(k))) for k,c in zip(cols,[violet,'#283550'])]))
            card('Glass FA Margin Focus' if fa else 'Margin Focus',117,443,180,51,19)
            card('Period',133,494,148,34,11,muted)
        else:
            axis=prop(show=yes,showAxisTitle=no,labelColor=color(muted),fontSize=num(10),gridlineColor=color('#283550'))
            colors=[mint,red] if i==10 and typ!='lineChart' else palette
            cat_axis=axis
            if i==10:
                cat_axis=prop(show=yes,showAxisTitle=no,labelColor=color(muted),fontSize=num(9),
                              minimumCategoryWidth=num(9),minCategoryWidth=num(9),maxMarginFactor=num(40))
            opts=dict(general=prop(responsive=no),categoryAxis=cat_axis,valueAxis=axis,
                legend=prop(show=yes,labelColor=color(white),showTitle=no,fontSize=num(10),position=s('Top')) if len(cols)>2 else off,
                labels=off,lineStyles=prop(strokeWidth=num(3),showMarker=yes if i in (0,12,14) else no,markerSize=num(5)),
                dataPoint=[dict(properties=dict(fill=color(c)),selector=dict(metadata=ref(k))) for k,c in zip(cols[1:],colors)])
            visual(typ,*bounds,dict(Category=cols[:1],Y=cols[1:]),opts,sort,descending=desc)

titles=['نمای مدیریتی','رشد فروش','جدول ماهانه'] if fa else ['Overview','Sales growth','Monthly detail']
for tab,key in enumerate(ids):
    page=definition/'pages'/key
    name=f'{lang}-{tab}.png'
    if kind:
        i=tabs[tab]
        titles=[cat.titles[t][0 if fa else 1] for t in tabs]
        render(fa,i,res/name,(kind,stamp,False))
    else:shutil.copyfile(root/'glass-art'/name,res/name)
    items.append(dict(name=name,path=name,type='Image'))
    image=dict(name=s(name),url=dict(expr=dict(ResourcePackageItem=dict(PackageName='RegisteredResources',PackageType=1,ItemName=name))),scaling=s('Fit'))
    write(page/'page.json',dict(name=key,displayName=titles[tab],width=1440,height=810,displayOption='FitToPage',
          objects=dict(background=prop(color=color('#080F20'),transparency=num(0),image=dict(image=image)))),'page/2.0.0')
    if kind:
        premium(i)
        continue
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
def helper_page(key,title,w,h,usage,params):
    name=key+'.png'
    items.append(dict(name=name,path=name,type='Image'))
    image=dict(name=s(name),url=dict(expr=dict(ResourcePackageItem=dict(PackageName='RegisteredResources',PackageType=1,ItemName=name))),scaling=s('Fit'))
    folder=definition/'pages'/key
    write(folder/'page.json',dict(name=key,displayName=title,width=w,height=h,displayOption='FitToPage',
          type=usage,visibility='HiddenInViewMode',objects=dict(background=prop(color=color('#0E172C'),transparency=num(0),image=dict(image=image))),**params),'page/2.0.0')
    return folder,res/name

if detail:
    i=1
    bound=dict(name='monthFilter',field=field(month),type='Categorical',howCreated='Drillthrough')
    binding=dict(name=drill_id,type='Drillthrough',parameters=[dict(name='invoiceMonth',boundFilter=bound['name'],fieldExpr=field(month),asAggregation=False)])
    page,path=helper_page(drill_id,'سود ماه انتخابی' if fa else 'Monthly profit drivers',1440,810,'Drillthrough',
                          dict(pageBinding=binding,filterConfig=dict(filters=[bound])))
    render(fa,i,path,(kind,stamp,True))
    premium(i,True)
for i in guides:
    canvas_width=540
    key=tooltip_id(i)
    page,path=helper_page(key,('راهنما | ' if fa else 'Guide | ')+titles[tabs.index(i)],540,310,'Tooltip',
                          dict(pageBinding=dict(name=key,type='Tooltip')))
    draw_guide(i,fa,path)
    card('Glass note '+str(i)+' '+lang,10,268,520,32,8,mint)

write(definition/'report.json',dict(settings=dict(useStylableVisualContainerHeader=True),themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport=ver,type='SharedResources'),
      customTheme=dict(name='Glass.json',reportVersionAtImport=ver,type='RegisteredResources')),
      resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=items)]),'report/3.5.0')
print(base)
