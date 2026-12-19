"""Reproduce the small CSV snapshot from Microsoft's public Fabric tutorial files."""
import argparse
import csv
import hashlib
import io
import json
import tempfile
from collections import Counter
from datetime import timedelta
from pathlib import Path
from urllib.request import urlopen

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://fabrictutorialdata.blob.core.windows.net/sampledata/WideWorldImportersDW/parquet/tables/'
COLUMNS = {
    'DimStockItem': ['StockItemKey', 'WWIStockItemID', 'StockItem', 'QuantityPerOuter'],
    'FactStockHolding': ['StockItemKey', 'BinLocation', 'QuantityOnHand', 'ReorderLevel', 'TargetStockLevel'],
    'FactSale': ['StockItemKey', 'InvoiceDateKey', 'Quantity'],
    'FactPurchase': ['PurchaseKey', 'WWIPurchaseOrderID', 'StockItemKey', 'DateKey', 'OrderedOuters',
                     'ReceivedOuters', 'OrderedQuantity', 'IsOrderFinalized'],
}


def fetch(out):
    tables, sources = {}, {}
    for table, cols in COLUMNS.items():
        url = BASE + table + '.parquet'
        with urlopen(url, timeout=45) as response:
            raw = response.read()
        rows = pq.read_table(io.BytesIO(raw), columns=cols).to_pylist()
        tables[table] = rows
        sources[table] = dict(url=url, sha256=hashlib.sha256(raw).hexdigest(), rows=len(rows))

    items = {r['StockItemKey']: r for r in tables['DimStockItem']}
    if len(items) != len(tables['DimStockItem']):
        raise ValueError('Duplicate stock dimension key')
    stock = []
    for r in tables['FactStockHolding']:
        i = items[r['StockItemKey']]
        stock.append((i['WWIStockItemID'], i['StockItem'], r['BinLocation'], r['QuantityOnHand'],
                      r['ReorderLevel'], r['TargetStockLevel']))
    skus = {r[0] for r in stock}
    if len(skus) != len(stock) or None in skus:
        raise ValueError('Expected exactly one stock balance per business SKU')

    sales = Counter()
    end = max(r['InvoiceDateKey'] for r in tables['FactSale'])
    start = end - timedelta(days=27)
    for r in tables['FactSale']:
        if start <= r['InvoiceDateKey'] <= end:
            sku = items[r['StockItemKey']]['WWIStockItemID']
            if sku not in skus:
                raise ValueError(f'Sales without a stock record: {sku}')
            sales[(sku, r['InvoiceDateKey'])] += r['Quantity']

    orders = []
    for r in tables['FactPurchase']:
        if r['IsOrderFinalized'] or r['ReceivedOuters'] >= r['OrderedOuters']:
            continue
        i = items[r['StockItemKey']]
        if r['OrderedQuantity'] != r['OrderedOuters'] * i['QuantityPerOuter']:
            raise ValueError(f'Unreconciled pack size on purchase line {r["PurchaseKey"]}')
        if i['WWIStockItemID'] not in skus or r['DateKey'] > end:
            raise ValueError(f'Open purchase line outside the snapshot: {r["PurchaseKey"]}')
        orders.append((r['PurchaseKey'], i['WWIStockItemID'], r['WWIPurchaseOrderID'], r['DateKey'],
                       r['OrderedOuters'], r['ReceivedOuters'], i['QuantityPerOuter']))

    files = {
        'stock.csv': (['sku', 'item', 'bin', 'on_hand', 'reorder_level', 'target_units'], sorted(stock)),
        'sales_daily.csv': (['sku', 'day', 'units'], [(*k, v) for k, v in sorted(sales.items())]),
        'open_po_lines.csv': (['line_id', 'sku', 'po_id', 'order_day', 'ordered_outers', 'received_outers',
                               'units_per_outer'], sorted(orders)),
    }
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as stage:
        tmp = Path(stage)
        for name, (header, rows) in files.items():
            with (tmp / name).open('w', encoding='utf-8', newline='') as f:
                w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)
        meta = {'dataset': 'Microsoft Wide World Importers (fictional US wholesaler)',
                'window_start': start.isoformat(), 'window_end': end.isoformat(), 'days': 28,
                'sources': sources, 'extracts': {n: {'rows': len(rows), 'sha256': hashlib.sha256((tmp/n).read_bytes()).hexdigest()}
                                                 for n, (_, rows) in files.items()}}
        (tmp/'snapshot.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8', newline='\n')
        for f in tmp.iterdir():
            dst = out / f.name
            if dst.exists() and dst.read_bytes() != f.read_bytes():
                raise FileExistsError(f'{dst} differs; use --out with a new folder to compare snapshots')
        for f in tmp.iterdir():
            if not (out/f.name).exists():
                (out/f.name).write_bytes(f.read_bytes())
    print(f'{len(stock)} SKUs; {len(sales)} SKU-days; {len(orders)} open PO lines; {start} to {end}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT/'data')
    fetch(parser.parse_args().out)
