import sys, time
from boardchecks import *
r=Report(sys.argv[1])
r.wait("!!document.querySelector('.visualContainer[aria-label^=\"Priority products\"] .cell, .visualContainer[aria-label^=\"Priority products\"] .main-cell, .visualContainer[aria-label^=\"Priority products\"] .pivotTableCellWrap')",30)
print(r.js(r'''document.querySelector('.visualContainer[aria-label^="Priority products"]').innerText.replace(/\s+/g,' ').slice(0,700)'''))
