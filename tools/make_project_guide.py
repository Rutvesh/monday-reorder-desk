"""Render the project guide and interview brief as a PDF (Chrome headless print)."""
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')

CSS = r"""
@page { size: A4; margin: 13mm 12mm 14mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10pt/1.45 'Segoe UI', system-ui, sans-serif; color: #16222e; background: #fff; }
h1, h2, h3, h4 { font-family: Bahnschrift, 'Segoe UI', sans-serif; margin: 0; line-height: 1.12; letter-spacing: -.01em; }
p { margin: 0 0 6pt; }
code, .mono { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 8.6pt; }
code { background: #eef2f5; padding: 0 3pt; border-radius: 2pt; color: #12212e; }
a { color: #b8432a; text-decoration: none; }
.pa { break-after: page; }
section.pa { break-after: auto; }
.avoid { break-inside: avoid; }

/* Cover */
.cover { background: #131C28; color: #F2F6FA; border-radius: 8pt; padding: 34pt 30pt 26pt; position: relative; overflow: hidden; min-height: 236mm; display: flex; flex-direction: column; }
.cover::before { content: ''; position: absolute; inset: 0 0 auto 0; height: 78pt; background: linear-gradient(90deg, #C24A2C, #7E2818); }
.cover::after { content: ''; position: absolute; left: 0; top: 78pt; bottom: 0; width: 12pt; background: linear-gradient(180deg, #F26B4B, #B8432A 22%, #5A2216); }
.cover .inner { position: relative; z-index: 1; margin-top: 86pt; display: flex; flex-direction: column; flex: 1; }
.kicker { text-transform: uppercase; letter-spacing: .14em; font-size: 8.5pt; font-weight: 600; color: #FF8A6A; }
.cover h1 { font-size: 44pt; margin: 10pt 0 8pt; color: #fff; letter-spacing: -.02em; }
.cover .sub { font-size: 15pt; color: #F2F6FA; max-width: 150mm; line-height: 1.35; }
.cover .lead { color: #A8B9C9; font-size: 10.5pt; margin-top: 14pt; max-width: 150mm; }
.cover .chips { display: flex; flex-wrap: wrap; gap: 6pt; margin-top: 22pt; }
.chip { border: 1px solid #2A3A50; background: #18222F; color: #F2F6FA; border-radius: 20pt; padding: 4pt 10pt; font-size: 8.6pt; }
.chip b { color: #FF8A6A; font-weight: 600; }
.cover .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8pt; margin-top: 26pt; }
.cover .stat { background: #18222F; border: 1px solid #2A3A50; border-top: 3px solid #F26B4B; border-radius: 5pt; padding: 10pt 11pt; }
.cover .stat b { display: block; font-family: Bahnschrift, 'Segoe UI', sans-serif; font-size: 22pt; color: #fff; line-height: 1.05; }
.cover .stat span { font-size: 8.4pt; color: #A8B9C9; }
.cover .foot { margin-top: auto; padding-top: 20pt; border-top: 1px solid #2A3A50; display: flex; justify-content: space-between; font-size: 8.8pt; color: #A8B9C9; }

/* Sections */
section { margin-bottom: 16pt; break-before: page; }
.sec-head { display: flex; align-items: center; gap: 9pt; border-bottom: 2pt solid #131C28; padding-bottom: 5pt; margin-bottom: 9pt; }
.sec-num { background: #F26B4B; color: #0E141C; font-family: Bahnschrift, sans-serif; font-weight: 700; font-size: 10.5pt; width: 22pt; height: 22pt; border-radius: 4pt; display: flex; align-items: center; justify-content: center; flex: none; }
.sec-head h2 { font-size: 16.5pt; }
.sec-head .hint { margin-left: auto; font-size: 8pt; color: #5c6c7c; text-transform: uppercase; letter-spacing: .08em; }
h3 { font-size: 11.4pt; margin: 10pt 0 4pt; color: #131C28; }
h4 { font-size: 9.8pt; margin: 8pt 0 3pt; color: #B8432A; text-transform: uppercase; letter-spacing: .05em; }

/* Blocks */
.lead-box { background: #f6f8fa; border-left: 4pt solid #F26B4B; padding: 9pt 12pt; border-radius: 0 4pt 4pt 0; margin: 6pt 0 9pt; }
.lead-box p:last-child { margin-bottom: 0; }
.note { background: #fff7f3; border: 1px solid #f2c9b8; border-radius: 4pt; padding: 8pt 11pt; font-size: 9pt; margin: 7pt 0; }
.good { background: #eef7f3; border: 1px solid #b6dccb; border-radius: 4pt; padding: 8pt 11pt; font-size: 9pt; margin: 7pt 0; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }
.grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8pt; }
.grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8pt; }
.box { border: 1px solid #d6dee5; border-radius: 5pt; padding: 9pt 11pt; background: #fff; }
.box h4 { margin-top: 0; color: #131C28; }
.box p:last-child { margin-bottom: 0; }
.kpi { border: 1px solid #d6dee5; border-top: 3px solid #F26B4B; border-radius: 5pt; padding: 8pt 10pt; background: #fff; }
.kpi b { display: block; font-family: Bahnschrift, sans-serif; font-size: 18pt; color: #131C28; line-height: 1.05; }
.kpi span { font-size: 8.2pt; color: #4d5d6d; }

table { width: 100%; border-collapse: collapse; margin: 6pt 0 8pt; font-size: 8.7pt; }
th { background: #131C28; color: #F2F6FA; text-align: left; padding: 4pt 6pt; font-weight: 600; font-size: 8.3pt; }
td { padding: 3.6pt 6pt; border-bottom: 1px solid #dde4ea; vertical-align: top; }
tr:nth-child(even) td { background: #f7f9fb; }
td.path { font-family: Consolas, monospace; font-size: 8pt; white-space: nowrap; }
td.num, th.num { text-align: right; }
tr.sub td { background: #e9eef3 !important; font-family: Bahnschrift, sans-serif; font-size: 8.4pt; letter-spacing: .05em; text-transform: uppercase; color: #131C28; padding-top: 5pt; }

pre { background: #131C28; color: #e6eef6; padding: 8pt 10pt; border-radius: 4pt; font: 8.2pt/1.45 Consolas, monospace; overflow: hidden; white-space: pre-wrap; margin: 5pt 0 8pt; }
pre .c { color: #8fa6ba; }
.flow-table th { font-family: Bahnschrift, sans-serif; font-size: 9pt; padding: 5pt 6pt; border-right: 3pt solid #F26B4B; vertical-align: middle; }
.flow-table th:last-child { border-right: 0; }
.flow-table .fn { display: inline-block; background: #F26B4B; color: #0E141C; border-radius: 3pt; font-weight: 700; font-size: 8pt; padding: 0 4pt; margin-right: 4pt; }
.flow-table td { font-size: 8pt; line-height: 1.38; border: 0; background: #f7f9fb !important; border-right: 1px solid #dde4ea; }
.flow-table td:last-child { border-right: 0; }
.flow-table code { display: block; background: none; padding: 0; margin-top: 4pt; font-size: 7.4pt; color: #B8432A; font-weight: 600; }
.flow { display: flex; align-items: stretch; gap: 0; margin: 8pt 0 10pt; }
.stage { flex: 1; border: 1px solid #d6dee5; border-top: 3pt solid #F26B4B; border-radius: 4pt; padding: 7pt 8pt; background: #fff; position: relative; }
.stage + .stage { margin-left: 12pt; }
.stage + .stage::before { content: '\25B6'; position: absolute; left: -11pt; top: 50%; transform: translateY(-50%); color: #F26B4B; font-size: 8pt; }
.stage b { display: block; font-family: Bahnschrift, sans-serif; font-size: 9pt; color: #131C28; margin-bottom: 2pt; }
.stage span { display: block; font-size: 7.9pt; color: #3d4d5d; }
.stage code { font-size: 7.4pt; }
.flow-arrow { text-align: center; color: #F26B4B; font-size: 12pt; margin: -4pt 0 4pt; }
ul.tight, ol.tight { margin: 3pt 0 8pt; padding-left: 16pt; }
ul.tight li, ol.tight li { margin-bottom: 2.4pt; }
.shots { display: grid; grid-template-columns: 1fr 1fr; gap: 8pt; }
.shot { border: 1px solid #d6dee5; border-radius: 4pt; overflow: hidden; background: #fff; }
.shot img { width: 100%; display: block; }
.shot .cap { padding: 4pt 7pt; font-size: 8.3pt; color: #3d4d5d; border-top: 1px solid #dde4ea; }
.shot .cap b { color: #131C28; }
.qa { border: 1px solid #d6dee5; border-radius: 5pt; padding: 8pt 11pt; margin-bottom: 6pt; break-inside: avoid; }
.qa .q { font-weight: 600; color: #131C28; font-size: 9.6pt; margin-bottom: 3pt; }
.qa .q::before { content: 'Q  '; color: #F26B4B; font-family: Bahnschrift, sans-serif; }
.qa .a { font-size: 9pt; }
.qa .a::before { content: 'A  '; color: #199e70; font-weight: 700; font-family: Bahnschrift, sans-serif; }
.toc { display: grid; grid-template-columns: 1fr 1fr; gap: 2pt 18pt; font-size: 9.6pt; margin-top: 6pt; }
.toc div { border-bottom: 1px dotted #c7d2db; padding: 4pt 0; display: flex; gap: 8pt; }
.toc b { color: #F26B4B; font-family: Bahnschrift, sans-serif; width: 15pt; flex: none; }
.toc span { color: #5c6c7c; margin-left: auto; font-size: 8pt; }
.pal { display: flex; gap: 4pt; flex-wrap: wrap; margin: 4pt 0 8pt; }
.sw { border-radius: 3pt; padding: 4pt 6pt; font-size: 7.3pt; color: #fff; font-family: Consolas, monospace; min-width: 54pt; }
.tag { display: inline-block; background: #18222F; color: #F2F6FA; border-radius: 3pt; padding: 1pt 5pt; font-size: 7.6pt; margin-right: 3pt; }
"""

