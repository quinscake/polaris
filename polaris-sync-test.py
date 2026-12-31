# Polaris sync test: nothing you or another chat wrote may be lost, all against a fake GitHub (no personal data). Each test below
# says what it guards. Needs: pip install playwright && playwright install chromium
# Usage: python polaris-sync-test.py path/to/index.html [path/to/data.json] [name of one test ...]
# With a data.json (a COPY on your own computer; never commit it to the app repo) it also checks your real board:
# one change leaves everything else as it was, and two devices that each add a task both keep theirs.
import asyncio, base64, datetime, hashlib, http.server, json, os, re, sys, threading
from playwright.async_api import async_playwright

APP = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
REAL = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else None
ONLY = [a for a in sys.argv[2:] if not a.endswith('.json')]
if REAL and REAL.get('focus'): REAL['focus'] = ''   # focus hides To-do, where the real-board tests add their tasks: test the board with focus off (10 Dec)
SITE = 'https://example.github.io/polaris/'
sha = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
SEED = """try { if (!sessionStorage.getItem('s')) { localStorage.clear();
  localStorage.setItem('kepler:github', JSON.stringify({ repo: 'me/polaris-data', branch: 'main', path: 'data.json', token: 'test' }));
  sessionStorage.setItem('s', '1'); } } catch (e) {}"""
H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET, PUT, DELETE, OPTIONS', 'Content-Type': 'application/json'}

def fake_github(board=None):
    g = {'delay': 0, 'blobs': {}}
    def store(b): g['file'] = b; g['blobs'][sha(b)] = b
    g['store'] = store   # a test can play another device saving the board
    store(json.dumps(board or {'v': 2, 'rev': 1, 'title': 'Polaris', 'projects': [], 'updates': []}).encode())
    async def route(r):
        url, req = r.request.url, r.request
        if url.startswith(SITE):
            if url.split('?')[0].endswith(('.js', '.webmanifest', '.png', '.webp')): return await r.fulfill(status=404, body='')
            if g.get('html'): return await r.fulfill(body=g['html'], headers={'Content-Type': 'text/html; charset=utf-8'})   # another version of Polaris
            return await r.fulfill(path=APP, headers={'Content-Type': 'text/html; charset=utf-8'})
        if not url.startswith('https://api.github.com/') or g.get('down'): return await r.abort()   # down: GitHub can't be reached
        if req.method == 'OPTIONS': return await r.fulfill(status=204, headers=H)
        if '/git/blobs/' in url:
            b = g['blobs'].get(url.split('/git/blobs/')[1].split('?')[0])
            if g.get('slow_blob'): await asyncio.sleep(g['slow_blob'])   # the shared version takes a while to come
            if g.get('no_blob'): g['no_blob'] -= 1; return await r.abort()   # the connection drops right then
            return await r.fulfill(headers=H, body=json.dumps({'sha': sha(b), 'content': base64.b64encode(b).decode()})) if b else await r.fulfill(status=404, headers=H, body='{}')
        if '/contents/data.json' in url:
            b = g['file']
            if req.method == 'PUT':
                if g.get('hang'): g['hang'] -= 1; await asyncio.sleep(20); return await r.abort()   # GitHub never answers
                if g.get('writers'): g['writers'] -= 1; another_chat(g, 'Writer %d' % g['writers']); b = g['file']   # somebody else was faster
                body = json.loads(req.post_data)
                if body.get('sha') != sha(b): return await r.fulfill(status=409, headers=H, body='{"message":"conflict"}')
                store(base64.b64decode(body['content']))
                return await r.fulfill(headers=H, body=json.dumps({'content': {'sha': sha(g['file'])}}))
            answer = json.dumps({'sha': sha(b), 'size': len(b), 'encoding': 'base64', 'content': base64.b64encode(b).decode()})   # what GitHub had when asked
            d, g['delay'] = g['delay'], 0
            if d: await asyncio.sleep(d)
            return await r.fulfill(headers=H, body=answer)
        if req.method == 'GET' and ('/contents?' in url or url.split('?')[0].endswith('/contents')):   # the folder listing a device left open reads for the board's version
            g['looks'] = g.get('looks', 0) + 1
            return await r.fulfill(headers=H, body=json.dumps([{'name': 'data.json', 'path': 'data.json', 'type': 'file', 'sha': sha(g['file'])}]))
        return await r.fulfill(headers=H, body=json.dumps({'full_name': 'me/polaris-data', 'private': True}))
    return g, route

def another_chat(g, title, edit=None):   # another chat saves the board: a new task, and any other edit
    o = json.loads(g['file']); o['rev'] += 1
    o.setdefault('tasks', []).append({'id': 'x' + title.replace(' ', ''), 'title': title, 'day': datetime.date.today().isoformat(), 'created': 5, 'done': False})
    if edit: edit(o)
    g['store'](json.dumps(o).encode())

