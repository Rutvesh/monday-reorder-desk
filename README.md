# Monday Reorder Desk

An interactive purchasing review for **600 distinct SKUs**. Compare shortages, inspect recent sales and ask how much stock would still be needed if only part of the incoming supply arrived on time. No controls place orders or change the source data.

[Power BI report](outputs/Monday%20Reorder%20Desk%20-%20Ember.pbix) · [Offline dashboard](outputs/buyer_desk.html) · [Live dashboard](https://rutvesh.github.io/monday-reorder-desk/) · [Excel controls](outputs/reconciliation.xlsx) · [Editable Power BI project](powerbi/Monday%20Reorder%20Desk.pbip) · [SQL](sql/reorder.sql) · [Download release ZIP](dist/Monday-Reorder-Desk.zip)

![Power BI inventory overview: 600 SKUs, 186 alerts and a 16,869-unit shortage at 50% arrival](outputs/powerbi_overview.png)

## What the two sources show

| Scope | Distinct SKUs | At/below reorder level | Gap before incoming supply | Gap at 50% arrival | Gap at 100% arrival |
|---|---:|---:|---:|---:|---:|
| Microsoft Wide World Importers | 227 | 2 | 79 | 0 | 0 |
| Simulated textile catalogue | 373 | 184 | 24,471 | 16,869 | 10,095 |
| **Combined portfolio** | **600** | **186** | **24,550** | **16,869** | **10,095** |

The original 227 stock balances were not padded, duplicated or relabelled. Microsoft’s sample represents a fictional US wholesaler. The 373 additional SKUs, their sales and their POs are deterministic training scenarios, not Microsoft records or observations from a Surat business. The combined figures illustrate the workflow, not a real company’s buying requirements.

This is **historical demonstration data**: stock is a single snapshot and the sales window is **4–31 May 2016**. The dashboard labels that window rather than showing recent dates.

## Native Power BI board

Open [Monday Reorder Desk - Ember.pbix](outputs/Monday%20Reorder%20Desk%20-%20Ember.pbix) in Power BI Desktop. The standalone file opens on Inventory overview with cached data; no refresh is required. The report contains its data, the Ember canvas background and importable [Ember theme](design/ember-theme.json); it does not need external fonts, images, custom visuals, bookmarks, action buttons or a cloud account. The report adapts the SB Admin 2 board layout and PowerBI-ThemeTemplates formatting in a dark navy/ember palette. [Templates, exact revisions and licences](design/CREDITS.md).

The Ember board has four pages joined by a tab rail:

- **Inventory overview:** a *Priority focus* strip names the most urgent SKU; six KPI cards (600 SKUs checked, 186 threshold alerts, 24,550 gross target gap, 16,869 scenario gap at 50%, 3,78,050 open supply units, 3,29,399 units sold 28d); *Alerts by buyer action*, *Daily invoiced units* and *Alerts by stock condition* (share of flagged SKUs); *Open supply units* by buyer action (flagged only) and by data source; and a **Priority products** table sorted critical first and then by gross gap. Clicking a buyer-action bar filters the priority table and the trend line. A footer explains the KPI definitions and the scenario assumption.
- **Shortage queue:** limited to SKUs at or below reorder level (186). Cards cover Critical alerts (168), Attention alerts (18), Purchase now units (7,300), Scenario gap, Flagged open units (1,02,270) and Flagged coverage (3.0 days). The **Flagged products** table (Urgency, stock coverage, stock condition, on hand, reorder quantity, open PO units, gross gap, buyer action) filters the **Outstanding purchase lines** table. Right-click a SKU and choose **Drill through → Item inspection**.
- **Supply exposure:** Stock on hand, open supply units, flagged open units, open PO lines (274), not-received lines (83), partly-received lines (191) and 28-day sales; open supply by buyer action, data source and stock condition (all SKUs); and a **Purchase order lines** table with PO status. A note lists the fields the source does not contain (supplier, promised/ETA date, currency).
- **Item inspection:** arrive from a drillthrough or use the searchable product selector, stock condition, data source, on-time share, product and storage bin filters. *Product in focus*, five KPIs (stock on hand, open supply units, gross target gap, scenario gap, units sold 28d), the daily sales trend, a **Stock checkpoints** table (SKU, bin, urgency, coverage, reorder level, target stock) and a **Purchase evidence** table with order dates (not delivery promises).

Colours follow one rule: **red = critical stock risk, amber = needs attention, gold/teal = healthy or informational**. Urgency text values are `1 · Critical`, `2 · Attention`, `3 · Healthy`. Shared slicers (Data source, Buyer action, On-time share) are synchronized across pages. When the On-time share slicer shows **All**, calculations use the 50% default. Every counter and chart hover shows its exact value. The **Active filters** strip on each page lists the current selections. The queue page stays filtered to flagged SKUs when opened.

**Priority level** comes from stock urgency, not gap size: a flagged SKU is **Critical** when it is out of stock or has stock coverage under 7 days, otherwise **Attention**; unflagged SKUs are **Healthy**. **Stock condition** is Out of stock / Below reorder / At reorder / Above reorder. **Stockout risk** is Out of stock / Under 7 days / 7–14 days / 14+ days / No recent sales. **Buyer action** is blank for healthy SKUs (shown as “Healthy · above reorder level” in the offline dashboard); it is one of Confirm PO arrival (89), Review purchase (52) or Confirm ETA; review residual (45) for flagged SKUs.

For the editable project, keep the `.Report` and `.SemanticModel` folders beside the `.pbip`. The `powerbi/` folder holds the report definition JSON and the semantic model in both `model.bim` and TMDL format (`SemanticModel/definition/`). Desktop keeps a local data cache in `.pbi/cache.abf` so a Desktop-saved project reopens instantly; a fresh build loads the embedded sample with **Home → Refresh**. Use a fresh build directory to preserve manual edits.

**Try it in Desktop:**

1. On **Shortage queue**, select **Stock condition → Out of stock**. The queue shows **21** alerts. Clear the slicers, choose **Microsoft WWI**, and select the row for SKU **184**. Right-click → **Drill through → Item inspection** shows 38 on hand and 41,850 open units on PO **2074**. The order date is not an ETA.
2. On **Item inspection**, search **Product** for `Elastic webbing roll / Ivory / 25 mm`. SKU **10263** is Critical: 9 on hand, reorder level 128, target 384, stock coverage 0.61 days, gross gap 375, 186 open units on PO **70524**. At 50% arrival, 282 units remain; at 100%, 189 remain. Its buyer action is **Confirm ETA; review residual**.
3. Clear the product selection, then search **Storage bin** for `TX-11-22`. It finds the same SKU without a product selection.

Native previews: [Shortage queue](outputs/powerbi_queue.png) · [Supply exposure](outputs/powerbi_exposure.png) · [Item inspection](outputs/powerbi_inspection.png). [Offline dashboard preview](outputs/buyer_desk.png).

## Offline dashboard walkthrough

1. Open `outputs/buyer_desk.html` from the downloaded folder. No server or internet is required. Start at **50%**: 16,869 sellable units remain below target across flagged SKUs. Try **0%** and **100%**. Surplus for one product never covers a different product. The header states the historical window: 4 May 2016 – 31 May 2016.
2. In **Data source**, choose **Simulated textile**. Search `SKU 10263`. This SKU has 9 units on hand, a target of 384 and 186 units on open POs. The 375-unit gross gap falls to **282** at 50% arrival, or **189** at 100%. Open **Purchase evidence** before deciding what to order.
3. Choose **Microsoft WWI**, reset the queue and search `PO 2074`. SKU 184 has 38 cartons on hand and a 100-unit target. Its 62-unit gap is much smaller than its outstanding 41,850 units, but there is **no delivery promise**. Confirm the ETA rather than placing another order.
4. Switch between **7d** and **28d**. Hover over a date or focus the chart and use the arrow keys. **Daily values** exposes the same numbers without a chart. For SKU 184 the full window contains 1,975 invoiced units.

**Controls:** source selection updates portfolio totals and the queue. Alerts/all stock, search, action and sort narrow or order the queue only. The action filter and chips list only buyer actions present in the current scope. Search accepts product words, bin codes, `SKU 184`, `#184` or `PO 2074`. Pagination keeps long lists usable. Select a product for its stock, sales and open orders; healthy SKUs show “Healthy · above reorder level” instead of an empty action. System/light/dark themes and keyboard navigation work offline.

## Streamlit board

A second, interactive view of the same figures. It calls `build.load_snapshot` and `build.analyse`, so it reads the same SQL as the CSV, Excel and offline dashboard. Run from this folder:

```sh
python -m pip install streamlit altair pandas
streamlit run streamlit_app.py
```

The sidebar sets the **Data source** and the **Assumed on-time arrival** slider (0–100%). Below the KPI band and coverage bar are four tabs: **Review queue** (search, scope, buyer action, sort, Reset queue, click a row), **Item inspection** (facts, 7d/28d daily chart with hover, daily values table, purchase evidence), **How the gap moves** (gross gap by buyer action and portfolio daily sales) and **Purchase evidence** (every open PO line in scope, sorted by open units). Theme tokens live in `.streamlit/config.toml`.

## Excel controls

- In Excel, **Read me** shows the independent reconciliation status. Change the assumed on-time share in **B17**; **B18** totals the scenario gaps calculated on **Check**. Each SKU is compared to SQL on flag, gross gap, open units, full-arrival gap and 28-day sales. The **SQL** sheet is a comparison target, not the source of the Excel calculations. Filter the **Source** column to separate the original sample from the extension.

## Calculation and limits

- One stock row per business SKU. Join sales and purchases only after aggregation. Historical dimension versions are mapped to the original stable SKU before export.
- Flag when `on_hand <= reorder_level`. For flagged SKUs, `gross_gap = max(0, target_units − on_hand)`; otherwise the gap is zero.
- `open_units = (ordered_packs − received_packs) × units_per_pack` for outstanding purchase lines. Ordered dates are not ETAs.
- **Stock coverage (days)** = `round(on_hand × 28 / sales_28d, 2)`; blank when the SKU had no sales in the window. **Reorder quantity** = gross gap for flagged SKUs (0 for healthy). **PO status** is derived from the extract: Not received (nothing received) or Partly received; there is no open/closed status beyond this.
- **Priority level**: flagged and (on hand = 0 or coverage < 7 days) → Critical; other flagged → Attention; unflagged → Healthy. **Stockout risk**: Out of stock, Under 7 days, 7–14 days, 14+ days, No recent sales.
- For **each SKU**, `scenario_gap = max(0, gross_gap − floor(open_units × on_time_percentage / 100))`. Only then sum the gaps. The control assumes a share of open units is available in time; it does not predict whether or when a PO will arrive. A different assumption can be selected with the On-time share slicer (0, 25, 50, 75, 100%), default 50%.
- Sales cover 4–31 May 2016 inclusive. An absent SKU-day means zero invoiced units in this extract, not guaranteed zero demand. The stock fact has no observation timestamp. Counts are sellable units (such as one spool or one roll), not interchangeable metres, cash savings or a forecast.
- **Not in the source data, so not shown:** supplier name and supplier performance, promised/expected arrival date (only the order date exists), overdue status (needs an ETA), lead time (needs order and delivery dates), price/cost/currency and therefore inventory value or financial impact. The Supply exposure page states this in a note.

## Rebuild and verify

Python 3.11+, SQLite 3.37+ and `openpyxl` suffice for the offline build. From this folder:

```sh
python -m pip install -r requirements.txt
python build.py --out my-build
python -m unittest discover -s tests -v
```

The build creates the review CSV, Excel workbook, standalone HTML and editable Power BI definitions. Use a fresh output directory to retain personal edits. Excel recalculates on open. The Power BI PNGs show the native Desktop canvas; `buyer_desk.png` shows the offline browser dashboard. The PBIX is a Desktop export with cached data. After editing the report, refresh it and use **File → Save as → Power BI file (.pbix)** for a new portable copy.

Optional browser regression check (Chrome or Chromium; install `websocket-client` for this test only): `python tests/check_browser.py`. Pass `--chrome PATH` if needed or `--page my-build/outputs/buyer_desk.html` to check a fresh build.

## Verified results

Desktop Excel independently matched all 600 SQL rows. Browser interaction checks cover search, sorting, pagination, source/action filters, all five assumptions, mobile navigation and keyboard inspection of the sales trend. The standalone PBIX reopened from a folder containing only the PBIX, without refresh, on Inventory overview with cached KPIs. Its five arrival scenarios matched SQL (24,550; 20,680; 16,869; 13,121; 10,095 units). For the Ember board, a cache-free rebuild was refreshed in Desktop: DAX returned 600 / 186 / 24,550 / 16,869 / 10,095 (plus WWI 227 / 2 / 79 and 38 open lines, 41,850 open units, 1,975 units on PO 2074) and all four pages rendered without errors. Native checks covered the priority table sort (Urgency ascending, Gross gap descending), table total row hidden, stock-condition and buyer-action slicers, the 50% default and single-select on-time slicer, and drillthrough to Item inspection. The Desktop-saved project validated against 101 Microsoft JSON schema files (report) and 2 semantic-model files. DAX confirmed 16,800 SKU-day rows for the 28-day trend.

## Data provenance

- [Microsoft extract manifest](data/snapshot.json): original URLs, row counts and SHA-256 digests. `python tools/refresh_data.py --out fresh-microsoft` reproduces the four Microsoft Parquet inputs’ CSV extracts (optional `pyarrow`, internet required). [Microsoft sample project](https://github.com/microsoft/sql-server-samples/tree/master/samples/databases/wide-world-importers) and [upstream notice](MICROSOFT-LICENSE.txt).
- [Textile scenario manifest](data/textile_demo/manifest.json): generator seed, counts and digests. Run `python tools/textile_demo.py --out fresh-textile` to reproduce its 373 stock rows, 9,226 SKU-days with sales, and 265 purchase lines without internet. SKU and PO ranges are separate from Microsoft’s sample.
- `outputs/reorder_review.csv` contains all 600 decision rows and an explicit `source` column. No personal data, real merchant invoices, delivery promises or achieved business savings are claimed.
