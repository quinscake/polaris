# a small server for trials: Polaris with a made-up GitHub on the same address, and a script in the page that uses it and says what it saw
import http.server, json, base64, hashlib, threading, time, os, struct, zlib, datetime, urllib.parse
HERE=os.path.dirname(os.path.abspath(__file__)); APP=os.path.join(HERE,'..','index.html')
sha=lambda b: hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
def pdf():
    objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 400 300] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',None,b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>']
    st=b'BT /F1 36 Tf 40 150 Td (A made-up PDF) Tj ET'; objs[3]=b'<< /Length %d >>\nstream\n'%len(st)+st+b'\nendstream'; o=b'%PDF-1.4\n'; at=[]
    for i,x in enumerate(objs): at.append(len(o)); o+=b'%d 0 obj\n'%(i+1)+x+b'\nendobj\n'
    x=len(o); return o+b'xref\n0 6\n0000000000 65535 f \n'+b''.join(b'%010d 00000 n \n'%a for a in at)+b'trailer << /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF'%x
def png(w=200,h=120):
    raw=b''.join(b'\0'+bytes([200,80,40])*w for _ in range(h)); c=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw))+c(b'IEND',b'')
SPIN=b'''<!doctype html><style>body{margin:0;background:#10131f;color:#dfe8ff;font:16px system-ui}canvas{display:block;width:100%;height:220px}</style><canvas id=c width=600 height=220></canvas><p id=t>waiting</p><script>
const g=c.getContext('2d');let a=0;(function f(){g.clearRect(0,0,600,220);g.save();g.translate(300,110);g.rotate(a+=.03);g.fillStyle='#8fb4ff';g.fillRect(-60,-20,120,40);g.restore();requestAnimationFrame(f)})();
t.textContent='A made-up spinner that runs';parent.postMessage('the sim ran','*');</script>'''
PY=b'''import numpy as np
import matplotlib.pyplot as plt
t = np.linspace(0, 6.28, 50)
print('numpy says', round(float(np.sin(t).max()), 2))
plt.plot(t, np.sin(t)); plt.title('A made-up wave'); plt.show()
'''
FILES={'files/2026-12/spin.html':('text/html',SPIN),'files/2026-12/a.pdf':('application/pdf',pdf()),'files/2026-12/b.png':('image/png',png()),'files/2026-12/c.txt':('text/plain',b'Plain made-up words\n'),'sims/2026-12/wave.py':('text/x-python',PY)}
def board():
    T=datetime.date.today().isoformat(); now=int(time.time()*1000); f=lambda k: {'f':k,'n':k.split('/')[-1],'s':len(FILES[k][1]),'t':FILES[k][0],'sha':sha(FILES[k][1])}
    return {'v':4,'rev':3,'title':'Polaris','projects':[{'id':'p1','name':'Kite rig','start':T,'area':'research','color':1,'milestones':[]}],'updates':[],
      'tasks':[{'id':'t1','title':'Read about kites','day':T,'created':1,'done':False},{'id':'t2','title':'Order the spare sail','day':T,'created':2,'done':True,'doneOn':T,'doneAt':now-7200000},{'id':'t3','title':'Sketch the frame','day':T,'created':3,'done':True,'doneOn':T,'doneAt':now-3600000}],
      'later':[{'id':'l1','title':'Ask about the workshop','created':1,'done':False}],
      'thesis':{'v':2,'pages':[{'id':'n1','title':'Kite notes','kind':'note','source':'','stage':'lit','created':1,'updated':now-1800000,'parked':None,'card':None,'ann':[],'files':[f(k) for k in FILES if k.startswith('files/')],
        'blocks':[{'role':'note','text':'The spin rate follows\n\n$$\\dot{\\omega}=J^{-1}(\\tau-\\omega\\times J\\omega)$$\n\nwith $J$ the inertia.\n\n![The spinner](spin.html)'}]}],
        'lists':{'sims.list':[{'id':'s1','title':'A made-up wave','status':'idea','f':{},'created':1,'links':[f('sims/2026-12/wave.py')]}]}}}
