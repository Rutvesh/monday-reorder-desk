PRAGMA foreign_keys = ON;
CREATE TABLE stock (
    sku INTEGER PRIMARY KEY, item TEXT NOT NULL, bin TEXT NOT NULL,
    on_hand INTEGER NOT NULL CHECK (on_hand >= 0),
    reorder_level INTEGER NOT NULL CHECK (reorder_level >= 0),
    target_units INTEGER NOT NULL CHECK (target_units >= reorder_level),
    source TEXT NOT NULL DEFAULT 'Microsoft WWI' CHECK (source IN ('Microsoft WWI','Simulated textile'))
) STRICT;
CREATE TABLE sales_daily (
    sku INTEGER NOT NULL REFERENCES stock, day TEXT NOT NULL,
    units INTEGER NOT NULL, PRIMARY KEY (sku, day)
) STRICT;
CREATE TABLE open_po_lines (
    line_id INTEGER PRIMARY KEY, sku INTEGER NOT NULL REFERENCES stock, po_id INTEGER NOT NULL,
    order_day TEXT NOT NULL, ordered_outers INTEGER NOT NULL CHECK (ordered_outers > 0),
    received_outers INTEGER NOT NULL CHECK (received_outers BETWEEN 0 AND ordered_outers),
    units_per_outer INTEGER NOT NULL CHECK (units_per_outer > 0)
) STRICT;