HTML = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Monday Reorder Desk - Project Guide</title><style>@@CSS@@</style></head><body>

<div class="cover pa">
  <div class="inner">
    <div class="kicker">MSc Computer Science · Major Project · Project Guide &amp; Interview Brief</div>
    <h1>Monday Reorder Desk</h1>
    <div class="sub">An interactive purchasing review that shows a buyer <b>which SKUs are short, what is already on order, and how much stock would still be needed if only part of the open supply arrives on time.</b></div>
    <div class="lead">This guide explains the full project flow, every folder and file, the technologies used, the calculation logic, the QA evidence, and the interview-ready answers. Every number quoted in this document is taken from the verified project output and can be reproduced with the bundled snapshot.</div>
    <div class="chips">
      <span class="chip"><b>600</b> distinct SKUs</span>
      <span class="chip"><b>186</b> threshold alerts</span>
      <span class="chip"><b>24,550</b> units gross gap</span>
      <span class="chip"><b>16,869</b> units at 50% arrival</span>
      <span class="chip"><b>Power BI</b> Ember board</span>
      <span class="chip"><b>Offline</b> HTML dashboard</span>
    </div>
    <div class="stats">
      <div class="stat"><b>600</b><span>SKUs checked (227 original + 373 simulated)</span></div>
      <div class="stat"><b>186</b><span>At or below reorder level</span></div>
      <div class="stat"><b>274</b><span>Open purchase order lines (213 SKUs)</span></div>
      <div class="stat"><b>4</b><span>Linked Power BI report pages</span></div>
    </div>
    <div class="foot">
      <span>Upale Rutvesh · 25IC03CS039 · P. P. Savani University</span>
      <span>December 2026</span>
    </div>
    <div style="font-size:8pt;color:#A8B9C9;margin-top:10pt">Repository: <b>github.com/Rutvesh/monday-reorder-desk</b> &nbsp;·&nbsp; Live dashboard: <b>rutvesh.github.io/monday-reorder-desk/</b></div>
  </div>
</div>

<section class="avoid">
  <div class="sec-head"><div class="sec-num">0</div><h2>Contents</h2><div class="hint">read in order</div></div>
  <div class="toc">
    <div><b>01</b> Project pitch &amp; executive summary <span>problem, solution, result</span></div>
    <div><b>08</b> Offline buyer dashboard <span>single-file HTML</span></div>
    <div><b>02</b> Project flow, end to end <span>7 stages</span></div>
    <div><b>09</b> Excel controls &amp; reconciliation <span>independent check</span></div>
    <div><b>03</b> Data sources &amp; provenance <span>what is real, what is simulated</span></div>
    <div><b>10</b> Technologies used <span>why each one</span></div>
    <div><b>04</b> Calculation logic &amp; decision rules <span>formulas, edge cases</span></div>
    <div><b>11</b> File-by-file guide <span>every folder explained</span></div>
    <div><b>05</b> Deliverables &amp; screenshots <span>what the user gets</span></div>
    <div><b>12</b> Verification &amp; QA evidence <span>tests and checks</span></div>
    <div><b>06</b> Power BI Ember board <span>pages &amp; measures</span></div>
    <div><b>13</b> Rebuild, deploy &amp; publish <span>commands</span></div>
    <div><b>07</b> Design system &amp; colors <span>palette &amp; accessibility</span></div>
    <div><b>14</b> Interview question bank <span>18 likely questions</span></div>
  </div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">1</div><h2>Project pitch &amp; executive summary</h2><div class="hint">the 60-second answer</div></div>
  <div class="lead-box">
    <p><b>One line:</b> Monday Reorder Desk turns three raw tables — stock balances, daily sales and open purchase orders — into a single, explainable purchasing decision for every SKU, so a buyer places a new order only when an existing open PO cannot cover the gap.</p>
  </div>

  <h3>The problem</h3>
  <p>A purchasing team monitors hundreds of SKUs. Each Monday it must answer the same question: <b>what do we need to reorder right now?</b> Doing that from raw ERP extracts is slow and error-prone:</p>
  <ul class="tight">
    <li><b>Threshold alerts are noisy.</b> In the bundled portfolio 186 of 600 SKUs sit at or below their reorder level, so the raw list is long and not prioritized.</li>
    <li><b>Alert without supply context causes double ordering.</b> A SKU can look short while a large open purchase order is already on the way. Example: SKU 184 has a 62-unit gap but <b>41,850 units</b> open on PO 2074.</li>
    <li><b>Existing PO dates are order dates, not ETAs.</b> Treating an order date as a delivery promise hides the real risk of a late shipment.</li>
    <li><b>Three separate sources do not reconcile by eye.</b> Sales, stock and PO lines need to be aggregated per SKU before joining, otherwise a sale multiplies the PO balance and the numbers inflate.</li>
  </ul>

  <h3>The solution</h3>
  <div class="grid2">
    <div class="box"><h4>1 · One row per SKU</h4><p>A SQL view aggregates sales and open PO units per SKU first, then produces one row with stock, target, gross gap, open units, a threshold flag and a plain-language <b>buyer action</b>.</p></div>
    <div class="box"><h4>2 · Scenario thinking, not prediction</h4><p>A buyer chooses how much of the open supply they assume will arrive on time (0–100%). The gap is reduced per SKU only for flagged SKUs and never transfers surplus between products.</p></div>
    <div class="box"><h4>3 · Three delivery surfaces</h4><p>A native <b>Power BI report</b> (Ember theme, 4 pages), a <b>single-file offline HTML dashboard</b> and an <b>Excel workbook</b> whose formulas independently recalculate every row.</p></div>
    <div class="box"><h4>4 · Reproducible and honest</h4><p>Bundled snapshot with SHA-256 manifests, a one-command rebuild, tests, and explicit labeling of what is Microsoft sample data versus simulated textile training data.</p></div>
  </div>

  <h3>The result</h3>
  <div class="grid4" style="margin-top:5pt">
    <div class="kpi"><b>600</b><span>SKUs in the portfolio</span></div>
    <div class="kpi"><b>186</b><span>alerts at/below reorder level</span></div>
    <div class="kpi"><b>24,550</b><span>gross gap before open supply</span></div>
    <div class="kpi"><b>16,869</b><span>gap at 50% assumed arrival</span></div>
  </div>
  <p style="margin-top:7pt">At 100% arrival the gap falls to <b>10,095</b>; at 0% it stays <b>24,550</b>; at 25% it is <b>20,680</b>; at 75% it is <b>13,121</b>. Of the 186 flagged SKUs, the decision engine classifies <b>89</b> as <i>Confirm PO arrival</i> (11,703 units), <b>45</b> as <i>Confirm ETA; review residual</i> (5,547 units) and <b>52</b> as <i>Review purchase</i> (7,300 units).</p>
  <div class="good"><b>What it solves:</b> the buyer stops re-ordering SKUs that already have enough supply in transit, sees exactly which SKUs have no open supply at all, and gets an auditable number for the residual gap under an explicit assumption.</div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">2</div><h2>Project flow, end to end</h2><div class="hint">source to published dashboard</div></div>
  <table class="flow-table avoid" style="table-layout:fixed">
    <tr>
      <th><span class="fn">1</span>Source</th>
      <th><span class="fn">2</span>Load</th>
      <th><span class="fn">3</span>Analyse</th>
      <th><span class="fn">4</span>Package</th>
      <th><span class="fn">5</span>Power BI</th>
      <th><span class="fn">6</span>QA</th>
      <th><span class="fn">7</span>Publish</th>
    </tr>
    <tr>
      <td>Microsoft WWI sample (Parquet → CSV) + simulated textile catalogue (seed 60823).<code>data/</code></td>
      <td>CSV checked against row counts and SHA-256, loaded into in-memory SQLite.<code>build.py</code></td>
      <td>One SQL query aggregates sales and POs per SKU; derives flag, gap, buyer action.<code>sql/reorder.sql</code></td>
      <td>Writes review CSV, Excel workbook, offline HTML dashboard, Power BI project.<code>tools/</code></td>
      <td>Opened in Desktop, refreshed, saved as standalone Ember PBIX with cached data.<code>powerbi/</code></td>
      <td>Unit tests, schema validation, native reopen and interaction checks, file hashes.<code>tests/ · qa/</code></td>
      <td>Git repository, GitHub Pages live dashboard, release ZIP.<code>dist/ · docs/</code></td>
    </tr>
  </table>
  <div class="flow-arrow">▼</div>
  <pre><span class="c"># the whole offline build, from this folder</span>
