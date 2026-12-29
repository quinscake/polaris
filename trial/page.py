import sys, json, time, http.client
from playwright.sync_api import sync_playwright
HOST='polaris.localhost:7652'; key=sys.argv[1]
def call(method,path,body=None):
    c=http.client.HTTPConnection('127.0.0.1',7652,timeout=30); c.request(method,path,json.dumps(body) if body is not None else None,{'Host':HOST,'Authorization':'Bearer '+key,'Content-Type':'application/json'}); return json.loads(c.getresponse().read() or b'null')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1366,'height':820}); g=c.new_page(); errs=[]; g.on('pageerror',lambda e:errs.append(str(e)[:200])); g.on('console',lambda m:errs.append('console: '+m.text[:200]) if m.type=='error' else None)
    g.on('response',lambda r:errs.append('%d %s'%(r.status,r.url)) if r.status>399 else None)
    c.add_init_script("var d=new Date(),q=n=>String(n).padStart(2,'0');try{localStorage.setItem('polaris:intro',d.getFullYear()+'-'+q(d.getMonth()+1)+'-'+q(d.getDate())+'-'+Math.floor(d.getHours()/4))}catch(e){}")
    t=time.time(); g.goto('http://'+HOST+'/api/in?code='+call('POST','/api/laptop/code',{})['code']); g.wait_for_selector('#td-text'); print('opens in %d ms'%((time.time()-t)*1000), g.url, g.title())
        for _ in range(300):
        if g.evaluate("!!JSON.parse(localStorage.getItem('kepler:v1')||'{}').sync"): break
        g.wait_for_timeout(50)
    else: print('no first sync')
    g.evaluate("location.hash='#todo'"); g.fill('#td-text','From the page'); g.press('#td-text','Enter'); g.wait_for_timeout(2600)
    print('status:',g.inner_text('#save-status') or 'quiet'); print('secure:',g.evaluate('isSecureContext'),'helper:',g.evaluate("navigator.serviceWorker?navigator.serviceWorker.getRegistrations().then(r=>r.length):'none'"))
    x=b.new_context().new_page(); r=x.goto('http://'+HOST+'/'); print('without a pass:',r.status); print('errors:',errs); b.close()
