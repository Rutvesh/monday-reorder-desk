from loomui import *
for tag in sys.argv[1:]:
 pid=int((s/(tag+'.pid')).read_text());d=Desk(pid);p=psutil.Process(pid);h=d.main();print('Closing disposable test:',tag,flush=True)
 for other in (k for k in d.wins() if k!=h):
  els=d.nodes(other);err=any('queries are blocked' in (e.CurrentName or '') for e in els)
  if err:
   close=[e for e in els if e.CurrentLocalizedControlType=='button' and e.CurrentName=='Close' and not e.CurrentIsOffscreen];assert close;d.invoke(close[-1])
 w.PostMessage(h,wc.WM_CLOSE,0,0);deadline=time.monotonic()+20;answered=False
 try:p.wait(timeout=2)
 except psutil.TimeoutExpired:pass
 while p.is_running() and time.monotonic()<deadline:
  if not answered:
   for k in d.wins():
    els=d.nodes(k);choices=[e for e in els if e.CurrentLocalizedControlType=='button' and (e.CurrentName or '').replace('’',"'").lower() in ("don't save",'discard changes') and e.CurrentIsEnabled and not e.CurrentIsOffscreen];
    if choices:d.invoke(choices[0]);answered=True;break
  time.sleep(.2)
 print(tag,'closed' if not p.is_running() else 'still open',flush=True)
