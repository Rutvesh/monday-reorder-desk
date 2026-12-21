import sys, time, json
from boardchecks import *
tag=sys.argv[1]; r=QA(tag)
r.wait(current, 60)
print('page:', r.js(current), flush=True)
print('cards:', r.js("[...document.querySelectorAll('.card')].map(e=>e.getAttribute('aria-label')).join(' | ')"), flush=True)
print('errors:', r.js("[...document.querySelectorAll('[aria-label*=error i]')].map(e=>e.getAttribute('aria-label')).join(' || ')"), flush=True)
qa=Path(__file__).resolve().parent.parent/'screenshots'
r.picture(qa/'v2_overview.png')
print('done', flush=True)
