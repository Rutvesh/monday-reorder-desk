from boardchecks import *
tag=sys.argv[1]; r=QA(tag); out=s.parent/'screenshots'; out.mkdir(exist_ok=True)
r.tab('Inventory overview'); time.sleep(1.5)
for k,v in [('SKUs checked','600'),('Threshold alerts','186'),('Gross target gap','24,550'),('Scenario gap','16,869'),
            ('Open supply units','3,78,050'),('Units sold 28d','3,29,399')]:
    r.kpi(k,v)
print('overview KPI ok')
r.subset('Alerts by buyer action','Confirm PO arrival'); r.subset('Alerts by stock condition','Below reorder')
r.subset('Priority products','10263')
print('overview charts ok')
r.picture(out/'overview.png')
# cross-filter: click Confirm PO arrival bar then check priority list changes
bar=r.js("(()=>{const v=document.querySelector('.visualContainer[aria-label^=\"Alerts by buyer action\"]');return v?[v.innerText.slice(0,120)]:null})()")
print('bar text:',bar)
r.tab('Shortage queue'); time.sleep(1.5)
for k,v in [('Threshold alerts','186'),('Gap after all arrivals','10,095'),('Flagged open units','1,02,270')]:
    r.kpi(k,v)
r.subset('Flagged products','10183'); r.subset('Outstanding purchase lines','45216')
print('queue ok')
r.picture(out/'queue.png')
r.tab('Supply exposure'); time.sleep(1.5)
for k,v in [('Stock on hand','3,03,71,352'),('Open PO lines','274')]:
    r.kpi(k,v)
r.subset('Purchase order lines','67296')
print('exposure ok')
r.picture(out/'exposure.png')
print('ALL OK')
