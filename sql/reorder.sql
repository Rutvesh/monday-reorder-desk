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
)
SELECT *, MAX(0, gross_gap - open_po_units) AS gap_if_all_arrive,
       CASE WHEN flagged = 0 THEN 'Above reorder level'
            WHEN gross_gap = 0 THEN 'At target; no top-up'
            WHEN open_po_units = 0 THEN 'Review purchase'
            WHEN open_po_units < gross_gap THEN 'Confirm ETA; review residual'
            ELSE 'Confirm PO arrival' END AS decision
FROM positions
ORDER BY flagged DESC, gross_gap DESC, sku;
