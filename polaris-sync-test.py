# Polaris sync test: two tabs, a slow first read, a long reading list, a damaged or out-of-date browser copy, a browser that can't hold
# the board, more than 3,000 notes, two devices editing the same note, and two devices editing one Important line (its title on one,
# its text on the other), all against a fake GitHub (no personal data).
# Needs: pip install playwright && playwright install chromium
# Usage: python polaris-sync-test.py path/to/index.html [path/to/data.json]
# With a data.json (a COPY on your own computer; never commit it to the app repo) it also checks your real board:
# one change leaves everything else as it was, and two devices that each add a task both keep theirs.
import asyncio, base64, datetime, hashlib, json, sys
from playwright.async_api import async_playwright

APP = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
REAL = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else None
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
            if url.split('?')[0].endswith(('.js', '.webmanifest', '.png')): return await r.fulfill(status=404, body='')
            return await r.fulfill(path=APP, headers={'Content-Type': 'text/html; charset=utf-8'})
        if not url.startswith('https://api.github.com/') or g.get('down'): return await r.abort()   # down: GitHub can't be reached
        if req.method == 'OPTIONS': return await r.fulfill(status=204, headers=H)
        if '/git/blobs/' in url:
            b = g['blobs'].get(url.split('/git/blobs/')[1].split('?')[0])
            return await r.fulfill(headers=H, body=json.dumps({'sha': sha(b), 'content': base64.b64encode(b).decode()})) if b else await r.fulfill(status=404, headers=H, body='{}')
        if '/contents/data.json' in url:
            b = g['file']
            if req.method == 'PUT':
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
    await p.evaluate("['kepler:v1', 'kepler:v1:sync', 'polaris:backup'].forEach(k => localStorage.removeItem(k))"); await leave_free(p, 100000)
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

async def real_round_trip(browser):   # your board: one new task, nothing else changes
    g, route = fake_github(json.loads(json.dumps(REAL))); ctx = await browser_ctx(browser, route)
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(2500)
    await add_task(p, 'Round trip check'); await p.wait_for_timeout(3500)
    out = json.loads(g['file']); await ctx.close()
    a, b = dict(REAL), dict(out); a.pop('rev', None); b.pop('rev', None); ta, tb = a.pop('tasks'), b.pop('tasks')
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
        tests = [two_tabs, slow_read, long_reading_list, day_order, damaged_copy, full_storage, too_big, many_notes, same_note_two_devices, important_two_devices] + ([real_round_trip, real_two_devices] if REAL else [])
        problems = [x for x in [await t(browser) for t in tests] if x]
        await browser.close()
    print('PASS' if not problems else 'FAIL\n' + '\n'.join(problems))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    asyncio.run(main())
