# کنترل کیفیت داده و گزارش

| کنترل | نتیجه |
|---|---|
| [تطبیق ماهانه](../artifacts/months.csv) | فروش، سود و تعداد فاکتور در هر ۴۱ ماه با نتایج مدل برابرند. |
| [بارگذاری مجدد](../ops/test.sql) | پس از اجرای مجدد و خطای عمدی، تعداد ۲۲۸٬۲۶۵ قلم و فروش ۱۷۲٬۲۶۱٬۳۴۱٫۲۰ حفظ شد. |
| [کنترل سنجه‌ها](../ops/verify.ps1) | مقایسهٔ سالانه برای ۲۹ ماه و جمع فروش برای پنج گروه‌بندی بررسی شد. |
| [کنترل گزارش‌ها](../tests/ops.py) | در هر زبان ۱۰ صفحه و ۹۵ ویژوال با اتصال یکسان به فیلدهای مدل ساخته شد. |

[تعریف شاخص‌ها](bi-001/kpi-dictionary.md) · [منبع داده](data_source.md) · [راهنمای آزمون](operations.md)

## Atlas BI 2.0 | Premium Glass

The [bilingual review](glass.md) covers 15 distinct views in each language. The shared sales pages retain the original fields. Desktop screenshots document Ops and Insights. A separate local audit checks all eight projects. The published DAX controls cover 41 months and the analytical holdout.

در بازطراحی، گزارش‌های اصلی و جریان پردازش حفظ شدند. کنترل ساختاری ۴۶ صفحه و ۷۳۳ مقایسهٔ عددی انجام شد. نسخهٔ تصویری برای مرور بدون دسترسی به سرور تهیه شده است.

### Desktop interaction checks

The [release build](glass.md) adds bilingual KPI tooltips and month-to-driver drillthrough. All 410 actions are checked against the generated PBIR. The Desktop walkthrough used April 2016 to verify filter propagation, Back, sidebar navigation and a separate reset test. The guide includes an invoice sparkline timing breakdown.
