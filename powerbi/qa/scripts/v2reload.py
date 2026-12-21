import sys, time
from boardchecks import *
r=Report(sys.argv[1])
r.js("document.querySelector('button[data-unique-id=\"Ribbon-refreshVisualContainer\"]')||0")
print(r.js(r'''JSON.stringify([...document.querySelectorAll('.visualContainer')].filter(e=>/error/i.test(e.getAttribute('aria-label')||'')).map(e=>e.getAttribute('aria-label')))'''))
