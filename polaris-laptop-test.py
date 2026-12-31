# Polaris laptop test: polaris-laptop.js at work on a made-up board, with a repo in a temporary folder as GitHub, commits made there as the phone,
# and a real browser. Nothing anyone wrote may be lost, and nobody from outside may get in. Each test says what it guards.
# Needs: node, git, pip install playwright && playwright install chromium
# Usage: python polaris-laptop-test.py path/to/index.html [name of one test ...]
import asyncio, base64, concurrent.futures, ctypes, datetime, hashlib, http.client, http.server, itertools, json, os, random, shutil, socket, subprocess, sys, tempfile, threading, time
from playwright.async_api import async_playwright

APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'index.html'); CODE = os.path.dirname(APP); ONLY = sys.argv[2:]
ROOT = os.path.realpath(tempfile.mkdtemp(prefix='polaris-laptop-')); HUB = ROOT + '/hub'; NODE, GIT = shutil.which('node'), shutil.which('git'); WIN = os.name == 'nt'
TODAY, R = datetime.date.today().isoformat(), '/api/repos/me/polaris-data'
sha = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
b64 = lambda b: base64.b64encode(b).decode()
pretty = lambda b: (json.dumps(b, indent=2, ensure_ascii=False) + '\n').encode()
task = lambda t: {'id': sha(t.encode())[:9], 'title': t, 'url': '', 'day': TODAY, 'created': 1, 'done': False, 'doneOn': None, 'time': None, 'doneAt': 0}
titles = lambda b: [t['title'] for t in b['tasks']]
# git as on a computer that was never told a name, and that likes other line ends
# APPDATA: a Start menu of its own, or --uninstall takes the owner's real shortcuts
ENV = dict(os.environ, HOME=ROOT, APPDATA=ROOT + '/appdata', GIT_CONFIG_GLOBAL=ROOT + '/gitconfig', GIT_CONFIG_NOSYSTEM='1', NODE_OPTIONS='--require "%s"' % (ROOT + '/hooks.js').replace('\\', '/'))
# For the test only: a program that would open is written down instead, and the clock can be moved.
HOOKS = r"""const cp = require('child_process'), fs = require('fs'), spawn = cp.spawn, now = Date.now, E = process.env;
cp.spawn = (cmd, a, o) => !E.PL_OPENED || !/(cmd|chrome|msedge|powershell)\.exe$|^(xdg-)?open$/i.test(cmd) ? spawn(cmd, a, o) : /powershell/i.test(cmd) ? spawn(process.execPath, o.env.PL_FROM === undefined ? ['-e', ''] : ['-e', PICK, E.PL_PICK, o.env.PL_TITLE, o.env.PL_FROM]) :   // as when it finds no open window; for the window that asks for a folder, the one the test picks
  (fs.appendFileSync(E.PL_OPENED, JSON.stringify((o.env || {}).POLARIS_OPEN || a[0]) + '\n'), spawn(process.execPath, ['-e', ''], { stdio: 'ignore' }));
const PICK = "const fs = require('fs'), [, f, title, from] = process.argv, j = JSON.parse(fs.readFileSync(f, 'utf8')); fs.writeFileSync(f + '-asked', JSON.stringify([title, from])); setTimeout(() => process.stdout.write(Buffer.from(j.dir).toString('base64')), j.ms || 0)";
let skew = 0; const read = () => { try { skew = fs.readFileSync(E.PL_CLOCK, 'utf8') * 1000; } catch (e) {} }; read(); setInterval(read, 100).unref(); Date.now = () => now() + skew;
"""

class Wrong(Exception): pass
class Web(http.server.BaseHTTPRequestHandler):   # another program with a web page of its own
    def do_GET(self): self.send_response(200); self.send_header('Content-Type', 'text/html'); self.end_headers(); self.wfile.write(b'<p>Another site</p>')
    def log_message(self, *a): pass
class Password(Web):
    def do_GET(self): self.send_response(401); self.send_header('WWW-Authenticate', 'Basic realm="x"'); self.end_headers()
def web(kind=Web, at=0): srv = http.server.ThreadingHTTPServer(('127.0.0.1', at), kind); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv
def ok(x, words):
    if not x: raise Wrong(words)
def until(fn, words, s=25):   # wait for something to become true
    end = time.time() + s
    while True:
        try:
            x = fn()
            if x: return x
        except (OSError, ValueError, KeyError, http.client.HTTPException): pass
        if time.time() > end: raise Wrong(words)
        time.sleep(.05)
def git(where, *a, data=None, env=None):
    for i in range(20):
        r = subprocess.run([GIT, '-C', where, '-c', 'user.name=T', '-c', 'user.email=t@example.com', '-c', 'core.autocrlf=false'] + list(a), input=data, capture_output=True, env=dict(ENV, **(env or {})))
        if not r.returncode: return r.stdout
        if b'lock' not in r.stderr: break
        time.sleep(.2)   # Polaris is at work in that folder at this very moment: git turns the second one away, and nothing has happened
    raise Exception('git %s: %s' % (' '.join(a), r.stderr.decode(errors='replace')))
def hub_save(hub, change):   # another device saves on "GitHub": change(read) gives the files that are different (None: removed)
    while True:
        was, index = git(hub, 'rev-parse', 'main').decode().strip(), {'GIT_INDEX_FILE': '%s/index-%s' % (ROOT, random.random())}; git(hub, 'read-tree', was, env=index)
        for f, b in change(lambda f: git(hub, 'show', was + ':' + f)).items():
            git(hub, 'update-index', '--index-info', data=('0 %s\t%s\n' % ('0' * 40, f) if b is None else '100644 %s\t%s\n' % (git(hub, 'hash-object', '-w', '--stdin', data=b).decode().strip(), f)).encode(), env=index)
        new = git(hub, 'commit-tree', git(hub, 'write-tree', env=index).decode().strip(), '-p', was, '-m', 'Saved elsewhere').decode().strip()
        try: git(hub, 'update-ref', 'refs/heads/main', new, was); return
        except Exception: pass   # someone was faster: again, on top of theirs

