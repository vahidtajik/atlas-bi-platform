"""Render only the static page frame at double density. All metrics are native visuals."""
import os,math
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PyQt5.QtCore import Qt,QRectF,QPointF
from PyQt5.QtGui import (QColor,QPainter,QImage,QGuiApplication,QFontDatabase,QFont,
                          QFontMetricsF,QLinearGradient,QRadialGradient,QPen,QBrush,QPainterPath)
from PyQt5.QtSvg import QSvgRenderer
from icons import theme,mint,blue,violet,gold,muted,svg,Path
app=QGuiApplication.instance() or QGuiApplication([])
fontdir=Path(os.environ.get('LOCALAPPDATA','.'))/'Microsoft/Windows/Fonts'
for f in [*fontdir.glob('Vazirmatn*.ttf'),*fontdir.glob('NotoSansArabic*.ttf')]:
    QFontDatabase.addApplicationFont(str(f))
arabic=next(x for x in ['Vazirmatn','Noto Sans Arabic','Tahoma','DejaVu Sans'] if x in QFontDatabase().families())
white=theme['foreground']
W,H=1440,810

def color(c,a=255):
    z=QColor(c)
    z.setAlpha(a)
    return z

def render(fa,tab,out,config=None):
    im=QImage(W*2,H*2,QImage.Format_RGB32)
    im.fill(QColor(theme['background']))
    p=QPainter(im)
    p.scale(2,2)
    p.setRenderHints(QPainter.Antialiasing|QPainter.TextAntialiasing)
    if not fa:
        p.translate(W,0)
        p.scale(-1,1)
    def rect(x,y,w,h,fill,r=0,pen=Qt.NoPen):
        p.setPen(pen)
        p.setBrush(QBrush(fill))
        p.drawRoundedRect(QRectF(x,y,w,h),r,r)
    def line(x,y,x2,y2,c,t=1):
        p.setPen(QPen(QColor(c),t,Qt.SolidLine,Qt.RoundCap))
        p.drawLine(QPointF(x,y),QPointF(x2,y2))
    def txt(x,y,s,size=16,c=white,bold=False,center=False):
        if isinstance(s,tuple):s=s[0 if fa else 1]
        f=QFont(arabic if fa and s!='ATLAS' else 'Segoe UI')
        f.setPixelSize(size)
        f.setBold(bold)
        p.setFont(f)
        p.setPen(QColor(c))
        w=QFontMetricsF(f).horizontalAdvance(s)
        p.save()
        p.translate(x,y)
        if not fa:p.scale(-1,1)
        p.drawText(QPointF(-w/2 if center else -w if fa else 0,0),s)
        p.restore()
    def icon(x,y,k,c):
        p.save()
        p.translate(x,y)
        if not fa:p.scale(-1,1)
        QSvgRenderer(svg(k,c)).render(p,QRectF(-12,-12,24,24))
        p.restore()
    def glow(x,y,r,c,a):
        g=QRadialGradient(x,y,r)
        g.setColorAt(0,color(c,a))
        g.setColorAt(1,color(c,0))
        p.fillRect(QRectF(x-r,y-r,2*r,2*r),g)
    def glass(x,y,w,h,tint=blue,r=22):
        g=QLinearGradient(x,y,x+w,y+h)
        edge=QLinearGradient(x,y,x+w*.35,y+h)
        for t,c,a in [(0,'#e1f3ff',27),(.47,tint,16),(1,'#10172d',136)]:
            g.setColorAt(t,color(c,a))
        for t,c,a in [(0,'#e3faff',81),(.6,'#cae5ff',19),(1,tint,63)]:
            edge.setColorAt(t,color(c,a))
        rect(x,y,w,h,g,r,QPen(QBrush(edge),1.2))
    glow(130,100,620,'#553bcb',97)
    glow(1040,165,540,'#087f85',86)
    glow(410,835,510,'#2536a5',60)
    for n in range(40):
        path=QPainterPath(QPointF(-5,90+n))
        path.cubicTo(225,192-n*3,280,-90+n*7,590,73+n*.8)
        path.cubicTo(800,204+n,900,-35+n*4,1205,82+n*1.4)
        p.setPen(QPen(color('#8abfff',14+int(14*math.cos(n*.16))),.9))
        p.drawPath(path)
    rect(1196,0,244,H,QColor(theme['backgroundLight']))
    for y in ([123,704] if config else [133,328,702]):line(1216,y,1420,y,'#283550')
    for a,b,u,v,c in [(1354,69,1375,27,mint),(1375,27,1397,69,mint),(1374,69,1384,50,blue),(1384,50,1405,69,blue)]:
        line(a,b,u,v,c,6)
    txt(1331,62,'ATLAS',28,white,True)
    txt(1398,106,('سامانهٔ هوش تجاری','Business intelligence'),15,muted)
    if config:
        from frames import frame
        frame(fa,tab,*config,txt,icon,glass,glow,rect,color)
        p.end()
        if not im.save(str(out)):raise IOError(out)
        return
    for j,(label,k) in enumerate(zip([('نمای مدیریتی','Overview'),('رشد فروش','Sales growth'),('جدول ماهانه','Monthly detail')],['grid','profit','table'])):
        y=150+j*56
        c=mint if j==tab else muted
        if j==tab:
            rect(1214,y,208,46,QColor('#15393f'),13)
            rect(1417,y+10,4,26,QColor(mint),2)
        txt(1358,y+29,label,17,c,j==tab)
        icon(1391,y+23,k,c)
    txt(1398,364,('ماه گزارش','Reporting month'),16,muted,True)
    glass(1218,631,200,45,mint,13)
    icon(1390,654,'reset',mint)
    txt(1362,660,('پاک کردن فیلترها','Reset filters'),15,mint,True)
    txt(1398,731,('پایان داده‌ها','Data through'),14,muted)
    txt(1398,787,'Wide World Importers',14,muted)
    txt(1158,56,[('فروش و سودآوری','Sales and profitability'),('تحلیل رشد فروش','Sales growth'),('جزئیات عملکرد','Monthly performance')][tab],32,white,True)
    txt(1158,90,('مقایسه با ماه قبل    •    مبالغ بدون مالیات','Month over month    •    Excluding tax'),16,muted)
    glass(34,31,195,53,blue,17)
    icon(201,57,'calendar',mint)
    for i,(c,k,s) in enumerate(zip([mint,blue,violet,gold],['sales','profit','ratio','invoice'],
        [('فروش خالص','Net sales'),('سود ناخالص','Gross profit'),('حاشیه سود','Gross margin'),('تعداد فاکتور','Invoices')])):
        x=892-i*286
        glow(x+210,151,150,c,24)
        glass(x,119,266,168,c)
        rect(x+207,133,40,40,color(c,27),13)
        icon(x+227,153,k,c)
        txt(x+193,160,s,18,white,True)
        rect(x+143,235,113,36,color(c,23),12)
    if tab!=2:
        glass(34,308,346,356,violet)
        glass(402,308,756,356,blue)
        txt(354,348,('حاشیه سود ناخالص','Gross margin'),20,white,True)
        txt(1128,348,('روند شش‌ماهه','Six-month trend') if tab==0 else ('رشد فروش ماهانه','Monthly sales growth'),20,white,True)
        if tab==0:
            txt(1128,376,('میلیون واحد پول مبدأ','Millions in source currency'),14,muted)
            for x,c,s in [(575,mint,('فروش خالص','Net sales')),(723,blue,('سود ناخالص','Gross profit'))]:
                rect(x,338,10,10,QColor(c),5)
                txt(x-9,349,s,15,muted)
        for x,c,s in [(331,violet,('سود ناخالص','Profit')),(183,'#64799e',('بهای تمام‌شده','Cost of sales'))]:
            rect(x,616,10,10,QColor(c),5)
            txt(x-7,626,s,15,muted)
    else:
        glass(34,308,1124,356,blue)
    glass(34,684,1124,99,mint)
    rect(1082,707,50,50,color(mint,23),15)
    icon(1107,732,'insight',mint)
    txt(1061,722,('در یک نگاه','Key insights'),18,mint,True)
    p.end()
    if not im.save(str(out)):raise IOError(out)

if __name__=='__main__':
    dest=Path('bi/local/glass-art')
    dest.mkdir(parents=True,exist_ok=True)
    for fa in (True,False):
        for tab in range(3):render(fa,tab,dest/f'{"FA" if fa else "EN"}-{tab}.png')
    print(arabic)
