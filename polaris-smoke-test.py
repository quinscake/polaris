# Polaris smoke test: opens index.html in Chrome with a fake GitHub, ends focus with the star if the board has it on,
# visits every tab (Launchpad too) at laptop and phone size and checks each one really opens, makes a change, opens and
# leaves N, parks a task in Later and brings it to today, turns focus on and off, and fails if anything breaks.
# Needs: pip install playwright && playwright install chromium
# Usage: python polaris-smoke-test.py path/to/index.html [path/to/data.json]
# Use a COPY of data.json on your own computer only. Never commit data.json to the public repo.
import asyncio, base64, hashlib, json, sys
from playwright.async_api import async_playwright

APP = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
DATA = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else {'v': 2, 'rev': 1, 'title': 'Polaris', 'projects': [], 'updates': []}
SITE = 'https://example.github.io/polaris/'
files = {'data.json': json.dumps(DATA).encode()}
sha = lambda b: hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()

async def route(r):
    url, req = r.request.url, r.request
    if url.startswith(SITE):
        if url.split('?')[0].endswith(('.js', '.webmanifest', '.png')): return await r.fulfill(status=404, body='')
        return await r.fulfill(path=APP, headers={'Content-Type': 'text/html; charset=utf-8'})
    if url.startswith('https://api.github.com/'):
        h = {'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET, PUT, DELETE, OPTIONS', 'Content-Type': 'application/json'}
        if req.method == 'OPTIONS': return await r.fulfill(status=204, headers=h)
        if '/contents/data.json' in url:
            b = files['data.json']
            if req.method == 'PUT':
                body = json.loads(req.post_data)
                if body.get('sha') != sha(b): return await r.fulfill(status=409, headers=h, body='{"message":"conflict"}')
                files['data.json'] = base64.b64decode(body['content'])
                return await r.fulfill(headers=h, body=json.dumps({'content': {'sha': sha(files['data.json'])}}))
            return await r.fulfill(headers=h, body=json.dumps({'sha': sha(b), 'size': len(b), 'encoding': 'base64', 'content': base64.b64encode(b).decode()}))
        return await r.fulfill(headers=h, body=json.dumps({'full_name': 'me/polaris-data', 'private': True}))
    return await r.abort()   # fonts, KaTeX, Google: not needed for the test

SEED = """try { if (!sessionStorage.getItem('s')) { localStorage.clear();
  localStorage.setItem('kepler:github', JSON.stringify({ repo: 'me/polaris-data', branch: 'main', path: 'data.json', token: 'test' }));
  sessionStorage.setItem('s', '1'); } } catch (e) {}   /* frames without storage, like the Spotify player */"""

