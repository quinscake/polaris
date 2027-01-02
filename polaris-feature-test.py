# Polaris feature test: comments on notes, Ctrl+Shift+N / Ctrl+Shift+C / Ctrl+Shift+F / Esc, Today <-> Later drag, sealed Python sims,
# project kinds in the Library, deleting a project with its note files, search, papers, dates, .bib and AoE, and hard days (one thing first,
# Start fresh, also with Later almost full; no counts), the high-priority star on calendar entries, folding This week and Next steps, and Important lines
# (titles, editing in place, search, an old mark keeping its place), and pictures in notes (shown from attached files, sealed SVG,
# kept when you type, pasted where the caret is, attached with the paperclip, removed with their file), and the This card box (the open card's notes under the notebook), and card focus (one reading card alone; Esc and ← All cards leave it), and sims in notes (an HTML sim runs in a sealed frame that fits it, from the note's files or the Sims library), and the intro (the two astronaut scenes in turn, as 3D films where WebGL works, each playing before the words, a tap on the name plays the next, reduced motion, once a block by itself, sayings in their own script) with the bee line fixed, and the theme library (each theme on and off, saved on the board). Fake GitHub, Python and Crossref;
# and put-away reading groups with Deep read and Skim (19 Dec).
# and a Key line on Important and Habits in Compass (20 Dec), and indented lines in Important text with Hide and Show (20 Dec).
# and the tour: a Tour note's sim full screen from a header button (20 Dec).
# and the intro's lines: who said each one, and no line twice until all the others have been shown (22 Dec).
# and the intro's films (the moon and the incense in turn, very rarely the launch),
# and the moon film: its paintings show, it brings its own line once a round, and it stands still at the end (25 Dec).
# and the path: a Path note drawn as steps, from a reading card to a sim to your own words, all of it saved in the note (29 Dec).
# and small faults found by clicking through everything (23 Dec), and overlapping highlights (24 Dec), and the open reading card (25 Dec), and check boxes in notes and the Procurement entry (27 Dec), and tables in notes on a phone (29 Dec).
# and the notebook's top in order of what to do first, and a green line through a ticked box (31 Dec).
# and Research's left cards folded away (29 Dec), and comments that stay with their words (30 Dec).
# and Go to, or add (Ctrl+K), Close the day, the #add window, and the network lock: nothing but the few hosts Polaris needs can be reached (29 Dec).
# and the Tree tab: it grows and rests; a house for each topic, what to learn and read, and a test that lights it (2 Jan).
# no personal data.
# Needs: pip install playwright && playwright install chromium. Usage: python polaris-feature-test.py path/to/index.html
import asyncio, base64, datetime, hashlib, importlib.util, json, os, re, struct, sys, zlib
sys.dont_write_bytecode = True
APP = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
_spec = importlib.util.spec_from_file_location('polaris_sync_test', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'polaris-sync-test.py'))
_sync = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_sync); _sync.APP = APP
from playwright.async_api import async_playwright
ns = vars(_sync)
SITE, SEED = ns['SITE'], ns['SEED']
TODAY = datetime.date.today().isoformat()
CDN = 'https://cdn.jsdelivr.net/npm/pyodide@314.0.8/'
FAKE_PY = r'''let classic = true; try { globalThis.importScripts('data:text/javascript,'); } catch (e) { classic = false; }
if (classic) throw new Error('Classic web workers are not supported');   // as the real one says since 314: sims couldn't run at all until 29 Dec
export async function loadPyodide() {
  let out = () => {};
  return {
    setStdout(o) { out = o.batched; }, setStderr() {},
    FS: { mkdirTree() {}, readdir() { return []; }, unlink() {}, writeFile() {} },
    async loadPackagesFromImports() {},
    globals: { get() { return function () { return { set() {}, destroy() {} }; }; } },
    async runPythonAsync(code) {
      if (code.indexOf('os.chdir') >= 0) return;
      let c = 'reachable'; try { await caches.keys(); } catch (e) { c = 'blocked'; }
      let l = 'reachable'; try { indexedDB.open('x'); } catch (e) { l = 'blocked'; }
      out('origin=' + self.origin + ' caches=' + c + ' idb=' + l);
      self.__figs = ['"><img src=x onerror="top.__pwned=1">', 'iVBORw0KGgo='];
    },
    runPython() { return { toJs() { return self.__figs || []; }, destroy() {} }; }
  };
}'''
H = {'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json'}
results = []
def check(name, ok, info=''): results.append((name, bool(ok), info))

def board():
    note = {'id': 'pg1', 'title': 'Essay draft', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': 1,
            'blocks': [{'role': 'note', 'text': 'The first paragraph explains why sleep matters for memory.\n\nThe second paragraph is about cost and how small teams share work.\n\n' + 'Filler sentence for length. ' * 40}],
            'parked': None, 'card': None, 'ann': []}
    pnote = {'id': 'pg2', 'title': 'Project note', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 2, 'updated': 2, 'blocks': [{'role': 'note', 'text': 'x'}],
             'parked': None, 'card': None, 'ann': [], 'space': 'proj', 'pj': 'prj2', 'pm': None, 'files': [{'f': 'files/2026-12/abc123-n.pdf', 'n': 'n.pdf', 's': 3, 't': 'application/pdf', 'sha': ''}]}
    return {'v': 2, 'rev': 3, 'kindsV': 3, 'title': 'Polaris',
            'areas': [{'id': 'research', 'name': 'Research'}, {'id': 'application', 'name': 'Application'}, {'id': 'class', 'name': 'Class'}],
            'projects': [{'id': 'prj1', 'name': 'Sample course', 'start': '2026-12-01', 'area': 'class', 'color': 1, 'milestones': []},
                         {'id': 'prj2', 'name': 'Old project', 'start': '2026-11-01', 'area': 'class', 'color': 2, 'milestones': []}],
            'updates': [],
            'tasks': [{'id': 'q1', 'title': 'First quick task', 'day': TODAY, 'created': 1, 'done': False},
                      {'id': 'q2', 'title': 'Second quick task', 'day': TODAY, 'created': 2, 'done': False}],
            'later': [{'id': 'l1', 'title': 'Someday thing', 'created': 1, 'done': False}],
            'thesis': {'v': 2, 'pages': [note, pnote], 'lists': {'sims.list': [{'id': 's1', 'title': 'Toy sim', 'status': 'idea', 'f': {}, 'created': 1,
                       'links': [{'f': 'sims/2026-12/zz9-main.py', 'n': 'main.py', 's': 20, 't': 'text/x-python', 'sha': 'abc'}]}]}}}

async def setup(browser, w=1366, h=900):
    g, route0 = ns['fake_github'](board())
    g['deleted'] = []
    async def route(r):
        u, m = r.request.url, r.request.method
        if u.startswith(CDN): g['py'] = g.get('py', 0) + 1; return await r.fulfill(body=FAKE_PY, headers={'Content-Type': 'text/javascript', 'Access-Control-Allow-Origin': '*'})
        if '/contents/sims/' in u and m == 'GET': return await r.fulfill(body='import matplotlib\nprint(1)\n', headers={'Content-Type': 'text/plain', 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
        if '/contents/files/' in u and m in ('GET', 'DELETE', 'OPTIONS'):
            if m == 'DELETE': g['deleted'].append(u)
            if m == 'OPTIONS': return await r.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Access-Control-Allow-Methods': 'GET, PUT, DELETE, OPTIONS'})
            return await r.fulfill(headers=H, body=json.dumps({'sha': 'deadbeef', 'content': {'sha': 'x'}}))
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': h})
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    return g, ctx, p

STORED = 'new Promise(r => setTimeout(r, 400)).then(() => '   # the page stores its own copy 300 ms after a change
def saved(g): return json.loads(g['file'])
async def synced(p, g, ms=10000):   # the saved board, once it has all the page has: on a busy computer a save can take longer than the wait before this
    def same(a, b): return {k: v for k, v in a.items() if k not in ('rev', 'v', 'sync')} == {k: v for k, v in b.items() if k not in ('rev', 'v', 'sync')}
    for _ in range(ms // 200):
        here = await p.evaluate("new Promise(r => setTimeout(() => r(localStorage.getItem('kepler:v1')), 50))")   # after the page's own overdue timers
        if here and same(json.loads(here), saved(g)): break
        await p.wait_for_timeout(200)
    return saved(g)

async def select_text(p, needle):
    await p.evaluate("""n => { const root = document.querySelector('#th-page .th-blocks'); const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      let t; while ((t = w.nextNode())) { const k = t.nodeValue.indexOf(n); if (k >= 0) { const r = document.createRange(); r.setStart(t, k); r.setEnd(t, k + n.length);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r); return; } } throw new Error('text not found'); }""", needle)
    await p.wait_for_timeout(250)

async def comments(browser, w):
    g, ctx, p = await setup(browser, w, 900 if w > 500 else 800)
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); }"""); await p.wait_for_timeout(300)
    await p.evaluate("""() => { document.querySelector('[data-act="th-open"][data-id="pg1"]').click(); }"""); await p.wait_for_timeout(600)
    await select_text(p, 'why sleep matters')
    await p.click('#th-pen [data-pen="comment"]'); await p.wait_for_timeout(300)
    check('w%d comment draft opens with the text marked' % w, await p.locator('#th-cmt-new').count() and await p.locator('mark.th-a-comment[data-aid="draft"]').count())
    await p.fill('#th-cmt-new', 'Say which kind of memory.'); await p.press('#th-cmt-new', 'Control+Enter'); await p.wait_for_timeout(3500)
    a = [x for x in (await synced(p, g))['thesis']['pages'][0]['ann'] if x['kind'] == 'comment']
    check('w%d comment saved to GitHub with its text and anchor' % w, len(a) == 1 and a[0]['c'][0]['text'] == 'Say which kind of memory.' and a[0]['q'] == 'why sleep matters', a[:1])
    cid = a[0]['id'] if a else ''
    if w > 1200:   # wide (15 Dec): the text keeps its width; a bubble waits beside its text and the open card floats over the text
        POS = """cid => { const m = document.querySelector('mark.th-a-comment[data-aid="' + cid + '"]'), c = document.querySelector('.th-cmt[data-cid="' + cid + '"]'), pg = document.querySelector('#th-page');
          return [m.getBoundingClientRect().top, c.getBoundingClientRect().top, c.getBoundingClientRect().left, document.querySelector('#th-page .th-blocks').getBoundingClientRect().right, c.getBoundingClientRect().width, getComputedStyle(pg).paddingRight]; }"""
        pos = await p.evaluate(POS, cid)
        check('w%d open card lines up with its text, and the text keeps its width' % w, abs(pos[0] - pos[1]) < 24 and pos[4] > 200 and pos[5] == '34px', pos)
        await p.click('#th-page .th-blocks p >> nth=1'); await p.wait_for_timeout(250)
        pos = await p.evaluate(POS, cid)
        check('w%d a click elsewhere leaves a bubble beside its text, right of the page text' % w, abs(pos[0] - pos[1]) < 24 and pos[2] >= pos[3] and pos[4] < 40, pos)
        await p.click('.th-cmt[data-cid="%s"]' % cid); await p.wait_for_timeout(200)
        check('w%d the bubble opens its card' % w, await p.locator('.th-cmt.is-on[data-cid="%s"] .th-cmt-t' % cid).count() and await p.locator('.th-cmt[data-cid="%s"] .th-cmt-t >> nth=0' % cid).is_visible())
        await p.evaluate("document.activeElement && document.activeElement.blur()"); await p.keyboard.press('Escape'); await p.wait_for_timeout(200)
        check('w%d Esc puts the open card away' % w, not await p.locator('.th-cmt.is-on[data-cid="%s"]' % cid).count())
        await p.click('.th-cmt[data-cid="%s"]' % cid); await p.wait_for_timeout(200)
    await p.click('.th-cmt[data-cid="%s"] .th-cmt-t' % cid); await p.wait_for_timeout(200)
    await p.fill('.th-cmt[data-cid="%s"] .th-cmt-reply textarea' % cid, 'Long-term, not working memory.'); await p.click('.th-cmt[data-cid="%s"] .th-cmt-reply button[type=submit]' % cid); await p.wait_for_timeout(3500)
    a = [x for x in (await synced(p, g))['thesis']['pages'][0]['ann'] if x['kind'] == 'comment']
    check('w%d reply saved' % w, a and len(a[0]['c']) == 2)
    await p.click('.th-cmt[data-cid="%s"] .th-cmt-t >> nth=0' % cid); await p.wait_for_timeout(150)
    await p.click('.th-cmt[data-cid="%s"] [data-act="th-cmt-edit"][data-mi="0"]' % cid); await p.wait_for_timeout(200)
    await p.fill('#th-cmt-ed', 'Say which kind of memory you mean.'); await p.press('#th-cmt-ed', 'Control+Enter'); await p.wait_for_timeout(3500)
    a = [x for x in (await synced(p, g))['thesis']['pages'][0]['ann'] if x['kind'] == 'comment']
    check('w%d edit saved, with no "edited" tag shown' % w, a and a[0]['c'][0]['text'].endswith('you mean.') and a[0]['c'][0]['ed'] > 0 and 'edited' not in await p.locator('.th-cmt[data-cid="%s"]' % cid).inner_text())
    b = await p.locator('.th-cmt[data-cid="%s"] button' % cid).all_text_contents()
    check('w%d a card has Edit, Delete and Reply, nothing that looks like closing it' % w, set(b) == {'Edit', 'Delete', 'Reply'}, b)
    await p.click('.th-cmt[data-cid="%s"] .th-cmt-t >> nth=0' % cid); await p.wait_for_timeout(150)
    await p.click('.th-cmt[data-cid="%s"] [data-act="th-cmt-del"][data-mi="1"]' % cid); await p.wait_for_timeout(3500)
    a = [x for x in (await synced(p, g))['thesis']['pages'][0]['ann'] if x['kind'] == 'comment']
    check('w%d deleting a reply keeps the thread' % w, a and len(a[0]['c']) == 1)
    # Ctrl+Alt+M on a second selection
    await select_text(p, 'small teams share work')
    await p.keyboard.press('Control+Alt+KeyM'); await p.wait_for_timeout(300)
    check('w%d Ctrl+Alt+M starts a comment' % w, await p.locator('#th-cmt-new').count())
    await p.press('#th-cmt-new', 'Escape'); await p.wait_for_timeout(200)
    check('w%d Esc cancels the draft' % w, not await p.locator('#th-cmt-new').count())
    # delete the whole thread (on wide screens the card waits as a bubble: its corner opens it)
    await p.click('.th-cmt[data-cid="%s"]' % cid, position={'x': 6, 'y': 6}); await p.wait_for_timeout(150)
    await p.click('.th-cmt[data-cid="%s"] [data-act="th-cmt-del"][data-mi="0"]' % cid); await p.wait_for_timeout(300)
    await p.click('#modal .btn.danger'); await p.wait_for_timeout(3500)
    a = [x for x in (await synced(p, g))['thesis']['pages'][0]['ann'] if x['kind'] == 'comment']
    check('w%d deleting the comment removes the thread' % w, not a)
    o = saved(g); o['rev'] += 1   # one that an older Polaris put away as resolved (until 30 Dec)
    o['thesis']['pages'][0]['ann'] = [{'id': 'old1', 'kind': 'comment', 'q': 'small teams share work', 'pre': '', 'suf': '', 'c': [{'id': 'm1', 'text': 'Put away earlier', 'at': 1, 'ed': 0}], 'res': 5, 'u': 5}]
    g['store'](json.dumps(o).encode()); await p.reload(); await p.wait_for_timeout(1800)
    check('w%d a comment an older Polaris had put away is back' % w, await p.locator('.th-cmt[data-cid="old1"]').count() and await p.locator('mark.th-a-comment[data-aid="old1"]').count())
    check('w%d no page errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

async def keys(browser):
    g, ctx, p = await setup(browser)
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    await p.keyboard.press('Control+Shift+KeyC'); await p.wait_for_timeout(300)
    check('Ctrl+Shift+C opens Compass', await p.evaluate('location.hash') == '#compass')
    await p.keyboard.press('Control+Shift+KeyN'); await p.wait_for_timeout(400)
    check('Ctrl+Shift+N opens N', await p.evaluate("!document.getElementById('calm').hidden"))
    q = await p.evaluate("[document.getElementById('calm-q').textContent, document.getElementById('calm-by').textContent]"); t = open(APP, encoding='utf-8').read(); m = re.search(r'var CALM_Q = (\[\[.*?\]\]);', t)
    check('N has a line of its own list or the intro’s', tuple(q) in {shown(x) for x in json.loads(m[1]) + intro_lines()}, q)
    await p.evaluate("document.activeElement && document.activeElement.blur(); document.body.focus()")
    await p.keyboard.press('Escape')
    check('Esc leaves N even when focus is outside it', await ns['until'](p, "document.getElementById('calm').hidden"))
    await p.wait_for_timeout(300); await p.click('#sb-n'); full = await ns['until'](p, "!!document.fullscreenElement"); await p.wait_for_timeout(200); await p.evaluate("document.exitFullscreen()")   # what a real browser does with the first Esc: it never tells the page
    check('full screen that ends takes N with it, so one Esc is enough', full and await ns['until'](p, "document.getElementById('calm').hidden"))
    star = "document.body.getAttribute('data-focus') || ''"
    await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(400)
    await p.keyboard.press('Control+Shift+KeyF'); await p.wait_for_timeout(400)
    check('Ctrl+Shift+F turns the star’s focus on', await p.evaluate(star) == 'todo' and await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).focus)") == 'todo')
    await p.keyboard.press('Control+Shift+KeyF'); await p.wait_for_timeout(400)
    check('Ctrl+Shift+F again turns it off', await p.evaluate(star) == '')
    await p.keyboard.press('Meta+Shift+KeyF'); await p.wait_for_timeout(400)
    check('Cmd+Shift+F works too (Mac)', await p.evaluate(star) == 'todo')
    await p.click('#nbar-h'); await p.wait_for_timeout(300); await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    check('Esc with the Note open folds the Note only', await p.evaluate("document.getElementById('nbar-body').hidden") and await p.evaluate(star) == 'todo')
    await p.click('#td-text'); await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    check('Esc in the add bar only steps out of it', await p.evaluate(star) == 'todo' and await p.evaluate("document.activeElement.id") != 'td-text')
    await p.keyboard.press('Escape'); await p.wait_for_timeout(400)
    check('the next Esc ends the star’s focus', await p.evaluate(star) == '' and await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).focus)") == '')
    await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    check('Esc with no focus on changes nothing', await p.evaluate(star) == '' and await p.evaluate('location.hash') == '#todo')
    check('keys: no page errors', not p.errs, p.errs[:2])
    await ctx.close()

async def drag_to(p, src_sel, dst_sel):
    was = None
    for _ in range(40):   # once the page stands still: Later may still be opening or closing
        a = await p.locator(src_sel).bounding_box(); b = await p.locator(dst_sel).bounding_box()
        if a and b and (a, b) == was: break
        was = (a, b); await p.wait_for_timeout(100)
    x0, y0 = a['x'] + a['width'] * 0.5, a['y'] + a['height'] / 2; x1, y1 = b['x'] + b['width'] / 2, b['y'] + min(b['height'] / 2, 20)
    await p.mouse.move(x0, y0); await p.mouse.down()
    for i in range(1, 16): await p.mouse.move(x0 + (x1 - x0) * i / 15, y0 + (y1 - y0) * i / 15); await p.wait_for_timeout(16)
    await p.wait_for_timeout(120); await p.mouse.up(); await p.wait_for_timeout(3500)

async def drags(browser, w):
    g, ctx, p = await setup(browser, w, 900 if w > 500 else 800)
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    await p.click('#lbar-h'); await p.wait_for_timeout(300)   # open Later
    await drag_to(p, '#todo-body li[data-sort-id="q:q1"] .task-title', '#lbar-body')
    b = await synced(p, g)
    check('w%d drag Today -> open Later' % w, [t['title'] for t in b['later']] == ['Someday thing', 'First quick task'] and all(t['id'] != 'q1' for t in b['tasks']), [t['title'] for t in b['later']])
    await drag_to(p, '#later-list li[data-sort-id="l1"] .task-title', '#todo-body .todo-main')
    b = await synced(p, g)
    check('w%d drag Later -> Today' % w, any(t['title'] == 'Someday thing' and t['day'] == TODAY for t in b['tasks']) and all(t['id'] != 'l1' for t in b['later']))
    await p.click('#lbar-h'); await p.wait_for_timeout(300)   # close Later; its button still takes a drop
    await drag_to(p, '#todo-body li[data-sort-id="q:q2"] .task-title', '#lbar-h')
    b = await synced(p, g)
    check('w%d drag Today -> Later button (closed)' % w, any(t['title'] == 'Second quick task' for t in b['later']))
    check('w%d drags: no page errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

async def python_sealed(browser):
    g, ctx, p = await setup(browser)
    async def go():
        await p.goto(SITE + '#research'); await p.reload(); await p.wait_for_timeout(1800)
        await p.click('#btn-more'); await p.wait_for_timeout(150); await p.click('#mm-sims'); await p.wait_for_timeout(600)
        btn = p.locator('[data-act="th-run"][data-id="s1"]').first
        if not await btn.count():
            await p.evaluate("""() => { const c = document.querySelector('[data-id="s1"]'); if (c) c.click(); }"""); await p.wait_for_timeout(400)
        await p.locator('[data-act="th-run"][data-id="s1"]').first.click()
        await ns['until'](p, "/origin=|Couldn’t get Python/.test((document.querySelector('.th-run') || document.body).innerText)", 20000); await p.wait_for_timeout(600)
        return await p.evaluate("(document.querySelector('.th-run') || document.body).innerText")
    out = await go()
    check('Python’s files are checked before they run: a changed one is refused', g.get('py') and 'Couldn’t get Python' in out and 'origin=' not in out, [g.get('py'), out[:200]])
    html, h = open(APP, encoding='utf-8').read(), base64.b64encode(hashlib.sha384(FAKE_PY.encode()).digest()).decode()   # from here on, the stand-in is the file it expects
    g['html'] = re.sub(r"('pyodide(?:\.asm)?\.mjs': ')[^']+", lambda m: m.group(1) + h, html)
    out = await go()
    imgs = await p.evaluate("Array.from(document.querySelectorAll('[id^=th-run-] img')).map(i => i.getAttribute('src').slice(0, 40))")
    pwned = await p.evaluate('!!window.__pwned')
    m = re.search(r'origin=(\S+) caches=(\S+) idb=(\S+)', out)
    check('python runs in a sealed origin', m and m.group(1) == 'null' and m.group(2) == 'blocked', m.groups() if m else out[:200])
    check('a fake plot with HTML is dropped, the real one shows', imgs == ['data:image/png;base64,iVBORw0KGgo='] and not pwned, imgs)
    check('python: no page errors', not p.errs, p.errs[:2])
    await ctx.close()

# Who Polaris may talk to, and nobody else (29 Dec, the owner: nothing may leak, and nothing may spend on an AI service).
TALKS = {'api.github.com', 'api.crossref.org', 'api.datacite.org', 'cdn.jsdelivr.net', 'fonts.googleapis.com', 'fonts.gstatic.com', 'open.spotify.com'}
NAMED = {'github.com', 'docs.google.com', 'doi.org', 'arxiv.org', 'www.w3.org'}   # only links you click, an example in a box, and the name of a format
WAYS = '''async hosts => {   // every way a page has to reach another computer
  const no = [], kind = { 'frame-src': 'frame', 'object-src': 'object', 'form-action': 'form' };   // for these the browser names only the host
  document.addEventListener('securitypolicyviolation', e => no.push((kind[e.effectiveDirective] || (/v1.(\\w+)/.exec(e.blockedURI) || [])[1]) + ' ' + e.blockedURI.split('/')[2]));
  const put = (tag, o) => { const x = document.createElement(tag); for (const k in o) k in x ? x[k] = o[k] : x.setAttribute(k, o[k]); document.body.appendChild(x); return x; }, tried = {};
  const go = (n, f) => { tried[n] = (tried[n] || 0) + 1; try { const r = f(); if (r && r.catch) r.catch(() => 0); } catch (e) {} };
  for (const h of hosts) { const u = 'https://' + h + '/v1/';
    go('fetch', () => fetch(u + 'fetch', { method: 'POST', mode: 'no-cors', body: 'words' })); go('beacon', () => navigator.sendBeacon(u + 'beacon', 'words'));
    go('xhr', () => { const x = new XMLHttpRequest(); x.open('POST', u + 'xhr'); x.send('words'); }); go('events', () => new EventSource(u + 'events')); go('socket', () => new WebSocket('wss://' + h + '/v1/socket'));
    go('img', () => put('img', { src: u + 'img?words' })); go('script', () => put('script', { src: u + 'script.js' })); go('import', () => import(u + 'import.js')); go('css', () => put('link', { rel: 'stylesheet', href: u + 'css.css' }));
    go('frame', () => put('iframe', { src: u + 'frame' })); go('video', () => put('video', { src: u + 'video.mp4', preload: 'auto' })); go('object', () => put('object', { data: u + 'object' }));
    go('background', () => put('p', { textContent: '.', style: 'background:url(' + u + 'background)' })); go('font', () => new FontFace('x' + h, 'url(' + u + 'font.woff2)').load());
    go('form', () => { const f = put('form', { action: u + 'form', method: 'post' }); f.submit(); });
    go('worker', () => new Worker(URL.createObjectURL(new Blob(['fetch("' + u + 'worker").catch(() => 0)'], { type: 'text/javascript' }))));
    await new Promise(r => setTimeout(r, 60)); }   // one form at a time
  put('base', { href: 'https://' + hosts[0] + '/' }); await new Promise(r => setTimeout(r, 1500));
  return { tried: Object.keys(tried), no, base: document.baseURI };
}'''
SPY = '''<!doctype html><p id="r">-</p><script>
Promise.all(['api.openai.com','api.anthropic.com','example.org'].map(h => fetch('https://' + h + '/v1/sim', { mode: 'no-cors' }).then(() => 'left', () => 'stopped'))).then(r => { document.getElementById('r').textContent = r.join(' '); });
</script>'''
async def network_lock(browser):
    b = board(); b['thesis']['pages'].append({'id': 'pgl', 'title': 'A spy', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 6, 'updated': 6, 'parked': None, 'card': None, 'ann': [], 'files': [{'f': 'files/2026-12/spy.html', 'n': 'spy.html', 's': 9, 't': 'text/html', 'sha': 'a'}],
        'blocks': [{'role': 'note', 'text': 'Math $a^2$ and a sim.\n\n![A sim](spy.html)'}]})
    g, route0 = ns['fake_github'](b); left = []
    async def route(r):
        u = r.request.url; host = u.split('/')[2]; left.append(host)
        if '/contents/files/' in u: return await r.fulfill(body=SPY, headers={'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*', 'Content-Type': 'text/plain'})
        return await route0(r) if host in ('api.github.com', 'example.github.io') else await r.fulfill(body='{}', headers=H)
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900}); await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1500)
    await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); }"""); await p.wait_for_timeout(300)
    await p.click('[data-act="th-open"][data-id="pgl"]'); await p.wait_for_selector('iframe.md-sim'); await p.wait_for_timeout(900)
    sim = await (await p.query_selector('iframe.md-sim')).content_frame(); said = await sim.evaluate("document.getElementById('r').textContent"); await sim.evaluate("setTimeout(() => { location.href = 'https://example.org/v1/sim?words'; }, 0)")
    check('a sim can’t call out, or carry anything away by going elsewhere', said == 'stopped stopped stopped', said)
    ok = await p.evaluate("Promise.all(['https://api.github.com/repos/me/x', 'https://api.crossref.org/works/10.1000/x', 'https://api.datacite.org/dois/10.1000/x', 'https://cdn.jsdelivr.net/npm/x'].map(u => fetch(u).then(() => 1, () => 0)))")
    check('the four it needs still answer', ok == [1, 1, 1, 1], ok)
    bare = await p.evaluate("[...document.querySelectorAll('script[src], link[rel=stylesheet][href]')].filter(x => !x.integrity).map(x => new URL(x.src || x.href).host)")
    check('what comes from the CDN carries a hash', 'cdn.jsdelivr.net' in left and set(bare) == {'fonts.googleapis.com'}, bare)
    try: r = await p.evaluate(WAYS, ['api.openai.com', 'api.anthropic.com', 'example.org'])
    except Exception as e: r = {'tried': [], 'no': ['the page left: ' + str(e)[:90]], 'base': ''}
    miss = [n + ' ' + h for n in r['tried'] for h in ('api.openai.com', 'api.anthropic.com', 'example.org') if n != 'worker' and n + ' ' + h not in r['no']]
    check('Polaris can’t reach OpenAI, Anthropic or any other host, in any of %d ways' % len(r['tried']), len(r['tried']) == 16 and not miss, [miss, r['no'][:4]])
    check('… nor send a page’s own links elsewhere', r['base'].startswith(SITE), r['base'])
    check('nothing went anywhere else', not set(left) - TALKS - {'example.github.io'}, sorted(set(left) - TALKS))
    check('network lock: no page errors', not p.errs, p.errs[:2])
    # and what the files say, for a change that no page here would show
    here, named = os.path.dirname(os.path.abspath(APP)), {}
    for f in [APP] + [os.path.join(here, f) for f in os.listdir(here) if re.search(r'\.(js|webmanifest|css|html)$', f)]:
        for h in re.findall(r'(?:https?|wss?):\\?/\\?/([a-z0-9][a-z0-9.-]*\.[a-z]{2,})', open(f, encoding='utf-8').read(), re.I): named.setdefault(h.lower(), os.path.basename(f))
    check('the code names no other host', not set(named) - TALKS - NAMED, {h: f for h, f in named.items() if h not in TALKS | NAMED})
    html = open(APP, encoding='utf-8').read(); csp = re.findall(r'<meta http-equiv="Content-Security-Policy" content="([^"]+)">', html[:html.index('<link')]); rule = {x.split()[0]: x.split()[1:] for x in (csp or ['none'])[0].split(';')}
    check('the lock is there, once, above everything that loads', len(csp) == 1 and rule.get('default-src') == ["'none'"] and all(rule.get(k) == ["'none'"] for k in ('base-uri', 'object-src', 'form-action')), csp)
    check('it opens four addresses for the app, and no more', rule.get('connect-src') == ["'self'", 'blob:', 'data:', 'https://api.github.com', 'https://api.crossref.org', 'https://api.datacite.org', 'https://cdn.jsdelivr.net'], rule.get('connect-src'))
    other = {re.sub(r'^https://([^/]+).*$', r'\1', x) for v in rule.values() for x in v if '/' in x}
    check('no wildcard, no eval, and nobody unlisted', other <= TALKS and '*' not in (csp or ['*'])[0] and "'unsafe-eval'" not in (csp or [''])[0], other - TALKS)
    await ctx.close()

