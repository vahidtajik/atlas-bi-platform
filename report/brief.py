import csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from pathlib import Path
def data(path):
    with open(path,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
a=data('artifacts/months.csv')
products=data('data/raw/product.csv')
buyers=data('data/raw/customer.csv')
assert a[-1]['MonthKey']=='2016-05' and products[0]['product']=='73' and products[-1]['product']=='215'
c=Canvas('artifacts/Atlas.pdf',pagesize=(960,600),invariant=True)
c.setTitle('Atlas | Wholesale performance | May 2016')
ink='#152C40'; sub='#526678'; green='#007565'; red='#B4482B'; bg='#F1F5F7'; rule='#DCE5EA'
def box(x,y,w,h,color,r=0):
    c.setFillColor(HexColor(color));c.roundRect(x,600-y-h,w,h,r,fill=1,stroke=0)
def txt(x,y,t,size=11,color=ink,bold=False,right=False):
    c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    (c.drawRightString if right else c.drawString)(x,600-y,str(t))
def page(n,title,deck):
    box(0,0,960,600,bg);box(0,0,960,6,green)
    txt(35,35,'ATLAS    /    WHOLESALE ANALYTICS',11,green,True)
    txt(925,35,'MAY 2016     /     VS APRIL 2016',10,sub,True,True)
    txt(34,75,title,26,ink,True);txt(35,99,deck,12,sub)
    box(35,561,890,1,rule)
    txt(35,581,'Source   Microsoft Wide World Importers  /  Sample data  /  Invoice date  /  Amounts in source currency, excluding tax',9,sub)
    txt(925,581,f'0{n}    /    02',10,green,True,True)
def num(row,k):return float(row[k])
m,p=a[-1],a[-2]
s,g,k=num(m,'Sales'),num(m,'Profit'),num(m,'Invoices')
ds=s/num(p,'Sales')-1; dg=g/num(p,'Profit')-1
page(1,'Profit grew faster than sales',f'Sales rose {ds:.2%}. Gross profit rose {dg:.2%} as the business issued more invoices at a higher average value.')
for i,(label,v,hint) in enumerate([('NET SALES',f'{s:,.2f}',f'+{ds:.2%} month over month'),('GROSS PROFIT',f'{g:,.2f}',f'+{g-num(p,"Profit"):,.2f} vs April'),('GROSS MARGIN',f'{g/s:.2%}',f'+{100*(g/s-num(p,"Profit")/num(p,"Sales")):.2f} percentage points'),('INVOICES',f'{k:,.0f}',f'{s/k:,.2f} average invoice')]):
    x=35+i*225;box(x,123,215,100,'#FFFFFF',8);txt(x+14,148,label,10,sub,True);txt(x+14,181,v,22,ink,True);txt(x+14,206,hint,11,green)
box(35,238,574,250,'#FFFFFF',8);txt(51,265,'Sales and gross profit',15,ink,True)
txt(51,284,'Trailing 12 months   /   millions',10,sub)
for j,label in enumerate(['Sales','Profit']):
    box(447+j*71,257,10,10,[ink,green][j]);txt(461+j*71,266,label,10)
for j in range(7):
    y=452-25*j;box(77,y,510,.6,rule);txt(67,y+3,j,9,sub,right=True)
for i,r in enumerate(a[-12:]):
    x=85+42*i
    for j,key in enumerate(['Sales','Profit']):
        h=num(r,key)/40000;box(x+14*j,452-h,12,h,[ink,green][j])
    txt(x,469,['Jun','Jul','Aug','Sep','Oct','Nov','Dec','Jan','Feb','Mar','Apr','May'][i],9,sub)
box(623,238,302,250,ink,8)
txt(642,269,'What changed?',16,'#FFFFFF',True)
for i,(label,line) in enumerate([('Invoice volume','1,856 to 1,948   /   +92 invoices'),('Mean invoice','2,458.87 to 2,551.81   /   +3.78%'),('Illustrative margin target','49.15% vs 25%   /   +24.15 points')]):
    txt(642,307+i*58,label,11,'#8EE2CB',True);txt(642,327+i*58,line,12,'#FFFFFF')
txt(35,518,'Management question',12,green,True)
txt(35,540,'Which products offset the gains? Review both sides of the profit change before adjusting prices or inventory.',12)
c.showPage()
page(2,'Growth concealed losses on 87 products','Products with higher profit added 399,746.60. Declines absorbed 183,023.90, leaving a net gain of 216,722.70.')
for side,items in enumerate([products[-1:-6:-1],products[:5]]):
    x=35+450*side;color=[green,red][side];box(x,122,440,260,'#FFFFFF',8)
    txt(x+15,150,['Largest gains','Largest declines'][side],15,color,True)
    for i,r in enumerate(items):
        y=180+42*i;v=float(r['delta']);label=r['label']
        txt(x+15,y,label,10);txt(x+423,y,f'{v:+,.0f}',11,color,True,True)
        box(x+15,y+9,315,6,bg);box(x+15,y+9,315*abs(v)/39468,6,color)
txt(35,410,'Where to investigate',15,ink,True)
for i,(lead,body) in enumerate([('Product 73','Red toy coupe profit fell from 28,730 to 15,210. Check units sold and availability before offering a discount.'),('Product 215','Blue air cushion machine profit rose by 39,468. Confirm repeat demand with buyers before restocking.'),('Customer 816','Across all products, profit fell by 22,257 to zero. Check purchase timing. A single month cannot establish churn.')]):
    txt(35,438+31*i,lead,11,green,True);txt(148,438+31*i,body,10.7)
txt(35,541,'Each view explains the same total. Do not add product and customer changes together. The bars use a shared absolute scale.',10,sub)
c.save()
