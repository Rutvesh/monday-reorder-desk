import sys, time, re
from boardchecks import *
r=Report(sys.argv[1])
t=r.js("document.body.innerText")
for m in re.finditer(r'(?i)(error fetching|something.s wrong)', t):
    print('...', ascii(t[max(0,m.start()-100):m.start()+900])); break
d=r.js(r'''JSON.stringify([...document.querySelectorAll('[role=dialog],[class*=dialog],[class*=Dialog],[class*=errorDetail],[class*=ErrorDetail],[class*=popover]')].map(e=>[e.className.slice(0,60),e.innerText.slice(0,800)]))''')
print(ascii(d[:3000]))
