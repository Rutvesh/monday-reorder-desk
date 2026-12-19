"""Reproduce the explicitly simulated textile catalogue. No real merchant data."""
import argparse
import csv
import hashlib
import io
import json
from datetime import date, timedelta
from pathlib import Path
from random import Random

SOURCE = 'Simulated textile'
START = date(2016, 5, 4)
SEED = 60823
FABRICS = [
    ('Cotton poplin roll', ('5 m','10 m','15 m','20 m')),
    ('Twill tape reel', ('10 mm','15 mm','20 mm','25 mm')),
    ('Viscose lining roll', ('5 m','10 m','15 m','20 m')),
    ('Satin ribbon spool', ('6 mm','12 mm','18 mm','24 mm')),
    ('Canvas panel pack', ('30 cm','45 cm','60 cm','90 cm')),
    ('Cotton thread cone', ('500 m','1000 m','1500 m','2000 m')),
    ('Bias binding reel', ('12 mm','18 mm','25 mm','30 mm')),
    ('Interlock jersey roll', ('5 m','10 m','15 m','20 m')),
    ('Piping cord coil', ('2 mm','3 mm','4 mm','5 mm')),
    ('Organza ribbon spool', ('10 mm','15 mm','25 mm','40 mm')),
    ('Elastic webbing roll', ('12 mm','20 mm','25 mm','38 mm')),
    ('Linen swatch pack', ('10 pcs','20 pcs','30 pcs','40 pcs')),
]
SHADES = ('Indigo','Sand','Moss','Saffron','Slate','Ivory','Plum','Teal')
HEADERS = {'stock':['sku','item','bin','on_hand','reorder_level','target_units'],
           'sales_daily':['sku','day','units'],
           'open_po_lines':['line_id','sku','po_id','order_day','ordered_outers','received_outers','units_per_outer']}


def generate():
    rows = {name: [] for name in HEADERS}
    for i in range(373):
        rng = Random(SEED + i); sku = 10001 + i
        name, specs = FABRICS[i % len(FABRICS)]
        shade = SHADES[(i // len(FABRICS)) % len(SHADES)]
        item = f'{name} / {shade} / {specs[i // (len(FABRICS)*len(SHADES))]}'
        pack = rng.choice([2, 4, 6, 8, 12]); pace = rng.randint(2, 16)
        level = pace * rng.randint(3, 8); target = level + pace * rng.randint(7, 18)
        mode = i % 9
        held = (0 if i % 31 == 0 else level if i % 23 == 0 else
                rng.randrange(level) if mode < 4 else rng.randint(level + 1, target + 3*pace))
        rows['stock'].append((sku,item,f'TX-{i % 12 + 1:02}-{i // 12 + 1:02}',held,level,target))
        gap = max(0, target-held); lots = (gap + pack-1)//pack
        incoming = (0 if mode in (0,4,5,8) else max(1,lots//2) if mode in (1,6) else lots + rng.randrange(3))
        splits = [incoming] if incoming < 3 or i % 3 else [incoming//2, incoming-incoming//2]
        for j, outstanding in enumerate(splits):
            if not outstanding: continue
            received = rng.randrange(4); order_day = START + timedelta(days=rng.randint(12,27))
            rows['open_po_lines'].append((90000 + i*2+j, sku, 70000+i*2+j,order_day,received+outstanding,received,pack))
        for day in range(28):
            stamp = START + timedelta(days=day)
            units = rng.randint(0,2*pace) + (day//7 if i % 4 == 0 else 0)
            if stamp.weekday() >= 5: units //= 3
            if i % 53 == 0: units = 0
            if units: rows['sales_daily'].append((sku,stamp,units))
    return rows


def save(out):
    rows = generate(); files = {}; extracts = {}
    for name, fields in HEADERS.items():
        buf = io.StringIO(newline=''); w = csv.writer(buf,lineterminator='\n'); w.writerow(fields); w.writerows(rows[name]); raw=buf.getvalue().encode('utf-8'); filename=name+'.csv'
        files[filename]=raw; extracts[filename]={'rows':len(rows[name]),'sha256':hashlib.sha256(raw).hexdigest()}
    files['manifest.json']=(json.dumps({'source':SOURCE,'seed':SEED,'description':'Fictional sellable textile packs and rolls. Scenario training data, not observations from Surat or Microsoft.','extracts':extracts},indent=2)+'\n').encode()
    out.mkdir(parents=True,exist_ok=True)
    for n,raw in files.items():
        if (out/n).exists() and (out/n).read_bytes()!=raw: raise FileExistsError(f'{out/n} differs; choose a fresh --out')
    for n,raw in files.items():
        if not (out/n).exists(): (out/n).write_bytes(raw)
    print({k:len(v) for k,v in rows.items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'data/textile_demo'); save(parser.parse_args().out)
