"""Monday Reorder Desk — interactive Streamlit board.

Run:  streamlit run streamlit_app.py
Data comes from build.load_snapshot + build.analyse (same SQL as the CSV, Excel
and offline dashboard), so the figures cannot drift from the other deliverables.
"""
import sqlite3
from contextlib import closing

import altair as alt
import pandas as pd
import streamlit as st

from build import TABLES, analyse, load_snapshot

INK = "#121C26"
INK2 = "#47535F"
INK3 = "#6C7783"
LINE = "#DFD9CD"
SURFACE = "#FFFFFF"
SURFACE2 = "#FAF7F1"
ACCENT = "#B8432A"
MARK = "#F26B4B"
TINT = "#FBEDE7"
TINT_LINE = "#F1D2C6"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
AQUA = "#1baf7a"
MONO = "'Cascadia Mono',Consolas,monospace"

ACTIONS = ["Confirm PO arrival", "Review purchase", "Confirm ETA; review residual"]
SCENARIOS = [0, 25, 50, 75, 100]
SOURCES = ["Combined portfolio", "Microsoft WWI", "Simulated textile"]

RESET_CSS = """
<style>
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stHeader"] { display: none !important; }
.stApp { background: #F3F0E9 !important; }
[data-testid="stAppViewContainer"] > .main { background: #F3F0E9; }
.block-container { max-width: 1480px; padding: 1.1rem 2rem 3rem !important; }
[data-testid="stSidebar"] { background: #141E2A !important; border-right: 1px solid #0B121A; }
[data-testid="stSidebar"] * { color: #E7EDF3; }
[data-testid="stSidebar"] .stRadio label span { color: #B9C7D6 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdown"] p { color: #8FA0B2; }
/* --- metric cards --- */
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #EBE6DC; border-radius: 13px;
  padding: 13px 16px 12px; box-shadow: 0 1px 2px rgba(18,28,38,.05); min-height: 104px; }
[data-testid="stMetricLabel"] { font-size: 12px; font-weight: 600; color: #47535F; }
[data-testid="stMetricValue"] { font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 600;
  font-size: 32px; letter-spacing: -.02em; color: #121C26; }
[data-testid="stMetricDelta"] { font-size: 11.5px; color: #6C7783; background: transparent !important;
  padding: 0 !important; margin-top: 1px; }
[data-testid="stMetricDelta"] * { color: #6C7783 !important; }
[data-testid="stMetricDelta"] svg { display: none; }
/* --- buttons / inputs --- */
.stButton > button { border-radius: 8px; border: 1px solid #DFD9CD; background: #FFFFFF;
  color: #47535F; font-size: 12.5px; font-weight: 600; height: 34px; padding: 0 12px; }
.stButton > button:hover { border-color: #B8432A; color: #B8432A; background: #FDF6F2; }
[data-testid="stTextInput"] input { border-radius: 8px; border: 1px solid #DFD9CD; background: #FFFFFF;
  font-size: 13px; height: 34px; }
[data-testid="stSelectbox"] > div > div { border-radius: 8px; border: 1px solid #DFD9CD; background: #FFFFFF; font-size: 13px; }
[data-testid="stSegmentedControl"] button { border-radius: 7px !important; font-size: 12.5px; font-weight: 600; }
[data-testid="stSidebar"] [data-testid="stSlider"] [data-baseweb="slider"] div { }
/* --- dataframe --- */
[data-testid="stDataFrame"] { border: 1px solid #EBE6DC; border-radius: 12px; overflow: hidden; background: #FFFFFF; }
[data-testid="stDataFrame"] * { color: #121C26; }
[data-testid="stDataFrame"] [role="columnheader"] { color: #6C7783 !important; font-weight: 600; }
/* --- tabs --- */
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #EBE6DC; }
.stTabs [data-baseweb="tab"] { font-size: 13px; font-weight: 600; color: #6C7783; padding: 6px 12px; }
.stTabs [aria-selected="true"] { color: #121C26 !important; }
/* --- branded head strip --- */
.mrd-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; padding: 4px 0 2px; }
.mrd-eyebrow { display: flex; align-items: center; gap: 7px; font: 600 10.5px/1.4 'Cascadia Mono',Consolas,monospace;
  letter-spacing: .12em; text-transform: uppercase; color: #A23722; }
.mrd-eyebrow::before { content: ""; width: 14px; height: 2px; border-radius: 2px; background: #F26B4B; }
.mrd-head h1 { font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 600; font-size: 38px;
  letter-spacing: -.025em; line-height: 1.04; color: #121C26; margin: 5px 0 4px; }
.mrd-head p { color: #47535F; font-size: 14.5px; margin: 0; }
.mrd-scope { font-size: 12px; color: #6C7783; padding: 2px 0 8px; font-variant-numeric: tabular-nums; }
.mrd-card { background: #FFFFFF; border: 1px solid #EBE6DC; border-radius: 13px; box-shadow: 0 1px 2px rgba(18,28,38,.05); padding: 14px 16px 12px; }
.mrd-card .mrd-eyebrow { margin-bottom: 2px; }
.mrd-card h3 { font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 600; font-size: 17px; color: #121C26; margin: 0; }
.mrd-card p { color: #6C7783; font-size: 12.5px; margin: 2px 0 0; }
.mrd-reason { display: inline-flex; align-items: center; gap: 8px; padding: 7px 12px; border: 1px solid #F1D2C6;
  border-radius: 9px; background: #FBEDE7; color: #A23722; font-size: 13.5px; font-weight: 650; }
.mrd-reason::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.mrd-fact { display: grid; grid-template-columns: 1fr 1fr; gap: 7px; }
.mrd-fact div { padding: 8px 10px; background: #FAF7F1; border: 1px solid #EBE6DC; border-radius: 9px; }
.mrd-fact dt { font-size: 11px; color: #6C7783; margin: 0; }
.mrd-fact dd { font-family: 'Bahnschrift','Segoe UI',sans-serif; font-weight: 600; font-size: 18px;
  color: #121C26; margin: 0; font-variant-numeric: tabular-nums; }
.mrd-po { list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; }
.mrd-po li { padding: 8px 10px; background: #FAF7F1; border: 1px solid #EBE6DC; border-radius: 9px;
  font-size: 12.5px; color: #47535F; font-variant-numeric: tabular-nums; }
.mrd-legend { display: flex; flex-wrap: wrap; gap: 2px 18px; font-size: 12px; color: #47535F; padding: 6px 0 0; }
.mrd-legend span { display: inline-flex; align-items: center; gap: 6px; }
.mrd-legend i { display: inline-block; width: 9px; height: 9px; border-radius: 3px; }
.mrd-legend b { color: #121C26; font-variant-numeric: tabular-nums; }
.mrd-cov { display: flex; gap: 2px; height: 8px; margin-top: 10px; border-radius: 4px; overflow: hidden; background: #FAF7F1; }
.mrd-cov span { display: block; height: 100%; border-radius: 3px; transition: width .35s ease; }
.mrd-cov-a { background: #2a78d6; }
.mrd-cov-b { background: #eb6834; }
.mrd-foot { font-size: 12px; color: #6C7783; border-top: 1px solid #EBE6DC; padding-top: 12px; max-width: 112ch; }
.mrd-foot b { color: #47535F; }
[data-testid="stSidebar"] .mrd-side-brand { display: flex; align-items: center; gap: 9px; padding: 4px 0 12px; }
.mrd-stamp { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 9px; background: #F26B4B;
  color: #1A0F0B; font: 700 11px/1 'Bahnschrift',sans-serif; }
.mrd-side-brand b { color: #F2F6FA; font: 600 13.5px 'Segoe UI',sans-serif; letter-spacing: .01em; }
.mrd-side-brand small { display: block; color: #8093A6; font: 500 10.5px 'Cascadia Mono',monospace;
  letter-spacing: .1em; text-transform: uppercase; margin-top: 1px; }
.mrd-side-note { font-size: 11px; color: #8093A6; border-top: 1px solid #2E3F55; padding-top: 10px; margin-top: 8px; line-height: 1.5; }
.mrd-side-note b { color: #B9C7D6; }
</style>
"""


