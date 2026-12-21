-- One row per business SKU. Aggregate each fact first: a sale must never multiply a PO or balance.
WITH sales AS (
    SELECT sku, SUM(units) AS sales_28d
    FROM sales_daily
    WHERE day BETWEEN date(:as_of, '-27 days') AND :as_of
    GROUP BY sku
), inbound AS (
    SELECT sku, COUNT(DISTINCT po_id) AS open_pos,
           SUM((ordered_outers - received_outers) * units_per_outer) AS open_po_units
    FROM open_po_lines
    WHERE order_day <= :as_of AND ordered_outers > received_outers
    GROUP BY sku
), positions AS (
    SELECT s.*, COALESCE(d.sales_28d, 0) AS sales_28d,
           COALESCE(p.open_pos, 0) AS open_pos, COALESCE(p.open_po_units, 0) AS open_po_units,
           CAST(s.on_hand <= s.reorder_level AS INTEGER) AS flagged,
           CASE WHEN s.on_hand <= s.reorder_level THEN MAX(0, s.target_units - s.on_hand)
                ELSE 0 END AS gross_gap
    FROM stock AS s
    LEFT JOIN sales AS d ON d.sku = s.sku
    LEFT JOIN inbound AS p ON p.sku = s.sku
), cover AS (
    SELECT *, CASE WHEN sales_28d > 0 THEN ROUND(on_hand * 28.0 / sales_28d, 2) END AS stock_coverage_days
    FROM positions
), risk AS (
    SELECT *, CASE WHEN flagged = 1 AND (on_hand = 0 OR stock_coverage_days < 7) THEN 'Critical'
                   WHEN flagged = 1 THEN 'Attention'
                   ELSE 'Healthy' END AS priority_level,
              CASE WHEN on_hand = 0 THEN 'Out of stock'
                   WHEN sales_28d = 0 THEN 'No recent sales'
                   WHEN stock_coverage_days < 7 THEN 'Under 7 days'
                   WHEN stock_coverage_days < 14 THEN '7–14 days'
                   ELSE '14+ days' END AS stockout_risk
    FROM cover
)
SELECT *, MAX(0, gross_gap - open_po_units) AS gap_if_all_arrive,
       CASE WHEN flagged = 0 THEN NULL
            WHEN gross_gap = 0 THEN 'At target; no top-up'
            WHEN open_po_units = 0 THEN 'Review purchase'
            WHEN open_po_units < gross_gap THEN 'Confirm ETA; review residual'
            ELSE 'Confirm PO arrival' END AS decision,
       CASE WHEN flagged = 1 THEN gross_gap ELSE 0 END AS reorder_qty,
       CASE priority_level WHEN 'Critical' THEN 1 WHEN 'Attention' THEN 2 ELSE 3 END AS priority_order
FROM risk
ORDER BY flagged DESC, priority_order, gross_gap DESC, sku;
