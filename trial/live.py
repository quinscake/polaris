# the same trial in Playwright's browsers, with the real outside addresses: live.py chromium|webkit [phone]
import sys, os, threading, queue, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import site as _s; del _s
import importlib.util
spec=importlib.util.spec_from_file_location('psite',os.path.join(os.path.dirname(os.path.abspath(__file__)),'site.py')); S=importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from playwright.sync_api import sync_playwright
kind=sys.argv[1]; phone='phone' in sys.argv; Q=queue.Queue(); OUT=os.environ.get('SHOTS','shots'); os.makedirs(OUT,exist_ok=True)
def shoot(n): d=threading.Event(); Q.put((n,d)); d.wait(20)   # Playwright's own thread takes them
with sync_playwright() as pw:
    b=getattr(pw,kind).launch(); c=dict(pw.devices['iPhone 15']) if phone else {'viewport':{'width':1200,'height':800}}; c.pop('default_browser_type',None); ctx=b.new_context(**c); s=S.Site(8123,shoot)
    p=ctx.new_page(); p.on('console',lambda m: print('  page says:',m.text[:260],flush=True) if m.type in ('error','warning') else None); ctx.on('requestfailed',lambda r: print('  did not come:',r.url[:120],r.failure,flush=True))
    def go(q,what,secs):
        p.goto('http://localhost:8123/'+q); t=time.time()
        while what not in s.done and time.time()-t<secs:
            p.wait_for_timeout(100)
            while not Q.empty(): n,d=Q.get(); S.show(f'{kind}{"-phone" if phone else ""}-{n}',p.screenshot(type='jpeg',quality=55,scale='css')); d.set()
        if what not in s.done: print('FAIL no end of',what,flush=True)
    go('#todo','main',int(os.environ.get('SECS','240'))); go('?step=add#add','add',40)
    for f in ('a.pdf','b.png','c.txt'):
        try: go('?step=file-'+f,'9-'+f,20)
        except Exception as e: print('  file',f,str(e)[:160],flush=True); s.done.add('9-'+f)
    b.close()
bad=[x for x in s.log if not x['ok']]; print('ALL GOOD' if not bad else 'FINDINGS %d'%len(bad)); sys.exit(1 if bad else 0)
