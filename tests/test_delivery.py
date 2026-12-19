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
from tools.powerbi import INV, PO, DAILY, SHARE
from tools.textile_demo import save as save_demo


class DeliveryTests(unittest.TestCase):
    def test_clean_offline_rebuild(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp); build(root)
            outputs = root/'outputs'
            with (outputs/'reorder_review.csv').open(encoding='utf-8',newline='') as f:
                csv_rows = list(csv.DictReader(f))
            html = (outputs/'buyer_desk.html').read_text(encoding='utf-8')
            preview = json.loads(re.search(r'id="snapshot">(.*?)</script>',html,re.S)[1])
            self.assertEqual([{k:str(v) for k,v in r.items()} for r in preview['rows']],csv_rows)
            entry = next((root/'powerbi').glob('*.pbip'))
            report = entry.parent/json.loads(entry.read_text())['artifacts'][0]['report']['path']
            model_dir = report/json.loads((report/'definition.pbir').read_text())['datasetReference']['byPath']['path']
            self.assertEqual([p.name for p in (model_dir/'.pbi').iterdir()],['editorSettings.json'])
            self.assertIs(json.loads((model_dir/'.pbi/editorSettings.json').read_text())['parallelQueryLoading'],False)
            model = json.loads((model_dir/'model.bim').read_text())['model']
            self.assertEqual(model['relationships'][0]['toTable'],'Inventory')
            sales_day=next(c for c in model['tables'][2]['columns'] if c['name']=='Day')
            self.assertEqual((sales_day['dataType'],sales_day['formatString']),('dateTime','d MMM'))
            condition=next(c for c in model['tables'][0]['columns'] if c['name']=='Stock condition')
            self.assertEqual(condition['sourceColumn'],'Stock condition')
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
            self.assertNotIn('@@',html)
            pages = report/'definition/pages'; order = json.loads((pages/'pages.json').read_text())
            ids=order['pageOrder']
            self.assertEqual(order['activePageName'],ids[0])
            pagespec=[json.loads((pages/i/'page.json').read_text()) for i in ids]
            self.assertEqual([p['displayName'] for p in pagespec],['Inventory overview','Shortage queue','Supply exposure','Item inspection'])
            assets=report/'StaticResources/RegisteredResources'
            self.assertEqual({f.name for f in assets.iterdir()},{'ember-canvas.png','ember-theme.json'})
            marks=report/'definition/bookmarks'; reset_id=json.loads((marks/'bookmarks.json').read_text())['items'][0]['name']
            reset=json.loads((marks/(reset_id+'.bookmark.json')).read_text())['explorationState']
            self.assertEqual(reset['activeSection'],ids[3])
            reset_page=reset['sections'][ids[3]]
            self.assertNotIn('filter',reset_page['filters']['byExpr'][0])
            self.assertEqual(reset_page['filters']['byExpr'][0]['name'],pagespec[3]['filterConfig']['filters'][0]['name'])
            reset_links=[]
            for page in pagespec:
                image=page['objects']['background'][0]['properties']['image']['image']['url']['expr']['ResourcePackageItem']
                self.assertTrue((assets/image['ItemName']).is_file())
                nav=set(); slicers=[]
                for f in (pages/page['name']/'visuals').glob('*/visual.json'):
                    spec=json.loads(f.read_text(encoding='utf-8')); v=spec['visual']; pos=spec['position']
                    self.assertTrue(0<=pos['x']<pos['x']+pos['width']<=page['width'])
                    self.assertTrue(0<=pos['y']<pos['y']+pos['height']<=page['height'])
                    frame=v.get('visualContainerObjects',{})
                    if v['visualType']=='slicer':
                        slicers.append(frame['title'][0]['properties']['background']['solid']['color']['expr']['Literal']['Value'])
                        if v.get('syncGroup',{}).get('groupName')=='Ember On-time share (%)':
                            filt=v['objects']['general'][0]['properties']['filter']['filter']
                            self.assertEqual(filt['Where'][0]['Condition']['In']['Values'],[[{'Literal':{'Value':'50L'}}]])
                    for link in frame.get('visualLink',[]):
                        bookmark=link['properties'].get('bookmark')
                        if bookmark:reset_links.append((page['name'],bookmark['expr']['Literal']['Value'].strip("'")))
                        target=link['properties'].get('navigationSection');
                        if target: nav.add(target['expr']['Literal']['Value'].strip("'"))
                self.assertEqual(nav,set(ids));self.assertEqual(len(set(slicers)),len(slicers));self.assertGreaterEqual(len(slicers),3)
            self.assertEqual(reset_links,[(ids[3],reset_id)])
            drill=pagespec[3]['pageBinding'];self.assertEqual(drill['type'],'Drillthrough')
            self.assertEqual(drill['parameters'][0]['boundFilter'],pagespec[3]['filterConfig']['filters'][0]['name'])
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
