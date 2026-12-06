# Polaris sync test: two tabs, a slow first read, and a long reading list, all against a fake GitHub (no personal data).
# Needs: pip install playwright && playwright install chromium
# Usage: python polaris-sync-test.py path/to/index.html [path/to/data.json]
# With a data.json (a COPY on your own computer; never commit it to the app repo) it also checks your real board:
# one change leaves everything else as it was, and two devices that each add a task both keep theirs.
import asyncio, base64, datetime, hashlib, json, sys
from playwright.async_api import async_playwright

APP = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
REAL = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 and sys.argv[2].endswith('.json') else None
SITE = 'https://example.github.io/polaris/'
sha = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()
SEED = """try { if (!sessionStorage.getItem('s')) { localStorage.clear();
  localStorage.setItem('kepler:github', JSON.stringify({ repo: 'me/polaris-data', branch: 'main', path: 'data.json', token: 'test' }));
  sessionStorage.setItem('s', '1'); } } catch (e) {}"""
H = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET, PUT, DELETE, OPTIONS', 'Content-Type': 'application/json'}

def fake_github(board=None):
    g = {'delay': 0, 'blobs': {}}
    def store(b): g['file'] = b; g['blobs'][sha(b)] = b
    store(json.dumps(board or {'v': 2, 'rev': 1, 'title': 'Polaris', 'projects': [], 'updates': []}).encode())
    async def route(r):
        url, req = r.request.url, r.request
        if url.startswith(SITE):
            if url.split('?')[0].endswith(('.js', '.webmanifest', '.png')): return await r.fulfill(status=404, body='')
            return await r.fulfill(path=APP, headers={'Content-Type': 'text/html; charset=utf-8'})
        if not url.startswith('https://api.github.com/'): return await r.abort()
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
        tests = [two_tabs, slow_read, long_reading_list, day_order] + ([real_round_trip, real_two_devices] if REAL else [])
        problems = [x for x in [await t(browser) for t in tests] if x]
        await browser.close()
    print('PASS' if not problems else 'FAIL\n' + '\n'.join(problems))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    asyncio.run(main())
