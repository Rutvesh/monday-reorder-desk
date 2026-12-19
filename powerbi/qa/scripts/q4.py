from boardchecks import *
r=QA('e6'); out=s.parent/'screenshots'
r.tab('Inventory overview'); time.sleep(1.2)
r.pick('On-time share (%)','100'); time.sleep(1.5)
r.kpi('Scenario gap','10,095'); print('100% scenario ok')
r.pick('On-time share (%)','0'); time.sleep(1.5)
r.kpi('Scenario gap','24,550'); print('0% scenario ok')
r.pick('On-time share (%)','50'); time.sleep(1.5)
r.kpi('Scenario gap','16,869'); print('50% scenario ok')
# slicer Clear all: pick buyer action then clear
r.pick('Buyer action','Review purchase'); time.sleep(1.5)
r.kpi('Threshold alerts','52'); r.kpi('Gross target gap','7,300')
print('buyer action slicer ok')
r.click(va('Clear all slicers . Clear the slicer selections on this page')); time.sleep(1.5)
r.kpi('Threshold alerts','186'); r.kpi('Gross target gap','24,550')
print('clear slicers ok')
