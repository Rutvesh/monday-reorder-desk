import sys, json, time
from boardchecks import *
r=Report(sys.argv[1])
print(r.js(r'''JSON.stringify([...document.querySelectorAll('.visualContainer')].map((e,i)=>[i,e.getAttribute('aria-label'), e.style.left, e.style.top, e.style.width, e.style.height]))'''))