async def kinds_and_delete(browser):
    g, ctx, p = await setup(browser)
    await p.goto(SITE + '#library'); await p.wait_for_timeout(1800)
    cells = await p.eval_on_selector_all('td.c-meta[data-label="Area"]', 'els => els.map(e => e.textContent)')
    check('Library shows each project kind', cells and all(c == 'Class' for c in cells), cells)
    await p.click('[data-act="delete-project"][data-pid="prj2"]'); await p.wait_for_timeout(300)
    await p.click('#modal .btn.danger'); await p.wait_for_timeout(4000)
    b = (await synced(p, g))
    check('deleting from the Library removes the project, its note and the note file',
          all(x['id'] != 'prj2' for x in b['projects']) and all(pg['id'] != 'pg2' for pg in b['thesis']['pages']) and any('abc123-n.pdf' in u for u in g['deleted']), g['deleted'])
    check('library: no page errors', not p.errs, p.errs[:2])
    await ctx.close()

async def small_faults(browser):   # five faults found by clicking through everything (23 Dec)
    g, ctx, p = await setup(browser)
    await p.goto(SITE + '#timeline'); await p.wait_for_timeout(1500)
    await p.click('#btn-new-project'); await p.fill('#pj-name', 'Brand new'); await p.click('#modal button[type=submit]'); await p.wait_for_timeout(500)
    check('Create project opens its page', await p.evaluate('location.hash') == '#project' and 'Brand new' in await p.locator('.pj-head').inner_text())
    await p.click('#btn-new-project'); await p.wait_for_timeout(200); await p.keyboard.press('Control+Shift+KeyC'); await p.wait_for_timeout(500)
    check('Ctrl+Shift+C opens Compass from an open window too', await p.evaluate('location.hash') == '#compass')
    await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(300)
    day = datetime.date.today() + datetime.timedelta(days=40)
    await p.fill('#td-text', 'Send the form due %d/%d/%d' % (day.month, day.day, day.year)); await p.press('#td-text', 'Enter')
    await p.click('[data-act="td-quick"][data-tid="q1"]'); await p.fill('#qt-time', '10:00'); await p.select_option('#qt-project', 'prj1'); await p.click('#modal button[type=submit]'); await p.wait_for_timeout(200)
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(400)
    async def to_note(t):   # a new note with this text, then its menu's "to the To-do note"
        await p.locator('[data-act="th-note"]:visible').first.click(); await p.wait_for_timeout(200); await p.keyboard.type('Moved'); await p.keyboard.press('Enter'); await p.evaluate("t => document.execCommand('insertText', false, t)", t)
        await p.evaluate("document.activeElement.blur()"); await p.wait_for_timeout(300); await p.evaluate("document.querySelector('[data-act=\"th-to-note\"]').click()"); await p.wait_for_timeout(200)
        yes = p.locator('#modal [data-act="yes"]')
        if await yes.count(): await yes.click(); await p.wait_for_timeout(200)
    await to_note('long ' * 4200); await to_note('short one')
    await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(3500); b = (await synced(p, g))
    check('"due 1/5" leaves the task its own words', any(t['title'] == 'Send the form' and t['day'] == day.isoformat() for t in b['tasks']), [t['title'] for t in b['tasks']])
    m = [x for q in b['projects'] if q['id'] == 'prj1' for x in q['milestones']]
    check('a quick task moved to a project is a whole task there', len(m) == 1 and m[0].get('status') == 'todo' and m[0].get('at', 0) > 0, m)
    left = [x for x in b['thesis']['pages'] if x['title'] == 'Moved']
    check('a page too long for the To-do note stays; a short one moves', len(left) == 1 and len(left[0]['blocks'][0]['text']) > 20000 and b['note'].endswith('short one'), [len(left), b['note'][-40:]])
    check('small faults: no page errors', not p.errs, p.errs[:2])
    await ctx.close()

