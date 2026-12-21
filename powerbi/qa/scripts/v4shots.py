import sys
from boardchecks import *
tag = sys.argv[1]
r = QA(tag)
qa = Path(__file__).resolve().parent.parent/'screenshots'
for i, name in enumerate(['Inventory overview', 'Shortage queue', 'Supply exposure', 'Item inspection']):
    r.call('Emulation.clearDeviceMetricsOverride')
    r.tab(name)
    time.sleep(2)
    print(name, 'errors:', ascii(r.js("[...document.querySelectorAll('[aria-label*=error i]')].map(e=>e.getAttribute('aria-label')).join(' || ')")), flush=True)
    print('cards:', ascii(r.js("[...document.querySelectorAll('.card')].map(e=>e.getAttribute('aria-label')).join(' | ')")), flush=True)
    try:
        r.picture(qa/f'v4_page{i}.png')
    except AssertionError as e:
        print('picture fail', ascii(str(e)), flush=True)