@st.cache_data(show_spinner=False)
def load():
    with closing(sqlite3.connect(':memory:')) as db:
        meta = load_snapshot(db)
        review = analyse(db, meta['window_end'])
        source = {k: [dict(r) for r in db.execute(f'SELECT * FROM {k} ORDER BY 1,2')] for k in TABLES}
    from datetime import date, timedelta
    days = [(date.fromisoformat(meta['window_start']) + timedelta(days=i)).isoformat() for i in range(28)]
    idx = {d: i for i, d in enumerate(days)}
    history = {r['sku']: [0] * len(days) for r in review}
    for sale in source['sales_daily']:
        if sale['day'] in idx:
            history[sale['sku']][idx[sale['day']]] = sale['units']
    frame = pd.DataFrame(review)
    frame['stock_condition'] = 'Above reorder level'
    flagged = frame['flagged'].astype(bool)
    frame.loc[flagged & (frame['on_hand'] == 0), 'stock_condition'] = 'Out of stock'
    frame.loc[flagged & (frame['on_hand'] > 0) & (frame['on_hand'] == frame['reorder_level']), 'stock_condition'] = 'At reorder'
    frame.loc[flagged & (frame['on_hand'] > 0) & (frame['on_hand'] < frame['reorder_level']), 'stock_condition'] = 'Below reorder'
    orders = pd.DataFrame(source['open_po_lines'])
    return frame, orders, days, history


