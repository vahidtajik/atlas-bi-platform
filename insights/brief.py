"""Portable management brief from the checked aggregate release."""
import csv,json
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

root=Path('artifacts/insights')
def read(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

stats=json.loads((root/'results.json').read_text())
c=Canvas(str(root/'Atlas-Insights.pdf'),pagesize=(960,600),invariant=True)
c.setTitle('Atlas | Sales outlook and buyer activity')
ink,teal,muted,rule,coral='#142F43','#007866','#4E6778','#D4E1E3','#B24C32'
def text(x,y,s,size=12,color=ink,bold=False,right=False):
    c.setFillColor(HexColor(color))
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    (c.drawRightString if right else c.drawString)(x,600-y,str(s))

def line(x,y,r,b,color=rule,width=1):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x,600-y,r,600-b)

def page(n,title,deck):
    text(42,38,'ATLAS    /    WHOLESALE ANALYTICS',11,teal,True)
    text(918,38,'WIDE WORLD IMPORTERS     /     0'+str(n),10,muted,True,True)
    line(42,53,918,53)
    text(42,94,title,28,ink,True)
    text(42,120,deck,13,muted)
    line(42,548,918,548)
    text(42,572,'Microsoft WWI sample    /    Source currency excluding tax    /    Last invoice date 31 May 2016',10,muted)
    text(918,572,'ATLAS BI',10,teal,True,True)

def metric(x,label,value,caption):
    text(x,172,label,11,muted,True)
    text(x,210,value,29,teal,True)
    text(x,231,caption,11,muted)

rows=read('forecast')[-7:]
scores=sorted(read('models'),key=lambda r:float(r['validation_mae']))
assert scores[0]['model']==stats['model']=='Calendar ridge'
page(1,'How much should we plan for June?',
     'Use the calendar model as a planning estimate. Only six months were available for the final test.')
metric(42,'JUNE 2016 ESTIMATE',f"{float(rows[-1]['estimate']):,.0f}",'Actual sales are unavailable.')
metric(352,'WEIGHTED ABSOLUTE ERROR',f"{float(scores[0]['test_wape']):.2%}",'Prior-year baseline    5.34%')
metric(664,'MEAN ABSOLUTE ERROR',f"{float(scores[0]['test_mae']):,.0f}",'December 2015 through May 2016')
text(42,284,'Monthly net sales   /   millions',14,ink,True)
text(346,284,'Actual',11,ink,True)
text(411,284,'Forecast',11,teal,True)
for tick in [4,4.5,5]:
    y=468-(tick-4)*144
    line(75,y,467,y)
    text(62,y+4,f'{tick:.1f}',10,muted,False,True)
for col,color in [('actual',ink),('estimate',teal)]:
    prev=None
    for j,r in enumerate(rows):
        if not r[col]:continue
        x,y=83+62*j,468-(float(r[col])/1e6-4)*144
        if prev:line(*prev,x,y,color,2)
        c.setFillColor(HexColor(color))
        c.circle(x,600-y,3.8,stroke=0,fill=1)
        prev=(x,y)
for j,m in enumerate(['Dec','Jan','Feb','Mar','Apr','May','Jun']):
    text(73+62*j,493,m,10,muted)
text(512,284,'Model comparison   /   absolute error',14,ink,True)
for x,label in [(512,'METHOD'),(802,'VALIDATION'),(916,'TEST')]:
    text(x,322,label,10,muted,True,x!=512)
for j,r in enumerate(scores):
    y=352+j*34
    line(512,y-20,918,y-20)
    text(512,y,r['model'],12,teal if j==0 else ink,j==0)
    for x,k in [(802,'validation_mae'),(916,'test_mae')]:
        text(x,y,f'{float(r[k]):,.0f}',12,ink,j==0,True)
text(512,492,'Selection used June through November 2015 only.',11,muted)
text(512,511,'Each forecast uses sales available before the target month.',11,muted)
c.showPage()
page(2,'Sales depend on a broad customer base',
     'Review buyer groups before allocating retention spend. A missed month alone does not establish churn.')
metric(42,'BUYERS BEHIND 80% OF SALES',f"{stats['customers_to_80']} of {stats['buyers']}",'Ranked by net sales over the last 12 months')
metric(352,'NO PURCHASE NEXT MONTH',f"{stats['observed']:.2%}",'Across 3,952 buyer-months in the test set')
metric(664,'RANKING QUALITY',f"{stats['auc']:.3f} AUC",'Random ranking scores 0.500.')
text(42,284,'Buyer groups   /   June 2015 to May 2016',14,ink,True)
for x,label in [(42,'SEGMENT'),(247,'BUYERS'),(510,'SALES')]:
    text(x,315,label,10,muted,True,x!=42)
for j,row in enumerate(read('segments')):
    y=347+j*34
    value=float(row['sales'])/1e6
    text(42,y,row['segment'],12)
    text(247,y,row['buyers'],12,ink,False,True)
    line(273,y-4,273+9*value,y-4,teal,9)
    text(510,y,f'{value:.2f}M',12,ink,True,True)
line(551,275,551,507)
text(584,284,'Hold off on individual risk targeting',14,coral,True)
for j,s in enumerate(['Logistic regression barely improved the Brier score',
                      'over a constant probability (0.06355 vs 0.06367).',
                      'Lower scores indicate better probability estimates.',
                      '',
                      'Review the 86 high-value buyers with less recent',
                      'purchases against their normal ordering cycles.',
                      'Test any outreach against a control group.']):
    text(584,326+j*24,s,12,ink)
text(42,521,'Groups use recency, invoice frequency and total spend.',11,muted)
c.showPage()
c.save()