def world():   # the two repos as they are on "GitHub", and the app's folder
    os.makedirs(HUB); open(ENV['GIT_CONFIG_GLOBAL'], 'w').write('[core]\n\tautocrlf = true\n[user]\n\tuseConfigOnly = true\n[init]\n\tdefaultBranch = main\n'); open(ROOT + '/hooks.js', 'w').write(HOOKS)
    b = {'v': 4, 'rev': 30, 'note': 'Errands\n- tape', 'tasks': [task('Task %d’s café' % i) for i in range(40)], 'thesis': {'v': 2, 'pages': [{'id': 'n1', 'title': 'Kites', 'kind': 'note', 'stage': 'lit', 'blocks': [{'t': 'p', 'text': 'A note.'}],
        'files': [{'f': 'files/2026-01/' + n, 'n': n, 's': 9, 't': t, 'sha': ''} for n, t in (('a 1-b.pdf', 'application/pdf'), ('own.html', 'text/html'))]}]}}
    js = "const P = require(process.argv[1]).loadApp(require('fs').readFileSync(process.argv[2], 'utf8')); console.log(JSON.stringify(P.normalize(JSON.parse(require('fs').readFileSync(0)))))"
    b = json.loads(subprocess.run([NODE, '-e', js, CODE + '/polaris-save.js', APP], input=json.dumps(b).encode(), capture_output=True, check=True).stdout)
    data = {'data.json': pretty(b), 'files/a.txt': b'one\n', 'files/b.txt': b'two\n', 'files/2026-01/a 1-b.pdf': b'%PDF made up', 'files/2026-01/a [1] & é.pdf': b'%PDF made up', 'files/2026-01/own.html': b'<p id="x">My page</p>', 'sims/s.html': b'<p>sim</p>', 'mail/plan.json': b'{}'}
    data.update({'files/old/%d.txt' % i: b'%d' % i for i in range(12)})
    app = {n: open(CODE + '/' + n, 'rb').read() for n in ('sw.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'polaris-save.js', 'polaris-laptop.js', '.gitattributes')}; app['index.html'] = open(APP, 'rb').read()
    for name, files in (('polaris-data', data), ('polaris', app)):
        d = ROOT + '/seed-' + name; os.makedirs(d); git(d, 'init', '-q')
        for f, x in files.items(): os.makedirs(os.path.dirname(d + '/' + f), exist_ok=True); open(d + '/' + f, 'wb').write(x)
        git(d, 'add', '.'); git(d, 'commit', '-qm', 'Start'); subprocess.run([GIT, 'clone', '-q', '--bare', d, HUB + '/%s.git' % name], check=True, env=ENV)

taken = itertools.count(random.randrange(20000, 30000))   # below the ones a computer hands out by itself
def port():
    for p in taken:
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', p)): return p

class Lap:   # a laptop: its folder (with a space, brackets and a quote in the name), its "GitHub", and Polaris running there
    def __init__(self, name):
        self.home, self.hubs = ROOT + '/%s/It’s a [made up] folder' % name, ROOT + '/%s/me' % name; os.makedirs(self.home); shutil.copytree(HUB, self.hubs)
        self.hub, self.data, self.app = self.hubs + '/polaris-data.git', self.home + '/polaris-data', self.home + '/polaris'
        for n in ('polaris-data', 'polaris'): subprocess.run([GIT, 'clone', '-q', self.hubs + '/%s.git' % n, self.home + '/' + n], check=True, env=ENV)
        self.port, self.p = port(), None; self.site = 'http://polaris.localhost:%d' % self.port; self.env = dict(ENV, PL_OPENED=self.home + '/opened', PL_CLOCK=self.home + '/clock', PL_PICK=self.home + '/pick')
    def cli(self, *a, script='polaris-laptop.js', cwd=None):
        r = subprocess.run([NODE, self.app + '/' + script] + list(a) + (['--port', str(self.port)] if self.port and script == 'polaris-laptop.js' else []), cwd=cwd, env=self.env, capture_output=True, stdin=subprocess.DEVNULL, timeout=90)
        return r.returncode, (r.stdout + r.stderr).decode()
    def start(self):
        with open(self.home + '/said', 'ab') as f: self.p = subprocess.Popen([NODE, self.app + '/polaris-laptop.js', '--port', str(self.port)], env=self.env, stdout=f, stderr=f); running.append(self)
        try: until(lambda: self.ask('GET', '/api/laptop?look=1')[0] == 200, ''); return self
        except Wrong: raise Wrong('Polaris didn’t start: ' + open(self.home + '/said', encoding='utf-8').read() + self.log()[-600:])
    def kill(self): self.p.kill(); self.p.wait()
    def log(self): return self.read('.git/polaris/log.txt').decode() if os.path.exists(self.data + '/.git/polaris/log.txt') else ''   # its own notes
    def clock(self, s): self.write(self.env['PL_CLOCK'], str(s).encode()); time.sleep(.3)
    def opened(self): return [json.loads(x).replace('--app=', '') for x in open(self.env['PL_OPENED'], encoding='utf-8')] if os.path.exists(self.env['PL_OPENED']) else []
    def ask(self, method, path, data=None, head=None, ip='127.0.0.1'):   # as the command line does, with the key, unless head says otherwise
        c = http.client.HTTPConnection(ip, self.port, timeout=40); h = {'Host': self.site[7:], 'Authorization': 'Bearer ' + self.read('.git/polaris/key').decode()}; h.update(head or {})
        try:
            c.request(method, path, data if isinstance(data, bytes) else json.dumps(data) if data is not None else None, {k: v for k, v in h.items() if v is not None}); r = c.getresponse(); b = r.read(); self.head = dict(r.getheaders())
        finally: c.close()
        try: return r.status, json.loads(b)
        except ValueError: return r.status, b
    def info(self): return self.ask('GET', '/api/laptop?look=1')[1]
    def sync(self): return self.ask('POST', '/api/laptop/sync', {})[1]
    def rest(self):   # when it's done with GitHub: how that went. It must get there by itself
        until(lambda: self.info()['state'] != 'saving', 'it stays on “saving”: %r' % self.info(), 60); return self.info()
    def read(self, f): return open(os.path.join(self.data, f), 'rb').read()
    def write(self, f, b):   # as most programs do: a new file, then one swap (Windows may say no while someone reads it)
        tmp = '%s/tmp-%s' % (ROOT, random.random()); open(tmp, 'wb').write(b)
        for i in range(100):
            try: return os.replace(tmp, os.path.join(self.data, f))
            except PermissionError: time.sleep(.05)
    def file(self): return json.loads(self.read('data.json'))
    def by_hand(self, title, **more): b = self.file(); b['tasks'].append(task(title)); b.update(more); self.write('data.json', pretty(b))
    def get(self): j = self.ask('GET', R + '/contents/data.json')[1]; return j['sha'], json.loads(base64.b64decode(j['content']))
    def put(self, b, was): return self.ask('PUT', R + '/contents/data.json', {'content': b64(pretty(b)), 'sha': was})
    def add(self, title, tries=80):   # a page adds a task to the board it last read; when that is an old one, or nobody answers, it reads again
        for _ in range(tries):
            try:
                was, b = self.get()
                if title in titles(b): return was
                b['rev'] += 1; b['tasks'].append(task(title)); s, j = self.put(b, was)
                if s == 200: return j['content']['sha']
            except (OSError, ValueError, KeyError, http.client.HTTPException): pass
            time.sleep(random.random() * .2)
        raise Wrong('a save never got through: ' + title)
    def there(self, f='data.json'): return git(self.hub, 'show', 'main:' + f)   # what "GitHub" has
    def phone(self, title, edit=None):
        def change(read):
            b = json.loads(read('data.json')); b['rev'] += 1; b['tasks'].append(task(title)); files = (edit(b) if edit else None) or {}; return dict(files, **{'data.json': pretty(b)})
        hub_save(self.hub, change)
    def both(self, *want):   # everything is in the folder and on "GitHub", once
        def all_in():
            a, b = titles(self.file()), titles(json.loads(self.there())); return all(a.count(t) == b.count(t) == 1 for t in want)
        s = self.sync(); until(lambda: all_in() or (self.sync() and False), 'not everywhere once: %r (state %r)' % ([t for t in want if titles(self.file()).count(t) != 1 or titles(json.loads(self.there())).count(t) != 1], s))
running = []

def the_same_requests():   # what the page asks GitHub elsewhere, answered from the folder; every version stays known, also after a restart
    L = Lap('api').start(); s0, b0 = L.get(); s1 = L.add('One'); s2 = L.add('Two')
    ok(L.ask('GET', R + '/contents?ref=main')[1][0]['sha'] == s2 == sha(L.read('data.json')), 'the listing, the save and the file don’t name the same version')
    ok(L.put(b0, s0)[0] == 409 and titles(L.file())[-2:] == ['One', 'Two'], 'a save made from an old board went over a newer one')
    f = R + '/contents/files/2026-01/x%20%5Bnew%5D%20%26%20%C3%A9.txt'; raw = b'a\r\nb\n\xff'; s, j = L.ask('PUT', f, {'content': b64(raw)}); ok(s == 200 and j['content']['sha'] == sha(raw), 'a file didn’t go in: %r' % j)
    ok(L.ask('GET', f + '?ref=main', head={'Accept': 'application/vnd.github.raw+json'})[1] == raw and base64.b64decode(L.ask('GET', f)[1]['content']) == raw, 'a file came back different')
    L.write('files/~$draft.docx', b'x'); L.write('files/half.crdownload', b'x'); L.write('scratch.txt', b'x'); L.write('files/note.md', b'by hand\r\n')
    git(L.data, 'init', '-q', 'files/clone'); L.write('files/clone/x.txt', b'x'); git(L.data + '/files/clone', 'add', '.'); git(L.data + '/files/clone', 'commit', '-qm', 'x')
    L.both('One', 'Two'); names = git(L.hub, 'ls-tree', '-r', '--name-only', '-z', 'main').decode(); ok(L.there('files/2026-01/x [new] & é.txt') == raw and L.there('files/note.md') == b'by hand\r\n', 'a file reached GitHub with other bytes')
    ok(not [x for x in ('~$', 'crdownload', 'scratch', 'clone') if x in names], 'a leftover of another program, or somebody’s own clone, went to GitHub: ' + names)
    ok(L.ask('DELETE', f, {'sha': 'x'})[0] == 409 and L.ask('DELETE', f, {'sha': sha(raw)})[0] == 200, 'removing a file'); L.sync(); ok('x [new]' not in git(L.hub, 'ls-tree', '-r', '--name-only', 'main').decode(), 'a removed file stayed on GitHub')
    ok(L.ask('GET', R + '/contents/mail/plan.json')[0] == 200 and L.ask('PUT', R + '/contents/mail/plan.json', {'content': '', 'sha': sha(b'{}')})[0] == 403, 'the mail folder is to be read, not written')
    L.kill(); git(L.data, 'gc', '-q'); L.start(); s, j = L.ask('GET', R + '/git/blobs/' + s1)   # "One" was replaced before it ever became a commit
    ok(s == 200 and titles(json.loads(base64.b64decode(j['content'])))[-1] == 'One', 'a version a page saved isn’t known anymore after a restart')
    ok([L.ask('GET', R + '/git/blobs/' + x)[0] for x in ('0' * 40, git(L.data, 'rev-parse', 'HEAD').decode().strip(), 'main')] == [404] * 3, 'a version nobody has must be a plain 404')

def hand_edits():   # data.json changed by hand or by Claude: taken, joined with what a page saved meanwhile, or an old board put back whole
    L = Lap('hand').start(); old = L.read('data.json'); L.by_hand('By hand'); until(lambda: 'By hand' in titles(L.get()[1]), 'an edit wasn’t taken'); c, out = L.cli('--check'); ok(c == 0 and 'keeps all of it. GitHub has it all.' in out, 'the check after a good edit says: ' + out)
    for i, more in enumerate(({}, {'rev': 1})):   # some raise the number, some don't
        b = L.file(); L.add('Page %d' % i); L.add('Page %d again' % i); b['tasks'].append(task('Slow edit %d' % i)); b['tasks'][i]['title'] = 'Renamed %d' % i; b['rev'] += more.get('rev', 0); L.write('data.json', pretty(b)); L.info(); t = titles(L.file())
        ok(all(t.count(x) == 1 for x in ('Page %d' % i, 'Page %d again' % i, 'Slow edit %d' % i, 'Renamed %d' % i)), 'an edit made on a slightly older board: %r' % t[-6:])
    for how in (lambda x: x.decode().encode('utf-16'), lambda x: b'\xef\xbb\xbf' + x.replace(b'\n', b'\r\n'), lambda x: json.dumps(json.loads(x)).encode()):   # Windows' own alphabets, line ends and marks; another way to write JSON
        b = L.file(); b['tasks'].append(task('Written %d' % len(b['tasks']))); L.write('data.json', how(pretty(b))); L.info(); ok(L.read('data.json') == pretty(b), 'an edit saved in another alphabet or layout')
    # PowerShell empties the file, then opens it again to write, and gives up if someone is reading it just then (7 edits of 12 failed, 29 Dec): Polaris leaves an empty one alone at first
    for i in range(4 if os.name == 'nt' else 0):
        r = subprocess.run(['powershell', '-NoProfile', '-Command', "$s = [IO.File]::ReadAllText($env:F).Replace('- tape', '- tape %d'); Set-Content -LiteralPath $env:F -Value $s -Encoding UTF8" % i], env=dict(os.environ, F=L.data + '/data.json'), capture_output=True, timeout=60)
        L.info(); ok(not r.stderr and '- tape %d' % i in L.file()['note'], 'an edit from PowerShell: %r %r' % (L.file()['note'], r.stderr[-300:]))
    if sys.platform == 'linux':   # which tells who opens a file (0x20)
        L.sync(); x = L.read('data.json'); f = L.data + '/data.json'; c = ctypes.CDLL(None); n = c.inotify_init1(os.O_NONBLOCK); c.inotify_add_watch(n, f.encode(), 0x20); open(f, 'w').close(); os.read(n, 4096); time.sleep(1)
        try: opened = os.read(n, 4096)
        except BlockingIOError: opened = b''
        os.close(n); open(f, 'wb').write(x.replace(b'- tape', b'- glue')); L.info(); ok(not opened and '- glue' in L.file()['note'], 'an emptied data.json was opened %d times, and says %r' % (len(opened) // 16, L.file()['note']))
    raw = L.read('data.json'); L.add('Saved just then'); L.write('data.json', raw); L.info(); ok('Saved just then' in titles(L.file()), 'a program that wrote back what it had read undid a save')
    L.clock(120); L.write('data.json', old); ok(L.info()['edit']['how'] == 'whole' and L.read('data.json') == old, 'an old board put back on purpose wasn’t taken')
    aside = os.listdir(L.data + '/.git/polaris/set-aside'); ok(any('Saved just then' in L.read('.git/polaris/set-aside/' + f).decode() for f in aside), 'the board it replaced wasn’t kept')
    L.sync(); ok(L.there() == old, 'GitHub doesn’t have the board that was put back')

def edits_on_edits():   # an edit made on another one as that was written, on a board from before a restart, or on one git happens to know: nothing a page saved since goes
    L = Lap('edits').start(); there = lambda *t: ok(all(titles(L.file()).count(x) == 1 for x in t), 'missing or twice, of %r: %r' % (t, titles(L.file())[-8:]))
    def edit(b, t, n=1): b = dict(json.loads(json.dumps(b)), rev=b['rev'] + n); b['tasks'].append(task(t)); L.write('data.json', pretty(b)); L.info(); return b
    x = L.file(); L.add('Page 1'); one = edit(x, 'Edit 1'); L.add('Page 2'); two = edit(one, 'Edit 2'); there('Page 1', 'Page 2', 'Edit 1', 'Edit 2')
    L.write('data.json', pretty(two)); L.info(); L.add('Page 3'); L.clock(120); L.write('data.json', pretty(two)); L.info(); there('Page 1', 'Page 2', 'Page 3', 'Edit 1', 'Edit 2')   # saved again as it was: nothing new in it
    x = L.file(); L.add('Page 4'); L.add('Page 5'); L.kill(); L.start(); edit(x, 'Edit 3', 0); there('Page 4', 'Page 5', 'Edit 3')
    x = L.file(); L.add('Page 6'); git(L.data, 'hash-object', '-w', '--stdin', data=pretty(dict(x, tasks=x['tasks'] + [task('Edit 4')]))); edit(x, 'Edit 4', 0); there('Page 6', 'Edit 4')
    x = L.file()
    for t in ('Program A', 'Program B', 'Program C'): L.write('data.json', pretty(dict(x, tasks=x['tasks'] + [task(t)]))); time.sleep(.3)   # three programs that read the same copy, one right after the other
    L.info(); there('Page 6', 'Program A', 'Program B', 'Program C')
    # the same on a board as large as a real one, where Polaris needs over a second for one edit: the middle one was written over before its turn, and gone (31 Dec)
    b = L.file(); b['tasks'] += [task('Filler %d ' % i + 'made up words ' * 12) for i in range(2000)]; L.write('data.json', pretty(b)); L.info()
    for i in range(12): L.add('Small save %d' % i)
    x = L.file()
    for t in ('Big A', 'Big B', 'Big C'): L.write('data.json', pretty(dict(x, tasks=x['tasks'] + [task(t)]))); time.sleep(.3)
    L.info(); there('Big A', 'Big B', 'Big C', 'Program B')
    y = L.file(); L.write('data.json', pretty(y)[:5000]); time.sleep(.02); L.write('data.json', pretty(dict(y, tasks=y['tasks'] + [task('After half a file')]))); L.info(); there('Big A', 'Big B', 'Big C', 'After half a file')   # what stood there for a moment and is no board is no edit

def saved_by_others():   # commits made in the folder by hand, with something in data.json, which is then put back or was written over a page's save
    L = Lap('others').start(); L.add('Before'); L.sync(); L.kill(); x = L.read('data.json'); L.by_hand('Committed while it was off'); git(L.data, 'commit', '-qam', 'x'); L.write('data.json', x); L.start(); L.both('Before', 'Committed while it was off')
    x = L.file(); L.add('Page 1'); hold = L.data + '/.git/rebase-apply'; os.mkdir(hold); x['tasks'].append(task('By a script')); L.write('data.json', pretty(x)); git(L.data, 'commit', '-qam', 'x'); os.rmdir(hold); L.both('Page 1', 'By a script')
    b = json.loads(L.there()); b['tasks'].append(task('Only in the commit')); hub_save(L.data + '/.git', lambda read: {'data.json': pretty(b)}); L.both('Only in the commit')
    def pull():   # git turns it away while Polaris is fetching or joining in the same folder: then again
        try: git(L.data, 'pull', '-q'); return True
        except Exception: return False
    x = L.read('data.json'); L.phone('Pulled by hand'); until(pull, 'git pull by hand never got through'); L.write('data.json', x[:-3] + b' }\n'); L.both('Pulled by hand', 'Page 1')

def bad_edits():   # what isn't a board, or would lose most of it, is set aside, and the last good board is back within seconds
    L = Lap('bad').start(); good = L.read('data.json'); b = json.loads(good); few = dict(b, tasks=b['tasks'][:3]); wrong = dict(b, colour='red')
    for name, bad, words in (('a typing mistake', good[:-9] + b'oops', 'valid JSON'), ('no board', b'[1, 2]', 'isn’t a Polaris board'), ('Windows’ old alphabet', good.decode().encode('cp1252'), 'UTF-8'), ('garbled letters', good.decode('cp1252').encode(), 'garbled'), ('most of it gone', pretty(few), '% of the board'), ('an old number', pretty(dict(b, rev=3)), 'too long ago'), ('no file', None, 'gone')):
        t = time.time(); L.write('data.json', bad) if bad else os.remove(L.data + '/data.json'); e = until(lambda: (L.info()['edit'] or {}).get('at', 0) / 1000 > t - 1 and L.info()['edit'], name + ': nothing happened')
        ok(L.read('data.json') == good and words in e.get('why', ''), '%s: %r' % (name, e)); ok(not bad or open(e['kept'], 'rb').read() == bad, name + ' wasn’t kept')
    c, out = L.cli('--check'); ok(c == 1 and 'back in place' in out, 'the check after a bad edit says: ' + out)
    new = pretty(dict(b, tasks=b['tasks'] + [task('Written slowly')])); f = open(L.data + '/data.json', 'wb'); f.write(new[:2000]); f.flush(); time.sleep(1.5); f.write(new[2000:]); f.close(); L.info(); ok('Written slowly' in titles(L.file()), 'a file that was still being written was refused')
    L.write('data.json', pretty(dict(L.file(), colour='red'))); c, out = L.cli('--check'); ok(c == 1 and '.colour is dropped' in out, 'the check after a field Polaris doesn’t know says: ' + out)

def phone_too():   # the phone saves on GitHub while the laptop saves in the folder: both have all of it, and nobody's file is lost
    L = Lap('phone').start(); L.add('Laptop 1'); L.phone('Phone 1'); L.both('Laptop 1', 'Phone 1'); clash = L.info()['clash']
    L.write('files/a.txt', b'changed on the laptop\n'); os.remove(L.data + '/files/b.txt'); b = L.file(); b['tasks'][0]['title'] = 'Laptop’s name'; b['rev'] += 1; L.put(b, L.get()[0])
    def edit(b): b['tasks'][0]['title'] = 'Phone’s name'; return {'files/a.txt': None, 'files/b.txt': b'changed on the phone\n', 'files/c.txt': b'new\n'}
    L.phone('Phone 2', edit); L.both('Phone 2'); ok(clash == 0 < L.info()['clash'] and titles(L.file())[0] == titles(json.loads(L.there()))[0] == 'Laptop’s name', 'the same value changed on both: the laptop’s must stay, and say so')
    ok([L.read('files/a.txt'), L.read('files/b.txt'), L.there('files/a.txt'), L.there('files/b.txt')] == [b'changed on the laptop\n', b'changed on the phone\n'] * 2 and L.read('files/c.txt') == b'new\n', 'a file removed on one side and changed on the other must stay')
    ok(L.rest()['state'] == 'ok' and not git(L.data, 'status', '--porcelain'), 'the folder isn’t clean after all that')

def offline_and_back():   # no internet, a GitHub that wants a password, a branch of its own: saves go on in the folder, nothing pops up, and it all goes up later
    L = Lap('offline'); git(L.data, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/me/polaris-data.git'); L.start(); L.add('Offline 1'); s = L.sync(); ok(s['state'] == 'offline' and L.ask('POST', '/api/laptop/open', {'path': 'files/a.txt'})[0] == 200, 'without internet: %r' % s)
    srv = web(Password); git(L.data, 'remote', 'set-url', 'origin', 'http://127.0.0.1:%d/me/polaris-data.git' % srv.server_port); L.add('Offline 2'); s = L.sync(); srv.shutdown(); ok(s['state'] == 'signin', 'when GitHub wants a password: %r' % s)
    git(L.data, 'branch', 'other'); git(L.data, 'symbolic-ref', 'HEAD', 'refs/heads/other'); s = L.sync(); ok(s['state'] == 'problem' and 'another branch' in s['why'], 'on another branch: %r' % s); git(L.data, 'symbolic-ref', 'HEAD', 'refs/heads/main')
    L.phone('Meanwhile'); git(L.data, 'remote', 'set-url', 'origin', L.hub); L.both('Offline 1', 'Offline 2', 'Meanwhile'); s = L.rest(); ok(s['state'] == 'ok', 'back online: %r' % s)

def odd_files():   # ten files gone at once, and one that's too big for GitHub, don't hold up the board
    L = Lap('odd').start(); shutil.rmtree(L.data + '/files/old'); L.add('Still goes up'); L.both('Still goes up'); s = L.rest(); ok(s['state'] == 'problem' and '12 files have vanished' in s['why'] and L.there('files/old/3.txt') == b'3', 'twelve files gone: %r' % s)
    git(L.data, 'checkout', '-q', '--', 'files/old'); os.remove(L.data + '/files/old/1.txt'); until(lambda: 'old/1.txt' not in git(L.hub, 'ls-tree', '-r', '--name-only', 'main').decode() and L.info()['state'] == 'ok', 'one file removed by hand must go on GitHub too')
    with open(L.data + '/files/film.mp4', 'wb') as f: f.truncate(96 * 10 ** 6)
    L.add('Goes up too'); L.both('Goes up too'); s = L.rest(); ok(s['state'] == 'ok' and 'files/film.mp4' in s['why'], 'a file of 96 MB: %r' % s)

def save_script():   # polaris-save.js in the folder: Polaris takes what it stages, joined with what a page saved after the script had read the board; or it does all of it by itself, when it isn't running
    L = Lap('script').start(); save = lambda: L.cli('Polaris: a task', script='polaris-save.js', cwd=L.data)
    def page():
        for i in range(12): L.add('Page %d' % i); time.sleep(.3)
    t = threading.Thread(target=page); t.start(); time.sleep(.7)
    for i in range(2): x = L.file(); L.add('Just before %d' % i); x['tasks'].append(task('By the script %d' % i)); L.write('data.json', pretty(x)); c, out = save(); ok(c == 0 and {'By the script %d' % i, 'Just before %d' % i} <= set(titles(json.loads(L.there()))), 'polaris-save.js beside a running Polaris says: ' + out)
    t.join(); L.kill(); x = L.file(); L.phone('Phone'); x['tasks'].append(task('While it was off')); L.write('data.json', pretty(x)); shutil.rmtree(L.data + '/files/old'); c, out = save(); ok(c == 0 and 'GitHub has it all' in out and 'While it was off' in titles(json.loads(L.there())), 'with Polaris off it says: ' + out)
    ok('files/old' not in git(L.hub, 'ls-tree', '-r', '--name-only', 'main').decode(), 'files removed on purpose stay on GitHub'); L.write('data.json', b'oops'); c, out = save(); ok(c == 1 and 'valid JSON' in out, 'a broken board, with Polaris off: ' + out); L.write('data.json', git(L.data, 'show', 'HEAD:data.json'))
    git(L.data, 'remote', 'set-url', 'origin', 'http://127.0.0.1:9/x.git'); L.by_hand('Offline'); c, out = save(); ok(c == 0 and 'doesn’t have it yet: No connection' in out, 'offline, with Polaris off: ' + out); git(L.data, 'remote', 'set-url', 'origin', L.hub)
    L.start().both('Phone', 'While it was off', 'Offline', *['%s %d' % (x, i) for x in ('By the script', 'Just before') for i in range(2)], *['Page %d' % i for i in range(12)])

def many_writers():   # three pages, a hand and a phone at once: everything everyone wrote is there once
    L = Lap('many').start(); again = []
    def pages(n):
        for i in range(8): L.add('Page %s%d' % (n, i))
    def hand():   # reads, thinks, writes: in one go or bit by bit, some with a new number, some in Windows' ways
        for i in range(8):
            for t in range(9):   # an edit in the same 0.05 ms as a page's save is overwritten; that never happens by day, but with this many saves once is forgiven
                try: b = L.file()
                except ValueError: continue   # read halfway through someone's write
                time.sleep(random.random() * .5); b['tasks'].append(task('Hand %d' % i)); b['rev'] += i % 2; x = pretty(b) if i % 3 else b'\xef\xbb\xbf' + pretty(b).replace(b'\n', b'\r\n')
                if i % 4: L.write('data.json', x)
                else:
                    with open(L.data + '/data.json', 'wb') as f: f.write(x[:3000]); f.flush(); time.sleep(.1); f.write(x[3000:])
                try: until(lambda: 'Hand %d' % i in titles(L.get()[1]), '', 9); break
                except Wrong: again.append(i)
    def phone():
        for i in range(5): L.phone('Phone %d' % i); time.sleep(.6)
    with concurrent.futures.ThreadPoolExecutor(6) as x: [f.result() for f in [x.submit(pages, n) for n in 'abc'] + [x.submit(hand), x.submit(phone)]]
    L.both(*['Page %s%d' % (n, i) for n in 'abc' for i in range(8)], *['Hand %d' % i for i in range(8)], *['Phone %d' % i for i in range(5)]); ok(len(again) < 2, 'hand edits were lost under page saves: %r' % again)

def killed():   # the laptop goes off in the middle of saves: what was saved is saved. Someone's own merge, halfway in the folder, is left alone
    L = Lap('killed').start(); done, stop = [], []
    def page():
        for i in itertools.count():
            if stop: return
            L.add('Save %d' % i, 400); done.append('Save %d' % i)
    t = threading.Thread(target=page); t.start()
    for i in range(5): time.sleep(.3 + random.random() * .7); L.kill(); L.file(); L.start()
    stop.append(1); t.join(); L.clock(700); L.both(*done);   # git may be cut off too and leave its lock, which goes after ten minutes: until then the saves are in the folder only
    git(L.data, 'fsck', '--connectivity-only')
    L.add('Before the merge'); L.sync(); L.kill(); b = L.file(); b['tasks'][1]['title'] = 'Laptop’s'; L.write('data.json', pretty(b)); git(L.data, 'commit', '-qam', 'x'); L.phone('During', lambda b: b['tasks'][1].update(title='Phone’s')); git(L.data, 'fetch', '-q')
    try: git(L.data, 'merge', '-q', 'origin/main'); raise Wrong('that merge should have stopped halfway')
    except Exception as e: ok('git merge' in str(e), str(e))
    x = L.read('data.json'); L.start(); s = L.sync(); time.sleep(4); ok(s['state'] == 'saving' and L.read('data.json') == x and b'<<<<<<<' in x, 'it touched a merge someone is working on: %r' % s)
    L.clock(900); s = L.sync(); ok(s['state'] == 'problem' and 'stopped halfway' in s['why'], 'a merge that is stuck: %r' % s); git(L.data, 'merge', '--abort'); L.both('Before the merge', 'During'); ok(titles(L.file())[1] == 'Laptop’s', 'after that merge')

def a_stuck_lock():   # a lock git left behind in a crash; a lock someone else has right now
    L = Lap('lock').start(); L.sync(); lock = L.data + '/.git/index.lock'; open(lock, 'w').close(); L.add('Under a lock'); s = L.sync(); ok(s['state'] == 'saving' and os.path.exists(lock), 'a fresh lock: %r' % s)
    L.clock(700); L.both('Under a lock'); ok(not os.path.exists(lock), 'a lock from a crash stays in the way')

def only_one():   # started twice: the second one leaves at once. Another program on the port, or a Polaris for another folder: it says so, and leaves that one alone
    L = Lap('one').start(); L.add('Mine'); c, out = L.cli(); ok(c == 0 and 'running already' in out and L.get()[1]['tasks'][-1]['title'] == 'Mine', 'a second start says: ' + out)
    p, L.port = L.port, port(); c, out = L.cli(); ok(c == 1 and 'already, on port %d' % p in out, 'a second start on another port says: ' + out); L.port = None; ok('GitHub has it all' in L.cli('--check')[1], 'without --port it doesn’t find its own Polaris'); L.port = p
    M = Lap('two'); os.makedirs(M.data + '/.git/polaris'); M.port = None
    for f in ('key', 'port'): shutil.copy(L.data + '/.git/polaris/' + f, M.data + '/.git/polaris/')   # as in a copy of the whole folder
    c, out = M.cli('--check'); ok(c == 1 and 'uses port %d' % p in out and M.cli('--stop')[0] == 0 and M.cli()[0] == 1 and L.p.poll() is None, 'a command for one folder went to the Polaris of another: ' + out)
    c, out = L.cli('--stop'); ok(c == 0 and L.p.wait(20) == 0, 'it doesn’t stop'); srv = web(at=L.port)
    c, out = L.cli(); srv.shutdown(); srv.server_close(); ok(c == 1 and 'uses port %d' % L.port in out, 'with another program on its port it says: ' + out)

def the_way_in():   # a code from --open works once, for a minute; the cookie it gives isn't the key, and is worthless after --uninstall
    L = Lap('way').start(); no = {'Authorization': None}; nav = dict(no, **{'Sec-Fetch-Site': 'none'}); key = L.read('.git/polaris/key').decode()
    def code(): c, out = L.cli('--open'); u = L.opened()[-1]; ok(c == 0 and u.startswith(L.site + '/api/in?code='), '--open sends the browser to %r' % u); return u[len(L.site):]
    s, page = L.ask('GET', '/', head=nav); ok(s == 403 and b'no pass' in page and b'app-script' not in page, 'without a cookie "/" answers %s' % s); ok('Set-Cookie' not in L.head, 'a cookie for anybody')
    u = code(); s, _ = L.ask('GET', u, head=nav); c = L.head.get('Set-Cookie', ''); ok(s == 302 and L.head['Location'] == '/' and 'HttpOnly; SameSite=Strict; Path=/' in c and key not in c, 'a new code answers %s, %r' % (s, L.head))
    has = dict(nav, Cookie=c.split(';')[0]); s, page = L.ask('GET', '/', head=has); ok(s == 200 and b'name="polaris-laptop"' in page and b'<title>Polaris (laptop)</title>' in page and key.encode() not in page and has['Cookie'].split('=')[1].encode() not in page, 'the page with a cookie: %s' % s)
    c, out = L.cli('--add'); a = L.opened()[-1]; ok(c == 0 and a.startswith(L.site + '/api/in/add?code=') and a.endswith('#add'), '--add sends the browser to %r' % a)   # the small window
    s, _ = L.ask('GET', a[len(L.site):-4], head=nav); ok(s == 302 and L.head['Location'] == '/add' and 'HttpOnly' in L.head.get('Set-Cookie', ''), 'a new code for it answers %s, %r' % (s, L.head)); ok([L.ask('GET', '/add', head=h)[0] for h in (has, nav)] == [200, 403], 'the small window’s own address')
    s, _ = L.ask('GET', u, head=nav); ok(s == 403 and 'Set-Cookie' not in L.head, 'a code worked twice'); u = code(); L.clock(61); ok(L.ask('GET', u, head=nav)[0] == 403, 'a code from a minute ago still works')
    api = dict(has, **{'Sec-Fetch-Site': 'same-origin'}); L.kill(); L.start(); ok(L.ask('GET', '/api/laptop', head=api)[0] == 200, 'the cookie is worthless after a restart')
    ok([L.ask('POST', '/api/laptop/' + x, {}, head=api)[0] for x in ('stop', 'code')] == [404, 404], 'a page can stop it or make codes')
    L.cli('--uninstall'); L.start(); ok(L.ask('GET', '/api/laptop', head=api)[0] == 403, 'the cookie still works after --uninstall')

def strangers():   # what other websites, other computers and crooked addresses get
    L = Lap('strangers').start(); L.cli('--open'); L.ask('GET', L.opened()[0][len(L.site):], head={'Authorization': None}); mine = {'Authorization': None, 'Cookie': L.head['Set-Cookie'].split(';')[0], 'Sec-Fetch-Site': 'same-origin'}; bad = []; n = len(L.opened())
    def say(want, method, path, data=None, **h):
        s, b = L.ask(method, path, data, dict(mine, **{k.replace('_', '-'): v for k, v in h.items()}))
        if s != want or 'Access-Control-Allow-Origin' in L.head: bad.append('%s %s %r: %s' % (method, path[:60], h, s))
    D, F = R + '/contents/data.json', R + '/contents/'; say(200, 'GET', D)
    for h in ({'Host': 'evil.example'}, {'Host': 'evil.example:%d' % L.port}, {'Host': 'localhost:%d' % L.port}, {'Host': '127.0.0.1:%d' % L.port}, {'Cookie': None}, {'Cookie': 'polaris=' + 'a' * 64}, {'Sec_Fetch_Site': 'cross-site'}, {'Sec_Fetch_Site': 'same-site'}, {'Sec_Fetch_Site': 'none'}, {'Sec_Fetch_Site': None},
              {'Origin': 'http://evil.example'}, {'Origin': 'null'}, {'Origin': 'http://localhost:%d' % L.port}, {'Cookie': None, 'Authorization': 'Bearer x', 'Sec_Fetch_Site': None}, {'Authorization': 'Bearer ' + L.read('.git/polaris/key').decode(), 'Origin': 'http://evil.example', 'Cookie': None}):
        say(403, 'GET', D, **h); say(403, 'POST', '/api/laptop/folder', {}, **h); say(403, 'POST', '/api/laptop/dir', {'id': 'kite'}, **h)
    for h in ('evil.example', '127.0.0.1.evil.example:%d' % L.port): say(403, 'GET', '/', Host=h)
    for p in ('../data.json', 'files/../.git/config', 'files%2F..%2Fdata.json', 'files/%2e%2e/%2e%2e/x', '.git/config', 'files/.git/x', 'files%5C..%5Cx', 'files/a:b', 'files/con', 'files/NUL.txt', 'files/a.', 'files//x', 'files', 'privacy-words.txt', 'mail/../../x', 'files/%00', '%'):
        say(400 if p == '%' else 404, 'GET', F + p); say(400 if p == '%' else 404, 'PUT', F + p, {'content': ''}); say(415 if not p.endswith('.txt') else 404, 'POST', '/api/laptop/open', {'path': p})
    if not WIN:   # a link that leads out of the folder
        os.symlink(L.home, L.data + '/files/out'); open(L.home + '/secret.txt', 'w').close(); os.symlink(L.home + '/secret.txt', L.data + '/files/in.txt'); say(404, 'GET', F + 'files/out/secret.txt'); say(404, 'GET', F + 'files/in.txt'); say(404, 'PUT', F + 'files/out/new.txt', {'content': ''}); say(404, 'POST', '/api/laptop/open', {'path': 'files/out/secret.txt'})
    for m, p in (('POST', D), ('DELETE', D), ('PATCH', D), ('OPTIONS', D), ('POST', '/'), ('PUT', '/'), ('GET', '/api/laptop/folder'), ('PUT', R + '/contents')): say(405, m, p)
    for p in ('/polaris-laptop.js', '/polaris-save.js', '/AGENTS.md', '/.git/config', '/..%2f..%2fetc/passwd', '/data.json', '/constructor', '/api/x', '/api/repos/x', '/api/laptop/x'): say(404, 'GET' if '/api/laptop' not in p else 'POST', p)
    for x in ('html', 'svg', 'exe', 'bat', 'cmd', 'ps1', 'js', 'vbs', 'lnk', 'url', 'docm', 'xlsm', 'pptm', 'doc', 'xls', 'ppt', 'hta', 'jar', 'py', 'pdf.exe', 'scr', 'msi', 'reg', 'chm'): L.write('files/x.' + x, b'x'); say(415, 'POST', '/api/laptop/open', {'path': 'files/x.' + x})
    say(400, 'PUT', D, b'{"content"'); say(400, 'PUT', D, {'content': b64(b'null'), 'sha': L.get()[0]}); ok(not bad, 'strangers: ' + '\n  '.join(bad)); ok(len(L.opened()) == n, 'something opened: %r' % L.opened()[n:])
    say(200, 'POST', '/api/laptop/open', {'path': 'files/2026-01/a [1] & é.pdf'}); until(lambda: os.path.realpath(L.opened()[-1]).endswith('a [1] & é.pdf'), 'a PDF doesn’t open')
    try: s = L.ask('PUT', F + 'files/big.bin', b'{"content":"' + b'A' * 65 * 10 ** 6 + b'"}')[0]
    except OSError: s = 413   # it hung up before the end
    ok(s == 413 and L.ask('GET', '/api/laptop')[0] == 200, 'a file of 65 MB: %s' % s)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as x: x.connect(('192.0.2.1', 9)); mine = x.getsockname()[0]   # this computer's address in its network
    if not mine.startswith('127.'):
        try: L.ask('GET', '/', ip=mine); ok(False, 'it answers on %s, so other computers reach it' % mine)
        except OSError: pass
    try: ok(L.ask('GET', '/api/laptop', ip='::1')[0] == 200, 'over IPv6')
    except OSError as e: ok(not socket.has_ipv6 or e.errno in (97, 99, 101, 10047, 10049, 10051), 'over IPv6: %s' % e)

def pdf(*pages):   # a real one, made by hand: each page's lines of text
    out, at, n = b'%PDF-1.4\n', [], len(pages); obj = ['<</Type/Catalog/Pages 2 0 R>>', '<</Type/Pages/Count %d/Kids[%s]>>' % (n, ' '.join('%d 0 R' % (4 + 2 * i) for i in range(n))), '<</Type/Font/Subtype/Type1/BaseFont/Helvetica/Encoding/WinAnsiEncoding>>']
    for i, lines in enumerate(pages):
        s = 'BT /F1 12 Tf 14 TL 50 700 Td ' + ' '.join('(%s) Tj T*' % x for x in lines) + ' ET'
        obj += ['<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</Font<</F1 3 0 R>>>>/Contents %d 0 R>>' % (5 + 2 * i), '<</Length %d>>stream\n%s\nendstream' % (len(s), s)]
    for i, o in enumerate(obj): at.append(len(out)); out += b'%d 0 obj\n%s\nendobj\n' % (i + 1, o.encode('cp1252'))
    return out + b'xref\n0 %d\n0000000000 65535 f \n%s' % (len(obj) + 1, b''.join(b'%010d 00000 n \n' % x for x in at)) + b'trailer<</Size %d/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % (len(obj) + 1, len(out))
KITES = pdf(['An opening page about string.'], ['A kite by Garc\u00eda turns with quater-', 'nions in the low-', 'thrust wind <b>today</b>.'], ['More string, and wind.'])
def words_in_pdfs():   # Ctrl+K finds a word in a PDF, on its page, however it was typed; one that can't be read holds nothing up, and the text never leaves the folder's own corner
    L = Lap('words'); name = 'files/2026-01/kites \u0394 \u2019 [1].pdf'; L.write(name, KITES); L.start()
    find = lambda *w: L.ask('POST', '/api/laptop/find', {'words': list(w)})[1]; done = lambda *w: until(lambda: (lambda r: not r['left'] and [r])(find(*w)), 'it never finishes reading')[0]['hits']
    for w, page in ((['quaternions'], 2), (['garcia', 'kite'], 2), (['Garc\u00eda'], 2), (['low-thrust'], 2), (['opening'], 1), (['string'], 1), (['more', 'string'], 3)):
        h = done(*w); ok(len(h) == 1 and h[0]['f'] == name and h[0]['page'] == page, '%r gives %r' % (w, h))
    h = done('string')[0]; ok(h['n'] == 2 and h['text'][1] == 'string' and h['text'][0].endswith('about '), 'a row says %r' % h); ok(not done('opening', 'quaternions') and not done('zebra') and not done('ki') and not done(), 'found what isn\u2019t there')
    for x in ({}, {'words': 'kite'}, {'words': [None, {}, 7]}): ok(L.ask('POST', '/api/laptop/find', x)[0] == 200, 'an odd question breaks it: %r' % x)
    ok(L.ask('POST', '/api/laptop/find', {'words': ['kite']}, {'Authorization': None})[0] == 403, 'someone without a pass can search'); text = L.data + '/.git/polaris/text'; ok(len(os.listdir(text)) == 1, 'texts kept: %r' % os.listdir(text))
    L.write(name, pdf(['Now about zebras.'])); ok(done('zebras') and not done('quaternions'), 'a changed PDF is found by its old words'); L.rest(); ok(b'zebras' not in b''.join(git(L.hub, 'show', 'main:' + f) for f in ('data.json', 'files/a.txt')) and not [f for f in git(L.hub, 'ls-tree', '-r', '--name-only', 'main').decode().split('\n') if 'text' in f], 'the text went to GitHub')
    L.kill(); L.start(); ok(done('zebras'), 'after a restart it finds nothing'); os.remove(L.data + '/' + name); ok(not done('zebras') and not os.listdir(text), 'a PDF that is gone is still found, or its text is kept')
def project(pid, name): return {'id': pid, 'name': name, 'color': 1, 'start': TODAY, 'ended': None, 'deadline': None, 'area': None, 'milestones': [], 'links': [], 'notes': '', 'created': 1}
def pick(L, folder, ms=0): open(L.home + '/pick', 'w', encoding='utf-8').write(json.dumps({'dir': folder, 'ms': ms}))   # what the owner picks in Windows' window
def project_folders():   # a project's folder: picked once in Windows' own window, then one tap opens it. A page can't name one, and nobody but this laptop hears which it is
    if not WIN: return
    L = Lap('dirs'); b = L.file(); b['projects'] = [project('kite', 'Kites “é”'), project('boat', 'Boats'), project('__proto__', 'Odd')]; L.write('data.json', pretty(b)); L.start(); a = os.path.normpath(L.home + '/Wörk [1], & 100% é'); os.makedirs(a); open(a + '.bat', 'w').close()
    do = lambda **j: L.ask('POST', '/api/laptop/dir', j); asked = lambda: json.load(open(L.home + '/pick-asked', encoding='utf-8')); n = len(L.opened())
    pick(L, ''); c, j = do(id='kite'); ok(c == 200 and j == {'dirs': {}, 'picked': False} and asked()[0] == 'Folder for “Kites “é””', 'closed without picking: %s %r %r' % (c, j, asked()))
    pick(L, a); c, j = do(id='kite', path='C:\\Windows', dir='C:\\Windows'); ok(c == 200 and j == {'dirs': {'kite': a}, 'picked': True} and len(L.opened()) == n, 'picking: %s %r' % (c, j)); ok(L.info()['dirs'] == {'kite': a}, 'the page doesn’t hear of it')
    c, j = do(id='kite', path='C:\\Windows'); ok(c == 200 and 'picked' not in j, 'opening: %r' % j); until(lambda: len(L.opened()) == n + 1, 'the folder doesn’t open'); ok(L.opened()[-1] == a + '\\', 'it opened %r' % L.opened()[-1])   # the mark at its end: not the .bat next to it
    pick(L, ''); c, j = do(id='boat'); ok(j['dirs'] == {'kite': a} and asked()[1] == os.path.dirname(a), 'the window should start next to the last one: %r' % asked())
    pick(L, a + '.bat'); ok(do(id='boat')[0] == 404 and L.info()['dirs'] == {'kite': a}, 'a file was taken for a folder')
    for x in ('none', '', None, 5, ['kite'], {}, 'constructor'): ok(do(id=x)[0] == 404, 'a project that isn’t there: %r' % (x,))
    pick(L, a); c, j = do(id='__proto__'); ok(c in (200, 404), 'an odd name: %s' % c)
    pick(L, a, 1500); t = threading.Thread(target=do, kwargs={'id': 'boat'}); t.start(); time.sleep(.6); c, j = do(id='kite', pick=True); ok(c == 409 and 'open already' in j['message'], 'two windows at once: %s %r' % (c, j)); t.join(); ok(L.info()['dirs']['boat'] == a, 'the first window was lost')
    os.rename(a, a + ' moved'); pick(L, ''); m = len(L.opened()); c, j = do(id='kite'); ok(c == 200 and not j['picked'] and j['dirs']['kite'] == a and asked()[1] == os.path.dirname(a) and len(L.opened()) == m, 'a folder that moved is asked for again, and closing that window keeps the old one: %r %r' % (j, asked()))
    pick(L, a + ' moved'); do(id='kite'); L.kill(); L.start(); ok(L.info()['dirs']['kite'] == a + ' moved', 'forgotten after a restart'); L.rest()
    ok(b'moved' not in L.there() and b'moved' not in L.read('data.json') and 'folders' not in git(L.hub, 'ls-tree', '-r', '--name-only', 'main').decode(), 'where a folder is got to GitHub'); L.kill(); L.write('.git/polaris/folders.json', b'{"kite": 5, "boat": "x", "none"'); L.start(); ok(L.info()['dirs'] == {}, 'a broken list')

def the_paintings():   # the intro's large paintings come from the app's folder, and nothing else does
    L = Lap('art'); os.makedirs(L.app + '/intro/deep', exist_ok=True); [open(L.app + '/intro/' + f, 'wb').write(b'RIFFx') for f in ('far.webp', 'far.txt', 'deep/far.webp')]; L.start()
    s, b = L.ask('GET', '/intro/far.webp', head={'Authorization': None}); ok(s == 200 and b == b'RIFFx' and L.head['Content-Type'] == 'image/webp', 'a painting: %s %r' % (s, b))
    for u in ('/intro/no.webp', '/intro/far.txt', '/intro/deep/far.webp', '/intro/', '/intro/..%2fintro%2ffar.webp', '/intro/%2e%2e/polaris-laptop.js'): ok(L.ask('GET', u, head={'Authorization': None})[0] == 404, u)

def new_version():   # a new version on GitHub comes in by itself, the script too; not over unsaved or unsent work in the app's folder, nor one whose script can't start
    L = Lap('new'); app = L.hubs + '/polaris.git'; js, page = (open(L.app + '/' + f, encoding='utf-8', newline='').read() for f in ('polaris-laptop.js', 'index.html')); at = itertools.count(1)
    new = lambda f, t: hub_save(app, lambda read: {f: t.encode()}); here = lambda f='index.html': open(L.app + '/' + f, encoding='utf-8', newline='').read(); later = lambda: L.clock(400 * next(at)); get = lambda: L.ask('POST', '/api/laptop/update', {}); runs = lambda: L.log().count('Polaris is running')
    for i in range(6): new('index.html', page + '<!-- %d -->\n' % i)
    L.start(); was = L.info()['app']; until(lambda: '<!-- 5' in here(), 'at the start the new version doesn’t come in'); s = until(lambda: L.info()['news']['n'] == 0 and L.info(), 'it still says one is waiting'); ok(L.p.poll() is None, 'a new page needs no restart')
    new('index.html', page + '<!-- open -->\n'); L.clock(70 + 400 * next(at)); until(lambda: '<!-- open' in here(), 'with Polaris open, it should come in within a minute or so'); ok(L.info()['app'] != was, 'the page isn’t told')
    good = L.info()['app']; open(L.app + '/index.html', 'w', encoding='utf-8').write(page[:page.rindex('</script>') - 9]); ok(L.info()['app'] == good and 'mistake' in L.info()['why'], 'half an index.html was served')
    git(L.app, 'checkout', '-q', '.'); open(L.app + '/index.html', 'a').write('<!-- mine -->\n'); ok(L.info()['app'] != good, 'an edit to index.html isn’t noticed')
    new('index.html', page + '<!-- next -->\n'); later(); s = until(lambda: L.info()['news']['n'] and L.info(), 'it doesn’t say one is waiting'); ok(s['news'] == {'n': 1, 'what': ['Saved elsewhere']} and '<!-- mine' in here(), 'unsaved work in the app’s folder: %r' % s['news'])
    c, j = get(); ok(c == 409 and 'work in it' in j['message'] and '<!-- mine' in here(), 'the button, with unsaved work: %r' % j)
    git(L.app, 'checkout', '-q', '.'); me = ('-c', 'user.name=x', '-c', 'user.email=x@example.com'); git(L.app, *me, 'commit', '-q', '--allow-empty', '-m', 'Not sent yet'); ok(get()[0] == 409 and '<!-- open' in here(), 'work that isn’t on GitHub yet')
    git(L.app, 'reset', '-q', '--hard', 'HEAD~1'); later(); until(lambda: '<!-- next' in here() and L.info()['news']['n'] == 0, 'with the work gone, it should come in')
    new('polaris-laptop.js', js + '\nconst (\n'); later(); until(lambda: L.info()['news']['n'] == 1, 'a script with a mistake: it doesn’t say one is waiting'); c, j = get(); ok(c == 409 and 'mistake in polaris-laptop.js' in j['message'] and here('polaris-laptop.js') == js and L.p.poll() is None and not os.path.exists(L.data + '/.git/polaris/next.js'), 'a script that can’t start came in: %r' % j)
    new('polaris-laptop.js', js + '\n// newer\n'); L.add('Just before'); later(); ok(L.p.wait(30) == 0, 'the script itself is new, but the old one goes on'); until(lambda: runs() == 2 and L.ask('GET', '/api/laptop')[0] == 200, 'the new one didn’t start'); L.both('Just before'); ok('// newer' in here('polaris-laptop.js'), 'the wrong script')
    open(L.app + '/polaris-laptop.js', 'a').write('// from here\n'); later(); time.sleep(3); ok(runs() == 2, 'a half-done edit of the script was started'); git(L.app, *me, 'commit', '-qam', 'From here'); git(L.app, 'push', '-q', 'origin', 'HEAD:main'); later(); until(lambda: runs() == 3 and L.ask('GET', '/api/laptop')[0] == 200, 'a script saved from this folder isn’t taken up'); later(); time.sleep(3); ok(runs() == 3, 'it starts itself again and again')
    b = L.file(); L.write('data.json', pretty(dict(b, v=99, later2=[1]))); ok(L.info()['v'] == 99 and L.file()['later2'] == [1], 'a board from a newer Polaris must stay as it is')

async def in_the_window(browser):   # the whole way: opened from the Start menu, no token, a task lands in the folder and on GitHub, a hand edit shows by itself, Polaris off and on again
    L = await go(Lap('window').start); await go(L.cli, '--open'); ctx = await browser.new_context(viewport={'width': 1366, 'height': 900}); await ctx.route(OUTSIDE, lambda r: r.abort())
    await ctx.add_init_script("Object.defineProperty(navigator, 'onLine', { get: () => false })")   # all of it works without internet
    p = await ctx.new_page(); p.set_default_timeout(20000); errors = []; p.on('pageerror', lambda e: errors.append(str(e))); await p.goto(L.opened()[-1] + '#todo'); see = lambda js, w: seen(p, js, w); add = lambda t: add_task(p, t)
    shows = lambda t: "[...document.querySelectorAll('#todo-body .task-title')].some(x => x.textContent.includes(%s))" % json.dumps(t); quiet = "document.querySelector('#save-status').textContent === '' && document.querySelector('#sb-g').classList.contains('is-on')"
    await see(shows('Task 0'), 'the board isn’t on the page'); ok(p.url == L.site + '/#todo' and not await p.evaluate("localStorage.getItem('kepler:github')"), 'the address is %s' % p.url); await p.evaluate('window.first = 1')
    await add('Typed here'); await go(until, lambda: 'Typed here' in titles(L.file()), 'a typed task didn’t reach data.json'); await go(until, lambda: 'Typed here' in titles(json.loads(L.there())), 'a typed task didn’t reach GitHub by itself'); await see(quiet, 'the window isn’t quiet after a save')
    await p.fill('#td-text', 'Half a thou'); await p.evaluate('document.activeElement.blur()'); await go(L.by_hand, 'From the folder'); await see(shows('From the folder'), 'an edit in the folder doesn’t show by itself'); ok(await p.input_value('#td-text') == 'Half a thou' and await p.evaluate('window.first'), 'a hand edit cost half-typed words, or a reload'); await p.fill('#td-text', '')
    await go(L.kill); await add('While it was off'); await see("/kept in this window/.test(document.querySelector('#save-status').textContent)", 'with Polaris off the window doesn’t say so'); await go(L.start); await go(until, lambda: 'While it was off' in titles(L.file()), 'what was typed while Polaris was off is lost'); await see(quiet, 'back on, the window still complains')
    await p.click('#sb-g'); await see("/up to date/.test(document.querySelector('#modal-body').textContent)", 'the G window doesn’t say when GitHub has it all'); t = await p.inner_text('#modal-body'); ok('polaris-data' in t and not await p.locator('#modal-body input').count(), 'the G window says: ' + t); await p.click('[data-act="lap-folder"]'); await go(until, lambda: L.opened()[-1] == os.path.normpath(L.data), 'the folder doesn’t open: %r' % L.opened()[-1]); await p.keyboard.press('Escape'); await see('!(history.state || {}).polaris', 'the G window doesn’t close')
    await p.evaluate("location.hash = '#research'"); f = p.locator('[data-act="th-pfile-open"]'); await f.first.click(); await go(until, lambda: L.opened()[-1].endswith('1-b.pdf'), 'a PDF doesn’t open in the laptop’s own program')
    async with ctx.expect_page() as w: await f.nth(1).click()
    own = await w.value; ok(await own.frame_locator('iframe').locator('#x').inner_text() == 'My page' and not L.opened()[-1].endswith('.html'), 'a web page must open in the browser, sealed off'); await own.close()
    await go(L.phone, 'x', lambda b: b['tasks'][2].update(title='Phone’s name')); b = L.file(); b['tasks'][2]['title'] = 'Laptop’s name'; await go(L.write, 'data.json', pretty(b)); await go(L.sync); await see("/changed on this laptop and somewhere else/.test(document.querySelector('#reminders').textContent)", 'both changed the same thing, and the page says nothing')
    x = open(L.app + '/index.html', encoding='utf-8', newline='').read(); open(L.app + '/index.html', 'w', encoding='utf-8', newline='').write(x.replace('<title>', '<title>New ')); await see("!window.first && document.title.startsWith('New ')", 'a change to index.html doesn’t reload the page'); await ctx.close(); ok(not errors, 'errors on the page: %r' % errors)

async def pdf_rows(browser):   # Ctrl+K in the window: a paper's row comes under the ones that add, so Enter keeps the thought; picked, it opens in a tab at its page
    L = Lap('rows'); L.write('files/2026-01/a 1-b.pdf', KITES); await go(L.start); await go(L.cli, '--open'); ctx = await browser.new_context(viewport={'width': 1366, 'height': 900}); await ctx.route(OUTSIDE, lambda r: r.abort())
    p = await ctx.new_page(); p.set_default_timeout(20000); errors = []; p.on('pageerror', lambda e: errors.append(str(e))); await p.goto(L.opened()[-1] + '#todo'); see = lambda js, w: seen(p, js, w); await see("document.querySelector('#td-text')", 'no board')
    await p.evaluate("window.went = []; window.open = () => ({ closed: false, document: { body: { style: {} } }, location: { set href(u) { window.went.push(u); } } })")
    row = "[...document.querySelectorAll('#go-list li')].findIndex(x => /PDF · page 2/.test(x.textContent))"
    await p.keyboard.press('Control+k'); await p.fill('#go-q', 'quaternions wind'); await see(row + ' === 2', 'the paper isn’t the third row'); t = await p.inner_html('#go-list li:nth-child(3)'); ok('a 1-b.pdf' in t and '<mark>quaternions</mark>' in t and '<b>' not in t, 'the row is ' + t)
    await p.keyboard.press('Enter'); await go(until, lambda: 'quaternions wind' in titles(L.file()), 'Enter didn’t keep the thought'); ok(not await p.evaluate('went.length'), 'Enter on a thought opened a paper')
    await p.keyboard.press('Control+k'); await p.fill('#go-q', 'low-thrust'); await see(row + ' > 0', 'low-thrust isn’t found'); await p.locator('#go-list li', has_text='PDF').click(); await see("/^blob:.*#page=2$/.test(went[0])", 'it doesn’t open at its page')
    await p.keyboard.press('Control+k'); await p.fill('#go-q', 'opening string'); await see("/PDF · page 1/.test(document.querySelector('#go-list').textContent)", 'no row'); os.remove(L.data + '/files/2026-01/a 1-b.pdf'); await p.locator('#go-list li', has_text='PDF').click(); await see("/in the folder anymore|in your data repository anymore/.test(document.body.innerText)", 'a PDF that is gone says nothing')
    await ctx.close(); ok(not errors, 'errors on the page: %r' % errors)

async def folder_button(browser):   # the button on a project's page: Link folder, then Open folder; Change is in Edit
    if not WIN: return
    L = Lap('button'); b = L.file(); b['projects'] = [project('kite', 'Kites')]; L.write('data.json', pretty(b)); await go(L.start); await go(L.cli, '--open'); ctx = await browser.new_context(viewport={'width': 1366, 'height': 900}); await ctx.route(OUTSIDE, lambda r: r.abort())
    p = await ctx.new_page(); p.set_default_timeout(20000); errors = []; p.on('pageerror', lambda e: errors.append(str(e))); await p.goto(L.opened()[-1] + '#todo'); see = lambda js, w: seen(p, js, w); await see("document.querySelector('#td-text')", 'no board')
    two = [os.path.normpath(L.home + '/' + x) for x in ("One & 'x'", 'Two')]; [os.makedirs(x) for x in two]; B = '[data-act="hub-dir"]'; says = lambda t: "(document.querySelector('%s') || {}).textContent === '%s'" % (B.replace('"', '\\"').replace("'", "\\'"), t)
    await see("(JSON.parse(localStorage.getItem('kepler:v1') || '{}').projects || []).length", 'the project never came')   # the to-do box is there before the board is
    await p.evaluate("localStorage.setItem('polaris:pj', 'kite'); location.hash = '#project'"); await see(says('Link folder'), 'no button'); n = len(L.opened())
    pick(L, two[0]); await p.click(B); await see(says('Open folder'), 'picking changes nothing'); ok(await p.get_attribute(B, 'title') == two[0], 'its tooltip'); await p.click(B); await go(until, lambda: len(L.opened()) == n + 1 and L.opened()[-1] == two[0] + '\\', 'it doesn’t open: %r' % L.opened()[n:])
    await p.click('[data-act="hub-edit"]'); await p.fill('#pj-name', 'Kites two'); pick(L, two[1]); await p.click('[data-act="pj-dir"]'); await see("document.querySelector('.pj-dir span').textContent.endsWith('Two')", 'Change changes nothing'); ok(await p.input_value('#pj-name') == 'Kites two', 'Change lost a half-typed name'); await p.keyboard.press('Escape'); await p.wait_for_timeout(500)   # closing it goes one step back in the history, which would stop a reload
    await p.reload(); await see(says('Open folder'), 'after a reload the button has forgotten'); ok(await p.get_attribute(B, 'title') == two[1], 'the changed folder'); await ctx.close(); ok(not errors, 'errors on the page: %r' % errors)

async def no_pass(browser):   # a window whose cookie is gone gets a plain word, no loop, and keeps what was typed; with Polaris off the saved copy opens
    L = await go(Lap('pass').start); await go(L.cli, '--open'); ctx = await browser.new_context(); await ctx.route(OUTSIDE, lambda r: r.abort()); p = await ctx.new_page(); p.set_default_timeout(20000); see = lambda js, w: seen(p, js, w)
    r = await p.goto(L.site); ok(r.status == 403 and 'no pass' in await p.inner_text('body'), 'without a cookie: %s' % r.status); await p.goto(L.opened()[-1]); await see("document.querySelector('#td-text') && navigator.serviceWorker.controller", 'the offline helper didn’t start')
    await p.reload(); await see("caches.keys().then(k => caches.open(k.find(x => x.startsWith('polaris-')))).then(c => c.match('/index.html')).then(x => !!x)", 'no saved copy'); await see("document.querySelector('#sb-g').classList.contains('is-on')", 'not in step')
    kept = await p.evaluate("caches.keys().then(k => Promise.all(k.map(n => caches.open(n).then(c => c.keys())))).then(a => a.flat().map(r => r.url))"); ok(not [u for u in kept if '/api/' in u], 'the saved copies hold answers from the folder: %r' % kept)
    await ctx.clear_cookies(); await add_task(p, 'Without a pass'); await see("/Not synced/.test(document.querySelector('#save-status').textContent)", 'without a cookie the window says nothing'); await p.click('#save-status button'); ok('Start menu' in (t := await p.inner_text('#modal-body')) or '--open' in t, 'the window without a cookie says: ' + t)
    loads = []; p.on('framenavigated', lambda f: loads.append(f.url)); await p.reload(); await p.wait_for_timeout(2500); ok('no pass' in await p.inner_text('body') and len(loads) == 1, 'after a reload without a cookie (%d loads): %s' % (len(loads), (await p.inner_text('body'))[:80]))
    await go(L.cli, '--open'); await p.goto(L.opened()[-1]); await go(until, lambda: 'Without a pass' in titles(L.file()), 'what was typed without a cookie is lost'); await see("document.querySelector('#sb-g').classList.contains('is-on')", 'not in step again')
    await go(L.kill); await p.goto(L.site); await see("document.querySelector('#td-text')", 'with Polaris off the saved copy doesn’t open'); await add_task(p, 'In the saved copy'); await p.wait_for_timeout(600); await go(L.start); await go(until, lambda: 'In the saved copy' in titles(L.file()), 'what was typed in the saved copy is lost'); await ctx.close()

async def other_sites(browser):   # a web page in the same browser, on another name or another port of this computer, and a sim inside Polaris: none of them reads or does anything
    L = await go(Lap('sites').start); await go(L.cli, '--open'); ctx = await browser.new_context(); await ctx.route(OUTSIDE, lambda r: r.abort()); p = await ctx.new_page(); await p.goto(L.opened()[-1]); await seen(p, "document.querySelector('#td-text')", 'no page'); n, was = len(L.opened()), L.read('data.json')
    attack = """async (S) => { const R = S + '/api/repos/me/polaris-data/contents/', out = [], go = (n, u, o) => fetch(u, o).then(async (r) => { if (r.type !== 'opaque' && r.status !== 403) out.push(n + ' ' + r.status + ' ' + (await r.text()).slice(0, 60)); }, () => {});
      for (const credentials of ['include', 'omit']) for (const mode of ['cors', 'no-cors']) { await go('read', R + 'data.json', { credentials, mode }); await go('folder', S + '/api/laptop/folder', { method: 'POST', body: '{}', credentials, mode }); await go('dir', S + '/api/laptop/dir', { method: 'POST', body: '{"id":"kite"}', credentials, mode }); await go('open', S + '/api/laptop/open', { method: 'POST', body: '{"path":"files/a.txt"}', credentials, mode }); }
      await go('write', R + 'files/evil.txt', { method: 'PUT', body: '{"content":""}', credentials: 'include' }); await go('page', S + '/', { credentials: 'include' });
      const form = document.createElement('form'); form.method = 'POST'; form.action = S + '/api/laptop/folder'; form.enctype = 'text/plain'; form.target = 'f'; const f = document.createElement('iframe'); f.name = 'f'; document.body.append(f, form); form.submit();
      const i = document.createElement('iframe'); i.src = S + '/'; document.body.append(i); await new Promise((ok) => setTimeout(ok, 900)); return out; }"""
    srv, bad = web(), []
    for host in ('localhost', 'evil.localhost'):
        q = await ctx.new_page(); await q.goto('http://%s:%d/' % (host, srv.server_port)); bad += [host + ': ' + x for x in await q.evaluate(attack, L.site)]
        async with ctx.expect_page() as w: await q.evaluate('(S) => { window.w = window.open(S); }', L.site)   # it may open Polaris in a window, as any link may, but has no hand on that window
        w = await w.value; await w.wait_for_load_state(); bad += [] if await q.evaluate('w.closed') else [host + ' holds a window with the board']; await w.close(); await q.close()
    sim = await p.evaluate("""(js) => new Promise((ok) => { window.onmessage = (e) => ok(e.data); const f = document.createElement('iframe'); f.sandbox = 'allow-scripts allow-modals allow-popups allow-forms allow-downloads allow-pointer-lock'; f.srcdoc = '<body><script>(' + js + ')("' + location.origin + '").then((x) => parent.postMessage(x, "*"))</' + 'script>'; document.body.append(f); })""", attack)
    srv.shutdown(); await ctx.close(); ok(not bad and not sim and len(L.opened()) == n and L.read('data.json') == was and not os.path.exists(L.data + '/files/evil.txt'), 'other sites got in: %r, a sim: %r, opened: %r' % (bad, sim, L.opened()[n:]))

OUTSIDE = lambda url: 'localhost' not in url.split('/')[2]
async def seen(p, js, words):   # not wait_for_function: it runs text as code inside the page, which Polaris's network lock refuses
    for _ in range(400):
        try:
            if await p.evaluate('Promise.resolve(' + js + ').then(x => !!x)'): return
        except Exception: pass   # the page is reloading
        await asyncio.sleep(.05)
    raise Wrong('%s (status: %s)' % (words, await p.evaluate("(document.querySelector('#save-status') || document.body).textContent.slice(0, 200)")))
async def add_task(p, text): await p.evaluate("location.hash = '#todo'"); await p.fill('#td-text', text); await p.press('#td-text', 'Enter'); await p.evaluate('document.activeElement.blur()')
async def go(fn, *a): return await asyncio.get_running_loop().run_in_executor(pool, fn, *a)
pool = concurrent.futures.ThreadPoolExecutor(40)

async def main():
    tests = [the_same_requests, hand_edits, edits_on_edits, saved_by_others, bad_edits, phone_too, offline_and_back, odd_files, save_script, many_writers, killed, a_stuck_lock, only_one, the_way_in, strangers, words_in_pdfs, project_folders, the_paintings, new_version, in_the_window, pdf_rows, folder_button, no_pass, other_sites]
    gate, problems = asyncio.Semaphore(6), []; world()
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        async def one(t):
            async with gate:
                began = time.time()
                try: await (t(browser) if asyncio.iscoroutinefunction(t) else go(t))
                except Wrong as e: problems.append('%s: %s' % (t.__name__, e))
                except Exception as e: problems.append('%s stopped: %s: %s' % (t.__name__, type(e).__name__, e))
                if ONLY: print('%s: %.1f s' % (t.__name__, time.time() - began))
        await asyncio.gather(*[one(t) for t in tests if not ONLY or t.__name__ in ONLY]); await browser.close()
    for L in running:
        if L.p.poll() is None: L.kill()
        try: L.cli('--stop')   # one that took over by itself
        except Exception: pass
    shutil.rmtree(ROOT, ignore_errors=True)
    print('PASS' if not problems else 'FAIL\n' + '\n'.join(problems)); sys.stdout.flush(); os._exit(1 if problems else 0)

if __name__ == '__main__':
    asyncio.run(main())
