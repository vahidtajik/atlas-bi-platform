# Atlas BI 2.0 | Premium Glass

[English walkthrough](../artifacts/glass/review/Atlas-en.pdf) · [مرور فارسی](../artifacts/glass/review/Atlas-fa.pdf) · [Build and controls](#build-and-controls)

The 15 views in each walkthrough come from Power BI Desktop connected to AtlasOps and AtlasInsights. Shared pages appear once. The PDFs combine native Power BI exports with bookmarks for the visible pages. They show the rows currently in view. Use the PBIP projects for further filtering. The original management and customer briefs remain available.

| Before | After |
|---|---|
| ![Original sales report](../artifacts/power-bi-canvas.jpg) | ![Operations dashboard](../artifacts/glass/review/en-ops.jpg) |

| English | فارسی |
|---|---|
| ![Scenario plan](../artifacts/glass/review/en-07.jpg) | ![برنامه فرضی](../artifacts/glass/review/fa-07.jpg) |
| ![Forecast](../artifacts/glass/review/en-13.jpg) | ![پیش‌بینی](../artifacts/glass/review/fa-13.jpg) |
| ![RFM and concentration](../artifacts/glass/review/en-14.jpg) | ![رفتار خرید](../artifacts/glass/review/fa-14.jpg) |
| ![Inactivity test](../artifacts/glass/review/en-15.jpg) | ![آزمون عدم خرید](../artifacts/glass/review/fa-15.jpg) |

## Reading the reports

Start with the May result. Open profit drivers, sort on profit change and inspect the underlying products. The next step is to check both unit volume and profit per unit in Products & suppliers. A change in the mix can affect margin without proving a price or cost cause.

| Each language | Before | Glass | Scope |
|---|---:|---:|---|
| Import | 2 | 4 | Embedded M snapshot |
| Live | 2 | 4 | AtlasProfit |
| Ops | 10 | 12 | AtlasOps, including the shared four sales pages |
| Insights | 3 | 3 | AtlasInsights |
| Total | 17 | 23 | 46 pages in eight projects |

- Ctrl-click a sidebar destination or reset button in Desktop edit mode. The first entry returns home. Page tabs are an alternative. Use dropdowns for a single month or a set of months. The four sales pages share month, product and customer selections. The other pages keep their own filters. Switch language by opening the matching project.
- Executive figures use the **last selected month**. Sales exclude tax and include credits. Invoice counts exclude credit notes. Margin is the ratio of totals. The ring is limited to margins between zero and one. For negative or out-of-range margins use the numeric card. The monthly table keeps the original measures including the scenario gap.
- Operational cards aggregate the selected period. Badges compare the final month with the immediately preceding calendar month. Rate changes use percentage points (pp). Other changes divide by the absolute prior value. Blank badges indicate an unavailable comparison. Sparks show up to six selected months. A single selection produces one point. Amber identifies contextual measures such as counts of late invoices where volume can affect interpretation.
- The 5% annual plan and the illustrative margin target are separate scenarios. Inventory has no historical series. Forecast errors describe the winner by validation MAE. June has no observed outcome. The concentration curve and 80% cutoff cover all cohorts. Holdout metrics describe the entire test even when the month chart is filtered.
- Processing times are Sales partition timestamps captured at build, not a live refresh monitor. Import shows the last invoice date. Refresh the metadata and rebuild after processing for updated labels.

### Trace a month

Right-click a point on the sales line in Import, Live or Ops. Choose **Drill through → Monthly profit drivers**. Sort by Profit Change to find declines. Back returns to the source selection. A blank change means the comparison is unavailable. The Insights model contains independent aggregates and has no invoice-level drillthrough.

![April drillthrough in Power BI Desktop](../artifacts/glass/review/drill.jpg)

### راهنمای سریع

از فروش و سودآوری شروع کنید. برای بررسی تغییر سود، کالا یا مشتری را انتخاب کنید و از منوی سمت راست به عوامل تغییر سود بروید. جدول ماهانه جزئیات فاکتور، رشد و فاصله از هدف فرضی را نشان می‌دهد. در حالت ویرایش دسکتاپ برای دکمه‌های منو و پاک‌کردن فیلترها از Ctrl همراه با کلیک استفاده کنید.

در صفحات عملیاتی مقدار اصلی مربوط به دورهٔ انتخابی است. فلش‌ها آخرین ماه را با ماه تقویمی پیش از آن مقایسه می‌کنند. pp یعنی واحد درصد. برای دیدن آخرین شش ماه، فیلتر ماه را پاک کنید. موجودی فقط آخرین وضعیت ثبت‌شده است. تاریخ پردازش هنگام ساخت گزارش ثبت شده و با تاریخ فاکتور تفاوت دارد. نسخهٔ دوم زبان را با بازکردن پروژهٔ هم‌نام انتخاب کنید.

روی یک نقطه از نمودار فروش راست‌کلیک کنید و از Drill through گزینهٔ «سود ماه انتخابی» را بزنید. «بازگشت» شما را به صفحهٔ مبدأ برمی‌گرداند. با نگه داشتن نشانگر روی مقدار کارت، تعریف چهار شاخص صفحه را ببینید. در نسخهٔ تحلیلی داده‌ها تجمیع شده‌اند و ریز فاکتور ندارند.

## Shared design

The 1440 × 810 frame is rendered at 2× density. [SVG paths](../bi/glass/icons.py), [frame renderer](../bi/glass/background.py), [layout](../bi/glass/frames.py) and [theme JSON](../bi/glass/AtlasGlass.json) are shared. Glass, glow and waves are static chrome. Native visuals query the model. The number cards in Persian use separate display expressions so source measures remain numeric. Some chart labels, dropdowns and badges follow Desktop locale.

| Role | Colors |
|---|---|
| Canvas, secondary, rail, card | #080F20 · #0B1120 · #0E172C · #151F32 |
| Series | #5BF3D5 · #8AAAFF · #C4A4FF · #FFD08A |
| Direction | #34D399 · #FF8DA6 |
| Primary, secondary, separators | #F6F9FF · #B2C2DC · #283550 |

English uses Segoe UI. Install Vazirmatn for Persian. Static text falls back to Noto Sans Arabic, Tahoma or DejaVu Sans. Desktop may substitute local fonts. Hover over a main KPI for the four definitions on that page. Numeric card formulas are also available as alternative text. The 28 tooltip pages and six drillthrough pages are hidden in reading mode. Desktop editors can see those helper tabs. Use the existing page tabs and slicers to switch views. There are no dynamic field parameters or Power BI bookmarks.

## Build and controls

Use the original [Import](build.md), [Live](live.md), [Ops](operations.md) and [analytics](insights.md) setup first. Keep generated projects under bi/local. On Windows use Python with PyQt5 and Windows PowerShell with SSMS 20 libraries. Close the generated projects before rebuilding. For the offline gallery, use Desktop to export the visible pages only with cleared filters. Save as FA-Ops.pdf, FA-Insights.pdf, EN-Ops.pdf and EN-Insights.pdf in bi/local. Install pypdf 6 and run python bi/glass/gallery.py. Render both PDFs before publishing.

~~~powershell
python bi/glass/overlay.py
# Validate query-scoped measures first.
.\bi\glass\publish.ps1
# Opt in to adding missing measures only. Conflicting definitions stop the run.
$env:ATLAS_ADD_GLASS = 'yes'
try { .\bi\glass\publish.ps1 } finally { Remove-Item Env:ATLAS_ADD_GLASS }
foreach ($kind in 'Import','Live','Ops','Insights') {
    python bi/glass/build.py --suite $kind --fa
    python bi/glass/build.py --suite $kind
}
python tests/glass.py
python bi/glass/audit.py
.\bi\glass\reconcile.ps1
~~~

Open the .pbip inside bi/local/Release/Premium-{FA,EN}-{Import,Live,Ops,Insights}. Keep both sidecar directories together. A rebuild archives the previous edition under bi/local/glass-backups. Without an existing Import cache use Refresh in Desktop. No customer extracts, workstation cache or database backups are published.

## Evidence and limits

- Structural audit covered 1,476 visual containers on 46 visible pages and 34 helper pages, 358 navigation buttons, 46 reset actions, six Back buttons, 126 slicers, original field coverage, mirrored geometry and Import model equivalence after removing additions. Overlapping positive and negative badge cards and the centered donut labels are intentional.
- Independent controls checked both sales catalogs over 41 months. Each passed 40 pairs × 9 comparisons and four aggregate checks. Five further checks covered forecast, errors and segmentation. A local ADOMD pass took 2.12 seconds, including connections. This is not a page load benchmark.
- Desktop review covered all Ops and Insights tabs in both languages and a Persian Import month change and clear. In English Live, drilling through April 2016 returned sales of 4,563,666.10 and 1,856 invoices. Back restored May. Reset cleared a May 2013 selection and restored the six-point chart. The sidebar opened monthly detail from profit drivers.
- [Performance Analyzer sample](../artifacts/glass/review/performance.jpg) from the Persian Ops overview before adding the helper pages. One visual refresh for the invoice sparkline took 1,966 ms, comprising 323 ms for DAX, 326 ms for display and 1,317 ms classified as Other. These measurements do not identify a bottleneck or measure full page latency.
- The audit checks each action type, click area, navigation destination and caption against the page order and checks the tooltip bindings. Manual Desktop testing sampled the different actions. It did not click every instance or cover all filter combinations. The hosted service and its font substitutions have not been tested.
