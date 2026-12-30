"""Static chrome shared by Power BI and the printable review."""
from catalog import *
from icons import mint,blue,violet,gold,muted,theme
white=theme['foreground']
palette=[mint,blue,violet,gold]
navicons='grid profit invoice table sales grid ratio table invoice profit profit table profit sales ratio'.split()
def frame(fa,i,kind,stamp,drill,txt,icon,glass,glow,rect,color):
    filters,metrics=spec(i)
    for j,key in enumerate(pages(kind)):
        y=131+j*37
        c=mint if key==i else muted
        if key==i:
            rect(1214,y,208,34,color('#15393f'),10)
            rect(1417,y+6,4,22,color(mint),2)
        icon(1395,y+17,navicons[key],c)
        txt(1371,y+22,titles[key],15,c,key==i)
    if not drill:txt(1408,594,label(filters[0],fa),14,muted,True)
    glass(1218,649,200,42,mint,13)
    icon(1390,670,'reset',mint)
    txt(1362,676,('بازگشت','Back') if drill else ('پاک کردن فیلترها','Reset filters'),15,mint,True)
    txt(1400,730,('پردازش فروش هنگام ساخت','Sales processed at build') if stamp else ('پایان داده‌ها','Data through'),14,muted)
    if stamp:txt(1400,754,stamp,16,mint,True)
    txt(1400,785,'WWI   /   '+kind,14,muted)
    txt(1158,51,titles[i],30,white,True)
    caption=('آخرین ماه انتخابی در برابر ماه قبل   •   بدون مالیات','Latest month vs previous month    •    Excluding tax') if metrics==focus else ('مجموع دوره   •   تغییر آخرین ماه نسبت به ماه قبل','Selected period    •    Badges compare the last month with its prior month')
    caption={7:('تصویر موجودی مستقل از تاریخ فروش','Stock snapshot independent of the sales period'),
             12:('آزمون شش‌ماهه و پیش‌بینی ژوئن ۲۰۱۶','Six holdout months and June 2016 projection'),
             13:('ژوئن ۲۰۱۵ تا مه ۲۰۱۶   •   منحنی تجمعی برای کل گروه‌ها','June 2015 – May 2016    •    Concentration covers all cohorts'),
             14:('شاخص‌های کل آزمون   •   بدون فاکتور در ماه بعد','Full holdout metrics    •    No invoice next month')}.get(i,caption)
    txt(1158,85,caption,15,muted)
    for j,k in enumerate([] if drill else filters[1:]):
        x=34+263*j
        glass(x,21,249,74,blue,15)
        txt(x+227,45,label(k,fa),14,mint,True)
    if drill:txt(398,61,('جزئیات ماه انتخابی','Selected month detail'),19,mint,True)
    if len(filters)==1:
        glass(34,30,225,53,blue,16)
        icon(228,56,'insight',mint)
        txt(202,62,('تحلیل پیشرفته','Advanced analytics'),16,white,True)
    for j,k in enumerate(metrics):
        x=892-286*j
        c=palette[j]
        glow(x+210,151,150,c,24)
        glass(x,119,266,168,c)
        rect(x+207,133,40,40,color(c,27),13)
        icon(x+227,153,['sales','profit','ratio','invoice'][j],c)
        title=label(basic[j] if metrics==focus else k,fa)
        txt(x+193,160,title,16 if len(title)>14 else 18,white,True)
        if timed(i):rect(x+143,235,113,36,color(c,23),12)
        else:
            tag={7:('آخرین موجودی','Stock snapshot'),12:('مدل منتخب','Selected model'),
                 13:('کل مشتریان','All buyers') if j==3 else ('گروه انتخابی','Selected cohorts'),
                 14:('کل دوره آزمون','Full holdout')}[i]
            txt(x+245,259,tag,15,c,True)
    for j,(x,y,w,h,t) in enumerate(panels(i)):
        glass(x,y,w,h,blue if j==0 else violet)
        txt(x+w-25,y+32,t,18,white,True)
    if i==0:
        for x,c,t in [(330,violet,('سود','Profit')),(183,'#64799e',('بهای تمام‌شده','Cost of sales'))]:
            rect(x,614,10,10,color(c),5)
            txt(x-7,625,t,15,muted)
    glass(34,684,1124,99,mint)
    rect(1082,707,50,50,color(mint,23),15)
    icon(1107,732,'insight',mint)
    txt(1061,722,('در یک نگاه','Key insights'),18,mint,True)
