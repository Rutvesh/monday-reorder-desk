"""Optional Chrome integration check: pip install websocket-client; see README."""
import argparse
import base64
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

import websocket


def check(page, chrome, screenshot=None):
    uri = page.resolve(strict=True).as_uri()
    profile = Path(tempfile.mkdtemp(prefix='reorder-browser-'))
    proc = subprocess.Popen([str(chrome),'--headless=new','--no-first-run','--disable-sync','--disable-extensions',
                             '--disable-background-networking','--remote-debugging-port=0','--user-data-dir='+str(profile),uri],
                            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    ws = None
    try:
        endpoint=profile/'DevToolsActivePort'; deadline=time.monotonic()+20
        while not endpoint.exists() and time.monotonic()<deadline: time.sleep(.1)
        port=endpoint.read_text().splitlines()[0]
        with urlopen(f'http://127.0.0.1:{port}/json/list',timeout=5) as f: tabs=json.load(f)
        ws=websocket.create_connection(next(t['webSocketDebuggerUrl'] for t in tabs if t['url']==uri),suppress_origin=True,timeout=8)
        seq=0
        def cmd(method,params=None):
            nonlocal seq
            seq+=1;ws.send(json.dumps({'id':seq,'method':method,'params':params or {}}))
            while True:
                r=json.loads(ws.recv())
                if r.get('id')==seq:
                    if 'error' in r: raise RuntimeError(r['error'])
                    return r['result']
        def js(expression):
            r=cmd('Runtime.evaluate',dict(expression=expression,returnByValue=True));
            if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'])
            return r['result'].get('value')
        def setval(id,value,event='change'):
            js(f"document.getElementById('{id}').value={json.dumps(value)};document.getElementById('{id}').dispatchEvent(new Event('{event}'))")
        def click(selector): js(f'document.querySelector({json.dumps(selector)}).click()')
        def tx(id): return js(f"document.getElementById('{id}').textContent")
        def screen(w,h): cmd('Emulation.setDeviceMetricsOverride',dict(width=w,height=h,deviceScaleFactor=1,mobile=w<600))
        until=time.monotonic()+10
        while js("document.querySelectorAll('#rows button').length")!=8 and time.monotonic()<until:time.sleep(.05)
        screen(1480,1050)
        cmd('Emulation.setEmulatedMedia',{'features':[{'name':'prefers-color-scheme','value':'light'}]})
        assert [tx(k) for k in ['total','flags','gross','net']]==['600','186','24,550','16,869']
        assert js("document.querySelectorAll('#rows button').length")==8
        if screenshot:
            height=js('Math.ceil(document.documentElement.scrollHeight)')
            img=cmd('Page.captureScreenshot',{'captureBeyondViewport':True,'clip':dict(x=0,y=0,width=1480,height=height,scale=1),'format':'png'})
            screenshot.write_bytes(base64.b64decode(img['data']))
        for pct,result in [(0,'24,550'),(25,'20,680'),(75,'13,121'),(100,'10,095'),(50,'16,869')]:
            click(f'input[name=arrival][value="{pct}"]'); assert tx('net')==result
        click('#next');assert 'Page 2' in tx('count');click('#prev');assert 'Page 1' in tx('count')
        setval('sort','sku');ids=js("[...document.querySelectorAll('#rows button')].map(b=>+b.dataset.sku)");assert ids==sorted(ids)
        setval('action','Review purchase');assert 'of 52' in tx('count') and tx('reason')=='Review purchase'
        click('#reset');click('#allitems');assert 'of 600' in tx('count');setval('source','Microsoft WWI');assert [tx(k) for k in ['total','flags','gross','net']]==['227','2','79','0']
        setval('query','PO 2074','input');assert '2074' in tx('polines');setval('query','SKU 184','input');assert 'SKU 184' in tx('itemid') and '1–1 of 1' in tx('count')
        click('#range7');assert js("document.querySelectorAll('#daily tr').length")==7
        js("document.querySelector('#trend').focus()");cmd('Input.dispatchKeyEvent',{'type':'keyDown','key':'Home','code':'Home','windowsVirtualKeyCode':36});assert '25 May' in tx('readout')
        cmd('Input.dispatchKeyEvent',{'type':'keyDown','key':'ArrowRight','code':'ArrowRight','windowsVirtualKeyCode':39});assert '26 May' in tx('readout');click('#range28');assert '1,975 units' in tx('charttotal')
        js("(()=>{const g=document.querySelector('#trend'),p=new DOMPoint(34,20).matrixTransform(g.getScreenCTM());g.dispatchEvent(new PointerEvent('pointermove',{clientX:p.x,clientY:p.y}));})()");assert '4 May' in tx('readout')
        setval('query','absent-product-zzzz','input');assert tx('count')=='0 products' and js("document.querySelector('#itembody').hidden")
        click('#reset');setval('source','Simulated textile');assert tx('total')=='373';setval('query','SKU 10263','input');assert '186' in tx('facts') and '282' in tx('facts')
        screen(390,800);assert js('document.documentElement.scrollWidth<=innerWidth');click('#rows button');assert js("document.activeElement.id")== 'itemtitle'
        click('#back');assert js('document.activeElement.dataset.sku')=='10263'
        setval('query','','input');click('#theme');click('#theme');assert js('document.documentElement.dataset.theme')=='dark';assert js('document.documentElement.scrollWidth<=innerWidth')
        print('Chrome passed: source/action filters, exact search, sorting, pagination, 5 scenarios, SKU details, 7/28-day graph, pointer/keyboard, zero results, mobile and themes.')
    finally:
        if ws:
            try: ws.send(json.dumps({'id':999999,'method':'Browser.close'}));ws.close()
            except OSError: pass
        try: proc.wait(8)
        except subprocess.TimeoutExpired: proc.terminate();proc.wait(5)
        shutil.rmtree(profile,ignore_errors=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--page',type=Path,default=Path(__file__).resolve().parents[1]/'outputs/buyer_desk.html')
    p.add_argument('--chrome',default=shutil.which('google-chrome') or shutil.which('chromium') or r'C:\Program Files\Google\Chrome\Application\chrome.exe')
    p.add_argument('--screenshot',type=Path);a=p.parse_args();check(a.page,a.chrome,a.screenshot)
