from pathlib import Path
import json,sys
import shutil
fa='--fa' in sys.argv
lang='FA' if fa else 'EN'
labels=json.loads(Path('bi/locale_fa.json').read_text(encoding='utf8')) if fa else {}
ops='--ops' in sys.argv
insights='--insights' in sys.argv
if ops and insights:raise ValueError('Choose one report')
live=insights or ops or '--live' in sys.argv
edition=lang+('-Insights' if insights else '-Ops' if ops else '-Live' if live else '')
base=(Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else Path('bi/local'))/edition
if ops:
    from ops_pages import pages, translations
    if fa:labels.update(translations)
if insights:
    from insight_pages import draw, titles, translations
    if fa:labels.update(translations)
r=base/'Atlas.Report'
d=r/'definition'
def write(path,obj,schema=None):
    if schema:obj={'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+schema+'/schema.json',**obj}
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2),encoding='utf8')
write(base/('Atlas-'+edition+'.pbip'),dict(version='1.0',artifacts=[dict(report=dict(path='Atlas.Report'))],settings=dict(enableAutoRecovery=True)))
sm=base/'Atlas.SemanticModel'
if live:
    write(sm/'definition.pbism',dict(version='1.0',settings={}))
    write(sm/'modelReference.json',dict(version='2.0',connectionType='analysisServicesDatabaseLive',
          connectionString=r'Data Source=localhost\SQL2022;Initial Catalog='+('AtlasInsights' if insights else 'AtlasOps' if ops else 'AtlasProfit')+';Cube=Model',isMultiDimentional=False))
elif '--cache' in sys.argv:
    # Copy a saved, refreshed PBIP model from the same build for local delivery.
    src=Path('bi/local/Import/Atlas.SemanticModel')
    (sm/'.pbi').mkdir(parents=True,exist_ok=True)
    for name in ['definition.pbism','model.bim','.pbi/cache.abf']:
        shutil.copyfile(src/name,sm/name)
else:
    write(sm/'definition.pbism',dict(version='1.0',settings={}))
    db=json.loads(Path('bi/local/deploy.json').read_text())['create']['database']
    db['compatibilityLevel']=1600
    db['model']['defaultPowerBIDataSourceVersion']='powerBI_V3'
    write(sm/'model.bim',db)
ref=dict(byPath=dict(path='../Atlas.SemanticModel'))
write(r/'definition.pbir',dict(version='4.0',datasetReference=ref))
write(d/'version.json',dict(version='2.0.0'),'versionMetadata/1.0.0')
ver=dict(visual='1.8.91',report='2.0.91',page='1.3.91')
write(r/'StaticResources/RegisteredResources/Atlas.json',dict(name='Atlas',dataColors=['#007565','#223E58','#CE6945','#65B5AD'],foreground='#142D42',background='#FFFFFF',tableAccent='#007565'))
write(d/'report.json',dict(themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport=ver,type='SharedResources'),customTheme=dict(name='Atlas.json',reportVersionAtImport=ver,type='RegisteredResources')),resourcePackages=[dict(name='RegisteredResources',type='RegisteredResources',items=[dict(name='Atlas.json',path='Atlas.json',type='CustomTheme')])]),'report/3.5.0')
ids=['aa000000000000000001','aa000000000000000002']
if insights:ids=[f'bb{i:018d}' for i in range(1,4)]
if ops:ids.extend(f'aa{i:018d}' for i in range(3,11))
write(d/'pages/pages.json',dict(pageOrder=ids,activePageName=ids[0]),'pagesMetadata/1.0.0')
def lit(v):return dict(expr=dict(Literal=dict(Value=v)))
def string(x):return lit("'"+x+"'")
def color(x):return dict(solid=dict(color=string(x)))
def prop(**kw):return [dict(properties=kw)]
def field(x):
    t,k=x.split('.') if '.' in x else ('Sales',x)
    return {'Measure' if '.' not in x else 'Column':dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)}
def proj(x):
    p=dict(field=field(x),queryRef=x if '.' in x else 'Sales.'+x,nativeQueryRef=x.split('.')[-1])
    p['active']=True
    if fa:p['displayName']=labels.get(x.split('.')[-1],x)
    return p
