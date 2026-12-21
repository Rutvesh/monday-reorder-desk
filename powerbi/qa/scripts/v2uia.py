import sys
from loomui import *
tag=sys.argv[1]; pid=int((s/(tag+'.pid')).read_text()); d=Desk(pid)
for h in d.wins():
    try: names=[e.CurrentName for e in d.nodes(h) if e.CurrentName and not e.CurrentIsOffscreen and e.CurrentName not in d.wins()]
    except Exception as e: names=[str(e)]
    big=[n for n in names if len(n)>40]
    if big: print(h, ascii(big[:12])[:1500])