async def together(jobs, n=9):   # the tests mostly wait, so several run side by side
    gate = asyncio.Semaphore(n)
    async def one(job):
        async with gate: return await job()
    return await asyncio.gather(*[one(j) for j in jobs])

async def until(p, js, ms=9000):   # true as soon as the page says so (a fade takes longer on a busy machine). Not wait_for_function: it runs text as code inside the page, which Polaris's network lock refuses
    for _ in range(ms // 50):
        try:
            if await p.evaluate('Promise.resolve(' + js + ').then(x => !!x)'): return True
        except Exception: pass   # the page is reloading
        await asyncio.sleep(.05)
    return False

async def browser_ctx(browser, route):
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900})
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    return ctx

async def add_task(page, text):
    await page.evaluate("location.hash = '#todo'"); await page.wait_for_timeout(300)
    await page.fill('#td-text', text); await page.press('#td-text', 'Enter')

async def two_tabs(browser):   # a tab that wakes up must not overwrite what another tab saved
    g, route = fake_github(); ctx = await browser_ctx(browser, route)
    a = await ctx.new_page(); await a.goto(SITE + '#todo'); await a.wait_for_timeout(2000)
    b = await ctx.new_page(); await b.goto(SITE + '#todo'); await b.wait_for_timeout(2000)
    await add_task(a, 'Made in tab A'); await a.wait_for_timeout(3500); await a.close()
    await b.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await b.wait_for_timeout(3500)
    await ctx.close()
    return None if b'Made in tab A' in g['file'] else 'two tabs: a task saved in one tab was overwritten by the other'

async def two_windows(browser):   # windows of one browser share its saved copy: neither may lose what the other wrote, sent or not
    async def case(name, do):
        g, route = fake_github(); ctx = await browser.new_context(viewport={'width': 1366, 'height': 900})
        await ctx.route('**/*', route); await ctx.add_init_script("if (!localStorage.getItem('kepler:github')) { " + SEED + " }")
        async def win(): p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500); return p
        want = await do(g, win, await win()); await asyncio.sleep(5)
        gone = [t for t in want if t.encode() not in g['file']]; await ctx.close()
        return 'two windows, %s: lost %s' % (name, ', '.join(gone)) if gone else None
    async def closed(g, win, one):   # one closes right after you typed, the other goes on
        two = await win(); await add_task(two, 'Closed right away'); await two.close(run_before_unload=True)
        await add_task(one, 'Goes on'); return ['Closed right away', 'Goes on']
    async def offline(g, win, one):   # one opens without a connection, and has it back after the other saved
        g['down'] = True; two = await win(); g['down'] = False
        await add_task(one, 'Saved meanwhile'); await one.wait_for_timeout(2500)
        await add_task(two, 'Opened offline'); return ['Saved meanwhile', 'Opened offline']
    async def reloaded(g, win, one):   # one saves; the other, offline, hasn't heard of it yet and is opened again
        two = await win(); await add_task(two, 'Saved first')
        for _ in range(300):   # until it is there: on a slow computer it hadn't gone out yet, and then it comes only with the next try, a minute later
            if b'Saved first' in g['file']: break
            await asyncio.sleep(.05)
        g['down'] = True; await add_task(one, 'Not sent yet'); await one.wait_for_timeout(600); await one.reload(); await one.wait_for_timeout(600)
        g['down'] = False; await add_task(one, 'One more'); return ['Saved first', 'Not sent yet', 'One more']
    async def gone_again(g, win, one):   # one is opened again without a connection and closed before it is back
        two = await win(); g['down'] = True; await add_task(one, 'Typed offline'); await add_task(two, 'Other window'); await one.reload(); await one.wait_for_timeout(300); await one.close(run_before_unload=True)
        await add_task(two, 'Goes on'); await two.wait_for_timeout(600); g['down'] = False; await add_task(two, 'Back'); return ['Typed offline', 'Other window', 'Goes on', 'Back']
    async def same_instant(g, win, one):   # both store their board at the same moment (here: two's lands inside one's), and a third one opens on that
        two = await win(); g['down'] = True; await add_task(two, 'Stored second'); await two.wait_for_timeout(2200)   # its save has been tried, so it writes nothing more
        await one.evaluate("""() => { const set = Storage.prototype.setItem, twos = Object.entries(localStorage); let once = true;
            Storage.prototype.setItem = function (k, v) { set.call(this, k, v); if (k === 'kepler:v1' && once) { once = false; twos.forEach(x => set.call(this, x[0], x[1])); } }; }""")
        await add_task(one, 'Stored first'); await one.wait_for_timeout(500); three = await win(); await add_task(three, 'In the third')
        g['down'] = False; await add_task(one, 'Back'); await add_task(two, 'Back too'); await add_task(three, 'And back'); return ['Stored second', 'Stored first', 'In the third', 'Back', 'Back too', 'And back']
    return '; '.join(x for x in await asyncio.gather(case('one closed', closed), case('one opened offline', offline), case('one opened again', reloaded), case('one opened again and closed', gone_again), case('both at the same instant', same_instant)) if x) or None

