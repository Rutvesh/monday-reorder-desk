import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import ROOT, analyse, load_snapshot


class ReorderTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)

    def test_snapshot(self):
        meta = load_snapshot(self.db)
        rows = analyse(self.db, meta['window_end'])
        self.assertEqual(len(rows), 600)
        self.assertEqual(len({r['sku'] for r in rows}), 600)
        sample = [r for r in rows if r['source'] == 'Microsoft WWI']
        demo = [r for r in rows if r['source'] == 'Simulated textile']
        self.assertEqual((len(sample),len(demo)), (227,373))
        self.assertEqual([r['gross_gap'] for r in sample if r['flagged']], [62,17])
        self.assertEqual(sum(r['flagged'] for r in rows), 186)
        def gap(p):
            return sum(max(0,r['gross_gap']-r['open_po_units']*p//100) for r in rows)
        self.assertEqual([gap(p) for p in (0,25,50,75,100)], [24550,20680,16869,13121,10095])
        self.assertEqual(sum(r['sales_28d'] for r in rows), self.db.execute('SELECT SUM(units) FROM sales_daily').fetchone()[0])

    def test_threshold_pack_conversion_and_no_join_multiplication(self):
        self.db.executescript((ROOT/'sql/schema.sql').read_text())
        self.db.executemany('INSERT INTO stock (sku,item,bin,on_hand,reorder_level,target_units) VALUES (?,?,?,?,?,?)', [
            (1,'at threshold','A',40,40,100), (2,'no supply','B',30,40,100),
            (3,'above threshold','C',41,40,100), (4,'covered','D',30,40,100),
            (5,'already at target','E',10,10,10)])
        self.db.executemany('INSERT INTO sales_daily VALUES (?,?,?)', [
            (1,'2016-05-03',99), (1,'2016-05-04',4), (1,'2016-05-31',6), (1,'2016-06-01',99)])
        self.db.executemany('INSERT INTO open_po_lines VALUES (?,?,?,?,?,?,?)', [
            (1,1,10,'2016-05-25',5,2,6), (2,1,10,'2016-05-25',2,0,6),
            (3,1,11,'2016-06-01',9,0,6), (4,4,12,'2016-05-31',9,2,10)])
        by = {r['sku']:r for r in analyse(self.db,'2016-05-31')}
        self.assertEqual((by[1]['flagged'],by[1]['gross_gap'],by[1]['open_po_units'],by[1]['open_pos'],by[1]['sales_28d'],by[1]['gap_if_all_arrive']), (1,60,30,1,10,30))
        self.assertEqual((by[2]['decision'],by[2]['gross_gap'],by[2]['sales_28d']), ('Review purchase',70,0))
        self.assertEqual((by[3]['flagged'],by[3]['gross_gap']), (0,0))
        self.assertEqual((by[4]['decision'],by[4]['gap_if_all_arrive']), ('Confirm PO arrival',0))
        self.assertEqual(by[5]['decision'], 'At target; no top-up')


if __name__ == '__main__':
    unittest.main()