SEED="""<script>try { if (!localStorage.getItem('kepler:github')) { localStorage.setItem('kepler:github', JSON.stringify({ repo: 'me/polaris-data', branch: 'main', path: 'data.json', token: 'test' })); }
var d=new Date(),p=function(n){return String(n).padStart(2,'0')}; localStorage.setItem('polaris:intro', d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+'-'+Math.floor(d.getHours()/4)); } catch(e){}</script>"""
DRIVER=r"""<script>(async () => {
  const say = (n, ok, info) => fetch('/report', { method: 'POST', body: JSON.stringify({ n: n, ok: !!ok, info: String(info === undefined ? '' : info).slice(0, 400) }) }).catch(() => 0);
  const wait = ms => new Promise(r => setTimeout(r, ms)), $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
  const until = async (f, ms) => { for (let i = 0; i < (ms || 15000) / 100; i++) { try { if (await f()) return true; } catch (e) {} await wait(100); } return false; };
  const shot = n => fetch('/shot', { method: 'POST', body: n }).then(r => r.text()), has = async t => (await (await fetch('/has', { method: 'POST', body: t })).text()) === 'yes';
  const type = (el, t) => { el.focus(); el.value = t; el.dispatchEvent(new Event('input', { bubbles: true })); }, key = (el, k) => el.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
  document.addEventListener('securitypolicyviolation', e => say('the lock stopped something', false, e.effectiveDirective + ' ' + e.blockedURI));
  window.addEventListener('error', e => say('page error', false, e.message)); window.addEventListener('unhandledrejection', e => say('unhandled', false, e.reason && e.reason.message));
  let ran = false; window.addEventListener('message', e => { if (e.data === 'the sim ran') ran = true; });
  const step = new URLSearchParams(location.search).get('step') || 'main';
  await wait(1500);
  if (step === 'main') {
    say('who', true, navigator.userAgent + ' | ' + navigator.platform + ' | ' + innerWidth + 'x' + innerHeight + ' @' + devicePixelRatio);
    say('it opens', await until(() => $('#td-text'))); say('in step with GitHub', await until(() => $('#sb-g').classList.contains('is-on')), $('#save-status').textContent);
    type($('#td-text'), 'Typed in this browser'); if ($('#td-text').form) $('#td-text').form.requestSubmit(); else key($('#td-text'), 'Enter'); document.activeElement.blur();
    say('a task goes to GitHub', await until(() => has('Typed in this browser'))); await shot('1-todo');
    $('#btn-more').click(); await wait(400); await shot('2-menu'); $('#mm-go').click(); await wait(300); say('Go to opens from the menu', $('#go') && !$('#go').hidden);
    type($('#go-q'), 'kite'); await wait(500); say('and finds the note', all('#go-list li').some(x => /Kite notes/.test(x.textContent)), all('#go-list li').map(x => x.textContent.slice(0, 40)).join(' | ')); await shot('3-goto');
    const li = all('#go-list li').find(x => /Kite notes/.test(x.textContent)); li.click(); await wait(800);
    say('math is set', await until(() => $('#th-page .katex'), 20000)); say('a sim runs in the note', await until(() => ran, 15000)); await until(() => document.fonts.check('16px KaTeX_Main'), 8000);
    say('the math font is in', document.fonts.check('16px KaTeX_Main')); say('Google’s fonts are in', [...document.fonts].some(f => f.status === 'loaded' && !/KaTeX/.test(f.family)), [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).join(',')); await wait(800); await shot('4-note');
    const pop = window.open('', '_blank'); say('(a script may open a tab)', true, !!pop); if (pop) pop.close();
    $('#btn-more').click(); await wait(300); $('#mm-close').click(); await wait(5000); say('Close the day draws the sky', all('.day-s').length > 1, all('.day-n').map(x => x.textContent).join(' | ')); await shot('5-day');
    type($('#day-q'), 'Call the workshop 9:00'); $('.day-f').requestSubmit(); say('and its line goes to GitHub', await until(() => has('Call the workshop'))); await until(() => $('#calm').hidden);
    $('#btn-more').click(); await wait(300); $('#mm-sims').click(); await wait(900); say('the sim is listed', !!$('[data-act="th-run"][data-id="s1"]')); $('[data-act="th-run"][data-id="s1"]').click();
    const py = await until(() => /numpy says 1\.0/.test($('#th-run-s1').innerText) && $('#th-run-s1 img'), 150000); say('Python runs, with numpy and a plot', py, $('#th-run-s1').innerText.slice(0, 300)); await wait(500); $('#th-run-s1').scrollIntoView({ block: 'center' }); await wait(400); await shot('6-python');
    await say('END main', true);
  }
  if (step === 'add') { say('Add: the box is ready', await until(() => $('#add-q'))); await wait(400); await shot('7-add'); type($('#add-q'), 'A thought in this browser'); $('#add-f').requestSubmit(); say('Add: it goes to GitHub', await until(() => has('A thought in this browser'))); await wait(600); await shot('8-added'); await say('END add', true, $('#add-s').textContent); }
  if (/^file-/.test(step)) {   // the page itself goes to the file, as the tab it opens does
    const f = step.slice(5), r = await fetch('/api/repos/me/polaris-data/contents/files/2026-12/' + f), b = await r.blob(), type = { pdf: 'application/pdf', png: 'image/png', txt: 'text/plain;charset=utf-8' }[f.split('.')[1]];
    await fetch('/later', { method: 'POST', body: '9-' + f }); location.href = URL.createObjectURL(new Blob([b], { type: type }));
  }
})();</script>"""
def show(n, jpg):   # a small picture goes along in the log: the only way out of a trial machine from here
    b=base64.b64encode(jpg).decode(); print('PIC '+n+' '+str(len(b)),flush=True)
    for i in range(0,len(b),3000): print('PIC+'+b[i:i+3000],flush=True)