python -m pip install -r requirements.txt
python build.py --out my-build        <span class="c"># writes reorder_review.csv, reconciliation.xlsx, buyer_desk.html, powerbi project</span>
python -m unittest discover -s tests -v
<span class="c"># prints: 600 SKUs; 186 alerts; gross gap 24550 units; gap if all outstanding supply arrives 10095 units.</span></pre>

  <table class="avoid">
    <tr><th style="width:25%">Stage</th><th style="width:33%">Input</th><th>Output / decision</th></tr>
    <tr><td>1 · Source data</td><td>Microsoft public Fabric tutorial Parquet files; deterministic textile generator</td><td><code>data/stock.csv</code>, <code>sales_daily.csv</code>, <code>open_po_lines.csv</code> + manifests with hashes</td></tr>
    <tr><td>2 · Load &amp; validate</td><td>Bundled CSV snapshot</td><td>In-memory SQLite 3.37+ <code>STRICT</code> tables with FK and CHECK constraints</td></tr>
    <tr><td>3 · Analyse</td><td><code>sql/reorder.sql</code> with <code>:as_of = 2016-05-31</code></td><td>600 rows: on hand, sales_28d, open_pos, open_po_units, flagged, gross_gap, gap_if_all_arrive, decision</td></tr>
    <tr><td>4 · Package</td><td>600 rows + raw source tables + 28-day sales history</td><td>CSV, XLSX, HTML dashboard, PBIP project (embedded import snapshot)</td></tr>
    <tr><td>5 · Power BI finish</td><td>Editable PBIP project (TMDL report + model)</td><td>Standalone <code>Monday Reorder Desk - Ember.pbix</code>, opens without refresh</td></tr>
    <tr><td>6 · Verify</td><td>All outputs</td><td>4 unit tests, 115 schema files, native KPI and interaction checks, hashes unchanged</td></tr>
    <tr><td>7 · Publish</td><td>Git repo</td><td><code>Rutvesh/monday-reorder-desk</code>, GitHub Pages from <code>docs/</code>, release ZIP</td></tr>
  </table>

  <h3>Why this order matters (talking point)</h3>
  <p>Analysis is written <b>once</b> in SQL and is the single source of truth. Every deliverable — CSV, Excel check sheet, HTML dashboard, Power BI model — is produced from the same query result, so the four surfaces cannot disagree. The Excel workbook then <b>recalculates independently</b> with its own formulas and is compared against SQL, which makes it a genuine reconciliation rather than a copy.</p>
</section>