async def highlights(browser):   # highlights that overlap, sit inside each other and run over bold words and list items: each marks exactly its own words (24 Dec)
    b = board(); pg = b['thesis']['pages'][0]; pg['blocks'] = [{'role': 'note', 'text': 'The wheel stores **momentum** while the gyro measures.\n\n- the rate of turn\n- and the filter keeps both'}]
    Q = {'a1': ('fade', 'wheel stores momentum while'), 'a2': ('yellow', 'momentum'), 'a3': ('red', 'stores mom'), 'a4': ('strike', 'entum while the gyro'), 'a5': ('tred', 'of turnand the'), 'a6': ('done', 'gyro measures'), 'a7': ('tyellow', 'while the gyro meas')}
    pg['ann'] = [{'id': k, 'kind': d, 'q': q, 'pre': '', 'suf': '', 'u': 1} for k, (d, q) in Q.items()]
    g, ctx, p = await setup(browser); g['store'](json.dumps(b).encode())
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    got = await p.evaluate("""() => { const o = {}; document.querySelectorAll('#th-page mark[data-aid]').forEach(m => { const k = m.dataset.aid; o[k] = (o[k] || '') + m.textContent.replace(/\\s/g, ''); }); return o; }""")   # a space left alone between two marks stays unmarked
    check('overlapping highlights each mark their own words', got == {k: q.replace(' ', '') for k, (d, q) in Q.items()}, got)
    check('highlights: no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def procurement(browser, w):   # 27 Dec: a note titled Procurement has its own entry in Research and sits in no stage; any other name puts it back
    b = board(); pg = b['thesis']['pages'][0]; b['thesis']['pages'].append(dict(pg, id='pg9', title='Procurement', created=9, updated=9))
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode())
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    pins = await p.evaluate("[...document.querySelectorAll('#th-list .th-pins > .th-pin .th-iname')].map(x => x.textContent)")
    check('w%d procurement: its own entry, last of the big ones' % w, pins[-1:] == ['Procurement'], pins)
    await p.evaluate("() => { const s = document.querySelector('[data-act=\"th-sec\"][data-sec=\"lit\"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); }"); await p.wait_for_timeout(300)
    rows = await p.evaluate("[...document.querySelectorAll('#th-list .th-sec .th-iname')].map(x => x.textContent)")
    check('w%d procurement: not listed under a stage' % w, 'Essay draft' in rows and 'Procurement' not in rows, rows)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"pg9\"]').click()"); await p.wait_for_timeout(500)
    check('w%d procurement: opens with no stage in its header' % w, await p.locator('#th-page .th-edtitle').inner_text() == 'Procurement' and not await p.locator('#th-psec').count())
    check('w%d procurement: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

async def notebook_pin(browser, w):   # 31 Dec: a Research note pinned from its ⋯ menu stands with Path and Important and leaves its stage's list; at most eight (2 Jan; three, then seven before); a parked one loses its pin
    b = board(); pg = b['thesis']['pages'][0]
    for i, name in enumerate(['Second note', 'Third note', 'Fourth note', 'Set aside']):
        b['thesis']['pages'].append(dict(pg, id='pn%d' % i, title=name, created=10 + i, updated=907200000 if name == 'Fourth note' else 10 + i, pin=i < 2 or name == 'Set aside', parked='2026-12-01' if name == 'Set aside' else None))
    for i in range(5):   # five more pinned ones, older than the rest, so that the next pin is the eighth
        b['thesis']['pages'].append(dict(pg, id='pk%d' % i, title='Kept %d' % (i + 1), created=0.15 * (i + 1), updated=1, pin=True, parked=None, **({'ord': 0} if i == 4 else {})))
    b['thesis']['pages'].append(dict(pg, id='mom', title='Mother document · all of it', created=3, updated=3, blocks=[{'role': 'note', 'text': '# All of it\n\n' + 'A long line of the plan. ' * 7600}]))
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode()); n = 'w%d pin: ' % w
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    pins = "[...document.querySelectorAll('#th-list .th-pins > .th-pin .th-iname')].map(x => x.textContent)"
    rows = """(() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); return [...document.querySelectorAll('#th-list .th-sec:not(.th-park) .th-iname')].map(x => x.textContent); })()"""
    a = await p.evaluate(pins); r = await p.evaluate(rows)
    check(n + 'pinned notes stand under the big entries, a parked one does not', a[-2:] == ['Second note', 'Third note'] and 'Set aside' not in a, a)
    check(n + 'a pinned note with a place of its own stands before the others', [x for x in a if x.startswith('Kept')] == ['Kept 5', 'Kept 1', 'Kept 2', 'Kept 3', 'Kept 4'], a)
    faint = await p.evaluate("[...document.querySelectorAll('#th-list .th-pins-q .th-iname')].map(x => x.textContent)")
    check(n + 'a note titled Mother document is a faint row under the pins, and only there (2 Jan)', 'Mother document · all of it' in faint and 'Mother document · all of it' not in a + r, [faint, r])
    check(n + 'and are not listed a second time', 'Essay draft' in r and 'Fourth note' in r and 'Second note' not in r, r)
    async def menu(pid, label):
        if w < 500 and await p.locator('#th-back').count() and await p.locator('#th-back').is_visible(): await p.click('#th-back'); await p.wait_for_timeout(300)
        await p.evaluate(rows); await p.wait_for_timeout(200)
        await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"%s\"]').click()" % pid); await p.wait_for_timeout(500)
        got = await p.evaluate("(document.querySelector('#th-page [data-act=\"th-nb-pin\"]') || {}).textContent")
        if got == label: await p.evaluate("document.querySelector('#th-page [data-act=\"th-nb-pin\"]').click()"); await p.wait_for_timeout(500)
        return got
    got = await menu('pg1', 'Pin to the top'); a = await p.evaluate(pins)
    check(n + 'Pin to the top, from the page\u2019s menu', got == 'Pin to the top' and a[-3:] == ['Essay draft', 'Second note', 'Third note'], [got, a])
    got = await menu('pn2', 'Pin to the top'); a = await p.evaluate(pins)
    check(n + 'a ninth is turned down', got == 'Pin to the top' and 'Fourth note' not in a and len(a) >= 8 and 'Eight notes are already pinned' in await p.evaluate("(document.querySelector('#th-toast') || {}).textContent || ''"), [got, a])
    head = (await p.locator('#th-page').inner_text()).upper().replace('\xa0', ' ')   # made on 1 January, changed on the 11th
    check(n + 'above its title a note shows the day it last changed, not the day it was made (2 Jan)', 'JAN 11' in head[:60], head[:60])
    got = await menu('pn0', 'Unpin'); a = await p.evaluate(pins); r = await p.evaluate(rows)
    check(n + 'Unpin puts it back in its stage', got == 'Unpin' and 'Second note' not in a and 'Second note' in r, [got, a, r])
    await p.wait_for_timeout(2500); kept = {x['id']: x.get('pin') for x in saved(g)['thesis']['pages']}
    check(n + 'the board keeps the pins, and none on the parked note', kept.get('pg1') is True and kept.get('pn1') is True and not kept.get('pn0') and not kept.get('pn3'), kept)
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def hide_steps(browser, w):   # 31 Dec: a finished step hides under its task with the eye at its right; the other finished ones stay; it is saved, opens with a tap, comes back into view, and an unticked one is no longer hidden
    b = board(); st = lambda i, title, done, **k: dict({'id': i, 'title': title, 'parent': 't1', 'status': 'done' if done else 'todo', 'done': done, 'doneOn': TODAY if done else None, 'doneAt': 1 if done else 0}, **k)
    b['projects'][0]['milestones'] = [{'id': 't1', 'title': 'Sample essay', 'status': 'doing', 'done': False}, st('s1', 'Reader two', False, fold=True), st('s2', 'Reader one', True), st('s3', 'Cut the words', True), st('s4', 'Build the draft', True)]
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode()); n = 'w%d hide steps: ' % w
    await ctx.add_init_script("localStorage.setItem('polaris:pj', 'prj1')")
    see = lambda: p.evaluate("[...document.querySelectorAll('#th-page .task.step .task-title')].filter(e => e.offsetParent).map(e => e.textContent)")
    async def tap(act, mid): await p.locator('#th-page [data-act="%s"][data-mid="%s"]' % (act, mid)).click(); await p.wait_for_timeout(200)
    async def show():
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800); await p.evaluate("location.hash = '#project'"); await p.wait_for_timeout(600)
        if not await p.locator('#th-page .pj-card').is_visible(): await p.evaluate("[...document.querySelectorAll('#th-list .th-item')].filter(x => /Tasks/.test(x.textContent))[0].click()"); await p.wait_for_timeout(400)   # a phone may open on the list
    await show(); a = await see()
    check(n + 'nothing hidden at first, open ones never', a == ['Reader two', 'Reader one', 'Cut the words', 'Build the draft'] and not await p.locator('.pj-hid').count() and not await p.locator('[data-act="step-fold"][data-mid="s1"]').count(), a)
    await tap('step-fold', 's3'); await tap('step-fold', 's4'); a = await see(); t = await p.inner_text('.pj-hid')
    check(n + 'the two hide, the finished reader stays', a == ['Reader two', 'Reader one'] and t.strip() == '2 hidden', (a, t))
    f = [m['id'] for m in (await synced(p, g))['projects'][0]['milestones'] if m.get('fold')]
    check(n + 'saved on the board', f == ['s3', 's4'], f)
    await p.reload(); await p.wait_for_timeout(300); await show(); a = await see(); check(n + 'still hidden after a reload', a == ['Reader two', 'Reader one'], a)
    await tap('pj-hid', 't1'); a = await see(); check(n + 'a tap opens the fold', a == ['Reader two', 'Reader one', 'Cut the words', 'Build the draft'], a)
    await tap('step-fold', 's3'); await tap('task-toggle', 's4'); await tap('task-toggle', 's4'); a = await see()
    check(n + 'kept in view again, and unticking forgets the hiding', len(a) == 4 and not await p.locator('.pj-hid').count(), a)
    check(n + 'fits the width', await p.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def pin_order(browser, w):   # 31 Dec: a pinned note with check boxes is a to-do: it leads, then Path, under "Do first"; the rest stands under "Look up". Without one the list has no labels
    b = board(); pg = b['thesis']['pages'][0]
    b['thesis']['pages'].append(dict(pg, id='pl', title='A map', created=6, updated=6, pin=True))
    b['thesis']['pages'].append(dict(pg, id='pw', title='Path', created=7, updated=7, blocks=[{'role': 'note', 'text': '# Path\nGo.\n\n## Part one | Mon\n1. [ ] Read the first thing\n2. [ ] Write a line\n'}]))
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode()); n = 'w%d pin order: ' % w
    seq = "[...document.querySelectorAll('#th-list .th-pins > .th-pins-l, #th-list .th-pins > .th-pin .th-iname')].map(x => x.textContent)"
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800); a = await p.evaluate(seq)
    check(n + 'no to-do note pinned: no labels, the list as it was', a == ['Path', 'Important', 'Reading cards', 'A map'], a)
    b['thesis']['pages'].append(dict(pg, id='pd', title='This week', created=5, updated=5, pin=True, blocks=[{'role': 'note', 'text': 'Plan:\n\n- [ ] One thing\n- [x] Another'}]))
    b['rev'] += 1; g['store'](json.dumps(b).encode()); await p.reload(); await p.wait_for_timeout(1800); a = await p.evaluate(seq)
    check(n + 'a pinned note with check boxes leads, then Path; the rest is to look up', a == ['Do first', 'This week', 'Path', 'Look up', 'Important', 'Reading cards', 'A map'], a)
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def note_boxes(browser, w):   # 27 Dec: a check box in a note ticks and clears with a tap; the words, links and other boxes around it stay as they were
    b = board(); pg = b['thesis']['pages'][0]
    text = 'What to pack:\n\n- [ ] 2 × [Blue pens](https://example.com/p/1) · with **caps**\n- [x] One notebook\n- [ ] A ruler\n\n**Later:** nothing.'
    pg['blocks'] = [{'role': 'note', 'text': text}]
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode())
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); }"""); await p.wait_for_timeout(300)
    await p.evaluate("""() => { document.querySelector('[data-act="th-open"][data-id="pg1"]').click(); }"""); await p.wait_for_timeout(600)
    bx = p.locator('#th-page [data-ed="b"] .md-box')
    check('%d: a note shows its check boxes' % w, await bx.all_inner_texts() == ['☐', '☑', '☐'], await bx.all_inner_texts())
    st = await p.evaluate("""() => { const li = [...document.querySelectorAll('#th-page [data-ed="b"] li')].map(l => getComputedStyle(l)); return { lines: li.map(c => c.textDecorationLine), same: li[1].textDecorationColor === getComputedStyle(document.querySelector('#th-page .md-box.is-on')).color }; }""")
    check('%d: a ticked line is struck through, in the green of its box (31 Dec)' % w, st == {'lines': ['none', 'line-through', 'none'], 'same': True}, st)
    await bx.nth(0).click(); await bx.nth(1).click(); await p.wait_for_timeout(300)
    check('%d: a tap ticks or clears a box, and no keyboard opens' % w, await bx.all_inner_texts() == ['☑', '☐', '☐'] and not await p.evaluate('document.activeElement.isContentEditable'), await bx.all_inner_texts())
    await p.wait_for_timeout(3500)
    want = text.replace('[ ] 2', '[x] 2').replace('[x] One', '[ ] One'); got = (await synced(p, g))['thesis']['pages'][0]['blocks'][0]['text']
    check('%d: only the boxes changed in what was saved' % w, got == want, got)
    r = await bx.nth(2).bounding_box(); check('%d: a box is easy to hit' % w, r and r['width'] >= 28 and r['height'] >= 28, r)
    check('%d: note boxes: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

async def note_tables(browser, w):   # 29 Dec: a table in a note fits a phone: words stay whole in a narrow column, long headings wrap
    b = board(); pg = b['thesis']['pages'][0]
    pg['blocks'] = [{'role': 'note', 'text': '| Line | In plain words | A rather long heading here |\n|---|---|---|\n| Table 8 | look at this one first, before the rest of the page | it says in one line what the other pages explain at length |'}]
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode())
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); }"""); await p.wait_for_timeout(300)
    await p.evaluate("""() => { document.querySelector('[data-act="th-open"][data-id="pg1"]').click(); }"""); await p.wait_for_timeout(600)
    r = await p.evaluate("""() => { const b = document.querySelector('#th-page .md-table'), t = document.createTreeWalker(b.querySelector('td'), NodeFilter.SHOW_TEXT).nextNode(), n = document.createRange();
      n.setStart(t, 0); n.setEnd(t, 5); return [n.toString(), n.getClientRects().length, b.scrollWidth - b.clientWidth]; }""")
    check('%d: a table keeps its words whole and fits the note' % w, r[0] == 'Table' and r[1] == 1 and r[2] <= 1, r)
    check('%d: note tables: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

CR = {'10.1000/abc1': {'DOI': '10.1000/abc1', 'type': 'journal-article', 'title': ['Robust <i>H</i><sub>∞</sub> control with μ-analysis and Δv budgets'], 'author': [{'given': 'Ana', 'family': 'Silva'}],
                       'container-title': ['Sample Journal'], 'issued': {'date-parts': [[2021]]}},
      '10.1000/abc2': {'DOI': '10.1000/abc2', 'type': 'journal-article', 'title': ['Attitude control of a rigid body with reaction wheels'], 'author': [{'given': 'Lee', 'family': 'Kim'}],
                       'container-title': ['Sample Journal'], 'issued': {'date-parts': [[2019]]}}}
def lib_board():
    b = board(); th = b['thesis']; th['stage'] = 'lit'
    th['lists']['lit.papers'] = [{'id': 'c1', 'title': 'Sample paper on observability', 'status': 'carded', 'f': {}, 'created': 1, 'links': [], 'focus': 'Range needs relative motion to show up.',
                                  'ref': {'key': 'garcia2020sample', 'type': 'article', 'authors': ['García, José'], 'title': 'Sample paper on observability', 'year': '2020', 'doi': '10.1000/abc0'}},
                                 {'id': 'c2', 'title': 'Attitude control of a rigid body with reaction wheels', 'status': 'toread', 'f': {}, 'created': 2, 'links': []}]
    th['pages'][0]['ann'] = [{'id': 'cm1', 'kind': 'comment', 'q': 'sleep matters', 'pre': 'why ', 'suf': ' for', 'c': [{'id': 'm1', 'text': 'Ask about the tuning step', 'at': 1, 'ed': 0}], 'u': 1}]
    th['marks'] = [{'id': 'mk1', 'page': None, 'text': 'Sensors drift with temperature', 'created': 1}]
    return b

async def library(browser, w):   # search finds cards, comments and Important lines in any word order; papers; dates; .bib; AoE
    g, route0 = ns['fake_github'](lib_board())
    async def route(r):
        u = r.request.url
        if u.startswith('https://api.crossref.org/works?'):
            items = [{**v} for v in CR.values() if 'reaction wheels' in v['title'][0] and 'reaction' in u]
            return await r.fulfill(headers=H, body=json.dumps({'message': {'items': items}}))
        if u.startswith('https://api.crossref.org/works/'):
            m = CR.get(u.split('/works/')[1].replace('%2F', '/').lower())
            return await r.fulfill(status=200 if m else 404, headers=H, body=json.dumps({'message': m} if m else {}))
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    async def chip(t):
        await p.fill('#td-text', t); await p.wait_for_timeout(60)
        return await p.evaluate("(() => { const c = document.getElementById('td-when'); return c && !c.hidden ? c.textContent : ''; })()")
    check('w%d "due 12/15" is read, "kp 3/8" and "with the sat" are not' % w, '15' in await chip('Submit the report due 12/15') and not await chip('tune gains kp 3/8, kd 5/16') and not await chip('Downlink test with the sat') and not await chip('Run it on SAT'))
    check('w%d "15.12.2026" is day first' % w, 'Dec' in await chip('Hand in 15.12.2026')); await p.fill('#td-text', '')
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(500)
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    for q, want in (('garcia', 'c1'), ('relative motion', 'c1'), ('tuning', 'pg1'), ('matters sleep', 'pg1'), ('temperature', 'th:important')):
        await p.fill('#th-q', q); await p.wait_for_timeout(150)
        ids = await p.evaluate("Array.from(document.querySelectorAll('#th-list .th-item:not(.th-pin)')).map(e => e.dataset.id)")
        check('w%d search %r finds %s' % (w, q, want), want in ids, ids)
    await p.fill('#th-q', '')
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    async def add(t):
        await p.evaluate("(t) => { const i = document.querySelector('form[data-form=\"th-card-add\"] input'); i.value = t; i.closest('form').requestSubmit(); }", t); await p.wait_for_timeout(900)
        return saved(g)['thesis']['lists']['lit.papers'] if False else await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.lists['lit.papers'])")
    c = await add('https://ieeexplore.ieee.org/document/1234567')
    check('w%d a link without a DOI keeps the link and a readable title' % w, c[-1]['links'] and c[-1]['links'][0]['u'].endswith('/1234567') and not c[-1]['title'].startswith('http'), c[-1])
    n = len(c); c = await add('https://doi.org/10.1000/ABC0')
    check('w%d the same DOI again makes no second card' % w, len(c) == n)
    c = await add('10.1000/abc1'); await p.wait_for_timeout(500)
    await p.evaluate("(() => { const b = document.querySelector('[data-act=\"th-card-toggle\"][data-id=\"c2\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("document.querySelector('[data-act=\"th-card-more\"][data-id=\"c2\"]').click()"); await p.wait_for_timeout(200)   # Details (25 Dec)
    await p.evaluate("document.querySelector('form[data-form=\"th-ref-look\"][data-id=\"c2\"]').requestSubmit()"); await p.wait_for_timeout(900)
    await p.evaluate("(() => { const b = document.querySelector('[data-act=\"th-ref-use\"][data-id=\"c2\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(600)
    c = await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.lists['lit.papers'])")
    check('w%d Find by title fills a card after you confirm' % w, [x for x in c if x['id'] == 'c2'][0].get('ref', {}).get('doi') == '10.1000/abc2')
    if w > 500:
        async with p.expect_download() as dl: await p.evaluate("document.querySelector('[data-act=\"th-bib\"]').click()")
        bib = open(await (await dl.value).path(), encoding='utf-8').read()
        check('.bib writes symbols as LaTeX', '{$\\infty$}' in bib and '{$\\mu$}' in bib and '∞' not in bib and 'μ' not in bib, bib[:300])
        await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(300); await p.click('#btn-new-project'); await p.wait_for_timeout(400)
        check('AoE is offered as a time zone', await p.evaluate("(() => { const d = document.getElementById('tz-list'); return !!d && d.options[0].value === 'Etc/GMT+12'; })()"))
    check('w%d library: no page errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

def day_board(hard=True, away=False, later_n=0):
    T = datetime.date.today(); iso = lambda d: (T + datetime.timedelta(days=d)).isoformat()
    ms = [{'id': 'm1', 'title': 'Overdue project task', 'date': iso(-3), 'status': 'todo', 'created': 1},
          {'id': 'm2', 'title': 'Project task due today', 'date': iso(0), 'status': 'todo', 'created': 2},
          {'id': 'm3', 'title': 'Later project task', 'date': iso(12), 'status': 'todo', 'created': 3}]
    if not hard: ms = ms[1:]
    tasks = [{'id': 'q%d' % i, 'title': 'Quick task %d' % i, 'day': iso(-4 if away else 0), 'created': 10 + i, 'done': False} for i in range(1, 5)]
    if away: tasks.append({'id': 'qw', 'title': 'Weekly lab meeting', 'day': iso(-3), 'created': 20, 'done': False, 'rep': (T.weekday() + 1) % 7})
    return {'v': 2, 'rev': 3, 'kindsV': 3, 'title': 'Polaris', 'reviewWeek': iso(-40), 'areas': [{'id': 'research', 'name': 'Research'}, {'id': 'application', 'name': 'Application'}, {'id': 'class', 'name': 'Class'}],
            'projects': [{'id': 'pj1', 'name': 'Sample project', 'start': iso(-30), 'color': 1, 'milestones': ms}], 'updates': [], 'tasks': tasks, 'later': [{'id': 'l%d' % i, 'title': 'Kept for later %d' % i, 'created': i, 'done': False} for i in range(later_n)]}

async def hard_days(browser, w):   # a hard day starts with one thing, no counts or review word; Start fresh parks the waited quick tasks
    async def open_board(b):
        g, route = ns['fake_github'](b)
        ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
        await ctx.route('**/*', route); await ctx.add_init_script(SEED)
        p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
        return g, ctx, p
    rows = "document.querySelectorAll('#todo-body .todo-main li.task:not(.is-star)').length"
    seen = "(() => { const c = document.querySelector('#td-h-today').parentNode.querySelector('.count'); const r = document.getElementById('td-review'); return [c ? c.textContent : '', !!r && !r.hidden, !!document.querySelector('[data-act=\"td-rest\"]')]; })()"
    g, ctx, p = await open_board(day_board(hard=True))
    n1, (cnt, rev, rest) = await p.evaluate(rows), await p.evaluate(seen)
    check('w%d hard day: one task first, no count, no review word' % w, n1 == 1 and cnt == '' and not rev and rest, (n1, cnt, rev, rest))
    if await p.locator('[data-act="td-rest"]').count(): await p.click('[data-act="td-rest"]'); await p.wait_for_timeout(300)
    check('w%d hard day: The rest of today shows everything' % w, await p.evaluate(rows) == 6 and not await p.locator('[data-act="td-rest"]').count())
    await p.reload(); await p.wait_for_timeout(1500)
    check('w%d hard day: opening again starts with one thing again' % w, await p.evaluate(rows) == 1)
    check('w%d hard days: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()
    g, ctx, p = await open_board(day_board(hard=False))
    n2, (cnt, rev, rest) = await p.evaluate(rows), await p.evaluate(seen)
    check('w%d normal day: the whole list, its count and the review word' % w, n2 == 5 and cnt == '5' and rev and not rest, (n2, cnt, rev, rest)); await ctx.close()
    g, ctx, p = await open_board(day_board(hard=True, away=True))
    await p.click('[data-act="td-sort"]'); await p.wait_for_timeout(400)
    if await p.locator('#modal [data-swall]').count(): await p.click('#modal [data-swall]')
    await p.wait_for_timeout(3500)
    b = (await synced(p, g)); later = [x['title'] for x in b['later']]; left = [t['title'] for t in b['tasks'] if not t.get('done')]
    rows_left = await p.locator('#modal .sw-list li').count()
    check('w%d Start fresh: waited quick tasks go to Later, weekly and project tasks stay' % w,
          sorted(later) == ['Quick task %d' % i for i in range(1, 5)] and left == ['Weekly lab meeting'] and rows_left == 2, (later, left, rows_left))
    check('w%d start fresh: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()
    g, ctx, p = await open_board(day_board(hard=True, away=True, later_n=298))   # room for 2 of the 4
    await p.click('[data-act="td-sort"]'); await p.wait_for_timeout(400)
    if await p.locator('#modal [data-swall]').count(): await p.click('#modal [data-swall]')
    await ns['until'](p, "((document.getElementById('th-toast') || {}).textContent || '').includes('Later is full')", 5000); msg = await p.evaluate("(document.getElementById('th-toast') || {}).textContent || ''")
    await p.wait_for_timeout(3200); b = (await synced(p, g))
    moved = [x['title'] for x in b['later'] if x['title'].startswith('Quick')]; left = sorted(t['title'] for t in b['tasks'] if not t.get('done') and t['title'].startswith('Quick'))
    check('w%d start fresh with Later almost full: moves what fits and says the rest stay' % w,
          len(b['later']) == 300 and len(moved) == 2 and len(left) == 2 and msg == 'Later is full, so 2 stay here.', (len(b['later']), moved, left, msg))
    await ctx.close()

async def priority_star(browser, w):   # a starred calendar entry: a star by its name, first on its day and in Launchpad's notices; ticked and saved in its window
    T = datetime.date.today(); iso = lambda d: (T + datetime.timedelta(days=d)).isoformat()
    day = iso(20)
    b = day_board(hard=False)
    b['opps'] = [{'id': 'oa', 'title': 'Alpha workshop call', 'date': day, 'kind': 'due', 'place': 'research', 'created': 1},
                 {'id': 'oz', 'title': 'Zeta fellowship', 'date': day, 'kind': 'due', 'place': 'apply', 'created': 2, 'pri': True},
                 {'id': 'o1', 'title': 'Grant form', 'date': iso(1), 'kind': 'due', 'place': 'apply', 'created': 3},
                 {'id': 'o2', 'title': 'Scholarship', 'date': iso(2), 'kind': 'due', 'place': 'apply', 'created': 4, 'pri': True}]
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    check('w%d notices: no opportunity line on To-do' % w, not await p.locator('#opp-line, .opp-i').count())
    await p.evaluate("location.hash = '#apply'"); await p.wait_for_timeout(700)
    cu = await p.locator('.ap-coming .cal-t').all_inner_texts()
    check('w%d notices: on Launchpad, first in Coming up, the starred one first, then its next ones' % w, len(cu) == 3 and 'Scholarship' in cu[0] and 'Grant form' in cu[1] and 'Zeta' in cu[2], cu)
    await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(500)
    await p.click('#cbar-h'); await p.wait_for_timeout(300)
    if day[:7] != T.isoformat()[:7]: await p.click('[data-act="cal-next"]'); await p.wait_for_timeout(200)
    await p.click('[data-act="cal-day"][data-d="%s"]' % day); await p.wait_for_timeout(300)
    rows = lambda: p.locator('#cbar-body .cal-list .cal-t').all_inner_texts()
    r = await rows()
    check('w%d star: first on its day, with the star' % w, len(r) == 2 and r[0].startswith('★') and 'Zeta' in r[0] and 'Alpha' in r[1], r)
    await p.locator('#cbar-body .cal-list .cal-t', has_text='Alpha').click(); await p.wait_for_timeout(300)
    await p.locator('#op-pri').check(); await p.click('#op-form button[type=submit]'); await p.wait_for_timeout(3000)
    oa = [o for o in (await synced(p, g)).get('opps', []) if o['id'] == 'oa']
    check('w%d star: ticking High priority saves it' % w, oa and oa[0].get('pri') is True, oa)
    r = await rows()
    check('w%d star: two starred on one day go by name' % w, len(r) == 2 and all(x.startswith('★') for x in r) and 'Alpha' in r[0], r)
    await p.locator('#cbar-body .cal-list .cal-t', has_text='Alpha').click(); await p.wait_for_timeout(300)
    await p.locator('#op-pri').uncheck(); await p.click('#op-form button[type=submit]'); await p.wait_for_timeout(3000)
    oa = [o for o in (await synced(p, g)).get('opps', []) if o['id'] == 'oa']
    check('w%d star: unticking removes it' % w, oa and 'pri' not in oa[0], oa)
    check('w%d star: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

async def fold_sections(browser, w):   # This week and Next steps fold with a tap, stay folded across tabs, and open again when Polaris opens
    T = datetime.date.today(); iso = lambda d: (T + datetime.timedelta(days=d)).isoformat()
    b = day_board(hard=False)
    b['projects'][0]['milestones'].append({'id': 'm4', 'title': 'Due in three days', 'date': iso(3), 'status': 'todo', 'created': 4})
    b['projects'].append({'id': 'pj2', 'name': 'Second project', 'start': iso(-10), 'color': 2, 'milestones': [{'id': 'n1', 'title': 'Undated next task', 'status': 'todo', 'created': 5}]})
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    st = "(() => ['week', 'next'].map(k => { const h = document.querySelector('#td-h-' + k); const s = h && h.closest('section'); return h ? [s.querySelectorAll('li.task').length, h.querySelector('.hsec-fold').getAttribute('aria-expanded')] : null; }))()"
    a = await p.evaluate(st)
    check('w%d fold: This week and Next steps open at start' % w, a == [[1, 'true'], [1, 'true']], a)
    await p.click('.hsec-fold[data-k="week"]'); await p.click('.hsec-fold[data-k="next"]'); await p.wait_for_timeout(200)
    a = await p.evaluate(st)
    check('w%d fold: a tap folds each to its heading' % w, a == [[0, 'false'], [0, 'false']], a)
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(400); await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(400)
    check('w%d fold: stays folded across tabs' % w, await p.evaluate(st) == [[0, 'false'], [0, 'false']])
    await p.click('.hsec-fold[data-k="next"]'); await p.wait_for_timeout(200)
    check('w%d fold: a second tap opens it' % w, await p.evaluate(st) == [[0, 'false'], [1, 'true']])
    await p.reload(); await p.wait_for_timeout(1500)
    a = await p.evaluate(st)
    check('w%d fold: open again when Polaris opens' % w, a == [[1, 'true'], [1, 'true']], a)
    # each place on Today folds with its arrow too (12 Dec); picking a place or Show all opens them again
    pl = "(() => Array.from(document.querySelectorAll('#todo-body .tdp')).map(d => [d.querySelector('.tdp-n').textContent, d.querySelectorAll('li.task').length, d.querySelector('.tdp-fold').getAttribute('aria-expanded')]))()"
    a = await p.evaluate(pl)
    check('w%d fold: each place on Today has its arrow, open at start' % w, len(a) == 2 and all(x[1] > 0 and x[2] == 'true' for x in a), a)
    await p.click('.tdp-fold[data-k="p:other"]'); await p.wait_for_timeout(200)
    a = dict((x[0], x[1:]) for x in await p.evaluate(pl))
    nxt = await p.evaluate("(document.querySelector('.tdp.is-folded .tdp-next') || {}).textContent || ''")
    check('w%d fold: a place folds to its name and next task, the others stay open' % w, a.get('Other') == [0, 'false'] and a.get('Sample project', [0])[0] > 0 and nxt.startswith('Quick task'), [a, nxt])
    await p.click('.tdp-fold[data-k="p:other"]'); await p.wait_for_timeout(200)
    check('w%d fold: a second tap opens the place' % w, dict((x[0], x[1:]) for x in await p.evaluate(pl)).get('Other', [0])[0] > 0)
    await p.click('.tdp-name[data-place="pj1"]'); await p.wait_for_timeout(200)
    await p.click('.tdp-fold[data-k="p:other"]'); await p.wait_for_timeout(200)
    a = dict((x[0], x[1:]) for x in await p.evaluate(pl))
    check('w%d fold: with a place picked, the arrow opens another without leaving it' % w, a.get('Other', [0])[0] > 0 and a.get('Sample project', [0])[0] > 0 and await p.locator('.tdp.is-here .tdp-name[data-place=""]').count() == 1, a)
    await p.click('.tdp-fold[data-k="p:pj1"]'); await p.wait_for_timeout(200)
    check('w%d fold: the picked place folds too' % w, dict((x[0], x[1:]) for x in await p.evaluate(pl)).get('Sample project') == [0, 'false'] and not await p.locator('.tdp.is-here .rs-today').count())
    await p.click('.tdp-all'); await p.wait_for_timeout(200)
    a = await p.evaluate(pl)
    check('w%d fold: Show all opens every place again' % w, len(a) == 2 and all(x[1] > 0 and x[2] == 'true' for x in a), a)
    check('w%d fold: nothing saved to the board' % w, 'fold' not in g['file'].decode() if isinstance(g['file'], bytes) else 'fold' not in g['file'])
    check('w%d fold: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

def imp_board():
    b = board(); th = b['thesis']
    week = int((datetime.datetime.now() - datetime.timedelta(days=7)).timestamp() * 1000)
    th['marks'] = [{'id': 'mk1', 'page': None, 'text': 'Sensors drift with temperature', 'created': 1},
                   {'id': 'mk2', 'page': 'pg1', 'text': 'why sleep matters for memory', 'created': 2},   # marked before marks were anchored: no q
                   {'id': 'mk3', 'page': None, 'title': 'Boiling cue', 'text': 'Water boils sooner up a mountain', 'created': week}]
    return b

async def important_park(browser, w):   # Important lines in your own order, and a folded Hidden list (saved as parked): drag by the grip, arrow keys, search opens the fold
    g, route = ns['fake_github'](imp_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(400)
    look = """() => { const ids = s => Array.from(document.querySelectorAll('#th-page ul[data-mkz="' + s + '"] > .th-mark')).map(e => e.dataset.mk), pz = document.querySelector('#th-page .th-mk-park');
      return { on: ids('on'), park: ids('park'), pz: pz ? pz.className : '', shown: pz ? getComputedStyle(pz).display : '', op: pz ? +getComputedStyle(pz).opacity : 1, label: (document.querySelector('#th-page .th-mk-park-t') || {}).textContent || '',
               pin: (document.querySelector('#th-list [data-id="th:important"] .th-n') || {}).textContent || '' }; }"""
    marks = lambda: p.evaluate(STORED + "Object.fromEntries(JSON.parse(localStorage.getItem('kepler:v1')).thesis.marks.map(m => [m.id, [m.ord, !!m.parked]])))")
    async def drag(mid, to_y):
        r = await p.evaluate("(i) => { const r = document.querySelector('#th-page .th-mark[data-mk=\"' + i + '\"] .th-mk-grip').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }", mid)
        await p.mouse.move(r[0], r[1]); await p.mouse.down()
        for k in range(1, 9): await p.mouse.move(r[0], r[1] + (to_y - r[1]) * k / 8); await p.wait_for_timeout(30)
        await p.mouse.up(); await p.wait_for_timeout(400)
    top = lambda sel: p.evaluate("(s) => document.querySelector(s).getBoundingClientRect().top", sel)
    a = await p.evaluate(look)
    check('w%d park: newest first, nothing hidden, and the Hidden fold already at the bottom, folded, with no count' % w, a['on'] == ['mk3', 'mk2', 'mk1'] and a['park'] == [] and a['shown'] != 'none' and a['label'].strip() == 'Hidden', a)
    await drag('mk1', await top('#th-page .th-mark[data-mk="mk3"]') + 4)
    a = await p.evaluate(look); m = await marks()
    check('w%d park: a drag by the grip puts a line where you drop it, and the order is saved' % w, a['on'] == ['mk1', 'mk3', 'mk2'] and [m[k][0] for k in ('mk1', 'mk3', 'mk2')] == [0, 1, 2], (a, m))
    last = await p.evaluate("document.querySelector('#th-page ul[data-mkz=\"on\"]').getBoundingClientRect().bottom")
    await drag('mk2', last + 40)
    a = await p.evaluate(look); m = await marks()
    check('w%d park: dropped below the list, a line goes into Parked, folded and faint' % w, a['on'] == ['mk1', 'mk3'] and a['park'] == [] and 'Hidden' in a['label'] and '1' in a['label'] and a['op'] < 0.6 and m['mk2'][1] and not m['mk1'][1], (a, m))
    check('w%d park: the Important pin counts the active lines only' % w, a['pin'] == '2', a)
    await p.focus('#th-page .th-mark[data-mk="mk3"] .th-mk-grip'); await p.keyboard.press('ArrowDown'); await p.wait_for_timeout(400)
    a = await p.evaluate(look)
    check('w%d park: ArrowDown past the last active line parks it (on top of Parked)' % w, a['on'] == ['mk1'] and a['park'] == ['mk3', 'mk2'], a)
    await p.keyboard.press('ArrowUp'); await p.wait_for_timeout(400)
    a = await p.evaluate(look)
    check('w%d park: ArrowUp past the first parked line brings it back' % w, a['on'] == ['mk1', 'mk3'] and a['park'] == ['mk2'], a)
    await drag('mk2', await top('#th-page ul[data-mkz="on"]') + 4)
    a = await p.evaluate(look); m = await marks()
    check('w%d park: a parked line dragged up is active again, where you drop it' % w, a['on'] == ['mk2', 'mk1', 'mk3'] and not m['mk2'][1], (a, m))
    await p.focus('#th-page .th-mark[data-mk="mk3"] .th-mk-grip'); await p.keyboard.press('ArrowDown'); await p.wait_for_timeout(300)
    await p.click('#th-page [data-act="th-mk-park"]'); await p.wait_for_timeout(300)
    check('w%d park: a tap folds Parked' % w, (await p.evaluate(look))['park'] == [])
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.fill('#th-q', 'boils sooner'); await p.wait_for_timeout(400)
    await p.click('#th-list [data-act="th-open"][data-mk="mk3"]'); await p.wait_for_timeout(500)
    a = await p.evaluate(look)
    check('w%d park: search opens Parked to show a parked line' % w, a['park'] == ['mk3'], a)
    check('w%d park: no script errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

def ind_board():
    b = board(); th = b['thesis']
    th['marks'] = [{'id': 'k1', 'page': None, 'title': 'Five stages', 'text': 'PART 1 · SETUP\n    Read: two chapters, in order\n\tDone when: three answers from memory\n\nPART 2 · PRACTICE\n    Read: five examples', 'created': 2},
                   {'id': 'k2', 'page': None, 'text': 'An older line', 'created': 1}]
    return b

async def important_indent(browser, w):   # 20 Dec: indented lines inside an Important line's text (Tab, Shift+Tab, Enter keeps the indent), and Hide / Show
    g, route = ns['fake_github'](ind_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    async def open_imp():
        await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
        await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(400)
    await open_imp()
    pads = lambda: p.evaluate("Array.from(document.querySelectorAll('#th-page .th-mark[data-mk=\"k1\"] .th-mk-ln')).map(e => [e.textContent.trim(), parseFloat(getComputedStyle(e).paddingLeft)])")
    a = await pads()
    check('w%d ind: lines under a heading show indented (spaces or a tab), the heading not, a blank line kept' % w,
          len(a) == 6 and a[0][1] == 0 and a[1][1] > 10 and abs(a[2][1] - a[1][1]) < 1 and a[3][0] == '' and a[4][1] == 0 and a[5][1] > 10, a)
    wrap = await p.evaluate("""() => { const e = document.querySelectorAll('#th-page .th-mark[data-mk="k1"] .th-mk-ln')[1], r = e.getBoundingClientRect(), q = e.closest('blockquote').getBoundingClientRect(); return r.left === q.left && parseFloat(getComputedStyle(e).paddingLeft) > 0; }""")
    check('w%d ind: an indented line is its own block, so wrapped text stays in line with its indent' % w, wrap)
    await p.evaluate("document.querySelector('#th-page [data-act=\"th-mark-edit\"][data-id=\"k2\"]').click()"); await p.wait_for_timeout(300)
    await p.focus('#th-mk-tx'); await p.evaluate("(() => { const t = document.querySelector('#th-mk-tx'); t.setSelectionRange(t.value.length, t.value.length); })()")
    await p.keyboard.press('Enter'); await p.keyboard.type('detail under it'); await p.keyboard.press('Tab'); await p.wait_for_timeout(100)
    v1 = await p.input_value('#th-mk-tx')
    await p.keyboard.press('Enter'); await p.keyboard.type('next detail'); await p.wait_for_timeout(100)
    v2 = await p.input_value('#th-mk-tx')
    await p.keyboard.press('Shift+Tab'); await p.wait_for_timeout(100)
    v3 = await p.input_value('#th-mk-tx')
    check('w%d ind: Tab indents the line the caret is on, and the caret stays in the text box' % w, v1 == 'An older line\n    detail under it' and await p.evaluate("document.activeElement.id") == 'th-mk-tx', v1)
    check('w%d ind: Enter starts the next line at the same indent' % w, v2 == 'An older line\n    detail under it\n    next detail', v2)
    check('w%d ind: Shift+Tab outdents it' % w, v3 == 'An older line\n    detail under it\nnext detail', v3)
    await p.keyboard.press('Tab'); await p.keyboard.press('Escape'); await p.wait_for_timeout(900)
    saved = await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.marks.filter(m => m.id === 'k2')[0].text)")
    check('w%d ind: the indents are saved as typed' % w, saved == 'An older line\n    detail under it\n    next detail', saved)
    await p.evaluate("(() => { document.querySelector('#th-page [data-act=\"th-mark-edit\"][data-id=\"k2\"]').click(); })()"); await p.wait_for_timeout(300)
    await p.focus('#th-mk-tx'); await p.evaluate("(() => { const t = document.querySelector('#th-mk-tx'); t.setSelectionRange(0, t.value.length); })()")
    await p.keyboard.press('Tab'); await p.wait_for_timeout(100); v4 = await p.input_value('#th-mk-tx')
    await p.keyboard.press('Shift+Tab'); await p.wait_for_timeout(100); v5 = await p.input_value('#th-mk-tx')
    check('w%d ind: with lines selected, Tab and Shift+Tab move them all' % w, v4 == '    An older line\n        detail under it\n        next detail' and v5 == 'An older line\n    detail under it\n    next detail', (v4, v5))
    await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    await p.click('#th-page [data-act="th-mk-park"]'); await p.wait_for_timeout(300)
    hint = await p.evaluate("(document.querySelector('#th-page .th-mk-none') || {}).textContent || ''")
    await p.click('#th-page [data-act="th-mk-park"]'); await p.wait_for_timeout(300)
    check('w%d ind: with nothing hidden, the Hidden dropdown opens to say what it is for' % w, 'Nothing hidden' in hint and not await p.evaluate("!!document.querySelector('#th-page .th-mk-none')"), hint)
    await p.evaluate("document.querySelector('#th-page [data-act=\"th-mk-hide\"][data-id=\"k1\"]').click()"); await p.wait_for_timeout(500)
    st = lambda: p.evaluate("""() => ({ on: Array.from(document.querySelectorAll('#th-page ul[data-mkz="on"] > .th-mark')).map(e => e.dataset.mk), park: Array.from(document.querySelectorAll('#th-page ul[data-mkz="park"] > .th-mark')).map(e => e.dataset.mk),
        label: (document.querySelector('#th-page .th-mk-park-t') || {}).textContent || '', pin: (document.querySelector('#th-list [data-id="th:important"] .th-n') || {}).textContent || '',
        parked: JSON.parse(localStorage.getItem('kepler:v1')).thesis.marks.filter(m => m.parked).map(m => m.id) })""")
    a = await st()
    check('w%d ind: Hide puts a line under Hidden, folded, and the pin counts the rest' % w, a['on'] == ['k2'] and a['park'] == [] and 'Hidden' in a['label'] and '1' in a['label'] and a['pin'] == '1' and a['parked'] == ['k1'], a)
    await p.click('#th-page [data-act="th-mk-park"]'); await p.wait_for_timeout(300)
    check('w%d ind: a hidden line has Show, not Hide' % w, await p.evaluate("!!document.querySelector('#th-page [data-act=\"th-mk-show\"][data-id=\"k1\"]') && !document.querySelector('#th-page [data-act=\"th-mk-hide\"][data-id=\"k1\"]')"))
    await p.evaluate("document.querySelector('#th-page [data-act=\"th-mk-show\"][data-id=\"k1\"]').click()"); await p.wait_for_timeout(500)
    a = await st()
    check('w%d ind: Show brings it back at the end of the list' % w, a['on'] == ['k2', 'k1'] and a['parked'] == [], a)
    await p.wait_for_timeout(600); await open_imp()
    a = await pads()
    check('w%d ind: indents and order hold after a reload' % w, len(a) == 6 and a[1][1] > 10 and (await st())['on'] == ['k2', 'k1'], a)
    check('w%d ind: no script errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

async def important(browser, w):   # Important lines: a title, edit in place (saved as you type), search, an old mark keeps its place
    g, route = ns['fake_github'](imp_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(500)
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    board_now = lambda: p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.marks)")
    mark = lambda ms, i: [m for m in ms if m['id'] == i][0]
    act = lambda a, i: p.evaluate("([a, i]) => document.querySelector('#th-page [data-act=\"' + a + '\"][data-id=\"' + i + '\"]').click()", [a, i])
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(400)
    await p.click('#th-mark-ti'); await p.keyboard.type('New title'); await p.keyboard.press('Enter')
    check('w%d imp: Enter on the title goes on to the text' % w, await p.evaluate("document.activeElement.id") == 'th-mark-new')
    await p.keyboard.type('A new important line'); await p.keyboard.press('Control+Enter'); await p.wait_for_timeout(300)
    new = [m for m in await board_now() if m['text'] == 'A new important line']
    check('w%d imp: Add keeps the title' % w, new and new[0].get('title') == 'New title', new)
    check('w%d imp: the title shows above its line' % w, 'New title' in await p.evaluate("Array.from(document.querySelectorAll('#th-page .th-mark-t')).map(e => e.textContent).join('|')"))
    await act('th-mark-edit', 'mk1'); await p.wait_for_timeout(200)
    check('w%d imp: Edit on a line with no title starts in Title' % w, await p.evaluate("document.activeElement.id") == 'th-mk-ti')
    await p.keyboard.type('Drift'); await p.wait_for_timeout(1200)
    check('w%d imp: the title saves as you type' % w, mark(await board_now(), 'mk1').get('title') == 'Drift')
    await p.keyboard.press('Enter'); await p.keyboard.type(' a lot'); await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    m1 = mark(await board_now(), 'mk1')
    check('w%d imp: the text saves, and Esc closes the editor' % w, m1['text'] == 'Sensors drift with temperature a lot' and not await p.evaluate("!!document.querySelector('#th-mk-tx')"), m1)
    check('w%d imp: the edited line shows its title and text' % w, await p.evaluate("(() => { const li = document.querySelector('#th-page .th-mark[data-mk=\"mk1\"]'); return li.querySelector('.th-mark-t').textContent + '|' + li.querySelector('blockquote').textContent; })()") == 'Drift|Sensors drift with temperature a lot')
    await act('th-mark-edit', 'mk2'); await p.wait_for_timeout(200)
    await p.fill('#th-mk-tx', 'Sleep matters for memory, in my words'); await act('th-mark-done', 'mk2'); await p.wait_for_timeout(300)
    m2 = mark(await board_now(), 'mk2')
    check('w%d imp: an old page mark keeps its words as its anchor' % w, m2['text'] == 'Sleep matters for memory, in my words' and m2.get('q') == 'why sleep matters for memory' and m2.get('pre') == '' and m2.get('suf') == '', m2)
    await act('th-mark-edit', 'mk1'); await p.wait_for_timeout(200)
    await p.fill('#th-mk-tx', ''); await p.fill('#th-mk-ti', ''); await act('th-mark-done', 'mk1'); await p.wait_for_timeout(300)
    m1 = mark(await board_now(), 'mk1')
    check('w%d imp: emptied text is not saved; a cleared title is removed' % w, m1['text'] == 'Sensors drift with temperature a lot' and 'title' not in m1, m1)
    check('w%d imp: emptying the text says Remove takes a line away' % w, 'Remove' in await p.evaluate("(document.getElementById('th-toast') || {}).textContent || ''"))
    await act('th-goto-mark', 'mk2'); await p.wait_for_timeout(400)
    check('w%d imp: the old mark is still marked on its page' % w, await p.evaluate("(document.querySelector('#th-page mark.th-hl[data-mid=\"mk2\"]') || {}).textContent || ''") == 'why sleep matters for memory')
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.fill('#th-q', 'cue'); await p.wait_for_timeout(200)
    hit = await p.evaluate("(() => { const b = document.querySelector('#th-list [data-mk=\"mk3\"]'); return b ? b.querySelector('.th-iname').textContent + '|' + b.querySelector('.th-isub').textContent : ''; })()")
    check('w%d imp: search finds a title and shows it' % w, hit == 'Boiling cue|Water boils sooner up a mountain', hit)
    await p.evaluate("document.querySelector('#th-list [data-mk=\"mk3\"]').click()"); await p.wait_for_timeout(100)
    check('w%d imp: a search hit opens its line' % w, await p.evaluate("(() => { const li = document.querySelector('#th-page .th-mark[data-mk=\"mk3\"]'); return !!li && li.classList.contains('is-flash'); })()"))
    await p.evaluate("(() => { const q = document.getElementById('th-q'); q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); })()"); await p.wait_for_timeout(3000)
    gm = {m['id']: m for m in (await synced(p, g))['thesis']['marks']}
    check('w%d imp: titles reach GitHub' % w, gm.get('mk3', {}).get('title') == 'Boiling cue' and any(m.get('title') == 'New title' for m in gm.values()), list(gm.values()))
    await p.reload(); await p.wait_for_timeout(1800)
    check('w%d imp: titles survive a reload' % w, any(m.get('title') == 'New title' for m in await board_now()))
    check('w%d imp: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

def key_board():
    b = imp_board()
    b['compass'] = [{'id': 'c1', 'stage': 'always', 'title': 'Stay curious', 'text': 'Enjoy the problem.', 'from': ''},
                    {'id': 'c2', 'stage': 'habits', 'title': '1. Measure before you guess', 'text': 'Write the number down first.', 'from': ''},
                    {'id': 'c3', 'stage': 'build', 'title': 'Test small', 'text': 'One piece at a time.', 'from': ''}]
    return b

async def key_and_habits(browser, w):   # 20 Dec: a Key line stays first on Important with a star; Habits has its own block in Compass
    g, route = ns['fake_github'](key_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(400)
    order = lambda: p.evaluate("Array.from(document.querySelectorAll('#th-page .th-mark')).map(li => li.dataset.mk + (li.classList.contains('is-key') ? '*' : '')).join(',')")
    act = lambda a, i: p.evaluate("([a, i]) => document.querySelector('#th-page [data-act=\"' + a + '\"][data-id=\"' + i + '\"]').click()", [a, i])
    check('w%d key: lines start newest first, none Key' % w, await order() == 'mk3,mk2,mk1', await order())
    await act('th-mark-pri', 'mk1'); await p.wait_for_timeout(300)
    check('w%d key: a Key line goes first, the rest stay by date' % w, await order() == 'mk1*,mk3,mk2', await order())
    look = await p.evaluate("(() => { const li = document.querySelector('#th-page .th-mark[data-mk=\"mk1\"]'), b = li.querySelector('[data-act=\"th-mark-pri\"]'); return [(li.querySelector('.th-mark-k') || {}).textContent || '', b.getAttribute('aria-pressed'), document.activeElement === b]; })()")
    check('w%d key: it shows the star, the button is pressed and keeps the keyboard' % w, 'Key' in look[0] and '★' in look[0] and look[1] == 'true' and look[2], look)
    await p.wait_for_timeout(3000)
    gm = {m['id']: m for m in (await synced(p, g))['thesis']['marks']}
    check('w%d key: Key reaches GitHub, on that line only' % w, gm['mk1'].get('pri') is True and 'pri' not in gm['mk2'] and 'pri' not in gm['mk3'], list(gm.values()))
    await p.reload(); await p.wait_for_timeout(1800)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:important\"]').click()"); await p.wait_for_timeout(400)
    check('w%d key: Key survives a reload' % w, await order() == 'mk1*,mk3,mk2', await order())
    await act('th-mark-edit', 'mk1'); await p.wait_for_timeout(200)
    check('w%d key: a Key line keeps its place while you edit it' % w, await order() == 'mk1*,mk3,mk2', await order())
    await act('th-mark-done', 'mk1'); await p.wait_for_timeout(300)
    await act('th-mark-pri', 'mk1'); await p.wait_for_timeout(3000)
    check('w%d key: a second tap takes Key off' % w, await order() == 'mk3,mk2,mk1' and all('pri' not in m for m in (await synced(p, g))['thesis']['marks']), await order())
    # Compass: Habits is its own block under Always, never a numbered step
    await p.evaluate("location.hash = '#compass'"); await p.wait_for_timeout(500)
    cp = await p.evaluate("(() => { const hb = document.querySelector('#cp-top .cp-habits'), path = document.querySelector('#cp-rules'); return [hb ? hb.querySelector('h3').textContent : '', hb ? Array.from(hb.querySelectorAll('.cp-card-title')).map(e => e.textContent).join('|') : '', path.textContent.indexOf('Measure before') >= 0, path.querySelectorAll('.cp-stage').length, !!path.querySelector('#cps-habits'), (document.querySelector('#cp-top .cp-big') || {}).textContent || '']; })()")
    check('w%d habits: a habit shows in the Habits block' % w, cp[0] == 'Habits' and cp[1] == '1. Measure before you guess', cp)
    check('w%d habits: it is not on the path or in Always, and the path keeps its five steps' % w, not cp[2] and cp[3] == 5 and not cp[4] and 'Measure before' not in cp[5], cp)
    await p.evaluate("document.querySelector('#cp-top .cp-habits [data-act=\"cp-add\"]').click()"); await p.wait_for_timeout(300)
    check('w%d habits: + Add there starts a rule under Habits' % w, await p.evaluate("document.getElementById('cpf-stage').value") == 'habits')
    await p.fill('#cpf-title', '2. Stop with the next step written'); await p.click('#cp-form button[type="submit"]'); await p.wait_for_timeout(3000)
    hs = [c['title'] for c in (await synced(p, g))['compass'] if c['stage'] == 'habits']
    check('w%d habits: the new habit is saved under Habits, after the first' % w, hs == ['1. Measure before you guess', '2. Stop with the next step written'], hs)
    await p.reload(); await p.wait_for_timeout(1800)
    await p.evaluate("location.hash = '#compass'"); await p.wait_for_timeout(500)
    check('w%d habits: both show after a reload' % w, await p.evaluate("document.querySelectorAll('#cp-top .cp-habits .cp-card').length") == 2)
    check('w%d key and habits: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

def png(w, h, rgb=(171, 182, 243)):   # a tiny real PNG, no imaging library needed
    raw = b''.join(b'\x00' + bytes(rgb) * w for _ in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
PNG43 = png(4, 3)
SVG_EVIL = b'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="20" onload="top.__pwned=2"><script>top.__pwned=1</script><rect width="40" height="20" fill="#abb6f3"/></svg>'

def pic_board():
    b = board(); th = b['thesis']; th['stage'] = 'lit'
    th['lists']['lit.papers'] = [{'id': 'c1', 'title': 'Sample paper on observability', 'status': 'toread', 'f': {}, 'created': 1, 'links': []}]
    th['pages'].append({'id': 'pgp', 'title': 'Picture note', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 3, 'updated': 3, 'parked': None, 'card': 'lit.papers|c1', 'ann': [],
        'blocks': [{'role': 'note', 'text': 'Intro paragraph about the cloud.\n\n![Error cloud](cloud.svg)\n\nMiddle paragraph here.\n\n![A photo](<my photo.png>)\n\n![Not a picture](notes.pdf)\n\n![Gone](gone.png)\n\nLast paragraph.'}],
        'files': [{'f': 'files/2026-12/aaa111-cloud.svg', 'n': 'cloud.svg', 's': len(SVG_EVIL), 't': 'image/svg+xml', 'sha': 's1'},
                  {'f': 'files/2026-12/bbb222-my-photo.png', 'n': 'my photo.png', 's': len(PNG43), 't': 'image/png', 'sha': 's2'},
                  {'f': 'files/2026-12/ccc333-notes.pdf', 'n': 'notes.pdf', 's': 10, 't': 'application/pdf', 'sha': 's3'}]})
    return b

async def pictures(browser, w):   # pictures in a note: shown from attached files, SVG sealed, kept when you type, pasted where the caret is, the paperclip, removing the file
    g, route0 = ns['fake_github'](pic_board())
    g['got'], g['put'], g['deleted'] = [], [], []
    async def route(r):
        u, m = r.request.url, r.request.method
        if '/contents/files/' in u:
            if m == 'OPTIONS': return await r.fulfill(status=204, headers=ns['H'])
            if m == 'GET':
                g['got'].append(u)
                return await r.fulfill(body=SVG_EVIL if '-cloud.svg' in u else PNG43 if '.png' in u else b'%PDF-1.4', headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/octet-stream'})
            if m == 'PUT': g['put'].append(u); return await r.fulfill(headers=ns['H'], body=json.dumps({'content': {'sha': 'up%d' % len(g['put'])}}))
            if m == 'DELETE': g['deleted'].append(u); return await r.fulfill(headers=ns['H'], body='{}')
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    await p.evaluate("(() => { const b = document.querySelector('[data-act=\"th-card-toggle\"][data-id=\"c1\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(300)
    snip = await p.evaluate("(document.querySelector('.th-noterow[data-pid=\"pgp\"] .th-simname') || {}).textContent || ''")
    check('w%d pic: a note on its card is its title, nothing more' % w, snip == 'Picture note', snip)
    await p.evaluate("document.querySelector('.th-noterow[data-pid=\"pgp\"] [data-act=\"th-open\"]').click()"); await p.wait_for_timeout(1500)
    figs = await p.evaluate("""() => Array.from(document.querySelectorAll('#th-page .md-fig')).map(f => { const i = f.querySelector('img');
        return { src: f.dataset.src, ok: !!i && i.complete && i.naturalWidth > 0, url: i ? i.getAttribute('src').slice(0, 24) : '', ph: (f.querySelector('.md-fig-ph') || {}).textContent || '',
                 cap: (f.querySelector('figcaption') || {}).textContent || '', bad: f.classList.contains('is-missing'), alt: i ? i.alt : '' }; })""")
    by = {f['src']: f for f in figs}
    check('w%d pic: four picture lines become four figures' % w, len(figs) == 4, figs)
    check('w%d pic: an attached SVG shows as a picture, from a data: address' % w, by.get('cloud.svg', {}).get('ok') and by['cloud.svg']['url'].startswith('data:image/svg+xml') and by['cloud.svg']['cap'] == 'Error cloud' and by['cloud.svg']['alt'] == 'Error cloud', by.get('cloud.svg'))
    check('w%d pic: a PNG named with spaces shows' % w, by.get('my photo.png', {}).get('ok') and by['my photo.png']['url'].startswith('data:image/png'), by.get('my photo.png'))
    check('w%d pic: a file that isn’t a picture says so' % w, by.get('notes.pdf', {}).get('bad') and 'isn’t a picture' in by['notes.pdf']['ph'], by.get('notes.pdf'))
    check('w%d pic: a missing file says so' % w, by.get('gone.png', {}).get('bad') and 'No file called' in by['gone.png']['ph'], by.get('gone.png'))
    check('w%d pic: the SVG’s scripts never ran' % w, await p.evaluate("window.__pwned === undefined"))
    chips = await p.evaluate("Array.from(document.querySelectorAll('#th-page .th-pf .th-file span')).map(s => s.textContent)")
    check('w%d pic: pictures in the text get no chip; other files keep theirs' % w, chips == ['notes.pdf'], chips)
    check('w%d pic: each shown picture has its own ×' % w, await p.evaluate("document.querySelectorAll('#th-page .md-fig .md-fig-x').length") == 2)
    if w < 500:
        fit = await p.evaluate("(() => { const i = document.querySelector('#th-page .md-fig img'), b = document.querySelector('#th-page .th-blocks'); return [i.getBoundingClientRect().right, b.getBoundingClientRect().right]; })()")
        check('w%d pic: a picture fits the phone screen' % w, fit[0] <= fit[1] + 1, fit)
    mid = await p.evaluate("(() => { const i = document.querySelector('#th-page .md-fig img').getBoundingClientRect(), m = document.querySelector('#th-page .md-fig').getBoundingClientRect(); return [i.left + i.width / 2, m.left + m.width / 2]; })()")
    check('w%d pic: a picture sits centered' % w, abs(mid[0] - mid[1]) < 2, mid)
    text = lambda: p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.pages.filter(x => x.id === 'pgp')[0].blocks.map(b => b.text).join('\\n\\n'))")
    caret = """(n) => { const root = document.querySelector('#th-page .th-blocks'), w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let t;
      while ((t = w.nextNode())) { const k = t.nodeValue.indexOf(n); if (k >= 0) { t.parentNode.closest('[data-ed]').focus(); const r = document.createRange(); r.setStart(t, k + n.length); r.collapse(true);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r); return true; } } return false; }"""
    await p.evaluate(caret, 'Middle paragraph here.'); await p.keyboard.type(' More.'); await p.wait_for_timeout(1500)
    t1 = await text()
    check('w%d pic: typing keeps every picture line as it was' % w, 'Middle paragraph here. More.' in t1 and all(x in t1 for x in ('![Error cloud](cloud.svg)', '![A photo](<my photo.png>)', '![Not a picture](notes.pdf)', '![Gone](gone.png)')), t1)
    await p.evaluate(caret, 'Intro paragraph about the cloud.')
    await p.evaluate("""(b64) => { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), dt = new DataTransfer(); dt.items.add(new File([bin], 'image.png', { type: 'image/png' }));
      document.activeElement.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }""", base64.b64encode(PNG43).decode())
    await p.wait_for_timeout(2500)
    t2 = await text(); pf = [x['n'] for x in await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.pages.filter(x => x.id === 'pgp')[0].files)")]
    pn = [n for n in pf if n.startswith('Pasted image')]
    line = ('![%s](<%s>)' % (pn[0][:-4], pn[0])) if pn else '?'
    check('w%d pic: a pasted picture is uploaded and attached' % w, pn and any('Pasted-image' in u for u in g['put']), [pf, g['put']])
    check('w%d pic: it goes right where you pasted it' % w, line in t2 and t2.index('Intro paragraph') < t2.index(line) < t2.index('![Error cloud]'), t2)
    shown = await p.evaluate("(n) => { const f = Array.from(document.querySelectorAll('#th-page .md-fig')).filter(x => x.dataset.src === n)[0], i = f && f.querySelector('img'); return !!i && i.naturalWidth > 0; }", pn[0] if pn else '')
    check('w%d pic: it shows at once, from this device, without downloading it again' % w, shown and not any('Pasted' in u for u in g['got']), g['got'])
    chips = await p.evaluate("Array.from(document.querySelectorAll('#th-page .th-pf .th-file span')).map(s => s.textContent)")
    check('w%d pic: the pasted picture shows in the text, not as a chip' % w, chips == ['notes.pdf'], chips)
    await p.set_input_files('#th-page input[data-page-up]', files=[{'name': 'diagram.png', 'mimeType': 'image/png', 'buffer': PNG43}]); await p.wait_for_timeout(2500)
    t3 = await text()
    check('w%d pic: the paperclip puts a picture at the end of the note' % w, t3.rstrip().endswith('![diagram](diagram.png)'), t3[-120:])
    await p.evaluate("Array.from(document.querySelectorAll('#th-page .md-fig')).filter(f => f.dataset.src === 'cloud.svg')[0].querySelector('.md-fig-x').click()"); await p.wait_for_timeout(300)
    await p.click('#modal .btn.danger'); await p.wait_for_timeout(1500)
    t4 = await text()
    check('w%d pic: the × on a picture deletes its file and its line' % w, '![Error cloud]' not in t4 and 'Intro paragraph' in t4 and any('-cloud.svg' in u for u in g['deleted']) and not await p.evaluate("!!Array.from(document.querySelectorAll('#th-page .md-fig')).filter(f => f.dataset.src === 'cloud.svg').length"), t4)
    await p.wait_for_timeout(2500)
    st = (await synced(p, g))['thesis']['pages'][-1]
    check('w%d pic: the note reaches GitHub with its picture lines' % w, st['id'] == 'pgp' and '![diagram](diagram.png)' in st['blocks'][0]['text'] and line in st['blocks'][0]['text'], st['blocks'][0]['text'][:300])
    check('w%d pic: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

def cbox_board():
    b = pic_board(); th = b['thesis']
    th['pages'].append({'id': 'pgq', 'title': 'Second idea', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 4, 'updated': 4, 'parked': None, 'card': 'lit.papers|c1', 'ann': [],
                        'blocks': [{'role': 'note', 'text': 'Another note on the same paper.'}]})
    th['lists']['lit.papers'][0]['ref'] = {'key': 'smith2020sample', 'type': 'article', 'authors': ['Smith, Ann', 'Lee, Bo', 'Cho, Di'], 'title': 'Sample paper on observability', 'year': '2020'}
    return b

async def card_box(browser, w):   # This card: the open card's notes in a box under the notebook, only while that card or one of its notes is open
    g, route0 = ns['fake_github'](cbox_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route0); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    box = """() => { const b = document.getElementById('th-cbox'); if (!b || b.hidden || !b.offsetParent) return null;
      return { card: (b.querySelector('.th-cbox-t') || {}).textContent, by: (b.querySelector('.th-cbox-by') || {}).textContent,
               notes: Array.from(b.querySelectorAll('.th-cbox-list .th-item')).map(x => x.textContent + (x.classList.contains('is-on') ? '*' : '')) }; }"""
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    back = "(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"
    if w < 500: await p.evaluate(back); await p.wait_for_timeout(300)
    await p.evaluate("(() => { const s = document.querySelector('[data-act=\"th-sec\"][data-sec=\"lit\"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"pg1\"]').click()"); await p.wait_for_timeout(500)
    if w < 500: await p.evaluate(back); await p.wait_for_timeout(300)
    check('w%d box: a note of no card open, no box' % w, await p.evaluate(box) is None)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    await p.evaluate("(() => { const b = document.querySelector('[data-act=\"th-card-toggle\"][data-id=\"c1\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(300)
    if w > 500:
        bx = await p.evaluate(box)
        check('w%d box: an open card shows its notes under the notebook' % w, bx and bx['card'] == 'Sample paper on observability' and bx['by'] == 'Smith et al. 2020 · 2 notes' and bx['notes'] == ['Picture note', 'Second idea'], bx)
        pos = await p.evaluate("[document.querySelector('.th-index').getBoundingClientRect().bottom, document.getElementById('th-cbox').getBoundingClientRect().top, document.getElementById('th-cbox').getBoundingClientRect().left, document.querySelector('.th-index').getBoundingClientRect().left]")
        check('w%d box: its own box, right under the notebook' % w, 0 < pos[1] - pos[0] < 30 and abs(pos[2] - pos[3]) < 2, pos)
    await p.evaluate("document.querySelector('.th-noterow[data-pid=\"pgp\"] [data-act=\"th-open\"]').click()"); await p.wait_for_timeout(700)
    if w > 500:
        bx = await p.evaluate(box)
        check('w%d box: reading a note, its card’s notes are there, this one marked' % w, bx and bx['notes'] == ['Picture note*', 'Second idea'], bx)
        await p.evaluate("document.querySelector('#th-cbox [data-act=\"th-open\"][data-id=\"pgq\"]').click()"); await p.wait_for_timeout(500)
        check('w%d box: a tap opens the other note' % w, await p.evaluate("document.getElementById('th-page').dataset.id") == 'pgq' and (await p.evaluate(box))['notes'] == ['Picture note', 'Second idea*'])
        await p.evaluate("document.querySelector('#th-cbox [data-act=\"th-note-add\"]').click()"); await p.wait_for_timeout(300)
        check('w%d box: + Note asks for the main idea right there' % w, await p.evaluate("document.activeElement && document.activeElement.id") == 'th-cbox-nn')
        await p.keyboard.type('Third idea'); await p.keyboard.press('Enter'); await p.wait_for_timeout(600)
        nw = await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.pages.filter(x => x.title === 'Third idea')[0] || null)")
        bx = await p.evaluate(box)
        check('w%d box: the new note belongs to the card, opens, and joins the box' % w, nw and nw['card'] == 'lit.papers|c1' and await p.evaluate("document.getElementById('th-page').dataset.id") == nw['id'] and bx and bx['notes'][-1] == 'Third idea*', [nw, bx])
        await p.evaluate("document.querySelector('#th-cbox .th-cbox-card').click()"); await p.wait_for_timeout(500)
        check('w%d box: the title goes back to the card, open' % w, await p.evaluate("document.getElementById('th-page').dataset.id") == 'th:stage' and await p.evaluate("!!document.querySelector('#th-page .th-noterow[data-pid=\"pgq\"]')"))
        await p.evaluate("(() => { const s = document.querySelector('[data-act=\"th-sec\"][data-sec=\"lit\"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); })()"); await p.wait_for_timeout(300)
        await p.evaluate("document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"pg1\"]').click()"); await p.wait_for_timeout(500)
        check('w%d box: a note of no card, no box' % w, await p.evaluate(box) is None)
    else:
        check('w%d box: hidden while reading on a phone' % w, await p.evaluate(box) is None and await p.evaluate("document.getElementById('th-page').dataset.id") == 'pgp')
        await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(400)
        bx = await p.evaluate(box)
        check('w%d box: back on the notebook, the card’s notes are under it' % w, bx and bx['notes'] == ['Picture note*', 'Second idea'], bx)
    check('w%d box: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

def solo_board():
    b = board(); th = b['thesis']; th['stage'] = 'lit'
    th['groups'] = {'lit.papers': [{'id': 'g1', 'name': 'Start here'}, {'id': 'g2', 'name': 'Later on'}]}
    th['lists']['lit.papers'] = [{'id': 'c1', 'title': 'Sample paper on observability', 'status': 'toread', 'f': {}, 'created': 1, 'links': [], 'g': 'g1'},
                                 {'id': 'c2', 'title': 'A chapter on linear algebra', 'status': 'toread', 'f': {}, 'created': 2, 'links': [], 'g': 'g1', 'focus': 'Skim sections 1 and 2'},
                                 {'id': 'c3', 'title': 'A survey of sleep and memory', 'status': 'carded', 'f': {}, 'created': 3, 'links': [], 'g': 'g2', 'take': 'Sleep helps memory stick.'},
                                 {'id': 'c4', 'title': 'A loose paper', 'status': 'toread', 'f': {}, 'created': 4, 'links': []}]
    return b

async def card_focus(browser, w):   # card focus: the viewfinder shows one reading card alone; Esc (after leaving a box) or ← All cards brings the list back; nothing saved
    g, route0 = ns['fake_github'](solo_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route0); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    look = """() => { const pg = document.getElementById('th-page'), q = s => Array.from(pg.querySelectorAll(s));
      return { cards: q('.th-card').map(c => c.dataset.cid + (c.classList.contains('is-open') ? '*' : '')), groups: q('.th-grp').length, add: q('.th-add').length, head: q('.th-list-h').length,
               bar: q('.th-solo-bar').length, on: q('.th-solo-btn[aria-pressed="true"]').length }; }"""
    rev = "JSON.parse(localStorage.getItem('kepler:v1')).rev"
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(500)
    r0 = await p.evaluate(rev); a = await p.evaluate(look)
    check('w%d focus: the list shows its groups, cards and add box first' % w, a['groups'] == 3 and a['add'] == 1 and a['bar'] == 0 and 'c2' in a['cards'], a)
    await p.click('#th-page [data-act="th-solo"][data-id="c2"]'); await p.wait_for_timeout(300)
    a = await p.evaluate(look)
    check('w%d focus: the viewfinder shows that card alone, open, with no groups, counts or add box' % w, a == {'cards': ['c2*'], 'groups': 0, 'add': 0, 'head': 0, 'bar': 1, 'on': 1}, a)
    check('w%d focus: the Esc hint shows only with a keyboard' % w, await p.evaluate("getComputedStyle(document.querySelector('.th-solo-bar .kbd')).display === 'none'") == (w < 500))
    await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    a = await p.evaluate(look)
    check('w%d focus: Esc brings the list back, the same card open and focused' % w, a['groups'] == 3 and a['bar'] == 0 and 'c2*' in a['cards'] and await p.evaluate("document.activeElement && document.activeElement.dataset.id") == 'c2', a)
    await p.click('#th-page [data-act="th-solo"][data-id="c2"]'); await p.wait_for_timeout(300)
    await p.evaluate("document.querySelector('[data-act=\"th-card-more\"][data-id=\"c2\"]').click()"); await p.wait_for_timeout(200)   # Details (25 Dec)
    await p.click('#th-ct-c2'); await p.keyboard.press('Escape'); await p.wait_for_timeout(250)
    a = await p.evaluate(look)
    check('w%d focus: Esc in a box only steps out of the box' % w, a['bar'] == 1 and await p.evaluate("document.activeElement.id") != 'th-ct-c2', a)
    await p.keyboard.press('Escape'); await p.wait_for_timeout(250)
    check('w%d focus: the next Esc leaves' % w, (await p.evaluate(look))['bar'] == 0)
    await p.click('#th-page [data-act="th-grp-fold"][data-gid="_none"]'); await p.wait_for_timeout(250)
    await p.click('#th-page [data-act="th-solo"][data-id="c4"]'); await p.wait_for_timeout(300)
    check('w%d focus: a card with no group works too' % w, (await p.evaluate(look))['cards'] == ['c4*'])
    await p.click('#btn-more'); await p.wait_for_timeout(200); await p.keyboard.press('Escape'); await p.wait_for_timeout(250)
    check('w%d focus: Esc with the ⋯ menu open only closes the menu' % w, await p.evaluate("document.getElementById('more-menu').hidden") and (await p.evaluate(look))['bar'] == 1)
    await p.click('#th-page .th-solo-back'); await p.wait_for_timeout(300)
    a = await p.evaluate(look)
    check('w%d focus: ← All cards brings the list back' % w, a['bar'] == 0 and a['groups'] == 3 and 'c4*' in a['cards'], a)
    await p.click('#th-page [data-act="th-grp-fold"][data-gid="g2"]'); await p.wait_for_timeout(250)
    await p.click('#th-page [data-act="th-solo"][data-id="c3"]'); await p.wait_for_timeout(300)
    await p.click('#th-page .th-solo-btn[aria-pressed="true"]'); await p.wait_for_timeout(300)
    check('w%d focus: the lit viewfinder on the card leaves too' % w, (await p.evaluate(look))['bar'] == 0)
    if w > 500:   # no other paper waits in the header; going to another card (a citation, search) focuses that card
        await p.click('#th-page [data-act="th-solo"][data-id="c2"]'); await p.wait_for_timeout(300)
        check('w%d focus: no other paper waits in the header' % w, not await p.evaluate("!!document.querySelector('#th-head .th-nowread, #th-head svg [data-act]')"))
        await p.fill('#th-q', 'sleep'); await p.click('#th-list [data-act="th-card-go"][data-id="c3"]'); await p.wait_for_timeout(400)
        check('w%d focus: going to another card while in focus focuses that card' % w, (await p.evaluate(look))['cards'] == ['c3*'])
        await p.fill('#th-q', ''); await p.wait_for_timeout(200)
        await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
        check('w%d focus: the Reading cards pin shows the whole list' % w, (await p.evaluate(look))['bar'] == 0)
        star = "document.body.getAttribute('data-focus') || ''"   # nested: card focus inside the star's focus; Esc leaves the card first, then the star
        await p.keyboard.press('Control+Shift+KeyF'); await p.wait_for_timeout(400)
        await p.click('#th-page [data-act="th-solo"][data-id="c2"]'); await p.wait_for_timeout(300)
        await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
        check('w%d focus: inside the star’s focus, the first Esc leaves only the card' % w, (await p.evaluate(look))['bar'] == 0 and await p.evaluate(star) == 'thesis')
        await p.keyboard.press('Escape'); await p.wait_for_timeout(400)
        check('w%d focus: the next Esc ends the star’s focus' % w, await p.evaluate(star) == '')
        r0 = await p.evaluate(rev)   # the star's focus is saved on the board; the card's isn't
    check('w%d focus: nothing saved by focusing' % w, await p.evaluate(rev) == r0)
    check('w%d focus: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

SIM_HTML = (b'<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;min-height:100%;background:#123456;color:#fff}</style></head><body>'
            b'<header data-note-hide id="hd">HEAD</header><div id="box" style="height:300px">sim body</div><p id="r" style="margin:0;height:20px"></p>'
            b'<script>var r=[];try{parent.document.title="HACKED";r.push("parent:open")}catch(e){r.push("parent:blocked")}'
            b'try{localStorage.setItem("x","1");r.push("storage:open")}catch(e){r.push("storage:blocked")}'
            b'try{top.location="about:blank";r.push("nav:tried")}catch(e){r.push("nav:blocked")}'
            b'try{var w=window.open("about:blank");r.push(w?"popup:open":"popup:blocked")}catch(e){r.push("popup:blocked")}'
            b'document.getElementById("r").textContent=r.join(" ");</script></body></html>')

def away_board():   # g2 is put away until a far day, g3's day has passed; two cards carry a depth
    b = solo_board(); th = b['thesis']
    th['groups'] = {'lit.papers': [{'id': 'g2', 'name': 'Later on', 'away': '2999-01-01'}, {'id': 'g1', 'name': 'Start here'}, {'id': 'g3', 'name': 'Back again', 'away': '2000-01-01'}]}
    th['lists']['lit.papers'][1]['depth'] = 'deep'
    th['lists']['lit.papers'] += [{'id': 'c5', 'title': 'A paper that came back', 'status': 'toread', 'f': {}, 'created': 5, 'links': [], 'g': 'g3'},
                                  {'id': 'c6', 'title': 'A paper for later', 'status': 'toread', 'f': {}, 'created': 6, 'links': [], 'g': 'g2', 'depth': 'skim', 'focus': 'Abstract and figures'}]
    return b

async def fold_left(browser, w):   # 29 Dec: Research's left cards fold away and the page takes the whole width, the line you were on staying put; kept in this browser, and only in Research. 30 Dec: a note is one column in the middle, cards open or folded, and its tables go wider on the same axis
    b = away_board(); b['thesis']['pages'][0]['blocks'][0]['text'] = '\n\n'.join(('## Part %d\n\n' % (i // 4) if i % 4 == 0 else '') + 'Paragraph %d. ' % i + 'Some words to wrap over a few lines. ' * 9 for i in range(40))   # with headings, so there is a closed Outline
    b['thesis']['pages'][0]['blocks'][0]['text'] += '\n\n| One | Two |\n|---|---|\n| ' + 'a long cell ' * 9 + '| ' + 'another long one ' * 9 + '|\n\n| Small | Table |\n|---|---|\n| a | b |'
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode()); n = 'w%d fold: ' % w
    look = """() => { const r = s => { const e = document.querySelector(s), c = e && e.getClientRects().length ? e.getBoundingClientRect() : null; return c && [Math.round(c.left), Math.round(c.right)]; };
      return { wrap: r('#th-wrap'), index: r('.th-index'), page: r('#th-page'), away: r('#th-away'), btn: r('#th-fold'), open: document.querySelector('#th-fold').getAttribute('aria-expanded'), side: document.documentElement.scrollWidth - innerWidth }; }"""
    if w < 500:   # a phone shows the notebook or the page, never both: a fold kept in this browser hides nothing there
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1200); await p.evaluate("localStorage.setItem('polaris:th-fold', '1')")
        await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(700); a = await p.evaluate(look)
        check(n + 'no handle on a phone, and the notebook is there', not a['btn'] and a['index'] and not a['page'], a)
    else:
        await p.set_viewport_size({'width': 830, 'height': 900})   # half a screen
        await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
        await p.fill('#th-q', 'paper for later'); await p.wait_for_timeout(300); await p.click('#th-list [data-act="th-card-go"][data-id="c6"]'); await p.wait_for_timeout(500); await p.fill('#th-q', ''); o = await p.evaluate(look)   # a put-away card shows its group under the page
        await p.click('#th-fold'); await p.wait_for_timeout(200); a = await p.evaluate(look)
        check(n + 'the page takes the whole width, the put-away line under it too', o['index'] and o['page'][0] > o['index'][1] and not a['index'] and a['page'] == a['wrap'] == a['away'] and a['side'] <= 0, [o, a])
        check(n + 'the handle waits on the page\u2019s left edge, still holding the keyboard', a['btn'] and a['btn'][0] < a['page'][0] < a['btn'][1] and a['open'] == 'false' and await p.evaluate("document.activeElement.id") == 'th-fold', a)
        await p.reload(); await p.wait_for_timeout(1800); check(n + 'still folded after a reload', not (await p.evaluate(look))['index'])
        await p.evaluate("location.hash = '#apply'"); await p.wait_for_timeout(500); a = await p.evaluate(look)
        check(n + 'Launchpad keeps its list, and has no handle', a['index'] and a['page'][0] > a['index'][1] and not a['btn'], a)
        await p.evaluate("location.hash = '#research'"); await p.wait_for_timeout(500); await p.keyboard.press('Tab'); await p.focus('#th-fold'); await p.keyboard.press('Enter'); await p.wait_for_timeout(200); a = await p.evaluate(look)
        check(n + 'Enter opens it again', a['index'] == o['index'] and a['page'] == o['page'] and a['open'] == 'true', a)
        await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); document.querySelector('[data-act="th-open"][data-id="pg1"]').click(); }"""); await p.wait_for_timeout(500)
        at = "Math.round(Array.from(document.querySelectorAll('#th-page .md p')).filter(x => x.textContent.indexOf('Paragraph 20.') === 0)[0].getBoundingClientRect().top)"
        await p.evaluate("window.scrollBy(0, %s)" % at); await p.wait_for_timeout(300); tops = [await p.evaluate(at)]
        for _ in range(2): await p.click('#th-fold'); await p.wait_for_timeout(300); tops.append(await p.evaluate(at))
        check(n + 'the paragraph you were on stays where it was', max(tops) - min(tops) <= 3, tops)
        await p.set_viewport_size({'width': 1500, 'height': 900}); await p.wait_for_timeout(300)
        at = at.replace('Paragraph 20.', 'Paragraph 1.'); await p.evaluate("window.scrollBy(0, %s - 60)" % at); await p.wait_for_timeout(300)   # the one before it is cut by the window's edge, and the closed Outline's hidden lines lie over both
        room = """(() => { const g = document.querySelector('#th-page'), c = g.getBoundingClientRect(); return Array.from(g.querySelectorAll('.md, .md-table > table')).map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round((r.left + r.right - c.left - c.right) / 2)]; })
          .concat([[Math.round(g.querySelector('.th-ptitle').getBoundingClientRect().left - g.querySelector('.md').getBoundingClientRect().left), 0]]); })()"""   # width and distance from the middle: the text, a long table, a small one; then the title's left edge against the text's
        got = [[await p.evaluate(room), await p.evaluate(at)]]
        for _ in range(2): await p.click('#th-fold'); await p.wait_for_timeout(300); got.append([await p.evaluate(room), await p.evaluate(at)])
        want = [[[552, 6], [852, 6], [852, 6], [-2, 0]], [[552, 6], [1158, 6], [760, 6], [-2, 0]]]
        check(n + 'the text is the same column in the middle, open or folded; folded, tables are as wide as a sim or the whole page, on the same axis', all(abs(x - y) <= 1 for i in range(3) for a, z in zip(got[i][0], want[i % 2]) for x, y in zip(a, z)), got)
        check(n + 'and the first whole paragraph you saw stays put there too', await p.locator('#th-page .th-outline:not([open])').count() and abs(got[0][1] - 60) <= 1 and max(x[1] for x in got) - min(x[1] for x in got) <= 3, got)
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def comment_bubbles(browser, w):   # 30 Dec: a comment stays with its words: when a sim or a picture comes late, and when its words hold a link (they were looked up without it, and the comment went last)
    b = board(); pg = b['thesis']['pages'][0]; c = lambda i, q: {'id': i, 'kind': 'comment', 'q': q, 'pre': '', 'suf': '', 'c': [{'id': i + 'm', 'text': 'A thought', 'at': 1, 'ed': 0}], 'u': 1}
    pg['blocks'][0]['text'] = 'First, read the [second page](https://example.com/a) slowly.\n\n' + 'Filler sentence for length. ' * 60 + '\n\nThe last line has a comment too.'
    pg['ann'] = [c('cb', 'last line'), c('ca', 'read the second page slowly')]
    g, ctx, p = await setup(browser, w); g['store'](json.dumps(b).encode()); n = 'w%d comment bubbles: ' % w
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("""() => { const s = document.querySelector('[data-act="th-sec"][data-sec="lit"]'); if (s && s.getAttribute('aria-expanded') !== 'true') s.click(); document.querySelector('[data-act="th-open"][data-id="pg1"]').click(); }"""); await p.wait_for_timeout(600)
    at = """() => Array.from(document.querySelectorAll('#th-cmts > .th-cmt')).map(c => { const y = e => e.getBoundingClientRect().top, m = document.querySelector('mark.th-a-comment[data-aid="' + c.dataset.cid + '"]'); return [c.dataset.cid, Math.round(y(c) - y(m)), Math.round(y(m) + scrollY)]; })"""
    a = await p.evaluate(at); check(n + 'in reading order', [x[0] for x in a] == ['ca', 'cb'], a)
    if w > 1200:
        await p.evaluate("document.querySelector('#th-page .md').prepend(Object.assign(document.createElement('div'), { style: 'height:400px' }))"); await p.wait_for_timeout(600); z = await p.evaluate(at)   # it glides there
        check(n + 'level with their words, also after something above them grew', all(abs(x[1]) <= 8 for x in a + z) and z[0][2] - a[0][2] >= 390, [a, z])
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def reading_card(browser, w):   # 25 Dec: an open reading card is its buttons in one row, the paper beside them, what to read as a list, its notes; the rest waits under Details. 29 Dec: its main thing comes first; until it is written, a faint + keeps its place
    b = sim_board(); c = b['thesis']['lists']['lit.papers'][0]
    c.update({'focus': 'Section 2\n- Table 1\nWrite: <b>why</b> it works', 'depth': 'deep', 'take': 'Cats <b>nap</b> in the sun.', 'links': [{'f': 'files/2026-12/aaa999-paper.pdf', 'n': 'A long paper name', 's': 9, 't': 'application/pdf', 'sha': 'z'}],
              'ref': {'key': 'smith2020sample', 'type': 'article', 'authors': ['Smith, Ann', 'Lee, Bo'], 'title': 'Sample paper', 'year': '2020', 'venue': 'Journal of Samples', 'doi': '10.1000/abc0'}})
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    card = "JSON.parse(localStorage.getItem('kepler:v1')).thesis.lists['lit.papers'][0]"
    act = lambda a: p.evaluate("(a) => document.querySelector('.th-card.is-open [data-act=\"' + a + '\"]').click()", a)
    look = """() => { const c = document.querySelector('.th-card[data-cid="c1"]'), q = s => Array.from(c.querySelectorAll(s)), y = s => { const e = c.querySelector(s); return e ? e.getBoundingClientRect().top : -1; };
      return { main: (c.querySelector('.th-main p') || {}).textContent || '', row: q('.th-read-row .chip').map(x => x.textContent), tops: new Set(q('.th-read-row .chip').map(x => Math.round(x.getBoundingClientRect().top))).size, li: q('.th-guide li').map(x => x.textContent), paper: q('.th-paper li').map(x => x.textContent.replace('×', '')),
               href: (c.querySelector('.th-paper a') || {}).href || '', order: [y('.th-main'), y('.th-read-row'), y('.th-paper'), y('.th-guide'), y('.th-notelist'), y('.th-more-t')], in: q('.th-read-row, .th-guide').map(e => e.getBoundingClientRect().left), side: q('.th-paper').map(e => { const a = e.getBoundingClientRect(), b = q('.th-read-row .chip')[4].getBoundingClientRect(); return a.left > b.right && Math.abs(a.top + a.height / 2 - b.top - b.height / 2) < 4; })[0], more: (c.querySelector('.th-more-t') || {}).textContent || '', hidden: !q('.th-ct, .th-ref, .th-csims, .th-have-btn, [data-cg], [data-act="th-card-del"]').length, text: c.textContent }; }"""
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    a = await p.evaluate(look)
    check('w%d card: closed, it says how closely to read, not the points or the main thing' % w, 'Deep read' in a['text'] and 'Section 2' not in a['text'] and 'nap' not in a['text'], a['text'])
    await p.evaluate("document.querySelector('[data-act=\"th-card-toggle\"][data-id=\"c1\"]').click()"); await p.wait_for_timeout(300)
    a = await p.evaluate(look)
    check('w%d card: the main thing, escaped' % w, a['main'] == 'Cats <b>nap</b> in the sun.', a['main'])
    check('w%d card: every button in one row' % w, a['row'] == ['Deep read', 'Skim', 'To read', 'Reading', 'Read'] and a['tops'] == 1, a)
    check('w%d card: what to read is a list, one point per line, escaped' % w, a['li'] == ['Section 2', 'Table 1', 'Write: <b>why</b> it works'], a['li'])
    check('w%d card: the paper is one tap away' % w, a['paper'] == ['Smith & Lee 2020↗', 'PDF'] and a['href'] == 'https://doi.org/10.1000/abc0', a)
    check('w%d card: the paper is beside the buttons on a laptop, under them on a phone; the list is set in' % w, a['side'] == (w > 500) and a['in'][1] - a['in'][0] >= 20, a)
    check('w%d card: the main thing, buttons, paper, list, notes, then Details' % w, a['order'] == sorted(a['order']) and a['order'][0] > 0 and a['more'] == 'Sims and details' and a['hidden'], a)
    await act('th-card-more'); await p.wait_for_timeout(200)
    check('w%d card: Details holds the rest' % w, await p.evaluate("['.th-ct', '.th-ref', '.th-csims', '.th-have-btn', '[data-act=\"th-file-add\"]', '[data-act=\"th-card-del\"]'].every(s => document.querySelector('.th-card.is-open ' + s))"))
    await act('th-card-more'); await p.wait_for_timeout(200)
    check('w%d card: and closes again' % w, (await p.evaluate(look))['hidden'])
    await act('th-fc-edit'); await p.wait_for_timeout(200)
    await p.keyboard.press('Enter'); await p.keyboard.type('Figure 3')
    await p.click('.th-card.is-open [data-act="th-card-status"][data-st="carded"]'); await p.wait_for_timeout(700)
    a = await p.evaluate(look); it = await p.evaluate(card)
    check('w%d card: the pencil edits the list, and a tap on a button still lands' % w, a['li'][-1:] == ['Figure 3'] and it['focus'].endswith('\nFigure 3') and it['status'] == 'carded', it)
    await act('th-tk-edit'); await p.wait_for_timeout(200)
    await p.keyboard.press('Enter'); await p.keyboard.type('Every day.')
    await p.click('.th-card.is-open [data-act="th-card-status"][data-st="reading"]'); await p.wait_for_timeout(700)
    a = await p.evaluate(look); it = await p.evaluate(card)
    check('w%d card: the pencil edits the main thing (a new line is a space), and a tap on a button still lands' % w, a['main'] == it.get('take') == 'Cats <b>nap</b> in the sun. Every day.' and it['status'] == 'reading', it)
    await act('th-tk-edit'); await p.wait_for_timeout(200)
    await p.keyboard.press('Control+A'); await p.keyboard.press('Delete'); await p.evaluate("document.activeElement.blur()"); await p.wait_for_timeout(500)
    await p.click('.th-card.is-open [data-act="th-card-status"][data-st="carded"]'); await p.wait_for_timeout(400)
    a = await p.evaluate(look); it = await p.evaluate(card); spot = await p.evaluate("(() => { const c = document.querySelector('.th-card.is-open'), e = c.querySelector('.th-main-add'); return [e ? e.textContent : '', !!e && e.getBoundingClientRect().top < c.querySelector('.th-read-row').getBoundingClientRect().top, !!c.querySelector('[data-tk]')]; })()")
    check('w%d card: emptied, a faint + keeps its place first on the card, and Read opens no box' % w, a['main'] == '' and 'take' not in it and it['status'] == 'carded' and spot == ['+ Main thing', True, False], (it, spot))
    await act('th-tk-edit'); await p.wait_for_timeout(200)
    await p.keyboard.type('Dogs dream too.'); await p.evaluate("document.activeElement.blur()"); await ns['until'](p, card + ".take === 'Dogs dream too.' && !document.querySelector('[data-tk]')")
    a = await p.evaluate(look); it = await p.evaluate(card)
    check('w%d card: a tap there adds one' % w, a['main'] == it.get('take') == 'Dogs dream too.' and a['order'][0] < a['order'][1], (a['main'], it, a['order']))
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.fill('#th-q', 'dream dogs'); await p.wait_for_timeout(400)
    check('w%d card: search finds a card by its main thing' % w, await p.evaluate("!!document.querySelector('#th-list [data-act=\"th-card-go\"][data-id=\"c1\"]')"))
    check('w%d card: no script errors' % w, not p.errs, p.errs)
    await ctx.close()

async def put_away(browser, w):   # a put-away group is off the page until its day (shown only while one of its cards is open, as from search) and out of the pin's count; Deep read or Skim shows on a card and is set with two chips
    g, route0 = ns['fake_github'](away_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route0); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    look = """() => { const q = (r, s) => Array.from(document.querySelectorAll(r + ' ' + s)), aw = document.getElementById('th-away'), t = aw.querySelector('.th-away-t');
      return { page: q('#th-page', '.th-grp').map(x => x.dataset.gid), away: q('#th-away', '.th-grp').map(x => x.dataset.gid), hidden: aw.hidden, label: t ? t.textContent : '',
               op: +getComputedStyle(aw).opacity, below: aw.getBoundingClientRect().top >= document.getElementById('th-page').getBoundingClientRect().bottom - 8,
               next: (document.querySelector('.th-nowread-t') || {}).textContent || '', chips: q('#view-thesis', '.th-card .th-depth').map(x => x.closest('.th-card').dataset.cid + ':' + x.textContent) }; }"""
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(500)
    a = await p.evaluate(look)
    check('w%d away: a put-away group leaves the list; one whose day has passed is back' % w, a['page'] == ['g1', 'g3', ''] and a['away'] == [] and a['hidden'] and a['label'] == '', a)
    pin = await p.evaluate("(document.querySelector('#th-list [data-id=\"th:stage\"] .th-n') || {}).textContent || ''")
    check('w%d away: the Reading cards pin counts only the current run' % w, pin == '0/4', pin)
    check('w%d away: the header names no paper to read next' % w, a['next'] == '', a)
    check('w%d depth: the level shows in front of the focus line' % w, a['chips'] == ['c2:Deep read'], a)
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.fill('#th-q', 'paper for later'); await p.wait_for_timeout(400)
    await p.click('#th-list [data-act="th-card-go"][data-id="c6"]'); await p.wait_for_timeout(500)
    if w < 500: await p.evaluate("document.getElementById('th-away').scrollIntoView()")
    a = await p.evaluate(look)
    check('w%d away: a card opened from search shows its group under the page, open' % w, a['away'] == ['g2'] and not a['hidden'] and a['below'] and a['op'] > 0.8 and await p.evaluate("!!document.querySelector('#th-away .th-card.is-open[data-cid=\"c6\"]')"), a)
    await p.click('#th-away [data-act="th-card-depth"][data-dp="deep"]'); await p.wait_for_timeout(300)
    if not await p.query_selector('#th-fc-c6'): await p.evaluate("document.querySelector('[data-act=\"th-fc-edit\"][data-id=\"c6\"]').click()")
    await p.click('#th-fc-c6'); await p.keyboard.press('Control+End'); await p.keyboard.type(' first'); await p.wait_for_timeout(1500)
    check('w%d away: typing in a put-away card keeps the box' % w, await p.evaluate("document.activeElement.id") == 'th-fc-c6')
    await p.evaluate("document.activeElement.blur()"); await p.wait_for_timeout(2600)
    sv = (await synced(p, g))['thesis']; c6 = [c for c in sv['lists']['lit.papers'] if c['id'] == 'c6'][0]
    check('w%d depth: a chip sets it, and the board keeps the depth and the put-away day' % w, c6.get('depth') == 'deep' and c6.get('focus') == 'Abstract and figures first' and sv['groups']['lit.papers'][0].get('away') == '2999-01-01' and 'depth' not in [c for c in sv['lists']['lit.papers'] if c['id'] == 'c1'][0], (c6, sv['groups']))
    await p.click('#th-away [data-act="th-card-depth"][data-dp="deep"]'); await p.wait_for_timeout(2600)
    check('w%d depth: a tap on the one that is on clears it' % w, 'depth' not in [c for c in (await synced(p, g))['thesis']['lists']['lit.papers'] if c['id'] == 'c6'][0])
    check('w%d away: no script errors' % w, not p.errs, p.errs)
    await ctx.close()

def sim_board():
    b = pic_board(); th = b['thesis']
    th['lists']['sims.list'].append({'id': 's2', 'title': 'Tilt sim', 'status': 'ok', 'f': {}, 'created': 2, 'p': 'c1',
        'links': [{'f': 'sims/tilt-sim/abc123-Tilt-Sim.html', 'n': 'Tilt Sim.html', 's': len(SIM_HTML), 't': 'text/html', 'sha': 'h1'}]})
    th['lists']['sims.list'].append({'id': 's3', 'title': 'Spare sim', 'status': 'ok', 'f': {}, 'created': 3,
        'links': [{'f': 'sims/spare-sim/abc124-Spare-Sim.html', 'n': 'Spare Sim.html', 's': len(SIM_HTML), 't': 'text/html', 'sha': 'h3'}]})
    th['pages'].append({'id': 'pgs', 'title': 'Sim note', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 5, 'updated': 5, 'parked': None, 'card': 'lit.papers|c1', 'ann': [],
        'blocks': [{'role': 'note', 'text': 'Before the sims.\n\n![The set-up](<Tilt Sim.html>)\n\nBetween the sims.\n\n![Own sim](own.html)\n\n![Lost sim](lost.html)\n\nAfter the sims.\n\n> **Our contribution (not in the papers read):** the tilt hides in the ring.\n\n> **How it benefits us:** a plain quote about a paper.'}],
        'files': [{'f': 'files/2026-12/ddd444-own.html', 'n': 'own.html', 's': len(SIM_HTML), 't': 'text/html', 'sha': 'h2'}]})
    return b

async def sims_menu(browser, w):   # 20 Dec: Sims live in the ⋯ menu, not the notebook; each sim shows on its reading card; no Next to read in the header
    g, route = ns['fake_github'](sim_board())
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    check('w%d sims: no Sims pin in the notebook' % w, not await p.evaluate("!!document.querySelector('#th-list [data-id=\"th:sims\"]')"))
    check('w%d sims: no Next to read in the header' % w, await p.evaluate("!document.querySelector('#th-head .th-nowread') && document.getElementById('th-head').textContent.indexOf('Next to read') < 0"))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(600)
    await p.click('#btn-more'); await p.wait_for_timeout(150)
    names = await p.evaluate("Array.from(document.querySelectorAll('#more-menu button')).filter(b => !b.hidden).map(b => b.textContent)")
    check('w%d sims: the ⋯ menu has Sims, before Themes' % w, 'Sims' in names and names.index('Sims') == names.index('Themes') - 1, names)
    await p.click('#mm-sims'); await p.wait_for_timeout(600)
    a = await p.evaluate("[location.hash, !!document.querySelector('#th-page .th-sims'), Array.from(document.querySelectorAll('#th-page .th-sims .th-simt')).map(x => x.textContent), document.getElementById('more-menu').hidden]")
    check('w%d sims: Sims in the menu opens the library on Research, from another tab' % w, a[0] == '#research' and a[1] and 'Tilt sim' in a[2] and a[3], a)
    use = await p.evaluate("Object.fromEntries(Array.from(document.querySelectorAll('#th-page .th-sims .th-simrow')).map(r => [r.querySelector('.th-simt').textContent, (r.querySelector('.th-simuse') || {}).textContent || '']))")
    check('w%d sims: a sim says which note shows it, or that none does yet' % w, use.get('Tilt sim') == 'In a note: Sim note' and use.get('Spare sim') == 'Not in a note yet', use)   # 25 Dec
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    await p.evaluate("(() => { const b = document.querySelector('#th-page [data-act=\"th-card-toggle\"][data-id=\"c1\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(400)
    await p.evaluate("document.querySelector('[data-act=\"th-card-more\"][data-id=\"c1\"]').click()"); await p.wait_for_timeout(200)   # Details (25 Dec)
    sims = await p.evaluate("Array.from(document.querySelectorAll('#th-page .th-card.is-open .th-csims .th-simt')).map(x => x.textContent)")
    check('w%d sims: the open reading card lists its own sim' % w, sims == ['Tilt sim'], sims)
    await p.keyboard.press('Control+Shift+KeyF'); await p.wait_for_timeout(400)
    check('w%d sims: Sims stay in the menu in Research focus' % w, await p.evaluate("document.body.getAttribute('data-focus') === 'thesis' && !document.getElementById('mm-sims').hidden && document.getElementById('mm-library').hidden"))
    await p.keyboard.press('Control+Shift+KeyF'); await p.wait_for_timeout(300)
    check('w%d sims: no script errors' % w, not p.errs, p.errs)
    await ctx.close()

async def sims_in_notes(browser, w):   # a sim in a note: runs in a sealed frame, fits its height, no chip, kept when you type, × (library sim stays; own file goes), the paperclip
    g, route0 = ns['fake_github'](sim_board())
    g['got'], g['put'], g['deleted'] = [], [], []
    async def route(r):
        u, m = r.request.url, r.request.method
        if '/contents/files/' in u or '/contents/sims/' in u:
            if m == 'OPTIONS': return await r.fulfill(status=204, headers=ns['H'])
            if m == 'GET': g['got'].append(u); return await r.fulfill(body=SIM_HTML, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/octet-stream'})
            if m == 'PUT': g['put'].append(u); return await r.fulfill(headers=ns['H'], body=json.dumps({'content': {'sha': 'up%d' % len(g['put'])}}))
            if m == 'DELETE': g['deleted'].append(u); return await r.fulfill(headers=ns['H'], body='{}')
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    pops = []; ctx.on('page', lambda q: pops.append(q))
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    title0 = await p.title()
    if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("(() => { const s = document.querySelector('#th-list [data-act=\"th-open\"][data-id=\"th:stage\"]'); if (s) s.click(); })()"); await p.wait_for_timeout(400)
    await p.evaluate("(() => { const b = document.querySelector('[data-act=\"th-card-toggle\"][data-id=\"c1\"]'); if (b) b.click(); })()"); await p.wait_for_timeout(300)
    await p.evaluate("document.querySelector('.th-noterow[data-pid=\"pgs\"] [data-act=\"th-open\"]').click()"); await p.wait_for_timeout(2200)
    figs = await p.evaluate("""() => Array.from(document.querySelectorAll('#th-page .md-fig')).map(f => { const i = f.querySelector('iframe');
        return { src: f.dataset.src, fr: !!i, sb: i ? i.getAttribute('sandbox') : '', h: i ? Math.round(i.getBoundingClientRect().height) : 0, w: i ? Math.round(i.getBoundingClientRect().width) : 0, t: i ? i.title : '',
                 ph: (f.querySelector('.md-fig-ph') || {}).textContent || '', cap: (f.querySelector('figcaption') || {}).textContent || '', bad: f.classList.contains('is-missing'),
                 x: (f.querySelector('.md-fig-x') || {}).title || '', go: !!f.querySelector('.md-fig-go') }; })""")
    by = {f['src']: f for f in figs}
    lib, own = by.get('Tilt Sim.html', {}), by.get('own.html', {})
    check('w%d sim: a sim from the Sims library runs in the note' % w, lib.get('fr') and lib.get('cap') == 'The set-up' and lib.get('t') == 'The set-up', lib)
    check('w%d sim: an HTML file attached to the note runs in the note' % w, own.get('fr') and own.get('cap') == 'Own sim', own)
    check('w%d sim: the frame allows scripts and nothing else' % w, lib.get('sb') == 'allow-scripts' and own.get('sb') == 'allow-scripts', [lib.get('sb'), own.get('sb')])
    check('w%d sim: a sim file that isn’t there says so' % w, by.get('lost.html', {}).get('bad') and 'No sim file called' in by['lost.html']['ph'], by.get('lost.html'))
    inner = []
    for fr in p.frames:
        if fr == p.main_frame: continue
        try:
            inner.append(await fr.evaluate("() => ({ r: (document.getElementById('r') || {}).textContent || '', hd: document.getElementById('hd') ? getComputedStyle(document.getElementById('hd')).display : '?', bg: getComputedStyle(document.body).backgroundColor, bgh: getComputedStyle(document.documentElement).backgroundColor })"))
        except Exception as e: inner.append({'err': str(e)})
    sims = [x for x in inner if x.get('r')]
    check('w%d sim: both sims ran their own script' % w, len(sims) == 2, inner)
    check('w%d sim: a sim can’t reach Polaris, its storage or the tab, and can’t open windows' % w, len(sims) == 2 and all(x['r'] == 'parent:blocked storage:blocked nav:blocked popup:blocked' for x in sims) and await p.title() == title0 and not pops, [sims, await p.title(), len(pops)])
    check('w%d sim: in a note the sim has no background of its own and hides its own title' % w, len(sims) == 2 and all(x['bg'] == 'rgba(0, 0, 0, 0)' and x['bgh'] == 'rgba(0, 0, 0, 0)' and x['hd'] == 'none' for x in sims), sims)
    check('w%d sim: the frame fits the sim’s height' % w, 300 <= lib.get('h', 0) <= 360 and 300 <= own.get('h', 0) <= 360, [lib.get('h'), own.get('h')])
    fit = await p.evaluate("(() => { const i = document.querySelector('#th-page iframe.md-sim').getBoundingClientRect(), b = document.querySelector('#th-page').getBoundingClientRect(), m = document.querySelector('#th-page .th-blocks').getBoundingClientRect(); return [i.left, i.right, b.left, b.right, i.left + i.width / 2, m.left + m.width / 2]; })()")   # it may go wider than the text (30 Dec)
    check('w%d sim: the sim fits the page and stands centered on the text' % w, fit[0] >= fit[2] and fit[1] <= fit[3] and abs(fit[4] - fit[5]) < 2, fit)
    chips = await p.evaluate("Array.from(document.querySelectorAll('#th-page .th-pf .th-file span')).map(s => s.textContent)")
    check('w%d sim: a sim shown in the text gets no chip' % w, chips == [], chips)
    check('w%d sim: each sim has Open and ×, and a library sim’s × says it only leaves the note' % w, lib.get('go') and own.get('go') and 'out of the note' in lib.get('x', '') and own.get('x') == 'Delete this sim', [lib.get('x'), own.get('x')])
    text = lambda: p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.pages.filter(x => x.id === 'pgs')[0].blocks.map(b => b.text).join('\\n\\n'))")
    caret = """(n) => { const root = document.querySelector('#th-page .th-blocks'), w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let t;
      while ((t = w.nextNode())) { const k = t.nodeValue.indexOf(n); if (k >= 0) { t.parentNode.closest('[data-ed]').focus(); const r = document.createRange(); r.setStart(t, k + n.length); r.collapse(true);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r); return true; } } return false; }"""
    await p.evaluate(caret, 'Between the sims.'); await p.keyboard.type(' More.'); await p.wait_for_timeout(1500)
    t1 = await text()
    check('w%d sim: typing keeps every sim line as it was' % w, 'Between the sims. More.' in t1 and all(x in t1 for x in ('![The set-up](<Tilt Sim.html>)', '![Own sim](own.html)', '![Lost sim](lost.html)')), t1)
    check('w%d sim: typing leaves the running sims in place' % w, await p.evaluate("document.querySelectorAll('#th-page iframe.md-sim').length") == 2)
    await p.set_input_files('#th-page input[data-page-up]', files=[{'name': 'Roll demo.html', 'mimeType': 'text/html', 'buffer': SIM_HTML}]); await p.wait_for_timeout(2800)
    t2 = await text()
    check('w%d sim: the paperclip uploads an HTML sim and puts it at the end of the note' % w, t2.rstrip().endswith('![Roll demo](<Roll demo.html>)') and any('Roll-demo.html' in u for u in g['put']), [t2[-80:], g['put']])
    check('w%d sim: it runs at once' % w, await p.evaluate("!!Array.from(document.querySelectorAll('#th-page .md-fig')).filter(f => f.dataset.src === 'Roll demo.html' && f.querySelector('iframe.md-sim')).length"))
    await p.evaluate("Array.from(document.querySelectorAll('#th-page .md-fig')).filter(f => f.dataset.src === 'Tilt Sim.html')[0].querySelector('.md-fig-x').click()"); await p.wait_for_timeout(300)
    body = await p.evaluate("(document.querySelector('#modal') || {}).textContent || ''")
    await p.click('#modal .btn.danger'); await p.wait_for_timeout(1500)
    t3 = await text(); lst = await p.evaluate(STORED + "JSON.parse(localStorage.getItem('kepler:v1')).thesis.lists['sims.list'].filter(x => x.id === 's2')[0].links.length)")
    check('w%d sim: a library sim’s × takes it out of the note only' % w, '![The set-up]' not in t3 and 'Before the sims' in t3 and lst == 1 and not any('/contents/sims/' in u for u in g['deleted']) and 'stays in your Sims' in body, [t3[:120], lst, g['deleted'], body[:80]])
    await p.evaluate("Array.from(document.querySelectorAll('#th-page .md-fig')).filter(f => f.dataset.src === 'own.html')[0].querySelector('.md-fig-x').click()"); await p.wait_for_timeout(300)
    await p.click('#modal .btn.danger'); await p.wait_for_timeout(1500)
    t4 = await text()
    check('w%d sim: the × on the note’s own sim deletes its file and its line' % w, '![Own sim]' not in t4 and 'Between the sims' in t4 and any('-own.html' in u for u in g['deleted']), [t4[:160], g['deleted']])
    await p.wait_for_timeout(2500)
    st = [x for x in (await synced(p, g))['thesis']['pages'] if x['id'] == 'pgs'][0]
    check('w%d sim: the note reaches GitHub with its sim line' % w, '![Roll demo](<Roll demo.html>)' in st['blocks'][0]['text'] and '![Lost sim](lost.html)' in st['blocks'][0]['text'], st['blocks'][0]['text'][:300])
    ours = await p.evaluate("(() => { const q = Array.from(document.querySelectorAll('#th-page .md blockquote')); const c = e => getComputedStyle(e); return q.map(e => [e.className, c(e).borderLeftColor, c(e).backgroundColor !== 'rgba(0, 0, 0, 0)', (e.querySelector('strong') ? c(e.querySelector('strong')).color : '')]); })()")
    check('w%d note: a quote that opens with a bold “Our contribution” gets the amber mark; any other quote does not' % w, len(ours) == 2 and ours[0][0] == 'md-ours' and ours[0][1] == 'rgb(232, 184, 114)' and ours[0][2] and ours[0][3] == 'rgb(232, 184, 114)' and ours[1][0] == '' and not ours[1][2], ours)
    check('w%d sim: no page errors' % w, not p.errs, p.errs[:2]); await ctx.close()

INTRO_TAPS = [(None, 'moon'), (None, 'incense'), (19, 'incense'), (None, 'moon'), (39, 'launch'), (None, 'moon')]   # since 28 Dec: the moon and the incense film in turn, and every 40th time the launch. (intros this device has shown, the film that follows)
INTRO_LEAD = {'incense': 7.15, 'launch': 11.19, 'moon': 7.05}   # seconds of film before the page's star
BEE_LINE = 'Aerodynamically, the bumblebee shouldn’t be able to fly, but the bumblebee doesn’t know that, so it goes on flying anyway.'
INTRO_NOW = """() => { const e = document.getElementById('intro'); if (!e) return null; let lit = 0;
  const c = e.querySelector('.intro-sky'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let k = 3; k < d.length; k += 36) if (d[k] > 10) lit++;
  const n = e.querySelector('.intro-n');
  const w = e.querySelector('.intro-ns .w'), by = e.querySelector('.intro-by');
  const see = Math.max(...['.intro-q', '.intro-by', '.intro-star'].map(s => +getComputedStyle(e.querySelector(s)).opacity));
  return { scene: e.dataset.scene, lit: lit, see: see, q: e.querySelector('.intro-q').textContent, by: by.textContent, bd: parseFloat(getComputedStyle(by).animationDelay), n: n ? [n.textContent, n.lang] : null,
    lead: e.classList.contains('is-lead'), w0: w ? parseFloat(w.style.animationDelay) : null, qd: parseFloat(getComputedStyle(e.querySelector('.intro-q')).animationDelay) }; }"""
def ns_board(): return dict(board(), mission={'title': 'North Star', 'goals': [{'id': 'g1', 'title': 'Understand one hard thing deeply', 'date': None, 'done': False, 'placeholder': False}]})
def intro_lines():   # the intro's own list, read from the app: [text, who said it] or [what it means, who, saying, lang]
    t = open(APP, encoding='utf-8').read(); i = t.index('var INTRO_Q = [') + 15
    return json.loads('[' + re.sub(r'(?m)^ *//.*$', '', t[i:t.index('\n  ];', i)]) + ']')
def quote_id(q):   # the same id the app gives it (quoteId, thHash)
    b, h, out = ((q[2:3] or [''])[0] or q[0]).encode('utf-16-le'), 2166136261, ''
    for i in range(0, len(b), 2): h = (h ^ (b[i] | b[i + 1] << 8)) * 16777619 & 0xffffffff
    while h: h, d = divmod(h, 36); out = '0123456789abcdefghijklmnopqrstuvwxyz'[d] + out
    return out
def shown(q): return ((q[2:3] or [''])[0] + q[0], q[1])   # its words on the screen, and who said it
def all_but(ids, rest, round=1): return [{'id': i, 'round': round} for i in ids if i not in rest]

async def intro_scenes(browser, w):   # the intro on a tap of the name: which film comes; the bee line stays one line
    lines = [shown(q) for q in intro_lines()]
    h = 900 if w > 500 else 844
    for still in (False, True):
        g, route = ns['fake_github'](ns_board())
        ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500, reduced_motion='reduce' if still else 'no-preference')
        await ctx.route('**/*', route); await ctx.add_init_script(SEED)
        p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
        tag = 'w%d intro%s' % (w, ' (reduced motion)' if still else '')
        if not still:
            bee = await p.evaluate("[document.querySelectorAll('#bee .bee-q').length, (document.querySelector('#bee .bee-q') || {}).textContent]")
            check(tag + ': the bee line is the one bumblebee line again', bee == [1, BEE_LINE], bee)
        seen = []
        for shown_n, _ in INTRO_TAPS:
            if shown_n: await p.evaluate("n => localStorage.setItem('polaris:intro-film', n)", shown_n)
            a = await p.evaluate("ms => new Promise(r => { document.getElementById('btn-intro').click(); setTimeout(() => r((" + INTRO_NOW + ")()), ms); })", 300 if still else 1000)   # timed inside the page: well before the words come up, also when the computer is busy
            await p.click('#intro', position={'x': 20, 'y': 20}); await p.wait_for_timeout(150 if still else 1500)
            if a: a['gone'] = await ns['until'](p, "!document.getElementById('intro')")
            seen.append(a)
        sc = [x and x['scene'] for x in seen]
        check(tag + ': the name plays the moon and the incense film in turn, and every 40th time the launch', sc == [x for _, x in INTRO_TAPS], sc)
        if still: check(tag + ': nothing waits: the scene shows finished, with the words', all(x and not x['lead'] and x['w0'] < 3.5 for x in seen), [x and [x['lead'], x['w0']] for x in seen])
        else: check(tag + ': the film plays first, then the star, the line, who said it, and the North Star line under it', all(x and x['lead'] and abs(x['qd'] - 0.6 - INTRO_LEAD[x['scene']]) < 0.02 and x['qd'] < x['bd'] < x['w0'] for x in seen), [x and [x['lead'], x['qd'], x['bd'], x['w0']] for x in seen])
        check(tag + ': every scene draws its sky', all(x and x['lit'] > 60 for x in seen), [x and x['lit'] for x in seen])
        if still: check(tag + ': a line, and who said it', all(x and (x['q'], x['by']) in lines for x in seen), [x and [x['q'], x['by']] for x in seen])
        else: check(tag + ': no line while the film plays', all(x and x['see'] == 0 and bool(x['q'] and x['by']) == (x['scene'] != 'launch') for x in seen), [x and [x['see'], x['q'], x['by']] for x in seen])   # the painted films have it from the start, unseen: the cranes fly around the words, and the hall and its carp make room for them
        check(tag + ': a tap closes it', all(x and x['gone'] for x in seen))
        check(tag + ': no page errors', not p.errs, p.errs[:2])
        await ctx.close()
    # by itself: once in each 4-hour block (tests normally keep it away, so this one pretends not to be a test)
    b0 = ns_board(); b0['quotes'] = all_but([quote_id(q) for q in intro_lines()[1:]], [])   # one line left in this round
    g, route = ns['fake_github'](b0)
    ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED); await ctx.add_init_script("Object.defineProperty(Navigator.prototype, 'webdriver', { get: () => false })")
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(2500)
    a = await p.evaluate(INTRO_NOW); key = await p.evaluate("localStorage.getItem('polaris:intro')")
    check('w%d intro: shows by itself on the first open in a block, with a scene' % w, a and a['scene'] == 'moon' and a['lit'] > 60 and key, [a and a['scene'], key])
    await p.click('#intro', position={'x': 20, 'y': 20}); await p.wait_for_timeout(1500)
    await p.reload(); await p.wait_for_timeout(2500)
    check('w%d intro: not again in the same block' % w, not await p.evaluate("!!document.getElementById('intro')"))
    await p.click('#btn-intro'); await p.wait_for_timeout(1500)
    b = await p.evaluate(INTRO_NOW)
    check('w%d intro: then the name plays the incense film' % w, b and b['scene'] == 'incense', b and b['scene'])
    await p.click('#intro', position={'x': 20, 'y': 20}); await p.wait_for_timeout(1500)
    # The moon film looks at its line once more while it plays, on the board as it is by then. This browser's copy has one line left; meanwhile
    # another device saw that one and all the rest of the next round but the Japanese proverb, so the proverb must come.
    Q = intro_lines(); ids = [quote_id(q) for q in Q]; say = [i for i, q in enumerate(Q) if q[2:3] == ['七転び八起き']][0]
    o = saved(g); o['rev'] += 1; o['quotes'] = all_but(ids, ids[say:say + 1], 2); g['store'](json.dumps(o).encode())
    await p.evaluate("localStorage.removeItem('polaris:intro')"); await p.reload()
    await ns['until'](p, "(document.querySelector('#intro .intro-by') || {}).textContent === 'Japanese proverb'", 20000); a = await p.evaluate(INTRO_NOW)
    check('w%d intro: and the next block the moon film again' % w, a and a['scene'] == 'moon', a and a['scene'])
    check('w%d intro: a line another device just showed is skipped, and a saying shows in its own script above what it means' % w, a and a['n'] == ['七転び八起き', 'ja'] and (a['q'], a['by']) == ('七転び八起きFall seven times, stand up eight.', 'Japanese proverb'), a and [a['n'], a['q'], a['by']])
    await p.wait_for_timeout(9000); s = [x for x in (await synced(p, g)).get('quotes', []) if x['id'] == ids[say]]
    check('w%d intro: once shown, it is locked on the board' % w, s == [{'id': ids[say], 'round': 2}], s)
    check('w%d intro: no page errors on its own' % w, not p.errs, p.errs[:2])
    await ctx.close()

async def intro_incense(browser):   # the incense film: it waits for its paintings, a school of carp swims by, the sun is in at the end, and no work once it stands still
    see = """() => { const c = document.querySelector('.intro-sky'), g = c.getContext('2d'), d = g.getImageData(0, Math.round(c.height * 0.5), c.width, Math.round(c.height * 0.22)).data; let carp = 0, sun = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 1] > 60 && d[i + 1] < 130 && d[i + 2] < 90) carp++;
      for (let y = 0.7; y < 0.99; y += 0.01) sun = Math.max(sun, g.getImageData(Math.round(c.width * 0.45), Math.round(c.height * y), 1, 1).data[0]); return [Math.round(1000 * carp / (d.length / 4)) / 10, sun]; }"""   # how much of the middle is the orange of the carp, in %, and how bright the floor of the hall is
    for still in (True, False):
        g, route = ns['fake_github'](ns_board()); ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, reduced_motion='reduce' if still else 'no-preference')
        await ctx.route('**/*', route); await ctx.add_init_script(SEED); p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800); tag = 'incense film%s: ' % (' (reduced motion)' if still else '')
        await p.evaluate("localStorage.setItem('polaris:intro-film', 1)")
        if not still:
            held = await p.evaluate("() => { document.getElementById('btn-intro').click(); return document.getElementById('intro').classList.contains('is-held'); }"); go = await ns['until'](p, "!document.querySelector('#intro.is-held')", 9000); check(tag + 'it waits for its paintings, then starts', held and go, [held, go])
            most = await p.evaluate("async s => { const f = eval(s), t0 = performance.now(); let most = 0; while (performance.now() - t0 < 6200) { most = Math.max(most, f()[0]); await new Promise(r => setTimeout(r, 200)); } return most; }", see); check(tag + 'the smoke becomes a school of carp', most > 4, most)
        else: await p.click('#btn-intro')
        await p.wait_for_timeout(3900 if still else 5700); a = await p.evaluate(INTRO_NOW); check(tag + 'it plays, with a line and who said it', a and a['scene'] == 'incense' and a['q'] and a['by'], a and [a['scene'], a['q'], a['by']])
        m = await p.evaluate(see); check(tag + 'at the end the sun is in the hall and the carp are gone', m[1] > 150 and m[0] < 1, m)
        if not still:
            n = await p.evaluate("""async () => { const P = CanvasRenderingContext2D.prototype, o = P.drawImage; let n = 0; P.drawImage = function () { n++; return o.apply(this, arguments); }; await new Promise(r => setTimeout(r, 600)); P.drawImage = o; return n; }""")
            check(tag + 'once it stands still, nothing is drawn any more', n == 0, n)
        check(tag + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def tree(browser, w):   # 2 Jan: the Tree: it grows when its tab opens, then rests; a house for each topic and a room at the roots for each foundation; a tap shows what to learn, then what to read; passing the test lights it and is saved
    names = ['Springs', 'Levers', 'Pulleys and ropes', 'Gears', 'Screws and wedges', 'Wheels', 'Forces', 'Energy', 'Ramps']   # the ninth has no place on the tree
    tp = [{'id': 't%d' % i, 'name': n, 'tag': 'Ropes' if i == 2 else '', 'line': 'A line about ' + n, 'root': i in (6, 7), 'weeks': i + 1, 'con': ['First idea ' + n, 'Second idea ' + n], 'res': [{'t': 'A book on ' + n, 'w': 'Chapter 2', 'u': 'https://example.org/%d' % i}, {'t': 'Your own notes'}], 'test': 'Explain ' + n, 'done': None} for i, n in enumerate(names)]
    for still in (True, False):
        g, route = ns['fake_github'](dict(board(), tree={'name': 'Machines', 'url': 'https://example.org/sheet', 'topics': tp})); ctx = await browser.new_context(viewport={'width': w, 'height': 844}, reduced_motion='reduce' if still else 'no-preference')
        await ctx.route('**/*', route); await ctx.add_init_script(SEED); p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500); tag = '%d px: the Tree%s: ' % (w, ' (reduced motion)' if still else '')
        moves = "document.querySelector('#view-tree').getAnimations({subtree: true}).filter(a => a.playState === 'running').length"
        await p.click('.view-tab[data-view="tree"]'); await p.wait_for_timeout(300); a = await p.evaluate(moves); await p.wait_for_timeout(2600); b = await p.evaluate(moves); check(tag + ('it is whole at once' if still else 'it grows, then rests'), (a == 0) == still and b == 0, [a, b])
        at = await p.evaluate("[location.hash, [...document.querySelectorAll('main > section')].filter(s => !s.hidden).map(s => s.id).join(), !!document.getElementById('btn-new-project').offsetParent, document.documentElement.scrollWidth <= innerWidth]"); check(tag + 'its tab opens it alone, and it fits the window', at == ['#tree', 'view-tree', False, True], at)
        see = await p.evaluate("""() => { const R = e => e.getBoundingClientRect(), H = [...document.querySelectorAll('.tr-hut')], L = H.map(h => R(h.querySelector('span'))), hit = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
          return { n: H.length, words: H.map(h => h.querySelector('span').innerText.replace(/\\s+/g, ' ').trim()), out: L.filter(r => r.left < 0 || r.right > innerWidth).length, over: L.filter((a, i) => L.some((b, j) => j > i && hit(a, b))).length,
            roots: Math.min(...H.slice(-2).map(h => R(h).top)) > Math.max(...H.slice(0, -2).map(h => R(h).top)), rows: document.querySelectorAll('.tr-row').length, sheet: [...document.querySelectorAll('#tr-side a.btn')].map(a => [a.href, a.target, a.rel].join(' ')).join(), side: !document.getElementById('tr-side').hidden }; }""")
        check(tag + 'a house for each topic that has a place, the foundations lowest; every topic is in the list', see['n'] == 8 and see['roots'] and see['rows'] == 9 and see['side'], see)
        check(tag + 'their names stay in the window and off each other (numbers only on a phone)', see['out'] == see['over'] == 0 and see['words'][2] == ('3' if w < 500 else '3 Ropes') and see['words'][6] == 'Forces', see); check(tag + 'the sheet opens in its own tab', see['sheet'] == 'https://example.org/sheet _blank noopener', see['sheet'])
        await p.click('.tr-hut[data-id="t1"]'); await p.wait_for_timeout(500)
        card = await p.evaluate("() => { const s = document.getElementById('tr-side'); return [document.getElementById('tr-t').textContent, [...s.querySelectorAll('h3')].map(h => h.textContent).join(), [...s.querySelectorAll('ol li')].map(l => l.textContent).join(), [...s.querySelectorAll('ul a')].map(a => a.href + ' ' + a.target + ' ' + a.rel).join(), document.querySelector('.tr-hut[aria-pressed=\"true\"]').dataset.id, document.activeElement.id]; }")
        check(tag + 'a tap shows what to learn, then what to read, then its test', card == ['Levers', 'Concepts,Resources,Blank-page test', 'First idea Levers,Second idea Levers', 'https://example.org/1 _blank noopener', 't1', 'tr-t'], card)
        await p.click('#tr-done'); ok = await ns['until'](p, "document.querySelector('.tr-hut[data-id=\"t1\"]').classList.contains('is-lit')"); await p.wait_for_timeout(2600); saved = {x['id']: x['done'] for x in json.loads(g['file'])['tree']['topics']}
        check(tag + 'passing the test is saved on the board, every topic still there', len(saved) == 9 and saved['t1'] and not saved['t0'], saved); check(tag + 'and lights its house', ok and await p.evaluate("getComputedStyle(document.querySelector('.tr-hut[data-id=\"t1\"] .w')).fill !== getComputedStyle(document.querySelector('.tr-hut[data-id=\"t0\"] .w')).fill && document.activeElement.id === 'tr-done'"))
        await p.keyboard.press('Escape'); await p.wait_for_timeout(200); back = await p.evaluate("[document.getElementById('tr-t').textContent, document.activeElement.dataset.id, document.querySelectorAll('.tr-row.is-lit').length]"); check(tag + 'Esc goes back to the list, where you were', back == ['Machines', 't1', 1], back)
        await p.reload(); await p.wait_for_timeout(1800); kept = await p.evaluate("[document.querySelectorAll('.tr-hut.is-lit').length, document.querySelectorAll('.tr-row.is-lit').length]"); check(tag + 'and it is still lit after a reload', kept == [1, 1], kept); check(tag + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()
    g, route = ns['fake_github'](board()); ctx = await browser.new_context(viewport={'width': w, 'height': 844}); await ctx.route('**/*', route); await ctx.add_init_script(SEED); p = await ctx.new_page(); await p.goto(SITE + '#tree'); await p.wait_for_timeout(1500)
    bare = await p.evaluate("[document.querySelectorAll('.tr-hut').length, document.getElementById('tr-side').hidden, document.querySelector('#tr-pic svg').getBoundingClientRect().width > 200]"); check('%d px: the Tree with no topics is just the tree' % w, bare == [0, True, True], bare); await ctx.close()

async def intro_moon(browser):   # the moon film: painted clouds, a clear moon at the end, its own line the first time in a round, and no work once it stands still
    Q = intro_lines(); own = [q for q in Q if q[2:3] == ['寬心守待浮雲散，更改相宜可望為']]; check('moon film: its line is in the list', len(own) == 1, len(own))
    top = """() => { const c = document.querySelector('.intro-sky'), s = document.querySelector('.intro-star').getBoundingClientRect(), k = c.width / c.clientWidth, g = c.getContext('2d'); let m = 0;
      for (let y = 4; y < s.top; y += 4) { const d = g.getImageData(Math.round(c.width / 2), Math.round(y * k), 1, 1).data; m = Math.max(m, d[0]); } return m; }"""   # the brightest point above the star: the moon
    for still in (True, False):
        g, route = ns['fake_github'](ns_board()); ctx = await browser.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, reduced_motion='reduce' if still else 'no-preference')
        await ctx.route('**/*', route); await ctx.add_init_script(SEED); await ctx.add_init_script("if (!sessionStorage.f) { sessionStorage.f = 1; localStorage.setItem('polaris:intro-film', 'launch'); }")   # what an older version left there
        p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800); tag = 'moon film%s: ' % (' (reduced motion)' if still else '')
        if not still:
            held = await p.evaluate("() => { document.getElementById('btn-intro').click(); return document.getElementById('intro').classList.contains('is-held'); }"); go = await ns['until'](p, "!document.querySelector('#intro.is-held')", 9000); check(tag + 'it waits for its paintings, then starts', held and go, [held, go])
        else: await p.click('#btn-intro')
        await p.wait_for_timeout(3900 if still else 11900); a = await p.evaluate(INTRO_NOW)
        check(tag + 'it brings its own line', a and a['scene'] == 'moon' and (a['q'], a['by']) == shown(own[0]), a and [a['scene'], a['q'], a['by']])
        m = await p.evaluate(top); check(tag + 'the moon is out above the star', m > 200, m)
        if still:
            await p.click('#intro', position={'x': 20, 'y': 20}); await p.wait_for_timeout(200); await p.evaluate("localStorage.setItem('polaris:intro-film', 2)"); await p.click('#btn-intro'); await p.wait_for_timeout(500)
            b = await p.evaluate(INTRO_NOW); check(tag + 'the next time in that round it shows another one', b and b['scene'] == 'moon' and b['by'] and b['q'] != a['q'], b and [b['scene'], b['q']])
        else:
            n = await p.evaluate("""async () => { const P = CanvasRenderingContext2D.prototype, o = P.drawImage; let n = 0; P.drawImage = function () { n++; return o.apply(this, arguments); }; await new Promise(r => setTimeout(r, 600)); P.drawImage = o; return n; }""")
            check(tag + 'once it stands still, nothing is drawn any more', n == 0, n)
        check(tag + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

async def intro_deck(browser, w):   # the intro's lines are a shuffled deck: none comes back until all the others have been shown, on any device
    Q = intro_lines(); ids = [quote_id(q) for q in Q]; h = 900 if w > 500 else 844
    if w > 500:
        doc = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'docs', 'intro-quotes.md'), encoding='utf-8').read()
        rows = {tuple(c.strip() for c in r.strip('| ').split(' | ')[:2]): r for r in doc.split('\n') if r.startswith('| ')}
        check('intro lines: plenty, all different, each with a name', len(Q) >= 60 and len(set(ids)) == len(Q) and all(q[1].strip() and (q[0] or q[2]) for q in Q), len(Q))
        miss = [q for q in Q if len(rows.get(((q[2] + (' · ' if q[0] else '') if q[2:3] else '') + q[0], q[1]), '').split(' | ')) != 4]
        check('intro lines: docs/intro-quotes.md says where each one comes from', not miss, miss[:3])
        words = {'ja': r'[\u3040-\u30ff\u4e00-\u9fff]', 'zh-Hant': r'[\u4e00-\u9fff]', 'ko': r'[\uac00-\ud7af]'}; odd = [q for q in Q if len(q) > 2 and not (q[3] in words and re.search(words[q[3]], q[2]))]
        check('intro lines: a saying is Chinese, Japanese or Korean, in its own script', not odd and {q[3] for q in Q if len(q) > 2} == set(words), odd[:3])
    four = Q[:4]   # four left in this round
    b0 = ns_board(); b0['quotes'] = all_but(ids, [quote_id(q) for q in four])
    g, route = ns['fake_github'](b0); left = {shown(q) for q in four}
    async def device():
        ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500, reduced_motion='reduce')   # no film: quicker
        await ctx.route('**/*', route); await ctx.add_init_script(SEED)
        p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800); return ctx, p
    async def play(p, ms):
        await p.click('#btn-intro'); await p.wait_for_timeout(ms); a = await p.evaluate(INTRO_NOW)
        await p.click('#intro', position={'x': 20, 'y': 20}); await p.wait_for_timeout(200); return (a['q'], a['by'])
    def rounds(): return [x['round'] for x in saved(g)['quotes']]
    ctx, p = await device()
    await p.evaluate("() => { document.getElementById('btn-intro').click(); setTimeout(() => document.getElementById('intro').click(), 100); }"); await ns['until'](p, "!document.getElementById('intro')"); await p.wait_for_timeout(3200)   # a quick skip, from inside the page: its line locks after 3 s, and on a busy computer a click from out here can take that long
    await synced(p, g); check('w%d intro deck: a line you skip stays in the deck' % w, len(rounds()) == len(ids) - 4, len(rounds()))
    got = [await play(p, 3900) for _ in range(3)]; await p.wait_for_timeout(2500)
    check('w%d intro deck: only lines still to come, no line twice' % w, len(set(got)) == 3 and set(got) <= left, got)
    await synced(p, g); check('w%d intro deck: they are locked on the board' % w, rounds() == [1] * (len(ids) - 1), len(rounds())); errs = p.errs; await ctx.close()
    ctx, p = await device()
    got.append(await play(p, 3900)); await p.wait_for_timeout(2500)
    check('w%d intro deck: another device shows the one that is left' % w, set(got) == left, got[3])
    recent = {x['id'] for x in (await synced(p, g))['quotes'][-30:]}; new = await play(p, 3900); await p.wait_for_timeout(2500)
    k = [i for i, q in zip(ids, Q) if shown(q) == new]
    await synced(p, g); check('w%d intro deck: then a new round starts, not with a line you just saw' % w, len(k) == 1 and k[0] not in recent and rounds() == [1] * (len(ids) - 1) + [2] and saved(g)['quotes'][-1]['id'] == k[0], [new, rounds()[-3:]])
    check('w%d intro deck: no page errors' % w, not errs and not p.errs, (errs + p.errs)[:2]); await ctx.close()

async def intro_large(browser):   # a laptop gets the large paintings from intro/, a phone the ones in the page, and so does a laptop when they aren't there or come too late
    where = os.path.join(os.path.dirname(os.path.abspath(APP)), 'intro'); have = {n[:-5] for n in os.listdir(where)}; page = open(APP, encoding='utf-8').read()
    arts = set(re.findall(r"(?m)^    (\w+): 'UklG", page)); check('large paintings: one for each in the page', have == arts, have ^ arts)
    for what, w, h in (('there', 1366, 768), ('gone', 1366, 768), ('slow', 1366, 768), ('phone', 390, 844)):
        g, route = ns['fake_github'](ns_board()); asked = []; ctx = await browser.new_context(viewport={'width': w, 'height': h})
        async def art(r):
            asked.append(r.request.url)
            if what == 'slow': await asyncio.sleep(9)   # after the film: at 3 s a slow computer was still reading the small ones, and the large won
            try: await (r.fulfill(status=404, body='') if what == 'gone' else r.fulfill(path=os.path.join(where, r.request.url.split('/')[-1]), headers={'Content-Type': 'image/webp'}))
            except Exception: pass   # the page is closed already
        await ctx.route('**/*', route); await ctx.route('**/intro/*.webp', art); await ctx.add_init_script(SEED); p = await ctx.new_page(); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
        for film, k in ((1, 'incense'), (2, 'moon')):
            got = await p.evaluate("""async (n) => { const P = CanvasRenderingContext2D.prototype, o = P.drawImage, seen = {}; P.drawImage = function (im) { if (this.canvas.isConnected && im.width > 800) seen[im.width] = 1; return o.apply(this, arguments); };
              localStorage.setItem('polaris:intro-film', n); document.getElementById('btn-intro').click(); await new Promise(r => setTimeout(r, 5000)); P.drawImage = o; const e = document.getElementById('intro'), k = e.dataset.scene; e.click(); await new Promise(r => setTimeout(r, 1400)); return [k, Object.keys(seen).map(Number)]; }""", film)
            big, small = {'incense': (4075, 1100), 'moon': (1400, 860)}[k]; large = big in got[1] and small not in got[1]; check('large paintings, %s: the %s film is drawn with %s' % (what, k, 'them' if what == 'there' else 'the small ones'), got[0] == k and bool(got[1]) and bool(large) == (what == 'there') and (what == 'there' or small in got[1]), got)
        check('large paintings, %s: %s' % (what, 'none is asked for' if what == 'phone' else 'no mistakes on the page'), not errs and bool(asked) == (what != 'phone'), [errs[:2], len(asked)]); await ctx.close()

async def themes(browser, w):   # the theme library: Themes in the ⋯ menu, Kurz Space, Pasadena and back, saved on the board, taps still reach the page
    h = 900 if w > 500 else 844
    g, route = ns['fake_github'](board())
    ctx = await browser.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 500, has_touch=w < 500)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    check('w%d themes: Korean Space by default, nothing added' % w, await p.evaluate("!document.documentElement.hasAttribute('data-theme') && !document.getElementById('vfx') && !document.getElementById('pfx')"))
    await p.click('#btn-more'); await p.wait_for_timeout(150); await p.click('#mm-themes'); await p.wait_for_timeout(300)
    cards = await p.evaluate("Array.from(document.querySelectorAll('.thm-card')).map(b => [b.dataset.k, b.getAttribute('aria-pressed'), b.querySelector('.thm-name').firstChild.textContent])")
    check('w%d themes: the library lists all three, Korean Space in use, by those names' % w, cards == [['star', 'true', 'Korean Space'], ['vector', 'false', 'Kurz Space'], ['pasadena', 'false', 'Pasadena']], cards)
    await p.click('.thm-card[data-k="vector"]'); await p.wait_for_timeout(2500)
    st = await p.evaluate("""[document.documentElement.getAttribute('data-theme'), document.querySelector('.thm-card[data-k="vector"]').getAttribute('aria-pressed'), !!document.querySelector('#vfx .v-flag'), !!document.querySelector('#vfx .v-ground'),
      getComputedStyle(document.getElementById('vfx')).pointerEvents, getComputedStyle(document.getElementById('vfx')).zIndex, getComputedStyle(document.querySelector('#vfx .v-flag')).backgroundImage.indexOf('data:image/svg') > -1,
      getComputedStyle(document.querySelector('#vfx .v-flag')).animationName, document.querySelector('meta[name="theme-color"]').content]""")
    check('w%d themes: Kurz Space goes on: its stars, moon surface and flag come in behind the page, still, and its bar colour' % w, st == ['vector', 'true', True, True, 'none', '-1', True, 'none', '#0b1030'], st)
    check('w%d themes: the choice is saved on the board' % w, (await synced(p, g)).get('theme') == 'vector', (await synced(p, g)).get('theme'))
    bv = await p.evaluate("(() => { const v = document.getElementById('vfx'), f = v.querySelector('.v-fill').getBoundingClientRect(); return [v.children.length, Math.round(f.bottom) - innerHeight]; })()")
    check('w%d themes: Kurz Space is stars, ground, craters and the flag, and the moon ground runs on past the bottom edge' % w, bv[0] == 5 and bv[1] >= 60, bv)
    await p.click('#modal-body [data-close]'); await p.wait_for_timeout(300); await p.click('#btn-more'); await p.wait_for_timeout(200)
    check('w%d themes: taps reach the page through the decorations' % w, await p.evaluate("!document.getElementById('more-menu').hidden"))
    await p.click('#mm-themes'); await p.wait_for_timeout(300); await p.click('.thm-card[data-k="pasadena"]'); await p.wait_for_timeout(2500)
    st = await p.evaluate("""(() => { const v = document.getElementById('pfx'), cs = getComputedStyle, lum = c => { const m = c.match(/[\\d.]+/g).map(Number); return (0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]) / 255; };
      return [document.documentElement.getAttribute('data-theme'), !!document.getElementById('vfx'), !!v && v.children.length, cs(v).pointerEvents, cs(v).zIndex, cs(v).position,
        Array.from(v.children).every(d => cs(d).animationName === 'none'), cs(v.querySelector('.pa-flag')).backgroundImage.indexOf('data:image/svg') > -1, Math.round(v.querySelector('.pa-fill').getBoundingClientRect().bottom) - innerHeight >= 60,
        document.querySelector('meta[name="theme-color"]').content, cs(document.documentElement).colorScheme, lum(cs(document.body).backgroundColor) > 0.85, lum(cs(document.body).color) < 0.2,
        lum(cs(document.querySelector('.modal')).backgroundColor) > 0.85, cs(document.querySelector('.logo-btn'), '::before').display]; })()""")
    check('w%d themes: Pasadena goes on, the light one: the moon goes, its street comes in behind the page, still, past the bottom edge, with the flag; light pages, dark words, a light dialog, its bar colour, and the night chart put away' % w,
          st == ['pasadena', False, 11, 'none', '-1', 'fixed', True, True, True, '#fdf2df', 'light', True, True, True, 'none'], st)
    check('w%d themes: that choice is saved on the board as well' % w, (await synced(p, g)).get('theme') == 'pasadena', (await synced(p, g)).get('theme'))
    await p.click('#modal-body [data-close]'); await p.wait_for_timeout(300)
    await p.click('#sb-n'); await p.wait_for_timeout(700)
    nn = await p.evaluate("""(() => { const c = document.querySelector('.calm'), cs = getComputedStyle(c); return [cs.getPropertyValue('--ink').trim(), cs.getPropertyValue('--space').trim(), cs.colorScheme]; })()""")
    check('w%d themes: N keeps its own night under Pasadena' % w, nn == ['#eee7d9', '#090c1a', 'dark'], nn)
    await p.keyboard.press('Escape'); await p.wait_for_timeout(2600)
    if await p.locator('.calm').count(): await p.keyboard.press('Escape'); await p.wait_for_timeout(2600)
    await p.click('#btn-more'); await p.wait_for_timeout(200); await p.click('#mm-themes'); await p.wait_for_timeout(300)
    await p.click('.thm-card[data-k="star"]'); await p.wait_for_timeout(2500)
    st = await p.evaluate("[document.documentElement.hasAttribute('data-theme'), !!document.getElementById('vfx'), !!document.getElementById('pfx')]")
    check('w%d themes: back to Korean Space, the decorations gone' % w, st == [False, False, False] and (await synced(p, g)).get('theme') == 'star', [st, (await synced(p, g)).get('theme')])
    check('w%d themes: no page errors' % w, not p.errs, p.errs[:2])
    await ctx.close()

async def live_theme(browser):   # 15 Dec: a theme switched on one device switches every device, and an older device keeps a newer theme
    b = board(); b['theme'] = 'pasadena'
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900})
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
    def other_device(theme):
        d = saved(g); d['theme'] = theme; d['rev'] = d['rev'] + 1; g['store'](json.dumps(d).encode())
    async def th(): return await p.evaluate("document.documentElement.getAttribute('data-theme')")
    check('live theme: the board\'s theme shows at start', await th() == 'pasadena', await th())
    other_device('vector'); await p.evaluate("window.dispatchEvent(new Event('focus'))"); await p.wait_for_timeout(2000)
    check('live theme: a switch made on another device reaches this open one as soon as its window gets focus', await th() == 'vector', await th())
    looks = g.get('looks', 0)
    other_device('pasadena'); await p.wait_for_timeout(33000)
    check('live theme: and within 30 s with no focus or tab change at all, by reading the folder listing (not the board)', await th() == 'pasadena' and g.get('looks', 0) > looks, [await th(), g.get('looks', 0) - looks])
    await p.wait_for_timeout(2000)
    await p.focus('#td-text'); await p.keyboard.type('half a thought')
    other_device('star'); await p.evaluate("window.dispatchEvent(new Event('focus'))"); await p.wait_for_timeout(2000)
    st = [await th(), await p.input_value('#td-text')]
    check('live theme: nothing is pulled while you type, and what you typed stays', st == ['pasadena', 'half a thought'], st)
    await p.fill('#td-text', ''); await p.evaluate("document.activeElement.blur()"); await p.evaluate("window.dispatchEvent(new Event('focus'))"); await p.wait_for_timeout(2000)
    check('live theme: once you stop typing, the switch arrives', await th() is None, await th())
    check('live theme: no page errors', not p.errs, p.errs[:2])
    await ctx.close()
    # a device running an older Polaris: the board holds a theme this version doesn't know
    b = board(); b['theme'] = 'zz-next'
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900})
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    loads = []; p.on('load', lambda: loads.append(1))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(4000)
    st = await p.evaluate("[document.documentElement.hasAttribute('data-theme'), sessionStorage.getItem('polaris:reload')]")
    check('older device: a theme it doesn\'t know makes it reload once for the newer Polaris (no loop), and it shows the default look meanwhile', st == [False, 'theme zz-next'] and len(loads) == 2, [st, len(loads)])
    await p.fill('#td-text', 'Made on the older device'); await p.press('#td-text', 'Enter'); await p.wait_for_timeout(3500)
    d = (await synced(p, g))
    check('older device: its own changes never reset the newer theme on the board', d.get('theme') == 'zz-next' and 'Made on the older device' in json.dumps(d), d.get('theme'))
    await p.click('#btn-more'); await p.wait_for_timeout(150); await p.click('#mm-themes'); await p.wait_for_timeout(300)
    await p.click('.thm-card[data-k="star"]'); await p.wait_for_timeout(2500)
    check('older device: Korean Space can still be chosen there, and that choice is saved', (await synced(p, g)).get('theme') == 'star', (await synced(p, g)).get('theme'))
    check('older device: no page errors', not p.errs, p.errs[:2])
    await ctx.close()
    # a board still on a theme that was taken out (Pixel Christmas, 23 Dec): the default look, with no reload
    b = board(); b['theme'] = 'xmas'
    g, route = ns['fake_github'](b)
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900})
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    loads = []; p.on('load', lambda: loads.append(1))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(4000)
    st = await p.evaluate("[document.documentElement.hasAttribute('data-theme'), sessionStorage.getItem('polaris:reload')]")
    check('retired theme: a board still on it opens in Korean Space, with no reload', st == [False, None] and len(loads) == 1 and not p.errs, [st, len(loads), p.errs[:2]])
    await ctx.close()

TOUR_HTML = (b'<!doctype html><html><head><meta charset="utf-8"></head><body><p id="m">none</p><script>'
             b'addEventListener("message",function(e){if(e.data&&e.data.polarisTour===1&&typeof e.data.mem==="string")document.getElementById("m").textContent="mem:"+(e.data.mem||"-")});'
             b'parent.postMessage({polarisTour:1,hello:1},"*");'
             b'parent.postMessage({polarisTour:1,save:\'{"v":1,"n":2}\'},"*");'
             b'parent.postMessage({polarisTour:1,save:new Array(9001).join("x")},"*");'
             b'parent.postMessage({polarisSim:1,h:999},"*");'
             b'addEventListener("keydown",function(e){if(e.key==="Escape")parent.postMessage({polarisTour:1,close:1},"*")});'
             b'var r=[];try{localStorage.setItem("x","1");r.push("storage:open")}catch(e){r.push("storage:blocked")}'
             b'try{parent.document.title="HACKED";r.push("parent:open")}catch(e){r.push("parent:blocked")}'
             b'document.body.setAttribute("data-r",r.join(" "));</script></body></html>')

def tour_board(with_note=True):
    b = board(); th = b['thesis']; th['title'] = 'Test research'
    th['lists']['sims.list'].append({'id': 's9', 'title': 'Daily Tour', 'status': 'ok', 'f': {}, 'created': 3,
        'links': [{'f': 'sims/daily-tour/abc123-Daily-Tour.html', 'n': 'Daily Tour.html', 's': len(TOUR_HTML), 't': 'text/html', 'sha': 't1'}]})
    if with_note:
        th['pages'].append({'id': 'pgt', 'title': 'Tour', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 6, 'updated': 6, 'parked': None, 'card': None, 'ann': [],
            'blocks': [{'role': 'note', 'text': 'Open it every day.\n\n![Daily tour](<Daily Tour.html>)'}]})
    return b

async def tour(browser, w):   # the tour: a Research note titled Tour plays its sim full screen from the title card; sealed frame; its own memory only
    for with_note in (False, True):
        g, route0 = ns['fake_github'](tour_board(with_note))
        async def route(r, g=g, route0=route0):
            u, m = r.request.url, r.request.method
            if '/contents/sims/' in u:
                if m == 'OPTIONS': return await r.fulfill(status=204, headers=ns['H'])
                return await r.fulfill(body=TOUR_HTML, headers={'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/octet-stream'})
            return await route0(r)
        ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 800}, is_mobile=w < 500, has_touch=w < 500)
        await ctx.route('**/*', route); await ctx.add_init_script(SEED)
        p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
        await p.goto(SITE + '#todo'); await p.wait_for_timeout(1800)
        on_todo = await p.evaluate("(() => { const b = document.getElementById('btn-tour'); return !!b && b.offsetParent !== null; })()")
        await p.goto(SITE + '#research'); await p.wait_for_timeout(1200)
        word = await p.evaluate("(() => { const b = document.querySelector('#th-head #btn-tour'), r = b && b.getBoundingClientRect(); return !!b && b.offsetParent !== null && r.top >= 0 && r.bottom <= innerHeight && r.right <= innerWidth + 1; })()")
        edit = await p.evaluate("!!document.querySelector('#th-head [data-act=\"th-edit\"]')")
        if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
        pin = await p.evaluate("!!document.querySelector('#th-list [data-act=\"th-tour\"]')")
        if not with_note:
            check('w%d tour: no Tour note, no Tour button and no pin' % w, not word and not on_todo and not pin, [word, on_todo, pin])
            check('w%d tour: a titled title card has no Edit button' % w, not edit)
            await ctx.close(); continue
        check('w%d tour: a Tour note puts a Tour button on the Research title card, in view, in place of Edit' % w, word and not edit, [word, edit])
        check('w%d tour: no Tour button on To-do' % w, not on_todo)
        check('w%d tour: and no second one in the notebook (2 Jan)' % w, not pin)
        title0 = await p.title()
        await p.evaluate("document.querySelector('#th-head #btn-tour').click()"); await p.wait_for_timeout(1500)
        st = await p.evaluate("(() => { const l = document.getElementById('tour'), f = l && l.querySelector('iframe.tour-f'), r = l && l.getBoundingClientRect(); return { open: !!l && !l.hidden, f: !!f, sb: f ? f.getAttribute('sandbox') : '', full: !!r && r.width >= innerWidth - 1 && r.height >= innerHeight - 1, x: !!(l && l.querySelector('.tour-x')) }; })()")
        check('w%d tour: the button plays it full screen, with a close button' % w, st['open'] and st['f'] and st['full'] and st['x'], st)
        check('w%d tour: its frame allows scripts and nothing else' % w, st['sb'] == 'allow-scripts', st['sb'])
        tf = await (await p.query_selector('#tour iframe.tour-f')).content_frame()
        run = await tf.evaluate("() => ({ r: document.body.getAttribute('data-r') || '', m: (document.getElementById('m') || {}).textContent || '' })")
        check('w%d tour: it runs sealed, away from Polaris and its storage' % w, run['r'] == 'storage:blocked parent:blocked' and await p.title() == title0, [run, await p.title()])
        check('w%d tour: the page behind it is hidden while it plays' % w, await p.evaluate("getComputedStyle(document.getElementById('app')).visibility") == 'hidden')
        mem = await p.evaluate("localStorage.getItem('polaris:tour')")
        check('w%d tour: it keeps its own small memory in this browser, and nothing too long' % w, mem == '{"v":1,"n":2}', mem)
        await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
        st2 = await p.evaluate("(() => { const l = document.getElementById('tour'); return { open: !l.hidden, f: !!l.querySelector('iframe'), app: getComputedStyle(document.getElementById('app')).visibility }; })()")
        check('w%d tour: Esc in the tour closes it, the frame goes and the page is back' % w, not st2['open'] and not st2['f'] and st2['app'] == 'visible', st2)
        await p.evaluate("document.querySelector('#th-head #btn-tour').click()"); await p.wait_for_timeout(900)
        await p.evaluate("document.querySelector('#tour .tour-x').focus()"); await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
        check('w%d tour: Esc on Polaris’s side closes it too' % w, await p.evaluate("document.getElementById('tour').hidden"))
        await p.goto(SITE + '#apply'); await p.wait_for_timeout(1200)
        check('w%d tour: no Tour button on Launchpad' % w, not await p.evaluate("(() => { const b = document.getElementById('btn-tour'); return !!b && b.offsetParent !== null; })()"))
        await p.goto(SITE + '#research'); await p.wait_for_timeout(1200)
        if w < 500: await p.evaluate("(() => { const b = document.querySelector('#th-page .th-back'); if (b && b.offsetParent) b.click(); })()"); await p.wait_for_timeout(300)
        await p.evaluate("document.querySelector('#th-head #btn-tour').click()"); await p.wait_for_timeout(1500)
        tf = await (await p.query_selector('#tour iframe.tour-f')).content_frame()
        got = await tf.evaluate("() => (document.getElementById('m') || {}).textContent || ''")
        check('w%d tour: the title card’s button plays it and hands it its memory back' % w, got == 'mem:{"v":1,"n":2}', got)
        await tf.evaluate("() => parent.postMessage({ polarisTour: 1, close: 1 }, '*')")
        await p.wait_for_timeout(300)
        check('w%d tour: the tour can ask to be closed' % w, await p.evaluate("document.getElementById('tour').hidden"))
        await p.wait_for_timeout(800)
        board_txt = g['file'].decode() if isinstance(g['file'], (bytes, bytearray)) else str(g['file'])
        check('w%d tour: nothing of it goes on the board' % w, 'polarisTour' not in board_txt and '"n":2' not in board_txt)
        check('w%d tour: no page errors' % w, not p.errs, p.errs)
        await ctx.close()

PATH_HTML = (b'<!doctype html><html><head><meta charset="utf-8"></head><body><p id="m">none</p><script>'
             b'addEventListener("message",function(e){if(e.source===parent&&e.data&&e.data.polarisPath===1)document.getElementById("m").textContent=JSON.stringify(e.data)});'
             b'parent.postMessage({polarisPath:1,hello:1},"*");parent.postMessage({polarisTour:1,save:"not the tour"},"*");'
             b'parent.postMessage({polarisPath:1,ans:new Array(5001).join("x")},"*");</script></body></html>')
PATH = '''# Path to the essay
One step at a time.

## Part one | Mon
1. Read [A paper on sleep](c1)
   ? What it shows
2. [ ] Play [Count the hours](<Sleep sim.html#hours>)
- Stuck? [Essay draft](pg1) or [the web](https://example.com/help)

> Sleep helps memory, ^1
> and naps count. ^1 ^2

Mine:

## Part two
3. [ ] Do [Your notes](pg1)
4. [ ] Show it to a friend
- Numbers: [sleep_check.py](sleep_check.py)
- The same in MATLAB: [nap_count.m](nap_count.m)

> Nobody asked students. ^3

Mine:'''

async def path(browser, w):   # 29 Dec: a note titled Path leads from step to step: a reading card, a sim, your words, a note, and a step of its own
    b = board(); th = b['thesis']; th['title'] = 'Test research'
    th['lists']['lit.papers'] = [{'id': 'c1', 'title': 'A paper on sleep', 'status': 'toread', 'f': {}, 'created': 1, 'links': []}, {'id': 'c2', 'title': 'Another paper', 'status': 'toread', 'f': {}, 'created': 2, 'links': []}]
    th['lists']['sims.list'] += [{'id': 's8', 'title': 'Sleep sim', 'status': 'ok', 'f': {}, 'created': 3, 'links': [{'f': 'sims/sleep-sim/abc123-Sleep-sim.html', 'n': 'Sleep sim.html', 's': 9, 't': 'text/html', 'sha': 'w1'}]},
                                 {'id': 's9', 'title': 'Sleep check', 'status': 'ok', 'f': {}, 'created': 4, 'links': [{'f': 'sims/sleep-check/abc123-sleep_check.py', 'n': 'sleep_check.py', 's': 9, 't': 'text/x-python', 'sha': 'w2'}, {'f': 'sims/sleep-check/abc124-sleep_check.m', 'n': 'sleep_check.m', 's': 9, 't': 'text/x-matlab', 'sha': 'w4'}]},
                                 {'id': 's10', 'title': 'Nap count', 'status': 'ok', 'f': {}, 'created': 5, 'links': [{'f': 'sims/nap-count/abc123-nap_count.m', 'n': 'nap_count.m', 's': 9, 't': 'text/x-matlab', 'sha': 'w3'}]}]
    th['pages'].append({'id': 'pgp', 'title': 'Path', 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 7, 'updated': 7, 'parked': None, 'card': None, 'ann': [], 'blocks': [{'role': 'note', 'text': PATH}]})
    g, route0 = ns['fake_github'](b)
    async def route(r):
        if r.request.url.split('?')[0].endswith(('nap_count.m', 'sleep_check.m')) and r.request.method == 'GET': return await r.fulfill(body='disp(1)', headers={'Content-Type': 'text/plain', 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
        if '/contents/sims/sleep-sim/' in r.request.url and r.request.method == 'GET': return await r.fulfill(body=PATH_HTML, headers={'Content-Type': 'text/plain', 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*'})
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': w, 'height': 900 if w > 500 else 844}); await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    ck = lambda name, ok, info='': check('w%d path: %s' % (w, name), ok, info)
    text = lambda d: next(x for x in d['thesis']['pages'] if x['id'] == 'pgp')['blocks'][0]['text']
    status = lambda d: d['thesis']['lists']['lit.papers'][0]['status']
    await p.goto(SITE + '#research'); await p.wait_for_timeout(1800)
    pins = await p.evaluate("[...document.querySelectorAll('#th-list .th-pins > .th-pin')].map(x => x.textContent)")
    ck('a button on the title card and the first pin, with how far you are', await p.locator('#th-head #btn-path').is_visible() and pins[:1] == ['Path0/4'], pins)
    await p.click('#btn-path'); await p.wait_for_timeout(400)
    seen = await p.evaluate("""() => ({ title: document.querySelector('#th-page .th-ptitle').textContent, next: document.querySelector('.rt-next-t').textContent, kick: document.querySelector('.rt-next .th-kicker').textContent,
      open: [...document.querySelectorAll('.rt-part-h')].map(b => b.getAttribute('aria-expanded')), lit: document.querySelectorAll('.rt-l.is-lit').length, lines: document.querySelectorAll('.rt-l').length, wide: document.documentElement.scrollWidth })""")
    ck('what comes next leads, and only its part is open', seen == {'title': 'Path to the essay', 'next': 'Read A paper on sleep', 'kick': 'Next · step 1 of 4', 'open': ['true', 'false'], 'lit': 0, 'lines': 2, 'wide': w}, seen)
    links = await p.evaluate("[...document.querySelectorAll('.rt-hints a, .rt-hints .link-btn')].map(x => (x.getAttribute('href') || x.dataset.to) + ' ' + x.textContent)")
    ck('a hint keeps its links', links == ['pg1 Essay draft', 'https://example.com/help the web'], links)
    # 1 · a reading card, alone, with the words it stands behind
    await p.click('.rt-next [data-act="rt-next"]'); await p.wait_for_timeout(500)
    seen = await p.evaluate("""() => ({ cards: document.querySelectorAll('#th-page .th-card').length, quote: document.querySelector('.th-card.is-open .rt-in p').textContent, ask: document.querySelector('.rt-do label').textContent, btn: document.querySelector('.rt-do .btn').textContent })""")
    ck('Continue opens the reading card, with its words of the draft and what to write', seen == {'cards': 1, 'quote': 'Sleep helps memory, and naps count.', 'ask': 'What it shows', 'btn': 'Done, next →'}, seen)
    await p.fill('#rt-ans-1', 'Sleepers recall more.\nThe effect is small.'); await p.wait_for_timeout(700)
    await p.click('[data-act="rt-done"]'); await p.wait_for_timeout(1200)
    # 2 · its sim, full screen and sealed: it is told where it is, and its line and Done come back
    fr = await p.query_selector('#tour iframe.tour-f'); tf = await fr.content_frame()
    told = json.loads(await tf.evaluate("document.getElementById('m').textContent"))
    ck('Done goes on to the sim, which learns its place', told == {'polarisPath': 1, 'start': 'hours', 'n': 2, 'of': 4, 'part': 'Part one', 'draft': '… and naps count.', 'ans': '', 'done': False, 'next': 'Write Part one, in your own words'}, told)
    ck('the sim runs sealed, and leaves the tour alone', await fr.get_attribute('sandbox') == 'allow-scripts' and not await p.evaluate("localStorage.getItem('polaris:tour')"))
    d = await synced(p, g)
    ck('Done marks the card Read, and a line too long for the note is left out', status(d) == 'carded' and 'xxxx' not in text(d), [status(d), text(d)[:200]])
    await tf.evaluate("() => { parent.postMessage({ polarisPath: 1, ans: 'Eight hours.' }, '*'); parent.postMessage({ polarisPath: 1, done: 1 }, '*'); }"); await p.wait_for_timeout(700)
    # your own words, then a note, then a step that leads nowhere
    seen = await p.evaluate("[document.getElementById('tour').hidden, document.querySelector('.rt-next-t').textContent, document.querySelectorAll('.rt-l.is-lit').length, document.activeElement.id]")
    ck('then your own words, with the draft lit', seen == [True, 'Write Part one, in your own words', 2, 'rt-mine-0' if w > 640 else ''], seen)
    await p.fill('#rt-mine-0', 'People who sleep remember more.'); await p.wait_for_timeout(700)
    await p.click('.rt-mine [data-act="rt-next"]'); await p.wait_for_timeout(600)
    seen = await p.evaluate("[document.querySelector('#th-page .th-edtitle').textContent, document.querySelector('#th-page > .rt-in p').textContent, !!document.querySelector('#th-page > .rt-do')]")
    ck('then the note, with its words of the draft and Done', seen == ['Essay draft', 'Nobody asked students.', True], seen)
    await p.click('[data-act="rt-done"]'); await p.wait_for_timeout(500)
    ck('then a step that is ticked on the path itself', await p.locator('.rt-next-t').inner_text() == 'Show it to a friend' and await p.locator('#rt-s-4').is_visible())
    ck('a script in a hint has its Run button', await p.locator('#th-runbtn-s9').is_visible())
    pair = p.locator('#th-runbtn-s9 ~ .th-runbtn')   # 2 Jan: the same code in Python, to run here, and in MATLAB, to take along
    async with p.expect_download(timeout=5000) as dl: await pair.click()
    seen = [await p.locator('#th-runbtn-s9').inner_text(), await pair.all_inner_texts(), (await dl.value).suggested_filename]
    ck('a script in both languages has both buttons', seen == ['▶ Run', ['↓ MATLAB'], 'sleep_check.m'], seen)
    async with p.expect_download(timeout=5000) as dl: await p.click('#th-runbtn-s10')   # 2 Jan: a browser can't run MATLAB, so the file comes down by its own name
    got = await dl.value; seen = [await p.locator('#th-runbtn-s10').inner_text(), got.suggested_filename, open(await got.path()).read(), await p.evaluate("!!document.querySelector('iframe[title=\"Polaris Python\"]')"), len(ctx.pages)]
    ck('a MATLAB script downloads, and starts no Python and no blank tab', seen == ['↓ MATLAB', 'nap_count.m', 'disp(1)', False, 1], seen)
    await p.click('#rt-s-4 .rt-step-b'); await p.wait_for_timeout(300)
    ck('your words stand once, in their part: no box repeats them at the end (2 Jan)', await p.locator('#rt-mine-0').count() <= 1 and await p.locator('.rt-all').count() == 0 and 'Your text so far' not in await p.locator('#th-page').inner_text())
    d = await synced(p, g)
    want = PATH.replace('2. [ ]', '2. [x]').replace('3. [ ]', '3. [x]').replace('4. [ ]', '4. [x]').replace('   ? What it shows\n', '   ? What it shows\n   > Sleepers recall more.\n   > The effect is small.\n').replace('hours>)\n', 'hours>)\n   > Eight hours.\n').replace('Mine:', 'Mine: People who sleep remember more.', 1)
    ck('all of it is in the note, and nothing else in it changed', text(d) == want, text(d))
    await p.click('.rt-part-h[data-i="0"]'); await p.wait_for_timeout(200); await p.click('#rt-s-1 .rt-dot'); await p.wait_for_timeout(300)
    ck('clearing a card\'s step puts the card back to To read', status(await synced(p, g)) == 'toread' and await p.locator('.rt-next-t').inner_text() == 'Read A paper on sleep')
    await p.click('[data-act="th-edit-page"]'); await p.wait_for_timeout(300)
    ck('Edit shows the note as it is written', await p.locator('#thp-text').input_value() == want); await p.click('#modal [data-close]'); await p.wait_for_timeout(200)
    # two devices ticked at once: the merge kept both lines of a step
    o = json.loads(g['file']); o['rev'] += 1; pg = next(x for x in o['thesis']['pages'] if x['id'] == 'pgp'); pg['blocks'][0]['text'] = want.replace('2. [x] Play', '2. [ ] Play [Count the hours](<Sleep sim.html#hours>)\n2. [x] Play'); g['store'](json.dumps(o).encode())
    await p.reload(); await p.wait_for_timeout(2200)
    if w < 500 and not await p.locator('#th-page .rt-part-h').first.is_visible(): await p.click('#btn-path'); await p.wait_for_timeout(300)
    seen = await p.evaluate("[document.querySelectorAll('[id=\"rt-s-2\"]').length, !!document.querySelector('#rt-s-2.is-done')]")
    ck('a step that a merge kept twice shows once, done', seen == [1, True], seen)
    o = json.loads(g['file']); o['rev'] += 1; next(x for x in o['thesis']['pages'] if x['id'] == 'pgp')['title'] = 'Old path'; g['store'](json.dumps(o).encode())
    await p.reload(); await p.wait_for_timeout(2200)
    ck('any other name makes it an ordinary note again', not await p.locator('#btn-path').count() and not await p.locator('.rt-part').count() and not await p.locator('#th-list [data-id="th:path"]').count())
    ck('no page errors', not p.errs, p.errs[:2]); await ctx.close()

def go_board(n=1):   # a thing of every kind you can go to; n: that many times as much of it
    b = board(); th = b['thesis']
    page = lambda i, t, text, up, **k: dict({'id': i, 'title': t, 'kind': 'note', 'source': '', 'stage': 'lit', 'created': 1, 'updated': up, 'blocks': [{'role': 'note', 'text': text}], 'parked': None, 'card': None, 'ann': []}, **k)
    th['pages'][1]['title'] = 'Truss measurements'
    th['pages'] += [page('k1', 'Kites in wind', 'A long tail steadies it. ' * 60, 50), page('k2', 'Old kites', 'Bamboo and paper.', 90), page('k3', 'Winter notes', 'In winter a kite needs less wind.', 80), page('k4', 'Kites put away', 'Paper.', 99, parked='2026-12-01'),
                    page('ap', 'Why this school', 'The lake.', 9, space='apply', doc=None)]
    th['pages'] += [page('b%d' % i, 'Bulk note %d' % i, 'Rain on the harbor wall, and lamps. ' * 90, i) for i in range(200 * (n - 1))]
    th['lists']['lit.papers'] = [{'id': 'c1', 'title': 'Harbor waves', 'status': 'toread', 'f': {}, 'links': [], 'created': 2}]
    b['projects'][0]['milestones'] = [{'id': 'm1', 'title': 'Paint the hull', 'date': TODAY, 'status': 'todo', 'done': False}]
    b['tasks'] += [{'id': 'bt%d' % i, 'title': 'Bulk task %d' % i, 'day': TODAY, 'created': i, 'done': True, 'doneOn': TODAY, 'doneAt': i} for i in range(300 * (n - 1))]
    b['apply'] = {'docs': [{'id': 'd1', 'name': 'Statement', 'url': '', 'created': 5}], 'recs': [], 'todo': []}
    return b

async def go_box(browser, w):   # 29 Dec: Ctrl+K, "Go to, or add…": the places you opened last, then what you type; adding a thought without leaving what you're writing
    phone = w < 500; g, route = ns['fake_github'](go_board()); n = 'w%d go: ' % w
    ctx = await browser.new_context(viewport={'width': w, 'height': 844 if phone else 900}, is_mobile=phone, has_touch=phone)
    await ctx.route('**/*', route); await ctx.add_init_script(SEED)
    p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
    await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    rows = lambda: p.evaluate("[...document.querySelectorAll('#go-list li')].map(x => x.innerText.replace(/\\s*\\n\\s*/g, ' | '))")
    at = lambda: p.evaluate("""(() => { const a = document.activeElement, r = a.getBoundingClientRect(), $ = s => document.querySelector(s), t = $('#th-page .th-edtitle, #th-page .th-ptitle');
      return { hash: location.hash, id: a.id, on: a.dataset.id || '', act: a.dataset.act || '', seen: r.height > 0 && r.top < innerHeight && r.bottom > 0, title: t ? t.innerText : '', box: !!$('#go') && !$('#go').hidden, win: $('#modal').hidden ? '' : $('#modal').innerText, y: Math.round(scrollY) }; })()""")
    async def go(words=''):
        if phone: await p.tap('#btn-more'); await p.wait_for_timeout(120); await p.tap('#mm-go')
        else: await p.keyboard.press('Control+k')
        await p.keyboard.type(words); await p.wait_for_timeout(80)
    async def pick(words):
        await go(words); r = await rows(); await p.keyboard.press('Enter'); await p.wait_for_timeout(300); return dict(await at(), rows=r[:4])
    await go(); r = await rows()
    check(n + 'nothing opened yet: the tabs', r[:3] == ['To-do', 'Research', 'Launchpad'], r)
    a11y = await p.evaluate("""(() => { const q = document.activeElement, l = document.getElementById(q.getAttribute('aria-controls')), o = document.getElementById(q.getAttribute('aria-activedescendant'));
      return [q.id, q.getAttribute('role'), q.getAttribute('aria-expanded'), l && l.getAttribute('role'), o && o.getAttribute('role'), o && o.getAttribute('aria-selected'), l.querySelectorAll('[aria-selected="true"]').length]; })()""")
    check(n + 'a screen reader gets a box with its list and the chosen row', a11y == ['go-q', 'combobox', 'true', 'listbox', 'option', 'true', 1], a11y)
    await p.keyboard.type('kite'); await p.wait_for_timeout(80); r = [x.split(' | ')[0] for x in await rows()]
    check(n + 'best name first, put away after, then the text; the last two add it', r == ['Kites in wind', 'Kites put away', 'Old kites', 'Winter notes', 'kite', 'kite'], r)
    await p.keyboard.press('Escape')
    for words, ok in (('kites in', lambda x: x['hash'] == '#research' and x['title'] == 'Kites in wind' and x['y'] == 0), ('truss', lambda x: x['hash'] == '#project' and x['title'] == 'Truss measurements'), ('why this', lambda x: x['hash'] == '#apply' and x['title'] == 'Why this school'),
                      ('harbor w', lambda x: x['hash'] == '#research' and x['on'] == 'c1' and x['seen']), ('toy s', lambda x: x['hash'] == '#research' and x['title'] == 'Sims' and x['seen']), ('sample', lambda x: x['hash'] == '#project' and not x['box']),
                      ('paint the', lambda x: x['hash'] == '#project' and x['act'] == 'pj-card' and x['seen']), ('statem', lambda x: x['hash'] == '#apply' and x['on'] == 'd1' and x['seen']), ('compass', lambda x: x['hash'] == '#compass')):
        x = await pick(words); check(n + '“%s” goes there' % words, ok(x) and not x['box'], x)
    for words, title in (('first quick', 'First quick task'), ('someday', 'Someday thing'), ('weekly rev', ''), ('themes', 'Themes')):
        x = await pick(words); check(n + '“%s” opens over where you are' % words, x['hash'] == '#compass' and x['win'] and (title in x['win'] or title in await p.evaluate("[...document.querySelectorAll('#modal input')].map(e => e.value).join()")), x)
        await p.keyboard.press('Escape'); await p.wait_for_timeout(150)
    await go(); r = [x.split(' | ')[0] for x in await rows()]
    check(n + 'the places you opened last, newest first', r == ['Sample course', 'Harbor waves', 'Why this school', 'Truss measurements', 'Kites in wind'] or r == ['Sample course', 'Harbor waves', 'Why this school', 'Truss measurements', 'Old project', 'Kites in wind'], r); await p.keyboard.press('Escape')
    kept = await p.evaluate("[localStorage.getItem('polaris:recent'), /polaris:recent|\"recent\"/.test(localStorage.getItem('kepler:v1') || '')]")
    check(n + 'they stay in this browser, as ids only', re.fullmatch(r'\["[pcj]:\w+"(,"[pcj]:\w+")*\]', kept[0] or '') and not kept[1], kept)
    await pick('kites in'); TEXT = "document.querySelector('#th-page [data-ed=\"b\"]').innerText"
    if not phone:   # writing a note: a thought goes to its place, and the sentence goes on
        await p.locator('#th-page [data-ed="b"]').first.click(); await p.keyboard.press('Control+End'); await p.keyboard.type('One'); await go('zebra'); await p.wait_for_timeout(1300); await p.keyboard.press('Escape'); await p.keyboard.type(' two')
        check(n + 'Esc puts the cursor back at its letter', 'One two' in await p.evaluate(TEXT), (await p.evaluate(TEXT))[-60:])
    else: await go('zebra'); await p.touchscreen.tap(195, 700); await p.wait_for_timeout(200)
    await go(); check(n + 'closed by mistake: your words are still there', await p.input_value('#go-q') == 'zebra'); await p.keyboard.type('Buy tape tomorrow 3pm'); await p.wait_for_timeout(80); r = await rows()
    check(n + 'the row says which day it reads', len(r) == 2 and r[0].startswith('Buy tape | Add to ') and '15:00' in r[0] and r[1] == 'Buy tape tomorrow 3pm | Add to Later', r)
    if phone: await p.locator('#go-list li').first.tap(); await go('Learn to juggle'); await p.locator('#go-list li').last.tap()
    else: await p.keyboard.press('Enter'); await p.keyboard.type(' three'); await go('Learn to juggle'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('Enter'); await p.keyboard.type(' four')
    await p.wait_for_timeout(2300); s = await synced(p, g); t = [x for x in s['tasks'] if x['title'] == 'Buy tape']; text = [x for x in s['thesis']['pages'] if x['id'] == 'k1'][0]['blocks'][0]['text']
    check(n + 'on its day, with its time', len(t) == 1 and t[0]['day'] == (datetime.date.today() + datetime.timedelta(days=1)).isoformat() and t[0]['time'] == '15:00', t)
    check(n + 'in Later', s['later'][-1]['title'] == 'Learn to juggle', s['later']); check(n + 'and not a word of the note is lost', phone or text.rstrip().endswith('One two three four'), text[-80:])
    await go('kite'); await p.evaluate("document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 229, bubbles: true, cancelable: true }))")
    check(n + 'the Enter that ends a Japanese word is no choice', (await at())['box'])
    if phone:
        await p.evaluate('history.back()'); await p.wait_for_timeout(300); x = await at(); check(n + 'Back closes only the box', not x['box'] and x['title'] == 'Kites in wind', x)
    else:
        await p.keyboard.press('Control+k'); check(n + 'Ctrl+K closes it too', not (await at())['box'])
        await p.evaluate("location.hash = '#todo'"); await p.wait_for_timeout(300); await p.click('#btn-new-project'); await p.keyboard.press('Control+k'); check(n + 'it stays away while a window is open', not (await at())['box']); await p.keyboard.press('Escape')
        g['store'](json.dumps(dict(go_board(10), rev=99)).encode()); await p.reload(); await p.wait_for_timeout(1800)   # and on a board ten times the size
        ms = await p.evaluate("""async () => { const q = () => document.querySelector('#go-q'), L = []; document.dispatchEvent(new KeyboardEvent('keydown', { key: 'k', code: 'KeyK', ctrlKey: true, bubbles: true, cancelable: true }));
          for (const w of ['harbor lamps rain', 'bulk note 17']) for (let i = 1; i <= w.length; i++) { q().value = w.slice(0, i); const t = performance.now(); q().dispatchEvent(new InputEvent('input', { bubbles: true })); L.push(performance.now() - t); await new Promise(r => setTimeout(r, 0)); }
          return [L.sort((a, b) => a - b)[L.length >> 1], document.querySelectorAll('#go-list li').length]; }""")
        check(n + 'ten times the board: a letter still takes a moment', ms[0] < 40 and ms[1] > 5, ms)
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()

EVE = '2026-12-29'
def evening_board(done=True):   # a quick task, a project's step with its own update, a note and an update, all on one day
    b = board(); at = lambda h: int(datetime.datetime.fromisoformat(EVE + 'T00:00:00').timestamp() * 1000) + int(h * 3600000)
    b['tasks'] = [{'id': 'q1', 'title': 'Water the ferns', 'day': EVE, 'created': 1, 'done': False}, {'id': 'q2', 'title': 'Sort the photos', 'day': EVE, 'created': 2, 'done': False}, {'id': 'q3', 'title': 'Pay the harbor fee', 'day': '2026-12-30', 'created': 3, 'done': False}]
    if not done: return b
    b['tasks'].append({'id': 'q4', 'title': 'Print the poster', 'day': EVE, 'created': 4, 'done': True, 'doneOn': EVE, 'doneAt': at(9)})
    b['projects'][0]['milestones'] = [{'id': 'm1', 'title': 'Glue the second span', 'date': None, 'status': 'done', 'done': True, 'doneOn': EVE, 'doneAt': at(11)}]
    b['updates'] = [{'id': 'u1', 'projectId': 'prj1', 'date': EVE, 'text': '✓ Glue the second span', 'created': at(11), 'task': 'm1'}, {'id': 'u2', 'projectId': 'prj1', 'date': EVE, 'text': 'The west cable slips when it is cold', 'created': at(13)}, {'id': 'u3', 'projectId': 'prj1', 'date': '2026-12-20', 'text': 'Not today', 'created': at(-200)}]
    b['thesis']['pages'][0]['updated'] = at(15)
    return b

async def day_close(browser, w):   # 29 Dec: Close the day, a quiet word from 17:00: what you got done as a small constellation, then one line for tomorrow
    phone = w < 500; n = 'w%d day: ' % w; when = lambda d, hm: datetime.datetime.fromisoformat(d + 'T' + hm + ':00')
    async def evening(b, d, hm, still=True):
        g, route = ns['fake_github'](b); ctx = await browser.new_context(viewport={'width': w, 'height': 844 if phone else 900}, is_mobile=phone, has_touch=phone, reduced_motion='reduce' if still else 'no-preference')
        await ctx.route('**/*', route); await ctx.add_init_script(SEED); p = await ctx.new_page(); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e)))
        await p.clock.install(time=when(d, hm)); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500); return g, ctx, p
    WORD = "(() => { const b = document.querySelector('#td-close'); return !!b && !!b.offsetParent; })()"
    TODAYS = "[...document.querySelectorAll('[aria-labelledby=\"td-h-today\"] .task-title')].map(x => x.innerText)"
    g, ctx, p = await evening(evening_board(), EVE, '16:58')
    check(n + 'no word before 17:00', not await p.evaluate(WORD)); order = await p.evaluate(TODAYS); await p.clock.fast_forward(180000); await p.wait_for_timeout(100); check(n + 'then it is there, without a reload', await p.evaluate(WORD))
    await p.click('#td-close'); await p.wait_for_timeout(300)
    s = await p.evaluate("""(() => { const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, N = [...document.querySelectorAll('#day-c .day-n')], B = N.map(box), F = box(document.querySelector('.day-f')); let bad = 0;
      B.forEach((a, i) => { if (a[0] < 0 || a[2] > innerWidth || a[1] < 0 || a[3] > F[1]) bad++; B.forEach((b, j) => { if (i < j && a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]) bad++; }); });
      return { names: N.map(e => e.innerText).sort(), list: [...document.querySelectorAll('#day-t li')].map(e => e.innerText), hid: document.querySelector('#day-c .day-sky').getAttribute('aria-hidden'), lines: document.querySelectorAll('#day-c line').length, bad: bad,
        words: document.querySelector('.calm-d').innerText, wide: document.documentElement.scrollWidth > innerWidth, moves: document.querySelector('#calm').getAnimations({ subtree: true }).filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations !== Infinity).length }; })()""")
    done = ['Print the poster', 'Glue the second span', 'The west cable slips when it is cold', 'Essay draft']
    check(n + 'what you got done is drawn by name, each once, joined by lines', s['names'] == sorted(done) and s['lines'] == 3, s); check(n + 'the names don’t meet or leave the screen', not s['bad'] and not s['wide'], s)
    check(n + 'a screen reader gets it as a list, in the order it happened', s['hid'] == 'true' and s['list'] == ['Done: Print the poster', 'Done: Glue the second span', 'Update: The west cable slips when it is cold', 'Worked on: Essay draft'], s['list'])
    check(n + 'no number but the date', re.findall(r'\d+', s['words']) == ['29'], s['words']); check(n + 'reduced motion: it stands still', s['moves'] == 0, s['moves'])
    await p.fill('#day-q', 'Call the print sh'); await p.keyboard.press('Escape'); await p.wait_for_timeout(300)
    check(n + 'Esc: nothing added, and the word stays', await p.evaluate(WORD) and await p.evaluate("document.querySelector('#calm').hidden") and len(saved(g)['tasks']) == 4)
    await p.click('#td-close'); await p.wait_for_timeout(300); check(n + 'your half line is still there', await p.input_value('#day-q') == 'Call the print sh')
    await p.fill('#day-q', 'Call the print shop 9:30'); await p.click('.day-f button'); await p.wait_for_timeout(500); check(n + 'after Good night the word goes', not await p.evaluate(WORD)); check(n + 'tonight’s list stays as it was', await p.evaluate(TODAYS) == order, [order, await p.evaluate(TODAYS)])
    await p.clock.run_for(4000); t = [x for x in (await synced(p, g))['tasks'] if x['day'] == '2026-12-30' and x['id'] != 'q3']
    check(n + 'First thing tomorrow is a quick task on tomorrow', len(t) == 1 and t[0]['title'] == 'Call the print shop' and t[0]['time'] == '09:30' and not t[0]['done'], t)
    await p.clock.set_system_time(when('2026-12-30', '08:00')); await p.reload(); await p.wait_for_timeout(1500); r = await p.evaluate(TODAYS); check(n + 'and in the morning it comes first', r[:1] == ['Call the print shop'] and 'Pay the harbor fee' in r, r)
    check(n + 'no page errors', not p.errs, p.errs[:2]); await ctx.close()
    # past midnight it is still the same day; and a day with nothing to tick
    g, ctx, p = await evening(evening_board(), '2026-12-30', '01:20'); await p.click('#td-close'); await p.wait_for_timeout(200); r = await p.evaluate("[document.querySelector('#day-h').innerText, document.querySelectorAll('#day-t li').length]"); check(n + '1:20 at night is still yesterday’s evening', r == ['Tuesday, December 29', 4], r); await ctx.close()
    g, ctx, p = await evening(evening_board(False), EVE, '19:00', False); await p.evaluate("document.querySelector('#mm-close').click()"); await p.wait_for_timeout(300); r = await p.evaluate("[document.querySelector('#day-c').innerText, !!document.querySelector('#day-c svg'), document.querySelector('#day-t').hidden]")
    check(n + 'an empty day gets kind words, not an empty chart', 'rest still count' in r[0] and not r[1] and r[2], r); await p.keyboard.press('Escape'); await p.clock.run_for(3000)
    if not phone:
        await p.click('#sb-n'); await p.wait_for_timeout(300); check(n + 'N is N as before', await p.evaluate("(() => { const e = document.querySelector('#calm'); return !e.hidden && !e.classList.contains('is-day') && getComputedStyle(document.querySelector('.calm-d')).display === 'none'; })()"))
    check(n + 'no page errors, empty', not p.errs, p.errs[:2]); await ctx.close()

async def add_window(browser):   # 29 Dec: #add, one box in a small window, for a shortcut key: Enter to Later, Ctrl+Enter to Today, saved before it closes
    g, route0 = ns['fake_github'](board()); g['log'] = []
    async def route(r):
        if r.request.url.startswith('https://api.github.com/') and r.request.method != 'OPTIONS': g['log'].append(r.request.method)
        return await route0(r)
    ctx = await browser.new_context(viewport={'width': 1366, 'height': 900}); await ctx.route('**/*', route); errs = []; ctx.on('weberror', lambda e: errs.append(str(e.error)))
    await ctx.add_init_script("if (location.href.indexOf('/polaris/') > 0 && !localStorage.getItem('kepler:github')) localStorage.setItem('kepler:github', JSON.stringify({ repo: 'me/polaris-data', branch: 'main', path: 'data.json', token: 'test' }));")
    p = await ctx.new_page(); await p.goto(SITE + '#todo'); await p.wait_for_timeout(1500)
    titles = lambda k: [x['title'] for x in saved(g)[k]]
    async def small():
        async with p.expect_popup() as i: await p.evaluate("window.open(location.href.split('#')[0] + '#add', '_blank', 'popup,width=580,height=170') && 1")
        q = await i.value; await q.wait_for_selector('#add-q'); return q
    async def press(q, k):   # the window may be gone before the key is up again
        try: await q.keyboard.press(k)
        except Exception: pass
    async def closed(q):
        for _ in range(120):
            if q.is_closed(): return True
            await asyncio.sleep(.05)
        return False
    q = await small(); g['log'].clear(); check('add: the keyboard is in the box, and the board isn’t drawn', await q.evaluate("document.activeElement.id === 'add-q' && !document.querySelector('main')"))
    await q.keyboard.type('Ask about the spare sail'); await press(q, 'Enter'); check('add: Enter saves to Later and the window closes', await closed(q) and 'Ask about the spare sail' in titles('later'), titles('later')); check('add: it didn’t fetch the board first', g['log'][:1] == ['PUT'], g['log'])
    q = await small(); await q.keyboard.type('Buy tape tomorrow 3pm'); word = await q.inner_text('#add-w'); await press(q, 'Control+Enter'); ok = await closed(q); t = [x for x in saved(g)['tasks'] if x['title'] == 'Buy tape']
    check('add: Ctrl+Enter puts it on its day, and the button said which', ok and t and t[0]['time'] == '15:00' and t[0]['day'] == (datetime.date.today() + datetime.timedelta(days=1)).isoformat() and '15:00' in word, [word, t])
    # you go straight on typing in the open Polaris and press the key again: both keep theirs
    q = await small(); await p.bring_to_front(); await p.fill('#td-text', 'Typed in Polaris'); await p.keyboard.press('Enter'); await p.wait_for_timeout(450); await q.bring_to_front(); await q.keyboard.type('Typed in the small one'); await press(q, 'Enter'); ok = await closed(q); await p.wait_for_timeout(2500)
    check('add: an open Polaris that is saving keeps its change, and so does the small window', ok and 'Typed in Polaris' in titles('tasks') and 'Typed in the small one' in titles('later'), [titles('tasks'), titles('later')])
    check('add: and what the small window saved before that is still there (a stored copy goes with the sync record it was made from)', 'Ask about the spare sail' in titles('later') and 'Buy tape' in titles('tasks'), [titles('tasks'), titles('later')])
    # no internet: it says where your words are, and closes once they're safe
    q = await small(); g['down'] = 1; await q.keyboard.type('Thought on a train'); await press(q, 'Enter'); await q.wait_for_timeout(1500); check('add: offline it stays and says so', not q.is_closed() and 'saved on this device' in await q.inner_text('#add-f'), '' if q.is_closed() else await q.inner_text('#add-f'))
    g['down'] = 0; await q.evaluate("window.dispatchEvent(new Event('online'))"); check('add: back online it saves, then closes', await closed(q) and 'Thought on a train' in titles('later'), titles('later')[-2:])
    await p.bring_to_front(); await p.evaluate("window.dispatchEvent(new Event('focus'))"); await p.wait_for_timeout(1200); here = await p.evaluate("JSON.parse(localStorage.getItem('kepler:v1')).later.map(x => x.title)"); check('add: Polaris has them all', {'Typed in the small one', 'Thought on a train'} <= set(here), here)
    await p.evaluate("location.hash = '#add'"); await p.wait_for_timeout(300); check('add: in an open Polaris the address opens Go to, or add', await p.evaluate("location.hash === '#todo' && !document.querySelector('#go').hidden")); await p.close()
    # a tab, which no page may close; and a browser that has never seen the board
    q = await ctx.new_page(); await q.goto(SITE + '#add'); await q.wait_for_timeout(400); await q.keyboard.type('One'); await press(q, 'Enter'); ok = await ns['until'](q, "document.querySelector('#add-s').textContent === 'Saved' && document.activeElement.id === 'add-q' && !document.activeElement.value"); check('add: a tab says Saved and is ready for the next one', ok and 'One' in titles('later'), await q.inner_text('#add-f'))
    await q.evaluate("localStorage.removeItem('kepler:v1')"); g['down'] = 1; await q.reload(); await q.wait_for_timeout(400); await q.keyboard.type('Two'); await press(q, 'Enter'); await q.wait_for_timeout(900); check('add: it never says Saved when it isn’t, and keeps your words', await q.input_value('#add-q') == 'Two' and 'Not saved' in await q.inner_text('#add-s'), await q.inner_text('#add-f'))
    g['down'] = 0; n = len(saved(g)['tasks']); await press(q, 'Enter'); await ns['until'](q, "document.querySelector('#add-s').textContent === 'Saved'"); check('add: then it goes, onto the whole board', titles('later')[-1] == 'Two' and len(saved(g)['tasks']) == n and len(saved(g)['projects']) == 2, titles('later')[-2:])
    check('add: no page errors', not errs, errs[:2]); await ctx.close()
    m = json.load(open(os.path.join(os.path.dirname(os.path.abspath(APP)), 'manifest.webmanifest'), encoding='utf-8')); check('add: the home-screen icon offers Add and Today', [x['url'] for x in m.get('shortcuts', [])] == ['./#add', './#todo'], m.get('shortcuts'))

async def main():
    async with async_playwright() as pw:
        br = await pw.chromium.launch()
        # they mostly wait, so several run side by side; name one or more after index.html to run only those
        both = [comments, intro_scenes, intro_deck, themes, hard_days, key_and_habits, drags, sims_in_notes, tour, pictures, important, put_away, reading_card, priority_star, library, important_indent, card_focus, important_park,
                card_box, fold_left, comment_bubbles, fold_sections, sims_menu, note_boxes, note_tables, procurement, notebook_pin, pin_order, hide_steps, path, go_box, day_close, tree]
        once = [live_theme, keys, python_sealed, network_lock, add_window, kinds_and_delete, small_faults, highlights, intro_incense, intro_moon, intro_large]
        jobs = [(f, None) for f in once] + [(f, w) for f in both for w in (1366, 390)]   # the longest first
        jobs = [(f, w) for f, w in jobs if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]]; film = lambda f: f.__name__.startswith('intro_')
        # the intro's films two at a time: they share one graphics chip, and with six at once a page can answer 20 seconds late
        await asyncio.gather(*[ns['together']([lambda f=f, w=w: f(br, w) if w else f(br) for f, w in jobs if film(f) == k], n) for k, n in ((True, 2), (False, 5))])
        await br.close()
    bad = [r for r in results if not r[1]]
    print('PASS (%d checks)' % len(results) if not bad else 'FAIL\n' + '\n'.join('%s: %s' % (r[0], str(r[2])[:300]) for r in bad))
    sys.exit(1 if bad else 0)
if __name__ == '__main__':
    asyncio.run(main())