async def main():
    problems = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for name, size, phone in (('laptop', {'width': 1366, 'height': 900}, False), ('phone', {'width': 390, 'height': 844}, True)):
            ctx = await browser.new_context(viewport=size, is_mobile=phone, has_touch=phone)
            await ctx.route('**/*', route); await ctx.add_init_script(SEED)
            page = await ctx.new_page()
            page.on('pageerror', lambda e, n=name: problems.append(n + ': ' + str(e)))
            await page.goto(SITE + '#todo'); await page.wait_for_timeout(1500)
            # a board saved with focus on hides every other tab: end it with the star first, as you would
            if await page.evaluate("document.body.hasAttribute('data-focus')"):
                await page.click('#btn-focus'); await page.wait_for_timeout(500)
                if await page.evaluate("document.body.hasAttribute('data-focus')"): problems.append(name + ': the star did not end focus')
            for tab, view in (('#todo', 'todo'), ('#timeline', 'timeline'), ('#compass', 'compass'), ('#research', 'thesis'), ('#apply', 'apply'), ('#tree', 'tree'), ('#library', 'table')):
                await page.evaluate('h => location.hash = h', tab); await page.wait_for_timeout(400)
                if not await page.locator('main section:not([hidden])').count(): problems.append(name + ': nothing shown on ' + tab)
                shown = await page.evaluate('document.body.dataset.view')
                if shown != view: problems.append(name + ': ' + tab + ' opened ' + str(shown) + ' instead')
            # a project opens as its own page, with its tasks, files, activity and notes
            await page.evaluate("location.hash = '#timeline'"); await page.wait_for_timeout(400)
            pj = page.locator('[data-pid]:visible')
            if await pj.count():
                await pj.first.click(); await page.wait_for_timeout(500)
                if await page.evaluate('location.hash') != '#project' or not await page.locator('#th-page .pj-sec').count(): problems.append(name + ': a project did not open as a page')
                for pin in ('pj:files', 'pj:log', 'pj:tasks'):
                    if name == 'phone': await page.click('#th-page .th-back'); await page.wait_for_timeout(200)
                    await page.click('#th-list [data-id="' + pin + '"]'); await page.wait_for_timeout(250)
            # Research: the Reading cards page, and a note's Copy as LaTeX (tests the converter on your real notes)
            await page.evaluate("location.hash = '#research'"); await page.wait_for_timeout(400)
            await page.click('#th-list [data-id="th:stage"]'); await page.wait_for_timeout(400)
            if not await page.locator('#th-page .th-ptitle').count(): problems.append(name + ': the stage page did not open')
            if name == 'laptop':
                for i in range(await page.locator('#th-list [data-act="th-sec"][aria-expanded="false"]').count()):
                    await page.locator('#th-list [data-act="th-sec"][aria-expanded="false"]').first.click(); await page.wait_for_timeout(150)
                notes = await page.evaluate("[...document.querySelectorAll('#th-list .th-item:not(.th-pin)')].map(e => e.dataset.id)")
                for nid in notes:
                    await page.evaluate("id => document.querySelector('#th-list [data-id=\"' + id + '\"]').click()", nid); await page.wait_for_timeout(150)
                    await page.evaluate("() => { const b = document.querySelector('#th-page [data-act=\"th-copy-tex\"]'); if (b) b.click(); }"); await page.wait_for_timeout(60)
            if name == 'laptop':   # add a task, check it reaches the fake GitHub
                await page.evaluate("location.hash = '#todo'"); await page.wait_for_timeout(300)
                await page.fill('#td-text', 'Smoke test task'); await page.press('#td-text', 'Enter'); await page.wait_for_timeout(3500)
                if b'Smoke test task' not in files['data.json']: problems.append('the new task did not reach GitHub')
                status = await page.evaluate("document.getElementById('save-status').textContent")
                if status: problems.append('status line says: ' + status)
                # N opens, and Leave closes it after its fade (about 2 seconds)
                await page.click('#sb-n'); await page.wait_for_timeout(800)
                await page.click('#calm [data-calm="leave"]')
                for _ in range(90):   # not wait_for_function: it runs text as code inside the page, which Polaris's network lock refuses
                    if await page.evaluate("document.querySelector('#calm').hidden"): break
                    await page.wait_for_timeout(100)
                else: problems.append('N did not close after Leave')
                # Later: park something, check it reaches the fake GitHub, then bring it to today with the sun
                await page.evaluate("location.hash = '#todo'"); await page.wait_for_timeout(300)
                if await page.locator('#lbar-body').is_hidden(): await page.click('#lbar-h'); await page.wait_for_timeout(200)
                await page.fill('#later-text', 'Smoke test later'); await page.press('#later-text', 'Enter'); await page.wait_for_timeout(3500)
                if b'Smoke test later' not in files['data.json']: problems.append('the Later item did not reach GitHub')
                await page.locator('#later-list li', has_text='Smoke test later').locator('[data-act="lt-today"]').click(); await page.wait_for_timeout(500)
                if not await page.locator('#todo-body .task-title', has_text='Smoke test later').count(): problems.append('Do today did not move the Later item onto today')
                # the star: focus on To-do leaves one tab and keeps you there; the star again brings the others back
                await page.evaluate("location.hash = '#todo'"); await page.wait_for_timeout(300)
                await page.click('#btn-focus'); await page.wait_for_timeout(500)
                await page.evaluate("location.hash = '#research'"); await page.wait_for_timeout(400)
                on = await page.evaluate("[document.body.dataset.focus, document.body.dataset.view, [...document.querySelectorAll('.view-tab')].filter(a => !a.hidden).length]")
                if on != ['todo', 'todo', 1]: problems.append('focus on To-do: expected one tab and To-do kept, got ' + str(on))
                await page.click('#btn-focus'); await page.wait_for_timeout(500)
                await page.evaluate("location.hash = '#research'"); await page.wait_for_timeout(400)
                if await page.evaluate("document.body.hasAttribute('data-focus') || document.body.dataset.view !== 'thesis'"): problems.append('ending focus did not bring Research back')
            await ctx.close()
        await browser.close()
    print('PASS' if not problems else 'FAIL\n' + '\n'.join(problems))
    sys.exit(1 if problems else 0)

asyncio.run(main())
