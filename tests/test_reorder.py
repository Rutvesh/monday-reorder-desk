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
        self.assertEqual(sum(r['gross_gap'] - r['gap_if_all_arrive'] for r in rows), 14455)
        self.assertEqual(sum(r['reorder_qty'] for r in rows), 24550)
        self.assertTrue(all(r['reorder_qty'] == (r['gross_gap'] if r['flagged'] else 0) for r in rows))
        self.assertEqual({r['priority_level'] for r in rows if not r['flagged']}, {'Healthy'})
        self.assertEqual(sum(r['priority_level']=='Critical' for r in rows), 168)
        self.assertEqual(sum(r['priority_level']=='Attention' for r in rows), 18)
        for r in rows:
            if not r['flagged']:
                self.assertIsNone(r['decision'])
                self.assertEqual(r['priority_order'], 3)
            if r['sales_28d'] == 0:
                self.assertIsNone(r['stock_coverage_days'])
                self.assertEqual(r['stockout_risk'], 'Out of stock' if r['on_hand'] == 0 else 'No recent sales')
            else:
                self.assertAlmostEqual(r['stock_coverage_days'], round(r['on_hand']*28/r['sales_28d'], 2))
            if r['flagged']:
                low = r['on_hand'] == 0 or (r['stock_coverage_days'] is not None and r['stock_coverage_days'] < 7)
                self.assertEqual(r['priority_level'], 'Critical' if low else 'Attention')
        top = rows[0]
        self.assertEqual((top['sku'],top['priority_level'],top['gross_gap'],top['open_po_units'],top['stock_coverage_days'],top['decision']), (10263,'Critical',375,186,0.61,'Confirm ETA; review residual'))
        self.assertEqual(sum(r['stockout_risk']=='Out of stock' for r in rows), 21)
        self.assertEqual(sum(r['stockout_risk']=='Under 7 days' for r in rows), 167)
        self.assertEqual(sum(r['stockout_risk']=='7–14 days' for r in rows), 73)
        self.assertEqual(sum(r['stockout_risk']=='14+ days' for r in rows), 333)
        self.assertEqual(sum(r['stockout_risk']=='No recent sales' for r in rows), 6)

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
        self.assertEqual((by[1]['stock_coverage_days'],by[1]['priority_level'],by[1]['stockout_risk'],by[1]['reorder_qty']), (40*28/10,'Attention','14+ days',60))
        self.assertEqual((by[2]['stock_coverage_days'],by[2]['priority_level'],by[2]['stockout_risk']), (None,'Attention','No recent sales'))
        self.assertEqual((by[3]['decision'],by[3]['priority_level'],by[3]['priority_order'],by[3]['reorder_qty']), (None,'Healthy',3,0))
        self.assertEqual((by[4]['priority_level'],by[4]['stockout_risk']), ('Attention','No recent sales'))
        self.assertEqual(by[1]['decision'], 'Confirm ETA; review residual')


if __name__ == '__main__':
    unittest.main()
