from reportview import *
from PIL import Image
from io import BytesIO
j=json.dumps
qs=lambda sel:'document.querySelector('+j(sel)+')'
va=lambda label:qs('.visualContainer[aria-label^="'+label+'"]')
combo=lambda name:qs('.slicer-dropdown-menu[aria-label="'+name+'"]')
card=lambda title,val:qs('.card[aria-label="'+title+' '+str(val)+'."]')
current="document.querySelector('.section.dynamic.selected .textLabel')?.title"
class QA(Report):
 def __init__(self,tag):
  super().__init__(tag)
  from loomui import Desk,w,wc
  self.desk=Desk((s/(tag+'.pid')).read_text());w.ShowWindow(self.desk.main(),wc.SW_MAXIMIZE)
  self.call('Page.bringToFront');self.call('Emulation.setFocusEmulationEnabled',enabled=True)
 def need(self,exp):return self.wait('!!('+exp+')',40)
 def kpi(self,k,v):self.need(card(k,v))
 def tab(self,name):
  self.click(qs('.section.dynamic .textLabel[title="'+name+'"]'));self.wait(current+'==='+j(name))
 def action(self,element):
  self.call('Input.dispatchKeyEvent',type='keyDown',key='Control',code='ControlLeft',windowsVirtualKeyCode=17,modifiers=2)
  try:self.click(element,ctrl=True)
  finally:self.call('Input.dispatchKeyEvent',type='keyUp',key='Control',code='ControlLeft',windowsVirtualKeyCode=17)
 def nav(self,target):
  self.action(va('Page navigation . Open '+target));self.wait(current+'==='+j(target))
 def pick(self,field,val,search=None):
  c=combo(field);self.need(c)
  if self.js('('+c+').innerText.trim()')==val:return
  popup='document.getElementById(('+c+").getAttribute('aria-controls'))"
  visible='('+popup+')?.getBoundingClientRect().width>0'
  if not self.js(visible):
   items=self.desk.byname(field,'combo box');assert len(items)==1,(field,len(items));self.desk.expand(items[0]);self.wait(visible,25)
  if search:
   box='('+popup+").querySelector('input')";self.need(box);self.js('('+box+').focus()');self.call('Input.insertText',text=search)
  opt='('+popup+').querySelector('+j('.slicerItemContainer[title="'+val+'"]')+')';self.wait('('+opt+')?.getBoundingClientRect().width>0');self.js('('+opt+').click()');self.wait('('+c+").innerText.trim()==="+j(val))
  if self.js('('+popup+')?.getBoundingClientRect().width>0'):self.key('Escape','Escape',27)
 def table(self,title):return va(title)+"?.innerText.replace(/\s+/g,' ')"
 def subset(self,title,*words):
  for word in words:self.wait('('+self.table(title)+"||'').includes("+j(word)+')')
 def cell(self,title,value):return f"[...(({va(title)})?.querySelectorAll('.main-cell')||[])].find(e=>e.textContent.trim()==={j(str(value))})"
 def quiet(self):self.call('Input.dispatchMouseEvent',type='mouseMoved',x=5,y=1)
 def picture(self,path):
  self.quiet(); ratio=1440/810
  self.call('Emulation.setDeviceMetricsOverride',width=2180,height=1250,deviceScaleFactor=1,mobile=False)
  geometry="(()=>{const a=document.querySelector('.displayArea').getBoundingClientRect();return [a.x,a.y,a.width,a.height,innerWidth,innerHeight]})()";last=None;until=time.monotonic()+45;stable=0
  while time.monotonic()<until:
   g=self.js(geometry); stable=stable+1 if g==last and g[2]>=1400 else 0; last=g
   if stable>=4:break
   time.sleep(.16)
  assert stable>=4,g
  raw=self.call('Page.captureScreenshot',format='png',fromSurface=True,captureBeyondViewport=False);im=Image.open(BytesIO(base64.b64decode(raw['data']))).convert('RGB');g2=self.js(geometry);assert g==g2,(g,g2);x,y,width,height,ww,hh=g;k=im.width/ww;assert abs(k-im.height/hh)<.01
  # Desktop owns a 20px margin at the bottom/top of its edit canvas. Keep the entire native page, not surrounding application UI.
  cr=im.crop(tuple(round(a*k) for a in (x,y,x+width,y+height)));px=cr.getpixel((10,10));assert sum(px)<500 and px[0]<230,px;cr.save(path);print('Native canvas:',path.name,cr.size,flush=True)
