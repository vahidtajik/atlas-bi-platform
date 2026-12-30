# Atlas Glass | Executive design review

The preview lives on feature/premium-glass-redesign. The baseline is a859da9. The original builders, models, jobs and release assets are unchanged.

## UI-001 inventory

Run `python -X utf8 bi/glass/inventory.py` against the generated reports. The audit checks each binding against the corresponding model.

| Per language | Pages | Visuals | Measures |
|---|---:|---:|---:|
| Import | 2 | 23 | 15 |
| AtlasProfit Live | 2 | 23 | 15 |
| AtlasOps Live | 10 | 95 | 32 |
| AtlasInsights Live | 3 | 16 | 19 |

There are 34 deployed page instances across eight builds. Each language has 15 distinct layout slots after counting the identical Import and AtlasProfit layouts once. Local staging copies Import, Live and Press are excluded. The two SSRS and offline render paths share the customer report and remain separate from Power BI.

## UI-002 and UI-003

AtlasGlass.json is a reusable theme. icons.py supplies nine SVG symbols. background.py draws the mirrored 1440 by 810 frame at twice the display resolution. The reference palette, wave, rounded translucent panels and soft gradients are static. Values, charts, slicers, tables and commentary are model-driven. The Persian headings use Vazirmatn with Noto Sans Arabic as a fallback. Numeric measures stay numeric. Persian card labels use additional formatted measures. Chart axes retain native formatting.

## UI-004 and UI-005

Use the existing AtlasProfit build input bi/local/deploy.json. From the repository root with PyQt5 available, run the following in Windows PowerShell with the existing SSMS client libraries.

~~~powershell
python bi/glass/background.py
python bi/glass/model.py
.\bi\glass\deploy.ps1
.\bi\glass\verify.ps1
python bi/glass/build.py --fa
python bi/glass/build.py
python bi/glass/check.py
~~~

Deploy once to an unused AtlasGlassPreview catalog. It inherits the local M snapshot and does not participate in the AtlasOps job. The three views reproduce the reference states of a single executive prototype. Open bi/local/Glass-FA/Atlas-Glass-FA.pbip and bi/local/Glass-EN/Atlas-Glass-EN.pbip with their sidecar folders. The selected month ends a six-month window. If multiple months are selected the latest wins. Clearing restores the latest sample month. Data through refers to the maximum invoice date, independent of last processing time.

## Observed locally

- Both executive pages opened with live SSAS data. English growth and detail views rendered using the native tabs.
- All six picker months passed 60 comparisons with the monthly controls, including gross margin change in percentage points and six plotted months per selection.
- Persian April selection updated values, signs, color, period and summary. Clearing the native slicer restored May.
- Structural checks passed on six pages for references, mirrored positions, canvas bounds, navigation destinations and reset action types. This does not verify every click or interaction.
- Historical prototype. See the [subsequent rollout](../../docs/glass.md). Sidebar Ctrl-click actions, formula tooltips, refresh timestamp, all filter combinations, service and PDF rendering, performance profiling and branch CI are outside this review. No custom visual was installed.