async def slow_read(browser):   # a slow first read must not undo a change saved meanwhile
    g, route = fake_github(); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2000)
    g['delay'] = 6; await p.reload(); await p.wait_for_timeout(800)
    await add_task(p, 'Added while loading'); await p.wait_for_timeout(8000)
    n = await p.locator('#todo-body .task-title', has_text='Added while loading').count()
    await ctx.close()
    return None if n else 'slow read: a task added while the board loaded vanished from the screen'

async def long_reading_list(browser):   # the reading list has no limit, so nothing may be dropped
    cards = [{'id': 'c%d' % i, 'title': 'Paper %d' % i, 'status': 'toread', 'f': {}, 'created': i, 'links': []} for i in range(305)]
    g, route = fake_github({'v': 2, 'rev': 5, 'title': 'Polaris', 'projects': [], 'updates': [], 'thesis': {'v': 2, 'lists': {'lit.papers': cards}}})
    ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2000)
    await add_task(p, 'Any change'); await p.wait_for_timeout(3500)
    n = len(json.loads(g['file'])['thesis']['lists']['lit.papers'])
    await ctx.close()
    return None if n == 305 else 'reading list: 305 cards became %d after one unrelated change' % n

async def day_order(browser):   # Today's order, as you dragged it, survives loading the board again
    T = datetime.date.today().isoformat()
    tasks = [{'id': 'a', 'title': 'Task A', 'day': T, 'created': 1, 'done': False}, {'id': 'b', 'title': 'Task B', 'day': T, 'created': 2, 'done': False}]
    g, route = fake_github({'v': 2, 'rev': 2, 'title': 'Polaris', 'projects': [], 'updates': [], 'tasks': tasks, 'dayOrder': {'day': T, 'ids': ['q:b', 'q:a']}})
    ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2000)
    await add_task(p, 'Any change'); await p.wait_for_timeout(3500)
    ids = (json.loads(g['file']).get('dayOrder') or {}).get('ids') or []
    await ctx.close()
    return None if 'q:b' in ids and 'q:a' in ids and ids.index('q:b') < ids.index('q:a') else "today's order: the dragged order was lost on load"

