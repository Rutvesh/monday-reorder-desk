import base64,json,sys,time
from pathlib import Path
from urllib.request import urlopen
import psutil,websocket
s=Path(__file__).resolve().parent
class Report:
 def __init__(self,tag):
  pid=int((s/(tag+'.pid')).read_text());p=psutil.Process(pid);port=int((s/(tag+'.port')).read_text());ud=s/('wv-'+tag)
  assert p.name().lower()=='pbidesktop.exe' and any('powerbi\qa' in a.lower() for a in p.cmdline());assert next(i for i in ud.rglob('DevToolsActivePort')).read_text().splitlines()[0]==str(port)
  with urlopen(f'http://127.0.0.1:{port}/json/list',timeout=5) as f:t=next(i for i in json.load(f) if i['type']=='page' and i['url']=='https://ms-pbi.pbi.microsoft.com/minerva/reportView.html')
  self.ws=websocket.create_connection(t['webSocketDebuggerUrl'],suppress_origin=True,timeout=35);self.seq=0
 def call(self,method,**params):
  self.seq+=1;self.ws.send(json.dumps(dict(id=self.seq,method=method,params=params)))
  while True:
   r=json.loads(self.ws.recv())
   if r.get('id')==self.seq:
    if 'error' in r:raise RuntimeError(r['error'])
    return r['result']
 def js(self,exp):
  r=self.call('Runtime.evaluate',expression=exp,returnByValue=True)
  if 'exceptionDetails' in r:raise RuntimeError(r['exceptionDetails'].get('exception',{}).get('description',r['exceptionDetails']))
  return r['result'].get('value')
 def wait(self,exp,seconds=40):
  end=time.monotonic()+seconds
  while True:
   v=self.js(exp)
   if v:return v
   if time.monotonic()>end:raise TimeoutError(exp)
   time.sleep(.12)
 def click(self,el,ctrl=False,button='left'):
  pos=self.js(f'''(()=>{{let e=({el});if(!e)return null;let b=e.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2,b.width,b.height]}})()''');assert pos and pos[2]>0 and pos[3]>0,('No visible element',el,pos);x,y=pos[:2]
  self.call('Input.dispatchMouseEvent',type='mouseMoved',x=x,y=y);mods=2 if ctrl else 0
  self.call('Input.dispatchMouseEvent',type='mousePressed',x=x,y=y,button=button,buttons=1 if button=='left' else 2,modifiers=mods,clickCount=1)
  self.call('Input.dispatchMouseEvent',type='mouseReleased',x=x,y=y,button=button,buttons=0,modifiers=mods,clickCount=1)
 def key(self,key,code,num):
  for k in ('keyDown','keyUp'):self.call('Input.dispatchKeyEvent',type=k,key=key,code=code,windowsVirtualKeyCode=num)
 def snap(self,el,path):
  assert path.resolve().is_relative_to(s);clip=self.js(f'''(()=>{{const a=({el}).getBoundingClientRect();return {{x:a.x+scrollX,y:a.y+scrollY,width:a.width,height:a.height,scale:1}}}})()''');r=self.call('Page.captureScreenshot',format='png',fromSurface=True,captureBeyondViewport=True,clip=clip);path.write_bytes(base64.b64decode(r['data']));print(path.name,clip)
if __name__=='__main__':
 d=Report(sys.argv[1]);print(json.dumps(d.js(sys.argv[2]),ensure_ascii=False,indent=1))
