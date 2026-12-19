from boardchecks import *
r=QA('e6')
def row(sku):
    return f"""(()=>{{const v=document.querySelector('.visualContainer[aria-label^="Flagged products"]');if(!v)return null;for(const g of v.querySelectorAll('.main-cell')){{if(g.textContent.replace(/\s/g,'')==={j(sku)}){{const rr=g.closest('.row')||g.closest('[role=row]')||g.parentElement;return rr;}}}}return null}})()"""
# click row cell SKU 10183 (first visible)
r.tab('Shortage queue'); time.sleep(1.5)
r.click(r.cell('Flagged products','10183')); time.sleep(1.0)
btn=r.js("(()=>{const b=document.querySelector('.visualContainer[aria-label^=\"Drill through\"]');return b?b.getAttribute('aria-label'):null})()")
print('drill btn:',btn)
r.action(va('Drill through . Inspect the selected SKU.')); time.sleep(2.5)
print('page now:', r.js(current))
print('focus card:', r.js("document.querySelector('.card[aria-label^=\"Product in focus\"]')?.getAttribute('aria-label')"))
r.kpi('Gross target gap','183'); r.kpi('Stock on hand','72'); r.kpi('Scenario gap','84')
print('drillthrough ok')
r.picture(s.parent/'screenshots'/'inspection.png')
# table evidence: PO line 70292? check inner text
print('po lines text:', r.js('('+r.table('Supplier evidence')+'||""').__getitem__(slice(0,200)) if False else r.js('('+r.table('Supplier evidence')+')')[:200])
# change arrival share to 0 and verify scenario gap 183
r.pick('On-time share (%)','0'); time.sleep(1.5)
r.kpi('Scenario gap','183'); print('0% in drill ok')
r.action(va('Back . Back')); time.sleep(2.0)
print('after back:', r.js(current))