<section>
  <div class="sec-head"><div class="sec-num">3</div><h2>Data sources &amp; provenance</h2><div class="hint">real sample vs simulation</div></div>
  <p>The portfolio combines two clearly separated sources. Nothing is relabelled or padded.</p>
  <table class="avoid">
    <tr><th>Source</th><th class="num">SKUs</th><th class="num">Alerts</th><th class="num">Gross gap</th><th>Nature</th></tr>
    <tr><td>Microsoft Wide World Importers (WWI)</td><td class="num">227</td><td class="num">2</td><td class="num">79</td><td>Public Microsoft Fabric tutorial sample (fictional US wholesaler)</td></tr>
    <tr><td>Simulated textile catalogue</td><td class="num">373</td><td class="num">184</td><td class="num">24,471</td><td>Deterministic generator, seed 60823; fictional textile packs/rolls</td></tr>
    <tr><td><b>Combined portfolio</b></td><td class="num"><b>600</b></td><td class="num"><b>186</b></td><td class="num"><b>24,550</b></td><td>Labeled per row in the <code>source</code> column</td></tr>
  </table>
  <div class="grid2">
    <div class="box"><h4>Microsoft extract</h4>
      <p>Four upstream Parquet tables (DimStockItem 672 rows, FactStockHolding 227, FactSale 228,265, FactPurchase 8,367) are extracted to three small CSVs: <code>stock.csv</code> 227 rows, <code>sales_daily.csv</code> 3,490 rows, <code>open_po_lines.csv</code> 9 rows. <code>data/snapshot.json</code> records every URL, row count and SHA-256 digest. Sales window: <b>4–31 May 2016</b> (28 days).</p></div>
    <div class="box"><h4>Textile simulation</h4>
      <p>Generated by <code>tools/textile_demo.py</code> with seed 60823: <code>stock.csv</code> 373 rows, <code>sales_daily.csv</code> 9,226 rows, <code>open_po_lines.csv</code> 265 rows. <code>data/textile_demo/manifest.json</code> stores seed, counts and digests. SKU and PO ranges are separate from Microsoft’s sample.</p></div>
  </div>
  <div class="note"><b>Honesty note (say this in an interview):</b> the 227 balances are Microsoft sample records. The 373 textile SKUs are training scenarios, not observations from a real Surat business. No personal data, real merchant invoices, delivery promises or achieved financial savings are claimed anywhere.</div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">4</div><h2>Calculation logic &amp; decision rules</h2><div class="hint">the math</div></div>
  <table class="avoid">
    <tr><th style="width:24%">Concept</th><th style="width:40%">Rule</th><th>Why</th></tr>
    <tr><td><b>Aggregate first</b></td><td><code>sales_28d = SUM(units)</code> per SKU in the 28-day window; <code>open_po_units = SUM((ordered_outers − received_outers) × units_per_outer)</code> per SKU for lines with <code>ordered &gt; received</code>.</td><td>Joining raw sales to raw PO lines <b>multiplies rows</b> (one sale × many PO lines). Aggregating each fact first keeps one row per SKU. Tested by <code>test_threshold_pack_conversion_and_no_join_multiplication</code>.</td></tr>
    <tr><td><b>Threshold flag</b></td><td><code>flagged = 1</code> when <code>on_hand &lt;= reorder_level</code>; else 0.</td><td>Matches the buyer’s “at or below reorder level” trigger.</td></tr>
    <tr><td><b>Gross gap</b></td><td>Flagged SKUs: <code>max(0, target_units − on_hand)</code>. Not flagged: 0.</td><td>The raw need if no open supply existed.</td></tr>
    <tr><td><b>Scenario gap</b></td><td>Per SKU: <code>max(0, gross_gap − floor(open_po_units × pct / 100))</code>, then sum.</td><td>Only part of open supply may arrive on time. Per-SKU floor prevents a surplus of one product covering another product’s gap.</td></tr>
    <tr><td><b>Gap if all arrive</b></td><td><code>max(0, gross_gap − open_po_units)</code>.</td><td>The optimistic floor: everything open arrives.</td></tr>
    <tr><td><b>Stock coverage (days)</b></td><td><code>round(on_hand × 28 / sales_28d, 2)</code>; blank when <code>sales_28d = 0</code>.</td><td>How long current stock lasts at the 28-day sales rate. 8 SKUs have no recent sales.</td></tr>
    <tr><td><b>Reorder quantity</b></td><td>Gross gap for flagged SKUs, 0 otherwise (portfolio sum 24,550).</td><td>Units to order now to reach target stock.</td></tr>
    <tr><td><b>Priority level</b></td><td>Flagged and (<code>on_hand = 0</code> or coverage &lt; 7 days) → Critical; other flagged → Attention; unflagged → Healthy. Display value: <code>1 · Critical</code>, <code>2 · Attention</code>, <code>3 · Healthy</code>.</td><td>Urgency by stock risk, not by gap size. Critical 168, Attention 18, Healthy 414.</td></tr>
    <tr><td><b>Stockout risk</b></td><td>Out of stock → No recent sales → Under 7 days → 7–14 days → 14+ days (first match).</td><td>All 600 SKUs: 21 / 6 / 167 / 73 / 333.</td></tr>
    <tr><td><b>PO status</b></td><td>Not received (received packs = 0) or Partly received.</td><td>83 / 191 open lines. There is no closed status beyond this extract.</td></tr>
    <tr><td><b>Stock condition</b></td><td>Out of stock (<code>on_hand = 0</code>), Below reorder (<code>on_hand &lt; reorder_level</code>), At reorder (<code>on_hand = reorder_level</code>), Above reorder.</td><td>Source-derived category column used for filtering in Power BI.</td></tr>
  </table>

  <h3>Buyer action (decision column)</h3>
  <table class="avoid">
    <tr><th>Condition (evaluated in order)</th><th>Decision text</th><th class="num">Flagged SKUs</th><th class="num">Gross gap</th></tr>
    <tr><td>not flagged</td><td>blank (healthy — displayed as “Healthy · above reorder level”)</td><td class="num">414 total rows</td><td class="num">—</td></tr>
    <tr><td>flagged and <code>gross_gap = 0</code></td><td>At target; no top-up</td><td class="num">0</td><td class="num">0</td></tr>
    <tr><td>flagged, no open units</td><td>Review purchase</td><td class="num">52</td><td class="num">7,300</td></tr>
    <tr><td>flagged, <code>open_po_units &lt; gross_gap</code></td><td>Confirm ETA; review residual</td><td class="num">45</td><td class="num">5,547</td></tr>
    <tr><td>flagged, <code>open_po_units &gt;= gross_gap</code></td><td>Confirm PO arrival</td><td class="num">89</td><td class="num">11,703</td></tr>
  </table>

  <h3>Worked examples (verified in the output)</h3>
  <div class="grid3">
    <div class="box"><h4>SKU 184 · WWI</h4><p>Shipping carton (Brown) 305 mm. On hand 38, reorder level 50, target 100. Open PO 2074: <b>41,850 units</b>. Gross gap 62 → <i>Confirm PO arrival</i>. Order date 2016-05-31 is <b>not an ETA</b>.</p></div>
    <div class="box"><h4>SKU 10263 · Textile</h4><p>Elastic webbing roll / Ivory / 25 mm, bin TX-11-22. On hand 9, reorder 128, target 384, coverage 0.61 days. Open units 186 (34×6 − 3×6 on PO 70524). Gross 375 → 50%: 282 → 100%: 189. <i>1 · Critical</i>, <i>Confirm ETA; review residual</i>; top priority row.</p></div>
    <div class="box"><h4>SKU 10183 · Textile</h4><p>Viscose lining roll / Teal / 10 m. On hand 72, reorder 75, target 255. Gross gap 183, open 198 → 0 at 100%. <i>Confirm PO arrival</i>.</p></div>
  </div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">5</div><h2>Deliverables &amp; screenshots</h2><div class="hint">what the user receives</div></div>
  <table class="avoid">
    <tr><th style="width:30%">Deliverable</th><th>What it is / why it exists</th></tr>
    <tr><td class="path">outputs/Monday Reorder Desk - Ember.pbix</td><td>Standalone Power BI report, 4 pages, dark Ember theme, cached import data; opens on Inventory overview without refresh.</td></tr>
    <tr><td class="path">outputs/Monday Reorder Desk - Loom.pbix</td><td>Earlier light-theme report kept for reference and the archive.</td></tr>
    <tr><td class="path">outputs/Monday Reorder Desk.pbix</td><td>The original two-page report, preserved unchanged (hash 20e70443…).</td></tr>
    <tr><td class="path">outputs/buyer_desk.html</td><td>Single-file offline dashboard (works with no server or internet); same snapshot embedded as JSON.</td></tr>
    <tr><td class="path">outputs/reconciliation.xlsx</td><td>Excel workbook with Read me, Check sheet with live formulas and a SQL comparison sheet.</td></tr>
    <tr><td class="path">outputs/reorder_review.csv</td><td>All 600 decision rows with explicit <code>source</code> column.</td></tr>
    <tr><td class="path">outputs/powerbi_*.png · buyer_desk.png</td><td>Native preview screenshots for the README and this guide.</td></tr>
    <tr><td class="path">outputs/ … dist/Monday-Reorder-Desk.zip</td><td>Release archive containing the whole project (combine both).</td></tr>
    <tr><td class="path">docs/index.html</td><td>Copy of the offline dashboard served as the GitHub Pages site.</td></tr>
  </table>
  <div class="shots">
    <div class="shot"><img src="@@ROOT@@/outputs/powerbi_overview.png"><div class="cap"><b>Inventory overview</b> · Priority focus strip, 6 KPI cards, share bars, daily trend, priority table sorted by urgency with data bars.</div></div>
    <div class="shot"><img src="@@ROOT@@/outputs/powerbi_queue.png"><div class="cap"><b>Shortage queue</b> · flagged SKUs only, Critical/Attention/coverage cards, stock-condition slicer, flagged products table and outstanding purchase lines.</div></div>
    <div class="shot"><img src="@@ROOT@@/outputs/powerbi_exposure.png"><div class="cap"><b>Supply exposure</b> · committed open supply by buyer action, source and condition; PO status table; “data not in source” note.</div></div>
    <div class="shot"><img src="@@ROOT@@/outputs/powerbi_inspection.png"><div class="cap"><b>Item inspection</b> · one SKU: stock checkpoints, 28-day sales trend, purchase evidence with order dates (not ETAs).</div></div>
  </div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">6</div><h2>Power BI Ember board</h2><div class="hint">native report design</div></div>
  <p>The report is a <b>native Power BI implementation</b> — no custom visuals, no external images, no cloud account. Layout adapts the SB Admin 2 left rail and KPI row; visual defaults adapt PowerBI-ThemeTemplates; palette and interactions are original (see <code>design/CREDITS.md</code>).</p>

  <h3>Pages and interactions</h3>
  <table class="avoid">
    <tr><th style="width:18%">Page</th><th>Contents and interaction</th></tr>
    <tr><td><b>Inventory overview</b></td><td><i>Priority focus</i> strip (top SKU, urgency, gap, open units, buyer action, coverage), six KPI cards (600 SKUs checked · 186 threshold alerts · 24,550 gross target gap · 16,869 scenario gap at 50% · 3,78,050 open supply units · 3,29,399 units sold 28d), <i>Alerts by buyer action</i>, <i>Daily invoiced units</i> (4–31 May 2016) and <i>Alerts by stock condition</i> share bars (clicking a buyer-action bar filters the table and trend), open supply by action and source, <b>Priority products</b> table sorted Urgency first then Gross gap (data bars, total row hidden), Active-filters strip and footer explaining KPI definitions, scenario logic and the red/amber/green urgency rule.</td></tr>
    <tr><td><b>Shortage queue</b></td><td>Limited to flagged SKUs. Cards: Critical alerts 168, Attention alerts 18, Purchase now units 7,300, Scenario gap, Flagged open units 102,270, Flagged coverage 3.0 days. Stock-condition slicer narrows the <i>Flagged products</i> table (Urgency, coverage, condition, on hand, reorder quantity, open PO units, gross gap, buyer action), which filters <i>Outstanding purchase lines</i>. Right-click a SKU → Drill through → Item inspection.</td></tr>
    <tr><td><b>Supply exposure</b></td><td>Stock on hand, open supply units, flagged open units, 274 open PO lines, 83 not received, 191 partly received, 28-day sales; open supply by action/source/condition; sorted <i>Purchase order lines</i> table with PO status; note of fields absent from the source (supplier, ETA, currency).</td></tr>
    <tr><td><b>Item inspection</b></td><td>Drillthrough target plus searchable product, bin, condition, source and on-time slicers. <i>Product in focus</i> card, five KPIs, sales trend, <i>Stock checkpoints</i> (SKU, bin, urgency, coverage, reorder level, target stock) and <i>Purchase evidence</i> with order dates (not delivery promises). No bookmarks or action buttons — hover tooltips and the Active-filters strip give context.</td></tr>
  </table>

  <h3>Model (TMDL semantic model)</h3>
  <div class="grid2">
    <div class="box"><h4>Tables</h4><p><b>Inventory</b> (19 data columns plus calculated <i>Stock condition</i> and <i>Urgency</i>), <b>Outstanding supply</b> (7 data columns plus calculated <i>Open units</i> and <i>PO status</i>), <b>Daily sales</b> (SKU, Day, Units; measure Invoiced units), <b>Arrival assumption</b> (0, 25, 50, 75, 100%). Two many-to-one relationships on SKU. 16,800 SKU-day rows (600 × 28).</p></div>
    <div class="box"><h4>DAX measures (25)</h4><p>Inventory: SKUs checked · Threshold alerts · Gross target gap · Gap after all arrivals · Scenario gap · Stock on hand · Open supply units · Units sold 28d · Open PO lines · SKUs with open supply · Flagged open units · Largest gap SKU · Share of alerts (%) · Critical alerts · Attention alerts · Healthy SKUs · Out of stock SKUs · Flagged coverage (days) · Purchase now units · Not received lines · Partly received lines · Priority focus · Active filters · Product in focus. Daily sales: Invoiced units.</p></div>
  </div>
  <pre><span class="c">-- Scenario gap: per-SKU floor, then sum</span>
