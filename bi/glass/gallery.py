"""Package reviewed Power BI canvas captures without application chrome."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
import shutil
local=Path('bi/local')
out=Path('artifacts/glass/review')
out.mkdir(parents=True,exist_ok=True)
for lang in ['fa','en']:
    pdf=Canvas(str(out/f'Atlas-{lang}.pdf'),pagesize=(1102,620),invariant=True)
    pdf.setTitle('Atlas BI 2.0 | '+lang.upper()+' | Power BI Desktop captures')
    pdf.setAuthor('Vahid Tajik')
    for num in range(1,16):
        slug='ops' if num==1 else f'{num:02}'
        src=local/f'{lang}-{slug}-canvas.jpg'
        assert ImageReader(str(src)).getSize()==(1102,620)
        if num in [1,7,13,14,15]:shutil.copyfile(src,out/f'{lang}-{slug}.jpg')
        pdf.drawImage(str(src),0,0,1102,620)
        pdf.bookmarkPage(slug)
        pdf.addOutlineEntry(['Overview','Drivers','Customers','Products','Sales team','Geography','Plan','Stock','Delivery','Year over year','Growth','Monthly','Forecast','RFM','Inactivity'][num-1],slug)
        pdf.showPage()
    pdf.save()