def scenario_gap(frame, pct):
    return (frame['gross_gap'] - (frame['open_po_units'] * pct // 100)).clip(lower=0)


def styled(chart):
    return (
        chart
        .configure_view(stroke=None)
        .configure_axis(
            gridColor="#EBE6DC", domainColor="#DFD9CD", tickColor="#DFD9CD",
            labelColor=INK3, titleColor=INK3, labelFont="Segoe UI", titleFont="Segoe UI",
            labelFontSize=11, titleFontSize=11, titleFontWeight=500,
            gridDash=[], tickSize=0, domain=False,
        )
        .configure_legend(labelColor=INK2, titleColor=INK3, labelFont="Segoe UI", titleFont="Segoe UI",
                          labelFontSize=11.5, titleFontSize=11, orient="top", direction="horizontal",
                          symbolType="square", symbolSize=90)
        .configure_title(font="Segoe UI", fontSize=12, fontWeight=600, anchor="start", color=INK)
    )


def action_chart(frame, pct):
    flagged = frame[frame['flagged'].astype(bool)].copy()
    flagged['gap'] = scenario_gap(flagged, pct).clip(lower=0)
    agg = flagged.groupby('decision', as_index=False).agg(alerts=('sku', 'count'), gross=('gross_gap', 'sum'), scenario=('gap', 'sum'))
    agg = agg.sort_values(['gross', 'alerts'], ascending=False)
    base = alt.Chart(agg).encode(
        y=alt.Y('decision:N', sort='-x', title=None, axis=alt.Axis(labelLimit=220)),
        x=alt.X('gross:Q', title='Gross gap (units)', axis=alt.Axis(format=',d')),
    )
    bars = base.mark_bar(height=18, cornerRadiusEnd=4).encode(
        color=alt.Color('decision:N', scale=alt.Scale(domain=ACTIONS, range=[BLUE, ORANGE, AQUA]), legend=None),
        tooltip=[alt.Tooltip('decision:N', title='Buyer action'), alt.Tooltip('alerts:Q', title='Alerts', format=',d'),
                 alt.Tooltip('gross:Q', title='Gross gap', format=',d'),
                 alt.Tooltip('scenario:Q', title=f'Gap at {pct}%', format=',d')],
    )
    labels = base.mark_text(align='left', dx=6, color=INK2, fontSize=11.5, fontWeight=600).encode(
        text=alt.Text('gross:Q', format=',d'))
    return styled((bars + labels).properties(height=34 * len(agg) + 40))


def daily_totals_chart(days, history, pct_sku):
    by_day = {i: 0 for i in range(len(days))}
    for values in history.values():
        for i, v in enumerate(values):
            by_day[i] += v
    if pct_sku is not None:
        by_day = {i: history[pct_sku][i] for i in range(len(days))}
    rows = pd.DataFrame({'day': pd.to_datetime(days), 'units': [by_day[i] for i in range(len(days))]})
    base = alt.Chart(rows).encode(
        x=alt.X('day:T', title=None, axis=alt.Axis(format='%d %b', ticks=False, labelOverlap=True)),
        y=alt.Y('units:Q', title='Invoiced units', axis=alt.Axis(format='~s')),
    )
    area = base.mark_area(interpolate='monotone', color=BLUE, opacity=0.10)
    line = base.mark_line(interpolate='monotone', color=BLUE, strokeWidth=2, strokeCap='round', strokeJoin='round')
    pts = base.mark_circle(size=70, color=BLUE, opacity=0).encode(
        tooltip=[alt.Tooltip('day:T', title='Date', format='%d %b %Y'), alt.Tooltip('units:Q', title='Units', format=',d')])
    hover = alt.selection_point(fields=['day'], nearest=True, on='pointerover', empty=False, clear='pointerout')
    rule = base.mark_rule(color=LINE, strokeWidth=1).encode(opacity=alt.condition(hover, alt.value(1), alt.value(0))).add_params(hover)
    label = rows.iloc[rows['units'].idxmax()]
    peak = alt.Chart(pd.DataFrame({'day': [label['day']], 'units': [label['units']]})).mark_text(
        align='left', dx=5, dy=-8, font='Segoe UI', fontSize=11, fontWeight=600, color=INK2).encode(
        x='day:T', y='units:Q', text=alt.Text('units:Q', format=',d'))
    return styled((area + line + pts + rule + peak).properties(height=190))


def fact_grid(facts):
    cells = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)
    return f'<dl class="mrd-fact">{cells}</dl>'


def fmt(n):
    return f'{int(n):,}'


def table_view(frame, pct):
    out = pd.DataFrame({
        'SKU': frame['sku'].astype(str),
        'Product': frame['item'],
        'Bin': frame['bin'],
        'Action': frame['decision'].fillna('Healthy · above reorder level'),
        'On hand': frame['on_hand'].astype(float),
        'Gross gap': frame['gross_gap'].astype(float),
        'Open PO units': frame['open_po_units'].astype(float),
        f'Gap at {pct}%': scenario_gap(frame, pct).clip(lower=0).astype(float),
    })
    return out


def reset_queue():
    for key, value in (('query', ''), ('action', 'All actions'), ('sort', 'Largest gross gap'), ('scope', 'Alerts')):
        st.session_state[key] = value


def main():
    st.set_page_config(page_title='Monday Reorder Desk', page_icon=':bar_chart:', layout='wide',
                       initial_sidebar_state='expanded')
    st.markdown(RESET_CSS, unsafe_allow_html=True)
    frame, orders, days, history = load()

    with st.sidebar:
        st.markdown('<div class="mrd-side-brand"><span class="mrd-stamp">MR</span><span><b>Monday Reorder Desk</b>'
                    '<small>Purchasing review</small></span></div>', unsafe_allow_html=True)
        st.markdown('**Data source**')
        source = st.radio('Data source', SOURCES, index=0, label_visibility='collapsed', key='source')
        st.markdown('**Assumed on-time arrival**')
        pct = st.select_slider('Assumed on-time arrival', options=SCENARIOS, value=50,
                               format_func=lambda v: f'{v}%', label_visibility='collapsed', key='pct')
        st.markdown('<div class="mrd-side-note"><b>What-if only.</b> Assumes a share of open units is available in time. '
                    'It does not predict delivery and changes no orders.</div>', unsafe_allow_html=True)
        st.markdown('<div class="mrd-side-note">Sales window 4–31 May 2016 · no ETA supplied on any PO line.</div>',
                    unsafe_allow_html=True)

    pool = frame if source == 'Combined portfolio' else frame[frame['source'] == source]
    alerts = pool[pool['flagged'].astype(bool)]
    gross = int(pool['gross_gap'].sum())
    net = int(scenario_gap(pool, pct).sum())
    covered = gross - net

    st.markdown(
        '<div class="mrd-head"><div><div class="mrd-eyebrow">Inventory planning · Monday run</div>'
        '<h1>Monday Reorder Desk</h1><p>Find shortages. Check open purchase orders before buying again.</p></div></div>',
        unsafe_allow_html=True)
    provenance = ' + '.join(f'{fmt(n)} {s}' for s, n in pool['source'].value_counts().sort_index().items())
    st.markdown(f'<div class="mrd-scope">Source scope: {provenance} &nbsp;·&nbsp; 4 May – 31 May 2016 · historical window</div>',
                unsafe_allow_html=True)

    cols = st.columns(4, gap='small')
    cols[0].metric('Inventory SKUs', fmt(len(pool)), delta='Distinct products', delta_color='off')
    cols[1].metric('Threshold alerts', fmt(len(alerts)), delta='At or below reorder level', delta_color='off')
    cols[2].metric('Gross target gap', fmt(gross), delta='Units before incoming supply', delta_color='off')
    cols[3].metric('Scenario gap', fmt(net), delta=f'Units if {pct}% arrives on time', delta_color='off')

    cov_pct = 0 if not gross else round(covered / gross * 100)
    st.markdown(
        '<div class="mrd-card"><div class="mrd-eyebrow">What-if analysis</div>'
        '<h3>How much open supply arrives on time?</h3>'
        '<p>Model an assumption, not a promised delivery. No orders are changed.</p>'
        f'<div class="mrd-cov" role="img" aria-label="{cov_pct}% of the gross gap is covered by open supply at {pct}% arrival">'
        f'<span class="mrd-cov-a" style="width:{cov_pct}%" title="Covered by open supply: {fmt(covered)} units"></span>'
        f'<span class="mrd-cov-b" style="width:{100 - cov_pct}%" title="Still needed: {fmt(net)} units"></span></div>'
        f'<div class="mrd-legend"><span><i style="background:{BLUE}"></i>Covered by open supply <b>{fmt(covered)} of {fmt(gross)} units</b></span>'
        f'<span><i style="background:{ORANGE}"></i>Still needed <b>{fmt(net)} units</b></span></div></div>',
        unsafe_allow_html=True)

    tabs = st.tabs(['Review queue', 'Item inspection', 'How the gap moves', 'Purchase evidence'])

    pct_sku = None
    selected_sku = None
    with tabs[0]:
        c0, c1, c2, c3, c4 = st.columns([2.1, 1.25, 1.35, 1.35, 1.1], gap='small')
        with c0:
            query = st.text_input('Find a product', placeholder='Name, SKU, bin or PO', key='query',
                                  label_visibility='collapsed')
        with c1:
            scope = st.segmented_control('Queue scope', ['Alerts', 'All stock'], default='Alerts',
                                         key='scope', label_visibility='collapsed')
        with c2:
            action = st.selectbox('Buyer action', ['All actions'] + ACTIONS, key='action',
                                  label_visibility='collapsed')
        with c3:
            order = st.selectbox('Sort by', ['Largest gross gap', 'Largest scenario gap', 'Highest sales', 'SKU ascending'],
                                 key='sort', label_visibility='collapsed')
        with c4:
            st.button('Reset queue', key='reset', width='stretch', type='secondary', on_click=reset_queue)

        q = (query or '').strip().lower()
        exact = None
        import re
        m = re.match(r'^(sku|po|#)\s*#?([0-9]+)$', q)
        if m:
            exact = (m.group(1), int(m.group(2)))
        base = alerts if (scope in (None, 'Alerts')) else pool

        def matches(r):
            if exact:
                kind, n = exact
                if kind == 'po':
                    return bool(((orders['sku'] == r['sku']) & (orders['po_id'] == n)).any())
                return int(r['sku']) == n
            if not q:
                return True
            if q in f"{r['sku']} {r['item']} {r['bin']}".lower():
                return True
            return bool((orders['sku'] == r['sku']) & (orders['po_id'].astype(str).str.contains(re.escape(q), case=False)).any())

        view = base[base.apply(matches, axis=1)].copy() if len(base) else base.copy()
        if action != 'All actions':
            view = view[view['decision'] == action]
        view['_gap'] = scenario_gap(view, pct).clip(lower=0)
        if order == 'Largest gross gap':
            view = view.sort_values('gross_gap', ascending=False)
        elif order == 'Largest scenario gap':
            view = view.sort_values('_gap', ascending=False)
        elif order == 'Highest sales':
            view = view.sort_values('sales_28d', ascending=False)
        else:
            view = view.sort_values('sku')

        noun = 'product' if len(view) == 1 else 'products'
        st.markdown(f'<div class="mrd-scope">{len(view):,} {noun} · page 1 of {max(1, (len(view) + 7) // 8)} '
                    f'· showing {min(8, len(view))}</div>', unsafe_allow_html=True)
        page = view.head(8)
        if page.empty:
            st.info('No matching products. Change the search or reset the queue.')
        else:
            event = st.dataframe(
                table_view(page, pct), hide_index=True, width=1160, height=36 + 35 * len(page),
                on_select='rerun', selection_mode='single-row', key='queue_table',
                column_config={
                    'SKU': st.column_config.TextColumn('SKU', width=54),
                    'Product': st.column_config.TextColumn('Product', width=180),
                    'Bin': None,
                    'Action': st.column_config.TextColumn('Buyer action', width=140),
                    'On hand': st.column_config.NumberColumn('On hand', format='%d', width=58),
                    'Gross gap': st.column_config.ProgressColumn(
                        'Gross gap', format='%d', min_value=0,
                        max_value=int(max(1, view['gross_gap'].max())), color='#2a78d6', width=118),
                    'Open PO units': st.column_config.NumberColumn('Open PO', format='%d', width=72),
                    f'Gap at {pct}%': st.column_config.ProgressColumn(
                        f'Gap at {pct}%', format='%d', min_value=0,
                        max_value=int(max(1, view['_gap'].max())), color='#eb6834', width=134),
                    'stock_condition': None,
                })
            sel = event.selection.rows if event and getattr(event, 'selection', None) else []
            selected_sku = int(page.iloc[sel[0]]['sku']) if sel else int(page.iloc[0]['sku'])
            st.markdown('<div class="mrd-scope">Select a row to open it in Item inspection. Search accepts product words, '
                        'bin codes, SKU 184, #184 or PO 2074.</div>', unsafe_allow_html=True)

    with tabs[1]:
        sku = selected_sku if selected_sku is not None else int(pool.sort_values('gross_gap', ascending=False).iloc[0]['sku'])
        row = frame[frame['sku'] == sku].iloc[0]
        left, right = st.columns([1, 1.25], gap='large')
        with left:
            st.markdown(
                f'<div class="mrd-card"><div class="mrd-eyebrow">Item inspection · {row["source"]}</div>'
                f'<h3>{row["item"]}</h3>'
                f'<p style="font-family:{MONO};font-size:11.5px">SKU {sku} / bin {row["bin"]}</p>'
                f'<div class="mrd-reason">{row["decision"] or "Healthy · above reorder level"}</div>'
                + fact_grid([('On hand', fmt(row['on_hand'])), ('Reorder level', fmt(row['reorder_level'])),
                             ('Target stock', fmt(row['target_units'])), ('Open PO units', fmt(row['open_po_units'])),
                             ('Gross gap', fmt(row['gross_gap'])), (f'Gap at {pct}%', fmt(max(0, row['gross_gap'] - row['open_po_units'] * pct // 100)))])
                + '</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="mrd-scope">28-day invoiced units: <b>{fmt(row["sales_28d"])}</b></div>',
                        unsafe_allow_html=True)
        with right:
            rng = st.segmented_control('Sales chart period', ['7d', '28d'], default='28d', key='range',
                                       label_visibility='collapsed')
            n = 7 if rng == '7d' else 28
            d2, h2 = days[-n:], {sku: history[sku][-n:]}
            st.altair_chart(daily_totals_chart(d2, h2, sku), width='stretch')
            st.markdown('<div class="mrd-scope">Hover a date for its value. Daily values are in the table below.</div>',
                        unsafe_allow_html=True)
            with st.expander('Daily values', expanded=False):
                st.dataframe(pd.DataFrame({'Date': d2, 'Invoiced units': h2[sku]}), hide_index=True,
                             width='stretch', height=min(28 * 35 + 36, 320))
            po = orders[orders['sku'] == sku]
            with st.expander(f'Purchase evidence · {len(po)} open line{"s" if len(po) != 1 else ""}', expanded=True):
                if po.empty:
                    st.markdown('<div class="mrd-scope">No outstanding units in this extract.</div>', unsafe_allow_html=True)
                else:
                    items = ''.join(
                        f'<li>PO {int(o["po_id"])} · ordered {o["order_day"]} · '
                        f'{fmt(o["ordered_outers"] - o["received_outers"])} open packs × {int(o["units_per_outer"])} units. '
                        f'No ETA supplied.</li>' for _, o in po.iterrows())
                    st.markdown(f'<ul class="mrd-po">{items}</ul>', unsafe_allow_html=True)

    with tabs[2]:
        left, right = st.columns([1.1, 1], gap='large')
        with left:
            st.markdown('<div class="mrd-card"><div class="mrd-eyebrow">Alerts by buyer action</div>'
                        '<h3>Where the gross gap sits</h3>'
                        '<p>Bar length is gross gap; tooltip carries alert count and scenario gap.</p></div>',
                        unsafe_allow_html=True)
            st.altair_chart(action_chart(pool, pct).properties(padding={'left': 6, 'right': 46, 'top': 8, 'bottom': 8}), width='stretch')
        with right:
            st.markdown('<div class="mrd-card"><div class="mrd-eyebrow">Invoiced units</div>'
                        '<h3>Daily sales across the portfolio</h3>'
                        '<p>All SKUs in the selected data source, 4–31 May 2016.</p></div>', unsafe_allow_html=True)
            st.altair_chart(daily_totals_chart(days, history, None), width='stretch')
            st.markdown(
                f'<div class="mrd-legend"><span><i style="background:{BLUE}"></i>Daily invoiced units, all SKUs '
                f'<b>{fmt(sum(sum(v) for v in history.values()))} total</b></span></div>', unsafe_allow_html=True)

    with tabs[3]:
        po_all = orders[orders['sku'].isin(pool['sku'])]
        st.markdown('<div class="mrd-card"><div class="mrd-eyebrow">Supply exposure</div>'
                    '<h3>Outstanding purchase lines</h3>'
                    '<p>Ordered is not received. Every line below is open and carries no promised date.</p></div>',
                    unsafe_allow_html=True)
        po_view = po_all.copy()
        po_view['open_packs'] = po_view['ordered_outers'] - po_view['received_outers']
        po_view['open_units'] = po_view['open_packs'] * po_view['units_per_outer']
        po_view = po_view.sort_values('open_units', ascending=False)
        po_show = pd.DataFrame({
            'PO': po_view['po_id'].astype(str), 'SKU': po_view['sku'].astype(str),
            'Ordered': po_view['order_day'],
            'Open packs': po_view['open_packs'].map(fmt),
            'Units per pack': po_view['units_per_outer'].map(fmt),
            'Open units': po_view['open_units'].map(fmt)})
        st.dataframe(po_show, hide_index=True, width='stretch',
                     height=36 + 35 * min(len(po_show), 10))
        st.markdown(f'<div class="mrd-scope">{len(po_all):,} open lines · {fmt(po_view["open_units"].sum())} open units '
                    f'across {po_view["sku"].nunique():,} SKUs</div>', unsafe_allow_html=True)

    st.markdown('<div class="mrd-foot"><b>About the data</b> · Historical Microsoft wholesale sample and a separately '
                'simulated textile catalogue. Neither represents a real Surat business. KPIs follow the data-source '
                'filter; queue filters narrow only the list. Sales are not a demand forecast.</div>', unsafe_allow_html=True)


if __name__ == '__main__':
    main()