Scenario gap =
VAR Pct = SELECTEDVALUE('Arrival assumption'[On-time share (%)], 50)
RETURN SUMX('Inventory', MAX(0, 'Inventory'[Gross gap] - INT('Inventory'[Open PO units] * Pct / 100)))</pre>

  <h3>Editable project vs standalone PBIX</h3>
  <p><code>powerbi/</code> is the editable <b>TMDL</b> project generated by <code>build.py</code> (<code>Monday Reorder Desk.pbip</code>, <code>.Report</code>, <code>.SemanticModel</code> with <code>model.bim</code> and <code>definition/</code> TMDL). Desktop keeps a local data cache <code>.pbi/cache.abf</code> so a Desktop-saved project reopens instantly. The standalone <code>outputs/Monday Reorder Desk - Ember.pbix</code> is the Desktop export with cached data; it needs no project folder.</p>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">7</div><h2>Design system &amp; colors</h2><div class="hint">Ember palette</div></div>
  <p>Dark board on the Ember palette: gold <code>#E0A63F</code> and teal <code>#58A39B</code> on dark slate surfaces (<code>#10151C</code> ground, <code>#151C26</code> panel, <code>#19212C</code> card, <code>#26323F</code> edge), with a red / amber / green status trio (red <code>#E5484D</code> critical stock risk, amber <code>#E0A63F</code> needs attention, green <code>#3FB950</code> healthy inventory). Every filter color is paired with a text label, so color is never the only cue.</p>
  <div class="pal">
    <span class="sw" style="background:#10151C">#10151C ground</span>
    <span class="sw" style="background:#151C26">#151C26 panel</span>
    <span class="sw" style="background:#19212C">#19212C card</span>
    <span class="sw" style="background:#1B2430">#1B2430 head</span>
    <span class="sw" style="background:#26323F">#26323F edge</span>
    <span class="sw" style="background:#E0A63F">#E0A63F gold</span>
    <span class="sw" style="background:#58A39B">#58A39B teal</span>
    <span class="sw" style="background:#E5484D">#E5484D red · critical</span>
  </div>
  <table class="avoid">
    <tr><th>Dimension / role</th><th>Color</th><th>Where</th></tr>
    <tr><td>Gold (primary accent)</td><td>Gold <code>#E0A63F</code></td><td>Title, selected tabs, data bars, alerts KPIs</td></tr>
    <tr><td>Teal (secondary)</td><td>Teal <code>#58A39B</code></td><td>Open supply, secondary series, informational cards</td></tr>
    <tr><td>Critical stock risk</td><td>Red <code>#E5484D</code></td><td>Critical alerts card, urgency accents</td></tr>
    <tr><td>Needs attention</td><td>Amber <code>#E0A63F</code></td><td>Attention alerts card</td></tr>
    <tr><td>Healthy inventory</td><td>Green <code>#3FB950</code></td><td>Healthy SKUs, healthy urgency rows</td></tr>
    <tr><td>Muted text</td><td><code>#96A4B3</code> / <code>#67747F</code></td><td>Captions, axis labels, footers</td></tr>
  </table>
  <p>The Ember wallpaper <code>design/ember-canvas.png</code> is generated by <code>design/make_ember_canvas.py</code> (warm ember header/rail, dark slate body, woven thread motif, no baked text or data) and embedded in the report. <code>design/ember-theme.json</code> is an importable native theme with the same tokens.</p>
</section>

