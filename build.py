"""Build the Monday Reorder Desk deliverables from the bundled snapshot, offline."""
import argparse
import csv
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TABLES = ('stock', 'sales_daily', 'open_po_lines')


def load_snapshot(db):
    meta = json.loads((ROOT/'data/snapshot.json').read_text(encoding='utf-8'))
    end = date.fromisoformat(meta['window_end'])
    if date.fromisoformat(meta['window_start']) != end - timedelta(days=27):
        raise ValueError('Expected a 28-day inclusive sales window')
    db.executescript((ROOT/'sql/schema.sql').read_text(encoding='utf-8'))
    data = ROOT/'data'
    demo = json.loads((data/'textile_demo/manifest.json').read_text(encoding='utf-8'))
    for folder, manifest, label in [(data, meta, 'Microsoft WWI'), (data/'textile_demo', demo, 'Simulated textile')]:
        for name in TABLES:
            path = folder/f'{name}.csv'; info = manifest['extracts'][path.name]
            if hashlib.sha256(path.read_bytes()).hexdigest() != info['sha256']:
                raise ValueError(f'{path} differs from the documented snapshot')
            cols = [r[1] for r in db.execute(f'PRAGMA table_info({name})')]
            with path.open(encoding='utf-8', newline='') as f:
                reader = csv.reader(f)
                if next(reader) != [c for c in cols if c != 'source']:
                    raise ValueError(f'Unexpected column order in {path}')
                before = db.total_changes
                db.executemany(f'INSERT INTO {name} VALUES ({",".join("?" for _ in cols)})',
                               (row + [label] if name == 'stock' else row for row in reader))
                if db.total_changes - before != info['rows']:
                    raise ValueError(f'Row count mismatch: {path}')
    return meta


def analyse(db, end):
    db.row_factory = sqlite3.Row
    sql = (ROOT/'sql/reorder.sql').read_text(encoding='utf-8')
    return [dict(r) for r in db.execute(sql, {'as_of': end})]


def build(dest):
    from tools.workbook import write_workbook
    from tools.powerbi import write_project

    outputs = dest/'outputs'; outputs.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(':memory:')) as db:
        meta = load_snapshot(db)
        review = analyse(db, meta['window_end'])
        source = {k: [dict(r) for r in db.execute(f'SELECT * FROM {k} ORDER BY 1,2')] for k in TABLES}
    if len(review) != len(source['stock']) or len({r['sku'] for r in review}) != len(review):
        raise ValueError('Results no longer have one row per SKU')
    with (outputs/'reorder_review.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(review[0]), lineterminator='\n'); w.writeheader(); w.writerows(review)
    write_workbook(outputs/'reconciliation.xlsx', meta, source, review)
    days = [(date.fromisoformat(meta['window_start']) + timedelta(days=i)).isoformat() for i in range(28)]
    indices = {day: i for i, day in enumerate(days)}
    history = {r['sku']: [0]*len(days) for r in review}
    for sale in source['sales_daily']:
        if sale['day'] in indices:
            history[sale['sku']][indices[sale['day']]] = sale['units']
    if any(sum(history[r['sku']]) != r['sales_28d'] for r in review):
        raise ValueError('Sales history does not reconcile to the decision queue')
    payload = dict(days=days, rows=review, orders=source['open_po_lines'], history=history)
    text = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('<', chr(92)+'u003c')
    template = ROOT/'tools'
    page = (template/'preview.html').read_text(encoding='utf-8')
    for token, part in [('@@STYLE@@', 'desk.css'), ('@@APP@@', 'desk.js')]:
        page = page.replace(token, (template/part).read_text(encoding='utf-8'))
    (outputs/'buyer_desk.html').write_text(page.replace('@@SNAPSHOT@@', text), encoding='utf-8')
    write_project(dest/'powerbi', review, source['open_po_lines'], meta, days, history)
    flagged = [r for r in review if r['flagged']]
    print(f"{len(review)} SKUs; {len(flagged)} alerts; gross gap {sum(r['gross_gap'] for r in flagged)} units; "
          f"gap if all outstanding supply arrives {sum(r['gap_if_all_arrive'] for r in flagged)} units.")
    print(f'Deliverables: {dest.resolve()}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT, help='output root; use a fresh folder to preserve personal edits')
    build(parser.parse_args().out)
