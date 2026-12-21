"""Choose this session's scratch Desktop Save As dialog and save to a file under the QA folder."""
import ctypes as ct, sys, time, psutil
from ctypes import wintypes as t
from pathlib import Path
import win32gui as w, win32con as c, win32process as ps
pid=int(sys.argv[1]); out=Path(sys.argv[2]).resolve(); scratch=Path(__file__).resolve().parent
pr=psutil.Process(pid)
assert pr.name().lower()=='pbidesktop.exe' and any('powerbi'+chr(92)+'qa' in a.lower() for a in pr.cmdline())
assert out.is_relative_to(scratch) and out.parent.is_dir() and not out.exists()
def dialogs():
    a=[]; w.EnumWindows(lambda h,_:a.append(h) if ps.GetWindowThreadProcessId(h)[1]==pid and w.IsWindowVisible(h) and w.GetClassName(h)=='#32770' and ('save' in w.GetWindowText(h).lower()) else None,None); return a
end=time.monotonic()+9
while not dialogs() and time.monotonic()<end: time.sleep(.12)
assert len(dialogs())==1, dialogs()
h=dialogs()[0]; children=[]
w.EnumChildWindows(h, lambda k,_: children.append(k), None)
send=ct.windll.user32.SendMessageW; send.argtypes=[t.HWND,t.UINT,t.WPARAM,t.LPARAM]; send.restype=t.LPARAM
ed=next(k for k in children if w.GetClassName(k)=='Edit' and w.GetDlgCtrlID(k)==1001 and w.IsWindowVisible(k))
target='*.pbix'; found=False
for combo in children:
    if w.GetClassName(combo)!='ComboBox' or not w.IsWindowVisible(combo): continue
    n=send(combo,c.CB_GETCOUNT,0,0)
    if not 0<n<10: continue
    opts=[]
    for i in range(n):
        b=ct.create_unicode_buffer(260); send(combo,c.CB_GETLBTEXT,i,ct.addressof(b)); opts.append(b.value)
    ix=next((i for i,a in enumerate(opts) if target in a.lower()),None)
    if ix is None: continue
    if send(combo,c.CB_GETCURSEL,0,0)!=ix:
        assert send(combo,c.CB_SETCURSEL,ix,0)==ix; control=w.GetDlgCtrlID(combo)
        for event in (c.CBN_SELCHANGE,c.CBN_SELENDOK): send(w.GetParent(combo),c.WM_COMMAND,control|(event<<16),combo)
        print('Selected native format:', opts[ix], flush=True)
    assert send(combo,c.CB_GETCURSEL,0,0)==ix; found=True; break
assert found
send(ed,c.EM_SETSEL,0,-1); raw=ct.create_unicode_buffer(str(out)); send(ed,c.EM_REPLACESEL,1,ct.addressof(raw))
buf=ct.create_unicode_buffer(1024); send(ed,c.WM_GETTEXT,len(buf),ct.addressof(buf)); assert buf.value==str(out)
btn=w.GetDlgItem(h,1); assert w.GetWindowText(btn).replace('&','').lower() in ('save','export')
w.PostMessage(btn,c.BM_CLICK,0,0)
end=time.monotonic()+40
while time.monotonic()<end and not(out.is_file() and out.stat().st_size): time.sleep(.16)
assert out.is_file(), out
print('Saved', out, out.stat().st_size)
