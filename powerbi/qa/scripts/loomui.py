from pathlib import Path
import sys, re, time, ctypes, psutil
import win32gui as w, win32process as wp, win32con as wc
from comtypes import client
U=client.GetModule('UIAutomationCore.dll'); ui=client.CreateObject(U.CUIAutomation,interface=U.IUIAutomation)
s=Path(__file__).resolve().parent
class Desk:
 def __init__(self,pid):
  self.pid=int(pid);p=psutil.Process(self.pid);assert p.name().lower()=='pbidesktop.exe' and any('powerbi\qa' in a.lower() for a in p.cmdline())
 def wins(self):
  v=[];w.EnumWindows(lambda h,_:v.append(h) if wp.GetWindowThreadProcessId(h)[1]==self.pid and w.IsWindowVisible(h) else None,None);return v
 def main(self):return next(h for h in self.wins() if 'Monday Reorder Desk' in w.GetWindowText(h) and w.GetClassName(h).startswith('WindowsForms'))
 def nodes(self,handle=None,name=None,parent=None):
  root=ui.ElementFromHandle(handle or self.main()) if parent is None else parent
  cond=ui.CreateTrueCondition() if name is None else ui.CreatePropertyCondition(30005,name)
  ar=root.FindAll(4,cond);return [ar.GetElement(i) for i in range(ar.Length)]
 def info(self,e):
  rect=e.CurrentBoundingRectangle
  return (e.CurrentLocalizedControlType,e.CurrentName,e.CurrentClassName,e.CurrentAutomationId,bool(e.CurrentIsOffscreen),(rect.left,rect.top,rect.right,rect.bottom))
 def byname(self,name,typ=None):
  return [e for e in self.nodes(name=name) if not e.CurrentIsOffscreen and e.CurrentIsEnabled and (typ is None or e.CurrentLocalizedControlType==typ)]
 def invoke(self,e):e.GetCurrentPattern(10000).QueryInterface(U.IUIAutomationInvokePattern).Invoke()
 def select(self,e):e.GetCurrentPattern(10010).QueryInterface(U.IUIAutomationSelectionItemPattern).Select()
 def expand(self,e):e.GetCurrentPattern(10005).QueryInterface(U.IUIAutomationExpandCollapsePattern).Expand()
 def click(self,e,ctrl=False,right=False):
  import win32api as api
  h=self.main();r=e.CurrentBoundingRectangle;x=(r.left+r.right)//2;y=(r.top+r.bottom)//2
  assert w.GetForegroundWindow()==h and w.GetAncestor(w.WindowFromPoint((x,y)),2)==h,('Not foreground scratch report at point',x,y)
  api.SetCursorPos((x,y));
  if ctrl:api.keybd_event(wc.VK_CONTROL,0,0,0)
  try:
   api.mouse_event(wc.MOUSEEVENTF_RIGHTDOWN if right else wc.MOUSEEVENTF_LEFTDOWN,0,0,0,0);api.mouse_event(wc.MOUSEEVENTF_RIGHTUP if right else wc.MOUSEEVENTF_LEFTUP,0,0,0,0)
  finally:
   if ctrl:api.keybd_event(wc.VK_CONTROL,0,wc.KEYEVENTF_KEYUP,0)
if __name__=='__main__':
 ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)); d=Desk(sys.argv[1]);pattern=re.compile(sys.argv[2] if len(sys.argv)>2 else '.',re.I);seen=set();
 for h in d.wins():
  print('WINDOW',hex(h),w.GetWindowText(h));
  for e in d.nodes(h):
   try:
    if not e.CurrentIsOffscreen and (pattern.search(e.CurrentName or '') or pattern.search(e.CurrentClassName or '')):
     v=d.info(e);line=' '.join(str(t) for t in v)
     if line not in seen:print(line[:350]);seen.add(line)
   except OSError:pass
