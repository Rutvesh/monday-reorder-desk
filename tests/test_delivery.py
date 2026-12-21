import base64
import csv
import json
import re
import sys
import unittest
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import build
from tools.powerbi import INV, PO, DAILY, SHARE, MEASURES
from tools.textile_demo import save as save_demo

PAGES = ['Inventory overview', 'Shortage queue', 'Supply exposure', 'Item inspection']
SYNCED = {'Ember Data source', 'Ember Buyer action', 'Ember On-time share (%)'}


def views(page_dir):
    for f in (page_dir/'visuals').glob('*/visual.json'):
        yield json.loads(f.read_text(encoding='utf-8'))


def projection_refs(visual):
    state = visual.get('query', {}).get('queryState', {})
    out = []
    for group in state.values():
        for p in group.get('projections', []):
            out.append(p['queryRef'])
    return out


class DeliveryTests(unittest.TestCase):
    def test_clean_offline_rebuild(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp); build(root)
            outputs = root/'outputs'
            with (outputs/'reorder_review.csv').open(encoding='utf-8',newline='') as f:
                csv_rows = list(csv.DictReader(f))
            html = (outputs/'buyer_desk.html').read_text(encoding='utf-8')
            preview = json.loads(re.search(r'id="snapshot">(.*?)</script>',html,re.S)[1])
            # The snapshot writes SQL NULLs as JSON null; the CSV writer writes them as ''.
            blank = lambda v: '' if v is None else str(v)
            self.assertEqual([{k:blank(v) for k,v in r.items()} for r in preview['rows']],csv_rows)
            self.assertEqual(len(csv_rows),600)
            self.assertEqual(len(csv_rows[0]),len(INV))
            self.assertEqual(sum(1 for r in csv_rows if r['decision']==''),414)
            self.assertEqual(sum(1 for r in csv_rows if r['priority_level']=='Critical'),168)
            self.assertEqual(sum(1 for r in csv_rows if r['priority_level']=='Attention'),18)
            self.assertEqual(sum(float(r['reorder_qty']) for r in csv_rows),24550)
            self.assertEqual(sum(1 for r in csv_rows if r['stock_coverage_days']==''),8)
            entry = next((root/'powerbi').glob('*.pbip'))
            report = entry.parent/json.loads(entry.read_text())['artifacts'][0]['report']['path']
            model_dir = report/json.loads((report/'definition.pbir').read_text())['datasetReference']['byPath']['path']
            self.assertEqual([p.name for p in (model_dir/'.pbi').iterdir()],['editorSettings.json'])
            self.assertIs(json.loads((model_dir/'.pbi/editorSettings.json').read_text())['parallelQueryLoading'],False)
            model = json.loads((model_dir/'model.bim').read_text())['model']
            self.assertEqual(model['relationships'][0]['toTable'],'Inventory')
            tables = {t['name']:t for t in model['tables']}
            sales_day=next(c for c in tables['Daily sales']['columns'] if c['name']=='Day')
            self.assertEqual((sales_day['dataType'],sales_day['formatString']),('dateTime','d MMM'))
            inventory_cols = [c['name'] for c in tables['Inventory']['columns']]
            self.assertEqual(inventory_cols,list(INV.values())+['Stock condition','Urgency'])
            po_cols = [c['name'] for c in tables['Outstanding supply']['columns']]
            self.assertEqual(po_cols,list(PO.values())+['Open units','PO status'])
            self.assertEqual({c['name'] for c in tables['Inventory']['columns'] if c['dataType']=='double'},{'Stock coverage (days)'})
            measures = {x['name'] for x in tables['Inventory']['measures']}
            self.assertTrue(set(MEASURES) <= measures)
            self.assertEqual({x['name'] for x in tables['Daily sales']['measures']},{'Invoiced units'})
            self.assertEqual(len(preview['rows']), 600)
            self.assertEqual(len(preview['days']),28)
            for r in preview['rows']:
                self.assertEqual(sum(preview['history'][str(r['sku'])]),r['sales_28d'])
            daily = [dict(sku=int(sku),day=day,units=v) for sku,vs in preview['history'].items() for day,v in zip(preview['days'],vs,strict=True)]
            expected = [(INV, preview['rows']), (PO, preview['orders']), (DAILY,daily), (SHARE,[{'pct':p} for p in (0,25,50,75,100)])]
            for table,(mapping,records) in zip(model['tables'],expected,strict=True):
                m=''.join(table['partitions'][0]['source']['expression'])
                encoded=m.split('Binary.FromText("',1)[1].split('"',1)[0]
                rows=json.loads(zlib.decompress(base64.b64decode(encoded), wbits=-15))
                self.assertEqual(rows,[[r[k] for k in mapping] for r in records])
                if table['name'] in ('Inventory','Outstanding supply'):
                    self.assertIn('Table.AddColumn(',m)
            self.assertNotIn('@@',html)
            pages = report/'definition/pages'; order = json.loads((pages/'pages.json').read_text())
            ids=order['pageOrder']
            self.assertEqual(order['activePageName'],ids[0])
            pagespec=[json.loads((pages/i/'page.json').read_text()) for i in ids]
            self.assertEqual([p['displayName'] for p in pagespec],PAGES)
            self.assertFalse((report/'definition/bookmarks').exists())
            assets=report/'StaticResources/RegisteredResources'
            self.assertEqual({f.name for f in assets.iterdir()},{'ember-canvas.png','ember-theme.json'})
            theme = json.loads((assets/'ember-theme.json').read_text())
            self.assertEqual(theme['dataColors'][:2],['#E0A63F','#58A39B'])
            self.assertEqual(theme['background'],'#10151C')
            for page in pagespec:
                image=page['objects']['background'][0]['properties']['image']['image']['url']['expr']['ResourcePackageItem']
                self.assertTrue((assets/image['ItemName']).is_file())
                slicers=[]; tables_in_page=0
                for spec in views(pages/page['name']):
                    v=spec['visual']; pos=spec['position']
                    self.assertTrue(0<=pos['x']<pos['x']+pos['width']<=page['width'])
                    self.assertTrue(0<=pos['y']<pos['y']+pos['height']<=page['height'])
                    frame=v.get('visualContainerObjects',{})
                    self.assertNotIn('visualLink',frame)
                    self.assertNotIn('visualHeaderTooltip',frame)
                    self.assertEqual(v['visualType'] in ('actionButton','bookmarkNavigator'),False)
                    if v['visualType']=='slicer':
                        group=v.get('syncGroup',{}).get('groupName')
                        if group is not None:
                            self.assertIn(group,SYNCED); slicers.append(group)
                        if group=='Ember On-time share (%)':
                            filt=v['objects']['general'][0]['properties']['filter']['filter']
                            self.assertEqual(filt['Where'][0]['Condition']['In']['Values'],[[{'Literal':{'Value':'50L'}}]])
                            self.assertEqual(v['objects']['selection'][0]['properties']['singleSelect']['expr']['Literal']['Value'],'true')
                    if v['visualType']=='tableEx':
                        tables_in_page+=1
                        total=next(o for o in v['objects']['total'] if 'totals' in o['properties'])
                        self.assertEqual(total['properties']['totals']['expr']['Literal']['Value'],'false')
                self.assertEqual(len(slicers),len(set(slicers)))
                self.assertTrue(set(slicers) <= SYNCED)
                self.assertGreaterEqual(tables_in_page,1)
            self.assertEqual(set(sync for sync in SYNCED if any(
                v['visual'].get('syncGroup',{}).get('groupName')==sync
                for spec in (pages/i for i in ids) for v in views(pages/spec))),SYNCED)
            # Queue page stays filtered to flagged SKUs on open.
            queue = pagespec[1]['filterConfig']['filters']
            self.assertEqual(queue[0]['field']['Column']['Property'],'Threshold flag')
            self.assertEqual(queue[0]['filter']['Where'][0]['Condition']['In']['Values'],[[{'Literal':{'Value':'1L'}}]])
            # Overview table: urgency first, largest gap next, explicit widths, no total row.
            overview = [s for s in views(pages/ids[0]) if s['visual']['visualType']=='tableEx']
            self.assertEqual(len(overview),1)
            ov=overview[0]['visual']
            self.assertEqual(projection_refs(ov),['Inventory.'+k for k in ('SKU','Product','Urgency','Stock coverage (days)','Reorder level','On hand','Gross gap','Scenario gap','Buyer action')])
            sort=ov['query']['sortDefinition']['sort']
            self.assertEqual([(s['field']['Column']['Property'],s['direction']) for s in sort],[('Urgency','Ascending'),('Gross gap','Descending')])
            widths={c['selector']['metadata']:c['properties']['value']['expr']['Literal']['Value'] for c in ov['objects']['columnWidth']}
            self.assertEqual(widths['Inventory.SKU'],'54D'); self.assertEqual(widths['Inventory.Gross gap'],'88D')
            self.assertEqual(sum(int(w[:-1]) for w in widths.values()),1155)
            self.assertEqual(len(pagespec[0]['visualInteractions']),2)
            self.assertEqual(len(pagespec[1]['visualInteractions']),1)
            self.assertNotIn('visualInteractions',pagespec[2])
            # Drillthrough lands on Item inspection through the SKU filter.
            drill=pagespec[3]['pageBinding'];self.assertEqual(drill['type'],'Drillthrough')
            self.assertEqual(drill['parameters'][0]['boundFilter'],pagespec[3]['filterConfig']['filters'][0]['name'])
            self.assertEqual(pagespec[3]['filterConfig']['filters'][0]['field']['Column']['Property'],'SKU')
            # Text data sources stay text in the shared TMDL definition, and model.bim stays in step with it.
            tmdl = model_dir/'definition'
            inventory_tmdl = (tmdl/'tables/Inventory.tmdl').read_text(encoding='utf-8')
            for name in ('Stock coverage (days)','Priority level','Stockout risk','Reorder quantity','Stock condition','Urgency'):
                self.assertIn('column '+('Urgency' if name=='Urgency' else "'"+name+"'"),inventory_tmdl)
            supply_tmdl = (tmdl/'tables/Outstanding supply.tmdl').read_text(encoding='utf-8')
            self.assertIn("column 'PO status'",supply_tmdl); self.assertIn("column 'Open units'",supply_tmdl)
            self.assertIn('measure \'Priority focus\'',inventory_tmdl)
            self.assertIn('fromColumn: \'Outstanding supply\'.SKU',(tmdl/'relationships.tmdl').read_text(encoding='utf-8'))
            self.assertEqual(sorted(p.name for p in (tmdl/'tables').iterdir()),sorted(['Arrival assumption.tmdl','Daily sales.tmdl','Inventory.tmdl','Outstanding supply.tmdl']))
            wb = load_workbook(outputs/'reconciliation.xlsx',read_only=True)
            try:
                self.assertEqual(wb['Check'].max_row-1,len(csv_rows))
                self.assertTrue(wb['Check']['E2'].value.startswith('=SUMIF('))
                self.assertIn('VLOOKUP(',wb['Check']['H2'].value)
                self.assertEqual(wb['Read me']['B17'].value,0.5)
                self.assertIn("'Read me'!$B$17",wb['Check']['J2'].value)
                self.assertTrue(wb['Read me']['B18'].value.startswith('=SUM(Check!J2:'))
            finally:
                wb.close()

    def test_simulation_regenerates_byte_for_byte(self):
        from build import ROOT
        with TemporaryDirectory() as tmp:
            out=Path(tmp); save_demo(out)
            for f in out.iterdir():
                self.assertEqual(f.read_bytes(), (ROOT/'data/textile_demo'/f.name).read_bytes(), f.name)


if __name__ == '__main__':
    unittest.main()