class Site:
    def __init__(self, port, shoot):
        self.g={}; self.log=[]; self.done=set(); self.shoot=shoot; me=self
        b=json.dumps(board()).encode(); self.g['file']=b; self.g['blobs']={sha(b):b}
        html=open(APP,encoding='utf-8').read(); a="'https://api.github.com/repos/'"; assert html.count(a)==1; html=html.replace(a,"'/api/repos/'"); i=html.index('<style'); html=html[:i]+SEED+html[i:]; j=html.rindex('</body>') if '</body>' in html else len(html); self.html=(html[:j]+DRIVER+html[j:]).encode()
        class H(http.server.BaseHTTPRequestHandler):
            protocol_version='HTTP/1.1'
            def log_message(self,*a): pass
            def out(self,body,kind='application/json',code=200):
                if not isinstance(body,bytes): body=json.dumps(body).encode()
                self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(body)
            def do_GET(self):
                u=urllib.parse.unquote(self.path.split('?')[0]); g=me.g
                if u in ('/','/index.html'): return self.out(me.html,'text/html; charset=utf-8')
                if u.startswith('/api/repos/me/polaris-data/git/blobs/'):
                    b=g['blobs'].get(u.rsplit('/',1)[1]); return self.out({'sha':sha(b),'content':base64.b64encode(b).decode()}) if b else self.out({},code=404)
                if u.endswith('/contents/data.json'): b=g['file']; return self.out({'sha':sha(b),'size':len(b),'encoding':'base64','content':base64.b64encode(b).decode()})
                if u.endswith('/contents'): return self.out([{'name':'data.json','path':'data.json','type':'file','sha':sha(g['file'])}])
                k=u.split('/contents/')[-1]
                if k in FILES: return self.out(FILES[k][1],'application/octet-stream')
                if u=='/api/repos/me/polaris-data': return self.out({'full_name':'me/polaris-data','private':True})
                f=os.path.join(HERE,'..',u.lstrip('/')) 
                if u.count('/')==1 and u.endswith(('.png','.webmanifest','.js')) and os.path.exists(f): return self.out(open(f,'rb').read(),{'png':'image/png','js':'text/javascript'}.get(u.split('.')[-1],'application/manifest+json'))
                return self.out({'message':'Not Found'},code=404)
            def body(self): return self.rfile.read(int(self.headers.get('Content-Length') or 0))
            def do_PUT(self):
                g=me.g; d=json.loads(self.body())
                if d.get('sha')!=sha(g['file']): return self.out({'message':'conflict'},code=409)
                b=base64.b64decode(d['content']); g['file']=b; g['blobs'][sha(b)]=b; self.out({'content':{'sha':sha(b)}})
            def do_POST(self):
                b=self.body(); u=self.path
                if u=='/report':
                    r=json.loads(b); me.log.append(r); print(('PASS ' if r['ok'] else 'FAIL ')+r['n']+('  — '+r['info'] if r['info'] else ''),flush=True)
                    if r['n'].startswith('END'): me.done.add(r['n'][4:])
                    return self.out({})
                if u=='/has': return self.out(b'yes' if b in me.g['file'] else b'no','text/plain')
                if u=='/shot':
                    try: me.shoot(b.decode())
                    except Exception as e: print('no picture of',b.decode(),e,flush=True)
                    return self.out(b'ok','text/plain')
                if u=='/later': n=b.decode(); threading.Timer(6,lambda: (me.shoot(n),me.done.add(n))).start(); return self.out(b'ok','text/plain')
                self.out({},code=404)
        self.srv=http.server.ThreadingHTTPServer(('127.0.0.1',port),H); threading.Thread(target=self.srv.serve_forever,daemon=True).start()
    def wait(self,what,secs):
        t=time.time()
        while what not in self.done and time.time()-t<secs: time.sleep(.3)
        if what not in self.done: print('FAIL no end of',what,'after',secs,'s',flush=True)
        return what in self.done
