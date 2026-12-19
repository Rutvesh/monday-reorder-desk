from boardchecks import *
r=QA('e6'); out=s.parent/'screenshots'
r.tab('Inventory overview'); time.sleep(1.2)
print('before:', r.js('('+r.table('Priority products')+')||""').__getitem__(slice(0,140)))
bar="document.querySelector('.visualContainer[aria-label^=\"Alerts by buyer action\"] svg rect.bar')"
r.click(bar); time.sleep(2.0)
print('after click bar:', r.js('('+r.table('Priority products')+')||""').__getitem__(slice(0,140)))
r.kpi('Scenario gap','5,398'); r.kpi('Threshold alerts','89'); r.kpi('Gross target gap','11,703')
print('cross-filter KPIs ok')
r.click(bar); time.sleep(2.0)
print('after unclick:', r.js('('+r.table('Priority products')+')||""').__getitem__(slice(0,100)))
r.kpi('Scenario gap','16,869'); r.kpi('Threshold alerts','186')
print('cleared ok')
