"""Close the sign-in email prompt windows of a disposable validation instance (never signs in)."""
import win32gui as w, win32con as c, win32process as wp, time, sys
pid=int(open(sys.argv[1]+'.pid').read())
for i in range(40):
    wins=[]
    w.EnumWindows(lambda h,_:wins.append(h) if wp.GetWindowThreadProcessId(h)[1]==pid and w.IsWindowVisible(h) and w.GetWindowText(h)=='Enter your email address' else None,None)
    if not wins: print('email prompts closed', i); break
    for h in wins: w.PostMessage(h,c.WM_SYSCOMMAND,c.SC_CLOSE,0)
    time.sleep(.8)
else: print('still open')