def tasks_board(n, rev=9, pad=0):
    T = datetime.date.today().isoformat(); b = {'v': 2, 'rev': rev, 'title': 'Polaris', 'projects': [], 'updates': [], 'tasks': [{'id': 'q%d' % i, 'title': 'Task %d' % i, 'day': T, 'created': i + 1, 'done': False} for i in range(n)]}
    if pad: b['thesis'] = {'v': 2, 'pages': [{'id': 'pad', 'title': 'Old notes', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': 1, 'blocks': [{'role': 'note', 'text': 'x' * pad}], 'parked': None, 'card': None, 'ann': []}]}
    return b

async def leave_free(p, free):   # fill this browser's storage (another app on the same site) so only `free` characters are left
    await p.evaluate("""(free) => { let lo = 0, hi = 64 * 1024 * 1024; localStorage.removeItem('other:app');
      while (hi - lo > 1024) { const mid = (lo + hi) >> 1; try { localStorage.setItem('probe', 'a'.repeat(mid)); lo = mid; } catch (e) { hi = mid; } }
      localStorage.removeItem('probe'); localStorage.setItem('other:app', 'z'.repeat(Math.max(0, lo - free))); }""", free)

async def damaged_copy(browser):   # a copy this browser can't read must never reach GitHub as an empty board
    g, route = fake_github(tasks_board(5)); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2000)
    await p.evaluate("""localStorage.setItem('kepler:v1', '{"v":2,"rev":')"""); await p.reload(); await p.wait_for_timeout(3500)
    n = len(json.loads(g['file']).get('tasks') or []); await ctx.close()
    return None if n == 5 else 'damaged copy: GitHub went from 5 tasks to %d' % n

async def full_storage(browser):   # the copy stops updating when storage is full: the next open, online or offline, must not undo newer work
    g, route = fake_github(tasks_board(3, pad=40000)); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await leave_free(p, 120000); await p.reload(); await p.wait_for_timeout(2000)
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(300)
    await p.click('[data-act="th-paste"]'); await p.wait_for_timeout(300)
    await p.fill('#thp-title', 'Long chat'); await p.fill('#thp-text', 'You said:\n\nq\n\nClaude said:\n\n' + 'A long answer line. ' * 7000)
    await p.evaluate("document.querySelector('#thp-form').requestSubmit()"); await p.wait_for_timeout(3000)
    await add_task(p, 'Made after storage filled'); await p.wait_for_timeout(3500)
    await p.reload(); await p.wait_for_timeout(3500)                                  # open again, online
    g['down'] = True; await p.reload(); await p.wait_for_timeout(1500)               # and offline, on the older copy, with an edit
    await add_task(p, 'Made offline'); await p.wait_for_timeout(2000)
    g['down'] = False; await p.evaluate("window.dispatchEvent(new Event('online')); document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(5000)
    f = g['file']; await ctx.close()
    miss = [x for x in (b'Long chat', b'Made after storage filled', b'Made offline') if x not in f]
    return None if not miss else 'full storage: GitHub lost ' + ', '.join(x.decode() for x in miss)

async def too_big(browser):   # a device that can't hold the board at all: opening it twice must not empty the board on GitHub
    big = tasks_board(3); big['thesis'] = {'v': 2, 'pages': [{'id': 'p%d' % i, 'title': 'Notes %d' % i, 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': 1, 'blocks': [{'role': 'note', 'text': 'y' * 100000}], 'parked': None, 'card': None, 'ann': []} for i in range(2)]}
    g, route = fake_github(big); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await p.evaluate("['kepler:v1', 'polaris:backup'].forEach(k => localStorage.removeItem(k))"); await leave_free(p, 100000)
    await p.reload(); await p.wait_for_timeout(3000); await p.reload(); await p.wait_for_timeout(3500)
    b = json.loads(g['file']); await ctx.close()
    return None if len(b.get('tasks') or []) == 3 and len((b.get('thesis') or {}).get('pages') or []) == 2 else 'too big for the browser: the second open emptied the board on GitHub'

async def many_notes(browser):   # notes are an archive that grows: the 3,001st must survive the next load
    pages = [{'id': 'n%04d' % i, 'title': 'Note %d' % i, 'kind': 'note', 'source': '', 'stage': 'lit', 'created': i + 1, 'updated': i + 1, 'blocks': [{'role': 'note', 'text': 'Short.'}], 'parked': None, 'card': None, 'ann': []} for i in range(3000)]
    g, route = fake_github({'v': 2, 'rev': 5, 'title': 'Polaris', 'projects': [], 'updates': [], 'thesis': {'v': 2, 'pages': pages}}); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#research'); await p.wait_for_timeout(2500)
    await p.click('[data-act="th-note"]'); await p.wait_for_timeout(3000)
    await p.reload(); await p.wait_for_timeout(2500); await add_task(p, 'Any change'); await p.wait_for_timeout(3500)
    n = len(json.loads(g['file'])['thesis']['pages']); await ctx.close()
    return None if n == 3001 else 'many notes: 3,001 notes became %d after the next load' % n

async def same_note_two_devices(browser):   # the phone edits the To-do note offline, the laptop edits it too: both lines stay
    b0 = tasks_board(1); b0['note'] = 'Errands\nBuy paper'
    g, route = fake_github(b0)
    A = await browser_ctx(browser, route); a = await A.new_page(); await a.goto(SITE + '#todo')
    B = await browser_ctx(browser, route); b = await B.new_page(); await b.goto(SITE + '#todo'); await a.wait_for_timeout(2500)
    async def line(p, t): await p.evaluate("""(t) => { if (document.getElementById('nbar-body').hidden) document.getElementById('nbar-h').click();
      const x = document.getElementById('fnote-text'); x.value = x.value + '\\n' + t; x.dispatchEvent(new Event('input', { bubbles: true })); }""", t)
    g['down'] = True; await line(b, 'Written on the phone'); await b.wait_for_timeout(2500)
    g['down'] = False; await line(a, 'Written on the laptop'); await a.wait_for_timeout(3000)
    await b.evaluate("window.dispatchEvent(new Event('online')); document.dispatchEvent(new Event('visibilitychange'))"); await b.wait_for_timeout(5000)
    note = json.loads(g['file']).get('note', ''); await A.close(); await B.close()
    return None if all(x in note for x in ('Buy paper', 'Written on the phone', 'Written on the laptop')) else 'same note on two devices: a line was lost: %r' % note

async def imp_edit(p, mid, field, value):   # open the Important page, edit one line's title or text, then Done
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(400)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(300)
    await p.evaluate("(m) => document.querySelector('[data-act=\"th-mark-edit\"][data-id=\"' + m + '\"]').click()", mid); await p.wait_for_timeout(200)
    await p.evaluate("""([f, v]) => { const x = document.querySelector('[data-mk-f="' + f + '"]'); x.value = v; x.dispatchEvent(new Event('input', { bubbles: true })); }""", [field, value])
    await p.evaluate("document.querySelector('[data-act=\"th-mark-done\"]').click()")

async def important_two_devices(browser):   # the phone gives an Important line a title offline, the laptop edits its text: both stay
    b0 = tasks_board(1); b0['thesis'] = {'v': 2, 'marks': [{'id': 'mk1', 'page': None, 'text': 'Sensors drift with temperature', 'created': 1}]}
    g, route = fake_github(b0)
    A = await browser_ctx(browser, route); a = await A.new_page(); await a.goto(SITE + '#todo')
    B = await browser_ctx(browser, route); b = await B.new_page(); await b.goto(SITE + '#todo'); await a.wait_for_timeout(2500)
    g['down'] = True; await imp_edit(b, 'mk1', 'title', 'Written on the phone'); await b.wait_for_timeout(2500)
    g['down'] = False; await imp_edit(a, 'mk1', 'text', 'Sensors drift with temperature, seen on the laptop'); await a.wait_for_timeout(3000)
    await b.evaluate("window.dispatchEvent(new Event('online')); document.dispatchEvent(new Event('visibilitychange'))"); await b.wait_for_timeout(5000)
    mk = json.loads(g['file'])['thesis']['marks']; await A.close(); await B.close()
    ok = len(mk) == 1 and mk[0].get('title') == 'Written on the phone' and mk[0]['text'] == 'Sensors drift with temperature, seen on the laptop'
    return None if ok else 'Important line on two devices: the title or the text was lost: %r' % mk

async def intro_two_devices(browser):   # the phone, offline, and the laptop each show lines of the intro: all of them stay locked, with no notice
    g, route = fake_github(dict(tasks_board(1), quotes=[{'id': 'old1', 'round': 1}]))
    async def device():
        c = await browser.new_context(viewport={'width': 1366, 'height': 900}, reduced_motion='reduce'); await c.route('**/*', route); await c.add_init_script(SEED)
        p = await c.new_page(); await p.goto(SITE + '#todo'); return c, p
    async def play(p): await p.click('#btn-intro'); await p.wait_for_timeout(3900); await p.click('#intro'); await p.wait_for_timeout(200)
    async def seen(p): await p.evaluate("window.dispatchEvent(new Event('pagehide'))"); return {x['id'] for x in json.loads(await p.evaluate("localStorage.getItem('kepler:v1')"))['quotes']}
    A, a = await device(); B, b = await device(); await a.wait_for_timeout(2500)
    g['down'] = True; await play(b); await play(b); await b.wait_for_timeout(2500); mine = await seen(b)
    g['down'] = False; await play(a); await play(a); await a.wait_for_timeout(3000); theirs = {x['id'] for x in json.loads(g['file'])['quotes']}
    await b.evaluate("window.dispatchEvent(new Event('online')); document.dispatchEvent(new Event('visibilitychange'))"); await b.wait_for_timeout(5000)
    q = json.loads(g['file'])['quotes']; quiet = await b.locator('.reminder').count() == 0; await A.close(); await B.close()
    ok = len(mine) == len(theirs) == 3 and {x['id'] for x in q} == mine | theirs and len(q) == len(mine | theirs) and all(x['round'] == 1 for x in q) and quiet
    return None if ok else 'intro on two devices: phone %r, laptop %r, saved %r, no notice: %s' % (mine, theirs, q, quiet)

def note_board():
    b = tasks_board(1); b['note'] = 'Errands'
    b['thesis'] = {'v': 2, 'pages': [{'id': 'n1', 'title': 'My note', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': 1, 'blocks': [{'role': 'note', 'text': 'First line.'}], 'parked': None, 'card': None, 'ann': []}]}
    return b

async def write_in_note(p, text):   # open the Research note and type at its end
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(400)
    if not await p.locator('#th-list [data-id="n1"]').count(): await p.click('#th-list [data-act="th-sec"]'); await p.wait_for_timeout(200)
    await p.click('#th-list [data-id="n1"]'); await p.wait_for_timeout(300)
    await p.click('#th-page [data-ed="b"] p'); await p.keyboard.press('End'); await p.keyboard.type(text)

async def leaving_while_typing(browser):   # the words typed in the last moment before you leave are kept
    g, route = fake_github(note_board()); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await write_in_note(p, ' Last words'); await p.wait_for_timeout(120); await p.goto('about:blank')
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(3500); await ctx.close()
    return None if b'Last words' in g['file'] else 'leaving while typing: the last words typed in a note were lost'

async def typing_while_loading(browser):   # a newer board arriving from GitHub must not undo what you are typing
    g, route = fake_github(note_board()); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2500)
    await p.evaluate("if (document.getElementById('nbar-body').hidden) document.getElementById('nbar-h').click(); document.activeElement.blur()")
    another_chat(g, 'From another chat'); g['delay'] = 1.2   # it lands just after the last key, before the pause that saves
    await p.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); await p.wait_for_timeout(800)
    await p.click('#fnote-text'); await p.keyboard.press('Control+End'); await p.keyboard.insert_text(' typed while loading'); await p.wait_for_timeout(5000)
    f = g['file']; await ctx.close()
    return None if b'typed while loading' in f and b'From another chat' in f else 'typing while loading: what was typed, or the other chat, was lost'

async def same_note_while_typing(browser):   # another chat adds a line to the note you are writing in: both stay, and you see both when you leave it
    g, route = fake_github(note_board()); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await write_in_note(p, ' Mine one.'); await p.wait_for_timeout(300)
    def line(o): b = o['thesis']['pages'][0]['blocks'][0]; b['text'] += '\n\nA line from another chat.'
    another_chat(g, 'Elsewhere', line); await p.wait_for_timeout(3500)
    await p.keyboard.type(' Mine two.'); await p.wait_for_timeout(1200); await p.evaluate('document.activeElement.blur()'); await p.wait_for_timeout(3500)
    t = json.loads(g['file'])['thesis']['pages'][0]['blocks'][0]['text']; seen = await p.locator('#th-page', has_text='A line from another chat').count(); quiet = await p.locator('.reminder').count() == 0
    await ctx.close()
    return None if all(x in t for x in ('Mine one', 'Mine two', 'A line from another chat')) and seen and quiet else 'same note while typing: %r, shown: %s, no notice: %s' % (t, bool(seen), quiet)

async def working_through_a_merge(browser):   # while the shared version is still on its way, a save must not put this board over the other chat's
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route); p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    keep, lost = g['store'], []
    def store(b): keep(b); lost.append(b'From another chat' not in b)
    g['down'] = True; await add_task(p, 'Mine, offline'); await p.wait_for_timeout(2200)
    another_chat(g, 'From another chat'); g.update(down=False, slow_blob=4)
    here = await p.evaluate("""() => new Promise(ok => { window.dispatchEvent(new Event('online')); setTimeout(ok, 700); })""")
    await add_task(p, 'Mine, during the merge')
    seen = g['file']; versions = [seen]
    for _ in range(80):
        if g['file'] is not versions[-1]: versions.append(g['file'])
        if b'Mine, during the merge' in g['file'] and b'From another chat' in g['file']: break
        await p.wait_for_timeout(100)
    await ctx.close()
    if any(b'From another chat' not in v for v in versions): return 'merge: a save made meanwhile went over the other chat’s work'
    f = g['file']; return None if all(x in f for x in (b'Mine, offline', b'Mine, during the merge', b'From another chat')) else 'merge: something was lost'

async def connection_drops_in_a_merge(browser):   # the shared version can't be read just then: nothing is replaced, and it goes together on the next try
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route); p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    g['down'] = True; await add_task(p, 'Mine, offline'); await p.wait_for_timeout(2200)
    another_chat(g, 'From another chat'); g.update(down=False, no_blob=1)
    await p.evaluate("window.dispatchEvent(new Event('online'))"); await p.wait_for_timeout(1500)
    here = await p.evaluate("document.getElementById('todo-list') ? document.body.innerText.indexOf('Mine, offline') >= 0 : document.body.innerText.indexOf('Mine, offline') >= 0")
    await p.evaluate("window.dispatchEvent(new Event('online'))"); await p.wait_for_timeout(2500)
    f = g['file']; await ctx.close()
    if not here: return 'merge: a dropped connection took your change off the screen'
    return None if b'Mine, offline' in f and b'From another chat' in f else 'merge: a dropped connection lost one side'

async def window_open_during_merge(browser):   # what you save in an open window counts even when another chat's work was merged in under it
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    another_chat(g, 'From another chat'); await add_task(p, 'Mine'); await p.wait_for_timeout(200)
    await p.click('[data-act="td-quick"][data-tid="q0"]'); await p.wait_for_timeout(4000)
    await p.fill('#qt-title', 'Renamed in the window'); await p.click('#modal-body button[type=submit]'); await p.wait_for_timeout(3500)
    f = g['file']; await ctx.close()
    return None if b'Renamed in the window' in f and b'From another chat' in f and b'Mine' in f else 'window open during a merge: what was saved in it was lost'

async def half_written(browser):   # words in an add box you looked away from: another chat's change to that page keeps them, and Polaris doesn't reload itself over them
    b0 = tasks_board(1); b0['thesis'] = {'v': 2, 'marks': [{'id': 'mk1', 'page': None, 'text': 'A line', 'created': 1}]}
    g, route = fake_github(b0); ctx = await browser_ctx(browser, route); loads = []
    p = await ctx.new_page(); p.on('load', lambda: loads.append(1)); await p.goto(SITE + '#research'); await p.wait_for_timeout(2000)
    await p.click('#th-list [data-id="th:important"]'); await p.fill('#th-mark-new', 'Half a thought'); await p.evaluate('document.activeElement.blur()')
    look = "document.dispatchEvent(new Event('visibilitychange'))"
    def edit(o): o['rev'] -= 1; o['thesis']['marks'].append({'id': 'mk2', 'page': None, 'text': 'From another chat', 'created': 2})   # by hand, and rev was forgotten: it still shows
    another_chat(g, 'One', edit); await p.evaluate(look); await p.wait_for_timeout(2000)
    shown, kept = await p.locator('#th-page', has_text='From another chat').count(), await p.input_value('#th-mark-new')
    another_chat(g, 'Two', lambda o: o.update(v=99)); await p.evaluate(look); await p.wait_for_timeout(2500); n = len(loads), await p.input_value('#th-mark-new'); await ctx.close()
    return None if shown and kept == 'Half a thought' and n == (1, kept) else 'half-written words: the other chat shown: %s, the box: %r, then with a newer board (loads, box): %r' % (bool(shown), kept, n)

async def many_writers(browser):   # other chats save first, five times in a row: Polaris keeps trying by itself and shows no error
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route); g['writers'] = 5
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500); await add_task(p, 'Mine among many')
    red = 0
    for _ in range(60):
        await p.wait_for_timeout(400); red = red or await p.locator('.save-status.is-err').count()
        if b'Mine among many' in g['file']: break
    f = g['file']; await ctx.close()
    return None if not red and all(x in f for x in (b'Mine among many', b'Writer 0', b'Writer 4')) else 'many writers: saving stopped, or showed an error'

async def unanswered_request(browser):   # one request GitHub never answers must not hold back every later save
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route); g['hang'] = 1
    await ctx.add_init_script("{ const t = AbortSignal.timeout; AbortSignal.timeout = ms => t.call(AbortSignal, ms / 30); }")   # a minute becomes 2 s
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await add_task(p, 'Before'); await p.wait_for_timeout(4500); await add_task(p, 'After'); await p.wait_for_timeout(3500)
    f = g['file']; await ctx.close()
    return None if b'Before' in f and b'After' in f else 'unanswered request: later saves never happened'

async def newer_board(browser):   # a board saved by a newer Polaris: this one never saves over it, reloads itself once, and its own changes go up after the update
    b0 = tasks_board(1); b0['v'] = 99; b0['laterField'] = 'keep me'
    g, route = fake_github(tasks_board(1)); ctx = await browser_ctx(browser, route); loads = []
    p = await ctx.new_page(); p.on('load', lambda: loads.append(1)); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2000)
    b0['rev'] = 50; new = json.dumps(b0).encode(); g['store'](new); await add_task(p, 'Made on the old one'); await p.evaluate('document.activeElement.blur()'); await p.wait_for_timeout(6000)
    held, n, says = g['file'] == new, len(loads), await p.locator('#save-status').text_content()
    g['html'] = open(APP, encoding='utf-8').read(); g['html'] = re.sub(r'var BOARD_V = \d+;', 'var BOARD_V = 99;', g['html'])   # the new version is live
    await p.reload(); await p.wait_for_timeout(4500); f = g['file']; await ctx.close()
    return None if held and n == 2 and 'New version' in says and b'Made on the old one' in f else 'newer board: not saved over: %s, loads: %d, says %r, kept after the update: %s' % (held, n, says, b'Made on the old one' in f)

async def offline_helper(browser):   # sw.js on a real server: a new version shows after one reload, Polaris opens without a connection, and another app's saved copy on this site is left alone
    now = {'mark': b'first version', 'down': False}
    class Site(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
            n = self.path.split('?')[0].strip('/') or 'index.html'; f = APP if n == 'index.html' else os.path.join(os.path.dirname(os.path.abspath(APP)), n)
            if now['down']: return   # hangs up without an answer
            if not os.path.isfile(f): return self.send_error(404)
            with open(f, 'rb') as h: b = h.read().replace(b'</head>', b'<!-- ' + now['mark'] + b' --></head>', 1) if n == 'index.html' else h.read()
            self.send_response(200); self.send_header('Cache-Control', 'max-age=600')   # as GitHub Pages does
            self.send_header('Content-Type', {'html': 'text/html', 'js': 'text/javascript', 'png': 'image/png'}.get(n.split('.')[-1], 'application/json')); self.end_headers(); self.wfile.write(b)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = 'http://localhost:%d/' % srv.server_address[1]; ctx = await browser.new_context(); p = await ctx.new_page()
    await p.goto(url + 'icon-192.png'); await p.evaluate("Promise.all(['another-app', 'polaris-v0'].map(n => caches.open(n)))")
    await p.goto(url); ready = await until(p, 'navigator.serviceWorker.controller') and await until(p, "caches.has('polaris-v0').then(x => !x)")
    now['mark'] = b'second version'; await p.reload(); new = 'second version' in await p.content()
    await p.wait_for_timeout(800); now['down'] = True; await p.reload(); opens = 'second version' in await p.content() and await p.locator('#td-text').count()
    left = await p.evaluate('caches.keys()'); await ctx.close(); srv.shutdown()
    return None if ready and new and opens and 'another-app' in left else 'offline helper: started: %s, a new version shows: %s, opens without a connection: %s, saved copies: %s' % (ready, new, bool(opens), left)

async def older_browser(browser):   # browsers from before 2025 have no base64 of their own: what they save and what newer ones save stays readable for both
    g, route = fake_github(); old = await browser_ctx(browser, route); new = await browser_ctx(browser, route); A, B = 'Café ☕ 한국 🚀', 'Søren 🪐 日本'
    await old.add_init_script("delete Uint8Array.prototype.toBase64; delete Uint8Array.fromBase64")
    a = await old.new_page(); await a.goto(SITE + '#todo'); await a.wait_for_timeout(2000); await add_task(a, A); await a.wait_for_timeout(3500)
    b = await new.new_page(); await b.goto(SITE + '#todo'); await b.wait_for_timeout(2000); await add_task(b, B); await b.wait_for_timeout(3500)
    await a.reload(); await a.wait_for_timeout(2000)
    n = [await p.locator('#todo-body .task-title', has_text=t).count() for p in (a, b) for t in (A, B)]; f = g['file'].decode()
    await old.close(); await new.close()
    return None if n == [1, 1, 1, 1] and A in f and B in f else 'older browser: letters outside English changed between an older and a newer browser (%s)' % n

async def real_round_trip(browser):   # your board: one new task, nothing else changes
    g, route = fake_github(json.loads(json.dumps(REAL))); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2500)
    await add_task(p, 'Round trip check'); await p.wait_for_timeout(3500)
    out = json.loads(g['file']); await ctx.close()
    a, b = dict(REAL), dict(out); [x.pop(k, None) for x in (a, b) for k in ('rev', 'v')]; ta, tb = a.pop('tasks'), b.pop('tasks')
    for k in [k for k in b if k not in a and not b[k]]: del b[k]   # a field this version adds, still empty, is no change
    ok = json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) and len(tb) == len(ta) + 1
    return None if ok else 'real board: one new task changed something else too'

