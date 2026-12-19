from boardchecks import *
r=QA('e6'); out=s.parent/'screenshots'
r.tab('Shortage queue'); time.sleep(1.5)
r.pick('On-time share (%)','50'); time.sleep(1.5)
r.kpi('Scenario gap','16,869'); print('queue 50% restored')
# go to item inspection via nav button
r.nav('Item inspection'); time.sleep(1.5)
print('inspection slicers:', r.js("[...document.querySelectorAll('.slicer-dropdown-menu')].map(e=>e.getAttribute('aria-label')+'='+e.innerText.trim())"))
print('focus:', r.js("document.querySelector('.card[aria-label^=\"Product in focus\"]')?.getAttribute('aria-label')"))
print('buttons:', r.js("[...document.querySelectorAll('.visualContainer[aria-label^=\"New item search\"],.visualContainer[aria-label^=\"Back\"]')].map(e=>e.getAttribute('aria-label'))"))
# select a product via slicer
r.pick('Product','Elastic webbing roll / Ivory / 25 mm'); time.sleep(1.5)
print('focus after pick:', r.js("document.querySelector('.card[aria-label^=\"Product in focus\"]')?.getAttribute('aria-label')"))
r.kpi('Gross target gap','375'); print('slicer pick ok')
# New item search bookmark resets product and arrival
r.action(va('New item search . Clear the selected SKU and search filters; restore 50% arrival')); time.sleep(2.0)
print('focus after reset:', r.js("document.querySelector('.card[aria-label^=\"Product in focus\"]')?.getAttribute('aria-label')"))
print('slicers after reset:', r.js("[...document.querySelectorAll('.slicer-dropdown-menu')].map(e=>e.getAttribute('aria-label')+'='+e.innerText.trim())"))
print('kpis after reset:', r.js("[...document.querySelectorAll('.card')].map(e=>e.getAttribute('aria-label')).slice(0,6)"))