<section>
  <div class="sec-head"><div class="sec-num">8</div><h2>Offline buyer dashboard</h2><div class="hint">no server, no internet</div></div>
  <p><code>outputs/buyer_desk.html</code> is a single self-contained file: HTML template + inline CSS (<code>tools/preview.html</code>, <code>tools/desk.css</code>) + vanilla JavaScript (<code>tools/desk.js</code>) + the snapshot JSON embedded in a <code>&lt;script type="application/json"&gt;</code> block.</p>
  <div class="grid2">
    <div class="box"><h4>Features</h4>
      <ul class="tight"><li>Source selector: Combined / Microsoft WWI / Simulated textile — updates KPIs and queue.</li><li>Five arrival assumptions 0–100% as radio buttons.</li><li>Review queue: alerts/all stock, search by name, SKU, bin or PO, buyer action filter, sort (gross gap, scenario gap, sales, SKU), pagination.</li><li>Inspector: on hand, reorder level, target, open PO units, gross and scenario gap, PO evidence list, 28-day daily sales SVG chart with 7d/28d toggle, hover and arrow-key inspection, “Daily values” table.</li></ul></div>
    <div class="box"><h4>Accessibility &amp; UX</h4>
      <ul class="tight"><li>Semantic HTML, <code>aria-pressed</code>, <code>aria-live</code>, skip link, focus-visible styles, keyboard-operable chart as <code>role="slider"</code>.</li><li>System / Light / Dark theme toggle saved to <code>localStorage</code>.</li><li>Mobile layout under 760 px with back button to queue.</li><li>No external fonts, images or scripts; works from a USB stick.</li></ul></div>
  </div>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">9</div><h2>Excel controls &amp; reconciliation</h2><div class="hint">independent second opinion</div></div>
  <ul class="tight">
    <li><b>Read me</b> sheet: explanation and the overall reconciliation status.</li>
    <li><b>Check</b> sheet: every SKU is recalculated with its own Excel formulas (flag, gross gap, open units, full-arrival gap, 28-day sales) from the raw source tables on the source sheets. Cell <b>B17</b> lets the user change the assumed on-time share; <b>B18</b> totals the scenario gaps.</li>
    <li><b>SQL</b> sheet: the SQL result copied as a comparison target — <b>not</b> the source of the Excel calculations. This makes the comparison meaningful.</li>
    <li>Filter the <b>Source</b> column to separate Microsoft sample rows from the textile simulation.</li>
  </ul>
  <p>Desktop Excel recalculated the workbook and matched all 600 SQL rows.</p>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">10</div><h2>Technologies used</h2><div class="hint">and why</div></div>
  <table class="avoid">
    <tr><th style="width:22%">Technology</th><th style="width:36%">Used for</th><th>Why this choice</th></tr>
    <tr><td><b>Python 3.11</b> (stdlib)</td><td>Build pipeline, tests, generators: <code>sqlite3</code>, <code>csv</code>, <code>json</code>, <code>hashlib</code>, <code>zipfile</code>, <code>argparse</code>, <code>unittest</code>, <code>pathlib</code></td><td>Zero-install on any lab machine; one command rebuild; only third-party runtime dependency is <code>openpyxl</code>.</td></tr>
    <tr><td><b>SQLite 3.37+</b></td><td>In-memory relational database with <code>STRICT</code> tables</td><td>Exact SQL semantics offline, no server; STRICT + FK + CHECK constraints reject bad rows at load time.</td></tr>
    <tr><td><b>SQL (CTEs)</b></td><td><code>sql/reorder.sql</code> — one query, one row per SKU</td><td>Set-based, auditable, portable to any SQL engine; aggregation before join prevents fan-out.</td></tr>
    <tr><td><b>Power BI Desktop 2.150</b></td><td>Native report, PBIP/PBIR/TMDL project format</td><td>Industry BI tool; PBIP text format lets reports be generated and version-controlled in Git.</td></tr>
    <tr><td><b>DAX</b></td><td>25 measures incl. scenario gap, share of alerts, Critical alerts, Attention alerts, Flagged coverage (days), Priority focus, Active filters</td><td>Filter-context-aware calculations that respond to every slicer and cross-filter.</td></tr>
    <tr><td><b>Power Query M</b></td><td>Embedded tables with <code>Table.FromRows</code> + <code>Binary.FromText</code> (deflate + base64)</td><td>Data lives inside the project; opens without any external file or gateway.</td></tr>
    <tr><td><b>HTML5 / CSS3 / vanilla JS</b></td><td>Offline dashboard, SVG line chart, ARIA, <code>localStorage</code>, <code>Intl.DateTimeFormat</code></td><td>No framework, no CDN, no build step; the HTML file is the app.</td></tr>
    <tr><td><b>openpyxl</b></td><td>Excel workbook with formulas, fills and conditional formatting</td><td>Real Excel formulas (not static values) make the workbook an independent check.</td></tr>
    <tr><td><b>Pillow · pyarrow (optional)</b></td><td>Ember canvas rendering; refresh_data.py reading Parquet</td><td>Canvas is generated code, not a stock image; Parquet decode only needed to re-extract Microsoft data.</td></tr>
    <tr><td><b>QA tooling</b></td><td>pywin32 + comtypes (Windows UI Automation), WebView2 remote debugging (CDP over websocket), <code>referencing</code>/jsonschema, Chrome headless, PyMuPDF for checking</td><td>Automates the real Power BI Desktop: isolated profile, click visuals, read KPI text, validate JSON against Microsoft schemas, export PBIX.</td></tr>
    <tr><td><b>Git · GitHub · GitHub Pages</b></td><td>Source control, public repo, live dashboard from <code>/docs</code></td><td>Professional delivery, version history, shareable live link.</td></tr>
  </table>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">11</div><h2>File-by-file guide</h2><div class="hint">what each file is and why it exists</div></div>
  <table>
    <tr><th style="width:27%">Path</th><th>Purpose / why it is there</th></tr>
    <tr class="sub"><td colspan="2">Root</td></tr>
    <tr><td class="path">README.md</td><td>Project overview, verified results, walkthroughs, links (report, live dashboard, release ZIP).</td></tr>
    <tr><td class="path">build.py</td><td>One-command offline build: loads snapshot into SQLite, runs the SQL, writes all outputs, builds the Power BI project.</td></tr>
    <tr><td class="path">requirements.txt</td><td>Single dependency: <code>openpyxl&gt;=3.1,&lt;4</code>.</td></tr>
    <tr><td class="path">.gitignore · .gitattributes</td><td>Ignore caches, local <code>.pbi</code> cache and <code>dist/</code> except the release ZIP; force LF for text data.</td></tr>
    <tr><td class="path">MICROSOFT-LICENSE.txt</td><td>Upstream notice for the Wide World Importers sample data.</td></tr>
    <tr class="sub"><td colspan="2">data/ — bundled snapshot (source of truth at runtime)</td></tr>
    <tr><td class="path">data/snapshot.json</td><td>Microsoft extract manifest: source URLs, row counts, SHA-256 digests, 28-day window dates.</td></tr>
    <tr><td class="path">data/stock.csv · sales_daily.csv · open_po_lines.csv</td><td>Microsoft WWI extract: 227 stock rows, 3,490 SKU-day sales rows, 9 open PO lines.</td></tr>
    <tr><td class="path">data/textile_demo/*</td><td>Simulated textile catalogue: 373 stock rows, 9,226 sales rows, 265 PO lines + manifest with seed 60823 and hashes.</td></tr>
    <tr class="sub"><td colspan="2">sql/ — analysis logic</td></tr>
    <tr><td class="path">sql/schema.sql</td><td>Three STRICT tables with primary keys, foreign keys and CHECK constraints.</td></tr>
    <tr><td class="path">sql/reorder.sql</td><td>The analysis query: CTE aggregation per SKU, flag, gross gap, open units, full-arrival gap, stock coverage, priority level, stockout risk, reorder quantity, priority order and buyer action.</td></tr>
    <tr class="sub"><td colspan="2">tools/ — generators and assets for the offline dashboard</td></tr>
    <tr><td class="path">tools/powerbi.py</td><td>Writes the Power BI project: tables with embedded data, measures, relationships, PBIP/PBIR/PBISM metadata.</td></tr>
    <tr><td class="path">tools/powerbi_board.py</td><td>Ember report layout: 4 pages, palette tokens, visuals, slicers, Priority focus strip, data bars, urgency colours, drillthrough, synchronized slicers, theme embedding.</td></tr>
    <tr><td class="path">tools/workbook.py</td><td>Builds <code>reconciliation.xlsx</code> with formulas and styles.</td></tr>
    <tr><td class="path">tools/preview.html · desk.css · desk.js</td><td>Template, styles and application logic of the offline buyer dashboard (inlined by build.py).</td></tr>
    <tr><td class="path">tools/refresh_data.py</td><td>Optional: re-download the four Microsoft Parquet tables and re-extract the CSVs byte-for-byte (needs internet + pyarrow).</td></tr>
    <tr><td class="path">tools/textile_demo.py</td><td>Reproduces the simulated textile catalogue byte-for-byte from seed 60823.</td></tr>
    <tr class="sub"><td colspan="2">design/ — visual sources and licenses</td></tr>
    <tr><td class="path">design/ember-canvas.png · ember-theme.json</td><td>Generated wallpaper and importable native theme for the Ember board.</td></tr>
    <tr><td class="path">design/make_ember_canvas.py · make_background.py</td><td>Pillow scripts that render the Ember canvas (and the earlier Loom canvas).</td></tr>
    <tr><td class="path">design/loom-canvas.png · loom-theme.json</td><td>Earlier Loom theme kept for reference.</td></tr>
    <tr><td class="path">design/CREDITS.md · *-LICENSE.txt</td><td>Exact template revisions (SB Admin 2 MIT, PowerBI-ThemeTemplates Unlicense) and their notices.</td></tr>
    <tr class="sub"><td colspan="2">powerbi/ — editable Power BI project (PBIP, TMDL)</td></tr>
    <tr><td class="path">powerbi/Monday Reorder Desk.pbip</td><td>Entry point for Power BI Desktop; references the Report folder.</td></tr>
    <tr><td class="path">…Report/definition/report.json · version.json</td><td>Report metadata, theme, resource package.</td></tr>
    <tr><td class="path">…Report/definition/pages/*</td><td>Four pages + <code>pages.json</code> (order and active landing page = Inventory overview); each visual under <code>visuals/&lt;id&gt;/visual.json</code>. No bookmarks or action buttons: native slicers, cross-filtering, hover tooltips and drillthrough only.</td></tr>
    <tr><td class="path">…Report/StaticResources/…</td><td>Embedded <code>ember-canvas.png</code> and <code>ember-theme.json</code>.</td></tr>
    <tr><td class="path">…SemanticModel/definition/*.tmdl</td><td>TMDL for four tables (Inventory, Outstanding supply, Daily sales, Arrival assumption), relationships, model; <code>model.bim</code> mirrors it.</td></tr>
    <tr><td class="path">…SemanticModel/.pbi/* · .platform</td><td>Desktop local cache (<code>cache.abf</code>), editor settings (parallel loading off), platform metadata — caches are git-ignored.</td></tr>
    <tr class="sub"><td colspan="2">powerbi/qa/ — verification toolchain (scripts tracked; heavy scratch stays local)</td></tr>
    <tr><td class="path">qa/scripts/openqa.py · close-scratch.py</td><td>Launch/close an isolated Power BI Desktop instance with its own WebView2 profile and remote debugging port.</td></tr>
    <tr><td class="path">qa/scripts/loomui.py · export-dialog.py · dismiss-email.py · port.py</td><td>UI Automation helpers: find windows, drive the Save As dialog to export a PBIX, close sign-in prompts without signing in, find the Analysis Services port.</td></tr>
    <tr><td class="path">qa/scripts/reportview.py · boardchecks.py</td><td>Drive the report through CDP: click visuals, read KPI text, verify tables, take screenshots and crops.</td></tr>
    <tr><td class="path">qa/scripts/q1.py · q6.py</td><td>Scenario scripts: KPI checks, tab navigation, cross-filter checks, slicer checks, drillthrough, search, screenshots.</td></tr>
    <tr><td class="path">qa/scripts/coldcheck.py · schema-check.py</td><td>Cold refresh check (embedded data loads); JSON schema validation against Microsoft’s official schemas.</td></tr>
    <tr><td class="path">qa/scripts/dax.ps1 · ui.ps1</td><td>PowerShell helpers for DAX query execution and UI interaction.</td></tr>
    <tr><td class="path">qa/screenshots/ (local)</td><td>Raw screenshots and crops taken during QA.</td></tr>
    <tr><td class="path">qa/schemas/ (local)</td><td>Microsoft JSON schemas used by schema-check.py (101 report files + 2 semantic-model files validated).</td></tr>
    <tr><td class="path">qa/staging/ (local)</td><td>Staging copies: patched Ember project, standalone PBIX, unpacked PBIX.</td></tr>
    <tr class="sub"><td colspan="2">outputs/ · docs/ · dist/ — deliverables and publishing</td></tr>
    <tr><td class="path">outputs/*.pbix · buyer_desk.html · reconciliation.xlsx · reorder_review.csv</td><td>The user-facing deliverables (see section 5).</td></tr>
    <tr><td class="path">outputs/powerbi_overview.png · _queue · _exposure · _inspection · buyer_desk.png</td><td>Previews used in README and this guide.</td></tr>
    <tr><td class="path">docs/index.html</td><td>GitHub Pages site — copy of buyer_desk.html.</td></tr>
    <tr><td class="path">dist/Monday-Reorder-Desk.zip</td><td>Release archive (177 entries) with the project under a <code>monday-reorder-desk/</code> top folder.</td></tr>
    <tr><td class="path">dist/archive/pre-Ember/ (local)</td><td>Backup of the release before the Ember redesign, kept outside Git.</td></tr>
    <tr class="sub"><td colspan="2">tests/ — regression suite</td></tr>
    <tr><td class="path">tests/test_reorder.py</td><td>Snapshot integrity test (incl. new coverage, reorder quantity, priority level, stockout risk counts) + the pack conversion / no-join-multiplication test.</td></tr>
    <tr><td class="path">tests/test_delivery.py</td><td>Clean offline rebuild test: CSV/snapshot parity, new columns and measures, landing page, slicer sync groups, drillthrough, priority-table sort and widths, TMDL parity + textile generator byte-for-byte test.</td></tr>
    <tr><td class="path">tests/check_browser.py</td><td>Optional Chrome integration check of the HTML dashboard (needs websocket-client).</td></tr>
  </table>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">12</div><h2>Verification &amp; QA evidence</h2><div class="hint">what was actually checked</div></div>
  <div class="grid2">
    <div class="box"><h4>Automated tests</h4><ul class="tight"><li><code>test_snapshot</code> — snapshot counts and hashes match manifests; coverage, reorder quantity, priority level and stockout risk totals verified.</li><li><code>test_threshold_pack_conversion_and_no_join_multiplication</code> — open units math and no fan-out; new risk labels.</li><li><code>test_clean_offline_rebuild</code> — clean rebuild is deterministic; report structure, landing page, slicer sync, drillthrough, TMDL parity intact.</li><li><code>test_simulation_regenerates_byte_for_byte</code> — textile generator reproducible.</li><li>Result: <b>4 tests OK</b>; printed totals 600 SKUs / 186 alerts / 24,550 / 10,095. Browser check passed (filters, search, sorting, pagination, 5 scenarios, SKU details, 7/28-day graph, mobile).</li></ul></div>
    <div class="box"><h4>Schema validation</h4><ul class="tight"><li><code>schema-check.py</code> validated the project against Microsoft’s official JSON schemas: <b>101 report files</b> (schema 3.1.0) and <b>2 semantic-model files</b> valid.</li><li>Catches malformed PBIR/PBIP JSON that Desktop might silently ignore.</li></ul></div>
  </div>
  <div class="grid2" style="margin-top:8pt">
    <div class="box"><h4>Native Power BI reopen (standalone PBIX)</h4><ul class="tight"><li>Copied alone into an empty folder, opened in an isolated Desktop profile <b>without refresh</b>.</li><li>Landed on Inventory overview; KPIs: 600 · 186 · 24,550 · 16,869 · 3,78,050 · 3,29,399.</li><li>Cold rebuild refreshed in Desktop (no cache) with native DAX: 600 · 186 · 24,550 · 16,869 · 10,095; WWI 227 / 2 / 79; 38 open lines, 41,850 open units, 1,975 units on PO 2074.</li><li>All four pages rendered with no errors; KPI cards for Critical alerts 168, Attention alerts 18, Purchase now units 7,300, Flagged coverage 3.0, Not received 83, Partly received 191; Active filters and Priority focus text checked.</li><li>Priority products table sort (Urgency ascending, Gross gap descending), total row hidden, single-select on-time slicer default 50%, drillthrough to Item inspection.</li><li>Zip integrity: <code>testzip()</code> OK; DAX confirms 16,800 SKU-day rows.</li></ul></div>
    <div class="box"><h4>Reconciliation &amp; preservation</h4><ul class="tight"><li>Excel formulas recalculated on Desktop Excel and matched all 600 SQL rows.</li><li>Original two-page <code>outputs/Monday Reorder Desk.pbix</code> untouched — SHA-256 <code>20e70443…</code> re-verified.</li><li>Loom PBIX unchanged <code>9b251220…</code>; Ember PBIX <code>55c93601…</code>; release ZIP <code>3d213299…</code>.</li><li>No sign-in, no cloud upload; QA instance profiles deleted; nothing stored on C:.</li></ul></div>
  </div>
</section>

<section>
  <div class="sec-head"><div class="sec-num">13</div><h2>Rebuild, deploy &amp; publish</h2><div class="hint">commands</div></div>
  <pre><span class="c"># rebuild everything offline (fresh folder keeps manual edits safe)</span>
python -m pip install -r requirements.txt
python build.py --out my-build
python -m unittest discover -s tests -v

<span class="c"># optional: reproduce source extracts</span>
python tools/refresh_data.py --out fresh-microsoft    <span class="c"># internet + pyarrow</span>
python tools/textile_demo.py --out fresh-textile

<span class="c"># optional browser check of the HTML dashboard</span>
python tests/check_browser.py --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe"</pre>
  <table class="avoid">
    <tr><th style="width:24%">Artifact</th><th>Where</th></tr>
    <tr><td>GitHub repository</td><td><code>github.com/Rutvesh/monday-reorder-desk</code> (public, branch <code>main</code>, 198 files, 3 commits + guide)</td></tr>
    <tr><td>Live dashboard</td><td><code>rutvesh.github.io/monday-reorder-desk/</code> (GitHub Pages, source <code>main /docs</code>)</td></tr>
    <tr><td>Release ZIP</td><td><code>dist/Monday-Reorder-Desk.zip</code> → <code>github.com/Rutvesh/monday-reorder-desk/raw/main/dist/Monday-Reorder-Desk.zip</code></td></tr>
    <tr><td>Local release copy</td><td><code>dist/Monday-Reorder-Desk.zip</code> (sha256 <code>3d213299…</code>, 177 entries, <code>testzip()</code> clean)</td></tr>
  </table>
</section>

<section class="pa">
  <div class="sec-head"><div class="sec-num">14</div><h2>Interview question bank</h2><div class="hint">18 likely questions</div></div>
  <div class="qa"><div class="q">Tell me about this project in one minute.</div><div class="a">Monday Reorder Desk is a purchasing dashboard for 600 SKUs. A SQL pipeline aggregates stock, 28-day sales and open purchase orders into one row per SKU, flags 186 SKUs at or below reorder level and computes their gap. Because many SKUs already have open POs, a buyer picks an on-time arrival assumption — at 50% the portfolio gap is 16,869 units instead of the gross 24,550. The result is delivered as a 4-page native Power BI report, a single-file offline HTML dashboard and an independent Excel workbook, all from the same query so they agree, with a reproducible build and tests.</div></div>
  <div class="qa"><div class="q">What problem does it solve?</div><div class="a">It removes double ordering and blind spots. A raw alert list says SKU 184 has a 62-unit gap, but it ignores 41,850 open units on PO 2074. The desk tells the buyer whether to confirm an arrival, check an ETA with a residual review, or place a new purchase.</div></div>
  <div class="qa"><div class="q">Why did you use two data sources, and is the data real?</div><div class="a">Microsoft Wide World Importers is a public Fabric tutorial sample (227 SKUs) — real sample data from a fictional wholesaler. To test the workflow at a realistic scale I added a deterministic simulated textile catalogue (373 SKUs, seed 60823). The <code>source</code> column separates them everywhere, and no real merchant or personal data is used.</div></div>
  <div class="qa"><div class="q">How do you avoid double counting sales or POs?</div><div class="a">Aggregate each fact per SKU first in CTEs, then LEFT JOIN the aggregated results to stock. A sale never multiplies a PO line; there is a unit test specifically for that.</div></div>
  <div class="qa"><div class="q">Explain the scenario gap formula.</div><div class="a">For each flagged SKU: <code>max(0, gross_gap − floor(open_units × pct / 100))</code>, then sum. The per-SKU step matters: surplus from one product is not allowed to cover another’s gap.</div></div>
  <div class="qa"><div class="q">What is the difference between an order date and an ETA?</div><div class="a">The PO order date only says when the order was placed. Open PO units are ordered minus received packs times units per pack; there is no delivery promise in the data, so the report says “Confirm PO arrival”, not “arriving on time”.</div></div>
  <div class="qa"><div class="q">Why SQLite?</div><div class="a">It is the same SQL language as a production database, runs offline in memory, needs no server, and supports STRICT tables, foreign keys and CHECK constraints — enough to validate the loaded snapshot.</div></div>
  <div class="qa"><div class="q">Why Power BI and also HTML and Excel?</div><div class="a">Power BI is the analyst-friendly interactive surface; the HTML dashboard works without Power BI installed or internet; Excel is the trusted audit tool a buyer already uses and gives an independent formula check. All three come from one query.</div></div>
  <div class="qa"><div class="q">How did you build a Power BI report from code?</div><div class="a">Power BI Desktop supports the PBIP project format: the report is JSON (<code>definition/pages</code>, <code>visual.json</code>) and the semantic model is TMDL. <code>tools/powerbi.py</code> and <code>powerbi_board.py</code> generate those files, including embedded tables written as compressed M expressions. Desktop opens, refreshes and saves the standalone PBIX.</div></div>
  <div class="qa"><div class="q">What does the Ember design add?</div><div class="a">A dark gold/teal palette with red critical / amber attention / green healthy status colours, consistent colour-coded slicers (colour plus text label), four linked pages, tooltips with exact values, cross-filtering, synchronized slicers, drillthrough, Priority focus strip, Active filters strip and data bars. Templates are credited in <code>design/CREDITS.md</code>.</div></div>
  <div class="qa"><div class="q">How do you know the numbers are right?</div><div class="a">Four layers: unit tests on snapshot, math and rebuild; Excel independent recalculation matched all 600 rows; native Power BI refreshed cache-free and KPIs, slicer values (24,550 / 16,869 / 10,095) and page totals matched SQL; the project passed 101 Microsoft report schema files and 2 semantic-model schema files.</div></div>
  <div class="qa"><div class="q">What was the hardest part?</div><div class="a">Making the Power BI report itself reliable: the report is generated as JSON, so the existing dark theme had to be preserved while adding new model columns and measures, and the exported PBIX re-verified standalone. Also keeping the earlier PBIX files byte-identical while producing the new one.</div></div>
  <div class="qa"><div class="q">How did you test the Power BI report automatically?</div><div class="a"><code>powerbi/qa/scripts</code> launches an isolated Desktop instance with its own WebView2 profile and a remote debugging port. Scripts drive the report over CDP: click bars and slicers, read KPI text, take screenshots; UIA helpers handle dialogs; <code>schema-check.py</code> validates the JSON.</div></div>
  <div class="qa"><div class="q">Can the report work without internet or a Power BI account?</div><div class="a">Yes. It uses only native visuals, embedded data and embedded assets; no fonts, custom visuals or cloud services. The HTML dashboard is one file and runs from disk; the live GitHub Pages copy is only a convenience.</div></div>
  <div class="qa"><div class="q">How is the build reproducible?</div><div class="a"><code>python build.py --out my-build</code> builds everything from the bundled snapshot; a test rebuilds in a fresh folder and checks outputs; the textile generator reproduces its data byte-for-byte from the seed.</div></div>
  <div class="qa"><div class="q">What are the limitations?</div><div class="a">Sales cover a 28-day historical window and are not a demand forecast; the arrival share is an assumption, not a prediction; order dates are not ETAs; the textile data is simulated; counts are sellable units, not currency savings.</div></div>
  <div class="qa"><div class="q">What would you improve next?</div><div class="a">A live ERP/Excel connector with scheduled refresh, a delivery-date field to replace the arrival assumption, role-level security per buyer, and a What-if parameter page in Power BI tied to a paginated export.</div></div>
  <div class="qa"><div class="q">Where is the project published?</div><div class="a">GitHub <code>Rutvesh/monday-reorder-desk</code>, live dashboard at <code>rutvesh.github.io/monday-reorder-desk/</code>, and a release ZIP in <code>dist/</code>.</div></div>
</section>

<section>
  <div class="sec-head"><div class="sec-num">15</div><h2>Limits &amp; honesty</h2><div class="hint">keep this in mind</div></div>
  <ul class="tight">
    <li>Microsoft WWI is a fictional US wholesaler sample; the textile catalogue is explicitly simulated training data. Combined figures illustrate the workflow, not a real company’s buying requirement.</li>
    <li>The arrival percentage is an assumption about open supply, not a forecast that a PO will arrive.</li>
    <li>Order dates are not ETAs; there is no promised-date field in the data.</li>
    <li>Counts are sellable units (spools, rolls, cartons), not interchangeable metres, not cash savings.</li>
    <li>Sales window is 4–31 May 2016 (28 days); an absent SKU-day means zero invoiced units in this extract, not guaranteed zero demand.</li>
  </ul>
  <div class="note"><b>Data provenance links:</b> <code>data/snapshot.json</code> (Microsoft URLs, row counts, SHA-256) · <code>data/textile_demo/manifest.json</code> (seed 60823) · <code>MICROSOFT-LICENSE.txt</code> · <code>design/CREDITS.md</code>. Repository: <b>github.com/Rutvesh/monday-reorder-desk</b> · Live: <b>rutvesh.github.io/monday-reorder-desk/</b>.</div>
</section>

</body></html>"""


def render(html_path, pdf_path):
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(HTML.replace('@@CSS@@', CSS).replace('@@ROOT@@', ROOT.as_uri()), encoding='utf-8')
    profile = html_path.parent / 'chrome-profile'
    subprocess.run([str(CHROME), '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                    f'--user-data-dir={profile}', f'--print-to-pdf={pdf_path}', html_path.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf', type=Path, default=ROOT / 'outputs' / 'Monday Reorder Desk - Project Guide.pdf')
    ap.add_argument('--html', type=Path, default=ROOT / 'powerbi' / 'qa' / 'staging' / 'guide' / 'project-guide.html')
    a = ap.parse_args()
    render(a.html, a.pdf)
    print(f'Wrote {a.pdf}')