async def real_two_devices(browser):   # your board on two devices (separate storage), each adds a task
    g, route = fake_github(json.loads(json.dumps(REAL)))
    A = await browser_ctx(browser, route); B = await browser_ctx(browser, route)
    a = await A.new_page(); await a.goto(SITE + '#todo'); b = await B.new_page(); await b.goto(SITE + '#todo'); await a.wait_for_timeout(2500)
    await add_task(a, 'From device A'); await a.wait_for_timeout(3500)
    await add_task(b, 'From device B'); await b.wait_for_timeout(5000)
    f = g['file']; await A.close(); await B.close()
    return None if b'From device A' in f and b'From device B' in f else 'real board: a task from one device was lost in the merge'

async def main():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        tests = [two_tabs, two_windows, slow_read, long_reading_list, day_order, damaged_copy, full_storage, too_big, many_notes, same_note_two_devices, important_two_devices, intro_two_devices,
                 leaving_while_typing, typing_while_loading, same_note_while_typing, working_through_a_merge, connection_drops_in_a_merge, window_open_during_merge, half_written, many_writers, unanswered_request, newer_board, offline_helper, older_browser] + ([real_round_trip, real_two_devices] if REAL else [])
        problems = [x for x in await together([lambda t=t: t(browser) for t in tests if not ONLY or t.__name__ in ONLY]) if x]
        await browser.close()
    print('PASS' if not problems else 'FAIL\n' + '\n'.join(problems))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    asyncio.run(main())
