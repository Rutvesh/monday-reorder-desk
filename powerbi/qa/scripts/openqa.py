import subprocess,time,os,sys,win32gui as w,win32process as wp,win32con as wc
from pathlib import Path
s=Path(__file__).resolve().parent;f=Path(sys.argv[1]).resolve(strict=True);tag=sys.argv[2];assert f.is_relative_to(s.parents[1]);ud=s/('wv-'+tag);ud.mkdir(exist_ok=False);env=dict(os.environ,WEBVIEW2_USER_DATA_FOLDER=str(ud),WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS='--remote-debugging-port=0 --remote-debugging-address=127.0.0.1 --disable-background-timer-throttling --disable-renderer-backgrounding');p=subprocess.Popen([r'D:\bin\PBIDesktop.exe',str(f)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);(s/(tag+'.pid')).write_text(str(p.pid));end=time.monotonic()+70
while time.monotonic()<end:
 a=[];w.EnumWindows(lambda h,_:a.append(h) if wp.GetWindowThreadProcessId(h)[1]==p.pid and w.IsWindowVisible(h) and w.GetWindowText(h).startswith(f.stem) else None,None)
 if a:
  w.ShowWindow(a[0],wc.SW_MAXIMIZE);print('Test window',p.pid,w.GetWindowText(a[0]));break
 if p.poll() is not None:raise RuntimeError(p.returncode)
 time.sleep(.2)
else:raise TimeoutError(f)
from urllib.request import urlopen
import json,psutil
end=time.monotonic()+15
while time.monotonic()<end:
 files=list(ud.rglob('DevToolsActivePort'))
 if files:
  port=int(files[0].read_text().splitlines()[0]);break
 time.sleep(.1)
else:raise RuntimeError('Isolated WebView did not expose local test endpoint')
children=psutil.Process(p.pid).children(recursive=True)
assert any(c.name().lower()=='msedgewebview2.exe' and any(str(ud).lower() in a.lower() for a in c.cmdline()) and any(n.laddr.ip=='127.0.0.1' and n.laddr.port==port and n.status=='LISTEN' for n in c.net_connections(kind='tcp')) for c in children);(s/(tag+'.port')).write_text(str(port));print('Verified loopback WebView port',port)
with urlopen(f'http://127.0.0.1:{port}/json/list',timeout=6) as f:print([(x['type'],x['title'][:65],x['url'][:115]) for x in json.load(f)])