def visual(typ,title,x,y,w,h,roles,sort=None,desc=False):
    global seq
    seq+=1
    name=f'{seq:020x}'
    title=labels.get(title,title)
    if fa:x=1360-x-w
    area=dict(background=prop(show=lit('true'),color=color('#FFFFFF'),transparency=lit('0D')),border=prop(show=lit('true'),color=color('#DBE5EB'),radius=lit('10L')),title=prop(show=lit('true'),text=string(title),fontColor=color('#193449'),fontSize=lit('12L'),alignment=string('right' if fa else 'left'),bold=lit('true')))
    opts={}
    if typ=='card':opts=dict(labels=prop(color=color('#007565'),fontSize=lit('21D'),labelDisplayUnits=lit('1D')),categoryLabels=prop(show=lit('false')))
    if typ=='slicer':opts=dict(data=prop(mode=string('Dropdown')),header=prop(show=lit('false')))
    if typ=='tableEx':
        cols=roles['Values']
        widths=[114,153,154,120,110,155,122,155,197] if len(cols)>4 else [265,120,120,116]
        if insights:widths=[138,172] if len(cols)==2 else [310]+[965//(len(cols)-1)]*(len(cols)-1)
        if ops and i>=2:widths=[340]+[945//(len(cols)-1)]*(len(cols)-1)
        opts['columnWidth']=[dict(properties=dict(value=lit(str(size)+'D')),selector=dict(metadata=proj(col)['queryRef'])) for col,size in zip(cols,widths)]
    query=dict(queryState={role:dict(projections=[proj(col) for col in cols]) for role,cols in roles.items()})
    if sort:query['sortDefinition']=dict(sort=[dict(field=field(sort),direction='Descending' if desc else 'Ascending')])
    v=dict(visualType=typ,visualContainerObjects=area,query=query,drillFilterOtherVisuals=True)
    if opts:v['objects']=opts
    write(pg/'visuals'/name/'visual.json',dict(name=name,position=dict(x=x,y=y,width=w,height=h,z=seq*1000,tabOrder=seq*1000),visual=v),'visualContainer/2.1.0')
seq=0
month='Calendar.MonthKey'
for i,n in enumerate(ids):
    pg=d/'pages'/n
    if insights:
        write(pg/'page.json',dict(name=n,displayName=labels.get(titles[i],titles[i]),width=1360,height=810,
              displayOption='FitToPage',objects=dict(background=prop(color=color('#EFF4F7'),transparency=lit('0D')))),'page/2.0.0')
        draw(i,visual)
        continue
    if i>=2:
        title,filters,metrics,dim,series,detail,rank=pages[i-2]
        caption=labels.get(title,title)
        write(pg/'page.json',dict(name=n,displayName=f'{i+1:02}   '+caption,width=1360,height=810,displayOption='FitToPage',objects=dict(background=prop(color=color('#EFF4F7'),transparency=lit('0D')))),'page/2.0.0')
        for j,col in enumerate(filters):
            visual('slicer',col.split('.')[-1],20+445*j,14,430,86,dict(Values=[col]))
        for j,k in enumerate(metrics):
            visual('card',k,20+j*334,112,318,100,dict(Values=[k]))
        trend=dim==month
        visual('lineChart' if trend else 'clusteredBarChart',title,20,225,1320,280,
               dict(Category=[dim],Y=series),dim if trend else series[0],not trend)
        visual('tableEx','Stock snapshot' if i==7 else 'Selected period',20,518,1320,274,
               dict(Values=detail),rank,True)
        continue
    write(pg/'page.json',dict(name=n,displayName=labels.get(['01   Performance','02   Profit drivers'][i],['01   Performance','02   Profit drivers'][i]),width=1360,height=810,displayOption='FitToPage',objects=dict(background=prop(color=color('#EFF4F7'),transparency=lit('0D')))),'page/2.0.0')
    visual('card',['ATLAS    /    Sales performance     •     WWI sample','ATLAS    /    Profit drivers     •     WWI sample'][i],20,14,450,96,dict(Values=['Period']))
    for j,(label,col) in enumerate([('Month',month),('Product','Product.ProductName'),('Customer','Customer.CustomerName')]):
        visual('slicer',label,484+286*j,14,282 if j==2 else 272,96,dict(Values=[col]))
    for j,(label,k) in enumerate([('Net sales','Sales Focus'),('Gross profit','Profit Focus'),('Margin','Margin Focus'),('Sales vs prior month','Sales MoM'),('Profit change','Profit Change')]):
        visual('card',label,20+j*267,125,252,110,dict(Values=[k]))
    if not i:
        visual('lineChart','Sales and profit   /   source currency excluding tax',20,250,845,284,dict(Category=[month],Y=['Net Sales','Gross Profit']),month)
        visual('lineChart','Margin and illustrative target',880,250,460,284,dict(Category=[month],Y=['Margin','Scenario Target']),month)
        visual('tableEx','Monthly figures    /    cards show the latest selected month',20,550,1320,240,dict(Values=[month,'Net Sales','Gross Profit','Margin','Invoices','Mean Invoice','Sales MoM','Profit Change','Gap pp']),month,True)
    else:
        for j,k in enumerate(['Product','Customer']):
            dim=k+'.'+k+'Name'
            visual('tableEx',k+'s    /    largest profit declines first',20+j*666,250,654,540,dict(Values=[dim,'Sales Focus','Profit Focus','Profit Change']),'Profit Change')
print(base)
