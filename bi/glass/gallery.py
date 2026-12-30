"""Combine the two unfiltered native Desktop exports per language."""
from pathlib import Path
from pypdf import PdfReader, PdfWriter

local=Path('bi/local')
out=Path('artifacts/glass/review')
out.mkdir(parents=True,exist_ok=True)
titles={
    'en':['Overview','Drivers','Customers','Products','Sales team','Geography','Plan','Stock','Delivery','Year over year','Growth','Monthly','Forecast','RFM','Inactivity'],
    'fa':['فروش و سودآوری','عوامل تغییر سود','گروه‌های مشتری','کالا و تأمین‌کننده','عملکرد فروشندگان','جغرافیای فروش','برنامهٔ فرضی','تأمین موجودی','تحویل به‌موقع','رشد سالانه','روند و هدف سود','جدول ماهانه','پیش‌بینی فروش','رفتار خرید مشتری','آزمون عدم خرید']
}
def package(lang):
    pdf=PdfWriter()
    pdf.add_metadata({'/Title':'Atlas BI 2.0 | '+lang.upper(),'/Author':'Vahid Tajik'})
    for kind,count in [('Ops',12),('Insights',3)]:
        src=PdfReader(local/f'{lang.upper()}-{kind}.pdf')
        if len(src.pages)!=count:
            raise ValueError(f'Export only visible pages for {lang} {kind}')
        for page in src.pages:
            stream=page.get_contents()
            if stream is None or not stream.get_data() or not page.extract_text().strip():
                raise ValueError('Missing report content')
            i=len(pdf.pages)
            pdf.add_page(page)
            pdf.add_outline_item(titles[lang][i],i)
    path=local/f'Atlas-{lang}-review.pdf'
    pdf.write(path)
    check=PdfReader(path)
    assert len(check.pages)==len(check.outline)==15
    return path

if __name__=='__main__':
    import shutil
    files={lang:package(lang) for lang in titles}
    for lang,path in files.items():
        shutil.copyfile(path,out/f'Atlas-{lang}.pdf')
