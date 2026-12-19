from boardchecks import *
from comtypes import COMError
import subprocess
r=QA(sys.argv[1]);r.kpi('SKUs checked','(Blank)');cmd=qs('button[data-unique-id="Ribbon-refreshQueriesSplit"][aria-label="Refresh"]');r.need(cmd);r.click(cmd);end=time.monotonic()+65
while time.monotonic()<end:
 if r.js('!!'+card('SKUs checked','600')):break
 for h in r.desk.wins():
  if h==r.desk.main():continue
  try:names=[e.CurrentName for e in r.desk.nodes(h) if e.CurrentName and not e.CurrentIsOffscreen]
  except (OSError,COMError):continue
  if any('cyclic reference' in n or 'blocked by' in n for n in names):raise RuntimeError(str(names[-8:]))
 time.sleep(.3)
else:raise TimeoutError('No loaded data after one Home refresh')
r.kpi('Threshold alerts','186');r.kpi('Gross target gap','24,550');r.kpi('Scenario gap','16,869');pid=(s/(sys.argv[1]+'.pid')).read_text().strip();port=subprocess.check_output([sys.executable,str(s/'port.py'),pid],text=True).strip();subprocess.run(['powershell.exe','-NoProfile','-File',str(s/'dax.ps1'),'-AppId',pid,'-Port',port],check=True,timeout=25);print('Cache-free Home refresh passed with native DAX and visible KPIs.')
